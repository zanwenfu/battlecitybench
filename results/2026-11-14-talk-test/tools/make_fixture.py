"""Write the run-log fixture for prompt 1.2-talk: two talking stand-ins (no model) play 10 turns of map 1, seed 6.

Run from the repo root: python3 -I results/2026-11-14-talk-test/tools/make_fixture.py
Writes python/tests/fixtures/logs/v4_turn_talk.jsonl ("prompt_version": "1.2-talk" and "talk": true in config;
"message" in each player's part of a turn record; TEAM TALK in the prompts).
"""
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(ROOT / "python"))

from battle_city_bench.llm.replay import verify_log  # noqa: E402
from battle_city_bench.llm.run import TalkingIdlePlayer, run_episode  # noqa: E402

out = ROOT / "python" / "tests" / "fixtures" / "logs" / "v4_turn_talk.jsonl"
summary = run_episode(TalkingIdlePlayer("P1"), p2=TalkingIdlePlayer("P2"), stage="1", seed=6, decision_ticks=30,
                      max_seconds=180, log_path=out, max_turns=10, progress_every=0, talk=True)
problems = verify_log(out)
print(summary["result"], "turns", summary.get("turns"), "| replay problems:", problems)
sys.exit(1 if problems else 0)
