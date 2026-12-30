"""Pictures of three talk-test moments (15 Nov 2026; free; no model). Each game is replayed exactly to the start of
a turn, every replayed turn checked against the logged state, and the map is drawn with both tanks' messages that turn.

    python3 -I results/2026-11-14-talk-test/tools/moments.py RUNS_DIR OUT.png      # repo root; RUNS_DIR holds the talk games
"""
import glob
import json
import re
import sys
import textwrap
from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(ROOT / "python"))
import matplotlib  # noqa: E402

matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402
from matplotlib.patches import Rectangle  # noqa: E402

# (map, turn as numbered in the prompt, heading, one plain sentence)
MOMENTS = [
    (4, 40, "One guards, one hunts", "P2 holds beside the eagle. P1 has driven to the far left and is lined up under B."),
    (9, 62, "A claim is honoured", "Last turn P2 said it would shoot K. P1 leaves K to P2 and goes for J."),
    (7, 21, "Holding too long", "P1 has held its place since turn 3 and P2 since turn 6, waiting for an enemy to line up."),
]
TERRAIN = {"#": "#b4532a", "@": "#a9afb7", "~": "#2f6fb5", ":": "#d8e4ef", "%": "#4f8f3a"}
ENEMY = re.compile(r"^\s+([A-Z]): (\w+), (\d+) hp, row ([0-9.]+), col ([0-9.]+), facing (\w+)")
P_COL = {1: "#f2c94c", 2: "#6fcf97"}


def state_at(path, turn_no):
    from battle_city_bench import BattleCityEnv
    from battle_city_bench.llm.replay import _reset
    from battle_city_bench.llm.seats import same_state, state_of
    recs = [json.loads(x) for x in open(path)]
    cfg, turns = recs[0], [r for r in recs if r["type"] == "turn"]
    with BattleCityEnv() as env:
        obs = _reset(env, cfg, cfg["decision_ticks"])
        for j in range(turn_no - 1):
            obs, *_ = env.step(turns[j].get("actions") or [turns[j]["action"]])
            if "after" in turns[j] and not same_state(turns[j]["after"], state_of(obs)):
                raise RuntimeError(f"{path}: replay out of step at turn {turns[j]['turn']}")
    t = turns[turn_no - 1]
    assert f"TURN {turn_no} " in t["prompt"], "the prompt is not the turn asked for"
    # each drawn tank must stand where its own prompt says it is
    for n, part in ((0, t), (1, t["p2"])):
        if m := re.search(r"^YOU \(P[12]\): row ([0-9.]+), col ([0-9.]+)", part["prompt"], re.M):
            tk = next(x for x in obs["tanks"] if x["side"] == "player" and x["player"] == n)
            assert abs(tk["y"] / 8 - float(m.group(1))) < 0.05 and abs(tk["x"] / 8 - float(m.group(2))) < 0.05, (path, turn_no, n)
    return obs, t


def letters_of(obs, prompt):
    out = {}
    for line in prompt.split("\n"):
        if m := ENEMY.match(line):
            r, c = float(m.group(4)), float(m.group(5))
            best = min((x for x in obs["tanks"] if x["side"] == "bot"), default=None,
                       key=lambda x: abs(x["y"] / 8 - r) + abs(x["x"] / 8 - c))
            if best is not None and abs(best["y"] / 8 - r) + abs(best["x"] / 8 - c) <= 0.3:
                out[best["id"]] = m.group(1)
    return out


def tank(ax, x, y, d, face, label, ink):
    ax.add_patch(Rectangle((x + 1, y + 1), 14, 14, facecolor=face, edgecolor="#000", linewidth=0.6, zorder=4))
    bx, by, bw, bh = {"up": (7, -2, 2, 6), "down": (7, 12, 2, 6), "left": (-2, 7, 6, 2), "right": (12, 7, 6, 2)}[d]
    ax.add_patch(Rectangle((x + bx, y + by), bw, bh, facecolor=face, edgecolor="#000", linewidth=0.4, zorder=4))
    ax.text(x + 8, y + 8.6, label, ha="center", va="center", fontsize=6.2, color=ink, fontweight="bold", zorder=5)


def draw_map(ax, obs, letters):
    ax.add_patch(Rectangle((0, 0), 208, 208, facecolor="#111", zorder=0))
    for r, row in enumerate(obs["terrain"]):
        for c, ch in enumerate(row):
            if ch in TERRAIN:
                ax.add_patch(Rectangle((c * 4, r * 4), 4, 4, facecolor=TERRAIN[ch], linewidth=0,
                                       alpha=0.55 if ch == "%" else 1, zorder=1 if ch != "%" else 6))
    e = obs["eagle"]
    ax.add_patch(Rectangle((e["x"] + 1, e["y"] + 1), 14, 14, facecolor="#7a6a2a" if e["broken"] else "#e8c547",
                           edgecolor="#000", linewidth=0.6, zorder=3))
    ax.text(e["x"] + 8, e["y"] + 8.6, "eagle", ha="center", va="center", fontsize=4.6, color="#000", zorder=5)
    for t in obs["tanks"]:
        if t["side"] == "player":
            n = t["player"] + 1  # the tank's owner (0 = P1); a tank that reappears gets a new id, so ids say nothing
            tank(ax, t["x"], t["y"], t["direction"], P_COL[n], f"P{n}", "#000")
        else:
            tank(ax, t["x"], t["y"], t["direction"], "#cfcfcf", letters.get(t["id"], "?"), "#000")
    for b in obs["bullets"]:
        ax.add_patch(Rectangle((b["x"] - 1, b["y"] - 1), 3, 3, facecolor="#ffffff" if b["side"] == "bot" else "#ffd400",
                               linewidth=0, zorder=7))
    ax.set_xlim(0, 208)
    ax.set_ylim(208, 0)
    ax.set_aspect("equal")
    ax.set_xticks([])
    ax.set_yticks([])


def main(runs_dir, out):
    fig, axes = plt.subplots(len(MOMENTS), 2, figsize=(9.6, 3.55 * len(MOMENTS)), gridspec_kw={"width_ratios": [1, 1.25]})
    for row, (stage, turn_no, head, line) in zip(axes, MOMENTS):
        path = next(p for p in sorted(glob.glob(f"{runs_dir}/*-talk_*_stage{stage}_seed6.jsonl")))
        obs, t = state_at(path, turn_no)
        draw_map(row[0], obs, letters_of(obs, t["prompt"]))
        row[0].set_title(f"Map {stage}, turn {turn_no}", fontsize=8.5, loc="left")
        ax = row[1]
        ax.axis("off")
        text = [(head, 11, "bold", "#1d1d1f"), (textwrap.fill(line, 62), 8.4, "normal", "#1d1d1f"), ("", 5, "normal", "#000")]
        for who, part in (("P1", t), ("P2", t["p2"])):
            text.append((f"{who} says to its teammate:", 8, "bold", "#6b6b70"))
            text.append((textwrap.fill("“" + (part.get("message") or "") + "”", 70), 7.6, "normal", "#1d1d1f"))
        y = 0.98
        for s, size, weight, color in text:
            ax.text(0.0, y, s, transform=ax.transAxes, fontsize=size, fontweight=weight, color=color, va="top", ha="left")
            y -= 0.035 * size / 8 * (s.count("\n") + 1) + 0.03
    fig.suptitle("Teammates who can talk: three moments from the games, replayed exactly", fontsize=10.5, x=0.01, ha="left")
    fig.tight_layout(rect=(0, 0, 1, 0.975))
    fig.savefig(out, dpi=170)
    print("written", out)


if __name__ == "__main__":
    main(*sys.argv[1:3])
