"""A10, before any counted game: how often the plan's tests would come out, from the practice games (variations 26-28).
Free, no model. Reads the practice rows only.

    python3 -I pc_power.py PRACTICE_ROWS.jsonl [REPS] [--part families|fixed|redraw]

The counted run plays the same 35 maps on new variations. So each simulated counted run keeps maps 1-35 and, for each
map, draws its new games with replacement from that map's three practice games (each draw keeps the four pairings, heed
and ff of one practice game together). The main model ("fixed maps") is this one. A3b's model, which also redraws the 35
maps with replacement, is printed beside it.

C1 (strict letters, matched minus doubled; plan section 4) is also simulated with a smaller true gain than practice
showed, keeping its noise: on each drawn game, with chance (1 - share) / 2, the matched and the doubled pairings trade
places (that game's gain changes sign), so the expected gain is share x the practice estimate.
C1 and C2 are tested together with Holm, as the report does. R1 and R2 (the realized teams at 105 paired games, outside
the family) use the plan's fixed coin draws (pc_draws.py) for the 105 counted games; each is one run, so its power is how
often one run of 105 paired games catches the gain. The realized teams' mean wins are printed beside it.
H (the soft halves, matched minus doubled; secondary, outside the family) is drawn from the same practice games as C1, at
its own practice gain: how often it is found (exact p below 0.05, above 0) and how often its interval's upper end falls
below the margin (+12.38 points, 13 games of 105), as the plan predicts. For speed, the interval here is A3b's fast one
(2,000 resamples with random.choices); the report uses 10,000. "Dose shown" is C1 found (Holm) and H's upper end below
the margin in the same run.
C1 minus H (secondary, outside the family; plan section 4): the two splits' gains compared on the same games, per map
the sum of C1's statistic minus H's, from the same draws (C1 at its simulated share of the practice gain, H at its
practice gain); "found" is exact p below 0.05 with the estimate above 0, unadjusted. It uses no random numbers of its
own, so every other figure is the same as without it.
Each --part takes under 2 minutes at 2,000 repeats: families (every candidate, C1 alone, both models), fixed (the main
model) and redraw (A3b's model).
"""
import collections
import random
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import pc_draws as D  # noqa: E402
import pc_stats as S  # noqa: E402
import practice_summary as P  # noqa: E402

FAM, X, Y = "sp", "A", "B"
MARGIN_POINTS = S.points(13)


def practice_games(w):
    """{map: [one practice game: the four strict pairings, the four soft halves (keys LR, RL, LL, RR), heed and ff]}."""
    games, _ = P.family_games(w, FAM)
    half, _ = P.family_games(w, "half")
    by = collections.defaultdict(list)
    for k, g in sorted(games.items()):
        by[k[0]].append({**g, **half[k], "heed": w["heed"][k], "ff": w["ff"][k]})
    return by


def half_gain(g):
    return g["LR"] + g["RL"] - g["LL"] - g["RR"]


def upper_points(stats, n, rnd, b=2000):
    """The upper end of A3b's fast interval for per-map statistics in half games, in points of n games."""
    s = sorted(sum(rnd.choices(stats, k=len(stats))) for _ in range(b))
    return S.points(s[b - int(0.025 * b) - 1] / 2, n)


def gain(g):
    return g[X + Y] + g[Y + X] - g[X + X] - g[Y + Y]


def simulate(by, reps, k=3, share=1.0, redraw_maps=False, seed=20261213, with_h=False):
    rnd = random.Random(seed)
    brnd = random.Random(seed + 1)  # H's resamples have their own stream, so C1, C2, R1 and R2 draw as before
    maps = sorted(by)
    draws = D.teams(D.draws())
    keys = [(m, v) for v in D.VARIATIONS for m in D.MAPS]
    n = collections.Counter({"C1": 0, "C2": 0, "both": 0, "R1": 0, "R2": 0, "H found": 0, "H small": 0, "dose": 0,
                             "D found": 0})
    for _ in range(reps):
        picked = [rnd.choice(maps) for _ in maps] if redraw_maps else maps
        s1, s2, s3, r1, r2, s4 = [], [], [], [], [], []
        for i, m in enumerate(picked):
            a = b = c = d = e = 0
            for j in range(k):
                g = rnd.choice(by[m])
                x = gain(g)
                a += -x if rnd.random() < (1 - share) / 2 else x
                b += g["ff"] - g["heed"]
                e += half_gain(g)
                if k == 3:  # the realized teams on the counted games' fixed draws (map i + 1, variation 29 + j)
                    t = draws[keys[j * 35 + i]]
                    c += g[t["COORD"]] - g[t["DOUBLED"]]
                    d += g[t["COORD"]] - g[t["INDEP"]]
                    for team in ("COORD", "DOUBLED", "INDEP"):
                        n["wins " + team] += g[t[team]]
            s1.append(a), s2.append(b), s3.append(e), r1.append(c), r2.append(d), s4.append(a - e)
        h1, h2 = S.holm([S.exact_p(s1), S.exact_p(s2)])
        ok1, ok2 = h1 < 0.05 and sum(s1) > 0, h2 < 0.05 and sum(s2) < 0
        n["C1"] += ok1
        n["C2"] += ok2
        n["both"] += ok1 and ok2
        n["D found"] += S.exact_p(s4) < 0.05 and sum(s4) > 0
        if with_h:
            small = upper_points(s3, 35 * k, brnd) < MARGIN_POINTS
            n["H found"] += S.exact_p(s3) < 0.05 and sum(s3) > 0
            n["H small"] += small
            n["dose"] += ok1 and small
        if k == 3:
            n["R1"] += S.exact_p(r1) < 0.05 and sum(r1) > 0
            n["R2"] += S.exact_p(r2) < 0.05 and sum(r2) > 0
    return {key: v / reps for key, v in n.items()}


def family_chance(w, fam, reps, k=3, seed=20261213, redraw_maps=False):
    """C1 alone for any practice family (P.FAMILIES), at its practice gain: the share of simulated counted runs (35 maps
    x k new variations) with exact p below 0.05 and the gain above 0. Fixed maps, or (redraw_maps) the 35 maps redrawn
    with replacement too, as in A3b's model. Used to compare the candidates."""
    games, (x, y) = P.family_games(w, fam)
    by = collections.defaultdict(list)
    for key, g in sorted(games.items()):
        by[key[0]].append(g[x + y] + g[y + x] - g[x + x] - g[y + y])
    rnd = random.Random(seed)
    maps = sorted(by)
    found = 0
    for _ in range(reps):
        picked = [rnd.choice(maps) for _ in maps] if redraw_maps else maps
        st = [sum(rnd.choice(by[m]) for _ in range(k)) for m in picked]
        found += S.exact_p(st) < 0.05 and sum(st) > 0
    return found / reps


def main(path, reps, part):
    w = P.load(path)
    if part == "families":
        print("every candidate family, C1 alone (no Holm), fixed maps, at its own practice gain:")
        for fam in P.FAMILIES:
            print(f"  {fam}: 105 games a pairing {100 * family_chance(w, fam, reps):.0f}%, 210 {100 * family_chance(w, fam, reps, k=6):.0f}%")
        print("the same, with the maps redrawn too (A3b's model):")
        for fam in P.FAMILIES:
            print(f"  {fam}: 105 games a pairing {100 * family_chance(w, fam, reps, redraw_maps=True):.0f}%, "
                  f"210 {100 * family_chance(w, fam, reps, k=6, redraw_maps=True):.0f}%")
        return
    by = practice_games(w)
    est = sum(gain(g) for gs in by.values() for g in gs) / 2
    h_est = sum(half_gain(g) for gs in by.values() for g in gs) / 2
    print(f"practice: strict letters, matched minus doubled {est:+.1f} games of {sum(map(len, by.values()))} "
          f"({S.points(est, 105):+.1f} points); soft halves {h_est:+.1f} games ({S.points(h_est, 105):+.1f} points); "
          f"ff minus heed {sum(g['ff'] - g['heed'] for gs in by.values() for g in gs):+d} games")
    d_stats = [sum(gain(g) - half_gain(g) for g in by[m]) for m in sorted(by)]  # per map, in half games
    lo, hi = S.interval(d_stats, 20261213)
    print(f"practice, C1 minus H (strict letters' gain minus soft halves'): {sum(d_stats) / 2:+.1f} games of 105 "
          f"({S.points(sum(d_stats) / 2):+.1f} points; 95% interval {S.points(lo / 2):+.1f} to {S.points(hi / 2):+.1f}; "
          f"exact p {S.exact_p(d_stats):.4f}; exploratory: the strict letters were the best of five splits)")
    print(f"{reps} simulated counted runs each; 'found' = Holm-adjusted p below 0.05 with the predicted sign (R1, R2, H: "
          f"unadjusted); 'H small' = H's interval's upper end below +{MARGIN_POINTS:.2f} points; 'dose' = C1 found and H small")
    redraw = part == "redraw"
    print(f"\n{'maps redrawn too (A3b' + chr(39) + 's model)' if redraw else 'fixed maps (main)'}:")
    for k in (3, 6):
        for share in (1.0, 0.75, 0.5):
            r = simulate(by, reps, k=k, share=share, redraw_maps=redraw, with_h=share == 1.0)
            extra = f"; C1 minus H found {100 * r['D found']:.0f}%"
            if share == 1.0:
                extra += (f"; H found {100 * r['H found']:.0f}%, H small {100 * r['H small']:.0f}%, "
                         f"dose {100 * r['dose']:.0f}%")
            if k == 3 and share == 1.0:
                extra += (f"; R1 {100 * r['R1']:.0f}%, R2 {100 * r['R2']:.0f}% (one run of 105 paired games); mean wins "
                          f"of 105: COORD {r['wins COORD']:.1f}, DOUBLED {r['wins DOUBLED']:.1f}, INDEP {r['wins INDEP']:.1f}")
            print(f"  {35 * k} games a pairing, true C1 gain {100 * share:.0f}% of practice: C1 {100 * r['C1']:.0f}%, "
                  f"C2 {100 * r['C2']:.0f}%, both {100 * r['both']:.0f}%{extra}", flush=True)


if __name__ == "__main__":
    args = [a for a in sys.argv[1:] if not a.startswith("--")]
    part = sys.argv[sys.argv.index("--part") + 1] if "--part" in sys.argv else "fixed"
    args = [a for a in args if a != part]
    if part not in ("families", "fixed", "redraw"):
        raise SystemExit(f"unknown part {part}")
    main(args[0], int(args[1]) if len(args) > 1 else 2000, part)
