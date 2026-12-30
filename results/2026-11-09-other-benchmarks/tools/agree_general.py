"""Do general (non-game) leaderboards order the six LLMs as the base game does? (free; exploratory; asked by the third
round-2 outside review of 10 Nov 2026: "add a general leaderboard that is not about games as a control".)

    nice -n 10 python3 results/2026-11-09-other-benchmarks/tools/agree_general.py      # from the repo root

Reads general/scores.csv (the main row for each model and leaderboard: the Epoch Capabilities Index, the Artificial
Analysis Intelligence Index at medium effort, and LMArena's text leaderboard, read on 10 Nov 2026; every main number
checked against the raw download) and the base-game kills (results/paper/per_game.csv, 105 games). Spearman's rho with
the exact p over every ordering. Also the gain from adapting under limited bullets (results/2026-11-09-adaptation) on
the same leaderboards. Writes general/agreement.md.
"""
import csv
import itertools
import json
from collections import defaultdict
from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
HERE = Path(__file__).resolve().parents[1]
IDS = {"claude-opus-5-5": "Opus", "gpt-6.1-sol": "Sol", "claude-sonnet-5-5": "Sonnet", "claude-haiku-5-5": "Haiku",
       "gpt-6-luna": "Luna", "glm-5": "GLM"}
TABLE = {"Claude Opus 5.5": "Opus", "gpt-6.1-sol": "Sol", "Claude Sonnet 5.5": "Sonnet", "Claude Haiku 5.5": "Haiku",
         "gpt-6-luna": "Luna", "GLM 5 (open weights)": "GLM"}


def ranks(v):
    order = sorted(range(len(v)), key=lambda i: v[i])
    r = [0.0] * len(v)
    i = 0
    while i < len(v):
        j = i
        while j + 1 < len(v) and v[order[j + 1]] == v[order[i]]:
            j += 1
        for k in range(i, j + 1):
            r[order[k]] = (i + j) / 2 + 1
        i = j + 1
    return r


def spearman(x, y):
    rx, ry = ranks(x), ranks(y)
    mx, my = sum(rx) / len(rx), sum(ry) / len(ry)
    num = sum((a - mx) * (b - my) for a, b in zip(rx, ry))
    return num / (sum((a - mx) ** 2 for a in rx) * sum((b - my) ** 2 for b in ry)) ** 0.5


def exact(x, y):
    rho = spearman(x, y)
    perms = list(itertools.permutations(y))
    return rho, sum(abs(spearman(x, list(p))) >= abs(rho) - 1e-12 for p in perms) / len(perms)


kills, n = defaultdict(float), defaultdict(int)
for r in csv.DictReader(open(ROOT / "results/paper/per_game.csv")):
    if r["table"] == "common105" and r["player"] in TABLE:
        kills[TABLE[r["player"]]] += float(r["kills"])
        n[TABLE[r["player"]]] += 1
skill = {m: kills[m] / n[m] for m in kills}
assert all(n[m] == 105 for m in skill)
gain = {m: v["g1"] for m, v in json.loads((ROOT / "results/2026-11-09-adaptation/outputs/bullets_counterfactual.json").read_text())["players"].items()}
bound = {m: v["g2"] for m, v in json.loads((ROOT / "results/2026-11-09-adaptation/outputs/bullets_counterfactual.json").read_text())["players"].items()}

boards = defaultdict(dict)
for r in csv.DictReader(open(HERE / "general/scores.csv")):
    if r["main_row"] == "yes":
        boards[r["leaderboard"]][IDS[r["model"]]] = float(r["score"])
lines = ["# General leaderboards against the base game (exploratory)", "",
         "Spearman's rho over the models each leaderboard lists, exact p over every ordering. Base game: kills a game over "
         "105 base games. Gain: the gain from adapting under limited bullets over the exact replay (cf1) and over the "
         "generous bound (cf2), results/2026-11-09-adaptation.", "",
         "| Leaderboard | Models | Order on it | rho with the base game (p) | rho with the gain over cf1 (p) | over cf2 (p) |",
         "|---|---|---|---|---|---|"]
for board, scores in boards.items():
    ms = sorted(scores, key=lambda m: -scores[m])
    b = exact([scores[m] for m in ms], [skill[m] for m in ms])
    g = exact([scores[m] for m in ms], [gain[m] for m in ms])
    g2 = exact([scores[m] for m in ms], [bound[m] for m in ms])
    lines.append(f"| {board} | {len(ms)} | {', '.join(ms)} | {b[0]:+.2f} ({b[1]:.3f}) | {g[0]:+.2f} ({g[1]:.3f}) | {g2[0]:+.2f} ({g2[1]:.3f}) |")
lines += ["", "Base-game order: " + ", ".join(sorted(skill, key=lambda m: -skill[m])) + "."]
(HERE / "general/agreement.md").write_text("\n".join(lines) + "\n")
print("\n".join(lines))
