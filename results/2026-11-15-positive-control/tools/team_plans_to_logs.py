"""Plays the two-tank search teams' answers through the normal harness and checks them (plan:
research_notes/positive_control_plan_2026-11-15.md). The same run_episode as every other team game (two agents, turn mode,
30 frames an answer, 180 s, assist on, turn texts logged), so the game that counts is an ordinary log with the normal
replay check, and any difference from what the search's own game gave shows. No model and no key.

Usage: team_plans_to_logs.py CODE_PYTHON_DIR RUNS_DIR PLANS.jsonl OUT.jsonl [WORKERS]
"""
import importlib.util
import json
import sys
import traceback
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path

SOLO = Path(__file__).resolve().parents[2] / "2026-11-06-search-players/tools/plans_to_logs.py"


def planned_class():
    """The solo search's answer player (its answers become the harness's decisions)."""
    spec = importlib.util.spec_from_file_location("plans_to_logs", SOLO)
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod.Planned


def play(job):
    code, runs, plan = job
    sys.path.insert(0, code)
    from battle_city_bench.llm.replay import verify_log
    from battle_city_bench.llm.run import run_episode
    Planned = planned_class()
    label = plan["player"]
    log = Path(runs) / f"{label}_none_turn_stage{plan['stage']}_seed{plan['seed']}.jsonl"
    want = [plan["result"], plan["kills"], plan["lives_lost"], plan["turns"]]
    row = {"stage": plan["stage"], "seed": plan["seed"], "arm": plan["arm"], "log": log.name, "predicted": want,
           "joint_differs": plan.get("joint_differs"), "search_seconds": plan["wall_s"]}
    try:
        s = run_episode(Planned(label, plan["answers"][0]), p2=Planned(label, plan["answers"][1]), stage=str(plan["stage"]),
                        seed=plan["seed"], decision_ticks=30, max_seconds=180, assist=True, log_path=log, log_prompts=True,
                        progress_every=0)
    except Exception:  # an answer list too short means the harness's game ran longer than the search's
        return {**row, "as_predicted": False, "error": traceback.format_exc(limit=3)}
    kills = [sum(s["kills"].values()), sum(s["p2"]["kills"].values())]
    deaths = [s["deaths"], s["p2"]["deaths"]]
    got = [s["result"], kills, deaths, s["turns"]]
    return {**row, "result": s["result"], "kills": kills, "lives_lost": deaths, "game_seconds": s["game_seconds"],
            "turns": s["turns"], "as_predicted": got == want, "problems": len(verify_log(log))}


if __name__ == "__main__":
    code, runs, plans, out = sys.argv[1:5]
    workers = int(sys.argv[5]) if len(sys.argv) > 5 else 4
    Path(runs).mkdir(parents=True, exist_ok=True)
    jobs = [(code, runs, json.loads(line)) for line in open(plans) if line.strip()]
    with ProcessPoolExecutor(max_workers=workers) as pool:
        rows = list(pool.map(play, jobs))
    with open(out, "w") as f:
        for r in rows:
            f.write(json.dumps(r) + "\n")
    for arm in sorted({r["arm"] for r in rows}):
        rs = [r for r in rows if r["arm"] == arm]
        print(f"{arm}: {len(rs)} games; as predicted {sum(r['as_predicted'] for r in rs)}; replay problems "
              f"{sum(r.get('problems', 0) for r in rs)}; errors {sum('error' in r for r in rs)}; won "
              f"{sum(r.get('result') == 'won' for r in rs)}; team kills a game "
              f"{sum(sum(r.get('kills') or [0, 0]) for r in rs) / len(rs):.2f}", flush=True)
