"""Where a script's kills come from: each kill traced to the answer that fired the killing bullet
(results/2026-11-10-moments/tools/kill_frames.py NAME=LOGDIR), counted by the script's own reason for that answer (its
one-word plan: Clear shot, Firing spot, Ahead, Right now, Dodge, Turret). Free; no model.

    python3 -I results/2026-11-12-script-ladder/tools/kill_sources.py OUTFILE NAME=LOGDIR=KILL_FRAMES.jsonl [...]
"""
import collections
import json
import sys
from pathlib import Path

L = []
for spec in sys.argv[2:]:
    name, logdir, frames = spec.split("=")
    plans, answers, games = {}, collections.Counter(), 0
    for f in sorted(Path(logdir).glob("*.jsonl")):
        recs = [json.loads(line) for line in open(f)]
        cfg = recs[0]
        games += 1
        for r in recs:
            if r["type"] == "turn":
                pl = (r.get("decision") or {}).get("plan")
                plans[(int(cfg["stage"]), int(cfg["seed"]), r["turn"])] = pl
                answers[pl] += 1
    c = collections.Counter()
    for k in map(json.loads, open(frames)):
        c[plans.get((k["map"], k["variation"], k.get("fired_turn"))) if k.get("fired") == "found" else "no shot found"] += 1
    L.append(f"{name}: {games} games, {sum(c.values()) / games:.2f} kills traced a game; by the reason of the answer that fired:")
    for pl, n in c.most_common():
        a = answers.get(pl, 0)
        L.append(f"    {str(pl):16}{n / games:6.2f} kills a game   {a / games:5.1f} such answers a game"
                 + (f"   {100 * n / a:3.0f} kills per 100 such answers" if a else ""))
Path(sys.argv[1]).write_text("\n".join(L) + "\n")
print("\n".join(L))
