"""versus-3 duels: per model, on turns whose prompt gives a route to the opponent's eagle ("by a longer way") or a
straight drive to a firing spot, how often the move takes that route's first drive, and how often fire is on."""
import glob, json, re, sys
from collections import defaultdict, Counter
DRIVE = re.compile(r"drive (up|down|left|right)")
stats = defaultdict(Counter)
for label in sys.argv[1:]:
    for path in sorted(glob.glob(f"runs/*_{label}_*_vs_*.jsonl")):
        recs = [json.loads(l) for l in open(path)]
        p1, p2 = path.split(f"_{label}_")[1].split("_stage")[0].split("_vs_")
        for t in (r for r in recs if r["type"] == "turn"):
            for name, part in ((p1, t), (p2, t.get("p2") or {})):
                pr, d = part.get("prompt", ""), part.get("decision", {})
                s = stats[name]
                s["turns"] += 1
                line = next((l for l in pr.splitlines() if "The opponent's eagle, by a longer way:" in l), None)
                if line:
                    s["route given"] += 1
                    m = DRIVE.search(line.split(":", 1)[1])
                    s["took its first drive"] += bool(m and d.get("move") == m.group(1))
                s["fire on"] += bool(d.get("fire"))
                s["stood still"] += d.get("move") == "stop"
for name, s in sorted(stats.items()):
    print(f"{name:5}: {s['turns']} turns; route given {s['route given']}, took its first drive {s['took its first drive']} "
          f"({100 * s['took its first drive'] / max(1, s['route given']):.0f}%); fire on {100 * s['fire on'] / s['turns']:.0f}%; "
          f"stood still {100 * s['stood still'] / s['turns']:.0f}%")
