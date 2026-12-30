"""Duels: when a model drives to an eagle spot one straight drive away (its answer's drive and cells match a spot its
prompt listed), was it the spot whose shot hits the eagle soonest? Each game is replayed with the engine's hit times
(versus-4's numbers), so prompts with and without them are judged the same way. Also: the hit-time cost of the choice.
Run from python/: PYTHONPATH=. python spot_choice.py LABEL..."""
import glob, json, re, sys
from collections import Counter, defaultdict
from battle_city_bench import BattleCityEnv

LINE = re.compile(r"The opponent's eagle: drive (up|down|left|right) ([0-9.]+) cells to (row|col) ([0-9.]+), then face (\w+)")
stats = defaultdict(Counter)
ONLY = re.compile(sys.argv[1][len("--only="):]) if sys.argv[1].startswith("--only=") else None
for label in [a for a in sys.argv[1:] if not a.startswith("--")]:
    for path in sorted(glob.glob(f"../runs/*_{label}_*_vs_*.jsonl")):
        if ONLY is not None and not ONLY.search(path):
            continue
        recs = [json.loads(l) for l in open(path)]
        cfg = recs[0]
        turns = [r for r in recs if r["type"] == "turn"]
        p1, p2 = path.split(f"_{label}_")[1].split("_stage")[0].split("_vs_")
        with BattleCityEnv() as env:
            obs, _ = env.reset(stage=cfg["stage"], seed=cfg["seed"], players=cfg["players"], ticks_per_step=cfg["decision_ticks"],
                               max_ticks=int(cfg["max_seconds"] * 60), text=False, versus=True, base_routes=True, hit_times=True, mirrored=bool(cfg.get("mirrored", False)))
            for t in turns:
                for slot, (name, part) in enumerate(((p1, t), (p2, t.get("p2") or {}))):
                    d = part.get("decision") or {}
                    view = obs["views"][slot]
                    me = next((x for x in view["tanks"] if x.get("player") == 0), None)
                    if me is None or not me.get("baseShots"):
                        continue
                    spots = me["baseShots"]
                    best = min(s["ticks"] + s["shootTicks"] for s in spots)
                    for m in LINE.finditer(part.get("prompt", "")):
                        drive, cells, axis, at, face = m.group(1), float(m.group(2)), m.group(3), float(m.group(4)), m.group(5)
                        if d.get("move") != drive or d.get("cells") is None or abs(d["cells"] - cells) > 0.6:
                            continue
                        spot = next((s for s in spots if s["face"] == face and abs((s["y"] if axis == "row" else s["x"]) / 8 - at) < 0.3
                                     and s["drive"] == drive), None)
                        s = stats[(label, name)]
                        s["drives to a listed spot"] += 1
                        if spot is None:
                            s["to a spot slower to hit than one listed now (not in the hit-time list)"] += 1
                            continue
                        late = spot["ticks"] + spot["shootTicks"] - best
                        s["to the soonest hit"] += late <= 0
                        s["to a slower one"] += late > 0
                        s["turns lost"] += late / cfg["decision_ticks"]
                        break
                obs, *_ = env.step(t["actions"])
for (label, name), s in sorted(stats.items()):
    print(f"{label:12} {name:6} " + ", ".join(f"{k} {v:.1f}" if isinstance(v, float) else f"{k} {v}" for k, v in s.items()))
