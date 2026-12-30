"""Bullets fired a game in the normal game (Table 1's 105 games: every map x variations 6-8), per player, from the
archived logs' turn outcomes ("fired" / "fired N times"); and the same for the free script games of the ammo grid.
Usage: shots.py REPO_ROOT AMMO_RUNS_DIR"""
import glob
import json
import re
import statistics
import sys
import tarfile
from pathlib import Path

ROOT = Path(sys.argv[1]) / "results"
RUNS = Path(sys.argv[2])
LABELS = {"opus-v1.2": "Opus", "sol-v1.2-105": "Sol", "sonnet-v1.2-125": "Sonnet", "luna-v1.2-125": "Luna",
          "haiku-v1.2-125": "Haiku", "glm5-v1.2": "GLM", "jev-v1.2": "Jev", "baseline-turret": "turret (Table 1)",
          "baseline-hint-safe": "hint-safe (Table 1)"}
CKEYS = {(m, v) for m in range(1, 36) for v in (6, 7, 8)}
manifests = {p.stem: json.loads(p.read_text()) for p in ROOT.glob("*/sweeps/*.json")}
want = {}
for label, name in LABELS.items():
    for g in manifests[label]["games"]:
        if (int(g["stage"]), int(g["seed"])) in CKEYS:
            want[g["log"]] = name
FIRED = re.compile(r"^fired(?: (\d+) times)?$")


def shots(rows):
    n = 0
    for r in rows:
        if r.get("type") != "turn":
            continue
        for part in (r.get("outcome") or "").split("; "):
            m = FIRED.match(part.strip().rstrip("."))
            if m:
                n += int(m.group(1) or 1)
    return n


per = {}
for archive in sorted(ROOT.glob("*/logs/*.tar.xz")):
    with tarfile.open(archive) as tar:
        for member in tar:
            if member.name not in want:
                continue
            rows = [json.loads(l) for l in tar.extractfile(member).read().decode().splitlines() if l.strip()]
            s = rows[-1]
            per.setdefault(want[member.name], []).append((shots(rows), sum(s["kills"].values()), s["result"], s["game_seconds"]))
for path in sorted(glob.glob(str(RUNS / "ammo-*-free_*.jsonl"))):
    rows = [json.loads(l) for l in open(path) if l.strip()]
    s = rows[-1]
    per.setdefault(s["model"] + " (variations 1-3)", []).append((shots(rows), sum(s["kills"].values()), s["result"], s["game_seconds"]))
print("| Player | Games | Bullets fired a game (median; 10th-90th) | Kills a game | Kills per bullet | Games firing <= 20 / 30 / 45 / 60 |")
print("|---|---|---|---|---|---|")
for name, g in sorted(per.items(), key=lambda kv: -statistics.mean(x[0] for x in kv[1])):
    f = sorted(x[0] for x in g)
    q = lambda p: f[min(len(f) - 1, int(p * len(f)))]
    k = sum(x[1] for x in g)
    print(f"| {name} | {len(g)} | {statistics.mean(f):.1f} ({statistics.median(f):g}; {q(0.1)}-{q(0.9)}) | {k / len(g):.2f} | "
          f"{k / max(1, sum(f)):.3f} | {' / '.join(str(sum(x <= n for x in f)) for n in (20, 30, 45, 60))} |")
