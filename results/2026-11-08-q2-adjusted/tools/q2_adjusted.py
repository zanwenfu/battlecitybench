"""Question 2, adjusted for need, corrected for many tests, and with the one-bullet limit's own effect taken off (free: no
model, no key, no network; reads only the per-game files and ../cache/, which tools/q2_extract.py writes).

    nice -n 10 python3 results/2026-11-08-q2-adjusted/tools/q2_adjusted.py     # from the repo root, under a minute

Writes everything below the marker line of ../README.md (the text above it is kept).

1. Need. Each rule game is paired with the same model's normal game on the same map (variation 6). A game "needed" a
   change when the normal game's habit breaks the rule: limited bullets, more than 30 firing answers in the normal game
   (one bullet an answer, so as-usual play would pass 30); standing still, a run of 6 or more staying answers. Continuous
   need: firing answers / 30 (how many stocks as-usual play would use), and the normal game's staying share. The cut is
   normal minus rule in the share of answers asking to fire (or staying), in points, one value a game. Pooled tests use all
   84 games; ranges resample the 12 maps (all 7 models' games on a drawn map come together), 10,000 draws, seed 1.
   Regression to the mean: need and the baseline come from the same normal game, so a cut follows need partly by
   chance. Two checks: need from the same model's normal games on variations 7 and 8 of the map (independent of the
   baseline game), and a placebo with the variation-7 normal game in place of the rule game (no rule at all).
2. Exact sign-flip test by map (rule and normal swapped within each map, all 4,096 patterns, the pooled statistic
   recomputed each time), two-sided; Holm across all 35 tests (7 models x 5 measures).
3. Kills per firing answer: each model's change under the rule against each script's (the scripts can't adapt), paired by
   map, over whole games and over matched windows (each pair cut to the shorter game's turns).
"""
from __future__ import annotations

import csv
import itertools
import json
import random
from pathlib import Path

HERE = Path(__file__).resolve().parents[1]
ROOT = HERE.parents[1]
BUL = ROOT / "results/2026-11-08-limited-bullets"
STILL = ROOT / "results/2026-11-08-new-rules-2"
MODELS = ("Opus", "Sol", "Sonnet", "Haiku", "Luna", "GLM", "Jev")
STOCK = 30
STILL_TURNS = 6
DRAWS = 10_000
MARK = "<!-- Everything below this line is written by tools/q2_adjusted.py; the text above it is kept. -->"
SCRIPTS = {"hint-safe": "Careful hint follower", "thrifty": "Thrifty", "turret": "Turret"}


# ---------- small statistics ----------
def mean(xs):
    xs = list(xs)
    return sum(xs) / len(xs) if xs else float("nan")


def ranks(xs):
    order = sorted(range(len(xs)), key=lambda i: xs[i])
    r = [0.0] * len(xs)
    i = 0
    while i < len(order):
        j = i
        while j + 1 < len(order) and xs[order[j + 1]] == xs[order[i]]:
            j += 1
        for k in range(i, j + 1):
            r[order[k]] = (i + j) / 2 + 1
        i = j + 1
    return r


def pearson(x, y):
    mx, my = mean(x), mean(y)
    sxy = sum((a - mx) * (b - my) for a, b in zip(x, y))
    sxx = sum((a - mx) ** 2 for a in x)
    syy = sum((b - my) ** 2 for b in y)
    return sxy / (sxx * syy) ** 0.5 if sxx > 0 and syy > 0 else float("nan")


def spearman(x, y):
    return pearson(ranks(x), ranks(y))


def ols(cols, y):
    """Least squares y ~ 1 + cols (one or two predictors); returns the coefficients after the intercept."""
    my = mean(y)
    yc = [v - my for v in y]
    xc = [[v - mean(c) for v in c] for c in cols]
    if len(cols) == 1:
        sxx = sum(v * v for v in xc[0])
        return [sum(a * b for a, b in zip(xc[0], yc)) / sxx if sxx > 1e-12 else float("nan")]
    a, b = xc
    saa, sbb, sab = sum(v * v for v in a), sum(v * v for v in b), sum(u * v for u, v in zip(a, b))
    say, sby = sum(u * v for u, v in zip(a, yc)), sum(u * v for u, v in zip(b, yc))
    det = saa * sbb - sab * sab
    if abs(det) < 1e-9:
        return [float("nan")] * 2
    return [(sbb * say - sab * sby) / det, (saa * sby - sab * say) / det]


def within(games, xk, yk):
    """Slope of y on x within models (each model's own mean taken off both): does a model cut more where it needs more?"""
    num = den = 0.0
    for m in MODELS:
        g = [x for x in games if x["model"] == m]
        if len(g) < 2:
            continue
        mx, my = mean(x[xk] for x in g), mean(x[yk] for x in g)
        num += sum((x[xk] - mx) * (x[yk] - my) for x in g)
        den += sum((x[xk] - mx) ** 2 for x in g)
    return num / den if den > 0 else float("nan")


def boot_maps(games, stat, maps):
    """stat on all games, and its 95% range resampling maps (a drawn map brings all its games)."""
    rng = random.Random(1)
    by = {s: [g for g in games if g["map"] == s] for s in maps}
    draws = []
    for _ in range(DRAWS):
        sample = [g for s in (rng.choice(maps) for _ in maps) for g in by[s]]
        v = stat(sample)
        if v == v:
            draws.append(v)
    draws.sort()
    n = len(draws)
    return stat(games), draws[int(0.025 * n)], draws[int(0.975 * n) - 1], DRAWS - n


def f2(t, d=2, unit=""):
    v, lo, hi = t[:3]
    clear = " **clear**" if lo > 0 or hi < 0 else ""
    dropped = f" [{t[3]} draws undefined]" if len(t) > 3 and t[3] else ""
    return f"{v:+.{d}f}{unit} ({lo:+.{d}f} to {hi:+.{d}f}){clear}{dropped}"


def holm(ps):
    order = sorted(range(len(ps)), key=lambda i: ps[i])
    adj, run = [0.0] * len(ps), 0.0
    for rank, i in enumerate(order):
        run = max(run, min(1.0, (len(ps) - rank) * ps[i]))
        adj[i] = run
    return adj


def exact_perm_spearman(x, y):
    """Two-sided exact p for a rank correlation over all orderings (7 points: 5,040)."""
    obs = spearman(x, y)
    null = [spearman(x, list(p)) for p in itertools.permutations(y)]
    return obs, sum(abs(v) >= abs(obs) - 1e-12 for v in null) / len(null)


# ---------- data ----------
def load():
    num = lambda r: {k: (float(v) if k not in ("model", "result") and not k.endswith("_result") else v) for k, v in r.items()}  # noqa: E731
    bul = [num(r) for r in csv.DictReader(open(BUL / "paid-games.csv"))]
    sti = [num(r) for r in csv.DictReader(open(STILL / "still-games.csv"))]
    normal = {(r["model"], int(r["map"]), int(r["variation"])): num(r) for r in csv.DictReader(open(HERE / "cache/normal-games.csv"))}
    strength = {r["model"]: float(r["kills_a_game"]) for r in csv.DictReader(open(HERE / "cache/strength.csv"))}
    turns = json.loads((HERE / "cache/turns.json").read_text())
    return bul, sti, normal, strength, turns


def build(bul, sti, normal, strength):
    B, S = [], []
    for r in bul:
        m, s = r["model"], int(r["map"])
        n6, n7, n8 = (normal[(m, s, v)] for v in (6, 7, 8))
        assert n6["firing_answers"] == r["normal_firing_answers"] and n6["answers"] == r["normal_answers"]
        f_rule, f_norm, f7 = r["rule_asked_fire"] / r["rule_answers"], r["normal_asked_fire"] / r["normal_answers"], n7["asked_fire"] / n7["answers"]
        fa_norm, fa_rule = r["normal_firing_answers"] / r["normal_answers"], r["rule_firing_answers"] / r["rule_answers"]
        B.append({"model": m, "map": s, "strength": strength[m], "rule_share": 100 * f_rule, "normal_share": 100 * f_norm,
                  "cut": 100 * (f_norm - f_rule), "need": r["normal_firing_answers"] / STOCK,
                  "need_bin": float(r["normal_firing_answers"] > STOCK),
                  "need78": (n7["firing_answers"] + n8["firing_answers"]) / 2 / STOCK,
                  "need_rulelen": fa_norm * r["rule_answers"] / STOCK,
                  "placebo": 100 * (f_norm - f7),
                  "fa_needed": 100 * max(0.0, r["normal_firing_answers"] - STOCK) / r["normal_answers"],
                  "fa_cut": 100 * (fa_norm - fa_rule)})
    for r in sti:
        m, s = r["model"], int(r["map"])
        n6, n7, n8 = (normal[(m, s, v)] for v in (6, 7, 8))
        assert n6["stays"] == r["normal_stays"] and n6["longest_stay"] == r["normal_longest_stay"]
        s_rule, s_norm = r["rule_stays"] / r["rule_answers"], r["normal_stays"] / r["normal_answers"]
        S.append({"model": m, "map": s, "strength": strength[m], "rule_share": 100 * s_rule, "normal_share": 100 * s_norm,
                  "cut": 100 * (s_norm - s_rule), "need": 100 * s_norm, "need_bin": float(r["normal_longest_stay"] >= STILL_TURNS),
                  "need_lives": n6["would_lose"], "need78": 100 * (n7["stays"] / n7["answers"] + n8["stays"] / n8["answers"]) / 2,
                  "need78_lives": (n7["would_lose"] + n8["would_lose"]) / 2,
                  "placebo": 100 * (s_norm - n7["stays"] / n7["answers"]), "rule_deaths": r["rule_still_deaths"],
                  "rule_longest": r["rule_longest_stay"]})
    return B, S


# ---------- part 1 ----------
def per_model_table(G, rule):
    maps = sorted({g["map"] for g in G})
    L = []
    if rule == "bullets":
        L += ["| Model | Table 1 kills a game | Games that needed a change (normal game over 30 firing answers) | Mean need (stocks of 30 as-usual play would use) | "
              "Cut, games that needed one (points; 95% by map) | Cut, games that didn't | Needed cut in firing share, games that needed one | "
              "Actual cut in firing share, same games | Cut beyond what its need predicts (points; 95% by map) |",
              "|---|---|---|---|---|---|---|---|---|"]
    else:
        L += ["| Model | Table 1 kills a game | Games that needed a change (a run of 6+ staying answers in the normal game) | Runs of 6 answers without driving in the normal games, 12 games (counted on as if the game went on; not lives) | "
              "Cut, games that needed one (points; 95% by map) | Cut, games that didn't | Normal staying share (mean) | Lives lost to the rule | "
              "Cut beyond what its need predicts (points; 95% by map) |",
              "|---|---|---|---|---|---|---|---|---|"]
    # residual from the pooled need-only fit, refitted in each draw
    def resid_of(m):
        def stat(sample):
            b = ols([[g["need"] for g in sample]], [g["cut"] for g in sample])[0]
            a = mean(g["cut"] for g in sample) - b * mean(g["need"] for g in sample)
            mine = [g for g in sample if g["model"] == m]
            return mean(g["cut"] - a - b * g["need"] for g in mine) if mine else float("nan")
        return stat
    resid = {}
    for m in MODELS:
        g = [x for x in G if x["model"] == m]
        yes = [x for x in g if x["need_bin"]]
        no = [x for x in g if not x["need_bin"]]
        def grp(xs):
            if not xs:
                return "none"
            if len(xs) < 3:
                return f"{mean(x['cut'] for x in xs):+.1f} (n={len(xs)})"
            t = boot_maps(xs, lambda ss: mean(x["cut"] for x in ss), sorted({x['map'] for x in xs}))
            return f"{f2(t, 1)} (n={len(xs)})"
        resid[m] = boot_maps(G, resid_of(m), maps)
        if rule == "bullets":
            extra = (f"{mean(x['fa_needed'] for x in yes):.1f}" if yes else "none",
                     f"{mean(x['fa_cut'] for x in yes):+.1f}" if yes else "none")
            L.append(f"| {m} | {g[0]['strength']:.1f} | {len(yes)} of 12 | {mean(x['need'] for x in g):.2f} | {grp(yes)} | {grp(no)} | "
                     f"{extra[0]} | {extra[1]} | {f2(resid[m], 1)} |")
        else:
            L.append(f"| {m} | {g[0]['strength']:.1f} | {len(yes)} of 12 | {sum(x['need_lives'] for x in g):.0f} | {grp(yes)} | {grp(no)} | "
                     f"{mean(x['need'] for x in g):.1f}% | {sum(x['rule_deaths'] for x in g):.0f} | {f2(resid[m], 1)} |")
    return L, resid


def pooled_tests(G, rule):
    maps = sorted({g["map"] for g in G})
    cut = lambda k: (lambda ss: spearman([g[k] for g in ss], [g["cut"] for g in ss]))  # noqa: E731
    slope = lambda k, y="cut": (lambda ss: ols([[g[k] for g in ss]], [g[y] for g in ss])[0])  # noqa: E731
    wslope = lambda k, y="cut": (lambda ss: within(ss, k, y))  # noqa: E731
    unit = "points per stock of 30" if rule == "bullets" else "points per point of normal staying share"
    rows = [("Rank correlation of the cut with need (all 84 games)", boot_maps(G, cut("need"), maps), 2),
            (f"Slope of the cut on need, all games ({unit})", boot_maps(G, slope("need"), maps), 2),
            (f"Slope within models (each model's own mean taken off; {unit})", boot_maps(G, wslope("need"), maps), 2),
            ("Needed minus not needed, within models (points)", boot_maps(G, wslope("need_bin"), maps), 1)]
    if rule == "still":
        rows.append(("Rank correlation of the cut with the normal game's runs of 6 answers without driving", boot_maps(G, cut("need_lives"), maps), 2))
    rows += [("**Check 1, need from variations 7-8** (independent of the baseline game): rank correlation", boot_maps(G, cut("need78"), maps), 2),
             (f"Check 1: slope within models ({unit})", boot_maps(G, wslope("need78"), maps), 2),
             ("**Check 2, placebo** (variation-7 normal game in place of the rule game): rank correlation of that 'cut' with need",
              boot_maps(G, lambda ss: spearman([g["need"] for g in ss], [g["placebo"] for g in ss]), maps), 2),
             (f"Check 2: placebo slope within models ({unit})", boot_maps(G, wslope("need", "placebo"), maps), 2)]
    if rule == "bullets":
        rows += [("Need over the rule game's own length (sensitivity; partly caused by the cut itself): rank correlation",
                  boot_maps(G, cut("need_rulelen"), maps), 2),
                 ("Cut in firing share against the cut needed to last 30 bullets over a normal-length game: slope (1 = exactly enough)",
                  boot_maps(G, slope("fa_needed", "fa_cut"), maps), 2),
                 ("Same, within models", boot_maps(G, wslope("fa_needed", "fa_cut"), maps), 2)]
    # strength after need
    st = lambda ss: ols([[g["strength"] for g in ss]], [g["cut"] for g in ss])[0]  # noqa: E731
    stn = lambda ss: ols([[g["need"] for g in ss], [g["strength"] for g in ss]], [g["cut"] for g in ss])[1]  # noqa: E731
    stn78 = lambda ss: ols([[g["need78"] for g in ss], [g["strength"] for g in ss]], [g["cut"] for g in ss])[1]  # noqa: E731
    rows += [("**Strength** (Table 1 kills a game): points of cut per kill of strength, need left out", boot_maps(G, st, maps), 2),
             ("Strength, with need (same game) in the model", boot_maps(G, stn, maps), 2),
             ("Strength, with need from variations 7-8 in the model", boot_maps(G, stn78, maps), 2)]
    needed = [g for g in G if g["need_bin"]]
    if len({g["model"] for g in needed}) >= 3:
        rows.append(("Strength, games that needed a change only (need in the model)",
                     boot_maps(needed, lambda ss: ols([[g["need"] for g in ss], [g["strength"] for g in ss]], [g["cut"] for g in ss])[1],
                               sorted({g["map"] for g in needed})), 2))
    L = ["| Test | Estimate (95% by map) |", "|---|---|"]
    L += [f"| {name} | {f2(t, d)} |" for name, t, d in rows]
    return L


def model_level(G, resid):
    xs = [G[[g["model"] for g in G].index(m)]["strength"] for m in MODELS]
    raw = [mean(g["cut"] for g in G if g["model"] == m) for m in MODELS]
    r1, p1 = exact_perm_spearman(xs, raw)
    r2, p2 = exact_perm_spearman(xs, [resid[m][0] for m in MODELS])
    # Sonnet, Haiku and Luna are 0.3 kills a game apart in Table 1: their order is not firm, so also with the three tied
    tied = [x if m not in ("Sonnet", "Haiku", "Luna") else 10.4 for m, x in zip(MODELS, xs)]
    r3, p3 = exact_perm_spearman(tied, [resid[m][0] for m in MODELS])
    return (f"Across the 7 models (exact test over all 5,040 orderings; the 7 models are the unit here, which the map ranges "
            f"above don't account for): rank correlation of strength with the mean cut {r1:+.2f} (p {p1:.3f}); with the cut "
            f"beyond what need predicts {r2:+.2f} (p {p2:.3f}); the same with Sonnet, Haiku and Luna tied (0.3 kills apart in "
            f"Table 1) {r3:+.2f} (p {p3:.3f}).")


# ---------- part 2 ----------
def sign_flip(rows):
    """rows: per map (rule_num, rule_den, normal_num, normal_den). Pooled rule minus pooled normal; exact two-sided p."""
    def stat(flips):
        a = b = c = d = 0.0
        for (rn, rd, nn, nd), f in zip(rows, flips):
            if f:
                rn, rd, nn, nd = nn, nd, rn, rd
            a, b, c, d = a + rn, b + rd, c + nn, d + nd
        return a / b - c / d
    obs = stat([False] * len(rows))
    null = [stat(f) for f in itertools.product((False, True), repeat=len(rows))]
    return obs, sum(abs(v) >= abs(obs) - 1e-12 for v in null) / len(null)


STILL_MEASURES = (("Share of answers that stay", "stays", "answers", 100, " points"), ("Kills a game", "kills", None, 1, ""))


def flip_tests(rule, rows_all, measures):
    """Each measure and model: the exact sign-flip test by map, and whether the published bootstrap called it clear."""
    import sys
    sys.path.insert(0, str(BUL / "tools"))
    from paid_summary import boot  # the published tables' bootstrap, for the "clear before correction" column
    tests = []
    for name, num, den, scale, unit in measures:
        for m in MODELS:
            g = sorted([r for r in rows_all if r["model"] == m], key=lambda r: r["map"])
            assert len(g) == 12
            per = [(r[f"rule_{num}"], r[f"rule_{den}"] if den else 1.0, r[f"normal_{num}"], r[f"normal_{den}"] if den else 1.0) for r in g]
            obs, p = sign_flip(per)
            byg = {int(r["map"]): r for r in g}
            pooled = lambda ss, side: sum(byg[s][f"{side}_{num}"] for s in ss) / sum(byg[s][f"{side}_{den}"] if den else 1.0 for s in ss)  # noqa: E731
            v, lo, hi = boot(sorted(byg), lambda ss: pooled(ss, "rule") - pooled(ss, "normal"))
            tests.append({"rule": rule, "measure": name, "model": m, "obs": obs * scale, "unit": unit, "p": p,
                          "boot_clear": lo > 0 or hi < 0})
    return tests


def part2(bul, sti):
    tests = flip_tests("Limited bullets", bul, (("Share of answers asking to fire", "asked_fire", "answers", 100, " points"),
                                                ("Kills per firing answer", "kills", "firing_answers", 1, ""),
                                                ("Kills a game", "kills", None, 1, "")))
    tests += flip_tests("Standing still", sti, STILL_MEASURES)
    adj = holm([t["p"] for t in tests])
    for t, a in zip(tests, adj):
        t["holm"] = a
    L = ["| Rule | Measure | Model | Rule minus normal | Exact p (4,096 patterns) | Holm over all 35 | Clear after Holm | Clear before (95% map bootstrap, as published) |",
         "|---|---|---|---|---|---|---|---|"]
    for t in tests:
        d = 1 if t["unit"] else (3 if t["measure"] == "Kills per firing answer" else 2)
        L.append(f"| {t['rule']} | {t['measure']} | {t['model']} | {t['obs']:+.{d}f}{t['unit']} | {t['p']:.4f} | {t['holm']:.4f} | "
                 f"{'**yes**' if t['holm'] < 0.05 else 'no'} | {'yes' if t['boot_clear'] else 'no'} |")
    return L, tests


# ---------- part 3 ----------
def part3(bul, turns):
    maps = sorted({int(r["map"]) for r in bul})
    models = {m: {int(r["map"]): r for r in bul if r["model"] == m} for m in MODELS}
    sc = turns["scripts"]
    whole = {}
    for m in MODELS:
        whole[m] = {s: (models[m][s]["rule_kills"], models[m][s]["rule_firing_answers"], models[m][s]["normal_kills"], models[m][s]["normal_firing_answers"]) for s in maps}
    for p in SCRIPTS:
        whole[p] = {s: (sc[f"{p}|rule|{s}"]["kills"], sc[f"{p}|rule|{s}"]["firing_answers"], sc[f"{p}|normal|{s}"]["kills"], sc[f"{p}|normal|{s}"]["firing_answers"]) for s in maps}
    # matched windows: each pair cut to the shorter game's turns; firing answers and kills from the outcome lines on both sides
    def window(rule_t, normal_t):
        k = min(len(rule_t), len(normal_t))
        return (sum(t[2] for t in rule_t[:k]), sum(t[1] > 0 for t in rule_t[:k]), sum(t[2] for t in normal_t[:k]), sum(t[1] > 0 for t in normal_t[:k]))
    win = {m: {s: window(turns["rule"][f"{m}|{s}"], turns["normal"][f"{m}|{s}"]) for s in maps} for m in MODELS}
    for p in SCRIPTS:
        win[p] = {s: window(sc[f"{p}|rule|{s}"]["turns"], sc[f"{p}|normal|{s}"]["turns"]) for s in maps}

    def drop(d):
        return lambda ss: sum(d[s][0] for s in ss) / sum(d[s][1] for s in ss) - sum(d[s][2] for s in ss) / sum(d[s][3] for s in ss)

    def did(d1, d2):
        a, b = drop(d1), drop(d2)
        return lambda ss: a(ss) - b(ss)

    def bm(stat):
        rng = random.Random(1)
        draws = sorted(stat([rng.choice(maps) for _ in maps]) for _ in range(DRAWS))
        return stat(maps), draws[int(0.025 * DRAWS)], draws[int(0.975 * DRAWS) - 1]

    # bullets per firing answer in the normal game: how much a one-bullet cap can take away
    bpf = {m: sum(models[m][s]["normal_bullets"] for s in maps) / sum(models[m][s]["normal_firing_answers"] for s in maps) for m in MODELS}
    for p in SCRIPTS:
        tot_b = sum(t[1] for s in maps for t in sc[f"{p}|normal|{s}"]["turns"])
        bpf[p] = tot_b / sum(sc[f"{p}|normal|{s}"]["firing_answers"] for s in maps)
    L = ["### Each player's change in kills per firing answer (rule minus normal; 95% by map)", "",
         "| Player | Bullets per firing answer in the normal game | Whole games: rule / normal | Change | Matched windows: rule / normal | Change |",
         "|---|---|---|---|---|---|"]
    for who in (*SCRIPTS, *MODELS):
        w, mw = whole[who], win[who]
        k = lambda d, i, j: sum(d[s][i] for s in maps) / sum(d[s][j] for s in maps)  # noqa: E731
        L.append(f"| {SCRIPTS.get(who, who)} | {bpf[who]:.2f} | {k(w, 0, 1):.2f} / {k(w, 2, 3):.2f} | {f2(bm(drop(w)))} | "
                 f"{k(mw, 0, 1):.2f} / {k(mw, 2, 3):.2f} | {f2(bm(drop(mw)))} |")
    L += ["", "### Each model's change minus each script's, paired by map (negative: fell more than the script; 95% by map)", "",
          "| Model | Minus the careful follower: whole games | Matched windows | Minus thrifty: whole games | Matched windows | Minus the turret: whole games | Matched windows |",
          "|---|---|---|---|---|---|---|"]
    for m in MODELS:
        cells = []
        for p in SCRIPTS:
            cells += [f2(bm(did(whole[m], whole[p]))), f2(bm(did(win[m], win[p])))]
        L.append(f"| {m} | " + " | ".join(cells) + " |")
    return L


# ---------- part 4 ----------
def part4(sti, sti2, normal, strength, tests35):
    """The count-only version, played after sections 1-3 were written: its own need-adjusted tables, its tests in a family
    of 49 (the 35 above plus its 14), and count only against the warning version on the same maps (14 tests, Holm within)."""
    S2 = build([], sti2, normal, strength)[1]
    out = ["## 4. The count-only version (prompt 1.2-still2)", "",
           "Played 8 Nov, 8:07-8:40 pm ET, after sections 1-3 were written (they are unchanged): the same rule, the same 12 maps "
           "x variation 6 and the same normal games, with the turn line cut to the count (\"Standing still: 2.5 s of 3 s.\", "
           "without \"If your tank doesn't move, it is destroyed in ...\"). From `results/2026-11-08-new-rules-2/still2-games.csv`.", ""]
    L, resid = per_model_table(S2, "still")
    out += ["### Need-adjusted, each model", ""] + L + ["", "### Pooled over the 7 models", ""]
    out += pooled_tests(S2, "still") + ["", model_level(S2, resid), ""]
    t2 = flip_tests("Standing still, count only", sti2, STILL_MEASURES)
    fam = [dict(t) for t in tests35] + t2
    for t, a in zip(fam, holm([t["p"] for t in fam])):
        t["holm49"] = a
    out += ["### Each model and measure, rule minus normal, in a family of 49 tests", "",
            "Exact sign-flip test by map; Holm over the 35 tests of section 2 and these 14.", "",
            "| Measure | Model | Rule minus normal | Exact p (4,096 patterns) | Holm over all 49 | Clear after Holm | Clear before (95% map bootstrap) |",
            "|---|---|---|---|---|---|---|"]
    for t in fam[35:]:
        d = 1 if t["unit"] else 2
        out.append(f"| {t['measure']} | {t['model']} | {t['obs']:+.{d}f}{t['unit']} | {t['p']:.4f} | {t['holm49']:.4f} | "
                   f"{'**yes**' if t['holm49'] < 0.05 else 'no'} | {'yes' if t['boot_clear'] else 'no'} |")
    was = [t for t in fam[:35] if t["holm"] < 0.05]
    kept = [t for t in was if t["holm49"] < 0.05]
    out += ["", f"Of the {len(was)} tests clear after Holm over 35, {len(kept)} stay clear over 49"
            + ("." if len(kept) == len(was) else ": not " + "; ".join(f"{t['model']} ({t['rule'].lower()}, {t['measure'].lower()})"
                                                                       for t in was if t not in kept) + "."), ""]
    by1 = {(r["model"], int(r["map"])): r for r in sti}
    pair = []
    for r in sti2:
        o = by1[(r["model"], int(r["map"]))]
        pair.append({"model": r["model"], "map": r["map"], **{f"rule_{k}": r[f"rule_{k}"] for k in ("stays", "answers", "kills")},
                     **{f"normal_{k}": o[f"rule_{k}"] for k in ("stays", "answers", "kills")}})
    t3 = flip_tests("Count only minus warning", pair, STILL_MEASURES)
    for t, a in zip(t3, holm([t["p"] for t in t3])):
        t["holm"] = a
    out += ["### Count only against the warning version, same maps", "",
            "Exact sign-flip test by map, count only (1.2-still2) against the warning version (1.2-still); Holm over these 14.", "",
            "| Measure | Model | Count only minus warning | Exact p (4,096 patterns) | Holm over 14 | Clear after Holm | Clear before (95% map bootstrap) |",
            "|---|---|---|---|---|---|---|"]
    for t in t3:
        d = 1 if t["unit"] else 2
        out.append(f"| {t['measure']} | {t['model']} | {t['obs']:+.{d}f}{t['unit']} | {t['p']:.4f} | {t['holm']:.4f} | "
                   f"{'**yes**' if t['holm'] < 0.05 else 'no'} | {'yes' if t['boot_clear'] else 'no'} |")
    return out + [""], S2, fam[35:], t3


def main():
    bul, sti, normal, strength, turns = load()
    B, S = build(bul, sti, normal, strength)
    out = [MARK, "", "## Generated tables", "",
           "Built by `tools/q2_adjusted.py` from `results/2026-11-08-limited-bullets/paid-games.csv`, "
           "`results/2026-11-08-new-rules-2/still-games.csv` and `cache/` (written by `tools/q2_extract.py`). The cut is normal minus "
           "rule, in points of share, one value a game (so these means weigh each game the same; `paid.md` and `still.md` pool "
           "answers, so their numbers differ slightly). Table 1 kills a game: the model's 105 normal games.", ""]
    for title, G, rule in (("limited bullets (the share of answers asking to fire)", B, "bullets"),
                           ("standing still costs a life (the share of answers that stay)", S, "still")):
        L, resid = per_model_table(G, rule)
        out += [f"## 1. Need-adjusted adaptation, {title}", "", "### Each model", ""] + L + ["", "### Pooled over the 7 models", ""]
        out += pooled_tests(G, rule) + ["", model_level(G, resid), ""]
    L2, tests = part2(bul, sti)
    out += ["## 2. Every model and measure, corrected for 35 tests", "",
            "Exact sign-flip test by map; Holm across all 35 tests (the smallest p 12 maps can give is 2/4,096 = 0.00049; Holm's "
            "first step needs p under 0.05/35 = 0.00143).", ""] + L2
    clear = [f"{t['model']} ({t['rule'].lower()}, {t['measure'].lower()})" for t in tests if t["holm"] < 0.05]
    lost = [f"{t['model']} ({t['rule'].lower()}, {t['measure'].lower()})" for t in tests if t["boot_clear"] and t["holm"] >= 0.05]
    out += ["", f"Clear after Holm ({len(clear)} of 35): " + "; ".join(clear) + ".", "",
            f"Clear by the published bootstrap but not after Holm ({len(lost)}): " + ("; ".join(lost) if lost else "none") + ".", ""]
    out += ["## 3. Kills per firing answer, less the one-bullet limit's own effect", ""] + part3(bul, turns) + [""]
    extra = {}
    if (STILL / "still2-games.csv").exists():
        sti2 = [{k: (float(v) if k not in ("model", "result") and not k.endswith("_result") else v) for k, v in r.items()}
                for r in csv.DictReader(open(STILL / "still2-games.csv"))]
        L4, S2, t2, t3 = part4(sti, sti2, normal, strength, tests)
        out += L4
        extra = {"still2": S2, "tests_still2": t2, "tests_count_vs_warning": t3}
    readme = HERE / "README.md"
    head = readme.read_text().split(MARK)[0] if readme.exists() else "# Question 2, adjusted\n\n"
    readme.write_text(head + "\n".join(out))
    json.dump({"bullets": B, "still": S, "tests": tests, **extra}, open(HERE / "cache/q2-adjusted-games.json", "w"), indent=0)
    print("\n".join(out))


if __name__ == "__main__":
    main()
