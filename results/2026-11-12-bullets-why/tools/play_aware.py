"""A scripted player that knows the 30-bullet rule: the thrifty hint follower, which also never spends a bullet on an
armor tank that needs more than one hit (free; no model). Plan: research_notes/aware_script_plan_2026-11-12.md.

Policies (each reads only the turn text a model gets, through the harness's own run_episode):
  thrifty     tools/play_ammo.py's thrifty, rebuilt here from the same parts (the check: it must give the same games).
  aware       thrifty, and no bullet at an armor tank with more than 1 hit left: its clear shots and firing spots are
              left out of the text the script reads, and an in-place shot another hint asks for at such a tank is held.
  aware-last  aware while any other enemy is on the field; when every enemy on the field is such an armor tank, it
              shoots them as thrifty does.

Usage: play_aware.py CODE_PYTHON_DIR RUNS_DIR OUT_JSONL POLICY AMMO SEEDS [WORKERS] [STAGES]      (as play_ammo.py)
"""
import importlib.util
import json
import re
import sys
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path

BASELINES = Path(__file__).resolve().parents[2] / "2026-11-04-baselines/tools/play_baselines.py"
DIRS = ("up", "down", "left", "right")


def baselines():
    spec = importlib.util.spec_from_file_location("play_baselines", BASELINES)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


def make_policy(name):
    from battle_city_bench.llm.claude import Decision
    base = baselines()
    careful = base.make_policy("hint-safe")
    assert name in ("thrifty", "aware", "aware-last"), name

    def heavy_letters(user):
        en = {}
        for line in base.section(user, "ENEMIES ON THE FIELD"):
            if m := re.match(r"\s+([A-Z]): (\w+), (\d+) hp", line):
                en[m.group(1)] = (m.group(2), int(m.group(3)))
        heavy = {k for k, (kind, hp) in en.items() if kind == "armor" and hp > 1}
        if name == "aware-last" and en and heavy == set(en):
            return set()
        return heavy

    def policy(user):
        heavy = heavy_letters(user) if name != "thrifty" else set()
        text = user
        if heavy:
            lines, part = [], None
            for line in user.split("\n"):
                if line.startswith("LINES OF FIRE"):
                    part = "lines"
                elif line.startswith("WHERE TO SHOOT FROM"):
                    part = "spots"
                elif not line.strip():
                    part = None
                if part == "lines" and (m := re.match(r"\s+(?:up|down|left|right)\s+-> enemy ([A-Z]) ", line)) and m.group(1) in heavy:
                    line = line.replace("clear shot", "armor: no bullet")
                if part == "spots" and (m := re.match(r"\s+Enemy ([A-Z]) \(", line)) and m.group(1) in heavy:
                    continue
                lines.append(line)
            text = "\n".join(lines)
        d = careful(text)
        # thrifty's own filter (tools/play_ammo.py): the fallback and a drive that ends without a turn spend no bullet
        if d.plan == "Turret." or (d.move in DIRS and d.then_face is None):
            return Decision(d.move if d.plan != "Turret." else "stop", False, d.plan, cells=d.cells)
        if heavy and d.fire and d.move not in DIRS:
            facing = re.search(r"YOU \(P1\): row [0-9.]+, col [0-9.]+, facing (up|down|left|right)", user)
            way = d.move[5:] if d.move.startswith("face_") else (facing.group(1) if facing else None)
            for line in base.section(user, "LINES OF FIRE"):
                if (m := re.match(r"\s+(up|down|left|right)\s+-> enemy ([A-Z]) ", line)) and m.group(1) == way and m.group(2) in heavy:
                    return Decision(d.move, False, d.plan + " (armor: no bullet)")
        return d

    return policy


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
    jobs = [(code, str(runs), name, ammo, once, m, v, f"aware-{name}-{tag}_none-{name}_turn_stage{m}_seed{v}.jsonl")
            for m in stages for v in seeds]
    with ProcessPoolExecutor(max_workers=workers) as pool:
        rows = list(pool.map(play, jobs))
    with open(out, "w") as f:
        for r in rows:
            f.write(json.dumps(r) + "\n")
    won = sum(r["result"] == "won" for r in rows)
    print(f"{name} {tag}: {len(rows)} games, won {won}, kills a game {sum(r['kills'] for r in rows) / len(rows):.2f}, "
          f"results {sorted((x, [r['result'] for r in rows].count(x)) for x in {r['result'] for r in rows})}")
