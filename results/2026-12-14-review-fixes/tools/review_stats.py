"""Three free re-analyses the blind review of Mon 14 Dec 2026 asked for (research_notes/blind_review_2026-12-14.md).
Saved data only; no game is played and no model is called.

    python3 -I review_stats.py intervals   # fix 2: 95% intervals that agree with the exact tests
    python3 -I review_stats.py detection   # fix 3: how often 105 paired games catch A10's built-in gain
    python3 -I review_stats.py duels       # fix 5: an interval for the 81.7% head-to-head replication

intervals: every result below was tested with the exact two-sided sign-flip test by map, and its interval came from
resampling maps. The two can disagree (an interval that leaves out 0 beside p 0.094). Here each interval is instead the
set of shifts the same test does not reject: shift every game's (or moment's) difference by d points, so each map's
total moves by d x its number of games, and keep d when the exact p is 0.05 or more. Shifts are tried every 0.1 point,
so each end is exact to 0.1 point. The first line of each result re-computes the original p at a shift of 0 as a check.
The shifted test assumes that each map's total, less its shift, is as likely to be positive as negative; with a rare
outcome (Sol stays put 3-4% of the time) this is only roughly true, so those ends are approximate.

detection: A10 played all four strict pairings on the same 210 counted games, so the realized teams can be re-drawn.
Each simulated run keeps maps 1-35 and draws each map's 3 games with replacement from that map's 6 counted games (each
draw keeps the four pairings of one game together), then gives each game its pairing by the coins of pc_draws.py (the
plan's fixed table, by position), and runs the planned test (exact p below 0.05, estimate above 0). This is the plan's
own power model (A10 plan section 5, "fixed maps"), on the counted games instead of the practice games. Beside it: the
maps redrawn too (A3b's model), fresh coins in every run, and runs of 210 and 420 paired games.

duels: the 739 decided duels of the 11 later pairs (results/2026-11-12-duels-unseen/outputs/diag_new.jsonl); the agent
with more solo kills (research_notes/recheck_2026-11-14.md, the common105 table) is the predicted winner. Intervals:
the 35 maps resampled (10,000 draws, random.Random(1), the folder's own rule), and beside it the 11 pairs resampled.
"""
import collections
import json
import math
import random
import sys
from fractions import Fraction
from pathlib import Path

import numpy as np

ROOT = Path(__file__).resolve().parents[3]
A10 = ROOT / "results/2026-12-13-team-positive-control"
sys.path.insert(0, str(A10 / "tools"))
import pc_draws as D  # noqa: E402
import pc_stats as S  # noqa: E402

STEP = 10  # shifts every 1/STEP points
ALPHA = 0.05


# ---------------------------------------------------------------- the exact test, with integer values
def exact_p_int(values):
    """Exact two-sided sign-flip p for integer per-map values: the share of the 2^n sign flips whose total is at least
    as far from 0 as the observed total."""
    vals = [abs(int(v)) for v in values if v]
    obs = abs(int(sum(values)))
    if not vals:
        return 1.0
    g = 0
    for v in vals:
        g = math.gcd(g, v)
    vals = [v // g for v in vals]
    if obs % g:
        obs_cut = obs // g + 1  # |s| * g >= obs  <=>  |s| >= ceil(obs / g)
    else:
        obs_cut = obs // g
    t = sum(vals)
    dist = np.zeros(2 * t + 1)
    dist[t] = 1.0
    for x in vals:
        new = np.zeros_like(dist)
        new[x:] += dist[:-x]
        new[:-x] += dist[x:]
        dist = new
    idx = np.arange(-t, t + 1)
    return float(dist[np.abs(idx) >= obs_cut].sum() / dist.sum())


def p_at(stats, counts, scale, shift_tenths):
    """p of the test of 'every game's difference is shift points', shift = shift_tenths / STEP. stats: per-map totals
    in the statistic's units (whole multiples of 1/scale); counts: per-map numbers of games (or moments)."""
    mult = scale * 100 * STEP
    vals = []
    for d, k in zip(stats, counts):
        v = Fraction(d) * mult - Fraction(shift_tenths * k * scale)
        assert v.denominator == 1, (d, k, scale)
        vals.append(int(v))
    return exact_p_int(vals)


def invert(stats, counts, scale, est_points, span=60):
    """The 95% set of shifts the exact test does not reject, in points: (low, high, convex). Coarse scan every 1 point,
    then every 0.1 point next to each end."""
    centre = int(round(est_points))
    coarse = {j: p_at(stats, counts, scale, j * STEP) >= ALPHA for j in range(centre - span, centre + span + 1)}
    kept = [j for j, ok in coarse.items() if ok]
    if not kept:
        return None, None, False
    lo_j, hi_j = min(kept), max(kept)
    if lo_j == centre - span or hi_j == centre + span:
        raise SystemExit("the scan did not reach an end; widen span")
    convex = all(coarse[j] for j in range(lo_j, hi_j + 1))
    lo = next(t for t in range((lo_j - 1) * STEP, lo_j * STEP + 1) if p_at(stats, counts, scale, t) >= ALPHA)
    hi = next(t for t in range((hi_j + 1) * STEP, hi_j * STEP - 1, -1) if p_at(stats, counts, scale, t) >= ALPHA)
    return lo / STEP, hi / STEP, convex


# ---------------------------------------------------------------- data
def a10_rows():
    wins = collections.defaultdict(dict)
    for line in open(A10 / "outputs/attempt1/counted/rows.jsonl", encoding="utf-8"):
        r = json.loads(line)
        wins[r["team"]][(r["stage"], r["seed"])] = int(r["result"] == "won")
    return wins


def a10_contrasts():
    w = a10_rows()
    maps, var6, var3 = range(1, 36), range(29, 35), range(29, 32)
    out = {}

    def per_map(f, variations):
        return [sum(f(m, v) for v in variations) for m in maps], [len(variations)] * 35

    c1 = lambda m, v: Fraction(w["sp-AB"][m, v] + w["sp-BA"][m, v] - w["sp-AA"][m, v] - w["sp-BB"][m, v], 2)  # noqa
    h = lambda m, v: Fraction(w["half-LR"][m, v] + w["half-RL"][m, v] - w["half-LL"][m, v] - w["half-RR"][m, v], 2)  # noqa
    out["A10 C1, strict matched minus doubled (420 against 420)"] = per_map(c1, var6) + (2, 20261213)
    out["A10 C2, harmful teammate minus heeding team (210 against 210)"] = per_map(
        lambda m, v: w["ff"][m, v] - w["heed"][m, v], var6) + (1, 20261213)
    out["A10 H, soft halves matched minus doubled (420 against 420)"] = per_map(h, var6) + (2, 20261213)
    out["A10 C1 minus H (same 210 games)"] = per_map(lambda m, v: c1(m, v) - h(m, v), var6) + (2, 20261213)
    t = D.teams(D.draws())
    out["A10 R1, COORD minus DOUBLED (one run of 105 paired games)"] = per_map(
        lambda m, v: w["sp-" + t[m, v]["COORD"]][m, v] - w["sp-" + t[m, v]["DOUBLED"]][m, v], var3) + (1, 20261213)
    out["A10 R2, COORD minus INDEP (one run of 105 paired games)"] = per_map(
        lambda m, v: w["sp-" + t[m, v]["COORD"]][m, v] - w["sp-" + t[m, v]["INDEP"]][m, v], var3) + (1, 20261213)
    return out


def reask_contrasts():
    folder = ROOT / "results/2026-12-14-plan-removed-reask/outputs"
    mp = {json.loads(x)["id"]: json.loads(x)["map"] for x in
          (ROOT / "results/2026-11-17-content-probes/outputs/moments4.jsonl").read_text().splitlines() if x.strip()}
    out = {}
    for who, files in (("Haiku", ["answers_sample.jsonl", "answers_b1.jsonl", "answers_b2.jsonl", "answers_b3.jsonl"]),
                       ("Sol", ["answers_sol_sample.jsonl", "answers_sol_b1.jsonl", "answers_sol_b2.jsonl",
                                "answers_sol_b3.jsonl"])):
        ans = {}
        for f in files:
            for r in map(json.loads, filter(str.strip, (folder / f).read_text().splitlines())):
                ans.setdefault((r["id"], r["version"]), r)
        ok = lambda i, v: (i, v) in ans and not ans[(i, v)].get("error") and ans[(i, v)].get("move") is not None  # noqa
        ids = sorted({i for i, _ in ans})
        names = {"Haiku": ("Q1", "Q2"), "Sol": ("S1", "S2")}[who]
        for (x, y), name, what in ((("A0", "D0"), names[0], "the channel, plan removed (A0 - D0)"),
                                   (("A0", "N0"), names[1], "the real words, plan removed (A0 - N0)")):
            by, n = collections.defaultdict(int), collections.Counter()
            for i in ids:
                if ok(i, x) and ok(i, y):
                    by[mp[i]] += int(ans[(i, x)]["move"] == "stop") - int(ans[(i, y)]["move"] == "stop")
                    n[mp[i]] += 1
            ms = sorted(n)
            out[f"Re-ask, {who} {name}, {what}, {sum(n.values())} moments"] = ([by[m] for m in ms], [n[m] for m in ms], 1, None)
    return out


def pv_contrasts():
    folder = ROOT / "results/2026-12-08-partial-view-test/rows"
    won = collections.defaultdict(dict)
    for f in folder.glob("*.jsonl"):
        for r in map(json.loads, filter(str.strip, f.read_text().splitlines())):
            if r.get("view") == 8:
                won[r["team"]][(r["map"], r["variation"])] = int(bool(r["won"]))
    maps, vs = range(1, 36), (14, 15, 16)
    out = {}
    for name, a, b in (("P1, share minus share nothing (PS - PN)", "share", "none"),
                       ("P2a, share minus scrambled (PS - PX)", "share", "scrambled")):
        out[f"Partial view {name}, 105 pairs"] = ([sum(won[a][m, v] - won[b][m, v] for v in vs) for m in maps], [3] * 35, 1, None)
    return out


def a3b_contrasts():
    base = ROOT / "results/2026-12-08-team-gap-repeat/outputs"
    won = collections.defaultdict(dict)
    for f in sorted(base.glob("batch*/out/job/counted/rows_*.jsonl")):
        for r in map(json.loads, filter(str.strip, f.read_text().splitlines())):
            won[f.stem[5:]][(r["stage"], r["seed"])] = int(r["result"] == "won")  # the arm is in the file name
    maps, vs = range(1, 36), (17, 18, 19)
    out = {}
    for name, a, b in (("G, the gap (HEED - SEP3)", "HEED", "SEP3"), ("T, the tie (JNT5 - SEP5)", "JNT5", "SEP5"),
                       ("E, equal computation (SEP5 - JNT3)", "SEP5", "JNT3")):
        out[f"A3b {name}, 105 pairs"] = ([sum(won[a][m, v] - won[b][m, v] for v in vs) for m in maps], [3] * 35, 1, None)
    return out


def intervals():
    rows = {}
    for group in (a10_contrasts, reask_contrasts, pv_contrasts, a3b_contrasts):
        rows.update(group())
    out = []
    for name, (stats, counts, scale, seed) in rows.items():
        n = sum(counts)
        est = 100 * float(sum(Fraction(s) for s in stats)) / n
        p0 = p_at(stats, counts, scale, 0)
        lo, hi, convex = invert(stats, counts, scale, est)
        line = {"result": name, "games": n, "maps": len(stats), "estimate_points": round(est, 2), "exact_p": p0,
                "inverted_95": [lo, hi], "convex": convex}
        if seed is not None:  # A10's own resampling interval, re-computed as a check
            a, b = S.interval(stats, seed, scale=scale)
            line["resampled_95_recomputed"] = [round(100 * float(a) / n, 2), round(100 * float(b) / n, 2)]
        out.append(line)
        print(json.dumps(line), flush=True)
    out += sol_counts()
    return out


def poisson_upper(k, conf=0.975):
    """The exact one-sided Poisson upper limit for a count k (the mean whose chance of k or fewer is 1 - conf)."""
    lo, hi = 0.0, 100.0
    for _ in range(200):
        mu = (lo + hi) / 2
        cdf = sum(math.exp(-mu) * mu ** j / math.factorial(j) for j in range(k + 1))
        lo, hi = (mu, hi) if cdf > 1 - conf else (lo, mu)
    return hi


def sol_counts():
    """Sol stays put at 3-4% of moments, so the shifted test's symmetry assumption fails and its ends are too narrow.
    A bound that needs no such assumption: the moments where staying put rose (b) and fell (c); the effect is at most
    b / n, and b's exact Poisson 97.5% upper limit bounds that from above (conservative: it ignores c)."""
    folder = ROOT / "results/2026-12-14-plan-removed-reask/outputs"
    ans = {}
    for f in ("answers_sol_sample.jsonl", "answers_sol_b1.jsonl", "answers_sol_b2.jsonl", "answers_sol_b3.jsonl"):
        for r in map(json.loads, filter(str.strip, (folder / f).read_text().splitlines())):
            ans.setdefault((r["id"], r["version"]), r)
    ids = sorted({i for i, _ in ans})
    stay = lambda i, v: ans[(i, v)]["move"] == "stop"  # noqa: E731
    out = []
    for name, x, y in (("S1", "A0", "D0"), ("S2", "A0", "N0")):
        b = sum(1 for i in ids if stay(i, x) and not stay(i, y))
        c = sum(1 for i in ids if stay(i, y) and not stay(i, x))
        line = {"result": f"Sol {name} ({x} - {y}), counts", "moments": len(ids), "rose": b, "fell": c,
                "estimate_points": round(100 * (b - c) / len(ids), 2),
                "conservative_upper_points": round(100 * poisson_upper(b) / len(ids), 2)}
        out.append(line)
        print(json.dumps(line), flush=True)
    return out


# ---------------------------------------------------------------- fix 3
def detection(reps=10000):
    w = a10_rows()
    maps, var6 = list(range(1, 36)), list(range(29, 35))
    fixed = D.draws()  # (map, variation 29-31) -> (s, t2), the plan's table
    slots = [(29, 30, 31)[i % 3] for i in range(12)]  # positions beyond 3 reuse the table's three columns

    def game(m, v, s, t2, which):
        coord = w["sp-" + s + D.OTHER[s]][m, v]
        other = w["sp-" + s + s][m, v] if which == "R1" else w["sp-" + s + t2][m, v]
        return coord - other

    res = {}
    for model in ("fixed maps, plan's coins", "maps redrawn, plan's coins", "fixed maps, fresh coins"):
        for per_map in (3, 6, 12):
            for which in ("R1", "R2"):
                rnd = random.Random(f"{model}-{per_map}-{which}")
                n_reps = reps if (model.startswith("fixed maps, plan") and per_map == 3) else reps // 5 * 2
                found = est_sum = 0
                for _ in range(n_reps):
                    chosen = [rnd.choice(maps) for _ in maps] if model.startswith("maps redrawn") else maps
                    stats = []
                    for pos, m in enumerate(chosen):
                        tot = 0
                        for j in range(per_map):
                            v = rnd.choice(var6)
                            if model.endswith("fresh coins"):
                                s, t2 = rnd.choice("AB"), rnd.choice("AB")
                            else:
                                s, t2 = fixed[(maps[pos], slots[j])]
                            tot += game(m, v, s, t2, which)
                        stats.append(tot)
                    est_sum += sum(stats)
                    if sum(stats) > 0 and exact_p_int(stats) < 0.05:
                        found += 1
                key = f"{which}, {35 * per_map} paired games, {model}"
                res[key] = {"found_share": found / n_reps, "runs": n_reps,
                            "mean_gain_points": 100 * est_sum / (n_reps * 35 * per_map)}
                print(json.dumps({key: res[key]}), flush=True)
    return res


# ---------------------------------------------------------------- fix 5
SOLO = {"opus": 15.686, "sol": 15.448, "sonnet": 10.533, "haiku": 10.429, "luna": 10.238, "glm5": 8.667, "jev": 4.667}


def duels():
    rows = [json.loads(x) for x in (ROOT / "results/2026-11-12-duels-unseen/outputs/diag_new.jsonl").read_text().splitlines() if x.strip()]
    games = []
    for r in rows:
        if r["result"] not in ("p1", "p2"):
            continue
        winner = r[r["result"]]
        fav = max((r["p1"], r["p2"]), key=SOLO.get)
        games.append((r["stage"], tuple(sorted((r["p1"], r["p2"]))), int(winner == fav)))
    n, k = len(games), sum(g[2] for g in games)
    out = {"decided": n, "favourite_won": k, "share": 100 * k / n}
    for unit, key in (("maps", 0), ("pairs", 1)):
        by = collections.defaultdict(list)
        for g in games:
            by[g[key]].append(g[2])
        units = sorted(by)
        rnd, draws = random.Random(1), []
        for _ in range(10000):
            sel = [x for _ in units for x in by[rnd.choice(units)]]
            draws.append(100 * sum(sel) / len(sel))
        draws.sort()
        out[f"{unit}_resampled_95"] = [round(draws[249], 1), round(draws[9749], 1)]
        out[f"{unit}"] = len(units)
    by_pair = collections.defaultdict(lambda: [0, 0])
    for g in games:
        by_pair[g[1]][0] += g[2]
        by_pair[g[1]][1] += 1
    out["pairs_favourite_ahead"] = sum(1 for a, b in by_pair.values() if a > b - a)
    print(json.dumps(out))
    return out


if __name__ == "__main__":
    what = sys.argv[1] if len(sys.argv) > 1 else ""
    {"intervals": intervals, "detection": detection, "duels": duels}.get(what, lambda: print(__doc__))()
