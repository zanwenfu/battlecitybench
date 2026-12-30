"""The side-bias test's outcomes: a scripted tank plays itself (same policy, same random stream on both sides) under
the engine's rules and under the mirrored versus rules; any side win comes from the rules."""
import collections, json, sys
from pathlib import Path
runs = Path(sys.argv[1] if len(sys.argv) > 1 else "${BCB_WORK}/repo/runs")
for pol in ["hint", "noisy", "wild"]:
    for rules in ["engine", "mirrored"]:
        lab = f"sb-{rules}-{pol}"
        games = json.loads((runs / "sweeps" / f"{lab}.json").read_text())["games"]
        c, maps = collections.Counter(), set()
        for g in games:
            s = [json.loads(l) for l in open(runs / g["log"])][-1]
            c[s["result"]] += 1
            if s["result"] in ("p1", "p2"):
                maps.add(g["stage"])
        print(f"{lab:18} {len(games):3} games: P1 won {c['p1']:3}, P2 won {c['p2']:3}, draw {c['draw']:3}, "
              f"timeout {c['timeout']:3}; maps with a side win: {len(maps)}")
