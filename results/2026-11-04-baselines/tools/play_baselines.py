"""Scripted single-player baselines on the Table 1 games (maps 1-35 x variations 6-8; turn mode, 30 frames an answer,
180 s, one player, hints on, prompt v1.2), played through the harness's own run_episode. No model, no API call.

Policies (each reads only the turn text a model gets, so it uses exactly the model's information and actions):
  turret  every answer faces up and fires; never moves (the blind review's policy).
  hint    follows the engine hints literally, in this order: a way out of an incoming bullet (DANGER); the first
          RIGHT NOW item that says what to do ("To stop it", "Safest", "Only way", "You could hit it by facing");
          a clear shot in LINES OF FIRE; the quickest WHERE TO SHOOT FROM spot; the first leg of a power-up route;
          else the turret's answer. It never fires a way LINES OF FIRE marks as the eagle's.

Usage: play_baselines.py CODE_PYTHON_DIR RUNS_DIR OUT_JSONL POLICY SEEDS [WORKERS] [STAGES]
  SEEDS and STAGES are ranges like 6-8 and 1-35. Logs (no prompts) go to RUNS_DIR; one JSON line per game to OUT_JSONL.
"""
import json, re, sys
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path

DIRS = ("up", "down", "left", "right")


def rng(text):
    lo, _, hi = text.partition("-")
    return range(int(lo), int(hi or lo) + 1)


def section(user, name):
    """The lines of one turn-text section: from its heading to the next blank line."""
    out, inside = [], False
    for line in user.split("\n"):
        if line.startswith(name):
            inside = True
            out.append(line)
            continue
        if inside:
            if not line.strip():
                break
            out.append(line)
    return out


def make_policy(name):
    from battle_city_bench.llm.claude import Decision

    def turret(user=""):
        return Decision("face_up", True, "Turret.")

    if name == "turret":
        return turret
    # Variants of the hint follower: "hint" takes every hint; "hint-safe" skips firing spots the enemy already aims
    # at and drives that cross a line of fire DRIVING warns about; "guard" never leaves for a firing spot or power-up.
    careful = name in ("hint-safe", "guard")
    roams = name in ("hint", "hint-safe")
    assert name in ("hint", "hint-safe", "guard"), name

    def hint(user):
        lof = {}
        for line in section(user, "LINES OF FIRE"):
            m = re.match(r"\s+(up|down|left|right)\s+-> (.*)", line)
            if m:
                lof[m.group(1)] = m.group(2)
        eagle = {d for d, t in lof.items() if "YOUR EAGLE" in t}
        crossing = {}  # direction -> cells after which a drive enters an enemy's line of fire (DRIVING)
        for line in section(user, "DRIVING"):
            if m := re.match(r"\s+(up|down|left|right)\s+-> .*DANGER after ([0-9.]+) cells", line):
                crossing[m.group(1)] = float(m.group(2))
        facing = re.search(r"YOU \(P1\): row [0-9.]+, col [0-9.]+, facing (up|down|left|right)", user)
        if facing is None:  # destroyed or reappearing: the answer takes effect at the start, beside the eagle
            return turret()

        def safe(d):
            return d not in eagle

        def do(text, why):
            """One hint instruction -> an answer, or None if it isn't one we can follow."""
            if m := re.match(r"drive (up|down|left|right) ([0-9.]+) cells, then face (up|down|left|right) and fire", text):
                return drive(m.group(1), float(m.group(2)), m.group(3), why)
            if m := re.match(r"(?:shoot it down \()?face (up|down|left|right) and fire", text):
                return Decision(f"face_{m.group(1)}", safe(m.group(1)), why)
            if re.match(r"(?:shoot it \()?fire", text):
                return Decision("stop", safe(facing.group(1)), why)
            if m := re.match(r"move (up|down|left|right) (?:\(clear of its line after )?([0-9.]+) cells", text):
                return Decision(m.group(1), False, why, cells=max(float(m.group(2)), 0.1))  # "0.0" = under 0.05
            return None

        def drive(direction, cells, face, why):
            """Drive, then face and fire; a drive shown as 0.0 cells (under 0.05) is just the turn."""
            if cells < 0.05:
                return Decision(f"face_{face}", safe(face), why)
            return Decision(direction, safe(face), why, cells=cells, then_face=face)

        # 1. An incoming bullet: DANGER's first way out ("hint-safe": the first that doesn't lead into a line of fire).
        for line in section(user, "DANGER"):
            if m := re.match(r"\s+Ways out: (.*)", line):
                for option in m.group(1).split("; "):
                    if careful and "but that puts you" in option:
                        continue
                    if (d := do(option, "Dodge.")) is not None:
                        return d
        # 2. The first RIGHT NOW item that says what to do.
        for line in section(user, "RIGHT NOW"):
            if careful and "but that puts you" in line:
                continue
            for pattern in (r"To stop it: (.*)", r"(?:Safest|Only way): (.*)"):
                if (m := re.search(pattern, line)) and (d := do(m.group(1), "Right now.")) is not None:
                    return d
            if m := re.search(r"You could hit it by facing (up|down|left|right)", line):
                return Decision(f"face_{m.group(1)}", safe(m.group(1)), "Right now.")
        # 3. A clear shot now, the way the tank faces first.
        shots = [d for d, t in lof.items() if t.startswith("enemy") and "clear shot" in t and safe(d)]
        if shots:
            d = facing.group(1) if facing.group(1) in shots else shots[0]
            return Decision("stop" if d == facing.group(1) else f"face_{d}", True, "Clear shot.")
        # 4. The quickest firing spot.
        spots = []
        for line in section(user, "WHERE TO SHOOT FROM"):
            m = re.search(r"drive (up|down|left|right) ([0-9.]+) cells to [^,]+, then face (up|down|left|right): "
                          r"clear shot at [0-9.]+ cells; about ([0-9.]+) (turns?|frames?)", line)
            if m and careful and ("It faces that spot" in line or float(m.group(2)) > crossing.get(m.group(1), 99)):
                continue
            if m:
                frames = float(m.group(4)) * (30 if m.group(5).startswith("turn") else 1)
                spots.append((frames, m))
        if spots and roams:
            m = min(spots, key=lambda s: s[0])[1]
            return drive(m.group(1), float(m.group(2)), m.group(3), "Firing spot.")
        # 5. The first leg of a power-up route.
        for line in section(user, "POWER-UPS"):
            m = re.search(r"To take it: drive (up|down|left|right) ([0-9.]+) cells", line)
            if m and roams and not (careful and float(m.group(2)) > crossing.get(m.group(1), 99)):
                return Decision(m.group(1), False, "Power-up.", cells=max(float(m.group(2)), 0.1))
        return turret()

    return hint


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
    sys.path.insert(0, code)  # so errors raised in the workers can be shown here
    workers = int(sys.argv[6]) if len(sys.argv) > 6 else 4
    stages = rng(sys.argv[7]) if len(sys.argv) > 7 else range(1, 36)
    runs.mkdir(parents=True, exist_ok=True)
    jobs = [(code, str(runs), name, m, v, f"baseline-{name}_none-{name}_turn_stage{m}_seed{v}.jsonl")
            for m in stages for v in seeds]
    with ProcessPoolExecutor(max_workers=workers) as pool:
        rows = list(pool.map(play, jobs))
    with open(out, "w") as f:
        for r in rows:
            f.write(json.dumps(r) + "\n")
    won = sum(r["result"] == "won" for r in rows)
    print(f"{name}: {len(rows)} games, won {won}, results {sorted((x, [r['result'] for r in rows].count(x)) for x in {r['result'] for r in rows})}, "
          f"kills a game {sum(r['kills'] for r in rows) / len(rows):.2f}")
