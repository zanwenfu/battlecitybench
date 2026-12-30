"""How big a change in kills a bullet 12 games a model can show (no model, no key): from Table 1's games on the 12 core
maps x variations 6-8, each model's bullets fired and kills per game, and the spread between two variations of the same
map as the noise of a paired difference.

    python power.py REPO_ROOT OUT_CSV      # on the cluster; prints the table, writes one line per game

The smallest change found 80% of the time at the 5% level, by map: (1.96 + 0.84) x SD / sqrt(12), where SD is the spread
of (variation a minus variation b) over the 12 maps, averaged over the three pairs of variations. A game under the rule
ends at its 30th bullet, so its rate rests on fewer bullets and is noisier than this: read the numbers as a floor.
"""
import csv
import json
import math
import re
import statistics
import sys
import tarfile
from pathlib import Path

ROOT = Path(sys.argv[1]) / "results"
LABELS = {"opus-v1.2": "Opus", "sol-v1.2-105": "Sol", "sonnet-v1.2-125": "Sonnet", "luna-v1.2-125": "Luna",
          "haiku-v1.2-125": "Haiku", "glm5-v1.2": "GLM", "jev-v1.2": "Jev"}
CORE = [1, 10, 12, 13, 15, 17, 20, 25, 28, 29, 30, 34]
VARS = (6, 7, 8)
FIRED = re.compile(r"^fired(?: (\d+) times)?$")
manifests = {p.stem: json.loads(p.read_text()) for p in ROOT.glob("*/sweeps/*.json")}
want = {g["log"]: (name, int(g["stage"]), int(g["seed"])) for label, name in LABELS.items() for g in manifests[label]["games"]
        if int(g["stage"]) in CORE and int(g["seed"]) in VARS}
games = {}
for archive in sorted(ROOT.glob("*/logs/*.tar.xz")):
    with tarfile.open(archive) as tar:
        for member in tar:
            if member.name not in want:
                continue
            rows = [json.loads(l) for l in tar.extractfile(member).read().decode().splitlines() if l.strip()]
            shots = sum(int(m.group(1) or 1) for r in rows if r.get("type") == "turn"
                        for part in (r.get("outcome") or "").split("; ") for m in [FIRED.match(part.strip().rstrip("."))] if m)
            games[want[member.name]] = {"shots": shots, "kills": sum(rows[-1]["kills"].values()), "result": rows[-1]["result"]}
with open(sys.argv[2], "w", newline="") as f:
    w = csv.writer(f)
    w.writerow(["player", "map", "variation", "result", "kills", "shots_fired"])
    for (name, m, v), g in sorted(games.items()):
        w.writerow([name, m, v, g["result"], g["kills"], g["shots"]])
print("| Model | Bullets a game, variation 6 | Kills a bullet, variation 6 | Smallest change 12 maps can show: kills a bullet | the same, kills a game |")
print("|---|---|---|---|---|")
for name in LABELS.values():
    g = {(m, v): games[(name, m, v)] for m in CORE for v in VARS}
    rate = {k: x["kills"] / x["shots"] if x["shots"] else 0.0 for k, x in g.items()}
    sd_rate, sd_kills = [], []
    for a, b in ((6, 7), (6, 8), (7, 8)):
        sd_rate.append(statistics.stdev(rate[(m, a)] - rate[(m, b)] for m in CORE))
        sd_kills.append(statistics.stdev(g[(m, a)]["kills"] - g[(m, b)]["kills"] for m in CORE))
    k = (1.96 + 0.84) / math.sqrt(len(CORE))
    six = [g[(m, 6)] for m in CORE]
    print(f"| {name} | {sum(x['shots'] for x in six) / 12:.1f} | {sum(x['kills'] for x in six) / max(1, sum(x['shots'] for x in six)):.3f} | "
          f"{k * statistics.mean(sd_rate):.3f} | {k * statistics.mean(sd_kills):.2f} |")
