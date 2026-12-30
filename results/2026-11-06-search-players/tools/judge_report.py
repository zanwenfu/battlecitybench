"""Does the answer judge (regret.ts) sort the players? Exploratory. Reads the judge's per-game file; no model and no key. Usage: judge_report.py JUDGE.jsonl[.xz] OUT.md"""
import collections, lzma, json, random, statistics, sys
from pathlib import Path

path = Path(sys.argv[1])
text = lzma.decompress(path.read_bytes()).decode() if path.suffix == ".xz" else path.read_text()
rows = [json.loads(line) for line in text.splitlines()]
by = collections.defaultdict(list)
for r in rows:
    by[r["player"]].append(r)
BIG = 300  # about a third of a kill's worth
random.seed(1)
MAPS = sorted({r["stage"] for r in rows})


def stats(gs):
    a = [x for g in gs for x in g["regrets"]]
    return {"answers": len(a), "kills": sum(g["kills"] for g in gs) / len(gs), "wins": sum(g["result"] == "won" for g in gs),
            "clip": sum(max(-1000, min(1000, x)) for x in a) / len(a), "big": sum(x >= BIG for x in a) / len(a)}


def boot(gs, key, n=2000):
    per_map = collections.defaultdict(list)
    for g in gs:
        per_map[g["stage"]].append(g)
    out = sorted(stats([g for m in random.choices(MAPS, k=len(MAPS)) for g in per_map[m]])[key] for _ in range(n))
    return out[int(.025 * n)], out[int(.975 * n)]


def rank(x):
    s = sorted(x)
    return [s.index(v) for v in x]


L = ["# The answer judge: does it sort the players?", "", f"**Exploratory, and it doesn't work as a measure.** {len(rows)} logged games on the 12 core maps, 36 a player, {sum(r['mismatches'] for r in rows)} games that left the logged path. "
     "At each logged answer, the judge picks a favourite on one set of random futures and scores that favourite against the given answer on a second set, so its choice can't flatter itself. A *big mistake* costs at least 300 points, where a kill is worth 1000. "
     "Values clipped to -1000 to +1000, since a single answer can swing 20000 at a game's end.", "",
     "| Player | Answers | Kills / game | Wins | Mean cost, clipped (95% by map) | Big mistakes, % of answers (95% by map) |", "|---|---|---|---|---|---|"]
out = []
for name, gs in sorted(by.items(), key=lambda kv: stats(kv[1])["clip"]):
    s, c, b = stats(gs), boot(gs, "clip"), boot(gs, "big")
    out.append((s["kills"], s["clip"], s["big"]))
    L.append(f"| {name} | {s['answers']} | {s['kills']:.1f} | {s['wins']} | {s['clip']:.0f} ({c[0]:.0f}-{c[1]:.0f}) | {100 * s['big']:.1f} ({100 * b[0]:.1f}-{100 * b[1]:.1f}) |")
xs, ys = [], []
for gs in by.values():
    rate = [sum(x >= BIG for x in g["regrets"]) / max(1, len(g["regrets"])) for g in gs]
    xs += [v - statistics.mean(rate) for v in rate]
    ys += [g["kills"] - statistics.mean(h["kills"] for h in gs) for g in gs]
L += ["", f"Rank correlation across the 9 players, kills against big mistakes: {statistics.correlation(rank([o[0] for o in out]), rank([o[2] for o in out])):+.2f}. "
      f"Within a player, game by game, kills against the rate of big mistakes: {statistics.correlation(xs, ys):+.2f}.", "",
      "So the top two make somewhat fewer big mistakes and GLM 5 somewhat more, but the rest overlap, the turret looks no worse than the careful script, 40-50% of everyone's answers count as big mistakes, and within a player the rate says nothing about how a game went. "
      "Why wasn't checked; the noise of the random futures is one possibility. It isn't quoted as a finding."]
Path(sys.argv[2]).write_text("\n".join(L) + "\n")
print("\n".join(L))
