"""Does a setting change the gaps between the models, beyond scaling every score by the same factor? (free; no model;
exploratory, written after three outside reviews of 9 Nov 2026, which found the six-point rank correlations of the
paper's section on base-game skill too weak for the question.)

    nice -n 10 python3 results/2026-11-09-adaptation/tools/setting_by_model.py      # from the repo root; a few seconds

For a setting S, each model m and map i: B(m, i), the model's base-game kills on that map (the same variations S used),
and S(m, i), its kills in the setting. c is the common scaling, the six LLMs' total kills in S over their total in the
base game on the same games. The change beyond the common scaling is d(m, i) = S(m, i) - c * B(m, i). If the setting
only scaled every model's score, no model's mean d would stand apart. The test statistic is the spread (variance) of the
six models' mean d; its null distribution shuffles the six models' d values within each map (10,000 draws, seed 0), so
the map is the unit and each map keeps its own difficulty. A placebo checks the test: the base game itself, variation
6 against the mean of variations 7 and 8, where no setting changes anything.

Each model's mean d comes with a 95% interval that resamples maps (10,000 draws). Positive d: the model kept more than
the common scaling predicts. Writes outputs/setting_by_model.txt beside tools/.
"""
import csv
import json
import random
from collections import defaultdict
from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
R = ROOT / "results"
OUT = Path(__file__).resolve().parents[1] / "outputs"
NAMES = {"Claude Opus 5.5": "Opus", "gpt-6.1-sol": "Sol", "Claude Sonnet 5.5": "Sonnet", "Claude Haiku 5.5": "Haiku",
         "gpt-6-luna": "Luna", "GLM 5 (open weights)": "GLM", "TypeSafe Jev 1.14": "Jev"}
LLMS = ["Opus", "Sol", "Sonnet", "Haiku", "Luna", "GLM"]
lines = []


def say(text=""):
    lines.append(text)
    print(text)


games = defaultdict(dict)   # table -> (model, map, variation) -> kills
for r in csv.DictReader(open(R / "paper/per_game.csv")):
    if r["player"] in NAMES and r["table"] in ("common105", "nohints", "realtime35"):
        games[r["table"]][(NAMES[r["player"]], int(r["map"]), int(r["variation"]))] = float(r["kills"])
assert len(games["common105"]) == 7 * 105


def paired_csv(paths):
    out = {}
    for path in paths:
        for r in csv.DictReader(open(path)):
            out[(r["model"], int(r["map"]))] = (float(r["normal_kills"]), float(r["rule_kills"]))
    return out


bullets = paired_csv([R / "2026-11-08-limited-bullets/paid-games.csv", R / "2026-11-08-final-runs/final-b-games.csv",
                      R / "2026-11-09-full-package/opus-bullets-games.csv"])
still = paired_csv([R / "2026-11-08-new-rules-2/still2-games.csv"])


def per_map(table, models, maps, variations):
    """B and S per model and map, each the mean over the variations given."""
    B, S = {}, {}
    for m in models:
        for i in maps:
            B[(m, i)] = sum(games["common105"][(m, i, v)] for v in variations) / len(variations)
            S[(m, i)] = sum(games[table][(m, i, v)] for v in variations) / len(variations)
    return B, S


def test(name, B, S, models, maps, draws=10_000):
    c = sum(S[(m, i)] for m in models for i in maps) / sum(B[(m, i)] for m in models for i in maps)
    d = {m: [S[(m, i)] - c * B[(m, i)] for i in maps] for m in models}

    def spread(rows):
        means = [sum(r) / len(r) for r in rows]
        mu = sum(means) / len(means)
        return sum((x - mu) ** 2 for x in means)

    observed = spread([d[m] for m in models])
    rng = random.Random(0)
    hits = 0
    k, n = len(models), len(maps)
    for _ in range(draws):
        cols = [rng.sample([d[m][j] for m in models], k) for j in range(n)]
        if spread([[cols[j][a] for j in range(n)] for a in range(k)]) >= observed - 1e-12:
            hits += 1
    p = (hits + 1) / (draws + 1)
    rng = random.Random(0)
    cis = {}
    for m in models:
        boots = sorted(sum(d[m][rng.randrange(n)] for _ in range(n)) / n for _ in range(draws))
        cis[m] = (sum(d[m]) / n, boots[int(0.025 * draws)], boots[int(0.975 * draws) - 1])
    # Each model's own mean change: a sign-flip test over maps (exact up to 16 maps, else 20,000 random flips), with
    # Holm's correction over the models of the setting.
    raw = {}
    for m in models:
        obs = abs(sum(d[m]))
        if n <= 16:
            flips = [[1 if (b >> j) & 1 else -1 for j in range(n)] for b in range(2 ** n)]
        else:
            frng = random.Random(1)
            flips = [[frng.choice((1, -1)) for _ in range(n)] for _ in range(20_000)]
        raw[m] = (sum(abs(sum(f * x for f, x in zip(fl, d[m]))) >= obs - 1e-12 for fl in flips) + (0 if n <= 16 else 1)) / (len(flips) + (0 if n <= 16 else 1))
    holm, running = {}, 0.0
    for rank, m in enumerate(sorted(models, key=lambda x: raw[x])):
        running = max(running, min(1.0, (k - rank) * raw[m]))
        holm[m] = running
    RESULTS[name] = {"models": k, "maps": n, "c": c, "p": p, "d": {m: list(cis[m]) for m in models}, "holm": holm}
    say(f"{name}: {k} models x {n} maps; common scaling c = {c:.2f}; do the models' changes differ beyond it? p = {p:.4f}")
    say("    change beyond the common scaling, kills a game (95% CI; sign-flip p over maps, Holm over the models): "
        + "; ".join(f"{m} {cis[m][0]:+.2f} ({cis[m][1]:+.2f} to {cis[m][2]:+.2f}; Holm p {holm[m]:.3f})" for m in models))
    return p


ALL35 = list(range(1, 36))
RESULTS = {}
say("Does a setting change the gaps between the models beyond a common scaling? (six LLMs; map = unit)")
say()

# Placebo: the base game against itself (variation 6 against the mean of 7 and 8).
B = {(m, i): (games["common105"][(m, i, 7)] + games["common105"][(m, i, 8)]) / 2 for m in LLMS for i in ALL35}
S = {(m, i): games["common105"][(m, i, 6)] for m in LLMS for i in ALL35}
test("Placebo, the base game itself (variation 6 against 7-8)", B, S, LLMS, ALL35)

B = {(m, i): bullets[(m, i)][0] for m in LLMS for i in ALL35}
S = {(m, i): bullets[(m, i)][1] for m in LLMS for i in ALL35}
test("Limited bullets (35 maps, variation 6)", B, S, LLMS, ALL35)

MAPS12 = sorted({i for (_, i) in still})
B = {(m, i): still[(m, i)][0] for m in LLMS for i in MAPS12}
S = {(m, i): still[(m, i)][1] for m in LLMS for i in MAPS12}
test("Standing still, count-only version (12 maps, variation 6)", B, S, LLMS, MAPS12)

B, S = per_map("realtime35", LLMS, ALL35, [6])
test("Real time (35 maps, variation 6)", B, S, LLMS, ALL35)

GLM12 = sorted({i for (m, i, v) in games["nohints"] if m == "GLM"})
B, S = per_map("nohints", LLMS, GLM12, [6, 7, 8])
test("Without hints, all six (GLM's 12 maps, variations 6-8)", B, S, LLMS, GLM12)
FIVE = [m for m in LLMS if m != "GLM"]
B, S = per_map("nohints", FIVE, ALL35, [6, 7, 8])
test("Without hints, five LLMs (35 maps, variations 6-8)", B, S, FIVE, ALL35)

OUT.mkdir(exist_ok=True)
(OUT / "setting_by_model.txt").write_text("\n".join(lines) + "\n")
(OUT / "setting_by_model.json").write_text(json.dumps(RESULTS, indent=1) + "\n")
