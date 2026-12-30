"""Part 2 of research_notes/team_fixes_plan_2026-11-14.md, from the logged turn texts (free; no model; no replay).

    python3 -I results/2026-11-14-team-fixes/tools/team_more.py CAREFUL_DIR HEED_DIR SPLIT_DIR       # repo root

Teams: Haiku x2 and Jev x2 (runs/), and the three script teams (each folder holds team-script_none_turn_stage<m>_seed6
.jsonl for maps 1-35). Per team, over its 35 games:
  same target   on turns where both teammates go for an enemy (group_text.target), the share where it is the same one;
  chance        the mean over those turns of |O1 & O2| / (|O1| |O2|), O = the enemies a teammate's text offers (a clear
                shot in LINES OF FIRE, or a WHERE TO SHOOT FROM spot): the share if each picked at random among its own;
  double shots  turns where both fire in place at the same named enemy, a game;
  positions     from P1's text (YOU and TEAMMATE lines, both on the field): cells apart (rows + cols), share within 4
                cells, share on the same half (both columns under 13, or both 13 and over).
Intervals: games (maps) resampled, 10,000 draws, seed 1. Writes results/2026-11-14-team-fixes/outputs/team_more.txt.
"""
import glob
import importlib.util
import json
import random
import re
import sys
from collections import defaultdict
from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
OUT = Path(__file__).resolve().parents[1] / "outputs"
spec = importlib.util.spec_from_file_location("group_text", ROOT / "results/2026-11-14-group-additions/tools/group_text.py")
GT = importlib.util.module_from_spec(spec)
spec.loader.exec_module(GT)
POS = re.compile(r"^YOU \(P[12]\): row ([0-9.]+), col ([0-9.]+)", re.M)
MATE = re.compile(r"^TEAMMATE \(P[12]\): row ([0-9.]+), col ([0-9.]+)", re.M)


def offered(text):
    out = set()
    for w, t in GT.lof(text).items():
        if m := GT.LOF_ENEMY.match(t):
            out.add(m.group(1))
    for line in GT.section(text, "WHERE TO SHOOT FROM"):
        if m := GT.SPOT.match(line):
            out.add(m.group(1))
    return out


def in_place(d):
    mv = (d or {}).get("move") or "stop"
    return mv not in GT.DIRS


def games(label, folder=None):
    pat = {"Haiku x2": "runs/*_team-haiku_anthropic-claude-haiku-5-5_turn_stage*_seed6.jsonl",
           "Jev x2": "runs/*_team-jev_typesafe-jev-1.14.0_turn_stage*_seed6.jsonl"}
    files = sorted(glob.glob(str(ROOT / pat[label]))) if folder is None else sorted(glob.glob(str(Path(folder) / "team-script_none_turn_stage*_seed6.jsonl")))
    assert len(files) == 35, (label, len(files))
    for f in files:
        recs = [json.loads(x) for x in open(f)]
        yield int(recs[0]["stage"]), [r for r in recs if r["type"] == "turn"]


def boot(groups, fn, n=10_000):
    keys = sorted(groups)
    rnd = random.Random(1)
    xs = sorted(v for v in (fn([groups[keys[rnd.randrange(len(keys))]] for _ in keys]) for _ in range(n)) if v is not None)
    return xs[int(0.025 * len(xs))], xs[int(0.975 * len(xs)) - 1]


def main(careful, heed, split):
    teams = {"Haiku x2": None, "Jev x2": None, "script x2 (careful)": careful, "script x2 (heeding)": heed,
             "script x2 (splitting)": split}
    L = ["Team games, maps 1-35, variation 6; 35 games a team. Intervals: maps resampled.", ""]
    L.append(f"{'team':22}{'same target':>14}{'chance':>9}{'above chance (95%)':>26}{'turns':>7}{'double shots/game':>19}"
             f"{'cells apart':>12}{'within 4':>9}{'same half':>10}")
    for label, folder in teams.items():
        G = defaultdict(lambda: defaultdict(float))
        for m, turns in games(label if folder is None else "script", folder):
            g = G[m]
            for t in turns:
                p1, d1, p2, d2 = t.get("prompt"), t.get("decision"), t["p2"].get("prompt"), t["p2"].get("decision")
                t1, t2 = GT.target(p1, d1), GT.target(p2, d2)
                if t1 and t2:
                    o1, o2 = offered(p1), offered(p2)
                    g["both"] += 1
                    g["same"] += t1 == t2
                    g["chance"] += len(o1 & o2) / (len(o1) * len(o2)) if o1 and o2 else 0.0
                    g["double"] += t1 == t2 and in_place(d1) and in_place(d2) and bool(d1.get("fire")) and bool(d2.get("fire"))
                a, b = POS.search(p1 or ""), MATE.search(p1 or "")
                if a and b:
                    r1, c1, r2, c2 = float(a.group(1)), float(a.group(2)), float(b.group(1)), float(b.group(2))
                    gap = abs(r1 - r2) + abs(c1 - c2)
                    g["pos"] += 1
                    g["gap"] += gap
                    g["near"] += gap <= 4
                    g["half"] += (c1 < 13) == (c2 < 13)
        tot = lambda gs, f: sum(x[f] for x in gs)  # noqa: E731
        share = lambda gs: 100 * tot(gs, "same") / tot(gs, "both") if tot(gs, "both") else None  # noqa: E731
        chance = lambda gs: 100 * tot(gs, "chance") / tot(gs, "both") if tot(gs, "both") else None  # noqa: E731
        above = lambda gs: None if not tot(gs, "both") else share(gs) - chance(gs)  # noqa: E731
        gs = list(G.values())
        lo, hi = boot(G, above)
        L.append(f"{label:22}{share(gs):>13.1f}%{chance(gs):>8.1f}%{f'{above(gs):+.1f} ({lo:+.1f} to {hi:+.1f})':>26}{int(tot(gs, 'both')):>7}"
                 f"{tot(gs, 'double') / 35:>19.2f}{tot(gs, 'gap') / tot(gs, 'pos'):>12.1f}{100 * tot(gs, 'near') / tot(gs, 'pos'):>8.0f}%"
                 f"{100 * tot(gs, 'half') / tot(gs, 'pos'):>9.0f}%")
    OUT.mkdir(exist_ok=True)
    (OUT / "team_more.txt").write_text("\n".join(L) + "\n")
    print("\n".join(L))


if __name__ == "__main__":
    main(*sys.argv[1:4])
