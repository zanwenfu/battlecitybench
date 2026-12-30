"""The workshop paper's effects figure: the team and talk contrasts with their 95% intervals, drawn from saved results.

(a) Teams, difference in games won (points). The three rows for the search teams are recomputed here from
    results/2026-11-15-positive-control/outputs/games.jsonl and results/2026-11-16-strong-control/outputs/games.jsonl
    (105 paired games each), maps resampled 10,000 times with seed 1, as everywhere in the paper: joint minus separate;
    the stronger separate team (five futures, 500 simulated a turn) minus the joint team (three futures, 492 a turn),
    at about equal computing (similar computation in the paper); and joint minus separate at the stronger level. The other rows are as published: heeding
    scripts minus separate search and Haiku pair minus heeding scripts, results/2026-11-16-four-teams/README.md; one Haiku
    controlling both tanks minus the Haiku pair, results/2026-11-17-joint-control/README.md; the GPT-6 Luna pair minus the
    heeding scripts, results/2026-11-17-luna-teams-talk/README.md; the search teams holding fire for the teammate (joint
    minus separate, and the stronger separate minus joint), results/2026-11-17-holdfire-control/README.md.
(b) Talk, difference in points: wins and standing still at the first turn over all 105 games (maps 1-35 x variations
    6-8: the first seed's games and the replication's 70 new ones, results/2026-11-17-talk-replication/README.md);
    standing still over the first seed's held-out maps 13-35 (results/2026-11-15-review-checks, as in paper/draft.md
    VI.44) and over the replication's 70 new games (results/2026-11-17-talk-replication); GPT-6 Luna's standing still with
    and without the channel on variation 6 (results/2026-11-17-luna-teams-talk); and the re-asked moments
    (results/2026-11-16-talk-probes/README.md; F, the empty channel, results/2026-11-16-listening-probes/README.md;
    G and H, one author's lines only, results/2026-11-17-authorship-probes/README.md; N, S and L, content-free text, the
    holding sentences made content-free and Luna's lines, results/2026-11-17-content-probes/README.md).

    python3 -I paper/wmac_final/tools/make_fig_effects.py      # from the repo root
Writes paper/wmac_final/figures/fig_effects.{pdf,png} (final version: clearer row names, 30 Dec).
"""
import collections
import json
import random
from pathlib import Path

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402

ROOT = Path(__file__).resolve().parents[3]
OUT = ROOT / "paper" / "wmac_final" / "figures"
INK, MUTED, GRIDC, MARK = "#1d1d1f", "#5f6368", "#e4e4e7", "#0072B2"
plt.rcParams.update({"pdf.fonttype": 42, "ps.fonttype": 42, "font.size": 7.6, "font.family": "DejaVu Sans", "axes.edgecolor": MUTED, "axes.labelcolor": INK,
                     "xtick.color": MUTED, "ytick.color": INK, "axes.linewidth": 0.6})


def planner_rows():
    won = collections.defaultdict(dict)
    for level, name in (("3", "2026-11-15-positive-control"), ("5", "2026-11-16-strong-control")):
        for line in open(ROOT / "results" / name / "outputs/games.jsonl"):
            g = json.loads(line)
            won[(g["stage"], g["seed"])][g["arm"] + level] = int(g["result"] == "won")
    assert len(won) == 105 and all(set(v) == {"joint3", "separate3", "joint5", "separate5"} for v in won.values())

    def contrast(x, y):
        by_map = collections.defaultdict(list)
        for (stage, seed), v in won.items():
            by_map[stage].append(v[x] - v[y])
        maps = sorted(by_map)
        n = sum(len(v) for v in by_map.values())
        point = 100 * sum(sum(v) for v in by_map.values()) / n
        rng, draws = random.Random(1), []
        for _ in range(10000):
            rows = [d for _ in maps for d in by_map[rng.choice(maps)]]
            draws.append(100 * sum(rows) / len(rows))
        draws.sort()
        return point, draws[249], draws[9749]

    return contrast("joint3", "separate3"), contrast("separate5", "joint3"), contrast("joint5", "separate5")


def panel(ax, rows, xlabel, title, xlim):
    ax.axvline(0, color=MUTED, linewidth=0.7, zorder=1)
    ax.grid(True, axis="x", color=GRIDC, linewidth=0.5)
    ax.set_axisbelow(True)
    for i, (label, point, lo, hi) in enumerate(rows):
        y = len(rows) - 1 - i
        if point is None:  # a group heading, no data
            continue
        ax.plot([lo, hi], [y, y], color=MARK, linewidth=1.6, solid_capstyle="butt", zorder=2)
        ax.plot(point, y, "o", color=MARK, ms=5.0, markeredgecolor="white", markeredgewidth=0.6, zorder=3)
    ax.set_yticks(range(len(rows)))
    ax.set_yticklabels([r[0] for r in reversed(rows)], fontsize=7.6)
    for tick, row in zip(ax.get_yticklabels(), reversed(rows)):
        if row[1] is None:
            tick.set_fontstyle("italic")
            tick.set_color(MUTED)
    ax.set_xlim(*xlim)
    ax.set_ylim(-0.6, len(rows) - 0.4)
    ax.set_xlabel(xlabel)
    ax.set_title(title, fontsize=8.2, loc="right", color=INK)
    for side in ("top", "right", "left"):
        ax.spines[side].set_visible(False)
    ax.tick_params(axis="y", length=0)


def main():
    joint, equal, strong = planner_rows()
    teams = [
        ("Search teams:", None, None, None),
        ("Joint − separate", *joint),
        ("Joint − stronger separate", -equal[0], -equal[2], -equal[1]),
        ("Stronger joint − stronger separate", *strong),
        ("Search teams holding fire:", None, None, None),
        ("Joint − separate", 6.7, -1.9, 15.2),
        ("Joint − stronger separate", -17.1, -30.5, -4.8),
        ("Different players:", None, None, None),
        ("Hold-fire scripts \u2212 separate search", 14.3, 1.9, 26.7),
        ("Haiku pair \u2212 hold-fire scripts", 0.0, -11.4, 10.5),
        ("One Haiku, both tanks \u2212 Haiku pair", -1.0, -11.4, 9.5),
        ("Luna pair \u2212 hold-fire scripts", 1.9, -9.5, 12.4),
    ]
    talk = [
        ("Games won:", None, None, None),
        ("Talk − no talk, 105 games", -5.7, -14.3, 2.9),
        ("Answers standing still:", None, None, None),
        ("Talk − no talk, 23 held-out maps", 14.3, 9.5, 19.0),
        ("Talk − no talk, 70 new games", 18.9, 16.6, 21.1),
        ("Luna: talk − no talk, 35 games", 4.1, 2.0, 6.2),
        ("Re-asked moments, standing still:", None, None, None),
        ("Real messages − no channel", 12.2, 8.3, 16.1),
        ("Empty channel − no channel", 4.7, 1.3, 8.3),
        ("Content-free − empty channel", -0.3, -3.6, 2.9),
        ("Real − content-free messages", 7.8, 4.4, 11.4),
        ("Real − guarding made content-free", 3.6, 0.8, 6.5),
        ("Real − another game's messages", 2.1, -1.3, 5.7),
        ("Another game's − a Luna game's", 0.0, -2.3, 2.6),
    ]
    fig = plt.figure(figsize=(7.0, 2.55))
    a = fig.add_axes((0.285, 0.2, 0.2, 0.69))
    b = fig.add_axes((0.75, 0.2, 0.235, 0.69))
    panel(a, teams, "Difference in games won (points)", "(a) Teams: what the wins show", (-32, 32))
    panel(b, talk, "Difference (points)", "(b) Talk: wins and standing still", (-30, 30))
    OUT.mkdir(parents=True, exist_ok=True)
    fig.savefig(OUT / "fig_effects.pdf")
    fig.savefig(OUT / "fig_effects.png", dpi=220)
    print("joint-separate:", tuple(round(x, 1) for x in joint), "equal computing:", tuple(round(x, 1) for x in equal),
          "stronger:", tuple(round(x, 1) for x in strong))


if __name__ == "__main__":
    main()
