"""Does a model's single-player result predict its head-to-head result? Free: only archived games, no model called.

Reads results/2026-11-04-statistics/outputs/{games,versus_games}.json: the 105 single-player games of each model (prompt v1.2,
every map x variations 6-8) and the 700 duels (versus-4, every map x variation 6, both sides), plus the 96 race games.
Run from the repo root: python results/2026-11-05-solo-vs-duel/tools/correlate.py [OUT.md]"""
import collections
import importlib.util
import itertools
import json
import random
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
OUT = ROOT / "results/2026-11-04-statistics/outputs"
_spec = importlib.util.spec_from_file_location("stats", ROOT / "results/2026-11-04-statistics/tools/stats.py")
stats = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(stats)

NAMES = {"sol": "gpt-6.1-sol", "opus": "Claude Opus 5.5", "luna": "gpt-6-luna", "haiku": "Claude Haiku 5.5", "jev": "TypeSafe Jev 1.14"}
DUEL = ["v4m-hl", "v4m-lj", "v4m-hj", "d35-hl", "d35-lj", "d35-hj", "top-oh-t", "top-ol-t", "top-oj-t", "top-sh-t", "top-sl-t",
        "top-sj-t", "top-os-t", "top-oh", "top-ol", "top-oj", "top-sh", "top-sl", "top-sj", "top-os", "top-sl-r", "jev-r1", "jev-r2",
        "cut8-r1", "cut8-r2"]  # as results/2026-11-04-statistics/tools/analyze.py
RACE = ["rf-hl", "rf-lj", "rf-hj", "r7-hl", "r7-lj", "r7-hj"]
BOOT = 10_000
solo_all = json.loads((OUT / "games.json").read_text())["common105"]
versus = json.loads((OUT / "versus_games.json").read_text())
solo = {k: solo_all[n] for k, n in NAMES.items()}
duels = [g for label in DUEL for g in versus[label] if g["finished"]]
assert len(duels) == 700
MAPS = sorted({g["map"] for g in duels})
assert len(MAPS) == 35 and all(len(v) == 105 for v in solo.values())

solo_kills = {k: {m: [g["kills"] for g in v if g["map"] == m] for m in MAPS} for k, v in solo.items()}
solo_wins = {k: {m: [float(g["result"] == "won") for g in v if g["map"] == m] for m in MAPS} for k, v in solo.items()}
points = collections.defaultdict(lambda: collections.defaultdict(list))  # model -> map -> points of each duel
for g in duels:
    a, b = (1.0, 0.0) if g["result"] == "p1" else (0.0, 1.0) if g["result"] == "p2" else (0.5, 0.5)
    points[g["p1"]][g["map"]].append(a)
    points[g["p2"]][g["map"]].append(b)
assert all(len(points[k][m]) == 8 for k in NAMES for m in MAPS)
mean = lambda x: sum(x) / len(x)
over = lambda table, k, maps: mean([v for m in maps for v in table[k][m]])
players = list(NAMES)


def exact_p(x, y):
    """Exact two-sided permutation p for Spearman's rho on a handful of players: the share of all orderings as extreme."""
    obs = abs(stats.spearman(x, y))
    perms = list(itertools.permutations(y))
    return sum(abs(stats.spearman(x, list(p))) >= obs - 1e-9 for p in perms) / len(perms)


def perm_p(x, y, n=10_000, seed=0):
    rng, y = random.Random(seed), list(y)
    obs, hits = abs(stats.spearman(x, y) or 0.0), 0
    for _ in range(n):
        rng.shuffle(y)
        hits += abs(stats.spearman(x, y) or 0.0) >= obs - 1e-9
    return (hits + 1) / (n + 1)


lines = ["# Does a model's single-player result predict its head-to-head result?", "",
         "All from archived games, no model called. Single player: 105 games a model (every map x variations 6-8, prompt v1.2). Duel: "
         "700 games (every map x variation 6, each pair from both sides). Only these 5 models played both.", ""]
ratings = stats.bt([dict(g) for g in duels], players)
lines += ["## 1. Across the five models", "", "| Model | Kills a game, alone | Wins of 105, alone | Duel rating | Duel points share |", "|---|---|---|---|---|"]
order = sorted(players, key=lambda k: -ratings[k])
for k in order:
    lines.append(f"| {NAMES[k]} | {over(solo_kills, k, MAPS):.2f} | {sum(g['result'] == 'won' for g in solo[k])} | {ratings[k]:+.2f} | {over(points, k, MAPS):.3f} |")
kills = [over(solo_kills, k, MAPS) for k in players]
wins = [over(solo_wins, k, MAPS) for k in players]
rate = [ratings[k] for k in players]
rho_k, rho_w = stats.spearman(kills, rate), stats.spearman(wins, rate)
rng = random.Random(0)
boot_k, boot_w = [], []
for _ in range(BOOT):
    pick = [rng.choice(MAPS) for _ in MAPS]
    share = [over(points, k, pick) for k in players]
    boot_k.append(stats.spearman([over(solo_kills, k, pick) for k in players], share) or 0.0)
    boot_w.append(stats.spearman([over(solo_wins, k, pick) for k in players], share) or 0.0)
ci = lambda v: (sorted(v)[int(0.025 * BOOT)], sorted(v)[int(0.975 * BOOT) - 1])
lines += ["", "| Alone, measured by | Rank correlation with the duel rating | Exact p (5 models) | 95% range, resampling the 35 maps | Straight-line correlation |", "|---|---|---|---|---|",
          f"| Kills a game (the recommended main measure) | {rho_k:+.2f} | {exact_p(kills, rate):.3f} | {ci(boot_k)[0]:+.2f} to {ci(boot_k)[1]:+.2f} | {stats.pearson(kills, rate):+.2f} |",
          f"| Wins | {rho_w:+.2f} | {exact_p(wins, rate):.3f} | {ci(boot_w)[0]:+.2f} to {ci(boot_w)[1]:+.2f} | {stats.pearson(wins, rate):+.2f} |", ""]

lines += ["## 2. Within one model: does it win duels on the maps where it does well alone?", "",
          "Each model's 35 maps: kills a game alone on the map against its points share in that map's 8 duels. Permutation p (10,000), not corrected.", "",
          "| Model | Rank correlation | p |", "|---|---|---|"]
within = {}
for k in order:
    x, y = [mean(solo_kills[k][m]) for m in MAPS], [mean(points[k][m]) for m in MAPS]
    within[k] = stats.spearman(x, y)
    lines.append(f"| {NAMES[k]} | {within[k]:+.2f} | {perm_p(x, y):.3f} |")

lines += ["", "## 3. On one map: does the stronger model alone beat the weaker one on that same map?", ""]
pairs_rows = []
for a, b in itertools.combinations(players, 2):
    overall_a = over(solo_kills, a, MAPS) > over(solo_kills, b, MAPS)
    for g in [g for g in duels if {g["p1"], g["p2"]} == {a, b} and g["result"] in ("p1", "p2")]:
        winner = g["p1"] if g["result"] == "p1" else g["p2"]
        m = g["map"]
        da, db = mean(solo_kills[a][m]), mean(solo_kills[b][m])
        pairs_rows.append({"map": m, "overall_right": (winner == a) == overall_a, "map_right": None if da == db else (winner == a) == (da > db),
                           "agree": None if da == db else (da > db) == overall_a, "pair": (a, b)})
n = len(pairs_rows)
ok = [r for r in pairs_rows if r["map_right"] is not None]
dis = [r for r in ok if not r["agree"]]
by = lambda rows, key: {m: [float(r[key]) for r in rows if r["map"] == m] for m in {r["map"] for r in rows}}
c1, c2 = stats.cluster_boot(by(pairs_rows, "overall_right")), stats.cluster_boot(by(ok, "map_right"))
lines += [f"Of the {n} decided duels (draws left out):", "",
          f"- The model with more kills alone **overall** won {100 * mean([r['overall_right'] for r in pairs_rows]):.1f}% (95% range {100 * c1[0]:.1f}-{100 * c1[1]:.1f}).",
          f"- The model with more kills alone **on that map** won {100 * mean([r['map_right'] for r in ok]):.1f}% of the {len(ok)} with no tie (95% range {100 * c2[0]:.1f}-{100 * c2[1]:.1f}).",
          f"- Where the two disagree ({len(dis)} duels: the overall weaker model did better alone on that map), the model better on that map won {100 * mean([r['map_right'] for r in dis]):.1f}%.", ""]

lines += ["## 4. Each pair: does the gap alone match the gap in the duel?", "", "| Pair | Kills a game alone, first - second | First's share of points in their 70 duels |", "|---|---|---|"]
pair_gap, pair_share = [], []
for a, b in sorted(itertools.combinations(order, 2), key=lambda p: (order.index(p[0]), order.index(p[1]))):
    gs = [g for g in duels if {g["p1"], g["p2"]} == {a, b}]
    s = mean([1.0 if (g["result"] == "p1" and g["p1"] == a) or (g["result"] == "p2" and g["p2"] == a) else 0.5 if g["result"] not in ("p1", "p2") else 0.0 for g in gs])
    gap = over(solo_kills, a, MAPS) - over(solo_kills, b, MAPS)
    pair_gap.append(gap); pair_share.append(s)
    lines.append(f"| {NAMES[a]} / {NAMES[b]} | {gap:+.2f} | {s:.3f} |")
lines += ["", f"Across these 10 pairs: rank correlation {stats.spearman(pair_gap, pair_share):+.2f}, straight-line {stats.pearson(pair_gap, pair_share):+.2f} (the pairs share models, so this is descriptive).", ""]

race = [g for label in RACE for g in versus[label] if g["finished"]]
pts = collections.defaultdict(list)
for g in race:
    pts[g["p1"]].append(g["points"][0]); pts[g["p2"]].append(g["points"][1])
lines += ["## 5. The power-up race (three models only, so descriptive)", "", "| Model | Kills a game, alone | Race points a game | Race games |", "|---|---|---|---|"]
for k in sorted(pts, key=lambda k: -mean(pts[k])):
    lines.append(f"| {NAMES[k]} | {over(solo_kills, k, MAPS):.2f} | {mean(pts[k]):.1f} | {len(pts[k])} |")
lines += ["", "Opus and gpt-6.1-sol have not played the race.", ""]

text = "\n".join(lines)
if len(sys.argv) > 1:
    Path(sys.argv[1]).write_text(text + "\n")
print(text)
