"""Race samples side by side (same 12 games): per model, points, still turns with and without power-ups on the map,
firing on FIRING drives, and how often it drove toward the waiting spot when one was given."""
import glob, json, re, statistics, sys
from collections import defaultdict
DRIVE = re.compile(r"drive (up|down|left|right) ([0-9.]+) cells( FIRING)?")
for label in sys.argv[1:]:
    stats = defaultdict(lambda: defaultdict(int))
    for path in sorted(glob.glob(f"runs/*_{label}_*.jsonl")):
        recs = [json.loads(l) for l in open(path)]
        summ = recs[-1]
        p1, p2 = path.split(f"_{label}_")[1].split("_stage")[0].split("_vs_")
        for slot, (name, part) in enumerate(((p1, lambda t: t), (p2, lambda t: t["p2"]))):
            s = stats[name]
            s["games"] += 1
            s["points"] += summ["collected"][slot]
            s["won"] += summ["result"] == f"p{slot + 1}"
            s["drawn"] += summ["result"] == "draw"
            for t in (r for r in recs if r["type"] == "turn"):
                pr, d = part(t)["prompt"], part(t)["decision"]
                ups = sum(l.startswith("  power-up at") for l in pr.splitlines())
                s["turns"] += 1
                if d.get("move") == "stop":
                    s["still with power-ups" if ups else "still with none"] += 1
                m = re.search(r"To take it: (drive .*)", pr)
                for line in pr.splitlines():
                    if "To take it:" in line or "To get there:" in line:
                        r = DRIVE.search(line)
                        if r and r.group(3) and d.get("move") == r.group(1):
                            s["FIRING drive taken"] += 1
                            s["with fire on"] += bool(d.get("fire"))
                        break
                w = next((l for l in pr.splitlines() if "Where to wait for the next pair" in l), None)
                if w:
                    s["waiting given"] += 1
                    r = DRIVE.search(w.split("To get there:")[1])
                    s["drove toward it"] += bool(r and d.get("move") == r.group(1))
    print(f"== {label}")
    for name, s in stats.items():
        n = s["turns"]
        print(f"  {name:5}: {s['won']} won {s['drawn']} drawn of {s['games']}; {s['points']} points ({s['points'] / s['games']:.1f} a game); "
              f"still {100 * s['still with power-ups'] / n:.0f}% of turns with power-ups on the map, {100 * s['still with none'] / n:.0f}% with none; "
              f"fire on FIRING drives {s['with fire on']}/{s['FIRING drive taken']}; waiting spot given {s['waiting given']}, drove toward it {s['drove toward it']}")
