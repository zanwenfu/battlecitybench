"""Check for T2 (7 Dec 2026; written in a scratch folder, copied here after the fresh-reader check): how many solo games each pair of agents needs, kills a game.
Map as the unit: per map, the mean of the pair's paired differences over its 3 games (variations 6-8); SE = SD of the
35 map means / sqrt(35). Detectable with 80% power, two-sided 5%: 2.80 SE (the rule of review2-checks section 6).
Games a model needed if the observed difference were the true one: 105 x (2.80 SE / |d|)^2. Free; reads one file.

    nice -n 10 python3 -I tools/t2_solo_pairs.py ${BCB_REPO} > outputs/t2_solo_pairs.txt
"""
import itertools
import json
import math
import statistics
import sys
from collections import defaultdict
from pathlib import Path

ROOT = Path(sys.argv[1])
MODELS = ["Opus", "Sol", "Sonnet", "Haiku", "Luna", "GLM", "Jev"]
K = defaultdict(dict)
for line in open(ROOT / "results/2026-11-12-effort/outputs/reasoning_by_condition.jsonl"):
    r = json.loads(line)
    if r["condition"] == "base":
        K[r["model"]][(r["map"], r["variation"])] = r["kills"]
assert all(len(K[p]) == 105 for p in MODELS)
mean = {p: sum(K[p].values()) / 105 for p in MODELS}
print("Kills a game: " + ", ".join(f"{p} {mean[p]:.2f}" for p in MODELS))
rows = []
for a, b in itertools.combinations(MODELS, 2):
    if mean[a] < mean[b]:
        a, b = b, a
    per_map = defaultdict(list)
    for k in K[a]:
        per_map[k[0]].append(K[a][k] - K[b][k])
    mm = [sum(v) / len(v) for v in per_map.values()]
    d = sum(mm) / len(mm)
    se = statistics.stdev(mm) / math.sqrt(len(mm))
    det = 2.80 * se
    need = 105 * (det / abs(d)) ** 2 if d else float("inf")
    rows.append((abs(d), a, b, d, se, det, need))
rows.sort()
print(f"{'pair':16s} {'diff':>6s} {'SE':>5s} {'detectable at 105':>18s} {'games needed if real':>21s}")
for _, a, b, d, se, det, need in rows:
    print(f"{a + '-' + b:16s} {d:+6.2f} {se:5.2f} {det:18.2f} {need:21,.0f}")
