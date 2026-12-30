"""A3b, before any game: reproduce November's contrasts and estimate how often the planned readings come out.
Reads saved per-game rows only. Free, no model. Usage: python -I power_check.py REPO [REPS]

First written 8 Dec 2026, about 1:15 am ET. Extended the same night after the independent check, before the plan's
commit (the plan's "Changes after the independent check"):
- Holm's correction over G and E when JNT3 runs, and G alone when it does not;
- the tie's margin as whole games: 13 of 105 (12.38 points), ruled out only when the interval's upper end is 12 games
  or fewer;
- the tie's four readings in a fixed order, the first that applies wins: (a) a detectable difference, (b) the paper
  plan's check, (c) the margin reading, (d) inconclusive;
- how often the tie would be declared if the true joint gain were the margin itself;
- each simulated repeat draws one set of 35 maps and uses it for every contrast, as a real repeat plays every arm on
  the same games (the first version drew the maps separately for each contrast).

The interval rule (the analysis tool uses this same function): B = 10,000 resamples of the 35 maps with replacement,
each map with its three variations; a fresh random.Random(20261208) for each contrast; each resample is 35 calls of
randrange(35) over maps 1-35 in order. The resample totals are sorted from smallest to largest and numbered from 0;
the interval is the totals at positions 250 and 9,749 (the 251st and the 9,750th). Every total is a whole number of
games out of 105, so the ends are exact; points = 100 x games / 105, compared unrounded.
Inside -10.5 to +10.5 points: both ends count as inside, so in games each end is within 11 of 0 (11 games = 10.48).
The simulated repeats use 2,000 resamples drawn with random.choices, which is faster and has the same distribution.
"""
import collections, json, random, sys

repo = sys.argv[1]; reps = int(sys.argv[2]) if len(sys.argv) > 2 else 1000
SEED = 20261208
MARGIN_GAMES = 13          # the 15 Nov joint gain at the weaker level: 13 of 105 games, +12.38 points
WITHIN_GAMES = 11          # the paper plan's +-10.5 points, ends inside: 11 games (10.48 points); 12 games is 11.43


def load(p):
    return [json.loads(l) for l in open(f"{repo}/{p}")]


def wins(rows, arm=None):
    return {(int(x["stage"]), int(x["seed"])): int(x["result"] == "won") for x in rows if arm is None or x.get("arm") == arm}


pc = load("results/2026-11-15-positive-control/outputs/games.jsonl")
sc = load("results/2026-11-16-strong-control/outputs/games.jsonl")
heed = load("results/2026-11-14-team-fixes/outputs/team_pairs_heed.jsonl") + load("results/2026-11-15-haiku-team-power/outputs/heed78.jsonl")
ARMS = {"HEED": wins(heed), "SEP3": wins(pc, "separate"), "JNT3": wins(pc, "joint"), "SEP5": wins(sc, "separate"), "JNT5": wins(sc, "joint")}
VARS = (6, 7, 8)
for arm, w in ARMS.items():
    assert sorted(w) == [(m, v) for m in range(1, 36) for v in VARS], arm


def per_map(a, b):
    return [sum(ARMS[a][(m, v)] - ARMS[b][(m, v)] for v in VARS) for m in range(1, 36)]


def exact_p(d):
    dist = {0: 1}
    for x in d:
        nd = collections.Counter()
        for k, c in dist.items():
            nd[k + x] += c
            nd[k - x] += c
        dist = nd
    t = abs(sum(d))
    return sum(c for k, c in dist.items() if abs(k) >= t) / sum(dist.values())


def interval_games(d, rnd, b=10000):
    """The plan's interval in whole games (the rule in the docstring)."""
    n = len(d)
    s = sorted(sum(d[rnd.randrange(n)] for _ in range(n)) for _ in range(b))
    lo = int(0.025 * b)
    return s[lo], s[b - lo - 1]


def interval_games_fast(d, rnd, b=2000):
    """The same percentile interval for the simulated repeats, drawn with random.choices."""
    s = sorted(sum(rnd.choices(d, k=len(d))) for _ in range(b))
    lo = int(0.025 * b)
    return s[lo], s[b - lo - 1]


def pts(g):
    return 100 * g / 105


def holm(ps):
    """Holm-adjusted p values, in the order given."""
    order = sorted(range(len(ps)), key=lambda i: ps[i])
    adj, run = [0.0] * len(ps), 0.0
    for r, i in enumerate(order):
        run = max(run, min(1.0, (len(ps) - r) * ps[i]))
        adj[i] = run
    return adj


def tie_reading(d, lo, hi):
    """The tie's reading, in the fixed order: the first that applies wins."""
    if exact_p(d) < 0.05:
        return "a"
    if lo >= -WITHIN_GAMES and hi <= WITHIN_GAMES:
        return "b"
    if hi <= MARGIN_GAMES - 1:
        return "c"
    return "d"


print(f"November, reproduced (95% interval, 10,000 resamples of maps, a fresh random.Random({SEED}) per contrast):")
for a, b in (("HEED", "SEP3"), ("JNT5", "SEP5"), ("SEP5", "JNT3"), ("JNT3", "SEP3")):
    d = per_map(a, b)
    lo, hi = interval_games(d, random.Random(SEED))
    print(f"  {a} - {b}: {sum(d):+d} games, {pts(sum(d)):+.1f} points, exact p {exact_p(d):.4f}, "
          f"interval {lo:+d} to {hi:+d} games ({pts(lo):+.1f} to {pts(hi):+.1f} points)")
d = per_map("JNT5", "SEP5")
lo, hi = interval_games(d, random.Random(SEED))
print(f"  the tie's reading on November's own games: ({tie_reading(d, lo, hi)})")

rnd = random.Random(SEED)
G, E, T, J = per_map("HEED", "SEP3"), per_map("SEP5", "JNT3"), per_map("JNT5", "SEP5"), per_map("JNT3", "SEP3")
c = collections.Counter()
null = collections.Counter()
truth = collections.Counter()
for _ in range(reps):
    idx = [rnd.randrange(35) for _ in range(35)]                     # one set of maps for every contrast
    dg, de = [G[i] for i in idx], [E[i] for i in idx]
    pg, pe = exact_p(dg), exact_p(de)
    hg, he = holm([pg, pe])
    c["g_alone"] += pg < 0.05 and sum(dg) > 0                         # JNT3 not run: G is the only difference test
    c["g_holm"] += hg < 0.05 and sum(dg) > 0                          # JNT3 runs: Holm over G and E
    c["e_alone"] += pe < 0.05 and sum(de) > 0
    c["e_holm"] += he < 0.05 and sum(de) > 0
    c["g_or_e_holm"] += (hg < 0.05 and sum(dg) > 0) or (he < 0.05 and sum(de) > 0)
    # The tie if the truth is no difference with November's spread: each map's sign drawn at random
    dt = [T[i] * rnd.choice((1, -1)) for i in idx]
    lo, hi = interval_games_fast(dt, rnd)
    r = tie_reading(dt, lo, hi)
    null[r] += 1
    null["b_and_c"] += lo >= -WITHIN_GAMES and hi <= WITHIN_GAMES and hi <= MARGIN_GAMES - 1
    null["a_and_b"] += r == "a" and lo >= -WITHIN_GAMES and hi <= WITHIN_GAMES
    null["upper_le_13_as_first_coded"] += exact_p(dt) >= 0.05 and pts(hi) < 12.4
    # The tie if the true joint gain were the margin: JNT3 - SEP3 (+13 games) resampled on the same maps
    dj = [J[i] for i in idx]
    lo, hi = interval_games_fast(dj, rnd)
    r = tie_reading(dj, lo, hi)
    truth[r] += 1
    truth["upper_le_12"] += hi <= MARGIN_GAMES - 1
    truth["upper_below_12.4_as_first_coded"] += pts(hi) < 12.4

f = lambda x: f"{100 * x / reps:.1f}%"
print(f"\n{reps} simulated repeats (35 maps drawn with replacement from November's, each with its three pairs; the same maps"
      " for every contrast; random.Random(20261208)):")
print(f"  G, the gap HEED - SEP3, found if the truth is November's +14.3:")
print(f"    JNT3 not run (G alone, p < 0.05, above 0): {f(c['g_alone'])}")
print(f"    JNT3 runs (Holm over G and E, adjusted p < 0.05, above 0): {f(c['g_holm'])}")
print(f"  E, equal computation SEP5 - JNT3, found if the truth is November's +11.4: alone {f(c['e_alone'])}, "
      f"with Holm {f(c['e_holm'])}")
print(f"  JNT3 runs: G or E (or both) found, with Holm: {f(c['g_or_e_holm'])}")
print("  T, the tie JNT5 - SEP5, if the truth is no difference with November's spread (each map's sign drawn at random);"
      " readings in order, the first that applies:")
print(f"    (a) a detectable difference (unadjusted p < 0.05): {f(null['a'])}")
print(f"    (b) the paper plan's check, interval inside -10.5 to +10.5: {f(null['b'])}")
print(f"    (c) the margin reading, upper end 12 games or fewer: {f(null['c'])}")
print(f"    (d) inconclusive: {f(null['d'])}")
print(f"    overlaps: (b) and (c) both hold {f(null['b_and_c'])}; (a) and (b) both hold {f(null['a_and_b'])}; "
      f"no difference and upper end below 12.4 points as first coded (13 games counted as below) "
      f"{f(null['upper_le_13_as_first_coded'])}")
print("  T if the true joint gain were the margin (JNT3 - SEP3, +13 games, resampled on the same maps):")
print(f"    the tie is declared, (b) or (c): {f(truth['b'] + truth['c'])}; (a) {f(truth['a'])}, (d) {f(truth['d'])}")
print(f"    upper end 12 games or fewer, whatever the p: {f(truth['upper_le_12'])} "
      f"(below 12.4 points as first coded: {f(truth['upper_below_12.4_as_first_coded'])})")
