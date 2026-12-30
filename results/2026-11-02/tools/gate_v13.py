"""Gate between the two stages of the v1.3 Haiku run: on the 24 sample games, v1.3 must not be worse than v1.2
(fewer wins, or as many wins with more lives lost) and must have no unusable answer. Exit 0 to go on."""
import json, sys
from pathlib import Path
RUNS = Path("${BCB_WORK}/repo/runs")
summaries = lambda label: {(g["stage"], g["seed"]): g["log"] for g in json.load(open(RUNS / "sweeps" / f"{label}.json"))["games"]}
def summary(log):
    recs = [json.loads(l) for l in open(RUNS / log)]
    return recs[-1] if recs[-1]["type"] == "summary" else None
new = {**summaries("v1.3-small-a"), **summaries("v1.3-small-b")}
old = {**summaries("confirm-v1.2-haiku"), **summaries("allmaps-v1.2-haiku")}
rows = []
for key, log in sorted(new.items()):
    s, o = summary(log), summary(old[key])
    if s is None:
        print(f"game {key} has no summary"); sys.exit(1)
    rows.append((s["won"], s["deaths"], s["invalid_replies"], o["won"], o["deaths"]))
w13, l13, bad = sum(r[0] for r in rows), sum(r[1] for r in rows), sum(r[2] for r in rows)
w12, l12 = sum(r[3] for r in rows), sum(r[4] for r in rows)
worse = w13 < w12 or (w13 == w12 and l13 > l12)
print(f"gate on {len(rows)} games: v1.3 won {w13}, lost {l13} lives, {bad} unusable; v1.2 won {w12}, lost {l12} lives -> "
      + ("STOP" if worse or bad else "go on"))
sys.exit(1 if worse or bad or len(rows) != 24 else 0)
