"""A10: the statistics, shared by the practice summary, the power check and the counted report. Free, no model.

The test and the interval are A3b's (results/2026-12-08-team-gap-repeat/plan.md, section 4), unchanged except that a
map's statistic may be a whole number of half or quarter games (a 2 x 2 design averages two or four games); every rule
works on whole numbers after multiplying by the stated scale, so every p value and every interval end is exact.

- exact_p(stats): the exact two-sided sign-flip p value by map: the share of all 2^35 sign flips whose total is at
  least as far from 0 as the observed total, by convolution (A3b's exact_p).
- interval(stats, seed): 10,000 resamples of the maps with replacement, each map with its variations, from a fresh
  random.Random(seed); each resample is n calls of randrange(n) over the maps in order; the totals sorted from smallest
  to largest and numbered from 0; the interval is the totals at positions 250 and 9,749 (A3b's interval_games).
- holm(ps): Holm's step-down adjusted p values, in the input order.
"""
import collections
import random
from fractions import Fraction


def as_int(stats, scale):
    out = []
    for s in stats:
        v = Fraction(s) * scale
        if v.denominator != 1:
            raise ValueError(f"statistic {s} is not a whole number at scale {scale}")
        out.append(int(v))
    return out


def exact_p(stats, scale=1):
    d = as_int(stats, scale)
    dist = {0: 1}
    for x in d:
        nd = collections.Counter()
        for k, c in dist.items():
            nd[k + x] += c
            nd[k - x] += c
        dist = nd
    t = abs(sum(d))
    return sum(c for k, c in dist.items() if abs(k) >= t) / sum(dist.values())


def interval(stats, seed, b=10000, scale=1):
    """The interval's two ends, in the statistic's own units (whole games, or halves or quarters at scale 2 or 4)."""
    d = as_int(stats, scale)
    rnd = random.Random(seed)
    n = len(d)
    s = sorted(sum(d[rnd.randrange(n)] for _ in range(n)) for _ in range(b))
    lo = int(0.025 * b)
    return Fraction(s[lo], scale), Fraction(s[b - lo - 1], scale)


def holm(ps):
    order = sorted(range(len(ps)), key=lambda i: ps[i])
    adj, running = [0.0] * len(ps), 0.0
    for rank, i in enumerate(order):
        running = max(running, min(1.0, (len(ps) - rank) * ps[i]))
        adj[i] = running
    return adj


def points(games, n=105):
    return 100 * float(games) / n
