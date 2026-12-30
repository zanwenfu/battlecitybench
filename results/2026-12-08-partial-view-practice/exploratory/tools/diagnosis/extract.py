"""Replay practice logs through the diagnosis server and write, per game, every player-tank death and every lost
eagle with what each tank could see in the turns before. Read-only on the logs; no game is played (the replay repeats
the logged actions and must match every logged checkpoint, or the game is flagged).

usage: python3 -I -B extract.py SERVER OUT_DIR LOG [LOG ...]
"""
from __future__ import annotations

import json
import re
import sys
import time
from pathlib import Path

REPO = Path("${BCB_REPO}")
sys.path.insert(0, str(REPO / "python"))
sys.dont_write_bytecode = True

from battle_city_bench.env import BattleCityEnv  # noqa: E402
from battle_city_bench.llm.replay import _reset  # noqa: E402
from battle_city_bench.llm.seats import same_state, state_of  # noqa: E402

LAGS = 6  # states kept: the decision turn of the event and the 5 before it
LETTER_RE = re.compile(r"(?:seen: |; )([A-Z]+) row ")


def letters_in(message: str) -> list[str]:
    return LETTER_RE.findall(message or "")


def compact(obs: dict, rec: dict) -> dict:
    """What we need of the state the players read at one turn."""
    slot_of = {p.get("tankId"): s for s, p in enumerate(obs["players"]) if p.get("tankId") is not None}
    players = {}
    for t in obs["tanks"]:
        if t["side"] == "player" and t["id"] in slot_of:
            players[slot_of[t["id"]]] = (t["x"], t["y"])
    return {
        "turn": rec["turn"],
        "tick": obs["tick"],
        "seen": [list(rec["seen"]), list(rec["p2"]["seen"])],
        "msg": [rec.get("message") or "", rec["p2"].get("message") or ""],  # written at this turn, read next turn
        "enemies": {t["id"]: (t["x"], t["y"]) for t in obs["tanks"] if t["side"] == "bot"},
        "players": players,
        "player_ids": {s: p.get("tankId") for s, p in enumerate(obs["players"])},
        "lives": [p.get("lives") for p in obs["players"]],
        "bullets": {b["id"]: (b["side"], b.get("tankId"), b["x"], b["y"]) for b in obs["bullets"]},
        "view_bullets": [{b["id"] for b in v["bullets"]} for v in obs["views"]],
        "window": [v["view"]["window"] for v in obs["views"]],
    }


def cheb_cells(a, b) -> float | None:
    if a is None or b is None:
        return None
    return max(abs(a[0] - b[0]), abs(a[1] - b[1])) / 8.0


def in_box(win: dict, pos) -> bool:
    """The window rule for an enemy tank's 16 x 16 px box (overlap; touching does not count)."""
    x, y = pos
    return x < win["x1"] and x + 16 > win["x0"] and y < win["y1"] and y + 16 > win["y0"]


def describe(history: list[dict], shooter: int, letter: str, slot: int | None) -> list[dict]:
    """For lag k = 0..LAGS-1 (k = 0 is the state read at the decision turn whose step held the event): whether each
    tank's logged view held the shooter, whether the shooter was on the field, its distance to each tank."""
    out = []
    for k in range(LAGS):
        if k >= len(history):
            out.append(None)
            continue
        st = history[-1 - k]
        at = st["enemies"].get(shooter)
        row = {"turn": st["turn"], "on_field": at is not None,
               "seen": [letter in st["seen"][0], letter in st["seen"][1]],
               "dist": [cheb_cells(at, st["players"].get(0)), cheb_cells(at, st["players"].get(1))],
               "box": [in_box(st["window"][s], at) if at is not None else False for s in (0, 1)]}
        out.append(row)
    return out


def main() -> int:
    server, out_dir, logs = sys.argv[1], Path(sys.argv[2]), sys.argv[3:]
    out_dir.mkdir(parents=True, exist_ok=True)
    for log in logs:
        t0 = time.time()
        recs = [json.loads(l) for l in Path(log).read_text(encoding="utf-8").splitlines() if l.strip()]
        config, turns, summary = recs[0], [r for r in recs if r["type"] == "turn"], recs[-1]
        problems, events = [], []
        history: list[dict] = []
        player_slot_of: dict[int, int] = {}
        entered: list[int] = []
        with BattleCityEnv(server_path=server) as env:
            obs = _reset(env, config, config["decision_ticks"])
            for r in turns:
                st = compact(obs, r)
                for s, tid in st["player_ids"].items():
                    if tid is not None:
                        player_slot_of[tid] = s
                history.append(st)
                history = history[-LAGS:]
                obs, _, term, trunc, info = env.step(r["actions"])
                if not same_state(r["after"], state_of(obs)):
                    problems.append(f"replay left the log at turn {r['turn']}")
                    break
                entered = list(obs["views"][0]["view"]["entered"])
                for s, p in enumerate(obs["players"]):
                    if p.get("tankId") is not None:
                        player_slot_of[p["tankId"]] = s
                for note in info.get("diag", []):
                    if note["kind"] == "player_hit":
                        shooter = note["shooter"]
                        letter = chr(65 + entered.index(shooter)) if shooter in entered else None
                        s = note["slot"]
                        cur = history[-1]
                        events.append({
                            "kind": "death", "turn": r["turn"], "slot": s, "shooter": shooter, "letter": letter,
                            "bullet": note["bullet"], "time": note["time"],
                            "bullet_in_flight": note["bullet"] in cur["bullets"],
                            "bullet_in_own_view": note["bullet"] in cur["view_bullets"][s],
                            "bullet_in_mate_view": note["bullet"] in cur["view_bullets"][1 - s],
                            "lives_after": obs["players"][s].get("lives"),
                            "mate_on_field": (1 - s) in cur["players"],
                            "lags": describe(history, shooter, letter, s),
                            # messages the dead tank read at the last 5 decision turns (written one turn before each)
                            "msgs_read": [letters_in(h["msg"][1 - s]) for h in history[:-1]][::-1],
                        })
                    elif note["kind"] == "eagle":
                        ex, ey = note["eagle"]["x"] + 8, note["eagle"]["y"] + 8
                        cands = sorted(note["dead"], key=lambda b: max(abs(b["x"] + 1.5 - ex), abs(b["y"] + 1.5 - ey)))
                        hit = cands[0] if cands else None
                        near = [b for b in cands if max(abs(b["x"] + 1.5 - ex), abs(b["y"] + 1.5 - ey)) <= 14]
                        ev = {"kind": "eagle", "turn": r["turn"], "time": note["time"], "candidates": note["dead"],
                              "near_candidates": len(near)}
                        if hit is not None:
                            ev.update({"side": hit["side"], "shooter": hit["shooter"], "bullet": hit["bullet"],
                                       "dist_px": max(abs(hit["x"] + 1.5 - ex), abs(hit["y"] + 1.5 - ey))})
                            cur = history[-1]
                            ev["bullet_in_flight"] = hit["bullet"] in cur["bullets"]
                            ev["bullet_in_view"] = [hit["bullet"] in cur["view_bullets"][0],
                                                    hit["bullet"] in cur["view_bullets"][1]]
                            if hit["side"] == "bot":
                                letter = chr(65 + entered.index(hit["shooter"])) if hit["shooter"] in entered else None
                                ev["letter"] = letter
                                ev["lags"] = describe(history, hit["shooter"], letter, None)
                            else:
                                ev["own_goal_slot"] = player_slot_of.get(hit["shooter"])
                        events.append(ev)
                if term or trunc:
                    break
        row = {"log": Path(log).name, "map": int(config["stage"]), "variation": int(config["seed"]),
               "team": config.get("team"), "view": config.get("view_window"), "result": summary["result"],
               "turns": len(turns), "replayed_turns": len(turns) if not problems else None, "problems": problems,
               "deaths_logged": [summary.get("deaths"), summary.get("p2", {}).get("deaths")],
               "events": events, "seconds": round(time.time() - t0, 2)}
        (out_dir / (Path(log).stem + ".json")).write_text(json.dumps(row) + "\n")
        print(f"{Path(log).name}: {summary['result']}, {sum(e['kind'] == 'death' for e in events)} deaths, "
              f"{sum(e['kind'] == 'eagle' for e in events)} eagle, {row['seconds']} s{' PROBLEM ' + str(problems) if problems else ''}",
              flush=True)
    return 0


if __name__ == "__main__":
    sys.exit(main())
