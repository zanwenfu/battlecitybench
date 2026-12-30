"""The heeding script team of results/2026-11-14-team-fixes/tools/team_pairs.py on other variations (plan:
research_notes/haiku_team_power_plan_2026-11-15.md). The same Script class and the same run_episode call; only the
variation (the game's seed) is passed in instead of fixed at 6. No model.

Usage: heed_pairs.py CODE_PYTHON_DIR RUNS_DIR OUT_JSONL VARIATIONS WORKERS      (VARIATIONS like 7,8; maps 1-35)
Writes team-script_none_turn_stage<m>_seed<v>.jsonl in RUNS_DIR and one row a game in OUT_JSONL.
"""
import importlib.util
import json
import sys
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path

TOOLS = Path(__file__).resolve().parents[2] / "2026-11-14-team-fixes/tools/team_pairs.py"
_spec = importlib.util.spec_from_file_location("team_pairs", TOOLS)
TP = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(TP)


def play(args):
    code, runs, stage, seed, log = args
    sys.path.insert(0, code)
    from battle_city_bench.llm.run import run_episode
    s = run_episode(TP.Script("heed", 0), p2=TP.Script("heed", 1), stage=str(stage), seed=seed, decision_ticks=30,
                    max_seconds=180, assist=True, log_path=Path(runs) / log, log_prompts=True, progress_every=0)
    k2 = sum((s.get("p2") or {}).get("kills", {}).values())
    return {"stage": stage, "seed": seed, "team": "heed", "result": s["result"], "kills_p1": sum(s["kills"].values()),
            "kills_p2": k2, "game_seconds": s.get("game_seconds"), "log": log}


if __name__ == "__main__":
    code, runs, out, variations, workers = sys.argv[1], Path(sys.argv[2]), Path(sys.argv[3]), sys.argv[4], int(sys.argv[5])
    sys.path.insert(0, code)
    runs.mkdir(parents=True, exist_ok=True)
    out.parent.mkdir(parents=True, exist_ok=True)
    jobs = [(code, str(runs), m, int(v), f"team-script_none_turn_stage{m}_seed{v}.jsonl")
            for v in variations.split(",") for m in range(1, 36)]
    with ProcessPoolExecutor(max_workers=workers) as pool:
        rows = list(pool.map(play, jobs))
    with open(out, "w") as f:
        for r in rows:
            f.write(json.dumps(r) + "\n")
    for v in variations.split(","):
        rs = [r for r in rows if r["seed"] == int(v)]
        print(f"heed, variation {v}: {len(rs)} games; {sum(r['result'] == 'won' for r in rs)} won; team kills a game "
              f"{sum(r['kills_p1'] + r['kills_p2'] for r in rs) / len(rs):.2f}", flush=True)
