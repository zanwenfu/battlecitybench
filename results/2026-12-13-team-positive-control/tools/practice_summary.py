"""A10 practice games (variations 26-28; never counted): each candidate's wins, its built-in coordination gain, and how
often a counted run of 35 maps x 3 variations would detect it. Free, no model. Reads the practice rows only.

    python3 -I practice_summary.py ROWS.jsonl [REPS]

For each family of four pairings (X, Y the two roles; P1's role first):
  matched = XY and YX (the two tanks cover different roles); doubled = XX and YY (both the same role).
  The built-in gain on a game is (W_XY + W_YX - W_XX - W_YY) / 2: matched minus doubled, each averaged over its two
  pairings, so each tank's own role is X half the time in both. Its sum over the practice games, per map, is tested as
  the counted report would test it (exact sign-flip by map; the A3b interval).
Teams played by realized draws, as the counted run plays them (tank 1's role by a fair coin; then the coordinated team
gives tank 2 the other role, the doubled team the same role, and the independent team its own fair coin):
  COORD - DOUBLED on a game is W(s, other) - W(s, s); COORD - INDEP is 0 when tank 2's coin gives the other role, and
  W(s, other) - W(s, s) when it gives the same role.
Power: REPS simulated counted runs; each draws 35 maps with replacement from the practice maps, each with its practice
variations (three a map), draws fresh coins, and tests the contrast exactly; "found" = exact two-sided p below the
level and the estimate above 0 (below 0 for a negative prediction). Also the same with Holm over two tests.
"""
import collections
import json
import random
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import pc_stats as S  # noqa: E402

FAMILIES = {"half": "LR", "par": "AB", "sh": "LR", "sp": "AB", "sdp": "AB"}


def load(path):
    rows = [json.loads(l) for l in open(path, encoding="utf-8") if l.strip()]
    w = collections.defaultdict(dict)
    for r in rows:
        key = (int(r["stage"]), int(r["seed"]))
        if key in w[r["team"]]:
            raise SystemExit(f"doubled game {r['team']} {key}")
        if r["replay_problems"]:
            raise SystemExit(f"replay problem in {r['log']}")
        w[r["team"]][key] = int(r["result"] == "won")
    return w


def family_games(w, fam):
    x, y = FAMILIES[fam]
    teams = {c: w.get(f"{fam}-{c}", {}) for c in (x + y, y + x, x + x, y + y)}
    keys = sorted(set.intersection(*(set(t) for t in teams.values()))) if all(teams.values()) else []
    return {k: {c: teams[c][k] for c in teams} for k in keys}, (x, y)


def by_map(values):
    """{(map, var): value} -> [sum over the map's variations] for the maps present, in order."""
    m = collections.defaultdict(lambda: 0)
    for (stage, _), v in values.items():
        m[stage] += v
    return [m[k] for k in sorted(m)]


def realized(g, xy, rnd, kind):
    x, y = xy
    other = {x: y, y: x}
    s = rnd.choice((x, y))
    w_match, w_double = g[s + other[s]], g[s + s]
    if kind == "doubled":
        return w_match - w_double
    t2 = rnd.choice((x, y))
    return 0 if t2 == other[s] else w_match - w_double


def power(games, xy, kind, reps, rnd, level=0.05, sign=1, partner=None):
    """Share of simulated counted runs (35 maps x the practice variations) that find the contrast; with partner (a
    function giving a second contrast's per-map stats for the same draw), also the share found with Holm over the two."""
    maps = sorted({k[0] for k in games})
    var_of = collections.defaultdict(list)
    for k in games:
        var_of[k[0]].append(k)
    found = found_holm = 0
    for _ in range(reps):
        pick = [rnd.choice(maps) for _ in range(35)]
        stats, stats2 = [], []
        for m in pick:
            if kind == "fixed":
                stats.append(sum(games[k] for k in var_of[m]))
            else:
                stats.append(sum(realized(games[k], xy, rnd, kind) for k in var_of[m]))
            if partner:
                stats2.append(partner(m))
        p = S.exact_p(stats)
        ok = p < level and sign * sum(stats) > 0
        found += ok
        if partner:
            p2 = S.exact_p(stats2)
            a, _ = S.holm([p, p2])
            found_holm += a < level and sign * sum(stats) > 0
    return found / reps, (found_holm / reps if partner else None)


def design_power(w, fam, reps, rnd, keep=1.0, level=0.05):
    """The chosen design (plan section 4) on simulated counted runs: C1, the 2 x 2 gain of family fam, and C2, ff minus
    heed, on the same 35 drawn maps, Holm over the two. keep < 1 shrinks C1's true gain to keep x the practice estimate
    without shrinking its noise: on each drawn game, with chance (1 - keep) / 2, the matched and the doubled pairings
    trade places (that game's gain changes sign).
    Returns the shares of runs in which C1 is found, C2 is found, and both, each with Holm."""
    games, (x, y) = family_games(w, fam)
    keys = [k for k in games if k in w["heed"] and k in w["ff"]]
    by = collections.defaultdict(list)
    for k in keys:
        by[k[0]].append(k)
    maps = sorted(by)
    f1 = f2 = both = 0
    for _ in range(reps):
        s1, s2 = [], []
        for m in (rnd.choice(maps) for _ in range(35)):
            a = b = 0
            for k in by[m]:
                g = games[k]
                gain = g[x + y] + g[y + x] - g[x + x] - g[y + y]
                a += -gain if rnd.random() < (1 - keep) / 2 else gain
                b += w["ff"][k] - w["heed"][k]
            s1.append(a)
            s2.append(b)
        h1, h2 = S.holm([S.exact_p(s1), S.exact_p(s2)])
        ok1, ok2 = h1 < level and sum(s1) > 0, h2 < level and sum(s2) < 0
        f1 += ok1
        f2 += ok2
        both += ok1 and ok2
    return f1 / reps, f2 / reps, both / reps


def main(path, reps):
    w = load(path)
    rnd = random.Random(20261213)
    print(f"practice rows: {path}")
    for team in sorted(w):
        g = w[team]
        vs = sorted({k[1] for k in g})
        print(f"  {team:8s} {sum(g.values()):3d} won of {len(g):3d}  (variations {vs})")
    print()
    for fam in FAMILIES:
        games, xy = family_games(w, fam)
        if not games:
            continue
        x, y = xy
        n = len(games)
        tot = {c: sum(g[c] for g in games.values()) for c in (x + y, y + x, x + x, y + y)}
        gain = {k: S.Fraction(g[x + y] + g[y + x] - g[x + x] - g[y + y], 2) for k, g in games.items()}
        stats = by_map(gain)
        lo, hi = S.interval(stats, 20261213, scale=2)
        print(f"{fam}: {n} games a pairing; wins {tot}; matched {tot[x + y] + tot[y + x]} of {2 * n}, doubled "
              f"{tot[x + x] + tot[y + y]} of {2 * n}")
        print(f"  built-in gain (matched minus doubled): {float(sum(gain.values())):+.1f} games of {n} "
              f"= {S.points(sum(gain.values()), n):+.1f} points (interval {S.points(lo, n):+.1f} to {S.points(hi, n):+.1f}; "
              f"exact p {S.exact_p(stats, 2):.4f}); expected COORD - INDEP is half of it")
        if len({k[1] for k in games}) >= 3:
            for kind in ("doubled", "indep"):
                pw, _ = power(games, xy, kind, reps, rnd)
                print(f"  power of COORD - {kind.upper()} at 35 maps x 3 variations, realized draws: {100 * pw:.0f}%")
            fixed = {k: S.Fraction(v) for k, v in gain.items()}
            pw, _ = power({k: v * 2 for k, v in fixed.items()}, xy, "fixed", reps, rnd)
            print(f"  power of the 2 x 2 gain itself (all four pairings on every game): {100 * pw:.0f}%")
    if "--design" in sys.argv:
        fam = sys.argv[sys.argv.index("--design") + 1]
        games, (x, y) = family_games(w, fam)
        print(f"\nthe chosen design, {fam} (C1) with ff minus heed (C2), Holm over the two, at 35 maps x 3 variations:")
        for v in sorted({k[1] for k in games}):
            g = [games[k] for k in games if k[1] == v]
            gain = sum(t[x + y] + t[y + x] - t[x + x] - t[y + y] for t in g) / 2
            print(f"  practice variation {v}: matched minus doubled {gain:+.1f} games of {len(g)} = {S.points(gain, len(g)):+.1f} points")
        for keep in (1.0, 0.75, 0.5, 0.25, 0.0):
            p1, p2, pb = design_power(w, fam, reps, random.Random(20261213), keep=keep)
            print(f"  true C1 gain {100 * keep:.0f}% of the practice estimate: C1 found {100 * p1:.0f}%, C2 found {100 * p2:.0f}%, both {100 * pb:.0f}%")
    hf = {k: w["heed"][k] - w["ff"][k] for k in w.get("ff", {}) if k in w.get("heed", {})}
    if hf:
        n = len(hf)
        stats = by_map(hf)
        lo, hi = S.interval(stats, 20261213)
        print(f"ff minus heed: {-sum(hf.values()):+d} games of {n} = {S.points(-sum(hf.values()), n):+.1f} points "
              f"(interval {S.points(-hi, n):+.1f} to {S.points(-lo, n):+.1f}; exact p {S.exact_p(stats):.2g})")
        if len({k[1] for k in hf}) >= 3:
            pw, _ = power({k: -v for k, v in hf.items()}, None, "fixed", reps, rnd, sign=-1)
            print(f"  power at 35 maps x 3 variations: {100 * pw:.0f}%")


if __name__ == "__main__":
    main(sys.argv[1], int(sys.argv[2]) if len(sys.argv) > 2 else 2000)
