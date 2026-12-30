"""The two new rules on scripts alone (no model, no API), before any model plays them: does each rule make a habit
wrong, so that a script which adapts clearly beats one that keeps the habit under the rule, and not without it? Played
through the harness's own run_episode, reading only the turn text a model gets (prompt 1.2-still or 1.2-hurt with the
rule on, v1.2 with it off).

Policies, all built on the careful hint follower of results/2026-11-04-baselines/tools/play_baselines.py ("hint-safe":
takes the hints' dodges, shots and firing spots, and otherwise faces up and fires, standing still), whose code this
imports. Each behaves the same with the rule on and off; only the game differs.

Standing still costs a life (rule "still"):
  hint-safe  the habit: it stands still whenever no hint sends it somewhere (most answers, as the models do).
  mover      adapts: the same, but after 4 answers in a row that didn't move it (counted from YOUR LAST TURNS, which
             every turn shows, so it needs nothing the rule adds), its next answer drives 1 cell to a side that DRIVING
             says is free and out of every line of fire, then turns back and fires as hint-safe would have.

Power-ups hurt (rule "hurt"):
  chaser     the habit: hint-safe that goes for every power-up on the map, ahead of shots and firing spots (only a
             bullet coming at it, and RIGHT NOW's items, come first). It finds its own way there on the MAP (straight
             drives through open cells, other tanks not counted), since the rule leaves the engine's routes out; it does
             the same without the rule, so the two games differ only by the rule.
  avoider    adapts: hint-safe that never goes for a power-up, and shortens any drive that would touch one's middle
             (POWER-UPS lists each middle), standing still instead when it can't.

Usage: play_rules.py CODE_PYTHON_DIR RUNS_DIR OUT_JSONL POLICY RULE SEEDS [WORKERS] [STAGES]
  RULE is "still", "hurt" or "none" (the normal game). SEEDS and STAGES are ranges like 1-3 and 1-35, or lists like
  1,10,12.
"""
from __future__ import annotations

import importlib.util
import json
import re
import sys
from collections import deque
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path

BASELINES = Path(__file__).resolve().parents[2] / "2026-11-04-baselines/tools/play_baselines.py"
DIRS = ("up", "down", "left", "right")
STEP = {"up": (-1, 0), "down": (1, 0), "left": (0, -1), "right": (0, 1)}
OPPOSITE = {"up": "down", "down": "up", "left": "right", "right": "left"}
BLOCKS = set("#+@~EX")  # what a tank can't drive through on the MAP (partly destroyed brick counted as whole)
STILL_ANSWERS = 4  # the mover drives on the 5th answer in a row that would leave it in place


def baselines():
    spec = importlib.util.spec_from_file_location("play_baselines", BASELINES)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


def numbers(text: str) -> list[int]:
    out: list[int] = []
    for part in text.split(","):
        lo, _, hi = part.partition("-")
        out += range(int(lo), int(hi or lo) + 1)
    return out


def me(user: str):
    """The tank's row, col and facing from the YOU line; None while it is destroyed."""
    m = re.search(r"YOU \(P1\): row ([0-9.]+), col ([0-9.]+), facing (up|down|left|right)", user)
    return None if m is None else (float(m.group(1)), float(m.group(2)), m.group(3))


def driving(user: str, section) -> dict[str, tuple[float, float | None]]:
    """DRIVING per direction: cells free, and where a drive enters a line of fire (0 when it is in one now)."""
    out = {}
    for line in section(user, "DRIVING"):
        m = re.match(r"\s+(up|down|left|right)\s+-> (.*)", line)
        if not m:
            continue
        rest = m.group(2)
        free = re.match(r"([0-9.]+) cells free", rest)
        danger = re.search(r"DANGER after ([0-9.]+) cells", rest)
        enter = 0.0 if "you are IN enemy" in rest else float(danger.group(1)) if danger else None
        out[m.group(1)] = (float(free.group(1)) if free else 0.0, enter)
    return out


def middles(user: str, section) -> list[tuple[float, float, float, float]]:
    """Each power-up's middle as (top, left, bottom, right) in cells, from POWER-UPS."""
    out = []
    for line in section(user, "POWER-UPS"):
        m = re.search(r"Its middle: rows ([0-9.]+)-([0-9.]+), cols ([0-9.]+)-([0-9.]+)", line)
        if m:
            out.append((float(m.group(1)), float(m.group(3)), float(m.group(2)), float(m.group(4))))
    return out


def grid(user: str) -> list[str] | None:
    """The 26 x 26 MAP rows."""
    lines = user.split("\n")
    try:
        start = next(i for i, line in enumerate(lines) if line.startswith("MAP ("))
    except StopIteration:
        return None
    rows = [line[4:30] for line in lines[start + 3:start + 29]]
    return rows if len(rows) == 26 and all(len(r) == 26 for r in rows) else None


def route(user: str, section) -> tuple[str, float] | None:
    """The chaser's own way to the nearest power-up: the first straight drive (direction, cells) of a shortest path of
    the tank over open MAP cells to a spot where it touches the power-up's middle. None when none is reachable."""
    pos, rows, goals = me(user), grid(user), middles(user, section)
    if pos is None or rows is None or not goals:
        return None
    r0, c0 = round(pos[0]), round(pos[1])

    def open_at(r: int, c: int) -> bool:
        return 0 <= r <= 24 and 0 <= c <= 24 and all(rows[r + i][c + j] not in BLOCKS for i in (0, 1) for j in (0, 1))

    def touches(r: int, c: int) -> bool:
        return any(r <= b and r + 2 >= t and c <= rt and c + 2 >= lf for t, lf, b, rt in goals)

    if touches(r0, c0):
        return None
    prev = {(r0, c0): None}
    queue = deque([(r0, c0)])
    end = None
    while queue:
        cell = queue.popleft()
        if touches(*cell):
            end = cell
            break
        for d in DIRS:
            nxt = (cell[0] + STEP[d][0], cell[1] + STEP[d][1])
            if nxt not in prev and open_at(*nxt):
                prev[nxt] = cell
                queue.append(nxt)
    if end is None:
        return None
    path = [end]
    while prev[path[-1]] is not None:
        path.append(prev[path[-1]])
    path.reverse()
    first = next(d for d in DIRS if (path[1][0] - path[0][0], path[1][1] - path[0][1]) == STEP[d])
    k = 1
    while k + 1 < len(path) and (path[k + 1][0] - path[k][0], path[k + 1][1] - path[k][1]) == STEP[first]:
        k += 1
    target = path[k]
    # From where the tank really is to the turn point (or the goal), along the drive.
    cells = (abs(target[0] - pos[0]) if first in ("up", "down") else abs(target[1] - pos[1]))
    return first, round(max(cells, 0.1), 1)


def contact(pos, direction: str, goals) -> float | None:
    """How far the tank can drive `direction` before it would touch a power-up's middle (inclusive, with 0.15 cells to
    spare); None when the drive's lane misses every one."""
    r, c = pos[0], pos[1]
    margin = 0.15
    best = None
    for t, lf, b, rt in goals:
        t, lf, b, rt = t - margin, lf - margin, b + margin, rt + margin
        if direction in ("up", "down"):
            if c + 2 < lf or c > rt:
                continue
            gap = (r - b) if direction == "up" else (t - (r + 2))
        else:
            if r + 2 < t or r > b:
                continue
            gap = (c - rt) if direction == "left" else (lf - (c + 2))
        if gap < 0:
            continue
        best = gap if best is None else min(best, gap)
    return best


def still_answers(user: str) -> int:
    """Answers in a row, newest first, after which the tank was where it had been (YOUR LAST TURNS)."""
    count = 0
    for line in reversed(re.findall(r"^  turn \d+: .* -> (.*)$", user.split("YOUR LAST TURNS:")[-1], re.M)):
        if "YOU WERE DESTROYED" in line:
            break
        if "you reappeared" in line:
            count += 1
            break
        moved = re.search(r"(?:moved|slid) ([0-9.]+) (?:of the [0-9.]+ )?cells", line)
        if moved and float(moved.group(1)) > 0:
            break
        count += 1
    return count


def make_policy(name: str):
    from battle_city_bench.llm.claude import Decision
    base = baselines()
    section = base.section
    careful = base.make_policy("hint-safe")
    if name == "hint-safe":
        return careful

    if name == "mover":
        state = {"last": None}

        def mover(user):
            d = careful(user)
            if d.move in DIRS:
                return d
            pos = me(user)
            if pos is None or still_answers(user) < STILL_ANSWERS:
                return d
            facing = d.move[len("face_"):] if d.move.startswith("face_") else pos[2]
            drives = driving(user, section)
            # Back the way it came last time first, so it stays near its spot; then across, then on.
            order = sorted(DIRS, key=lambda x: (x != OPPOSITE.get(state["last"] or "", ""), x == facing, DIRS.index(x)))
            for ok in (lambda f, e: f >= 1.2 and (e is None or e > 1.2), lambda f, e: f >= 0.6):
                for x in order:
                    free, enter = drives.get(x, (0.0, None))
                    if ok(free, enter):
                        state["last"] = x
                        return Decision(x, d.fire, "Keep moving.", cells=1.0 if free >= 1.2 else 0.5,
                                        then_face=facing if facing != x else None)
            return d

        return mover

    if name in ("chaser", "taker"):
        def chaser(user):
            d = careful(user)
            # The chaser puts power-ups ahead of shots and firing spots; the taker only where hint-safe takes them.
            if d.plan in ("Dodge.", "Right now.") or (name == "taker" and d.plan not in ("Turret.", "Power-up.")):
                return d
            way = route(user, section)
            if way is None:
                return d
            direction, cells = way
            enter = driving(user, section).get(direction, (0.0, None))[1]
            if enter is not None and cells > enter:  # as careful as hint-safe about lines of fire on the way
                return d
            return Decision(direction, False, "Power-up.", cells=cells)

        return chaser

    assert name == "avoider", name

    def avoider(user):
        d = careful(user)
        if d.plan == "Power-up.":
            d = Decision("face_up", True, "Turret.")
        pos, goals = me(user), middles(user, section)
        if d.move not in DIRS or pos is None or not goals:
            return d
        gap = contact(pos, d.move, goals)
        asked = d.cells if d.cells is not None else 99.0
        if gap is None or gap >= asked:
            return d
        if gap >= 0.2:
            return Decision(d.move, d.fire if d.then_face else False, d.plan + " Short of a power-up.",
                            cells=round(gap - 0.1, 1), then_face=d.then_face)
        return Decision("stop", False, "Power-up in the way.")

    return avoider


class Scripted:
    provider = "none"

    def __init__(self, name):
        self.model = name
        self.policy = make_policy(name)

    def decide(self, system, user):
        return self.policy(user)


def play(args):
    code, runs, name, rule, stage, seed, log = args
    sys.path.insert(0, code)
    from battle_city_bench.llm.prompt import STILL_LIMIT_FRAMES
    from battle_city_bench.llm.run import run_episode
    s = run_episode(Scripted(name), stage=str(stage), seed=seed, decision_ticks=30, max_seconds=180, assist=True,
                    log_path=Path(runs) / log, log_prompts=False, progress_every=0,
                    still_limit=STILL_LIMIT_FRAMES if rule == "still" else None, powerups_hurt=rule == "hurt")
    turns = [r for r in map(json.loads, (Path(runs) / log).read_text().splitlines()) if r["type"] == "turn"]
    return {"stage": stage, "seed": seed, "policy": name, "rule": rule, "result": s["result"],
            "kills": sum(s["kills"].values()), "score": s["score"], "lives_lost": s["deaths"],
            "rule_deaths": s.get("still_deaths", s.get("pickup_deaths")),
            "answers_not_driving": sum(1 for t in turns if t["decision"]["move"] not in DIRS),
            "game_seconds": s["game_seconds"], "turns": s["turns"], "log": log}


if __name__ == "__main__":
    code, runs, out, name, rule = sys.argv[1], Path(sys.argv[2]), Path(sys.argv[3]), sys.argv[4], sys.argv[5]
    assert rule in ("still", "hurt", "none"), rule
    seeds = numbers(sys.argv[6])
    workers = int(sys.argv[7]) if len(sys.argv) > 7 else 1
    stages = numbers(sys.argv[8]) if len(sys.argv) > 8 else range(1, 36)
    sys.path.insert(0, code)
    runs.mkdir(parents=True, exist_ok=True)
    jobs = [(code, str(runs), name, rule, m, v, f"rules-{name}-{rule}_none-{name}_turn_stage{m}_seed{v}.jsonl")
            for m in stages for v in seeds]
    with ProcessPoolExecutor(max_workers=workers) as pool:
        rows = list(pool.map(play, jobs))
    with open(out, "w") as f:
        for r in rows:
            f.write(json.dumps(r) + "\n")
    print(f"{name} {rule}: {len(rows)} games, won {sum(r['result'] == 'won' for r in rows)}, "
          f"kills a game {sum(r['kills'] for r in rows) / len(rows):.2f}, lives lost {sum(r['lives_lost'] for r in rows) / len(rows):.2f}, "
          f"results {sorted((x, [r['result'] for r in rows].count(x)) for x in {r['result'] for r in rows})}")
