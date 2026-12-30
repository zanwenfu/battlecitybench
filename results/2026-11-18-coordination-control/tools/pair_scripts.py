"""The script teams under the coordination control's rules (plan: research_notes/coordination_control_plan_2026-11-18.md).
No model.

The same script players as the paper's team games, unchanged: heed (results/2026-11-14-team-fixes/tools/team_pairs.py:
the careful hint follower that holds fire when LINES OF FIRE names its teammate first), split (heed, each tank going only
for enemies on its own half), focus and guard (results/2026-11-15-team-control/tools/team_control_pairs.py: both go for
the enemy with the earliest letter whenever it is offered to them; P1 never leaves the eagle), and guard2: both tanks
play guard's P1 (the hint follower's "guard" variant with the heeding rule), so neither leaves the eagle. Played through
the same run_episode call (two agents, turn mode, 30 frames an answer, 180 s, assist on, turn texts logged), under the
rule given. The players are marked as scripted, which run_episode requires for these rules.

Usage: pair_scripts.py CODE_PYTHON_DIR RUNS_DIR OUT_JSONL heed|split|focus|guard|guard2 RULE MAPS VARIATIONS WORKERS
       RULE: none (the base game), pair=F (armor needs both tanks within F frames) or open=SIDES (the eagle's wall
       open on SIDES, like top or top,left); MAPS like 1-35 or 2,5,12; VARIATIONS like 6,7,8
Writes team-script-<kind>-<rule tag>_none_turn_stage<m>_seed<v>.jsonl in RUNS_DIR and one row a game in OUT_JSONL.
"""
import importlib.util
import json
import sys
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path

TOOLS = Path(__file__).resolve().parents[2] / "2026-11-15-team-control/tools/team_control_pairs.py"
_spec = importlib.util.spec_from_file_location("team_control_pairs", TOOLS)
TC = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(TC)


def player(kind, slot):
    if kind in ("heed", "split"):
        p = TC.TP.Script(kind, slot)
    elif kind == "guard2":  # guard's P1 in both seats: the slot only matters to split, which hides the other half
        p = TC.ControlScript("guard", 0)
        p.model = "script-guard2"
    else:
        p = TC.ControlScript(kind, slot)
    p.scripted = True
    return p


def rule_args(rule):
    """run_episode's keyword arguments and a file tag for a RULE."""
    if rule == "none":
        return {}, "none"
    key, _, value = rule.partition("=")
    if key == "pair" and value.isdigit() and int(value) > 0:
        return {"armor_pair": int(value)}, f"pair{value}"
    if key == "open" and value:
        sides = value.split(",")
        return {"eagle_open": sides}, "open-" + "-".join(sides)
    raise SystemExit(f"unknown rule {rule!r}; use none, pair=F or open=SIDES")


def play(args):
    code, runs, kind, rule, stage, seed, log = args
    sys.path.insert(0, code)
    from battle_city_bench.llm.replay import verify_log
    from battle_city_bench.llm.run import run_episode
    kwargs, _ = rule_args(rule)
    s = run_episode(player(kind, 0), p2=player(kind, 1), stage=str(stage), seed=seed, decision_ticks=30, max_seconds=180,
                    assist=True, log_path=Path(runs) / log, log_prompts=True, progress_every=0, **kwargs)
    p2 = s.get("p2") or {}
    return {"stage": stage, "seed": seed, "team": kind, "rule": rule, "armor_pair": kwargs.get("armor_pair"),
            "eagle_open": kwargs.get("eagle_open"), "result": s["result"],
            "kills_p1": sum(s["kills"].values()), "kills_p2": sum(p2.get("kills", {}).values()),
            "armor_kills": [s["kills"].get("armor", 0), p2.get("kills", {}).get("armor", 0)],
            "armor_pair_kills": s.get("armor_pair_kills"),
            "lives_lost": [s["deaths"], p2.get("deaths")], "game_seconds": s.get("game_seconds"), "turns": s["turns"],
            "log": log, "problems": len(verify_log(Path(runs) / log))}


def parse(text):
    if "-" in text:
        a, b = text.split("-")
        return list(range(int(a), int(b) + 1))
    return [int(x) for x in text.split(",")]


if __name__ == "__main__":
    code, runs, out, kind, rule = sys.argv[1], Path(sys.argv[2]), Path(sys.argv[3]), sys.argv[4], sys.argv[5]
    maps, seeds, workers = parse(sys.argv[6]), parse(sys.argv[7]), int(sys.argv[8])
    assert kind in ("heed", "split", "focus", "guard", "guard2"), kind
    _, rule_tag = rule_args(rule)
    sys.path.insert(0, code)
    runs.mkdir(parents=True, exist_ok=True)
    out.parent.mkdir(parents=True, exist_ok=True)
    tag = f"team-script-{kind}-{rule_tag}"
    jobs = [(code, str(runs), kind, rule, m, v, f"{tag}_none_turn_stage{m}_seed{v}.jsonl") for v in seeds for m in maps]
    with ProcessPoolExecutor(max_workers=workers) as pool:
        rows = list(pool.map(play, jobs))
    with open(out, "w") as f:
        for r in rows:
            f.write(json.dumps(r) + "\n")
    print(tag, len(rows), "games;", sum(r["result"] == "won" for r in rows), "won;",
          sum(r["result"] == "eagle" for r in rows), "base lost; armor kills a game",
          round(sum(sum(r["armor_kills"]) for r in rows) / len(rows), 2), "; replay problems",
          sum(r["problems"] for r in rows), flush=True)
