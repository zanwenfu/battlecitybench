"""The careful hint follower with the top two's habits added one at a time (no model, no API; 12 Nov 2026).

Asked for by the top-venue review of 12 Nov (results/2026-11-12-top-venue-review): results/2026-11-10-moments credits
the lead of Opus and Sol to a few habits; if those habits explain the lead, adding them to the script that only
follows the hints should lift its score toward theirs, in the engine, with no model in the loop. Each policy reads only
the turn text a model gets (prompt v1.2, hints on) and is played through the harness's own run_episode.

Policies (NAME is 'careful' plus any of '+ahead', '+head', optional settings after ':'):
  careful   the careful hint follower of results/2026-11-04-baselines ('hint-safe'), re-implemented here; with no
            habit added it must give the same games (checked against that tool's logs).
  +ahead    shooting ahead (moments README, section 10). When nothing is to be done at once (no dodge, no RIGHT NOW
            instruction, no clear shot), the gun is ready, no enemy is in any line of fire, and for some direction an
            enemy is appearing on that line ahead or driving across it within GAP cells: face that way and fire.
            Before going to a firing spot. Setting gap=G (default 6, the section's own).
  +head     head-on attacks done the top two's way (sections 1, 5, 7, 11). The careful follower skips every firing
            spot the enemy faces. With +head it takes one when (a) its shield outlasts the drive by at least a turn,
            driving the offered distance, or (b) it can drive to the exact lane (its row or column equal to the
            enemy's, so the bullets meet), not against an armor tank with more than 1 hp, and not across another
            enemy's line of fire. Setting head=shield or head=exact keeps only (a) or only (b).

Usage: play_ladder.py CODE_PYTHON_DIR RUNS_DIR OUT_JSONL NAME SEEDS [WORKERS] [STAGES]
"""
import json
import re
import sys
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path

MOMENTS = Path(__file__).resolve().parents[2] / "2026-11-10-moments/tools"
BASE = Path(__file__).resolve().parents[2] / "2026-11-04-baselines/tools"
sys.path.insert(0, str(MOMENTS))
sys.path.insert(0, str(BASE))
DIRS = ("up", "down", "left", "right")


def rng(text):
    lo, _, hi = text.partition("-")
    return range(int(lo), int(hi or lo) + 1)


def make_policy(name):
    from battle_city_bench.llm.claude import Decision
    import ahead_moments as AM
    from play_baselines import section
    from turn_table import parse

    head, _, settings = name.partition(":")
    parts = head.split("+")
    assert parts[0] == "careful" and set(parts[1:]) <= {"ahead", "head"}, name
    use_ahead, use_head = "ahead" in parts, "head" in parts
    opts = dict(kv.split("=") for kv in settings.split(",") if kv)
    gap = float(opts.get("gap", 6))
    head_mode = opts.get("head", "both")  # both | shield | exact
    assert head_mode in ("both", "shield", "exact"), name

    def turret(user=""):
        return Decision("face_up", True, "Turret.")

    def policy(user):
        lof = {}
        for line in section(user, "LINES OF FIRE"):
            m = re.match(r"\s+(up|down|left|right)\s+-> (.*)", line)
            if m:
                lof[m.group(1)] = m.group(2)
        eagle = {d for d, t in lof.items() if "YOUR EAGLE" in t}
        crossing, crosser = {}, {}
        for line in section(user, "DRIVING"):
            if m := re.match(r"\s+(up|down|left|right)\s+-> .*DANGER after ([0-9.]+) cells(?:: enemy ([A-Z]\w*)'s line)?", line):
                crossing[m.group(1)] = float(m.group(2))
                crosser[m.group(1)] = m.group(3)
        facing = re.search(r"YOU \(P1\): row [0-9.]+, col [0-9.]+, facing (up|down|left|right)", user)
        if facing is None:
            return turret()

        def safe(d):
            return d not in eagle

        def do(text, why):
            if m := re.match(r"drive (up|down|left|right) ([0-9.]+) cells, then face (up|down|left|right) and fire", text):
                return drive(m.group(1), float(m.group(2)), m.group(3), why)
            if m := re.match(r"(?:shoot it down \()?face (up|down|left|right) and fire", text):
                return Decision(f"face_{m.group(1)}", safe(m.group(1)), why)
            if re.match(r"(?:shoot it \()?fire", text):
                return Decision("stop", safe(facing.group(1)), why)
            if m := re.match(r"move (up|down|left|right) (?:\(clear of its line after )?([0-9.]+) cells", text):
                return Decision(m.group(1), False, why, cells=max(float(m.group(2)), 0.1))
            return None

        def drive(direction, cells, face, why):
            if cells < 0.05:
                return Decision(f"face_{face}", safe(face), why)
            return Decision(direction, safe(face), why, cells=cells, then_face=face)

        # 1. An incoming bullet.
        for line in section(user, "DANGER"):
            if m := re.match(r"\s+Ways out: (.*)", line):
                for option in m.group(1).split("; "):
                    if "but that puts you" in option:
                        continue
                    if (d := do(option, "Dodge.")) is not None:
                        return d
        # 2. The first RIGHT NOW item that says what to do.
        for line in section(user, "RIGHT NOW"):
            if "but that puts you" in line:
                continue
            for pattern in (r"To stop it: (.*)", r"(?:Safest|Only way): (.*)"):
                if (m := re.search(pattern, line)) and (d := do(m.group(1), "Right now.")) is not None:
                    return d
            if m := re.search(r"You could hit it by facing (up|down|left|right)", line):
                return Decision(f"face_{m.group(1)}", safe(m.group(1)), "Right now.")
        # 3. A clear shot now.
        shots = [d for d, t in lof.items() if t.startswith("enemy") and "clear shot" in t and safe(d)]
        if shots:
            d = facing.group(1) if facing.group(1) in shots else shots[0]
            return Decision("stop" if d == facing.group(1) else f"face_{d}", True, "Clear shot.")
        row = parse(user) if (use_ahead or use_head) else None
        # 3a. Shooting ahead (section 10's moment, the same code).
        if use_ahead and row["me"] and row["me"][4] == "ready" and not any(v[0] == "enemy" for v in row["lof"].values()):
            AM.GAP = gap
            found = [(a[2], d != facing.group(1), d) for d in DIRS if safe(d) and (a := AM.ahead(row, d))]
            if found:
                d = min(found)[2]
                return Decision("stop" if d == facing.group(1) else f"face_{d}", True, "Ahead.")
        # 4. The quickest firing spot; with +head, a faced spot under a shield or in the exact lane.
        spots = []
        for line in section(user, "WHERE TO SHOOT FROM"):
            m = re.search(r"drive (up|down|left|right) ([0-9.]+) cells to (row|col) ([0-9.]+), then face (up|down|left|right): "
                          r"clear shot at [0-9.]+ cells; about ([0-9.]+) (turns?|frames?)", line)
            if not m:
                continue
            way, dist, axis, face = m.group(1), float(m.group(2)), m.group(3), m.group(5)
            frames = float(m.group(6)) * (30 if m.group(7).startswith("turn") else 1)
            faced = "It faces that spot" in line
            if not faced:
                if dist > crossing.get(way, 99):
                    continue
                spots.append((frames, way, dist, face))
                continue
            if not use_head:
                continue
            e = re.match(r"\s+Enemy ([A-Z]\w*) \((\w+)", line)
            en = row["en"].get(e.group(1)) if e else None
            if not en or not row["me"]:
                continue
            shield_turns = row["me"][5]
            if dist > crossing.get(way, 99) and crosser.get(way) != e.group(1):
                continue  # the drive crosses another enemy's line first
            if head_mode != "exact" and shield_turns * 30 >= frames + 30:
                spots.append((frames, way, dist, face))  # (a) shielded for the whole approach and a turn more
                continue
            if head_mode == "shield" or (en[0] == "armor" and en[1] > 1):
                continue
            start = row["me"][0] if axis == "row" else row["me"][1]
            target = en[2] if axis == "row" else en[3]
            exact = (target - start) * (1 if way in ("down", "right") else -1)
            if exact < 0.05 or abs(exact - dist) > 2.0:
                continue  # the exact lane is behind us, or not near the offered spot
            spots.append((frames + (exact - dist) * 30 / 2.8, way, round(exact, 1), face))  # (b) the exact lane
        if spots:
            _, way, dist, face = min(spots, key=lambda s: s[0])  # the first of the quickest, as the original
            return drive(way, dist, face, "Firing spot.")
        # 5. The first leg of a power-up route.
        for line in section(user, "POWER-UPS"):
            m = re.search(r"To take it: drive (up|down|left|right) ([0-9.]+) cells", line)
            if m and not float(m.group(2)) > crossing.get(m.group(1), 99):
                return Decision(m.group(1), False, "Power-up.", cells=max(float(m.group(2)), 0.1))
        return turret()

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
    tag = re.sub(r"[^\w.-]", "-", name)
    jobs = [(code, str(runs), name, m, v, f"ladder-{tag}_none_turn_stage{m}_seed{v}.jsonl") for m in stages for v in seeds]
    with ProcessPoolExecutor(max_workers=workers) as pool:
        rows = list(pool.map(play, jobs))
    with open(out, "w") as f:
        for r in rows:
            f.write(json.dumps(r) + "\n")
    won = sum(r["result"] == "won" for r in rows)
    print(f"{name}: {len(rows)} games, won {won}, results {sorted((x, [r['result'] for r in rows].count(x)) for x in {r['result'] for r in rows})}, "
          f"kills a game {sum(r['kills'] for r in rows) / len(rows):.2f}, lives lost {sum(r['lives_lost'] for r in rows) / len(rows):.2f}")
