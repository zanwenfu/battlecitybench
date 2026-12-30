"""A3b: the heeding-script team (HEED) on chosen maps and variations, with November's own game function: play() of
results/2026-11-15-haiku-team-power/tools/heed_pairs.py (Script("heed") of 2026-11-14-team-fixes, the same run_episode
call: two tanks, turn mode, 30 frames an answer, 180 s, hints on, turn texts logged). The only change from heed_pairs.py's
own main is that the maps are an argument too. No model.

Usage: heed_games.py CODE_ROOT RUNS_DIR OUT_JSONL MAPS VARIATIONS WORKERS
  CODE_ROOT is the code folder (it holds python/ and results/); MAPS like 1-35 or 3,7; VARIATIONS like 17 or 18,19.
Writes team-script_none_turn_stage<m>_seed<v>.jsonl in RUNS_DIR and one row a game (with "arm": "HEED") in OUT_JSONL.
"""
import importlib.util
import json
import sys
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path

_HP = None


def numbers(text):
    out = []
    for part in text.split(","):
        a, _, b = part.partition("-")
        out += list(range(int(a), int(b) + 1)) if b else [int(a)]
    return out


def run_one(job):
    """One game, in a worker process: November's heed_pairs.play, loaded from the code folder."""
    global _HP
    root, runs, stage, seed = job
    if _HP is None:
        spec = importlib.util.spec_from_file_location("heed_pairs", Path(root) / "results/2026-11-15-haiku-team-power/tools/heed_pairs.py")
        _HP = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(_HP)
    row = _HP.play((str(Path(root) / "python"), runs, stage, seed, f"team-script_none_turn_stage{stage}_seed{seed}.jsonl"))
    return {"arm": "HEED", **row}


if __name__ == "__main__":
    root, runs, out, maps, variations, workers = sys.argv[1], sys.argv[2], Path(sys.argv[3]), sys.argv[4], sys.argv[5], int(sys.argv[6])
    Path(runs).mkdir(parents=True, exist_ok=True)
    out.parent.mkdir(parents=True, exist_ok=True)
    jobs = [(root, runs, m, v) for v in numbers(variations) for m in numbers(maps)]
    with ProcessPoolExecutor(max_workers=workers) as pool:
        rows = list(pool.map(run_one, jobs))
    with open(out, "w", encoding="utf-8") as f:
        for r in rows:
            f.write(json.dumps(r) + "\n")
    print(f"HEED: {len(rows)} games on maps {maps}, variations {variations}", flush=True)
