"""A stronger hint-following script: the careful hint follower, but when no hint applies it hunts instead of standing
and firing upward (free; no model; 14 Nov 2026; plan: research_notes/stronger_script_plan_2026-11-14.md).

The careful hint follower ("hint-safe", results/2026-11-04-baselines/tools/play_baselines.py) is used unchanged for
every answer where a hint applies: a way out of an incoming bullet, a RIGHT NOW instruction, a clear shot, the quickest
safe firing spot, the first leg of a power-up route. Only its last resort changes. Where it would stand, face up and
fire, a hunting variant reads the same turn text and drives toward the nearest enemy on the field:

  target    the enemy in ENEMIES ON THE FIELD nearest the tank (rows + cols); none on the field -> the old last resort.
  order     'line': first the axis with the smaller gap (to line up with the target: same row or same column), driving
            exactly that gap; then the other axis. 'close': first the axis with the larger gap (as the free-for-all's
            hunter does), then the other.
  distance  at most the DRIVING free cells that way, and never past DRIVING's "DANGER after N cells" (stops 0.2 cells
            short; a drive shorter than 0.3 cells is skipped). Only directions that shrink a gap of 0.5 cells or more.
  blocked   if the chosen way is "blocked right in front of you" and LINES OF FIRE shows brick there within 0.5 cells,
            turn that way and fire (breaking the brick); otherwise try the next direction.
  fire      'fire' variants fire while driving, never the way LINES OF FIRE marks as the eagle's; 'nofire' only fires
            when breaking brick.
  near N    hunt only when the target is within N cells (rows + cols); otherwise the old last resort.

Every policy reads only the turn text a model gets (prompt v1.2, hints on) and is played through the harness's own
run_episode (turn mode, 30 frames an answer, 180 s).

Policies: careful | hunt:line,fire | hunt:close,fire | hunt:line,nofire | hunt:line,fire,near=12
Usage: play_hunt.py CODE_PYTHON_DIR RUNS_DIR OUT_JSONL POLICY SEEDS [WORKERS] [STAGES]
"""
import importlib.util
import json
import re
import sys
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path

BASE = Path(__file__).resolve().parents[2] / "2026-11-04-baselines/tools/play_baselines.py"
DIRS = ("up", "down", "left", "right")
ENEMY = re.compile(r"\s+([A-Z]+): \w+, \d+ hp, row ([0-9.]+), col ([0-9.]+)")


def rng(text):
    lo, _, hi = text.partition("-")
    return range(int(lo), int(hi or lo) + 1)


def load_baselines():
    spec = importlib.util.spec_from_file_location("play_baselines", BASE)
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


def make_policy(name):
    from battle_city_bench.llm.claude import Decision
    B = load_baselines()
    careful = B.make_policy("hint-safe")
    section = B.section
    if name == "careful":
        return careful
    kind, _, opts = name.partition(":")
    assert kind == "hunt", name
    o = opts.split(",")
    order = o[0]
    fire = o[1] == "fire"
    near = float(o[2].split("=")[1]) if len(o) > 2 else None
    assert order in ("line", "close") and o[1] in ("fire", "nofire") and (len(o) < 3 or o[2].startswith("near=")), name

    def hunt(user):
        me = re.search(r"YOU \(P1\): row ([0-9.]+), col ([0-9.]+), facing (up|down|left|right)", user)
        if me is None:
            return None
        r, c = float(me.group(1)), float(me.group(2))
        foes = [(float(m.group(2)), float(m.group(3))) for line in section(user, "ENEMIES ON THE FIELD")
                if (m := ENEMY.match(line))]
        if not foes:
            return None
        tr, tc = min(foes, key=lambda f: abs(f[0] - r) + abs(f[1] - c))
        if near is not None and abs(tr - r) + abs(tc - c) > near:
            return None
        lof, free, cross = {}, {}, {}
        for line in section(user, "LINES OF FIRE"):
            if m := re.match(r"\s+(up|down|left|right)\s+-> (.*)", line):
                lof[m.group(1)] = m.group(2)
        for line in section(user, "DRIVING"):
            if m := re.match(r"\s+(up|down|left|right)\s+-> ([0-9.]+) cells free", line):
                free[m.group(1)] = float(m.group(2))
            elif m := re.match(r"\s+(up|down|left|right)\s+-> blocked", line):
                free[m.group(1)] = 0.0
            if m := re.match(r"\s+(up|down|left|right)\s+-> .*DANGER after ([0-9.]+) cells", line):
                cross[m.group(1)] = float(m.group(2))
        eagle = {d for d, t in lof.items() if "YOUR EAGLE" in t}
        dr, dc = tr - r, tc - c
        vert = ("down" if dr > 0 else "up", abs(dr))
        horiz = ("right" if dc > 0 else "left", abs(dc))
        axes = sorted([vert, horiz], key=lambda a: a[1], reverse=(order == "close"))
        for d, gap in axes:
            if gap < 0.5:
                continue
            f = free.get(d, 0.0)
            if f < 0.3:
                text = lof.get(d, "")
                if (m := re.match(r"brick at ([0-9.]+) cells", text)) and float(m.group(1)) <= 0.5 and d not in eagle:
                    return Decision(f"face_{d}", True, "Hunt: break brick.")
                continue
            cells = min(f, gap)
            if d in cross and cross[d] < cells:
                cells = cross[d] - 0.2
            if cells < 0.3:
                continue
            return Decision(d, fire and d not in eagle, "Hunt.", cells=round(cells, 1))
        return None

    def policy(user):
        d = careful(user)
        if d.plan == "Turret.":
            h = hunt(user)
            if h is not None:
                return h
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
    code, runs, name, stage, seed, log = args
    sys.path.insert(0, code)
    from battle_city_bench.llm.run import run_episode
    s = run_episode(Scripted(name), stage=str(stage), seed=seed, decision_ticks=30, max_seconds=180, assist=True,
                    log_path=Path(runs) / log, log_prompts=False, progress_every=0)
    return {"stage": stage, "seed": seed, "policy": name, "result": s["result"], "kills": sum(s["kills"].values()),
            "score": s["score"], "lives_lost": s["deaths"], "game_seconds": s["game_seconds"], "turns": s["turns"],
            "log": log}


if __name__ == "__main__":
    code, runs, out, name, seeds = sys.argv[1], Path(sys.argv[2]), Path(sys.argv[3]), sys.argv[4], rng(sys.argv[5])
    sys.path.insert(0, code)
    workers = int(sys.argv[6]) if len(sys.argv) > 6 else 4
    stages = rng(sys.argv[7]) if len(sys.argv) > 7 else range(1, 36)
    runs.mkdir(parents=True, exist_ok=True)
    out.parent.mkdir(parents=True, exist_ok=True)
    tag = re.sub(r"[^\w.-]", "-", name)
    jobs = [(code, str(runs), name, m, v, f"hunt-{tag}_none_turn_stage{m}_seed{v}.jsonl") for m in stages for v in seeds]
    with ProcessPoolExecutor(max_workers=workers) as pool:
        rows = list(pool.map(play, jobs))
    with open(out, "w") as f:
        for r in rows:
            f.write(json.dumps(r) + "\n")
    won = sum(r["result"] == "won" for r in rows)
    print(f"{name}: {len(rows)} games, won {won}, results {sorted((x, [r['result'] for r in rows].count(x)) for x in {r['result'] for r in rows})}, "
          f"kills a game {sum(r['kills'] for r in rows) / len(rows):.2f}, lives lost {sum(r['lives_lost'] for r in rows) / len(rows):.2f}", flush=True)
