"""A team of two careful hint-following scripts on the team games' 35 maps (variation 6): the reference pair for
"two players that cannot coordinate" (free; no model; plan: research_notes/group_additions_plan_2026-11-14.md, B).

The careful script ("hint-safe", results/2026-11-04-baselines/tools/play_baselines.py) is used unchanged. Its text
reader looks for "YOU (P1)"; for the second seat the text's "YOU (P2)" is read as "YOU (P1)", nothing else changes.
Played through the harness's own run_episode (team mode, turn mode, 30 frames an answer, 180 s), turn texts logged.

Usage: team_script_games.py CODE_PYTHON_DIR RUNS_DIR OUT_JSONL [WORKERS]
"""
import importlib.util
import json
import sys
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path

BASE = Path(__file__).resolve().parents[2] / "2026-11-04-baselines/tools/play_baselines.py"


class Scripted:
    provider = "none"

    def __init__(self):
        spec = importlib.util.spec_from_file_location("play_baselines", BASE)
        mod = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(mod)
        self.policy = mod.make_policy("hint-safe")
        self.model = "careful-script"

    def decide(self, system, user):
        return self.policy(user.replace("YOU (P2):", "YOU (P1):"))


def play(args):
    code, runs, stage, log = args
    sys.path.insert(0, code)
    from battle_city_bench.llm.run import run_episode
    s = run_episode(Scripted(), p2=Scripted(), stage=str(stage), seed=6, decision_ticks=30, max_seconds=180, assist=True,
                    log_path=Path(runs) / log, log_prompts=True, progress_every=0)
    return {"stage": stage, "seed": 6, "result": s["result"], "kills": s["kills"], "deaths": s["deaths"], "log": log}


if __name__ == "__main__":
    code, runs, out = sys.argv[1], Path(sys.argv[2]), Path(sys.argv[3])
    workers = int(sys.argv[4]) if len(sys.argv) > 4 else 4
    sys.path.insert(0, code)
    runs.mkdir(parents=True, exist_ok=True)
    out.parent.mkdir(parents=True, exist_ok=True)
    jobs = [(code, str(runs), m, f"team-script_none_turn_stage{m}_seed6.jsonl") for m in range(1, 36)]
    with ProcessPoolExecutor(max_workers=workers) as pool:
        rows = list(pool.map(play, jobs))
    with open(out, "w") as f:
        for r in rows:
            f.write(json.dumps(r, default=str) + "\n")
    print(len(rows), "games;", sum(r["result"] == "won" for r in rows), "won", flush=True)
