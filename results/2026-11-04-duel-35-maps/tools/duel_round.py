"""The duel round robin from run summaries: games between different models, each model's record, head to head, and
Bradley-Terry ratings (a draw counts half a win for each side) with 95% intervals from resampling maps.
Usage: duel_round.py LABEL ... (games that ended on an API error are left out and counted)."""
import collections, glob, json, math, random, sys

def games(labels):
    out, broken = [], collections.Counter()
    for label in labels:
        for path in sorted(glob.glob(f"runs/*_{label}_*_vs_*.jsonl")):
            last = None
            for line in open(path):
                try:
                    last = json.loads(line)
                except json.JSONDecodeError:
                    pass
            if not last or last.get("type") != "summary" or last.get("api_error"):
                broken[label] += 1
                continue
            p1, p2 = path.split(f"_{label}_")[1].split("_stage")[0].split("_vs_")
            stage = int(path.split("_stage")[1].split("_")[0])
            if p1 != p2:
                out.append(dict(stage=stage, p1=p1, p2=p2, result=last["result"]))
    return out, broken

def bt(gs, names, iters=400):
    """Bradley-Terry strengths (log scale, mean 0) by the standard MM updates; draws count half to each side."""
    w = collections.Counter(); n = collections.Counter()
    for g in gs:
        a, b = g["p1"], g["p2"]
        s = 1.0 if g["result"] == "p1" else 0.0 if g["result"] == "p2" else 0.5
        w[a] += s; w[b] += 1 - s; n[frozenset((a, b))] += 1
    p = {m: 1.0 for m in names}
    for _ in range(iters):
        new = {}
        for m in names:
            den = sum(n[frozenset((m, o))] / (p[m] + p[o]) for o in names if o != m and n[frozenset((m, o))])
            new[m] = (w[m] + 0.1) / den if den else p[m]  # +0.1: keeps an all-loss model finite
        mean = math.exp(sum(math.log(v) for v in new.values()) / len(new))
        p = {m: v / mean for m, v in new.items()}
    return {m: math.log(v) for m, v in p.items()}

labels = sys.argv[1:]
gs, broken = games(labels)
names = sorted({g["p1"] for g in gs} | {g["p2"] for g in gs})
print(f"{len(gs)} games between different models on {len({g['stage'] for g in gs})} maps; left out (API error): {dict(broken)}")
rec = collections.defaultdict(collections.Counter)
h2h = collections.defaultdict(collections.Counter)
for g in gs:
    for me, them, slot in ((g["p1"], g["p2"], "p1"), (g["p2"], g["p1"], "p2")):
        out = "won" if g["result"] == slot else "lost" if g["result"] in ("p1", "p2") else "undecided"
        rec[me][out] += 1
        h2h[(me, them)][out] += 1
point = bt(gs, names)
by_map = collections.defaultdict(list)
for g in gs:
    by_map[g["stage"]].append(g)
maps = sorted(by_map)
rng = random.Random(0)
boot = collections.defaultdict(list)
for _ in range(1000):
    sample = [g for m in (rng.choice(maps) for _ in maps) for g in by_map[m]]
    for m, v in bt(sample, names, iters=150).items():
        boot[m].append(v)
print("\nmodel  won-lost-undecided  rating (log scale, 95% CI by resampling maps)")
for m in sorted(names, key=lambda m: -point[m]):
    lo, hi = sorted(boot[m])[25], sorted(boot[m])[974]
    c = rec[m]
    print(f"  {m:6} {c['won']:3}-{c['lost']:3}-{c['undecided']:2}   {point[m]:+.2f} ({lo:+.2f} to {hi:+.2f})")
print("\nhead to head (row's wins-losses-undecided against column)")
print("        " + "".join(f"{o:>12}" for o in names))
for m in names:
    cells = []
    for o in names:
        c = h2h[(m, o)]
        cells.append(f"{c['won']}-{c['lost']}-{c['undecided']}" if m != o and sum(c.values()) else "")
    print(f"  {m:6}" + "".join(f"{x:>12}" for x in cells))
sides = collections.Counter(g["result"] for g in gs)
print(f"\nsides: P1 won {sides['p1']}, P2 won {sides['p2']}, undecided {sum(sides.values()) - sides['p1'] - sides['p2']}")
