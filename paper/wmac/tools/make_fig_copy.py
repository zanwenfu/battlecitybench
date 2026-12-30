"""Figure 2 of the workshop draft: how many answers the loser must copy from the winner before the winner no longer
wins, for the first 700 duels and the 770 later ones (free; reads saved outputs only).
    python3 -I paper/wmac/tools/make_fig_copy.py        # from the repo root; writes paper/wmac/figures/fig_copy.pdf
Sources: results/2026-11-04-duel-diagnosis/per_game.csv (column jstar); results/2026-11-12-duels-unseen/outputs."""
import csv, json
from pathlib import Path
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

ROOT = Path(__file__).resolve().parents[3]
R = ROOT / "results"
old = [int(r["jstar"]) for r in csv.DictReader(open(R / "2026-11-04-duel-diagnosis" / "per_game.csv"))
       if r["result"] in ("p1", "p2") and r["jstar"]]
new = []
for r in map(json.loads, open(R / "2026-11-12-duels-unseen" / "outputs" / "prefix_new.jsonl")):
    new.append(next(o["j"] for o in r["outcomes"] if o["result"] != r["result"]))
BINS = [("1", lambda j: j == 1), ("2-3", lambda j: 2 <= j <= 3), ("4-5", lambda j: 4 <= j <= 5),
        ("6-10", lambda j: 6 <= j <= 10), ("over 10", lambda j: j > 10)]
share = lambda js: [100 * sum(f(j) for j in js) / len(js) for _, f in BINS]
a, b = share(old), share(new)
print(len(old), [round(x, 1) for x in a]); print(len(new), [round(x, 1) for x in b])

INK, MUTED, C1, C2 = "#1b1f24", "#5b6470", "#1f5fa8", "#e08a1e"
plt.rcParams.update({"font.family": "serif", "font.size": 8, "axes.edgecolor": MUTED, "axes.linewidth": 0.6,
                     "hatch.linewidth": 0.5})
fig, ax = plt.subplots(figsize=(3.35, 2.15))
w, gap = 0.36, 0.04
xs = range(len(BINS))
for i, (vals, col, lab, hatch) in enumerate(((a, C1, f"First {len(old)} decided duels (found)", None),
                                             (b, C2, f"Later {len(new)} (predicted in advance)", "///"))):
    pos = [x + (i - 0.5) * (w + gap) for x in xs]
    ax.bar(pos, vals, width=w, color=col, edgecolor="white", linewidth=0.6, hatch=hatch, label=lab, zorder=3)
    for p, v in zip(pos, vals):
        ax.text(p, v + 0.7, f"{v:.0f}", ha="center", va="bottom", fontsize=6.5, color=INK)
ax.set_xticks(list(xs)); ax.set_xticklabels([n for n, _ in BINS], color=INK)
ax.set_xlabel("Answers in a row the loser must copy", color=INK)
ax.set_ylabel("Decided duels (%)", color=INK)
ax.set_ylim(0, 36); ax.set_yticks([0, 10, 20, 30])
ax.tick_params(axis="both", length=2, color=MUTED, labelcolor=INK)
ax.yaxis.grid(True, color="#d9dde2", linewidth=0.5, zorder=0); ax.set_axisbelow(True)
for s in ("top", "right"):
    ax.spines[s].set_visible(False)
ax.legend(frameon=False, fontsize=6.5, loc="upper left", handlelength=1.4, borderaxespad=0.2)
fig.tight_layout(pad=0.4)
out = ROOT / "paper" / "wmac" / "figures" / "fig_copy.pdf"
fig.savefig(out); fig.savefig(out.with_suffix(".png"), dpi=220)
print("wrote", out)
