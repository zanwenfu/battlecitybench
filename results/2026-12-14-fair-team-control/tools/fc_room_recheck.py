"""Amendment 3: an independent recomputation of the key numbers from the rows (free; imports none of fc_room.py,
fc_report.py, pc_stats.py or review_stats.py; written from Amendment 3's words).

    python3 -I fc_room_recheck.py ROWS.jsonl REPORT.json

Recomputes the win counts, F1-F3 for pf and pfs on variations 49-54, Holm over the two F1 tests, the trend slope and
its exact p, and checks every interval end by testing it and the next step outside (the end must be kept, the next
step rejected). Exact tests: F1-F3 by dense convolution; the trend (large whole numbers) by counting all 2^35 flips
with the maps split 18 + 17. Prints each comparison and exits 1 on any difference.
"""
import json
import sys
from fractions import Fraction

import numpy as np

MAPS = range(1, 36)
B6 = range(49, 55)
X = {"pf": 0, "pr": 1, "pfs": 17, "half": 27, "par": 38, "sh": 42, "sdp": 45, "sp": 54}
SETS = {"half": "LR", "sh": "LR"}
VS = {c: (B6 if c in ("pf", "pfs") else (49, 50)) for c in X}

rows, report = sys.argv[1], json.load(open(sys.argv[2]))
W = {}
for line in open(rows):
    r = json.loads(line)
    assert not r["replay_problems"], r["log"]
    k = (r["team"], r["stage"], r["seed"])
    assert k not in W, k
    W[k] = 1 if r["result"] == "won" else 0
bad = 0


def same(name, mine, theirs, tol=0.0):
    global bad
    ok = mine == theirs if tol == 0 else abs(mine - theirs) <= tol
    bad += not ok
    print(("ok  " if ok else "DIFF"), name, mine, theirs)


def dense_p(signed):
    """Two-sided exact sign-flip p by dense convolution (whole numbers)."""
    obs = abs(sum(signed))
    vals = [abs(v) for v in signed if v]
    if not vals:
        return 1.0
    tot = sum(vals)
    dist = np.zeros(2 * tot + 1)
    dist[tot] = 1.0
    for v in vals:
        dist = np.roll(dist, v) + np.roll(dist, -v)  # no wrap: |partial sums| never exceed tot
    idx = np.arange(-tot, tot + 1)
    return float(dist[np.abs(idx) >= obs].sum() / dist.sum())


def mitm_p(signed):
    obs = abs(sum(signed))
    if obs == 0:
        return 1.0
    a, b = signed[18:], signed[:18]

    def sums(xs):
        out = np.array([0], dtype=np.int64)
        for x in xs:
            out = np.concatenate([out - x, out + x])
        return out
    sa, sb = np.sort(sums(a)), sums(b)
    n = int((len(sa) - np.searchsorted(sa, obs - sb, "left")).sum() + np.searchsorted(sa, -obs - sb, "right").sum())
    return n / (len(sa) * len(sb))


def g(code, m, v):
    x, y = SETS.get(code, "AB")
    t = lambda p: W[(f"{code}-{p}", m, v)]  # noqa: E731
    return Fraction(t(x + y) + t(y + x) - t(x + x) - t(y + y), 2)


def check_interval(name, per_map, k, lo, hi, step):
    """per_map: map totals (Fractions) of k games each; lo, hi in points; the end must be kept, the next step out not."""
    def p(d):
        vals = [(s - Fraction(d) * k / 100) * 2 * 1000 for s in per_map]
        assert all(v.denominator == 1 for v in vals)
        return dense_p([int(v) for v in vals])
    for end, out in ((lo, lo - step), (hi, hi + step)):
        same(f"{name}: end {end} kept", p(Fraction(str(end))) >= 0.05, True)
        same(f"{name}: {round(out, 2)} rejected", p(Fraction(str(round(out, 2)))) < 0.05, True)


# ---------------------------------------------------------------- the bounds
ps = {}
for code in ("pf", "pfs"):
    rep = report["bounds"][code]
    for t in ["heed"] + [f"{code}-{p}" for p in ("AB", "BA", "AA", "BB")]:
        same(f"{code}: wins {t}", sum(W[(t, m, v)] for m in MAPS for v in B6), rep["wins"][t])
    f = {"F1": lambda m, v: g(code, m, v),
         "F2": lambda m, v: Fraction(W[(f"{code}-AB", m, v)] + W[(f"{code}-BA", m, v)], 2) - W[("heed", m, v)],
         "F3": lambda m, v: Fraction(W[(f"{code}-AA", m, v)] + W[(f"{code}-BB", m, v)], 2) - W[("heed", m, v)]}
    for name, fn in f.items():
        per_map = [sum(fn(m, v) for v in B6) for m in MAPS]
        est = round(100 * float(sum(per_map)) / 210, 1)
        p = dense_p([int(2 * s) for s in per_map])
        same(f"{code} {name} points", est, rep[name]["points"])
        same(f"{code} {name} p", p, rep[name]["p"], 1e-12)
        check_interval(f"{code} {name}", per_map, 6, *rep[name]["inverted_95"], 0.1)
        if name == "F1":
            ps[code] = p
order = sorted(ps, key=ps.get)
holm = {order[0]: min(1, 2 * ps[order[0]])}
holm[order[1]] = max(holm[order[0]], min(1, ps[order[1]]))
for c in ("pf", "pfs"):
    same(f"{c} F1 Holm p", holm[c], report["bounds"][c]["F1"]["p_holm"], 1e-12)

# ---------------------------------------------------------------- the trend
xbar = Fraction(sum(X.values()), len(X))
sxx = sum((x - xbar) * x for x in X.values())
T = [sum((X[c] - xbar) * sum(g(c, m, v) for v in VS[c]) / len(VS[c]) for c in X) for m in MAPS]
b10 = float(10 * Fraction(100, 35) * sum(T) / sxx)
rep = report["trend"]
for c in X:
    same(f"trend: {c} gain points", round(100 * float(sum(sum(g(c, m, v) for v in VS[c]) for m in MAPS)) / (35 * len(VS[c])), 1),
         rep["designs"][c]["gain"]["points"])
same("trend b10", round(b10, 2), rep["T"]["b10_points_per_10_points"])
same("trend p (dense)", dense_p([int(12 * t) for t in T]), rep["T"]["p"], 1e-12)
same("trend p (split count)", mitm_p([int(12 * t) for t in T]), rep["T"]["p"], 1e-12)


def p_slope(b):
    vals = [(t - Fraction(str(b)) / 1000 * sxx) * 12 * 100000 for t in T]
    assert all(v.denominator == 1 for v in vals)
    return mitm_p([int(v) for v in vals])


lo, hi = rep["T"]["inverted_95"]
same(f"trend: end {lo} kept", p_slope(lo) >= 0.05, True)
same(f"trend: {round(lo - 0.01, 2)} rejected", p_slope(round(lo - 0.01, 2)) < 0.05, True)
same(f"trend: end {hi} kept", p_slope(hi) >= 0.05, True)
same(f"trend: {round(hi + 0.01, 2)} rejected", p_slope(round(hi + 0.01, 2)) < 0.05, True)
print("ALL SAME" if not bad else f"{bad} DIFFERENCES")
sys.exit(1 if bad else 0)
