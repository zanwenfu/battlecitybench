"""Where the tanks spend their time, without and with talking: all 70 games of the talk test (15 Nov 2026; free).

    python3 -I results/2026-11-14-talk-test/tools/positions_figure.py RUNS_DIR OUT_STEM      # repo root

RUNS_DIR holds the 70 game records. For every answer given while a tank is on the field, the tank's position (its own
YOU line: row and column of its top-left corner; a tank covers 2 x 2 cells) is added to a 26 x 26 grid. Each game's
grid is scaled to sum to 1, so every game counts the same, and the 35 games of an arm are averaged. Panels: no talk,
talk (the same scale), and talk minus no talk. The eagle is at row 24, column 12 on every map. Also printed: the share
of answers that stay put, and the nearer tank's mean distance from the eagle (as in talk_report.py). Writes OUT_STEM.png
and OUT_STEM.pdf.
"""
import glob
import importlib.util
import json
import re
import statistics
import sys
from pathlib import Path

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402
import numpy as np  # noqa: E402
from matplotlib.colors import TwoSlopeNorm  # noqa: E402
from matplotlib.patches import Rectangle  # noqa: E402

YOU = re.compile(r"^YOU \(P[12]\): row ([0-9.]+), col ([0-9.]+)", re.M)
N = 26
_spec = importlib.util.spec_from_file_location("talk_report", Path(__file__).resolve().parent / "talk_report.py")
TR = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(TR)  # the same "on the field" rule as the report: the YOU line does not say DESTROYED


START = {0: 8, 1: 16}  # each tank's starting column; both start on row 24, beside the eagle (columns 12-13)


def arm(paths):
    grids, still, field, near = [], 0, 0, []
    home = {0: [0, 0], 1: [0, 0]}  # per tank: answers with a position, of them on (within 1 cell of) its starting square
    for f in paths:
        turns = [r for r in (json.loads(x) for x in open(f)) if r["type"] == "turn"]
        g = np.zeros((N, N))
        game_near = []
        for t in turns:
            pos = []
            for k, part in enumerate((t, t["p2"])):
                if TR.on_field(part.get("prompt")):
                    field += 1
                    still += (part.get("decision") or {}).get("move") == "stop"
                m = YOU.search(part.get("prompt") or "")
                if not m:
                    continue
                r, c = float(m.group(1)), float(m.group(2))
                home[k][0] += 1
                home[k][1] += abs(r - 24) <= 1 and abs(c - START[k]) <= 1
                ri, ci = min(N - 2, int(round(r))), min(N - 2, int(round(c)))
                g[ri:ri + 2, ci:ci + 2] += 0.25
                pos.append(max(abs(r - 24), abs(c - 12)))
            if len(pos) == 2:
                game_near.append(min(pos))
        grids.append(g / g.sum())
        if game_near:
            near.append(statistics.mean(game_near))
    return (np.mean(grids, axis=0), 100 * still / field, statistics.mean(near), len(paths),
            {k: 100 * h[1] / h[0] for k, h in home.items()})


def frame(ax, title):
    ax.add_patch(Rectangle((12 - 0.5, 24 - 0.5), 2, 2, facecolor="none", edgecolor="#1d1d1f", linewidth=1.3))
    ax.text(13, 23.2, "eagle", ha="center", va="bottom", fontsize=6.5, color="#1d1d1f")
    for c, lab in ((8, "P1 start"), (16, "P2 start")):
        ax.add_patch(Rectangle((c - 0.5, 24 - 0.5), 2, 2, facecolor="none", edgecolor="#6b6b70", linewidth=0.8,
                               linestyle=(0, (2, 1.5))))
    ax.set_xlim(-0.5, N - 0.5)
    ax.set_ylim(N - 0.5, -0.5)
    ax.set_xticks([])
    ax.set_yticks([])
    ax.set_title(title, fontsize=8.5, loc="left")
    for s in ax.spines.values():
        s.set_color("#c8c8cc")


def main(runs_dir, out_stem):
    A = arm(sorted(glob.glob(f"{runs_dir}/*-notalk_*.jsonl")))
    B = arm(sorted(glob.glob(f"{runs_dir}/*-talk_*.jsonl")))
    assert A[3] == B[3] == 35, (A[3], B[3])
    top = max(A[0].max(), B[0].max())
    fig, axes = plt.subplots(1, 3, figsize=(10.2, 4.3), constrained_layout=True)
    for ax, (g, still, near, _, _), name in ((axes[0], A, "Without talking"), (axes[1], B, "With talking")):
        im = ax.imshow(100 * g, cmap="Blues", vmin=0, vmax=100 * top, interpolation="nearest")
        frame(ax, f"{name}\nstays put in {still:.0f}% of answers\nnearer tank {near:.1f} cells from the eagle")
    cb = fig.colorbar(im, ax=axes[1], fraction=0.046, pad=0.03)
    cb.set_label("share of time in the cell (%), same scale in both", fontsize=7)
    cb.ax.tick_params(labelsize=6.5)
    d = 100 * (B[0] - A[0])
    lim = np.abs(d).max()
    im2 = axes[2].imshow(d, cmap="RdBu_r", norm=TwoSlopeNorm(vcenter=0, vmin=-lim, vmax=lim), interpolation="nearest")
    frame(axes[2], "With minus without talking\nred: more time when talking\nblue: less")
    cb2 = fig.colorbar(im2, ax=axes[2], fraction=0.046, pad=0.03)
    cb2.set_label("percentage points", fontsize=7)
    cb2.ax.tick_params(labelsize=6.5)
    fig.suptitle("Where two Haiku 5.5 teammates spend their time on the same 35 maps (each game counts the same; dashed: "
                 "the two tanks' starting squares)", fontsize=8.6, x=0.01, ha="left")
    fig.savefig(f"{out_stem}.png", dpi=200, bbox_inches="tight")
    fig.savefig(f"{out_stem}.pdf", bbox_inches="tight")
    print(f"no talk: stays put {A[1]:.1f}%, nearer tank {A[2]:.2f} cells | talk: stays put {B[1]:.1f}%, nearer tank "
          f"{B[2]:.2f} cells | largest cell share {100 * top:.2f}%, largest difference {lim:.2f} points")
    for name, X in (("no talk", A), ("talk", B)):
        print(f"{name}: on or next to its starting square: P1 {X[4][0]:.1f}% of its answers with a position, "
              f"P2 {X[4][1]:.1f}%")


if __name__ == "__main__":
    main(*sys.argv[1:3])
