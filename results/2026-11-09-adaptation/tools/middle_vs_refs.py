"""The four weaker LLMs against the tank that never moves and the scripted player, paired by map (free; exploratory,
asked by the third round-2 outside review of 10 Nov 2026: "about as many kills as a tank that never moves" had no
paired test).

    nice -n 10 python3 results/2026-11-09-adaptation/tools/middle_vs_refs.py      # from the repo root; a few seconds

For each model and reference player: the model's kills minus the reference player's on each map (mean of the three
variations), a 95% CI resampling the 35 maps (10,000 draws, seed 0), and a sign-flip test over maps (100,000 random
flips, seed 1) with Holm's correction over the four models. Writes outputs/middle_vs_refs.txt beside tools/.
"""
import csv
import random
from collections import defaultdict
from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
OUT = Path(__file__).resolve().parents[1] / "outputs"
MODELS = {"Claude Sonnet 5.5": "Sonnet", "Claude Haiku 5.5": "Haiku", "gpt-6-luna": "Luna", "GLM 5 (open weights)": "GLM"}
REFS = {"Turret (baseline)": "the tank that never moves", "Hint follower, careful (baseline)": "the scripted player"}
kills = defaultdict(dict)
for r in csv.DictReader(open(ROOT / "results/paper/per_game.csv")):
    if r["table"] == "common105":
        kills[r["player"]][(int(r["map"]), int(r["variation"]))] = int(r["kills"])
lines = []
for ref, label in REFS.items():
    res = {}
    for model in MODELS:
        d = [sum(kills[model][(m, v)] - kills[ref][(m, v)] for v in (6, 7, 8)) / 3 for m in range(1, 36)]
        rng = random.Random(1)
        hits = sum(abs(sum(rng.choice((1, -1)) * x for x in d)) >= abs(sum(d)) - 1e-12 for _ in range(100_000))
        rng = random.Random(0)
        boots = sorted(sum(d[rng.randrange(35)] for _ in range(35)) / 35 for _ in range(10_000))
        res[model] = (sum(d) / 35, boots[250], boots[9749], (hits + 1) / 100_001)
    lines.append(f"Against {label} (kills a game, model minus reference; 95% CI over maps; sign-flip p; Holm over four):")
    running = 0.0
    for i, model in enumerate(sorted(res, key=lambda x: res[x][3])):
        running = max(running, min(1.0, (4 - i) * res[model][3]))
        d, lo, hi, p = res[model]
        lines.append(f"  {MODELS[model]:7} {d:+.2f} ({lo:+.2f} to {hi:+.2f})  p = {p:.4f}  Holm p = {running:.4f}")
    lines.append("")
OUT.mkdir(exist_ok=True)
(OUT / "middle_vs_refs.txt").write_text("\n".join(lines))
print("\n".join(lines))


# --- Agreement with the hints and the score, with the difficulty of each game taken out (asked by the same review:
# a dangerous game gives more hint turns and fewer kills). For each game, both the share of hint turns that agree and the
# kills are taken as deviations from the mean of the six LLMs on the same map and variation; the rank correlation of the
# two deviations is then computed within each model, over its 105 games.
def spearman(xs, ys):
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
    rx, ry = ranks(xs), ranks(ys)
    mx, my = sum(rx) / len(rx), sum(ry) / len(ry)
    num = sum((a - mx) * (b - my) for a, b in zip(rx, ry))
    return num / (sum((a - mx) ** 2 for a in rx) * sum((b - my) ** 2 for b in ry)) ** 0.5


agree = {}
for r in csv.DictReader(open(ROOT / "results/2026-11-09-adaptation/outputs/hint_agreement.csv")):
    if int(r["hint_turns"]) > 0:
        agree[(r["player"], int(r["map"]), int(r["variation"]))] = (int(r["agree"]) / int(r["hint_turns"]), int(r["kills"]))
LLM6 = ["Opus", "Sol", "Sonnet", "Haiku", "Luna", "GLM"]
games_of = defaultdict(list)
for (p, m, v), x in agree.items():
    games_of[(m, v)].append((p, x))
mean = {k: (sum(x[0] for p, x in g if p in LLM6) / sum(p in LLM6 for p, _ in g),
            sum(x[1] for p, x in g if p in LLM6) / sum(p in LLM6 for p, _ in g)) for k, g in games_of.items()}
out = ["Agreement with the scripted player and kills within each model, rank correlation over its games:",
       "  raw, and with each game's difficulty taken out (deviations from the six LLMs' mean on the same map and variation)"]
for p in LLM6 + ["Jev"]:
    ks = [k for k in agree if k[0] == p]
    raw = spearman([agree[k][0] for k in ks], [agree[k][1] for k in ks])
    adj = spearman([agree[k][0] - mean[k[1:]][0] for k in ks], [agree[k][1] - mean[k[1:]][1] for k in ks])
    out.append(f"  {p:7} {len(ks):4} games  raw {raw:+.2f}  difficulty taken out {adj:+.2f}")
(OUT / "middle_vs_refs.txt").write_text("\n".join(lines + out) + "\n")
print("\n".join(out))
