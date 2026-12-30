"""The workshop paper's environment figure: three formats on map 14, drawn by the game itself.

Frames (paper/wmac/figures/frames/), taken on 16 Nov 2026 like Figure 1's: env/viewer/frame.html replays a logged game
through the viewer's checked replay to the start of a turn and draws it with the game's own renderer; headless Chrome
saved the picture (see make_fig1.py for the command). The games are logs the study already holds:
  (a) the classic game, Claude Opus 5.5 alone, map 14, seed 6, turn 42 (runs/20261102T205401Z_opus-v1.2_..._stage14_seed6)
  (b) a team, two Claude Haiku 5.5 tanks, map 14, seed 6, turn 16      (runs/20261102T235738Z_team-haiku_..._stage14_seed6)
  (c) one-on-one, GPT-6.1 Sol (P1) against Claude Opus 5.5 (P2), map 14 mirrored, turn 11; Sol wins on turn 12
      (results/2026-11-04-duel-35-maps/logs/duel-sol.tar.xz: 20261104T061145Z_top-os_sol_vs_opus_stage14_seed6)
Map 14 was chosen on 16 Nov at the user's request for a richer map (brick, steel, water and forest); the moments were
picked by replay so that every player tank is in the open and every enemy is a plain one (no armoured or flashing tank
that the renderer colours like a player). Tank positions come from the Python replay of the same logs
(frames/map14_positions.json). The legend's sprites are cut from Figure 1's frame at turn 8 of map 4. No model is called.
(The first version used map 1: frames map1_*.png and map1_positions.json, kept.)

    python3 -I paper/wmac/tools/make_fig_formats.py      # from the repo root
Writes paper/wmac/figures/fig_formats.{pdf,png}.
"""
import json
from pathlib import Path

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402
from matplotlib.patches import Rectangle  # noqa: E402
from PIL import Image  # noqa: E402

ROOT = Path(__file__).resolve().parents[3]
OUT = ROOT / "paper" / "wmac" / "figures"
FRAMES = OUT / "frames"
SCALE, ORIGIN = 6, 96
INK, MARK = "#1d1d1f", "#e0312b"
plt.rcParams.update({"pdf.fonttype": 42, "ps.fonttype": 42, "font.family": "DejaVu Sans", "font.size": 7.0})


def px(v):
    return ORIGIN + SCALE * v


def crop(img, x, y, w=16, h=16):
    return img.crop((px(x), px(y), px(x + w), px(y + h)))


def main():
    pos = json.loads((FRAMES / "map14_positions.json").read_text())
    legend_src = Image.open(FRAMES / "map4_turn8.png").convert("RGB")
    p4 = json.loads((FRAMES / "positions.json").read_text())["8"]
    q1, q2 = (next(t for t in p4["tanks"] if t["player"] == n) for n in (0, 1))
    enemy = next(t for t in p4["tanks"] if t["side"] == "bot" and t["x"] == 40)
    legend = [("brick", crop(legend_src, 128, 64)), ("steel", crop(legend_src, 0, 192)),
              ("water", crop(legend_src, 0, 80)), ("forest", crop(legend_src, 16, 0)),
              ("eagle (base)", crop(legend_src, 96, 192)), ("enemy tank", crop(legend_src, enemy["x"], enemy["y"])),
              ("P1", crop(legend_src, q1["x"], q1["y"])), ("P2", crop(legend_src, q2["x"], q2["y"]))]
    panels = [
        ("map14_solo_turn42.png", "solo", "(a) The solo game: one agent against 20\nenemy tanks, defending its eagle"),
        ("map14_team_turn16.png", "team", "(b) Teams: two copies of one agent share\nthe eagle (talk adds a message a turn)"),
        ("map14_duel_turn11.png", "duel", "(c) One-on-one: two agents, two eagles,\nno enemy tanks"),
    ]
    fig = plt.figure(figsize=(7.0, 2.95))
    x = 0.012  # each entry takes the sprite, a gap and its label's width (about 0.0085 of the figure a character)
    for label, sprite in legend:
        ax = fig.add_axes((x, 0.925, 0.03, 0.06))
        ax.imshow(sprite, interpolation="nearest")
        ax.axis("off")
        fig.text(x + 0.034, 0.955, label, fontsize=7.4, va="center", ha="left", color=INK)
        x += 0.034 + 0.0085 * len(label) + 0.03

    for i, (frame, key, title) in enumerate(panels):
        img = Image.open(FRAMES / frame).convert("RGB")
        board = img.crop((ORIGIN - 9, ORIGIN - 9, px(208) + 9, px(208) + 9))
        off = ORIGIN - 9
        ax = fig.add_axes((0.012 + i * 0.333, 0.17, 0.31, 0.72))
        ax.imshow(board, interpolation="nearest")
        ax.set_xticks([])
        ax.set_yticks([])
        for side in ax.spines.values():
            side.set_visible(False)
        ax.text(0.5, -0.04, title, transform=ax.transAxes, ha="center", va="top", fontsize=7.4, color=INK,
                linespacing=1.15)

        def tag(x, y, text, where="above"):
            x0, y0 = px(x) - off, px(y) - off
            ax.add_patch(Rectangle((x0 - 6, y0 - 6), 108, 108, fill=False, edgecolor=MARK, linewidth=1.3, zorder=5))
            tx, ty, ha, va = {"above": (x0 + 48, y0 - 12, "center", "bottom"),
                              "below": (x0 + 48, y0 + 110, "center", "top"),
                              "right": (x0 + 110, y0 + 48, "left", "center"),
                              "left": (x0 - 14, y0 + 48, "right", "center")}[where]
            ax.text(tx, ty, text, color="#ffffff", fontsize=7.0, fontweight="bold", ha=ha, va=va, zorder=6,
                    bbox=dict(boxstyle="round,pad=0.16", facecolor=MARK, edgecolor="none"))

        p = pos[key]
        players = {t["player"]: t for t in p["tanks"] if t["side"] == "player"}
        if key == "solo":
            tag(players[0]["x"], players[0]["y"], "agent", "above")
            tag(p["eagle"]["x"], p["eagle"]["y"], "eagle", "left")
        elif key == "team":
            tag(players[0]["x"], players[0]["y"], "P1", "left")
            tag(players[1]["x"], players[1]["y"], "P2", "right")
            tag(p["eagle"]["x"], p["eagle"]["y"], "shared eagle", "left")
        else:
            tag(players[0]["x"], players[0]["y"], "Sol (P1)", "left")
            tag(players[1]["x"], players[1]["y"], "Opus (P2)", "right")
            tag(p["topEagle"]["x"], p["topEagle"]["y"], "Opus's eagle", "right")
            tag(p["eagle"]["x"], p["eagle"]["y"], "Sol's eagle", "left")

    OUT.mkdir(parents=True, exist_ok=True)
    fig.savefig(OUT / "fig_formats.pdf", dpi=300)
    fig.savefig(OUT / "fig_formats.png", dpi=220)
    print("written", OUT / "fig_formats.pdf")


if __name__ == "__main__":
    main()
