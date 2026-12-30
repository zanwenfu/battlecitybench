"""Part A of research_notes/group_additions_plan_2026-11-14.md: price against kills in the classic game (free; reads
the logged price of every answer; no model).

    python3 -I results/2026-11-14-group-additions/tools/price.py        # repo root

Per model, its 105 classic games (maps 1-35 x variations 6-8): the logged price a game (the sum of the logged price of
its answers, at the prices the harness used when the games were played), kills a game (results/paper/per_game.csv),
and kills above the careful script and above the turret per dollar. Writes outputs/price.txt and outputs/price.png.
"""
import csv
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
OUT = Path(__file__).resolve().parents[1] / "outputs"
SWEEPS = {"Opus": "opus-v1.2", "Sol": "sol-v1.2-105", "Sonnet": "sonnet-v1.2-125", "Haiku": "haiku-v1.2-125",
          "Luna": "luna-v1.2-125", "GLM": "glm5-v1.2"}
CSV = {"Claude Opus 5.5": "Opus", "gpt-6.1-sol": "Sol", "Claude Sonnet 5.5": "Sonnet", "Claude Haiku 5.5": "Haiku",
       "gpt-6-luna": "Luna", "GLM 5 (open weights)": "GLM", "Turret (baseline)": "turret",
       "Hint follower, careful (baseline)": "careful script"}


def main():
    kills = {}
    for r in csv.DictReader(open(ROOT / "results/paper/per_game.csv")):
        if r["table"] == "common105" and r["player"] in CSV:
            kills.setdefault(CSV[r["player"]], []).append(float(r["kills"]))
    kills = {p: sum(v) / len(v) for p, v in kills.items()}
    price = {}
    for p, lab in SWEEPS.items():
        m = json.loads(next((ROOT / "results").glob(f"*/sweeps/{lab}.json")).read_text())
        games = [g for g in m["games"] if 1 <= int(g["stage"]) <= 35 and int(g["seed"]) in (6, 7, 8)]
        assert len(games) == 105, p
        total = 0.0
        for g in games:
            for line in open(ROOT / "runs" / g["log"]):
                r = json.loads(line)
                if r["type"] == "turn":
                    total += r.get("cost_usd") or 0.0
        price[p] = total / 105
    L = ["Price against kills, classic games (105 each). Logged price at the harness's prices when played.", "",
         f"{'model':8}{'price a game':>14}{'kills a game':>14}{'above careful script':>22}{'per dollar':>12}{'above turret':>14}{'per dollar':>12}"]
    for p in sorted(price, key=lambda p: -kills[p]):
        ds, dt = kills[p] - kills["careful script"], kills[p] - kills["turret"]
        per = lambda d: f"{d / price[p]:>+12.2f}" if d > 0 else f"{'-':>12}"  # noqa: E731  (per dollar only for a gain)
        L.append(f"{p:8}{price[p]:>14.3f}{kills[p]:>14.2f}{ds:>+22.2f}{per(ds)}{dt:>+14.2f}{per(dt)}")
    L.append(f"{'careful script':16}{0:>6.3f}{kills['careful script']:>14.2f}")
    L.append(f"{'turret':16}{0:>6.3f}{kills['turret']:>14.2f}")
    OUT.mkdir(exist_ok=True)
    (OUT / "price.txt").write_text("\n".join(L) + "\n")
    print("\n".join(L))

    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt
    ink, muted, mark = "#1f2328", "#6e7781", "#2f6fbd"
    fig, ax = plt.subplots(figsize=(6.4, 4.0), dpi=200)
    for name, y, style in (("careful script (no model, price 0)", kills["careful script"], "-"),
                           ("turret (never moves, price 0)", kills["turret"], "--")):
        ax.axhline(y, color=muted, lw=1.2, ls=style, zorder=1)
        ax.text(3.9, y + 0.15, name, color=muted, fontsize=8, va="bottom", ha="right")
    for p in price:
        ax.scatter(price[p], kills[p], s=46, color=mark, edgecolor="white", linewidth=2, zorder=3)
        off = {"Haiku": (6, 6), "Luna": (7, -12)}.get(p, (7, -3))
        ax.annotate(f"{p}  ${price[p]:.2f}", (price[p], kills[p]), xytext=off, textcoords="offset points", fontsize=8.5, color=ink,
                    ha="right" if off[0] < 0 else "left")
    ax.set_xscale("log")
    ax.set_xlim(0.04, 4.0)
    ax.set_ylim(7.5, 17)
    ax.set_xlabel("Logged price per game (US dollars, log scale)", fontsize=9, color=ink)
    ax.set_ylabel("Kills per game (of 20)", fontsize=9, color=ink)
    ax.set_xticks([0.05, 0.1, 0.25, 0.5, 1, 2])
    ax.set_xticklabels(["$0.05", "$0.10", "$0.25", "$0.50", "$1", "$2"])
    ax.tick_params(labelsize=8, colors=muted)
    for s in ("top", "right"):
        ax.spines[s].set_visible(False)
    for s in ("left", "bottom"):
        ax.spines[s].set_color("#d0d7de")
    ax.grid(axis="y", color="#eaeef2", lw=0.8, zorder=0)
    ax.set_title("Price against kills in the classic game (105 games each)", fontsize=10, color=ink, loc="left")
    fig.tight_layout()
    fig.savefig(OUT / "price.png")


if __name__ == "__main__":
    main()
