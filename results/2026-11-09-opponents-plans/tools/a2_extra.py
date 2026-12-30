"""Duel extras: strong stochastic transitivity over all triads; luna-haiku and sol-opus by map (sign test).
Usage: python a2_extra.py a2_duel_games.json"""
import json, sys, itertools, collections
from math import comb
G = json.load(open(sys.argv[1]))
w = collections.Counter()
bymap = collections.defaultdict(collections.Counter)
for st, p1, p2, res in G:
    if res in ("p1", "p2"):
        a, b = (p1, p2) if res == "p1" else (p2, p1)
        w[(a, b)] += 1; bymap[(st, frozenset((a, b)))][a] += 1
P = lambda a, b: w[(a, b)] / (w[(a, b)] + w[(b, a)])
order = ["sol", "opus", "luna", "haiku", "jev"]
bad = []
for a, b, c in itertools.combinations(order, 3):
    ok = P(a, c) >= max(P(a, b), P(b, c)); print(f"  {a}>{b}>{c}: P(a,b) {P(a,b):.3f} P(b,c) {P(b,c):.3f} P(a,c) {P(a,c):.3f} strong-transitive {ok}")
    bad += [] if ok else [(a, b, c)]
print("SST violations:", bad or "none")
for a, b in (("luna", "haiku"), ("sol", "opus")):
    up = dn = tie = 0
    for (st, pair), c in bymap.items():
        if pair == frozenset((a, b)):
            d = c[a] - c[b]; up += d > 0; dn += d < 0; tie += d == 0
    n = up + dn; pk = comb(n, up)
    p = sum(comb(n, k) for k in range(n + 1) if comb(n, k) <= pk) / 2 ** n
    print(f"{a} vs {b} by map: {a} ahead on {up}, behind on {dn}, level {tie}; two-sided sign p {p:.3f}")
