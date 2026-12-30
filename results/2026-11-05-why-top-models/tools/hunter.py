"""Does hunting explain the top models' lead? Free: the careful script with one rule added, no model, one version of the rule written once and not tuned on the results.

The careful hint follower (results/2026-11-04-baselines/tools/play_baselines.py) faces up and fires when it has nothing to follow, about half of all answers. In the same moments Opus and gpt-6.1-sol
close on the nearest enemy faster and write of intercepting it. "hunt" drives at the nearest enemy instead, along the longer axis first, never further than DRIVING says is clear of enemy lines of fire,
holding its fire; "hunt-fire" does the same firing as it drives. With no enemy on the field they drive up, where enemies appear. A way blocked by brick is shot open, unless the eagle lies that way.
Usage: hunter.py CODE_PYTHON_DIR BASELINES_TOOLS_DIR RUNS_DIR OUT.jsonl POLICY VARIATIONS WORKERS"""
import json, re, sys
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path

code, tools, runs, out, name, seeds, workers = sys.argv[1], sys.argv[2], Path(sys.argv[3]), Path(sys.argv[4]), sys.argv[5], sys.argv[6], int(sys.argv[7])
sys.path[:0] = [code, tools]
from battle_city_bench.llm.claude import Decision
from play_baselines import make_policy, rng, section

careful = make_policy("hint-safe")
ENEMY = re.compile(r"^\s+[A-Z]: .*\((?:([0-9.]+) rows? (above|below) you)?(?:, )?(?:([0-9.]+) cols? to the (left|right) of you)?\)")
FREE = re.compile(r"\s+(up|down|left|right)\s+-> ([0-9.]+) cells free(?:.*?DANGER after ([0-9.]+) cells)?")
LOF = re.compile(r"\s+(up|down|left|right)\s+-> (.*)")
WAY = {"above": "up", "below": "down", "left": "left", "right": "right"}


def hunter(fire):
    def decide(user):
        d = careful(user)
        if d.plan != "Turret." or not re.search(r"YOU \(P1\): row", user):  # destroyed or reappearing: nothing to steer
            return d
        targets = []
        for line in section(user, "ENEMIES ON THE FIELD"):
            if m := ENEMY.match(line):
                rows, cols = float(m.group(1) or 0), float(m.group(3) or 0)
                targets.append((rows + cols, rows, m.group(2), cols, m.group(4)))
        if targets:
            _, rows, ud, cols, lr = min(targets, key=lambda t: t[0])
            legs = [(rows, WAY[ud]) if ud else None, (cols, WAY[lr]) if lr else None]
            legs = sorted((x for x in legs if x), reverse=True)
        else:
            legs = [(26.0, "up")]
        free = {}
        for line in section(user, "DRIVING"):
            if m := FREE.match(line):
                free[m.group(1)] = min(float(m.group(2)), float(m.group(3)) if m.group(3) else 99.0)
        for want, way in legs:
            cells = min(free.get(way, 0.0), want)
            if cells >= 1.0:
                return Decision(way, fire, "Hunt.", cells=cells)
        lof = {m.group(1): m.group(2) for line in section(user, "LINES OF FIRE") if (m := LOF.match(line))}
        for _, way in legs:
            if lof.get(way, "").startswith("brick"):
                return Decision(f"face_{way}", True, "Hunt: open the way.")
        return d
    return decide


class Player:
    provider = "none"

    def __init__(self, name):
        self.model = name
        self.policy = hunter(name == "hunt-fire")

    def decide(self, system, user):
        return self.policy(user)


def play(job):
    stage, seed, log = job
    from battle_city_bench.llm.run import run_episode
    s = run_episode(Player(name), stage=str(stage), seed=seed, decision_ticks=30, max_seconds=180, assist=True, log_path=runs / log, log_prompts=False, progress_every=0)
    return {"stage": stage, "seed": seed, "policy": name, "result": s["result"], "kills": sum(s["kills"].values()), "lives_lost": s["deaths"], "game_seconds": s["game_seconds"], "turns": s["turns"], "log": log}


if __name__ == "__main__":
    runs.mkdir(parents=True, exist_ok=True)
    jobs = [(m, v, f"baseline-{name}_none-{name}_turn_stage{m}_seed{v}.jsonl") for m in range(1, 36) for v in rng(seeds)]
    with ProcessPoolExecutor(workers) as pool:
        rows = list(pool.map(play, jobs))
    out.write_text("".join(json.dumps(r) + "\n" for r in rows))
    k = [r["result"] for r in rows]
    print(f"{name}: {len(rows)} games, won {k.count('won')}, eagle lost {k.count('eagle')}, out of lives {k.count('dead')}, time limit {k.count('timeout')}, kills a game {sum(r['kills'] for r in rows) / len(rows):.2f}, lives lost a game {sum(r['lives_lost'] for r in rows) / len(rows):.2f}")
