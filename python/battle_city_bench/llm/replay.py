"""Check a run log by replaying it: the engine is deterministic, so replaying the logged actions must
reproduce every checkpoint the log recorded.

    python -m battle_city_bench.llm.replay runs/<name>.jsonl     # prints problems; exit code 1 if any

The browser viewer (env/viewer/main.ts) does the same check while it draws the game; keep the two in
step. Every log format ever written must keep verifying; python/tests/fixtures/logs/ holds one log
of each, and python/tests/test_logs.py replays them all.

Log formats, oldest first (fields not listed are the same as the next format):
- v1 turn mode (before commit b6aad0e): no checkpoints, so it can be replayed but not checked.
- v2 turn mode (b6aad0e to c8d0736): no "mode" in the config; each turn has "after".
- v3 real time (4b90056): "input" and "turn" records have no "player" (it means P1).
- v4 current: "mode" always set; two-model logs add "actions" and "p2" (turn mode) or "player"
  (real time); checkpoints may include "p2" and "p2_score". Later v4 logs also carry an estimated
  "cost_usd" per answer (turn parts and real-time turn records; null when the price is unknown),
  "cost_usd" / "total_cost_usd" in the summary, and the results "stopped" and "cost_limit". None
  of these affect replay. The limited-bullets rule (prompt "1.2-ammo") adds "ammo" to the config, which
  replay passes to the engine, and the result "ammo"; prompt "1.2-ammo2" also adds "fire_once": true (one bullet an answer).
  Standing still costs a life (prompt "1.2-still") adds "still_limit" (frames) to the config, and power-ups hurt
  (prompt "1.2-hurt") adds "powerups_hurt": true; replay passes both to the engine. Their summaries count the deaths
  the rule caused ("still_deaths", "pickup_deaths"). Armor needs both tanks (the coordination control, search and script
  players only) adds "armor_pair" (frames) to the config, and the eagle's open wall adds "eagle_open" (its open sides);
  replay passes both to the engine. A person's game from the play-it-yourself page (env/viewer/human-game.ts) is
  a v4 log of either mode with provider "human"; in real time each key change is an "input" with
  "source": "human", and a "turn" record at the same frame carries the checkpoint.
  The partial view (prompts "1.2-pv" and "1.2-pv-talk", script players only; env partialview.ts) adds "view_window"
  (cells) to the config and the summary, which replay passes to the engine; each player's part of a turn record adds
  "seen" (the letters of the enemies in its view at the state it read), and each turn record adds "killed" (the enemies
  destroyed in the step: id, letter, the slot credited or null, and "bullet" or "grenade") and "on_field" (the enemies on
  the field at that state, seen or not). The checkpoint ("after") is unchanged. The window does not change the game, so
  the checkpoints verify either way; for these logs the replay also recomputes "seen", "killed" and "on_field" and
  reports any difference.
"""

from __future__ import annotations

import json
import sys
from pathlib import Path
from typing import Any

from ..env import BattleCityEnv
from .prompt import Labels, killed_records, seen_letters
from .seats import same_state, state_of

NO_CHECKPOINTS = "the log has no checkpoints (written before they were added), so it was replayed but not checked"


def _records(path: str | Path) -> list[dict[str, Any]]:
    return [json.loads(line) for line in Path(path).read_text(encoding="utf-8").splitlines() if line.strip()]


def _reset(env: BattleCityEnv, config: dict[str, Any], ticks_per_step: int) -> dict[str, Any]:
    obs, _ = env.reset(stage=config["stage"], seed=config["seed"], players=config.get("players", ["agent"]),
                       ticks_per_step=ticks_per_step, max_ticks=int(config.get("max_seconds", 180) * 60), text=False,
                       versus=bool(config.get("versus")), versus_game=config.get("versus_game", "duel"),
                       collect_hit=config.get("collect_hit", "respawn"), mirrored=bool(config.get("mirrored", False)),
                       fair_pickups=bool(config.get("fair_pickups", False)),
                       arena={**config["arena"], "views": False} if config.get("arena") else None, ammo=config.get("ammo"),
                       fire_once=config.get("fire_once") is True, still_limit=config.get("still_limit"),
                       powerups_hurt=config.get("powerups_hurt") is True, armor_pair=config.get("armor_pair"),
                       eagle_open=config.get("eagle_open"), view_window=config.get("view_window"))
    return obs


def verify_log(path: str | Path) -> list[str]:
    """Replay a run log of either mode and return the mismatches; an empty list means it reproduced exactly."""
    records = _records(path)
    config = next(r for r in records if r["type"] == "config")
    if config.get("mode", "turn") == "realtime":
        return _verify_realtime(records, config)
    return _verify_turns(records, config)


def _verify_turns(records: list[dict[str, Any]], config: dict[str, Any]) -> list[str]:
    # An arena game's turn records come one per player; its "step" records hold every action.
    turns = [r for r in records if r["type"] == ("step" if config.get("arena") else "turn")]
    problems: list[str] = []
    partial = config.get("view_window") is not None
    labels = Labels()
    with BattleCityEnv() as env:
        obs = _reset(env, config, config.get("decision_ticks", 12))
        over = False
        for turn in turns:
            if over:
                problems.append(f"the game ended before turn {turn['turn']}, but the log continues")
                break
            if partial:
                problems += _check_seen(turn, obs, labels)
            obs, _, terminated, truncated, info = env.step(turn.get("actions") or [turn["action"]])
            over = terminated or truncated
            expected = turn.get("after")
            if expected is not None and not same_state(expected, state_of(obs)):
                problems.append(f"turn {turn['turn']}: logged {expected}, replay {state_of(obs)}")
            if partial:
                killed = killed_records(info["killed"], obs["views"][0]["view"]["entered"], labels)
                if turn.get("killed") != killed:
                    problems.append(f"turn {turn['turn']}: logged killed {turn.get('killed')}, replay {killed}")
    if turns and not any("after" in t for t in turns):
        problems.append(NO_CHECKPOINTS)
    return problems


def _check_seen(turn: dict[str, Any], obs: dict[str, Any], labels: Labels) -> list[str]:
    """The partial view: each player's "seen" and the turn's "on_field", recomputed from the state the players read."""
    problems = []
    parts = [turn] + ([turn["p2"]] if "p2" in turn else [])
    for slot, part in enumerate(parts):
        seen = seen_letters(obs["views"][slot], labels)
        if part.get("seen") != seen:
            problems.append(f"turn {turn['turn']}: P{slot + 1} logged seen {part.get('seen')}, replay {seen}")
    on_field = obs["views"][0]["view"]["onField"]
    if turn.get("on_field") != on_field:
        problems.append(f"turn {turn['turn']}: logged on_field {turn.get('on_field')}, replay {on_field}")
    return problems


def _verify_realtime(records: list[dict[str, Any]], config: dict[str, Any]) -> list[str]:
    agent_slots = [slot for slot, pilot in enumerate(config["players"]) if pilot == "agent"]
    checks = {r["tick"]: r["at"] for r in records if r["type"] == "turn"}
    inputs: dict[int, dict[int, dict[str, Any]]] = {}
    for r in records:
        if r["type"] == "input":
            inputs.setdefault(r["tick"], {})[r.get("player", 0)] = r["action"]
    summary = next((r for r in records if r["type"] == "summary"), None)
    end = summary["end_tick"] if summary else max([*checks, *inputs, 0])
    problems: list[str] = []
    with BattleCityEnv() as env:
        obs = _reset(env, config, 1)
        keep = [None] * len(agent_slots)
        over = False
        for tick in sorted({*checks, *inputs}):
            if tick > obs["tick"] and not over:
                obs, _, terminated, truncated, _ = env.step(keep, ticks=tick - obs["tick"])
                over = terminated or truncated
            if obs["tick"] != tick:
                problems.append(f"the game ended at frame {obs['tick']}, but the log continues to frame {tick}")
                break
            if tick in checks and not same_state(checks[tick], state_of(obs)):
                problems.append(f"frame {tick}: logged {checks[tick]}, replay {state_of(obs)}")
            if tick in inputs:
                obs, _, terminated, truncated, _ = env.step([inputs[tick].get(slot) for slot in agent_slots], ticks=1)
                over = terminated or truncated
        if end > obs["tick"] and not over:
            obs, *_ = env.step(keep, ticks=end - obs["tick"])
        if summary is not None and obs["tick"] != end:
            problems.append(f"the replay ended at frame {obs['tick']}, the run at frame {end}")
    return problems


def main(argv: list[str] | None = None) -> int:
    paths = argv if argv is not None else sys.argv[1:]
    if not paths:
        print("usage: python -m battle_city_bench.llm.replay <run.jsonl>...", file=sys.stderr)
        return 2
    failed = False
    for path in paths:
        problems = verify_log(path)
        mismatches = [p for p in problems if p != NO_CHECKPOINTS]
        failed |= bool(mismatches)
        print(f"{path}: {'reproduced exactly' if not problems else '; '.join(problems)}")
    return 1 if failed else 0


if __name__ == "__main__":
    sys.exit(main())
