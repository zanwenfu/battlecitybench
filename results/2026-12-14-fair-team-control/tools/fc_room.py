"""Amendment 3, the room for coordination: the report (plan.md, Amendment 3). Free, no model; reads the rows only.

    python3 -I fc_room.py bounds ROWS.jsonl          # pf and pfs counted bounds on variations 49-54 (as pr's), Holm
    python3 -I fc_room.py trend ROWS.jsonl           # the planned trend test T, and its description
    python3 -I fc_room.py practice                   # the same trend statistic on the practice games (exploratory)
    python3 -I fc_room.py report ROWS.jsonl OUT.json # bounds and trend together, written to OUT.json

bounds: fc_report.counted (the code that made pr's bound) for pf and for pfs on variations 49-54, then Holm's
adjustment over the two F1 tests, and the readings of Amendment 3.

trend: eight split designs, each with a fixed x = how many points its doubled reference won fewer games than the
heeding team in practice, rounded to whole points (README's table): pf 0, pr 1, pfs 17, half 27, par 38, sh 42,
sdp 45, sp 54 (mean 28). Each design's built-in gain on map m is the mean over its fresh variations of
(W_XY + W_YX - W_XX - W_YY) / 2 (pf and pfs: 49-54; the other six: 49-50). The map's statistic is
T_m = sum over designs of (x - 28) x gain. The slope, in points of built-in gain per 10 points of shortfall, is
b10 = 10 x sum_d (x_d - 28) g_d / 2896, g_d the design's gain in points (2896 = sum of (x - 28) x x). The test is the
exact two-sided sign-flip test by map over all 2^35 flips, counted exactly by splitting the maps into 17 and 18
(every sum of each half, sorted, then counted). The 95% interval is the set of slopes the same test does not reject
(each map's statistic shifted by its expected value under that slope; every 0.01), with A3b's map-resampling
interval beside it. Refuses if any row has replay problems, a game appears twice, or a needed game is missing.
"""
import collections
import json
import random
import sys
from fractions import Fraction
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
sys.path.insert(0, str(HERE))
sys.path.insert(0, str(ROOT / "results/2026-12-13-team-positive-control/tools"))
import fc_report as FR  # noqa: E402
import pc_stats as S  # noqa: E402

MAPS = list(range(1, 36))
SEED = 20261215
BOUND_VS = tuple(range(49, 55))
TREND_VS = (49, 50)
# (code, the two sets, practice shortfall in whole points, fresh variations)
DESIGNS = [("pf", "AB", 0, BOUND_VS), ("pr", "AB", 1, TREND_VS), ("pfs", "AB", 17, BOUND_VS),
           ("half", "LR", 27, TREND_VS), ("par", "AB", 38, TREND_VS), ("sh", "LR", 42, TREND_VS),
           ("sdp", "AB", 45, TREND_VS), ("sp", "AB", 54, TREND_VS)]
XBAR = Fraction(sum(d[2] for d in DESIGNS), len(DESIGNS))
SXX = sum((d[2] - XBAR) * d[2] for d in DESIGNS)
assert XBAR == 28 and SXX == 2896
UNIT = 12  # every map statistic is a whole number of twelfths (gains in halves, means over 2 or 6 variations)
A10_MARGIN = S.points(13)  # +12.4 points, as in sections 4-5 and Amendment 2


def load_rows(path):
    w = collections.defaultdict(dict)
    for line in open(path, encoding="utf-8"):
        r = json.loads(line)
        if r["replay_problems"]:
            sys.exit(f"replay problems in {r['log']}")
        key = (r["stage"], r["seed"])
        if key in w[r["team"]]:
            sys.exit(f"{r['team']} {key} twice")
        w[r["team"]][key] = int(r["result"] == "won")
    return w


def teams_of(code, sets):
    x, y = sets
    return {"matched": [f"{code}-{x}{y}", f"{code}-{y}{x}"], "doubled": [f"{code}-{x}{x}", f"{code}-{y}{y}"]}


def require(w, designs, heed_vs):
    for code, sets, _, vs in designs:
        for t in sum(teams_of(code, sets).values(), []):
            missing = {(m, v) for m in MAPS for v in vs} - set(w[t])
            if missing:
                sys.exit(f"{t}: {len(missing)} games missing")
    missing = {(m, v) for m in MAPS for v in heed_vs} - set(w["heed"])
    if missing:
        sys.exit(f"heed: {len(missing)} games missing")


def gain(w, code, sets, m, v):
    t = teams_of(code, sets)
    return Fraction(sum(w[a][m, v] for a in t["matched"]) - sum(w[a][m, v] for a in t["doubled"]), 2)


# ---------------------------------------------------------------- the exact test, counted over all 2^n flips
def half_sums(vals):
    s = np.zeros(1, dtype=np.int64)
    for x in vals:
        s = np.concatenate([s + x, s - x])
    return s


def exact_p(vals):
    """Exact two-sided sign-flip p for whole-number per-map values: the share of the 2^n flips whose total is at least
    as far from 0 as the observed total (meet in the middle; exact integer counts)."""
    vals = [int(v) for v in vals]
    obs = abs(sum(vals))
    if obs == 0:
        return 1.0
    k = len(vals) // 2
    a, b = np.sort(half_sums(vals[:k])), half_sums(vals[k:])
    ge = len(a) - np.searchsorted(a, obs - b, side="left")
    le = np.searchsorted(a, -obs - b, side="right")
    return int(ge.sum() + le.sum()) / (len(a) * len(b))


def trend_stats(w, designs):
    """Per-map T_m (Fractions) and each design's gain in points."""
    per_design = {}
    T = [Fraction(0)] * len(MAPS)
    for code, sets, x, vs in designs:
        g = [sum(gain(w, code, sets, m, v) for v in vs) / len(vs) for m in MAPS]
        per_design[code] = 100 * float(sum(g)) / len(MAPS)
        T = [t + (x - XBAR) * gm for t, gm in zip(T, g)]
    return T, per_design


def b10_of(T):
    return float(10 * Fraction(100, len(MAPS)) * sum(T) / SXX)


def p_at_slope(T, j):
    """p of 'the slope is j/100 points of gain per 10 points of shortfall'. Under that slope each map's T has expected
    value (j/1000 / 100) x SXX; whole numbers: 100000 x 12 x T - 12 x SXX x j, divided by 32."""
    vals = []
    for t in T:
        v = Fraction(100000 * UNIT) * t - UNIT * SXX * j
        v = v / 32
        assert v.denominator == 1
        vals.append(int(v))
    return exact_p(vals)


def invert_slope(T, est, span=600):
    centre = int(round(est * 100))
    coarse = {j: p_at_slope(T, j) >= 0.05 for j in range(centre - span, centre + span + 1, 10)}
    kept = [j for j, ok in coarse.items() if ok]
    if not kept:
        return None, None, False
    lo_j, hi_j = min(kept), max(kept)
    if lo_j <= centre - span or hi_j >= centre + span:
        raise SystemExit("the scan did not reach an end; widen span")
    convex = all(coarse[j] for j in range(lo_j, hi_j + 1, 10))
    lo = next(j for j in range(lo_j - 10, lo_j + 1) if p_at_slope(T, j) >= 0.05)
    hi = next(j for j in range(hi_j + 10, hi_j - 1, -1) if p_at_slope(T, j) >= 0.05)
    return lo / 100, hi / 100, convex


def design_interval(w, code, sets, vs):
    """One design's gain: the exact-test interval by inversion (review_stats, VI.121) and its p; descriptive."""
    sys.path.insert(0, str(ROOT / "results/2026-12-14-review-fixes/tools"))
    import review_stats as RS
    stats = [sum(gain(w, code, sets, m, v) for v in vs) for m in MAPS]
    counts = [len(vs)] * len(MAPS)
    est = 100 * float(sum(stats)) / sum(counts)
    lo, hi, _ = RS.invert(stats, counts, 2, est)
    return {"points": round(est, 1), "p": RS.p_at(stats, counts, 2, 0), "inverted_95": [lo, hi]}


def pct(w, teams, vs):
    return 100 * sum(w[t][m, v] for t in teams for m in MAPS for v in vs) / (len(teams) * len(MAPS) * len(vs))


def trend(path):
    w = load_rows(path)
    require(w, DESIGNS, BOUND_VS)
    T, per_design = trend_stats(w, DESIGNS)
    est = b10_of(T)
    p = exact_p([UNIT * t for t in T])
    lo, hi, convex = invert_slope(T, est)
    rlo, rhi = S.interval(T, SEED, scale=UNIT)
    out = {"T": {"b10_points_per_10_points": round(est, 2), "p": p, "inverted_95": [lo, hi], "inverted_convex": convex,
                 "resampled_95": [round(b10_of([rlo]), 2), round(b10_of([rhi]), 2)]}}
    out["T_reading"] = ("(a) found: the gain grows with the reference's shortfall" if p < 0.05 and est > 0 else
                        "(b) found the other way: the gain shrinks as the reference is weakened" if p < 0.05 else
                        "(c) not found")
    rows = {}
    for code, sets, x, vs in DESIGNS:
        t = teams_of(code, sets)
        d = design_interval(w, code, sets, vs)
        rows[code] = {"x_practice_shortfall": x, "variations": f"{vs[0]}-{vs[-1]}",
                      "wins": {a: sum(w[a][m, v] for m in MAPS for v in vs) for a in t["matched"] + t["doubled"]},
                      "games_a_pairing": len(MAPS) * len(vs),
                      "matched_pct": round(pct(w, t["matched"], vs), 1), "doubled_pct": round(pct(w, t["doubled"], vs), 1),
                      "heed_pct_same_games": round(pct(w, ["heed"], vs), 1),
                      "fresh_shortfall": round(pct(w, ["heed"], vs) - pct(w, t["doubled"], vs), 1),
                      "gain": d}
        assert abs(d["points"] - round(per_design[code], 1)) < 1e-9
    out["designs"] = rows
    # Descriptive only (biased upward by design: the fresh shortfall and the gain share the doubled arm's games).
    xs = [rows[c]["fresh_shortfall"] for c, *_ in DESIGNS]
    ys = [per_design[c] for c, *_ in DESIGNS]
    mx, my = sum(xs) / len(xs), sum(ys) / len(ys)
    out["descriptive_slope_on_fresh_shortfall_b10"] = round(
        10 * sum((a - mx) * (b - my) for a, b in zip(xs, ys)) / sum((a - mx) ** 2 for a in xs), 2)
    print(json.dumps(out, indent=1))
    return out


def bounds(path):
    out = {}
    for code in ("pf", "pfs"):
        out[code] = FR.counted(path, code, BOUND_VS)
    holm = S.holm([out[c]["F1"]["p"] for c in ("pf", "pfs")])
    for c, h in zip(("pf", "pfs"), holm):
        f1 = out[c]["F1"]
        f1["p_holm"] = h
        f1["reading"] = ("(a) a detected gain" if h < 0.05 and f1["points"] > 0 else
                         "(b) small: at most %.1f points" % f1["inverted_95"][1] if f1["inverted_95"][1] < A10_MARGIN else
                         "(c) inconclusive")
        if f1["inverted_95"][1] < 0:
            f1["reading"] += "; a detected loss"
        out[c].pop("F1_reading", None)
    print(json.dumps({"Holm_over_F1_of_pf_and_pfs": {c: out[c]["F1"] for c in ("pf", "pfs")}}, indent=1))
    return out


def practice():
    """The trend statistic on the practice games (exploratory; the games the README's table came from): pr, pf, pfs on
    variations 40-42 (this folder's practice), A10's five splits on 26-28 (A10's practice). Every design uses its three
    practice variations."""
    w = collections.defaultdict(dict)
    for f in (HERE.parent / "practice/rows.jsonl", ROOT / "results/2026-12-13-team-positive-control/practice/rows.jsonl"):
        for k, v in load_rows(f).items():
            w[k].update(v)
    designs = [(c, s, x, (40, 41, 42) if c in ("pr", "pf", "pfs") else (26, 27, 28)) for c, s, x, _ in DESIGNS]
    T, per_design = trend_stats(w, designs)
    est = b10_of(T)
    vals = [UNIT * t for t in T]
    assert all(Fraction(v).denominator == 1 for v in vals)
    out = {"gains": {c: round(g, 1) for c, g in per_design.items()}, "b10": round(est, 2), "p": exact_p(vals)}
    lo, hi, _ = invert_slope(T, est)
    out["inverted_95"] = [lo, hi]
    # Cross-check of the exact count against the repository's convolution test (review_stats.exact_p_int).
    sys.path.insert(0, str(ROOT / "results/2026-12-14-review-fixes/tools"))
    import review_stats as RS
    out["p_by_convolution"] = RS.exact_p_int([int(v) for v in vals])
    # How often the planned test would find the practice slope at the planned sizes (a resampling estimate): each map
    # keeps its map, and each design draws its planned number of games (6 for pf and pfs, 2 for the others) with
    # replacement from that map's three practice games, the four pairings of a game kept together.
    rnd, found, reps = random.Random(SEED), 0, 2000
    for _ in range(reps):
        Tr = [Fraction(0)] * len(MAPS)
        for (code, sets, x, pvs), (_, _, _, fvs) in zip(designs, DESIGNS):
            for i, m in enumerate(MAPS):
                g = sum(gain(w, code, sets, m, rnd.choice(pvs)) for _ in fvs) / len(fvs)
                Tr[i] += (x - XBAR) * g
        if b10_of(Tr) > 0 and exact_p([UNIT * t for t in Tr]) < 0.05:
            found += 1
    out["found_at_planned_sizes_resampling"] = found / reps
    print(json.dumps(out, indent=1))
    return out


if __name__ == "__main__":
    a = sys.argv[1:]
    if a and a[0] == "bounds":
        bounds(a[1])
    elif a and a[0] == "trend":
        trend(a[1])
    elif a and a[0] == "practice":
        practice()
    elif a and a[0] == "report":
        both = {"bounds": bounds(a[1]), "trend": trend(a[1])}
        Path(a[2]).write_text(json.dumps(both, indent=1) + "\n")
    else:
        print(__doc__)
