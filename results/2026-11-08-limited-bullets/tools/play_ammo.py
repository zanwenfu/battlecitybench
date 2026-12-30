"""The limited-bullets rule on scripts alone (no model, no API), before any model plays it: does the rule reward firing
only at enemies, and how many bullets should a stage give? Played through the harness's own run_episode, reading only
the turn text a model gets (prompt 1.2-ammo when the rule is on, v1.2 when it's off), on practice variations the models
never play.

Policies (results/2026-11-04-baselines/tools/play_baselines.py, whose code this imports):
  turret    faces up and fires every answer; never moves. The habit at its plainest.
  hint-safe the careful hint follower: takes the hints' shots, firing spots and dodges, and otherwise does what the
            turret does (faces up and fires).
  thrifty   hint-safe, but it fires only when the hints point at an enemy or an incoming bullet: its fallback stands
            still without firing, and a drive to a power-up or out of a line of fire never fires.

Usage: play_ammo.py CODE_PYTHON_DIR RUNS_DIR OUT_JSONL POLICY AMMO SEEDS [WORKERS] [STAGES]
  AMMO is a number of bullets, "N-once" for N bullets with one bullet an answer (prompt 1.2-ammo2), or "none" for the
  normal game. SEEDS and STAGES are ranges like 1-3 and 1-35.
"""
import importlib.util
import json
import sys
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path

BASELINES = Path(__file__).resolve().parents[2] / "2026-11-04-baselines/tools/play_baselines.py"


def baselines():
    spec = importlib.util.spec_from_file_location("play_baselines", BASELINES)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


def make_policy(name):
    from battle_city_bench.llm.claude import Decision
    base = baselines()
    if name in ("turret", "hint-safe"):
        return base.make_policy(name)
    assert name == "thrifty", name
    careful = base.make_policy("hint-safe")

    def thrifty(user):
        d = careful(user)
        # The careful follower's fallback is the turret's answer; a drive that ends without a turn (a power-up's first
        # leg, a way out of a line of fire) aims at nothing. Neither should spend a bullet.
        if d.plan == "Turret." or (d.move in ("up", "down", "left", "right") and d.then_face is None):
            return Decision(d.move if d.plan != "Turret." else "stop", False, d.plan, cells=d.cells)
        return d

    return thrifty


class Scripted:
    provider = "none"

    def __init__(self, name):
        self.model = name
        self.policy = make_policy(name)

    def decide(self, system, user):
        return self.policy(user)


def play(args):
    code, runs, name, ammo, once, stage, seed, log = args
    sys.path.insert(0, code)
    from battle_city_bench.llm.run import run_episode
    s = run_episode(Scripted(name), stage=str(stage), seed=seed, decision_ticks=30, max_seconds=180, assist=True,
                    log_path=Path(runs) / log, log_prompts=False, progress_every=0, ammo=ammo, fire_once=once)
    return {"stage": stage, "seed": seed, "policy": name, "ammo": ammo, **({"fire_once": True} if once else {}), "result": s["result"],
            "kills": sum(s["kills"].values()), "score": s["score"], "lives_lost": s["deaths"],
            "game_seconds": s["game_seconds"], "turns": s["turns"], "bullets_left": s.get("bullets_left"), "log": log}


if __name__ == "__main__":
    base = baselines()
    code, runs, out, name = sys.argv[1], Path(sys.argv[2]), Path(sys.argv[3]), sys.argv[4]
    once = sys.argv[5].endswith("-once")
    ammo = None if sys.argv[5] == "none" else int(sys.argv[5].removesuffix("-once"))
    seeds = base.rng(sys.argv[6])
    workers = int(sys.argv[7]) if len(sys.argv) > 7 else 4
    stages = base.rng(sys.argv[8]) if len(sys.argv) > 8 else range(1, 36)
    sys.path.insert(0, code)
    runs.mkdir(parents=True, exist_ok=True)
    tag = (f"ammo{ammo}" + ("once" if once else "")) if ammo is not None else "free"
    jobs = [(code, str(runs), name, ammo, once, m, v, f"ammo-{name}-{tag}_none-{name}_turn_stage{m}_seed{v}.jsonl")
            for m in stages for v in seeds]
    with ProcessPoolExecutor(max_workers=workers) as pool:
        rows = list(pool.map(play, jobs))
    with open(out, "w") as f:
        for r in rows:
            f.write(json.dumps(r) + "\n")
    won = sum(r["result"] == "won" for r in rows)
    print(f"{name} {tag}: {len(rows)} games, won {won}, kills a game {sum(r['kills'] for r in rows) / len(rows):.2f}, "
          f"results {sorted((x, [r['result'] for r in rows].count(x)) for x in {r['result'] for r in rows})}")
