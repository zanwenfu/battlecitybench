"""Let an LLM play one Battle City stage, logging every turn.

    python -m battle_city_bench.llm.run --model claude-opus-5-5 --stage 1 --seed 0
    python -m battle_city_bench.llm.run --mode realtime    # the game keeps running while the model thinks
    python -m battle_city_bench.llm.run --print-prompt     # show what the model sees, no API call
    python -m battle_city_bench.llm.run --dry-run          # full loop with a stand-in that never moves

Two modes: "turn" (default) pauses the game while the model thinks, then runs decision_ticks
frames; "realtime" runs the game on the wall clock and applies each answer when it arrives
(see realtime.py).
"""

from __future__ import annotations

import argparse
import json
import random
import re
import signal
import sys
import threading
import time
from dataclasses import asdict
from datetime import datetime, timezone
from pathlib import Path
from typing import Any, Protocol

from ..env import BattleCityEnv
from ..envfile import load_env_file
from .claude import DEFAULT_MODEL, Decision, parse_joint_as_p1, parse_joint_reply
from .config import load_settings
from .players import make_player, missing_key_message
from .pricing import price_of
from .config import V13_VERSIONS
from .prompt import (JOINT_PROMPT_VERSION, JOINT_SCHEMA, MOVES, PV_PROMPT_VERSION, PV_TALK_PROMPT_VERSION, STILL_LIMIT_FRAMES,
                     TALK_PROMPT_VERSION, TALK_SCHEMA, Labels, Memory, add_talk, build_rules, build_rules_ammo,
                     build_rules_hurt, build_rules_joint, build_rules_pv, build_rules_still, build_rules_talk,
                     build_rules_without_advice, build_rules_without_hints, clean_message, describe_outcome, joint_turn,
                     killed_records, render_turn, seen_letters, talk_block, to_env_action, view_cells_checked)
from .versus import (
    COLLECT_PROMPT_VERSION,
    HIT_TIME_PROMPTS,
    ROUTE_PROMPTS,
    VERSUS_PROMPT_VERSION,
    build_collect_rules,
    build_versus_rules,
    render_versus_turn,
    turn_action,
    versus_outcome,
)
from .realtime import realtime_note, run_realtime_episode
from .seats import MAX_CONSECUTIVE_INVALID, Seat, ask, cost_field, episode_summary, known_cost, state_of

# python/battle_city_bench/llm/run.py -> repository root; the replay viewer reads runs/ there.
REPO_ROOT = Path(__file__).resolve().parents[3]
RUNS_DIR = REPO_ROOT / "runs"
# The viewer only opens run logs named like this.
LOG_NAME = re.compile(r"[\w.-]+\.jsonl")
SERIES = re.compile(r"([\w.-]{1,80}):(\d{1,3}):(\d{1,3})")


class Player(Protocol):
    model: str

    def decide(self, system: str, user: str) -> Decision: ...


class IdlePlayer:
    """Stands still and never fires. Exercises the whole loop without calling any API.

    delay_s makes each answer take that long, like a model thinking (useful in real time).
    """

    model = "idle"
    provider = "none"

    def __init__(self, delay_s: float = 0.0) -> None:
        self.delay_s = delay_s

    def decide(self, system: str, user: str) -> Decision:
        if self.delay_s:
            time.sleep(self.delay_s)
        return Decision("stop", False, "Hold position.", latency_s=self.delay_s)


class RandomPlayer:
    """A baseline: each answer is a uniformly random move and a random fire, from its own seeded generator, so the
    same seed gives the same answers. No API is called."""

    model = "random"
    provider = "none"

    def __init__(self, seed: int | str = 0) -> None:
        self.rng = random.Random(f"random-player-{seed}")

    def decide(self, system: str, user: str) -> Decision:
        return Decision(self.rng.choice(MOVES), self.rng.random() < 0.5, "Random.")


class TalkingIdlePlayer(IdlePlayer):
    """The dry run's stand-in for prompt 1.2-talk: stands still, never fires, and says which answer this is, so a dry
    run exercises TEAM TALK too. No API is called."""

    model = "idle-talking"

    def __init__(self, name: str = "P1") -> None:
        super().__init__()
        self.name = name
        self.answers = 0
        self.schema: dict[str, Any] = {}

    def decide(self, system: str, user: str) -> Decision:
        self.answers += 1
        raw = json.dumps({"plan": "Hold position.", "move": "stop", "fire": False, "cells": None, "then_face": None,
                          "message": f"{self.name} holding, answer {self.answers}."})
        return Decision("stop", False, "Hold position.", raw=raw)


class JointIdlePlayer:
    """The dry run's stand-in for prompt 1.2-joint: one answer for both tanks, P1 facing left and P2 facing right, never
    firing, read by the same parse as a real player's answer. No API is called."""

    model = "idle-joint"
    provider = "none"

    def __init__(self) -> None:
        self.answers = 0
        self.schema: dict[str, Any] = {}
        self.parse: Any = None

    def decide(self, system: str, user: str) -> Decision:
        self.answers += 1
        order = {"fire": False, "cells": None, "then_face": None}
        raw = json.dumps({"plan": f"Both hold, answer {self.answers}.", "p1": {"move": "face_left", **order},
                          "p2": {"move": "face_right", **order}})
        move, fire, plan, cells, then_face = self.parse(raw)
        return Decision(move, fire, plan, raw=raw, cells=cells, then_face=then_face)


def p2_decision(decision: Decision) -> Decision:
    """Prompt 1.2-joint: P2's order from the one answer for both tanks. It carries the team's plan and the answer's raw
    text; its usage and latency stay with P1's part, so nothing is counted twice. An unusable answer is unusable for both."""
    if decision.error:
        return Decision(None, None, "", error=decision.error, raw=decision.raw, model=decision.model)
    plan, _, (move, fire, cells, then_face) = parse_joint_reply(decision.raw)
    return Decision(move, fire, plan, raw=decision.raw, stop_reason=decision.stop_reason, model=decision.model,
                    cells=cells, then_face=then_face)


def message_of(decision: Decision) -> str:
    """The message in a prompt 1.2-talk answer; an unusable answer, or one without a message, says nothing."""
    if decision.error:
        return ""
    try:
        data = json.loads(decision.raw)
    except (json.JSONDecodeError, TypeError):
        return ""
    return clean_message(data.get("message")) if isinstance(data, dict) else ""


def _decide_all(seats: list[Seat], prompts: list[str], stop: threading.Event | None = None) -> list[dict[str, Any]] | None:
    """Ask every seat's model about the same frozen state, at the same time; wait for all answers.

    Returns None when `stop` is set while waiting; calls still in flight are abandoned.
    """
    holders: list[dict[str, Any]] = [{} for _ in seats]
    threads = [threading.Thread(target=ask, args=(seat.player, seat.rules, prompt, holder), daemon=True)
               for seat, prompt, holder in zip(seats, prompts, holders)]
    for thread in threads:
        thread.start()
    for thread in threads:
        while thread.is_alive():
            thread.join(0.1)
            if stop is not None and stop.is_set() and thread.is_alive():
                return None
    return holders


def _turn_part(seat: Seat, prompt: str | None, decision: Decision, action: dict[str, Any], outcome: str) -> dict[str, Any]:
    return {**({"prompt": prompt} if prompt is not None else {}), "decision": asdict(decision), "action": action,
            "outcome": outcome, **cost_field(seat)}


def run_episode(
    player: Player,
    *,
    stage: str = "1",
    seed: int = 0,
    teammate: str | None = None,
    p2: Player | None = None,
    decision_ticks: int = 12,
    max_seconds: float = 180,
    assist: bool = True,
    log_path: Path | None = None,
    log_prompts: bool = True,
    max_turns: int | None = None,
    max_cost_usd: float | None = None,
    progress_every: int = 20,
    config: dict[str, Any] | None = None,
    stop: threading.Event | None = None,
    turn_lookahead: bool = False,
    v13: bool = False,
    eagle_hints: bool = True,
    versus: bool = False,
    versus_game: str = "duel",
    collect_hit: str = "respawn",
    versus_prompt: str = VERSUS_PROMPT_VERSION,
    mirrored: bool = True,
    fair_pickups: bool = True,
    nohints: bool = False,
    ammo: int | None = None,
    fire_once: bool = False,
    still_limit: int | None = None,
    powerups_hurt: bool = False,
    still_warning: bool = True,
    talk: bool = False,
    joint: bool = False,
    armor_pair: int | None = None,
    eagle_open: list[str] | None = None,
    view_window: int | None = None,
) -> dict[str, Any]:
    """Play one stage in turn mode and return the summary. Every turn is appended to log_path as a JSON line.

    player drives P1. P2 is a second model (p2), the built-in AI (teammate="autopilot"), or absent.
    With two models, both are asked about the same state each turn and the game waits for both.
    versus (needs p2): the two models play a duel (versus.py), each reading its own view of the game; the result
    is "p1" or "p2" (the winner), "draw" or "timeout" (also a draw). versus_game "collect" plays the power-up race
    instead: the most power-ups at the time limit wins; collect_hit is what a hit does ("respawn" or "freeze").
    versus_prompt picks the duel's prompt: "versus-2" (the default), "versus-3" (adds the eagle routes) or "versus-4"
    (adds when a shot at an eagle would hit it) or "versus-5" (versus-4 without "0.0 cells" drives). mirrored (versus;
    on by default since 2026-11-03, logged) makes the
    two sides exact mirror images where the engine is not.
    nohints (prompt "1.2-nohints", one player, turn mode): v1.2 without the engine-computed hints, in every turn
    (assist off) and in the rules.
    ammo (prompt "1.2-ammo", one player, turn mode): the limited-bullets rule; the player has this many bullets for the
    stage, the rules and every turn say so, and the stage ends (result "ammo") once the last one is gone. fire_once (with
    ammo; prompt "1.2-ammo2"): each answer fires at most one bullet, and the rules say so.
    still_limit (prompt "1.2-still", one player, turn mode; still_warning=False gives prompt "1.2-still2", whose turn line
    shows only the count): standing still costs a life; a tank that hasn't moved for
    this many frames is destroyed, and the rules and every turn say so. powerups_hurt (prompt "1.2-hurt", one player,
    turn mode): a power-up that touches the tank destroys it and gives nothing; the rules say so, and the power-up routes
    are left out. The summary counts the deaths each rule caused.
    talk (prompt "1.2-talk", two LLM teammates, turn mode): each answer carries a message to the teammate, shown in its
    next turn's TEAM TALK; both players need a `schema` attribute to be given the answer format with a message.
    joint (prompt "1.2-joint", turn mode): one model (player, no p2) controls both tanks of a team; each turn it reads
    both tanks' v1.2 turn texts in one call and answers with a plan for the team and an order for each tank. The player
    needs `schema` and `parse` attributes. The log keeps the two-model format (P2's part holds P2's order, with no
    prompt, cost or usage of its own); the summary counts the calls under P1 and P2's tank under "p2".
    armor_pair (the coordination control, 18 Nov 2026; search and script players only, never a model): armor needs both
    tanks, an enemy armor tank destroyed only when both player tanks hit it within this many frames of each other (env
    armorpair.ts). The rules text is the v1.2 text, which says an armor tank takes four hits, so no model may play it:
    both players must be marked `scripted`. Logged as "armor_pair" in the config; replay passes it to the engine.
    eagle_open (the coordination control, search and script players only, never a model): the eagle's wall open on these
    sides ("top", "left", "right"; env eagleopen.ts). The v1.2 rules text says a brick wall surrounds the eagle, so both
    players must be marked `scripted`. Logged as "eagle_open" in the config; replay passes it to the engine.
    view_window (the partial view, the A3a positive control; prompt "1.2-pv", or "1.2-pv-talk" with talk): each tank sees
    enemies, bullets and power-ups only within this many cells of its tank (one of prompt.VIEW_CELLS_CANDIDATES, or
    prompt.FULL_VIEW_CELLS for the full view). v1.2's team game for two players (1.2-talk's with talk), no other change.
    Each player reads its own view (env partialview.ts), with the rules of build_rules_pv. Until the user approves the
    wording, both players must be marked `scripted`. Logged: "view_window" in the config and the summary, each player's
    "seen" (the letters of the enemies in its view), and each turn's "killed" and "on_field"; replay checks all three.
    The run ends early as "cost_limit" once the estimated spend reaches max_cost_usd, and as
    "stopped" when `stop` is set (between turns, so the log stays complete and replayable).
    """
    if versus and p2 is None:
        raise ValueError("versus mode needs a second model (p2)")
    if armor_pair is not None and (p2 is None or teammate or versus or v13 or turn_lookahead or nohints or ammo is not None
                                   or still_limit is not None or powerups_hurt or talk or joint
                                   or not (getattr(player, "scripted", False) and getattr(p2, "scripted", False))):
        raise ValueError("armor needs both tanks is for two scripted players (search or scripts) in the classic game; "
                         "the v1.2 rules text says an armor tank takes four hits, so no model may play it")
    if eagle_open is not None and (p2 is None or teammate or versus or v13 or turn_lookahead or nohints or ammo is not None
                                   or still_limit is not None or powerups_hurt or talk or joint
                                   or not (getattr(player, "scripted", False) and getattr(p2, "scripted", False))):
        raise ValueError("the eagle's open wall is for two scripted players (search or scripts) in the classic game; "
                         "the v1.2 rules text says a brick wall surrounds the eagle, so no model may play it")
    if view_window is not None:
        view_cells_checked(view_window)
        if (p2 is None or teammate or versus or v13 or turn_lookahead or nohints or not assist or ammo is not None
                or still_limit is not None or powerups_hurt or joint or armor_pair is not None or eagle_open is not None):
            raise ValueError("the partial view (prompts 1.2-pv and 1.2-pv-talk) is v1.2's team game for two players in "
                             "turn mode (1.2-talk's with talk), with no other change")
        if not (getattr(player, "scripted", False) is True and getattr(p2, "scripted", False) is True):
            raise ValueError("the partial view's wording awaits the user's OK, so only two scripted players may play it, "
                             "never a model")
    if nohints and (p2 is not None or teammate or versus or v13 or turn_lookahead):
        raise ValueError("prompt 1.2-nohints is v1.2 without hints: one player, no v1.3 additions")
    if ammo is not None and (p2 is not None or teammate or versus or v13 or turn_lookahead or nohints):
        raise ValueError("prompt 1.2-ammo is v1.2 with limited bullets: one player, no other prompt changes")
    if not still_warning and still_limit is None:
        raise ValueError("the count-only turn line (prompt 1.2-still2) goes with standing still costing a life (still_limit)")
    if fire_once and ammo is None:
        raise ValueError("one bullet an answer (prompt 1.2-ammo2) goes with the limited-bullets rule (ammo)")
    rule = still_limit is not None or powerups_hurt
    if rule and (p2 is not None or teammate or versus or v13 or turn_lookahead or nohints or ammo is not None
                 or (still_limit is not None and powerups_hurt)):
        raise ValueError("prompts 1.2-still and 1.2-hurt are v1.2 with one rule each: one player, no other prompt changes")
    if talk and (p2 is None or teammate or versus or v13 or turn_lookahead or nohints or ammo is not None or rule):
        raise ValueError("prompt 1.2-talk is v1.2 for two LLM teammates who talk: turn mode, no other prompt changes")
    if joint and (p2 is not None or teammate or versus or v13 or turn_lookahead or nohints or ammo is not None or rule
                  or talk):
        raise ValueError("prompt 1.2-joint is v1.2 for one model controlling both tanks: turn mode, no other prompt changes")
    if nohints:
        assist = False
    models = [player] + ([p2] if p2 is not None else [])
    players = ["agent", "agent"] if p2 is not None or joint else ["agent"] + ([teammate] if teammate else [])
    two = len(players) == 2
    turn_lookahead = turn_lookahead or v13  # v1.3 includes v1.3a
    collect = versus and versus_game == "collect"
    if collect:
        rules = build_collect_rules(decision_ticks, max_seconds, collect_hit)
        seats = [Seat(slot, model, rules) for slot, model in enumerate(models)]
    elif versus:
        seats = [Seat(slot, model, build_versus_rules(decision_ticks, max_seconds, versus_prompt))
                 for slot, model in enumerate(models)]
    elif nohints:
        seats = [Seat(0, player, build_rules_without_hints(decision_ticks))]
    elif ammo is not None:
        seats = [Seat(0, player, build_rules_ammo(decision_ticks, ammo, once=fire_once))]
    elif still_limit is not None:
        seats = [Seat(0, player, build_rules_still(decision_ticks, still_limit))]
    elif powerups_hurt:
        seats = [Seat(0, player, build_rules_hurt(decision_ticks))]
    elif talk:
        for model in models:
            if not hasattr(model, "schema"):
                raise ValueError(f"prompt 1.2-talk needs players that take the answer format; {model.model} doesn't")
            model.schema = TALK_SCHEMA
        seats = [Seat(slot, model, build_rules_pv(decision_ticks, slot, view_window, talk=True) if view_window is not None
                      else build_rules_talk(decision_ticks, slot)) for slot, model in enumerate(models)]
    elif view_window is not None:
        seats = [Seat(slot, model, build_rules_pv(decision_ticks, slot, view_window)) for slot, model in enumerate(models)]
    elif joint:
        if not (hasattr(player, "schema") and hasattr(player, "parse")):
            raise ValueError(f"prompt 1.2-joint needs a player that takes the two-tank answer format; {player.model} doesn't")
        player.schema, player.parse = JOINT_SCHEMA, parse_joint_as_p1
        rules = build_rules_joint(decision_ticks)
        # One model: seat 0 makes the calls and counts them; seat 1 keeps P2's memory and deaths.
        seats = [Seat(0, player, rules), Seat(1, player, rules)]
    else:
        seats = [Seat(slot, model, build_rules(decision_ticks, two_players=two, slot=slot, turn_lookahead=turn_lookahead,
                                               v13=v13, eagle_hints=eagle_hints))
                 for slot, model in enumerate(models)]
    log = log_path.open("w", encoding="utf-8") if log_path else None

    def write(record: dict[str, Any]) -> None:
        if log:
            log.write(json.dumps(record) + "\n")
            log.flush()

    result, api_error = None, None
    started = time.monotonic()
    write({"type": "config", "mode": "turn", "provider": getattr(player, "provider", None), "model": player.model,
           **({"p2": {"provider": getattr(p2, "provider", None), "model": p2.model}} if p2 is not None else {}),
           "stage": str(stage), "seed": seed, "players": players, "decision_ticks": decision_ticks,
           "max_seconds": max_seconds, "assist": assist, **({"turn_lookahead": True} if turn_lookahead else {}),
           **({"prompt_version": "1.3" if eagle_hints else "1.3b"} if v13 else {}),
           **({"prompt_version": "1.2-nohints"} if nohints else {}),
           **({"prompt_version": "1.2-ammo2" if fire_once else "1.2-ammo", "ammo": ammo} if ammo is not None else {}),
           **({"fire_once": True} if fire_once else {}),
           **({"prompt_version": "1.2-still" if still_warning else "1.2-still2", "still_limit": still_limit} if still_limit is not None else {}),
           **({"prompt_version": "1.2-hurt", "powerups_hurt": True} if powerups_hurt else {}),
           **({"armor_pair": armor_pair} if armor_pair is not None else {}),
           **({"eagle_open": list(eagle_open)} if eagle_open is not None else {}),
           **({"prompt_version": TALK_PROMPT_VERSION, "talk": True} if talk else {}),
           **({"prompt_version": PV_TALK_PROMPT_VERSION if talk else PV_PROMPT_VERSION, "view_window": view_window}
              if view_window is not None else {}),
           **({"prompt_version": JOINT_PROMPT_VERSION, "joint": True,
               "p2": {"provider": getattr(player, "provider", None), "model": player.model}} if joint else {}),
           **({"versus": True, "prompt_version": versus_prompt} if versus and not collect else {}),
           **({"mirrored": mirrored} if versus else {}),
           **({"fair_pickups": fair_pickups} if versus and mirrored else {}),
           **({"versus": True, "versus_game": "collect", "collect_hit": collect_hit, "prompt_version": COLLECT_PROMPT_VERSION}
              if collect else {}),
           **(config or {}), "system": seats[0].rules,
           **({"p2_system": seats[1].rules} if len(seats) == 2 and not joint else {})})

    with BattleCityEnv() as env:
        obs, _ = env.reset(stage=stage, seed=seed, players=players, ticks_per_step=decision_ticks,
                           max_ticks=int(max_seconds * 60), text=False, versus=versus, versus_game=versus_game,
                           collect_hit=collect_hit, base_routes=versus and not collect and versus_prompt in ROUTE_PROMPTS,
                           hit_times=versus and not collect and versus_prompt in HIT_TIME_PROMPTS, mirrored=versus and mirrored,
                           fair_pickups=versus and mirrored and fair_pickups, ammo=ammo, fire_once=fire_once,
                           still_limit=still_limit, powerups_hurt=powerups_hurt, armor_pair=armor_pair,
                           eagle_open=eagle_open, view_window=view_window)
        labels = Labels()  # shared, so an enemy has the same letter in both players' prompts
        turn = 0
        rule_deaths = 0  # deaths caused by standing still or by a power-up (prompts 1.2-still, 1.2-hurt)
        said: list[tuple[int, int, str]] = []  # prompt 1.2-talk: (turn sent, sender's slot, message), oldest first
        team_plan = ""  # prompt 1.2-joint: the plan for both tanks from the last usable answer
        while True:
            if stop is not None and stop.is_set():
                result = "stopped"
                break
            turn += 1
            if versus:
                # Each reads its own view (P2's turned 180 degrees), with the times each side was destroyed.
                prompts = [render_versus_turn(obs["views"][seat.slot], turn, seat.memory, decision_ticks, max_seconds,
                                              destroyed=(seat.deaths, seats[1 - seat.slot].deaths), game=versus_game,
                                              version=versus_prompt, hit=collect_hit)
                           for seat in seats]
            else:
                # The partial view: each player reads its own view; the global observation would show every tank.
                prompts = [render_turn(obs["views"][seat.slot] if view_window is not None else obs, turn, seat.memory, labels,
                                       decision_ticks, max_seconds, assist, slot=seat.slot, deaths=seat.deaths,
                                       turn_lookahead=turn_lookahead, v13=v13, eagle_hints=eagle_hints,
                                       still_warning=still_warning)
                           for seat in seats]
                if talk:
                    prompts = [add_talk(prompt, talk_block(said, seat.slot)) for prompt, seat in zip(prompts, seats)]
                if joint:
                    prompts = [joint_turn(prompts, team_plan)]
            holders = _decide_all(seats[:1] if joint else seats, prompts, stop)
            if holders is None:
                result = "stopped"
                break
            failed = [(seat, h["error"]) for seat, h in zip(seats, holders) if "error" in h]
            if failed:
                seat, error = failed[0]
                api_error = f"{seat.name}: {type(error).__name__}: {error}"
                result = "error"
                write({"type": "error", "turn": turn, "player": seat.slot, "error": api_error})
                break
            decisions: list[Decision] = [h["decision"] for h in holders]
            if joint:
                decisions.append(p2_decision(decisions[0]))
                prompts.append(None)  # the one text is logged with P1's part
            messages = [message_of(d) for d in decisions] if talk else []
            moves = [d.move or "stop" for d in decisions]
            fires = [bool(d.fire) for d in decisions]
            actions = [to_env_action(m, f, d.cells, d.then_face) for m, f, d in zip(moves, fires, decisions)]
            if versus:
                actions[1] = turn_action(actions[1])  # P2 answered in its turned view
            for seat, decision in zip(seats[:1] if joint else seats, decisions):
                seat.count(decision)
            next_obs, reward, terminated, truncated, info = env.step(actions)
            parts = []
            for seat, decision, move, fire, action, prompt in zip(seats, decisions, moves, fires, actions, prompts):
                if versus:
                    events = [info["events"][seat.slot], info["events"][1 - seat.slot]]
                    outcome = versus_outcome(obs["views"][seat.slot], next_obs["views"][seat.slot], move, fire, events,
                                             cells=decision.cells, then_face=decision.then_face, game=versus_game)
                elif view_window is not None:
                    outcome = describe_outcome(obs["views"][seat.slot], next_obs["views"][seat.slot], move, fire, info,
                                               slot=seat.slot, cells=decision.cells, then_face=decision.then_face)
                else:
                    outcome = describe_outcome(obs, next_obs, move, fire, info, slot=seat.slot, cells=decision.cells,
                                               then_face=decision.then_face)
                if decision.error:
                    outcome = f"YOUR REPLY WAS UNUSABLE ({decision.error}), so you stood still; {outcome}"
                # Prompt 1.2-joint: each tank's memory keeps its own turns; the team's plan is kept once, below.
                seat.memory.record(turn, move, fire, "" if joint else decision.plan or seat.memory.plan, outcome,
                                   decision.cells, decision.then_face)
                seat.deaths += info["events"][seat.slot]["deaths"]
                rule_deaths += info["events"][seat.slot].get("stillDeaths", 0) + info["events"][seat.slot].get("pickupDeaths", 0)
                parts.append(_turn_part(seat, prompt if log_prompts else None, decision, action, outcome))
                if view_window is not None:
                    parts[-1]["seen"] = seen_letters(obs["views"][seat.slot], labels)
            if joint:
                team_plan = decisions[0].plan or team_plan
            if talk:
                for part, seat, message in zip(parts, seats, messages):
                    part["message"] = message
                    if message:
                        said.append((turn, seat.slot, message))
            # The viewer replays the actions and compares against this, so a mismatch is visible.
            record = {"type": "turn", "turn": turn, "tick": obs["tick"], **parts[0], "reward": reward,
                      "result": info["result"], "after": state_of(next_obs)}
            if view_window is not None:
                # The enemies destroyed in the step, and the enemies on the field at the state the players read.
                record["killed"] = killed_records(info["killed"], next_obs["views"][0]["view"]["entered"], labels)
                record["on_field"] = obs["views"][0]["view"]["onField"]
            if len(parts) == 2:
                record["p2"] = parts[1]
                record["actions"] = actions
            write(record)
            obs = next_obs
            if progress_every and turn % progress_every == 0:
                tokens = [seat.tokens for seat in seats]
                print(f"turn {turn}: t={obs['tick'] / 60:.0f}s score={'/'.join(str(p['score']) for p in obs['players'])} "
                      f"kills={sum(sum(p['kills'].values()) for p in obs['players'])} "
                      f"tokens in/out={sum(t['input_tokens'] for t in tokens)}/{sum(t['output_tokens'] for t in tokens)}",
                      file=sys.stderr, flush=True)
            if terminated or truncated:
                result = info["result"]
                break
            if any(seat.invalid_streak >= MAX_CONSECUTIVE_INVALID for seat in seats):
                result = "invalid"
                break
            if max_cost_usd is not None and known_cost(seats) >= max_cost_usd:
                result = "cost_limit"
                break
            if max_turns is not None and turn >= max_turns:
                result = "turn_limit"
                break

    summary = episode_summary(
        seats, obs, mode="turn", stage=str(stage), seed=seed, players=players, decision_ticks=decision_ticks,
        assist=assist, result=result, won=result == "won", game_seconds=round(obs["tick"] / 60, 1),
        wall_seconds=round(time.monotonic() - started, 1), api_error=api_error,
        **({"versus": True, "winner": result if result in ("p1", "p2") else None,
            "eagles": {"p1": obs["eagle"]["broken"], "p2": obs["topEagle"]["broken"]}} if versus and not collect else {}),
        **({"versus": True, "versus_game": "collect", "winner": result if result in ("p1", "p2") else None,
            "collected": obs.get("collected") or [0, 0]} if collect else {}),
        **({"ammo": ammo, "bullets_left": obs["players"][0].get("bulletsLeft")} if ammo is not None else {}),
        **({"still_limit": still_limit, "still_deaths": rule_deaths} if still_limit is not None else {}),
        **({"powerups_hurt": True, "pickup_deaths": rule_deaths} if powerups_hurt else {}),
        **({"joint": True} if joint else {}),
        **({"armor_pair": armor_pair, "armor_pair_kills": obs.get("armorPairKills")} if armor_pair is not None else {}),
        **({"eagle_open": list(eagle_open)} if eagle_open is not None else {}),
        **({"view_window": view_window} if view_window is not None else {}),
    )
    write(summary)
    if log:
        log.close()
    return summary


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(
        description="Let an LLM play one Battle City stage. Settings come from --config (a TOML file, see configs/) "
        "and these flags; a flag overrides the file."
    )
    parser.add_argument("--config", help="TOML file with [run], [p1] and optional [p2] settings")
    parser.add_argument("--mode", choices=["turn", "realtime"],
                        help="turn (default): the game waits for each answer; realtime: the game keeps running")
    parser.add_argument("--speed", type=float, help="realtime: game speed, 1 = normal (60 frames per second)")
    parser.add_argument("--while-thinking", choices=["hold", "stop"],
                        help="realtime: keep the last keys until the next answer (hold, default), "
                        "or stand still after --decision-ticks frames (stop)")
    parser.add_argument("--provider", help="anthropic (default) or openai (also OpenAI-compatible servers)")
    parser.add_argument("--model", help=f"model id (default for anthropic: {DEFAULT_MODEL})")
    parser.add_argument("--stage")
    parser.add_argument("--seed", type=int)
    parser.add_argument("--teammate", choices=["autopilot"], help="add the built-in AI as P2")
    parser.add_argument("--p2-provider", help="a second model as P2: anthropic or openai (autopilot = the built-in AI)")
    parser.add_argument("--p2-model", help="P2's model id (P2's other options come from [p2] in --config)")
    parser.add_argument("--decision-ticks", type=int,
                        help="frames per turn (default 12 = 200 ms); realtime: how long an order lasts with --while-thinking stop")
    parser.add_argument("--max-seconds", type=float, help="game-time limit for the stage (default 180)")
    parser.add_argument("--max-turns", type=int, help="stop after this many model answers")
    parser.add_argument("--max-cost", type=float, dest="max_cost_usd",
                        help="stop once the estimated spend reaches this many US dollars (models with a known price)")
    parser.add_argument("--effort", help="anthropic: low | medium | high | xhigh | max, or 'default' to omit")
    parser.add_argument("--fallbacks", choices=["auto", "on", "off"], help="anthropic: server-side refusal fallbacks")
    parser.add_argument("--thinking-summary", action="store_const", const=True, help="anthropic: log a reasoning summary")
    parser.add_argument("--base-url", help="openai: server address, e.g. http://localhost:11434/v1 for a local server")
    parser.add_argument("--json-mode", choices=["schema", "object", "none"], help="openai: how strictly to ask for JSON")
    parser.add_argument("--no-assist", action="store_const", const=False, dest="assist",
                        help="omit the engine-computed LINES OF FIRE and DANGER")
    parser.add_argument("--no-log-prompts", action="store_const", const=False, dest="log_prompts",
                        help="don't store each turn's prompt in the log")
    parser.add_argument("--out", default=str(RUNS_DIR), help="directory for the turn log (default: runs/ at the repo root)")
    parser.add_argument("--log-name", help="file name for the log in --out, e.g. my-run.jsonl (default: time, models, mode, stage)")
    parser.add_argument("--series", metavar="ID:GAME:GAMES",
                        help="tag the log as game GAME of GAMES in series ID (the launcher's games in a row)")
    parser.add_argument("--print-prompt", action="store_true", help="print the rules and the first turn, then exit")
    parser.add_argument("--dry-run", action="store_true", help="play with a stand-in that never moves (no API)")
    args = parser.parse_args(argv)

    try:
        settings = load_settings(args.config, vars(args))
    except (OSError, ValueError) as error:
        print(f"settings error: {error}", file=sys.stderr)
        return 2
    series = None
    if args.series is not None:
        m = SERIES.fullmatch(args.series)
        if m is None or not 1 <= int(m.group(2)) <= int(m.group(3)) <= 100:
            parser.error(f"--series must look like ID:GAME:GAMES with 1 <= GAME <= GAMES <= 100, got {args.series!r}")
        series = {"id": m.group(1), "game": int(m.group(2)), "games": int(m.group(3))}
    if args.log_name is not None and not LOG_NAME.fullmatch(args.log_name):
        print("settings error: --log-name may use only letters, digits, '_', '.' and '-', and must end in .jsonl",
              file=sys.stderr)
        return 2
    joint = settings.prompt_version == JOINT_PROMPT_VERSION  # one model, both tanks
    if settings.teammate == "llm" or joint:
        players = ["agent", "agent"]
    else:
        players = ["agent"] + ([settings.teammate] if settings.teammate else [])
    two = len(players) == 2
    slots = range(len(settings.llm_specs))

    realtime = settings.mode == "realtime"
    if args.print_prompt and settings.versus:
        with BattleCityEnv() as env:
            obs, _ = env.reset(stage=settings.stage, seed=settings.seed, players=players,
                               ticks_per_step=settings.decision_ticks, text=False, versus=True,
                               versus_game=settings.versus_game, collect_hit=settings.collect_hit,
                               base_routes=settings.versus_prompt in ROUTE_PROMPTS,
                               hit_times=settings.versus_prompt in HIT_TIME_PROMPTS, mirrored=settings.mirrored,
                               fair_pickups=settings.mirrored and settings.fair_pickups)
        print("=== RULES (THE SAME FOR BOTH PLAYERS) ===")
        print(build_collect_rules(settings.decision_ticks, settings.max_seconds, settings.collect_hit)
              if settings.versus_game == "collect"
              else build_versus_rules(settings.decision_ticks, settings.max_seconds, settings.versus_prompt))
        for slot in slots:
            print(f"\n=== P{slot + 1}'S FIRST TURN ===")
            print(render_versus_turn(obs["views"][slot], 1, Memory(), settings.decision_ticks, settings.max_seconds,
                                     game=settings.versus_game, version=settings.versus_prompt, hit=settings.collect_hit))
        return 0
    v13 = settings.prompt_version in V13_VERSIONS
    nohints = settings.prompt_version == "1.2-nohints"
    noadvice = settings.prompt_version == "1.2-noadvice"
    fire_once = settings.prompt_version == "1.2-ammo2"
    still_limit = STILL_LIMIT_FRAMES if settings.prompt_version in ("1.2-still", "1.2-still2") else None
    still_warning = settings.prompt_version != "1.2-still2"
    powerups_hurt = settings.prompt_version == "1.2-hurt"
    talk = settings.prompt_version == TALK_PROMPT_VERSION
    if args.print_prompt:
        with BattleCityEnv() as env:
            obs, _ = env.reset(stage=settings.stage, seed=settings.seed, players=players,
                               ticks_per_step=settings.decision_ticks, text=False, ammo=settings.ammo, fire_once=fire_once,
                               still_limit=still_limit, powerups_hurt=powerups_hurt)
        if joint:
            print("=" * 30 + " SYSTEM PROMPT (ONE MODEL, BOTH TANKS) " + "=" * 30)
            print(build_rules_joint(settings.decision_ticks))
            print("=" * 30 + " TURN 1 " + "=" * 30)
            labels = Labels()
            print(joint_turn([render_turn(obs, 1, Memory(), labels, settings.decision_ticks, settings.max_seconds,
                                          settings.assist, slot=slot, deaths=0) for slot in (0, 1)], ""))
            return 0
        for slot in slots:
            who = f"P{slot + 1}'S " if len(slots) == 2 else ""
            print("=" * 30 + f" {who}SYSTEM PROMPT " + "=" * 30)
            print(build_rules_talk(settings.decision_ticks, slot) if talk else
                  build_rules_ammo(settings.decision_ticks, settings.ammo, once=fire_once) if settings.ammo is not None else
                  build_rules_still(settings.decision_ticks, still_limit) if still_limit is not None else
                  build_rules_hurt(settings.decision_ticks) if powerups_hurt else
                  build_rules_without_hints(settings.decision_ticks) if nohints and not realtime else
                  build_rules_without_advice(settings.decision_ticks, settings.speed, settings.while_thinking) if noadvice else
                  build_rules(settings.decision_ticks, two_players=two, realtime=realtime, speed=settings.speed,
                              turn_lookahead=(settings.turn_lookahead or v13) and not realtime,
                              v13=v13 and not realtime,
                              eagle_hints=settings.prompt_version != "1.3b",
                              while_thinking=settings.while_thinking, slot=slot))
            print("=" * 30 + f" {who}TURN 1 " + "=" * 30)
            if realtime:
                note, frames = realtime_note([], settings.speed, "nothing yet (standing still)")
                print(render_turn(obs, 1, Memory(), Labels(), frames, settings.max_seconds, settings.assist,
                                  realtime_note=note, slot=slot, deaths=0, lookahead=True))
            else:
                first = render_turn(obs, 1, Memory(), Labels(), settings.decision_ticks, settings.max_seconds,
                                    settings.assist and not nohints, slot=slot, deaths=0,
                                    turn_lookahead=settings.turn_lookahead or v13,
                                    v13=v13, eagle_hints=settings.prompt_version != "1.3b", still_warning=still_warning)
                print(add_talk(first, talk_block([], slot)) if talk else first)
        return 0

    if args.dry_run:
        # In real time the stand-in takes 1 s per answer, like a fast model, so the game visibly runs on.
        models: list[Player] = ([TalkingIdlePlayer(f"P{slot + 1}") for slot in slots] if talk else
                                [JointIdlePlayer()] if joint else
                                [IdlePlayer(delay_s=1.0 if realtime else 0.0) for _ in slots])
    else:
        # A .env in the current folder or the repo root can hold API keys; real environment variables win.
        for env_file in dict.fromkeys([Path.cwd() / ".env", REPO_ROOT / ".env"]):
            if env_file.is_file():
                names = load_env_file(env_file)
                if names:
                    print(f"loaded {', '.join(names)} from {env_file}", file=sys.stderr)
        for slot, spec in zip(slots, settings.llm_specs):
            problem = missing_key_message(spec)
            if problem:
                print(f"P{slot + 1}: {problem} Put it in a .env file at the repo root ({REPO_ROOT / '.env'}; "
                      "see .env.example) or export it in your shell.", file=sys.stderr)
                return 2
        models = [make_player(spec) for spec in settings.llm_specs]
    player, p2 = models[0], (models[1] if len(models) == 2 else None)
    out = Path(args.out)
    out.mkdir(parents=True, exist_ok=True)
    stamp = datetime.now(timezone.utc).strftime("%Y%m%dT%H%M%SZ")
    # Model ids can contain "/" (e.g. hosted routers); keep file names to letters, digits, "-", "_" and ".".
    # Two models: "<p1>_and_<p2>". The viewer only opens names made of letters, digits, "_", "." and "-".
    name = re.sub(r"[^\w.-]", "_", "_and_".join(f"{getattr(m, 'provider', 'unknown')}-{m.model}" for m in models))
    log_path = out / (args.log_name or f"{stamp}_{name}_{settings.mode}_stage{settings.stage}_seed{settings.seed}.jsonl")
    if settings.max_cost_usd is not None:
        unpriced = sorted({m.model for m in models if price_of(m.model) is None})
        if unpriced and not args.dry_run:
            print(f"note: the spending cap can't see the cost of {', '.join(unpriced)} (no known price); "
                  "use --max-turns to limit it", file=sys.stderr)
    # Ctrl+C, the launcher's Stop button (SIGINT) or SIGTERM ends the game between turns, so the log
    # gets its summary and still replays. Another one 2 s or more later quits at once; one sooner is
    # the same request arriving twice (Ctrl+C in ./play reaches both us and the launcher, which passes it on).
    stop = threading.Event()
    first_stop: list[float] = []

    def request_stop(signum: int, frame: Any) -> None:
        if stop.is_set():
            if time.monotonic() - first_stop[0] >= 2:
                raise KeyboardInterrupt
            return
        first_stop.append(time.monotonic())
        stop.set()
        try:
            print("stopping: finishing the log...", file=sys.stderr, flush=True)
        except OSError:
            pass  # the launcher that was reading our output has already quit

    on_main_thread = threading.current_thread() is threading.main_thread()  # signal handlers need it
    previous = {sig: signal.signal(sig, request_stop) for sig in (signal.SIGINT, signal.SIGTERM)} if on_main_thread else {}
    common = dict(
        stage=settings.stage, seed=settings.seed, p2=p2,
        teammate=settings.teammate if settings.teammate == "autopilot" else None,
        decision_ticks=settings.decision_ticks, max_seconds=settings.max_seconds, assist=settings.assist,
        log_path=log_path, log_prompts=settings.log_prompts, max_turns=settings.max_turns,
        max_cost_usd=settings.max_cost_usd, stop=stop,
        config={**({} if args.dry_run else {"options": settings.p1.options,
                                             **({"p2_options": settings.p2.options} if settings.p2 else {})}),
                **({"series": series} if series else {})} or None,
    )
    try:
        if realtime:
            print(f"real time at {settings.speed:g}x: the game runs on while the model thinks (log: {log_path})",
                  file=sys.stderr)
            summary = run_realtime_episode(player, speed=settings.speed, while_thinking=settings.while_thinking,
                                           noadvice=noadvice, **common)
        else:
            summary = run_episode(player, turn_lookahead=settings.turn_lookahead, v13=v13, nohints=nohints,
                                  eagle_hints=settings.prompt_version != "1.3b", versus=settings.versus,
                                  versus_game=settings.versus_game, collect_hit=settings.collect_hit,
                                  versus_prompt=settings.versus_prompt, mirrored=settings.mirrored,
                                  fair_pickups=settings.fair_pickups, ammo=settings.ammo, fire_once=fire_once,
                                  still_limit=still_limit, powerups_hurt=powerups_hurt, still_warning=still_warning,
                                  talk=talk, joint=joint, **common)
    finally:
        for sig, handler in previous.items():
            signal.signal(sig, handler)
    print(json.dumps(summary, indent=2))
    print(f"log: {log_path}", file=sys.stderr)
    return 0 if summary["result"] not in ("error", "invalid") else 1


if __name__ == "__main__":
    sys.exit(main())
