"""Writes the log-format fixture for the armor rule (python/tests/fixtures/logs/v4_turn_armor_pair.jsonl): two scripted
players under armor needs both tanks (armor_pair 60 in the config and summary, armor_pair_kills in the summary), playing
the fixed moves of tools/probe_pair.ts (the same generator) on stage 2, seed 6, for 36 turns. Without the rule the replay
differs from turn 28 on, so the fixture also shows that a replay without its rule is caught. No model.

    python3 -I results/2026-11-18-coordination-control/tools/make_fixture.py      # repo root
"""
import importlib.util
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(ROOT / "python"))
from battle_city_bench.llm.replay import verify_log  # noqa: E402
from battle_city_bench.llm.run import run_episode  # noqa: E402

_spec = importlib.util.spec_from_file_location("pair_plans_to_logs", Path(__file__).resolve().parent / "pair_plans_to_logs.py")
_mod = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(_mod)
Planned = _mod.planned_class()


def fixed_moves(n=300):
    x = 12345

    def nxt():
        nonlocal x
        x = (x * 1103515245 + 12345) & 0xFFFFFFFF
        return x
    p1, p2 = ["up", "left", "stop", "up"], ["up", "right", "stop", "up"]
    a1, a2 = [], []
    for _ in range(n):
        a1.append({"move": p1[nxt() % 4], "fire": nxt() % 3 != 0})
        a2.append({"move": p2[nxt() % 4], "fire": nxt() % 3 != 0})
    return a1, a2


if __name__ == "__main__":
    out = ROOT / "python/tests/fixtures/logs/v4_turn_armor_pair.jsonl"
    a1, a2 = fixed_moves()
    s = run_episode(Planned("fixed-moves", a1), p2=Planned("fixed-moves", a2), stage="2", seed=6, decision_ticks=30,
                    max_seconds=180, assist=True, log_path=out, log_prompts=False, progress_every=0, armor_pair=60, max_turns=36)
    print(out.name, s["turns"], "turns,", s["result"], "; replay problems:", len(verify_log(out)))
