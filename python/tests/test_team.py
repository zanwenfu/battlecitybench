"""Two LLM players as teammates, in both modes, with stand-in models: no API needed.

    python -m unittest discover -s python/tests
"""

import json
import sys
import tempfile
import threading
import time
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from battle_city_bench.llm.claude import Decision  # noqa: E402
from battle_city_bench.llm.realtime import replay_log, run_realtime_episode  # noqa: E402
from battle_city_bench.llm.run import run_episode  # noqa: E402


class Scripted:
    """Plays a fixed list of moves (firing), answering after delay_s. Its plans carry a marker."""

    provider = "none"

    def __init__(self, name, moves, delay_s=0.0, crash_on=None, together=None):
        self.model, self.moves, self.delay_s, self.crash_on = name, moves, delay_s, crash_on
        self.together = together  # a Barrier shared with the other player: both answers finish at the same instant
        self.prompts, self.systems = [], []

    def decide(self, system, user):
        self.systems.append(system)
        self.prompts.append(user)
        time.sleep(self.delay_s)
        if self.together is not None:
            self.together.wait(timeout=10)
        if len(self.prompts) == self.crash_on:
            raise TimeoutError("model timed out")
        move = self.moves[(len(self.prompts) - 1) % len(self.moves)]
        return Decision(move, True, f"SECRET PLAN OF {self.model} #{len(self.prompts)}", latency_s=self.delay_s)


# Safe from both start positions on stage 1: firing up never hits the eagle or the teammate.
P1_MOVES = ["up", "up", "left", "up"]
P2_MOVES = ["up", "right", "up", "face_up"]


def records(log):
    return [json.loads(line) for line in log.read_text().splitlines()]


def new_log():
    return Path(tempfile.mkdtemp()) / "run.jsonl"


class TurnModeTeamTest(unittest.TestCase):
    def test_both_models_answer_every_turn_and_see_only_their_own_plans(self):
        p1, p2 = Scripted("alpha", P1_MOVES), Scripted("bravo", P2_MOVES)
        log = new_log()
        summary = run_episode(p1, p2=p2, max_turns=8, log_path=log, progress_every=0)
        self.assertEqual((summary["result"], summary["turns"], summary["p2"]["turns"]), ("turn_limit", 8, 8))
        self.assertEqual(summary["players"], ["agent", "agent"])
        self.assertIn("team_score", summary)
        self.assertIn("as tank P1.", p1.systems[0])
        self.assertIn("as tank P2.", p2.systems[0])
        self.assertIn("YOU (P2)", p2.prompts[0])
        # Each model remembers its own plan and never sees the other's.
        self.assertIn("SECRET PLAN OF alpha #1", p1.prompts[1])
        self.assertTrue(all("bravo" not in prompt for prompt in p1.prompts))
        self.assertTrue(all("alpha" not in prompt for prompt in p2.prompts))
        turns = [r for r in records(log) if r["type"] == "turn"]
        self.assertEqual(len(turns[0]["actions"]), 2)
        self.assertEqual(turns[0]["p2"]["action"], {"move": "up", "fire": True})
        self.assertIn("p2", turns[0]["after"])

    def test_a_failing_model_ends_the_run_and_is_named(self):
        summary = run_episode(Scripted("alpha", P1_MOVES), p2=Scripted("bravo", P2_MOVES, crash_on=3), max_turns=8,
                              progress_every=0)
        self.assertEqual(summary["result"], "error")
        self.assertTrue(summary["api_error"].startswith("P2: TimeoutError"))

    def test_autopilot_teammate_still_works(self):
        summary = run_episode(Scripted("alpha", P1_MOVES), teammate="autopilot", max_turns=4, progress_every=0)
        self.assertEqual((summary["players"], summary["result"]), (["agent", "autopilot"], "turn_limit"))
        self.assertNotIn("p2", summary)


class RealtimeTeamTest(unittest.TestCase):
    def test_each_model_goes_at_its_own_pace(self):
        p1, p2 = Scripted("alpha", P1_MOVES, delay_s=0.05), Scripted("bravo", P2_MOVES, delay_s=0.25)
        log = new_log()
        summary = run_realtime_episode(p1, p2=p2, speed=10, max_turns=10, log_path=log, progress_every=0)
        self.assertEqual(summary["result"], "turn_limit")
        self.assertEqual(summary["turns"], 10)  # the fast model reached the cap...
        self.assertLess(summary["p2"]["turns"], 5)  # ...while the slow one answered far fewer times
        turns = [r for r in records(log) if r["type"] == "turn"]
        waits = {slot: [r["tick"] - r["asked_tick"] for r in turns if r["player"] == slot] for slot in (0, 1)}
        self.assertLess(max(waits[0]), min(waits[1]))
        self.assertTrue(all("bravo" not in prompt for prompt in p1.prompts))
        self.assertTrue(all("alpha" not in prompt for prompt in p2.prompts))
        self.assertEqual(replay_log(log), [])

    def test_answers_arriving_together_take_effect_in_the_same_frame(self):
        # Both answers finish at the same instant, so the loop finds them together and applies both in one frame.
        log, together = new_log(), threading.Barrier(2)
        run_realtime_episode(Scripted("alpha", P1_MOVES, 0.1, together=together),
                             p2=Scripted("bravo", P2_MOVES, 0.1, together=together),
                             speed=10, max_turns=6, log_path=log, progress_every=0, while_thinking="stop")
        inputs = [r for r in records(log) if r["type"] == "input"]
        self.assertEqual({r["player"] for r in inputs}, {0, 1})
        ticks = [r["tick"] for r in inputs]
        self.assertLess(len(set(ticks)), len(ticks), "expected at least one frame with both players' key changes")
        self.assertEqual(replay_log(log), [])


if __name__ == "__main__":
    unittest.main()
