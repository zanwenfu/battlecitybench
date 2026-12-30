"""Two script teams whose rule should pay (free; no model; plan: research_notes/team_control_plan_2026-11-15.md, B).

Both start from the heeding script team of results/2026-11-14-team-fixes/tools/team_pairs.py (the careful hint
follower, which holds fire when LINES OF FIRE names its teammate first in a way its bullet could leave).
  guard  P1 plays the hint follower's "guard" variant (results/2026-11-04-baselines/tools/play_baselines.py: careful,
         never leaves for a firing spot or a power-up), with the heeding rule; P2 is the heeding hunter.
  focus  both go for the same enemy: the one with the earliest letter among the enemies on the field. When that enemy is
         offered to a tank (a clear shot in LINES OF FIRE, or a firing spot), the tank's reader hides the shots and
         spots of every other enemy; when it is not offered, the tank reads the text as the heeding script does.
Played through run_episode (team mode, turn mode, 30 frames an answer, 180 s) on the given maps, variation 6; turn texts
logged as team-script_none_turn_stage<m>_seed6.jsonl in RUNS_DIR.

Usage: team_control_pairs.py CODE_PYTHON_DIR RUNS_DIR OUT_JSONL guard|focus WORKERS [MAPS, e.g. 1-35 or 3,7]
"""
import importlib.util
import json
import re
import sys
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path

TOOLS = Path(__file__).resolve().parents[2] / "2026-11-14-team-fixes/tools/team_pairs.py"
_spec = importlib.util.spec_from_file_location("team_pairs", TOOLS)
TP = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(TP)
LOF_ENEMY = re.compile(r"enemy ([A-Z]+) ")
SPOT_ENEMY = re.compile(r"\s+Enemy ([A-Z]+) \(")


def agreed_enemy(lines):
    b = TP.section_bounds(lines, "ENEMIES ON THE FIELD")
    letters = []
    if b:
        for line in lines[b[0] + 1:b[1]]:
            if m := TP.ENEMY_FIELD.match(line):
                letters.append(m.group(1))
    return min(letters, key=lambda s: (len(s), s)) if letters else None


def focus_text(text):
    """Hide every other enemy's shots and firing spots when the agreed enemy is offered; else the text unchanged."""
    lines = text.split("\n")
    agreed = agreed_enemy(lines)
    if agreed is None:
        return text, None, False
    lof = TP.section_bounds(lines, "LINES OF FIRE")
    spot = TP.section_bounds(lines, "WHERE TO SHOOT FROM")

    def enemy_of(i, line):
        if lof and lof[0] < i < lof[1] and (m := TP.LOF_LINE.match(line)) and (e := LOF_ENEMY.match(m.group(4))):
            return "lof", e.group(1), m
        if spot and spot[0] < i < spot[1] and (e := SPOT_ENEMY.match(line)):
            return "spot", e.group(1), None
        return None, None, None

    offered = any(enemy_of(i, line)[1] == agreed for i, line in enumerate(lines))
    if not offered:
        return text, agreed, False
    out = []
    for i, line in enumerate(lines):
        kind, e, m = enemy_of(i, line)
        if kind == "lof" and e != agreed:
            line = f"{m.group(1)}{m.group(2)}{m.group(3)}steel at 0.0 cells"
        elif kind == "spot" and e != agreed:
            continue
        out.append(line)
    return "\n".join(out), agreed, True


class ControlScript(TP.Script):
    def __init__(self, kind, slot):
        super().__init__("heed", slot)
        self.kind = kind
        self.model = f"script-{kind}"
        if kind == "guard" and slot == 0:
            spec = importlib.util.spec_from_file_location("play_baselines", TP.BASE)
            mod = importlib.util.module_from_spec(spec)
            spec.loader.exec_module(mod)
            self.careful = mod.make_policy("guard")

    def decide(self, system, user):
        note = ""
        if self.kind == "focus":
            user, agreed, used = focus_text(user)
            note = f" Focus on {agreed}." if used else ""
        d = super().decide(system, user)
        d.plan = (d.plan or "") + note
        return d


def play(args):
    code, runs, kind, stage, log = args
    sys.path.insert(0, code)
    from battle_city_bench.llm.run import run_episode
    s = run_episode(ControlScript(kind, 0), p2=ControlScript(kind, 1), stage=str(stage), seed=6, decision_ticks=30,
                    max_seconds=180, assist=True, log_path=Path(runs) / log, log_prompts=True, progress_every=0)
    k2 = sum((s.get("p2") or {}).get("kills", {}).values())
    return {"stage": stage, "seed": 6, "team": kind, "result": s["result"], "kills_p1": sum(s["kills"].values()),
            "kills_p2": k2, "game_seconds": s.get("game_seconds"), "log": log}


def parse_maps(text):
    if "-" in text:
        a, b = text.split("-")
        return list(range(int(a), int(b) + 1))
    return [int(x) for x in text.split(",")]


if __name__ == "__main__":
    code, runs, out, kind, workers = sys.argv[1], Path(sys.argv[2]), Path(sys.argv[3]), sys.argv[4], int(sys.argv[5])
    assert kind in ("guard", "focus"), kind
    maps = parse_maps(sys.argv[6]) if len(sys.argv) > 6 else list(range(1, 36))
    sys.path.insert(0, code)
    runs.mkdir(parents=True, exist_ok=True)
    out.parent.mkdir(parents=True, exist_ok=True)
    jobs = [(code, str(runs), kind, m, f"team-script_none_turn_stage{m}_seed6.jsonl") for m in maps]
    with ProcessPoolExecutor(max_workers=workers) as pool:
        rows = list(pool.map(play, jobs))
    with open(out, "w") as f:
        for r in rows:
            f.write(json.dumps(r) + "\n")
    print(kind, len(rows), "games;", sum(r["result"] == "won" for r in rows), "won; team kills a game",
          round(sum(r["kills_p1"] + r["kills_p2"] for r in rows) / len(rows), 2), flush=True)
