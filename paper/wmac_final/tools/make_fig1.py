"""Figure 1 of the workshop paper: one saved moment of the talk test, re-asked with one thing changed, shown with the
game's own graphics.

The moment is m16-t095-P2 of results/2026-11-16-talk-probes (map 16, variation 6, turn 95, the second tank), on one of
the maps the text was not tuned on (17 Nov 2026; until then the figure showed m04-t083-P2, on a tuning map).

The pictures are the game's own renderer, not a redrawing. env/viewer/frame.html replays the logged game through the
same BattleCityEnv as the replay viewer, checks it against the log after every turn, and draws the start of the asked
turn with the game's PixiJS renderer and sprites. The two frames were taken on 16 Nov 2026 with the viewer's dev server
running (cd env && npm run viewer) and the log copied into runs/, by headless Chrome:

    chrome --headless=new --window-size=512,480 --force-device-scale-factor=3 --virtual-time-budget=20000 \
        --screenshot=map4_turn83.png "http://localhost:5174/frame.html?run=<log>&turn=83&res=3"

and the same for turn 8 (whose clear tanks give the legend's sprites). They are kept in paper/wmac/figures/frames/, with
every tank's position at both turns from the Python replay (positions.json), so this script needs no browser.

The four answers are the probe's saved answers for this moment (outputs/answers_b*.jsonl); the quoted messages are the
last teammate line of TEAM TALK in versions A and C (outputs/prompts.jsonl.xz). No model is called.

    python3 -I paper/wmac/tools/make_fig1.py      # from the repo root
Writes paper/wmac/figures/fig1_moment.{pdf,png}.
"""
import json
import lzma
import textwrap
from pathlib import Path

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402
from matplotlib.patches import FancyBboxPatch, Rectangle  # noqa: E402
from PIL import Image  # noqa: E402

ROOT = Path(__file__).resolve().parents[3]
OUT = ROOT / "paper" / "wmac" / "figures"
FRAMES = OUT / "frames"
PROBES = ROOT / "results" / "2026-11-16-talk-probes" / "outputs"
MOMENT = "m16-t095-P2"
SCALE, ORIGIN = 6, 96  # frame pixels per game pixel (zoom 2 x density 3), and where the battlefield starts
INK, MUTED, RULE, BODY = "#1d1d1f", "#5f6368", "#b8bcc2", "#3c4043"
HOLD, MOVE, MARK = "#1f5f9e", "#a8432a", "#e0312b"


def px(v):
    return ORIGIN + SCALE * v


def crop(img, x, y, w=16, h=16):
    return img.crop((px(x), px(y), px(x + w), px(y + h)))


def answers():
    out = {}
    for f in sorted(PROBES.glob("answers_b*.jsonl")):
        for line in open(f):
            a = json.loads(line)
            if a["id"] == MOMENT:
                out[a["version"]] = a
    assert set(out) == set("ABCD"), out.keys()
    return out


def last_teammate_line(version):
    with lzma.open(PROBES / "prompts.jsonl.xz", "rt") as f:
        f.readline()
        for line in f:
            r = json.loads(line)
            if r.get("id") == MOMENT and r["version"] == version:
                lines = [x for x in r["user"].split("\n") if x.strip().startswith("turn ") and ", teammate: " in x]
                return lines[-1].split(", teammate: ", 1)[1].strip().strip('"')
    raise KeyError(version)


def main():
    pos4 = json.loads((FRAMES / "positions.json").read_text())  # map 4: the legend's sprites only
    pos = json.loads((FRAMES / "map16_positions.json").read_text())
    f83 = Image.open(FRAMES / "map16_turn95.png").convert("RGB")
    f8 = Image.open(FRAMES / "map4_turn8.png").convert("RGB")
    t83, t8 = pos["95"], pos4["8"]
    p1, p2 = (next(t for t in t83["tanks"] if t["player"] == n) for n in (0, 1))
    q1, q2 = (next(t for t in t8["tanks"] if t["player"] == n) for n in (0, 1))
    enemy8 = next(t for t in t8["tanks"] if t["side"] == "bot" and t["x"] == 40)
    eagle = pos4["83"]["eagle"]
    # the legend: sprites cut from the game's own frames (map 4: brick, steel, water and trees where the map has them)
    legend = [("brick", crop(f8, 128, 64)), ("steel", crop(f8, 0, 192)), ("water", crop(f8, 0, 80)),
              ("forest", crop(f8, 16, 0)), ("eagle", crop(f8, eagle["x"], eagle["y"])),
              ("enemy", crop(f8, enemy8["x"], enemy8["y"])), ("P1", crop(f8, q1["x"], q1["y"])),
              ("P2", crop(f8, q2["x"], q2["y"]))]
    board = f83.crop((ORIGIN - 9, ORIGIN - 9, px(208) + 9, px(208) + 9))
    ans = answers()
    said_a, said_c = last_teammate_line("A"), last_teammate_line("C")
    quote_a = said_a.split("P2, ", 1)[1] if "P2, " in said_a else said_a
    quote_c = said_c.split("P2, ", 1)[1] if "P2, " in said_c else said_c

    plt.rcParams.update({"pdf.fonttype": 42, "ps.fonttype": 42, "font.family": "DejaVu Sans", "font.size": 7.0})
    fig = plt.figure(figsize=(7.0, 3.05))

    # legend: two rows of four sprites, as in BattleAgentBench's map figures
    for i, (label, sprite) in enumerate(legend):
        row, col = divmod(i, 4)
        ax = fig.add_axes((0.008 + col * 0.088, 0.925 - row * 0.062, 0.022, 0.05))
        ax.imshow(sprite, interpolation="nearest")
        ax.axis("off")
        fig.text(0.033 + col * 0.088, 0.95 - row * 0.062, label, fontsize=7.4, va="center", ha="left", color=INK)

    # the board at the start of turn 83
    ax = fig.add_axes((0.008, 0.01, 0.345, 0.79))
    ax.imshow(board, interpolation="nearest")
    ax.set_xticks([])
    ax.set_yticks([])
    for side in ax.spines.values():
        side.set_visible(False)
    off = ORIGIN - 9

    def box(t, label, where):
        x0, y0 = px(t["x"]) - off, px(t["y"]) - off
        ax.add_patch(Rectangle((x0 - 6, y0 - 6), 108, 108, fill=False, edgecolor=MARK, linewidth=1.4, zorder=5))
        tx, ty, ha = {"above": (x0 + 48, y0 - 14, "center"), "above-left": (x0 - 6, y0 - 14, "left"),
                      "right": (x0 + 112, y0 + 48, "left"), "left": (x0 - 14, y0 + 48, "right")}[where]
        ax.text(tx, ty, label, color="#ffffff", fontsize=7.2, fontweight="bold", ha=ha,
                va="bottom" if where.startswith("above") else "center", zorder=6,
                bbox=dict(boxstyle="round,pad=0.18", facecolor=MARK, edgecolor="none"))

    box(p2, "P2 (asked again)", "above")
    box(p1, "P1", "above")
    for t in t83["tanks"]:
        if t["side"] == "bot" and t["letter"]:
            x0, y0 = px(t["x"]) - off, px(t["y"]) - off
            ax.text(x0 + 100, y0 + 70, t["letter"], color=INK, fontsize=7.2, fontweight="bold", ha="left", va="center",
                    zorder=6, bbox=dict(boxstyle="round,pad=0.15", facecolor="#ffffff", edgecolor="none"))
    ax.set_title("Map 16, turn 95, as the game draws it", fontsize=7.8, loc="left", pad=2.5, color=INK)

    # the four versions, in dashed boxes as in BattleAgentBench's case figure
    tx = fig.add_axes((0.375, 0.0, 0.62, 1.0))
    tx.axis("off")
    tx.set_xlim(0, 1)
    tx.set_ylim(0, 1)
    tx.text(0.0, 0.975, "The same moment asked again, with one input changed", fontsize=8.6, fontweight="bold",
            color=INK, va="top")
    tx.text(0.02, 0.895, "What was changed", fontsize=7.4, color=MUTED, va="top")
    tx.text(0.735, 0.895, "Output: P2's answer", fontsize=7.4, color=MUTED, va="top")

    def describe(a):
        if a["move"] in ("stop", None):
            return ("stands still" + (", fires up" if a["fire"] else ""), HOLD)
        return (f"drives {a['move']} {a['cells']:.0f} cells to hunt", MOVE)

    rows = [
        ("A", "Messages as played", "“" + textwrap.shorten(quote_a, 60, placeholder="…") + "”"),
        ("B", "Own messages only", "P2's own earlier messages fill the message list"),
        ("C", "Teammate's messages from another game", "“…" + textwrap.shorten(quote_c, 56, placeholder="…") + "”"
         + " (the letters name that game's enemies)"),
        ("D", "No message channel", "rules text with no mention of talk"),
    ]
    y, h = 0.845, 0.175
    for key, head, detail in rows:
        tx.add_patch(FancyBboxPatch((0.006, y - h + 0.012), 0.694, h - 0.03, boxstyle="round,pad=0.004,rounding_size=0.01",
                                    facecolor="#fbf6ef", edgecolor=RULE, linewidth=0.8, linestyle=(0, (3, 2))))
        tx.text(0.015, y - 0.022, key, fontsize=8.8, fontweight="bold", color=INK, va="top")
        tx.text(0.06, y - 0.022, head, fontsize=8.0, fontweight="bold", color=INK, va="top")
        tx.text(0.06, y - 0.078, textwrap.fill(detail, 52), fontsize=7.5, color=BODY, va="top", linespacing=1.2)
        label, colour = describe(ans[key])
        tx.add_patch(FancyBboxPatch((0.72, y - h + 0.012), 0.27, h - 0.03, boxstyle="round,pad=0.004,rounding_size=0.01",
                                    facecolor="#eef4fa" if colour == HOLD else "#fbefea", edgecolor=RULE, linewidth=0.8,
                                    linestyle=(0, (3, 2))))
        tx.text(0.735, y - h / 2 + 0.003, textwrap.fill(label, 17), fontsize=7.8, color=colour, va="center",
                fontweight="bold", linespacing=1.1)
        y -= h + 0.012

    OUT.mkdir(parents=True, exist_ok=True)
    fig.savefig(OUT / "fig1_moment.pdf", dpi=300)
    fig.savefig(OUT / "fig1_moment.png", dpi=220)
    print("written", OUT / "fig1_moment.pdf")
    for k in "ABCD":
        print(k, ans[k]["move"], ans[k]["cells"], ans[k]["fire"])


if __name__ == "__main__":
    main()
