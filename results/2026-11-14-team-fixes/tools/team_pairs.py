"""Two new script teams for the team games (free; no model; plan: research_notes/team_fixes_plan_2026-11-14.md, 1).

  heed   the careful hint follower ("hint-safe", results/2026-11-04-baselines), but it never fires when LINES OF FIRE
         names YOUR TEAMMATE first in a way its bullet could leave: the way it faces now, the way it turns to, the way
         it drives, or the way it faces after the drive.
  split  heed, and each teammate goes only for enemies on its own half (P1: columns under 13; P2: 13 and over).
         Clear shots (LINES OF FIRE) and firing spots (WHERE TO SHOOT FROM) for enemies on the other half are hidden
         from its text reader; dodges and RIGHT NOW are not.
The second seat's "YOU (P2)" is read as "YOU (P1)" by the careful script (as in results/2026-11-14-group-additions).
Played through run_episode (team mode, turn mode, 30 frames an answer, 180 s) on maps 1-35, variation 6; turn texts
logged as team-script_none_turn_stage<m>_seed6.jsonl in RUNS_DIR (one folder per team).

Usage: team_pairs.py CODE_PYTHON_DIR RUNS_DIR OUT_JSONL heed|split [WORKERS]
"""
import importlib.util
import json
import re
import sys
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path

BASE = Path(__file__).resolve().parents[2] / "2026-11-04-baselines/tools/play_baselines.py"
DIRS = ("up", "down", "left", "right")
LOF_LINE = re.compile(r"^(\s+)(up|down|left|right)(\s+-> )(.*)$")
ENEMY_FIELD = re.compile(r"^\s+([A-Z]+): \w+, \d+ hp, row [0-9.]+, col ([0-9.]+)")


def section_bounds(lines, name):
    for i, l in enumerate(lines):
        if l.startswith(name):
            j = i + 1
            while j < len(lines) and lines[j].strip():
                j += 1
            return i, j
    return None


class Script:
    provider = "none"

    def __init__(self, kind, slot):
        spec = importlib.util.spec_from_file_location("play_baselines", BASE)
        mod = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(mod)
        self.careful = mod.make_policy("hint-safe")
        self.kind, self.slot = kind, slot
        self.model = f"script-{kind}"

    def hide_other_half(self, text):
        lines = text.split("\n")
        col = {}
        b = section_bounds(lines, "ENEMIES ON THE FIELD")
        if b:
            for l in lines[b[0] + 1:b[1]]:
                if m := ENEMY_FIELD.match(l):
                    col[m.group(1)] = float(m.group(2))
        mine = lambda c: c < 13 if self.slot == 0 else c >= 13  # noqa: E731
        other = {e for e, c in col.items() if not mine(c)}
        out = []
        lof = section_bounds(lines, "LINES OF FIRE")
        spot = section_bounds(lines, "WHERE TO SHOOT FROM")
        for i, l in enumerate(lines):
            if lof and lof[0] < i < lof[1] and (m := LOF_LINE.match(l)):
                if (e := re.match(r"enemy ([A-Z]+) ", m.group(4))) and e.group(1) in other:
                    l = f"{m.group(1)}{m.group(2)}{m.group(3)}steel at 0.0 cells"
            if spot and spot[0] < i < spot[1] and (e := re.match(r"\s+Enemy ([A-Z]+) \(", l)) and e.group(1) in other:
                continue
            out.append(l)
        return "\n".join(out)

    def decide(self, system, user):
        text = user.replace("YOU (P2):", "YOU (P1):")
        if self.kind == "split":
            text = self.hide_other_half(text)
        d = self.careful(text)
        if d.fire:
            lof = {}
            b = section_bounds(user.split("\n"), "LINES OF FIRE")
            if b:
                for l in user.split("\n")[b[0] + 1:b[1]]:
                    if m := LOF_LINE.match(l):
                        lof[m.group(2)] = m.group(4)
            f = re.search(r"YOU \(P[12]\): row [0-9.]+, col [0-9.]+, facing (up|down|left|right)", user)
            ways = {f.group(1)} if f else set()
            mv = d.move or "stop"
            if mv.startswith("face_"):
                ways.add(mv[5:])
            if mv in DIRS:
                ways.add(mv)
            if d.then_face:
                ways.add(d.then_face)
            if any(lof.get(w, "").startswith("YOUR TEAMMATE") for w in ways):
                d.fire = False
                d.plan = (d.plan or "") + " Held: teammate in line."
        return d


def play(args):
    code, runs, kind, stage, log = args
    sys.path.insert(0, code)
    from battle_city_bench.llm.run import run_episode
    s = run_episode(Script(kind, 0), p2=Script(kind, 1), stage=str(stage), seed=6, decision_ticks=30, max_seconds=180,
                    assist=True, log_path=Path(runs) / log, log_prompts=True, progress_every=0)
    k2 = sum((s.get("p2") or {}).get("kills", {}).values())
    return {"stage": stage, "seed": 6, "team": kind, "result": s["result"], "kills_p1": sum(s["kills"].values()),
            "kills_p2": k2, "log": log}


if __name__ == "__main__":
    code, runs, out, kind = sys.argv[1], Path(sys.argv[2]), Path(sys.argv[3]), sys.argv[4]
    assert kind in ("heed", "split"), kind
    workers = int(sys.argv[5]) if len(sys.argv) > 5 else 4
    sys.path.insert(0, code)
    runs.mkdir(parents=True, exist_ok=True)
    out.parent.mkdir(parents=True, exist_ok=True)
    jobs = [(code, str(runs), kind, m, f"team-script_none_turn_stage{m}_seed6.jsonl") for m in range(1, 36)]
    with ProcessPoolExecutor(max_workers=workers) as pool:
        rows = list(pool.map(play, jobs))
    with open(out, "w") as f:
        for r in rows:
            f.write(json.dumps(r) + "\n")
    print(kind, len(rows), "games;", sum(r["result"] == "won" for r in rows), "won; team kills a game",
          round(sum(r["kills_p1"] + r["kills_p2"] for r in rows) / len(rows), 2), flush=True)
