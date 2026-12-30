"""Shown shots not taken, replayed with the shot taken (free; exact replays; no model). Plan:
research_notes/held_shots_plan_2026-11-12.md.

    python -I results/2026-11-12-bullets-why/tools/held_whatif.py WORKERS OUTDIR [--maps 1,10] SPEC [SPEC ...]    # repo root
        SPEC: Name=LOGDIR   the games in LOGDIR (rules_prepare.py writes the rule games there), e.g. Opus-am=rules/Opus-am
              Name          the model's classic games, maps 1-35, variation 6, from its sweep manifest and runs/

Writes OUTDIR/held_whatif_<Name>.jsonl: one row a moment, with the three replays (real, logged, shot).

Corrected after the first run (outputs/held_first_run/ keeps it). The re-used outcome() credits a kill to the player
by a bullet of the player's that vanishes next to the tank. A shot at point blank is fired and lands within one frame,
so its bullet never shows: in 10-20% of the moments (all with the target 0.0-0.2 cells away) the replayed shot showed
no bullet and no kill could be credited to it. Added, for each replay, 'target_gone': the target tank is no longer on
the field at some frame (in this game an enemy tank leaves the field only when the player destroys it), and 'gone_f',
the frame. It is the same rule for every replay. outcome()'s own fields are kept beside it.
"""
import json
import re
import sys
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
sys.path.insert(0, str(ROOT / "python"))
sys.path.insert(0, str(HERE))
sys.path.insert(0, str(ROOT / "results/2026-11-10-moments/tools"))
import bullets_why as BW  # noqa: E402
from ahead_whatif import LABELS, STAY, outcome  # noqa: E402
from duel_whatif import run  # noqa: E402
from turn_table import make_row  # noqa: E402

DIRS = ("up", "down", "left", "right")
LEFT = re.compile(r"Bullets left: (\d+)")


def moment(row):
    """A shown shot not taken, or None."""
    if not row.get("me") or not row.get("a") or row["me"][4] != "ready":
        return None
    lof, en = row.get("lof") or {}, row.get("en") or {}
    named = {d: lof[d] for d in DIRS if lof.get(d) and lof[d][0] == "enemy" and lof[d][2] in en}
    if not named:
        return None
    if row["a"][3] and BW.in_place(row) and BW.direction(row) in named:
        return None
    d = min(named, key=lambda w: named[w][1] if named[w][1] is not None else 99)
    letter = named[d][2]
    e = en[letter]
    mv = row["a"][0] or "stop"
    return {"kind": "crossing", "dir": d, "letter": letter, "etype": e[0], "hp": e[1], "cells": named[d][1], "tpos": [e[2], e[3]],
            "logged_kind": ("drove" if mv in DIRS else "stayed") + (", fired" if row["a"][3] else ", no fire"),
            "shield": row["me"][5], "faces_me": any(x[0] == letter for x in row.get("dng", []))}


def gone(start, frames, m):
    """The frame at which the moment's target is no longer on the field (None: still there, or target not found)."""
    bots0 = [t for t in start["tanks"] if t["side"] == "bot"]
    r, c = m["tpos"]
    best = min(bots0, key=lambda t: abs(t["y"] / 8 - r) + abs(t["x"] / 8 - c), default=None)
    if best is None or abs(best["y"] / 8 - r) + abs(best["x"] / 8 - c) > 0.15:
        return None
    for f, obs in enumerate(frames, 1):
        if all(t["id"] != best["id"] for t in obs["tanks"]):
            return f
    return None


def game_job(args):
    name, path = args
    from battle_city_bench import BattleCityEnv
    recs = [json.loads(line) for line in open(path)]
    cfg, turns = recs[0], [r for r in recs if r["type"] == "turn"]
    rows = []
    with BattleCityEnv() as env:
        for i, t in enumerate(turns):
            p = t.get("prompt") or ""
            if not p:
                continue
            m = moment(make_row(t, p))
            if m is None:
                continue
            real, nxt = t["action"], (turns[i + 1]["action"] if i + 1 < len(turns) else None)
            died_log = any("YOU WERE DESTROYED" in (turns[j].get("outcome") or "") for j in (i, i + 1) if j < len(turns))
            left = LEFT.search(p)
            out = dict(m, player=name, map=int(cfg["stage"]), variation=int(cfg["seed"]), turn=t["turn"],
                       bullets_left=int(left.group(1)) if left else None, died_log=died_log)
            for label, actions in (("real", [real, nxt]), ("logged", [real, STAY]),
                                   ("shot", [{"move": "stop", "face": m["dir"], "fire": True}, STAY])):
                start, frames = run(env, cfg, turns, i, actions)
                out[label] = outcome(start, frames, m)
                out[label]["gone_f"] = gone(start, frames, m)
                out[label]["target_gone"] = out[label]["gone_f"] is not None
            out["check"] = out["real"]["died"] == died_log
            rows.append(out)
    return rows


def main(workers, outdir, specs, maps):
    Path(outdir).mkdir(parents=True, exist_ok=True)
    for spec in specs:
        if "=" in spec:
            name, logdir = spec.split("=", 1)
            paths = sorted(Path(logdir).glob("*.jsonl"))
            if maps:
                paths = [p for p in paths if int(json.loads(open(p).readline())["stage"]) in maps]
        else:
            name = spec
            manifest = json.loads(next((ROOT / "results").glob(f"*/sweeps/{LABELS[name]}.json")).read_text())
            paths = [ROOT / "runs" / g["log"] for g in manifest["games"]
                     if int(g["seed"]) == 6 and 1 <= int(g["stage"]) <= 35 and (not maps or int(g["stage"]) in maps)]
        with ProcessPoolExecutor(max_workers=workers) as pool:
            rows = [r for rs in pool.map(game_job, [(name, p) for p in paths]) for r in rs]
        with open(Path(outdir) / f"held_whatif_{name}.jsonl", "w") as f:
            for r in rows:
                f.write(json.dumps(r) + "\n")
        print(name, len(paths), "games,", len(rows), "moments;", sum(not r["check"] for r in rows), "failed the check;",
              sum(not r["shot"]["target_found"] for r in rows), "targets not found;",
              sum(r["shot"]["fired_f"] is None for r in rows), "shots that did not fire", flush=True)


if __name__ == "__main__":
    a = sys.argv[1:]
    maps = None
    if "--maps" in a:
        k = a.index("--maps")
        maps = {int(x) for x in a[k + 1].split(",")}
        del a[k:k + 2]
    main(int(a[0]), a[1], a[2:], maps)
