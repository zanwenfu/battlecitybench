"""Real-time mode: the game runs on its own clock, whether or not the models have answered.

The game advances `speed` x 60 frames per second of wall-clock time. Each model is asked about the
latest state in its own background thread; enemies, bullets and the other tank keep moving
meanwhile, and the model's tank keeps its current keys ("hold"), or stands still once its order
has run for decision_ticks frames ("stop"). When an answer arrives it replaces that tank's keys at
that frame, and that model is asked again straight away about the newest state. With two models,
each goes at its own pace: a slow one doesn't hold the other back.

Every key change is logged as an "input" record with the frame it took effect and the player, so a
run can be replayed exactly even though model latency varies (replay_log, and the viewer).
"""

from __future__ import annotations

import json
import math
import sys
import threading
import time
from collections import deque
from dataclasses import asdict
from pathlib import Path
from typing import Any

from ..env import BattleCityEnv
from .prompt import (BULLET_PX_PER_MS, CELL, DIRECTIONS, FRAME_MS, MAP_CELLS, SPEED_PX_PER_MS, Labels, _plural, build_rules,
                     build_rules_without_advice, describe_outcome, my_tank, order_text, render_turn, to_env_action)
from .pricing import answer_cost
from .seats import MAX_CONSECUTIVE_INVALID, Seat, ask, cost_field, episode_summary, known_cost, state_of

# Before the first answer, an answer is assumed to take this long.
INITIAL_LATENCY_S = 2.0
# How many recent answers the "a turn lasts about N frames" estimate averages over.
LATENCY_WINDOW = 3
# A clock record every this many frames lets the viewer follow a live game between answers.
CLOCK_EVERY_TICKS = 30
RELEASE = {"move": "stop", "fire": False}
# When the game ends, how long to wait for answers still on their way, which are paid for but never applied.
LATE_WAIT_S = 60.0
LEVELS = ("basic", "fast", "power", "armor")


def _no_events(players: int) -> list[dict[str, Any]]:
    return [{"score": 0, "kills": dict.fromkeys(LEVELS, 0), "deaths": 0, "shots": 0} for _ in range(players)]


def realtime_note(latency_frames: list[int], speed: float, doing: str) -> tuple[str, int]:
    """The line under the TURN header in real time, and how many frames a turn is assumed to last."""
    fps = 60 * speed
    if latency_frames:
        frames = max(1, round(sum(latency_frames) / len(latency_frames)))
        measured = f"Your recent answers took about {frames / fps:.1f} s of real time"
    else:
        frames = max(1, round(INITIAL_LATENCY_S * fps))
        measured = f"This is your first answer; assume it takes about {INITIAL_LATENCY_S:.0f} s of real time"
    # How far things can move before the answer lands, from the engine's speeds (EngineConstantsTest).
    def drive(px_per_ms: float) -> str:
        cells = frames * px_per_ms * FRAME_MS / CELL
        return f"{cells:.1f} cells" if cells < MAP_CELLS else "across the whole map"
    bullet = frames * min(BULLET_PX_PER_MS.values()) * FRAME_MS / CELL
    flown = (f"a bullet can have flown {bullet:.1f} cells or more" if bullet < MAP_CELLS
             else "every bullet now in flight will have landed")
    note = (f"REAL TIME: the game keeps running while you think. {measured}, so the game will be about {frames} frames "
            f"({frames / 60:.1f} s of game time) further on when your answer takes effect. That is how long 'a turn' "
            f"is below. By then an enemy can have driven up to {drive(SPEED_PX_PER_MS['basic'])} "
            f"({drive(SPEED_PX_PER_MS['fast'])} for a fast one), and {flown}. Everything below is as of now. "
            f"Right now your tank is doing: {doing}.")
    return note, frames


def _cells_to_go(order: dict[str, Any], obs: dict[str, Any], slot: int) -> float | None:
    """Cells an order with a distance still has to drive (0 or less once there); None without a distance."""
    if order["cells"] is None:
        return None
    a, b = my_tank(order["start"], slot), my_tank(obs, slot)
    if a is None or b is None:
        return order["cells"]
    step = {"up": a["y"] - b["y"], "down": b["y"] - a["y"], "left": a["x"] - b["x"], "right": b["x"] - a["x"]}
    return order["cells"] - step[order["move"]] / CELL


class _Live:
    """A seat's real-time state: the question in flight and the order its tank is carrying out."""

    def __init__(self, players: int) -> None:
        self.pending: dict[str, Any] | None = None
        self.order: dict[str, Any] | None = None  # turn, move, fire, and the state it started from
        self.released = False                    # "stop" mode: the order ran out and the keys were let go
        self.period = _no_events(players)        # what happened since the current order took effect
        self.recent: deque[int] = deque(maxlen=LATENCY_WINDOW)  # frames from "state captured" to "answer applied"
        self.asked = 0


def run_realtime_episode(
    player: Any,
    *,
    stage: str = "1",
    seed: int = 0,
    teammate: str | None = None,
    p2: Any | None = None,
    decision_ticks: int = 12,
    speed: float = 1.0,
    while_thinking: str = "hold",
    max_seconds: float = 180,
    assist: bool = True,
    log_path: Path | None = None,
    log_prompts: bool = True,
    max_turns: int | None = None,
    max_cost_usd: float | None = None,
    progress_every: int = 20,
    config: dict[str, Any] | None = None,
    stop: threading.Event | None = None,
    noadvice: bool = False,
) -> dict[str, Any]:
    """Play one stage in real time and return the summary. Records are appended to log_path as JSON lines.

    player drives P1. P2 is a second model (p2), the built-in AI (teammate="autopilot"), or absent.
    max_turns caps each model's answers; the run ends when either model reaches it.
    decision_ticks only matters with while_thinking="stop".
    noadvice (prompt "1.2-noadvice", one player): v1.2's rules without the advice against standing still and against
    firing without a target.
    The run ends early as "cost_limit" once the estimated spend reaches max_cost_usd, and as
    "stopped" when `stop` is set. Answers still in flight then are not logged or counted.
    """
    if not speed > 0:
        raise ValueError("speed must be greater than 0")
    if while_thinking not in ("hold", "stop"):
        raise ValueError('while_thinking must be "hold" or "stop"')
    if noadvice and (p2 is not None or teammate):
        raise ValueError("prompt 1.2-noadvice is for one player")
    models = [player] + ([p2] if p2 is not None else [])
    players = ["agent", "agent"] if p2 is not None else ["agent"] + ([teammate] if teammate else [])
    two = len(players) == 2
    if noadvice:
        seats = [Seat(0, player, build_rules_without_advice(decision_ticks, speed=speed, while_thinking=while_thinking))]
    else:
        seats = [Seat(slot, model, build_rules(decision_ticks, two_players=two, realtime=True, speed=speed,
                                               while_thinking=while_thinking, slot=slot))
                 for slot, model in enumerate(models)]
    live = [_Live(len(players)) for _ in seats]
    log = log_path.open("w", encoding="utf-8") if log_path else None

    def write(record: dict[str, Any]) -> None:
        if log:
            log.write(json.dumps(record) + "\n")
            log.flush()

    result, api_error = None, None
    started = time.monotonic()
    write({"type": "config", "mode": "realtime", "provider": getattr(player, "provider", None), "model": player.model,
           **({"p2": {"provider": getattr(p2, "provider", None), "model": p2.model}} if p2 is not None else {}),
           "stage": str(stage), "seed": seed, "players": players, "decision_ticks": decision_ticks, "speed": speed,
           "while_thinking": while_thinking, "max_seconds": max_seconds, "assist": assist,
           **({"prompt_version": "1.2-noadvice"} if noadvice else {}), **(config or {}),
           "system": seats[0].rules, **({"p2_system": seats[1].rules} if len(seats) == 2 else {})})

    with BattleCityEnv() as env:
        obs, _ = env.reset(stage=stage, seed=seed, players=players, ticks_per_step=1,
                           max_ticks=int(max_seconds * 60), text=False)
        labels = Labels()  # shared, so an enemy has the same letter in both players' prompts
        clock_start, tick_start, last_clock = time.monotonic(), obs["tick"], obs["tick"]
        fps = 60 * speed

        def advance(actions: list[dict[str, Any] | None], ticks: int) -> str | None:
            """Run the game; non-None actions replace those tanks' keys first. Returns the result once it ends."""
            nonlocal obs
            obs, _, terminated, truncated, info = env.step(actions, ticks=ticks)
            for seat, state in zip(seats, live):
                for total, step in zip(state.period, info["events"]):
                    total["score"] += step["score"]
                    total["deaths"] += step["deaths"]
                    total["shots"] += step["shots"]
                    for level, n in step["kills"].items():
                        total["kills"][level] += n
                seat.deaths += info["events"][seat.slot]["deaths"]
            return info["result"] if terminated or truncated else None

        def start_question(seat: Seat, state: _Live) -> None:
            state.asked += 1
            if state.order is None:
                doing = "nothing yet (standing still)"
            elif state.released:
                doing = f"standing still (your order from turn {state.order['turn']} has run out)"
            else:
                order = state.order
                doing = f"{order_text(order['move'], order['fire'], order['cells'], order.get('then_face'))} (your order from turn {order['turn']}"
                to_go = _cells_to_go(order, obs, seat.slot)
                if to_go is not None and to_go <= 0:
                    firing = ", firing whenever its gun is ready" if order["fire"] else ""
                    doing += f"; it has driven that far and now stands still, facing {order['move']}{firing})"
                elif to_go is not None and while_thinking == "hold":
                    doing += f"; it drives {to_go:.1f} more cells, then stands still, facing {order['move']})"
                elif while_thinking == "hold":
                    doing += "; it keeps doing this until your answer takes effect)"
                elif to_go is not None:
                    left = max(0, order["start"]["tick"] + decision_ticks - obs["tick"])
                    doing += (f"; for {_plural(left, 'more frame')} or {to_go:.1f} more cells, whichever comes first, then it "
                              "stands still and holds its fire)")
                else:
                    left = max(0, order["start"]["tick"] + decision_ticks - obs["tick"])
                    doing += f"; for {_plural(left, 'more frame')}, then it stands still and holds its fire)"
            note, frames = realtime_note(list(state.recent), speed, doing)
            # How long the tank keeps driving before the answer lands: the whole time with "hold",
            # what is left of the order with "stop", and never past a distance the order set.
            driving = None
            if state.order is not None and not state.released and state.order["move"] in DIRECTIONS:
                left = frames if while_thinking == "hold" else state.order["start"]["tick"] + decision_ticks - obs["tick"]
                to_go = _cells_to_go(state.order, obs, seat.slot)
                if to_go is not None:
                    left = min(left, math.ceil(max(0.0, to_go) * CELL / (SPEED_PX_PER_MS["player"] * FRAME_MS)))
                driving = (state.order["move"], max(0, min(frames, left)))
            prompt = render_turn(obs, state.asked, seat.memory, labels, frames, max_seconds, assist,
                                 realtime_note=note, slot=seat.slot, deaths=seat.deaths, lookahead=True, driving=driving)
            holder: dict[str, Any] = {}
            thread = threading.Thread(target=ask, args=(seat.player, seat.rules, prompt, holder), daemon=True)
            thread.start()
            state.pending = {"turn": state.asked, "thread": thread, "holder": holder, "prompt": prompt,
                             "asked_tick": obs["tick"]}

        def take_answer(seat: Seat, state: _Live) -> dict[str, Any] | None:
            """Record an answer that has arrived; return its keys, or None when the reply was unusable."""
            pending = state.pending
            pending["taken"] = True
            decision = pending["holder"]["decision"]
            state.recent.append(obs["tick"] - pending["asked_tick"])
            seat.count(decision)
            action = None if decision.error else to_env_action(decision.move, bool(decision.fire), decision.cells,
                                                                decision.then_face)
            order = state.order
            outcome = None
            if order is not None:
                outcome = describe_outcome(order["start"], obs, order["move"], order["fire"], {"events": state.period},
                                           slot=seat.slot, cells=order["cells"], then_face=order.get("then_face"))
            if decision.error:
                seat.memory.turns.append(f"turn {pending['turn']}: YOUR REPLY WAS UNUSABLE ({decision.error}); "
                                         "your keys did not change")
                del seat.memory.turns[: -seat.memory.size]
            elif order is not None:
                seat.memory.record(order["turn"], order["move"], order["fire"], decision.plan or seat.memory.plan, outcome,
                                   order["cells"], order.get("then_face"))
            else:
                seat.memory.plan = decision.plan or seat.memory.plan
            write({"type": "turn", "player": seat.slot, "turn": pending["turn"], "asked_tick": pending["asked_tick"],
                   "tick": obs["tick"], **({"prompt": pending["prompt"]} if log_prompts else {}),
                   "decision": asdict(decision), "action": action, "outcome_of_previous_order": outcome,
                   "at": state_of(obs), **cost_field(seat)})
            if action is not None:
                state.order = {"turn": pending["turn"], "move": decision.move, "fire": bool(decision.fire),
                               "cells": decision.cells if decision.move in DIRECTIONS else None,
                               "then_face": decision.then_face, "start": obs}
                state.period, state.released = _no_events(len(players)), False
            return action

        def release_at(state: _Live) -> int | None:
            if while_thinking != "stop" or state.order is None or state.released:
                return None
            return state.order["start"]["tick"] + decision_ticks

        for seat, state in zip(seats, live):
            start_question(seat, state)
        while result is None:
            if stop is not None and stop.is_set():
                result = "stopped"
                break
            # Where the wall clock says the game should be.
            due = tick_start + int((time.monotonic() - clock_start) * fps)

            # Key changes at this frame: "stop" orders that ran out, and answers that have arrived.
            if obs["tick"] <= due:
                changes: dict[int, tuple[dict[str, Any], str, int]] = {}
                for k, state in enumerate(live):
                    at = release_at(state)
                    if at is not None and at <= obs["tick"]:
                        changes[k] = (RELEASE, "release", state.order["turn"])
                answered = []
                for k, (seat, state) in enumerate(zip(seats, live)):
                    if state.pending["thread"].is_alive():
                        continue
                    holder = state.pending["holder"]
                    if "error" in holder:
                        api_error = f"{seat.name}: {type(holder['error']).__name__}: {holder['error']}"
                        write({"type": "error", "player": seat.slot, "turn": state.pending["turn"], "tick": obs["tick"],
                               "error": api_error})
                        result = "error"
                        break
                    answered.append(k)
                    action = take_answer(seat, state)
                    if action is not None:
                        changes[k] = (action, "model", state.pending["turn"])
                    seat_progress = progress_every and seat.turns % progress_every == 0
                    if seat_progress:
                        print(f"{seat.name} answer {seat.turns}: t={obs['tick'] / 60:.0f}s score={obs['players'][seat.slot]['score']} "
                              f"last answer {holder['decision'].latency_s:.1f}s", file=sys.stderr, flush=True)
                if result is not None:
                    break
                if changes:
                    for k, (action, source, turn) in sorted(changes.items()):
                        if source == "release":
                            live[k].released = True
                        write({"type": "input", "tick": obs["tick"], "player": seats[k].slot, "action": action,
                               "source": source, "turn": turn})
                    result = advance([changes[k][0] if k in changes else None for k in range(len(seats))], 1)
                    if result is not None:
                        break
                if any(seat.invalid_streak >= MAX_CONSECUTIVE_INVALID for seat in seats):
                    result = "invalid"
                    break
                if max_cost_usd is not None and known_cost(seats) >= max_cost_usd:
                    result = "cost_limit"
                    break
                if max_turns is not None and any(seat.turns >= max_turns for seat in seats):
                    result = "turn_limit"
                    break
                for k in answered:
                    start_question(seats[k], live[k])
                if changes or answered:
                    continue

            # Otherwise run the game up to the wall clock (or the next "stop" release), keeping the keys.
            releases = [at for at in map(release_at, live) if at is not None]
            target = min([due, *releases])
            if target > obs["tick"]:
                result = advance([None] * len(seats), target - obs["tick"])
                if result is not None:
                    break
            if obs["tick"] - last_clock >= CLOCK_EVERY_TICKS:
                write({"type": "clock", "tick": obs["tick"]})
                last_clock = obs["tick"]
            # Sleep until the next frame is due (or briefly, to notice an answer soon after it arrives).
            next_due = clock_start + (obs["tick"] - tick_start + 1) / fps
            time.sleep(min(0.02, max(0.001, next_due - time.monotonic())))

    # Answers still on their way when the game ended (or that arrived after the last frame played) are paid for but
    # never applied: wait for them so their cost is known, apart from the answers that played. Not after a Stop.
    late, late_cost, late_unknown = 0, 0.0, 0
    for seat, state in zip(seats, live):
        pending = state.pending
        if pending is None or pending.get("taken"):
            continue
        pending["thread"].join(timeout=0 if result == "stopped" else LATE_WAIT_S)
        decision = pending["holder"].get("decision")
        if decision is None:
            late_unknown += "error" not in pending["holder"]
            continue
        late += 1
        late_cost += answer_cost(decision.model, decision.usage, seat.player.model) or 0.0

    summary = episode_summary(
        seats, obs, mode="realtime", late_answers=late, late_cost_usd=round(late_cost, 6), late_unfinished=late_unknown, stage=str(stage), seed=seed, players=players, decision_ticks=decision_ticks,
        speed=speed, while_thinking=while_thinking, assist=assist, result=result, won=result == "won",
        game_seconds=round(obs["tick"] / 60, 1), end_tick=obs["tick"], wall_seconds=round(time.monotonic() - started, 1),
        api_error=api_error,
    )
    write(summary)
    if log:
        log.close()
    return summary


def replay_log(path: str | Path) -> list[str]:
    """Replay a real-time run and return the mismatches (see replay.verify_log, which handles both modes)."""
    from .replay import verify_log

    records = [json.loads(line) for line in Path(path).read_text(encoding="utf-8").splitlines() if line.strip()]
    if next(r for r in records if r["type"] == "config").get("mode") != "realtime":
        raise ValueError(f"{path} is not a real-time run")
    return verify_log(path)
