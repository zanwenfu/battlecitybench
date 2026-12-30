"""What does delay alone cost in real time, with no model? Free: scripted players, no API call.

The never-moving tank and the careful hint follower (results/2026-11-04-baselines/tools/play_baselines.py; each reads only the text a model
reads) play Table 6's games (every map x variation 6) through the harness's own real-time runner, with each answer held back a fixed time.
Usage: delay_curve.py CODE_PYTHON_DIR BASELINES_TOOL RUNS_DIR OUT_JSONL POLICY DELAY_S [WORKERS] [STAGES] [VARIATION]"""
import dataclasses
import importlib.util
import json
import sys
import time
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path


def load_baselines(path):
    spec = importlib.util.spec_from_file_location("play_baselines", path)
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


class Delayed:
    provider = "none"

    def __init__(self, tool, name, delay):
        self.model = f"{name}-delay{delay:g}"
        self.policy = load_baselines(tool).make_policy(name)
        self.delay = delay

    def decide(self, system, user):
        started = time.monotonic()
        answer = self.policy(user)
        time.sleep(max(0.0, self.delay - (time.monotonic() - started)))
        return dataclasses.replace(answer, latency_s=round(time.monotonic() - started, 3))


def play(args):
    code, tool, runs, name, delay, stage, seed, log = args
    sys.path.insert(0, code)
    from battle_city_bench.llm.realtime import run_realtime_episode
    s = run_realtime_episode(Delayed(tool, name, delay), stage=str(stage), seed=seed, decision_ticks=30, speed=1.0, while_thinking="hold",
                             max_seconds=180, assist=True, log_path=Path(runs) / log, log_prompts=False, progress_every=0)
    return {"stage": stage, "seed": seed, "policy": name, "delay_s": delay, "result": s["result"], "kills": sum(s["kills"].values()),
            "score": s["score"], "lives_lost": s["deaths"], "game_seconds": s["game_seconds"], "answers": s["turns"],
            "mean_latency_s": s["mean_latency_s"], "invalid": s["invalid_replies"], "log": log}


if __name__ == "__main__":
    code, tool, runs, out, name, delay = sys.argv[1], sys.argv[2], Path(sys.argv[3]), Path(sys.argv[4]), sys.argv[5], float(sys.argv[6])
    workers = int(sys.argv[7]) if len(sys.argv) > 7 else 35
    lo, _, hi = (sys.argv[8] if len(sys.argv) > 8 else "1-35").partition("-")
    seed = int(sys.argv[9]) if len(sys.argv) > 9 else 6
    runs.mkdir(parents=True, exist_ok=True)
    jobs = [(code, tool, str(runs), name, delay, m, seed, f"delay-{name}-{delay:g}s_realtime_stage{m}_seed{seed}.jsonl") for m in range(int(lo), int(hi or lo) + 1)]
    with ProcessPoolExecutor(max_workers=workers) as pool:
        rows = list(pool.map(play, jobs))
    with open(out, "a") as f:
        for r in rows:
            f.write(json.dumps(r) + "\n")
    n = len(rows)
    print(f"{name} delay {delay:g} s: {n} games, wins {sum(r['result'] == 'won' for r in rows)}, eagle lost {sum(r['result'] == 'eagle' for r in rows)}, "
          f"kills a game {sum(r['kills'] for r in rows) / n:.2f}, lives lost {sum(r['lives_lost'] for r in rows) / n:.2f}, "
          f"answers a game {sum(r['answers'] for r in rows) / n:.0f}, s an answer {sum(r['mean_latency_s'] or 0 for r in rows) / n:.2f}", flush=True)
