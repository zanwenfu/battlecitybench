"""For mirrored-rules games a side won: the first turn where the two players' prompts (their views) differ."""
import json, sys
from pathlib import Path
runs = Path("${BCB_WORK}/repo/runs")
for lab in ["sb-mirrored-hint", "sb-mirrored-noisy", "sb-mirrored-wild"]:
    for g in json.loads((runs / "sweeps" / f"{lab}.json").read_text())["games"]:
        recs = [json.loads(l) for l in open(runs / g["log"])]
        s = recs[-1]
        if s["result"] not in ("p1", "p2"):
            continue
        turns = [r for r in recs if r["type"] == "turn"]
        split = next((t for t in turns if t["prompt"] != t["p2"]["prompt"]), None)
        print(f"== {lab} map {g['stage']} seed {g['seed']}: {s['result']} won at {s['game_seconds']} s, {len(turns)} turns")
        if split is None:
            print("   prompts never differ; last actions", turns[-1]["action"], turns[-1]["p2"]["action"])
            continue
        a, b = split["prompt"].splitlines(), split["p2"]["prompt"].splitlines()
        print(f"   first different prompt at turn {split['turn']} (tick {split['tick']})")
        for x, y in zip(a, b):
            if x != y:
                print("   P1:", x[:220]); print("   P2:", y[:220]); break
        prev = turns[turns.index(split) - 1] if turns.index(split) else None
        if prev:
            print("   actions the turn before:", prev["action"], "|", prev["p2"]["action"], "| outcomes:", prev["outcome"], "|", prev["p2"]["outcome"])
