"""Build the 32-game Sonnet high-effort set: the first sweep's games, with each game the $40 cap stopped
replaced by its replay from the redo sweeps. The original manifests are left as they are."""
import json, sys
from pathlib import Path

runs = Path(sys.argv[1])
sweeps = runs / "sweeps"
first = json.loads((sweeps / "confirm-v1.2-sonnet-high.json").read_text())
redo = {}
for label in ("confirm-v1.2-sonnet-high-redo-a", "confirm-v1.2-sonnet-high-redo-b"):
    m = json.loads((sweeps / f"{label}.json").read_text())
    assert m["commit"] == first["commit"] and m["settings"]["model"] == first["settings"]["model"] \
        and m["settings"]["effort"] == first["settings"]["effort"], label
    for g in m["games"]:
        redo[(g["stage"], g["seed"])] = (label, g)


def result(log):
    recs = [json.loads(l) for l in (runs / log).read_text().splitlines() if l.strip()]
    return next((r for r in recs if r["type"] == "summary"), {}).get("result")


games, replaced = [], []
for g in first["games"]:
    key = (g["stage"], g["seed"])
    if result(g["log"]) == "stopped":
        label, new = redo[key]
        replaced.append({"stage": g["stage"], "seed": g["seed"], "stopped_log": g["log"], "replay_log": new["log"],
                         "replay_sweep": label, "replay_result": result(new["log"])})
        games.append(new)
    else:
        games.append(g)
assert len(games) == 32 and len({(g["stage"], g["seed"]) for g in games}) == 32
assert len(replaced) == len(redo) == 4, (len(replaced), len(redo))
final = {**first, "label": "confirm-v1.2-sonnet-high-final", "games": games,
         "settings": {**first["settings"], "max_cost": None},
         "note": "Built by final_manifest.py: the sweep confirm-v1.2-sonnet-high, with the 4 games its $40 cap "
                 "stopped replaced by full replays (same code, model and effort) from the redo sweeps. The stopped "
                 "logs are kept as they were.",
         "replaced": replaced}
(sweeps / "confirm-v1.2-sonnet-high-final.json").write_text(json.dumps(final, indent=1))
for r in replaced:
    print(f"map {r['stage']} variation {r['seed']}: stopped game replaced by a replay ({r['replay_result']})")
