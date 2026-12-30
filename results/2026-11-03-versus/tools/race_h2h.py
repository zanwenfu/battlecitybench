"""Race round: each model's record and points in the cross games, head to head (with points), per map, and
self-play (P1 against P2: a fairness check)."""
import glob, json, sys
from collections import Counter, defaultdict

def games(label):
    for path in sorted(glob.glob(f"runs/*_{label}_*_vs_*.jsonl")):
        recs = [json.loads(l) for l in open(path)]
        summ = recs[-1]
        assert summ["type"] == "summary", path
        p1, p2 = path.split(f"_{label}_")[1].split("_stage")[0].split("_vs_")
        yield dict(stage=int(path.split("_stage")[1].split("_")[0]), p1=p1, p2=p2, result=summ["result"],
                   points=summ["collected"])

# The cross games: one sweep label, or several joined by commas (one sweep per pairing).
cross = [g for label in sys.argv[1].split(",") for g in games(label)]
rec, pts, h2h, h2h_pts = defaultdict(Counter), defaultdict(list), defaultdict(Counter), defaultdict(Counter)
for g in cross:
    for slot, (me, them) in enumerate(((g["p1"], g["p2"]), (g["p2"], g["p1"]))):
        won = g["result"] == f"p{slot + 1}"
        rec[me]["won" if won else "drawn" if g["result"] == "draw" else "lost"] += 1
        pts[me].append(g["points"][slot])
        pair = tuple(sorted((me, them)))
        h2h[pair][me] += won
        h2h[pair]["draw"] += (g["result"] == "draw") / 2
        h2h_pts[pair][me] += g["points"][slot]
print(f"== {sys.argv[1]}: {len(cross)} games")
for m in sorted(rec):
    c = rec[m]
    print(f"   {m:5}: won {c['won']:2}, drawn {c['drawn']:2}, lost {c['lost']:2} of {sum(c.values())}; "
          f"{sum(pts[m]) / len(pts[m]):.1f} points a game")
for pair, c in sorted(h2h.items()):
    a, b = pair
    print(f"   {a} against {b}: {c[a]}-{c[b]} ({c['draw']:.0f} drawn); points {h2h_pts[pair][a]}-{h2h_pts[pair][b]}")
for st in sorted({g["stage"] for g in cross}):
    row = [f"{g['p1'][0]}{g['p2'][0]} {g['points'][0]}-{g['points'][1]}" for g in cross if g["stage"] == st]
    print(f"   map {st:2}: " + ", ".join(row))
for label in sys.argv[2:]:
    for g in games(label):
        print(f"   {label} map {g['stage']:2}: {g['p1']} against itself {g['points'][0]}-{g['points'][1]} ({g['result']})")
