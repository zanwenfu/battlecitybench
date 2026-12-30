"""Replay every finished game of the given sweep labels and count logs that do not reproduce exactly."""
import json, sys
from pathlib import Path
from battle_city_bench.llm.replay import verify_log
runs = Path("${BCB_WORK}/repo/runs")
bad = 0
for label in sys.argv[1:]:
    for g in json.loads((runs / "sweeps" / f"{label}.json").read_text())["games"]:
        problems = verify_log(runs / g["log"]) if (runs / g["log"]).exists() else ["no log"]
        if problems:
            bad += 1
            print("REPLAY MISMATCH", g["log"], problems[:2])
print(f"replay check: {bad} logs did not reproduce")
