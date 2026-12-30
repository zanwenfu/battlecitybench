"""The head-to-head figure of the workshop paper (two panels), drawn from saved results only (no model, no replay).

(a) Each agent's kills a game alone (the classic game, the same 105 games for every player; 95% interval with the 35
    maps resampled, 10,000 draws, seed 1) against its head-to-head strength from the one-on-one round robin (1,470
    games; Bradley-Terry log-odds and its 95% interval with the maps resampled, as printed in Table V1c of
    results/paper/versus_tables.md). Dashed lines: two players that use no language model, on the same 105 games.
(b) Two arenas that play the same seven agents on new maps: each arena draws its maps with replacement from our 35
    (each map played from both sides); the share of 2,000 draws in which they publish the same leader for a pair, or
    the same order of all seven (results/2026-11-16-review2-checks/outputs/review2_checks.txt, part 5; a level record
    or a tie in an arena's order counts as disagreement). The planned check, our 35 maps split between two arenas,
    stops at 34 games (results/2026-11-15-games-planning, Check 1); it is reported in the text, not drawn.

    python3 -I paper/wmac_final/tools/make_fig_h2h.py      # from the repo root
Writes paper/wmac_final/figures/fig_h2h.{pdf,png} (final version: the one-on-one labels, 24 Dec).
"""
import csv
import random
import re
import statistics
from collections import defaultdict
from pathlib import Path

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402
import matplotlib.ticker  # noqa: E402

ROOT = Path(__file__).resolve().parents[3]
OUT = ROOT / "paper" / "wmac_final" / "figures"
INK, MUTED, GRIDC = "#1d1d1f", "#5f6368", "#e4e4e7"
LLM, OTHER, REF = "#0072B2", "#8a5a00", "#6b6b70"
# Okabe-Ito hues (validated: lightness, chroma and normal-vision checks pass; CVD 7.6 between the last two, so every
# line is also labelled directly and has its own marker)
CLOSE = {"Sol over Opus": ("#0072B2", "o"), "Luna over Sonnet": ("#D55E00", "^"),
         "Luna over Haiku": ("#009E73", "s"), "Sonnet over Haiku": ("#CC79A7", "D")}
SHOWN = {"Sol over Opus": "Sol–Opus", "Luna over Sonnet": "Luna–Sonnet", "Luna over Haiku": "Luna–Haiku",
         "Sonnet over Haiku": "Sonnet–Haiku"}
plt.rcParams.update({"pdf.fonttype": 42, "ps.fonttype": 42, "font.size": 8.0, "font.family": "DejaVu Sans", "axes.edgecolor": MUTED, "axes.labelcolor": INK,
                     "xtick.color": MUTED, "ytick.color": MUTED, "axes.linewidth": 0.6})

SHORT = {"Claude Opus 5.5": "Opus", "gpt-6.1-sol": "Sol", "Claude Sonnet 5.5": "Sonnet", "Claude Haiku 5.5": "Haiku",
         "gpt-6-luna": "Luna", "GLM 5 (open weights)": "GLM 5", "TypeSafe Jev 1.14": "Jev"}
REFS = {"Hint follower, careful (baseline)": "hint follower", "Turret (baseline)": "turret"}


def solo():
    per_map = defaultdict(lambda: defaultdict(list))
    with open(ROOT / "results" / "paper" / "per_game.csv", newline="") as f:
        for row in csv.DictReader(f):
            if row["table"] == "common105" and (row["player"] in SHORT or row["player"] in REFS):
                per_map[row["player"]][int(row["map"])].append(int(row["kills"]))
    out = {}
    for player, maps in per_map.items():
        assert len(maps) == 35 and all(len(v) == 3 for v in maps.values()), player
        m_means = [sum(maps[m]) / 3 for m in sorted(maps)]
        rng = random.Random(1)
        draws = sorted(sum(rng.choice(m_means) for _ in range(35)) / 35 for _ in range(10000))
        out[player] = (sum(m_means) / 35, draws[249], draws[9749])
    return out


def ratings():
    text = (ROOT / "results" / "paper" / "versus_tables.md").read_text()
    block = text.split("## Table V1c", 1)[1].split("## Table V2", 1)[0]
    out = {}
    for name, short in SHORT.items():
        shown = {"GLM 5 (open weights)": "GLM 5"}.get(name, name)
        m = re.search(r"^\| " + re.escape(shown) + r" \| \d+ \| \d+ \| \d+ \| ([+-]\d\.\d\d) \(([+-]\d\.\d\d) to "
                      r"([+-]\d\.\d\d)\)", block, flags=re.M)
        assert m, name
        out[short] = tuple(float(x) for x in m.groups())
    return out


def arenas():
    text = (ROOT / "results" / "2026-11-15-games-planning" / "outputs" / "games_planning.txt").read_text()
    check1 = text.split("== Check 1", 1)[1].split("== Check 2", 1)[0]
    games, whole = [], []
    for m in re.finditer(r"^\s+(\d+)\s+(\d+)\s+([0-9.]+)%\s+([0-9.]+)%", check1, flags=re.M):
        games.append(int(m.group(2)))
        whole.append(float(m.group(3)))
    assert games == [2, 4, 6, 10, 16, 24, 34], games
    pairs = {}
    for m in re.finditer(r"^\s+(\w+ over \w+) \((\d+)-(\d+)\)\s+(.+)$", check1, flags=re.M):
        cells = re.findall(r"(\d+)% \|\s+(\d+)%", m.group(4))
        if len(cells) == 7:
            pairs[m.group(1)] = [float(a) for a, _ in cells]
    assert len(pairs) == 21 and set(CLOSE) <= set(pairs), sorted(pairs)
    others = [statistics.median(v[i] for k, v in pairs.items() if k not in CLOSE) for i in range(7)]
    return games, whole, pairs, others


def fresh():
    """Two arenas whose maps are each drawn with replacement from the 35 (results/2026-11-16-review2-checks, part 5)."""
    text = (ROOT / "results" / "2026-11-16-review2-checks" / "outputs" / "review2_checks.txt").read_text()
    part = text.split("5. Games needed", 1)[1].split("6. The smallest", 1)[0]
    rows = [tuple(float(x) for x in m.groups()) for m in re.finditer(
        r"^\s+(\d+)\s+(\d+)" + r"\s+([0-9.]+)%" * 6, part, flags=re.M)]
    assert [int(r[1]) for r in rows] == [4, 10, 16, 24, 34, 50, 70, 100, 140, 200, 300, 400], rows
    games = [int(r[1]) for r in rows]
    pairs = {k: [r[2 + i] for r in rows] for i, k in enumerate(("Sol over Opus", "Luna over Sonnet", "Luna over Haiku",
                                                                  "Sonnet over Haiku"))}
    return games, pairs, [r[6] for r in rows], [r[7] for r in rows]


def main():
    fig, (a, b) = plt.subplots(1, 2, figsize=(7.0, 3.05), gridspec_kw={"width_ratios": [1, 1.12], "wspace": 0.32})

    # (a)
    s, r = solo(), ratings()
    a.grid(True, color=GRIDC, linewidth=0.5)
    a.set_axisbelow(True)
    for name, label in REFS.items():
        x = s[name][0]
        a.axvline(x, color=REF, linestyle=(0, (3, 2)), linewidth=0.8)
        left = name.startswith("Turret")
        a.text(x - 0.2 if left else x + 0.2, 3.15, label, color=MUTED, fontsize=7.4, va="top",
               ha="right" if left else "left")
    offsets = {"Opus": (6, -11), "Sol": (6, 4), "Sonnet": (36, 8), "Haiku": (36, -14), "Luna": (-30, 7),
               "GLM 5": (5, 5), "Jev": (6, 4)}
    for name, short in SHORT.items():
        x, lo, hi = s[name]
        y, ylo, yhi = r[short]
        colour = OTHER if short == "Jev" else LLM
        a.errorbar(x, y, xerr=[[x - lo], [hi - x]], yerr=[[y - ylo], [yhi - y]], fmt="o", color=colour, ms=4.2,
                   elinewidth=0.8, capsize=0, markeredgecolor="white", markeredgewidth=0.6)
        leader = short in ("Sonnet", "Haiku")
        a.annotate(short, (x, y), textcoords="offset points", xytext=offsets[short], fontsize=7.8, color=INK,
                   va="center" if leader else "baseline",
                   arrowprops=dict(arrowstyle="-", color=MUTED, linewidth=0.5, shrinkA=0, shrinkB=2.5) if leader else None)
    a.set_xlabel("Kills a game playing alone (105 games)")
    a.set_ylabel("One-on-one strength\n(Bradley–Terry, 1,470 games)")
    a.set_xlim(3, 18)
    a.set_xticks(range(4, 19, 2))
    a.set_ylim(-3.3, 3.3)
    a.set_title("(a) Solo play and one-on-one play", fontsize=8.4, loc="left", color=INK)

    # (b) two arenas on new maps (each draws its maps with replacement from our 35)
    games, pairs, others, whole = fresh()
    b.grid(True, color=GRIDC, linewidth=0.5)
    b.set_axisbelow(True)
    b.set_xscale("log")
    b.axhline(95, color=REF, linestyle=(0, (3, 2)), linewidth=0.7)
    b.text(4.2, 96.5, "95%", color=MUTED, fontsize=7.4, va="bottom")
    b.axvline(34, color=REF, linestyle=(0, (1, 1.5)), linewidth=0.7)
    b.text(36, 4, "34", color=MUTED, fontsize=7.4, va="bottom")
    b.plot(games, others, color="#9aa0a6", linewidth=1.5, marker="o", ms=3, markeredgecolor="white",
           markeredgewidth=0.4, label="other 17 pairs")
    for pair, (colour, marker) in CLOSE.items():
        b.plot(games, pairs[pair], color=colour, linewidth=1.4, marker=marker, ms=3.2, markeredgecolor="white",
               markeredgewidth=0.4, label=SHOWN[pair])
    b.plot(games, whole, color=INK, linewidth=1.3, linestyle=(0, (1.2, 1.4)), marker="s", ms=3,
           markeredgecolor="white", markeredgewidth=0.4, label="all seven")
    b.legend(loc="upper center", bbox_to_anchor=(0.45, -0.2), fontsize=7.4, frameon=False, handlelength=2.0,
             labelspacing=0.3, ncol=3, columnspacing=0.8)
    b.set_xticks([4, 10, 20, 50, 100, 200, 400])
    b.get_xaxis().set_major_formatter(matplotlib.ticker.ScalarFormatter())
    b.get_xaxis().set_minor_locator(matplotlib.ticker.NullLocator())
    b.set_xlim(3.6, 440)
    b.set_ylim(0, 102)
    b.set_xlabel("Games a pair in each arena (log scale)")
    b.set_ylabel("Two arenas agree (% of resamples)")
    b.set_title("(b) Two arenas on resampled maps", fontsize=8.4, loc="left", color=INK)
    for ax in (a, b):
        for side in ("top", "right"):
            ax.spines[side].set_visible(False)
    fig.subplots_adjust(left=0.09, right=0.985, bottom=0.31, top=0.91)
    OUT.mkdir(parents=True, exist_ok=True)
    fig.savefig(OUT / "fig_h2h.pdf")
    fig.savefig(OUT / "fig_h2h.png", dpi=220)
    print("whole order:", dict(zip(games, whole)))
    print("others median:", dict(zip(games, others)))
    for p in CLOSE:
        print(p, dict(zip(games, pairs[p])))


if __name__ == "__main__":
    main()
