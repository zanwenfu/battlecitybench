"""Two candidates for the workshop paper's Figure 1, drawn from saved results only (no model, no replay).

(A) Playing alone against playing each other: each agent's kills a game alone (the classic game, the same 105 games
    for every player; 95% interval with the 35 maps resampled, 10,000 draws, seed 1) against its head-to-head rating
    from the one-on-one round robin (1,470 games; the rating and its 95% interval as printed in Table V1c of
    results/paper/versus_tables.md). Dashed lines: two players that call no model, on the same 105 games.
(B) How many games it takes: the share of 2,000 resampled tournaments of n maps (2n games a pair) in which the pair's
    leader over all 70 games is ahead, for the close pairs and the median of the other 17 pairs, and the share in
    which the whole order comes out as on all games (results/2026-11-12-how-many-games/outputs/subsample.txt).
    The 70-game point is the full data by construction, so the curves stop at 40 games a pair.

Run from the repo root: python3 -I paper/wmac/tools/make_fig_candidates.py
Writes paper/wmac/figures/cand_solo_vs_h2h.{pdf,png} and cand_games_needed.{pdf,png}.
"""
import csv
import random
import re
from collections import defaultdict
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

ROOT = Path(__file__).resolve().parents[3]
OUT = ROOT / "paper" / "wmac" / "figures"
OUT.mkdir(parents=True, exist_ok=True)

INK, MUTED, GRIDC = "#1d1d1f", "#6b6b70", "#e4e4e7"
LLM, OTHER, REF = "#2a5d9f", "#8a5a00", "#6b6b70"
plt.rcParams.update({"font.size": 8, "font.family": "DejaVu Sans", "axes.edgecolor": MUTED, "axes.labelcolor": INK,
                     "xtick.color": MUTED, "ytick.color": MUTED, "axes.linewidth": 0.6})

# ---------- (A) ----------
SHORT = {"Claude Opus 5.5": "Opus", "gpt-6.1-sol": "Sol", "Claude Sonnet 5.5": "Sonnet", "Claude Haiku 5.5": "Haiku",
         "gpt-6-luna": "Luna", "GLM 5 (open weights)": "GLM 5", "TypeSafe Jev 1.14": "Jev"}
REFS = {"Hint follower, careful (baseline)": "script that only\nfollows the hints",
        "Turret (baseline)": "tank that\nnever moves"}

per_map = defaultdict(lambda: defaultdict(list))
with open(ROOT / "results" / "paper" / "per_game.csv", newline="") as f:
    for row in csv.DictReader(f):
        if row["table"] != "common105":
            continue
        if row["player"] in SHORT or row["player"] in REFS:
            per_map[row["player"]][int(row["map"])].append(int(row["kills"]))

def mean_and_ci(player):
    maps = sorted(per_map[player])
    assert len(maps) == 35 and all(len(per_map[player][m]) == 3 for m in maps), player
    m_means = [sum(per_map[player][m]) / 3 for m in maps]
    point = sum(m_means) / 35
    rng = random.Random(1)
    draws = sorted(sum(rng.choice(m_means) for _ in range(35)) / 35 for _ in range(10000))
    return point, draws[249], draws[9749]

ratings = {}
text = (ROOT / "results" / "paper" / "versus_tables.md").read_text()
block = text.split("## Table V1c", 1)[1].split("## Table V2", 1)[0]
V1C_NAME = {"GLM 5 (open weights)": "GLM 5"}  # Table V1c prints GLM 5 without "(open weights)"
for name, short in SHORT.items():
    m = re.search(r"^\| " + re.escape(V1C_NAME.get(name, name)) + r" \| \d+ \| \d+ \| \d+ \| ([+-]\d\.\d\d) \(([+-]\d\.\d\d) to ([+-]\d\.\d\d)\)",
                  block, flags=re.M)
    assert m, name
    ratings[short] = tuple(float(x) for x in m.groups())

fig, ax = plt.subplots(figsize=(3.3, 2.6))
ax.grid(True, color=GRIDC, linewidth=0.5)
ax.set_axisbelow(True)
for name, label in REFS.items():
    x, _, _ = mean_and_ci(name)
    ax.axvline(x, color=REF, linestyle=(0, (3, 2)), linewidth=0.8)
    left = name.startswith("Turret")  # the turret's label to the left of its line, the script's to the right
    ax.text(x - 0.15 if left else x + 0.15, 3.1, label, color=MUTED, fontsize=6.3, va="top",
            ha="right" if left else "left")
offsets = {"Opus": (6, -9), "Sol": (7, -11), "Sonnet": (7, 2), "Haiku": (7, -9), "Luna": (-26, 2),
           "GLM 5": (7, -2), "Jev": (7, -2)}
rows = []
for name, short in SHORT.items():
    x, lo, hi = mean_and_ci(name)
    y, ylo, yhi = ratings[short]
    rows.append((short, x, lo, hi, y, ylo, yhi))
    color = OTHER if short == "Jev" else LLM
    ax.errorbar(x, y, xerr=[[x - lo], [hi - x]], yerr=[[y - ylo], [yhi - y]], fmt="o", color=color, ms=4.5,
                elinewidth=0.8, capsize=0, markeredgecolor="white", markeredgewidth=0.6)
    ax.annotate(short, (x, y), textcoords="offset points", xytext=offsets[short], fontsize=7, color=INK)
ax.set_xlabel("Kills a game playing alone (105 games)")
ax.set_ylabel("Head-to-head rating (1,470 games)")
ax.set_xlim(3, 18)
ax.set_ylim(-3.2, 3.2)
for s in ("top", "right"):
    ax.spines[s].set_visible(False)
fig.tight_layout(pad=0.3)
fig.savefig(OUT / "cand_solo_vs_h2h.pdf")
fig.savefig(OUT / "cand_solo_vs_h2h.png", dpi=220)
plt.close(fig)

# ---------- (B) ----------
sub = (ROOT / "results" / "2026-11-12-how-many-games" / "outputs" / "subsample.txt").read_text()
games, whole = [], []
for m in re.finditer(r"^\s+(\d+)\s+(\d+)\s+[\d.]+%\s+([\d.]+)%", sub, flags=re.M):
    n, g, w = int(m.group(1)), int(m.group(2)), float(m.group(3))
    if g <= 40:
        games.append(g)
        whole.append(w)
pairs = {"Sol over Opus": [], "Luna over Sonnet": [], "Luna over Haiku": [], "Sonnet over Haiku": [], "other": []}
for m in re.finditer(r"^\s+(\d+)\s+(\d+)/\d+/\d+\s+(\d+)/\d+/\d+\s+(\d+)/\d+/\d+\s+(\d+)/\d+/\d+\s+\d+%, (\d+)%",
                     sub, flags=re.M):
    if 2 * int(m.group(1)) > 40:
        continue
    for key, val in zip(pairs, m.groups()[1:]):
        pairs[key].append(float(val))
assert all(len(v) == len(games) for v in pairs.values()), (games, pairs)

fig, ax = plt.subplots(figsize=(3.3, 2.6))
ax.grid(True, color=GRIDC, linewidth=0.5)
ax.set_axisbelow(True)
ax.axhline(95, color=REF, linestyle=(0, (3, 2)), linewidth=0.8)
ax.text(0.6, 96, "95%", color=MUTED, fontsize=6.3, va="bottom", ha="left")
style = {"other": ("#7a7a80", "The other 17 pairs (median)", "-"),
         "Sol over Opus": ("#2a5d9f", "Sol over Opus (the top two)", "-"),
         "Luna over Sonnet": ("#c0631f", "Luna over Sonnet", "-"),
         "Luna over Haiku": ("#c0631f", "Luna over Haiku", (0, (4, 2))),
         "Sonnet over Haiku": ("#7b3fa0", "Sonnet over Haiku", "-")}
for key in ("other", "Sol over Opus", "Luna over Sonnet", "Luna over Haiku", "Sonnet over Haiku"):
    color, label, ls = style[key]
    ax.plot(games, pairs[key], color=color, linestyle=ls, linewidth=1.4, marker="o", ms=2.8, label=label)
ax.plot(games, whole, color=INK, linewidth=1.4, linestyle=(0, (1, 1.2)), marker="s", ms=2.6,
        label="The whole order of seven")
ax.set_xlabel("Games per pair")
ax.set_ylabel("Resampled tournaments right (%)")
ax.set_xticks(games)
ax.set_xlim(0, 44)
ax.set_ylim(0, 102)
ax.legend(fontsize=6, frameon=False, loc="lower right", handlelength=2.2)
for s in ("top", "right"):
    ax.spines[s].set_visible(False)
fig.tight_layout(pad=0.3)
fig.savefig(OUT / "cand_games_needed.pdf")
fig.savefig(OUT / "cand_games_needed.png", dpi=220)
plt.close(fig)

print("A:", "; ".join(f"{s} alone {x:.2f} ({lo:.2f}-{hi:.2f}), rating {y:+.2f}" for s, x, lo, hi, y, _, _ in rows))
print("B games:", games, "whole:", whole)
for k, v in pairs.items():
    print("B", k, v)
