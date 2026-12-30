"""Plays the search players' answers through the normal harness and checks them: the same run_episode as every other game, an ordinary log, the normal replay check. So the game that
counts is the engine's, and any error in the search's copies shows up as a difference from what the search predicted. No model and no key.

Real-time plans (settings delay > 0) can't go through the wall-clock runner, whose timing varies by a frame or two: they run on a game clock, with the runner's order of events (answer applied at frame
t+D, one frame, the next question) and its log format, so the normal real-time replay check reads them.

Usage: plans_to_logs.py CODE_PYTHON_DIR RUNS_DIR PLANS.jsonl OUT.jsonl LABEL [WORKERS]
"""
import json, sys
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path

CELL = 8


class Planned:
    provider = "none"

    def __init__(self, model, answers):
        self.model, self.answers, self.turn = model, answers, 0

    def decide(self, system, user):
        from battle_city_bench.llm.claude import Decision
        a = self.answers[self.turn]
        self.turn += 1
        if a["move"] == "stop":
            return Decision(f"face_{a['face']}" if "face" in a else "stop", a["fire"], "Search.")
        cells = a["distance"] / CELL if "distance" in a else None
        return Decision(a["move"], a["fire"], "Search.", cells=cells, then_face=a.get("face"))


def play_delayed(code, runs, label, plan):
    from battle_city_bench.env import BattleCityEnv
    from battle_city_bench.llm.seats import state_of
    from battle_city_bench.llm.replay import verify_log
    stage, seed, delay = str(plan["stage"]), plan["seed"], plan["settings"]["delay"]
    delays = plan.get("delays") or [delay] * (len(plan["answers"]) + 1)  # a fixed delay, or a model's own delays answer by answer
    log = Path(runs) / f"search-{label}_none-{label}_realtime_stage{stage}_seed{seed}.jsonl"
    kills, deaths, result, turn = 0, 0, None, 0
    with open(log, "w") as f, BattleCityEnv() as env:
        write = lambda r: f.write(json.dumps(r) + "\n")
        write({"type": "config", "mode": "realtime", "provider": "none", "model": label, "stage": stage, "seed": seed, "players": ["agent"], "decision_ticks": 30, "speed": 1.0, "while_thinking": "hold",
               "max_seconds": 180, "assist": True, "delay_frames": delay, "clock": "game"})
        obs, _ = env.reset(stage=stage, seed=seed, players=["agent"], ticks_per_step=1, max_ticks=180 * 60, text=False)

        def advance(action, ticks):
            nonlocal obs, kills, deaths, result
            obs, _, terminated, truncated, info = env.step([action], ticks=ticks)
            kills += sum(info["events"][0]["kills"].values())
            deaths += info["events"][0]["deaths"]
            if terminated or truncated:
                result = info["result"]
        for a, delay in zip(plan["answers"], delays):
            advance(None, delay)
            if result is not None:
                break
            turn += 1
            write({"type": "turn", "player": 0, "turn": turn, "asked_tick": obs["tick"] - delay, "tick": obs["tick"], "decision": {"plan": "Search.", "latency_s": delay / 60}, "action": a, "at": state_of(obs)})
            write({"type": "input", "tick": obs["tick"], "player": 0, "action": a, "source": "model", "turn": turn})
            advance(a, 1)
            if result is not None:
                break
        if result is None:  # the search's game ended while it held its last order
            advance(None, delays[turn])
        write({"type": "summary", "mode": "realtime", "stage": stage, "seed": seed, "players": ["agent"], "result": result, "won": result == "won", "end_tick": obs["tick"], "game_seconds": round(obs["tick"] / 60, 1),
               "kills": {"all": kills}, "deaths": deaths, "turns": turn, "provider": "none", "model": label})
    return {"stage": plan["stage"], "seed": seed, "player": label, "delay_s": plan["settings"]["delay"] / 60, "result": result, "kills": kills, "lives_lost": deaths, "game_seconds": round(obs["tick"] / 60, 1), "turns": turn, "log": log.name,
            "as_predicted": (result, kills, deaths, turn) == (plan["result"], plan["kills"], plan["lives_lost"], plan["turns"]), "predicted": [plan["result"], plan["kills"], plan["lives_lost"], plan["turns"]],
            "problems": len(verify_log(log)), "search_seconds": plan["wall_s"]}


def play(job):
    code, runs, label, plan = job
    sys.path.insert(0, code)
    if plan["settings"].get("delay"):
        return play_delayed(code, runs, label, plan)
    from battle_city_bench.llm.replay import verify_log
    from battle_city_bench.llm.run import run_episode
    log = Path(runs) / f"search-{label}_none-{label}_turn_stage{plan['stage']}_seed{plan['seed']}.jsonl"
    s = run_episode(Planned(label, plan["answers"]), stage=str(plan["stage"]), seed=plan["seed"], decision_ticks=30, max_seconds=180, assist=True,
                    log_path=log, log_prompts=False, progress_every=0)
    kills = sum(s["kills"].values())
    return {"stage": plan["stage"], "seed": plan["seed"], "player": label, "result": s["result"], "kills": kills, "lives_lost": s["deaths"], "score": s["score"],
            "game_seconds": s["game_seconds"], "turns": s["turns"], "log": log.name, "as_predicted": (s["result"], kills, s["deaths"], s["turns"]) == (plan["result"], plan["kills"], plan["lives_lost"], plan["turns"]),
            "predicted": [plan["result"], plan["kills"], plan["lives_lost"], plan["turns"]], "problems": len(verify_log(log)), "search_seconds": plan["wall_s"]}


if __name__ == "__main__":
    code, runs, plans, out, label = sys.argv[1:6]
    workers = int(sys.argv[6]) if len(sys.argv) > 6 else 4
    sys.path.insert(0, code)
    Path(runs).mkdir(parents=True, exist_ok=True)
    rows_in = sorted((json.loads(line) for line in open(plans)), key=lambda r: (r["stage"], r["seed"]))
    with ProcessPoolExecutor(max_workers=workers) as pool:
        rows = list(pool.map(play, [(code, runs, label, r) for r in rows_in]))
    Path(out).write_text("".join(json.dumps(r) + "\n" for r in rows))
    n = len(rows)
    print(f"{label}: {n} games, won {sum(r['result'] == 'won' for r in rows)}, kills a game {sum(r['kills'] for r in rows) / n:.2f}, eagle lost {sum(r['result'] == 'eagle' for r in rows)}, "
          f"lives a game {sum(r['lives_lost'] for r in rows) / n:.2f}, as predicted {sum(r['as_predicted'] for r in rows)}, replay problems {sum(r['problems'] for r in rows)}, "
          f"mean search {sum(r['search_seconds'] for r in rows) / n:.0f} s")
