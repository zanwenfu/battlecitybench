"""The optional "then_face" in an answer: drive "cells", turn the moment the drive ends, fire only after the
turn; in both modes, and the logs still replay."""

import json
import sys
import tempfile
import time
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from battle_city_bench.llm.claude import Decision, parse_reply  # noqa: E402
from battle_city_bench.llm.prompt import (  # noqa: E402
    RESPONSE_SCHEMA, Memory, build_rules, describe_outcome, my_tank, order_text, to_env_action,
)
from battle_city_bench.llm.realtime import run_realtime_episode  # noqa: E402
from battle_city_bench.llm.replay import verify_log  # noqa: E402
from battle_city_bench.llm.run import run_episode  # noqa: E402

# P1 starts at row 24, col 8, facing up, on stage 1; the bottom row is open to the left.
ORDERS = [("left", 2.0, "up", True), ("left", 1.0, None, False), ("right", 1.0, "down", True), ("face_up", None, None, False)]


class Turner:
    model, provider = "turner", "none"

    def __init__(self, delay_s=0.0):
        self.delay_s, self.calls = delay_s, 0

    def decide(self, system, user):
        self.calls += 1
        time.sleep(self.delay_s)
        move, cells, then_face, fire = ORDERS[(self.calls - 1) % len(ORDERS)]
        return Decision(move, fire, f"plan {self.calls}", cells=cells, then_face=then_face, latency_s=self.delay_s)


def turns(log):
    return [r for r in map(json.loads, log.read_text().splitlines()) if r["type"] == "turn"]


class ThenFaceTest(unittest.TestCase):
    def test_parse_reply(self):
        reply = {"plan": "x", "move": "down", "fire": True, "cells": 1.3}
        self.assertEqual(parse_reply(json.dumps({**reply, "then_face": "left"}))[4], "left")
        self.assertIsNone(parse_reply(json.dumps({**reply, "then_face": None}))[4])
        self.assertIsNone(parse_reply(json.dumps(reply))[4])  # servers without the schema may leave it out
        self.assertIsNone(parse_reply(json.dumps({**reply, "cells": None, "then_face": "left"}))[4])  # needs a distance
        self.assertIsNone(parse_reply(json.dumps({**reply, "move": "stop", "then_face": "left"}))[4])
        with self.assertRaises(ValueError):
            parse_reply(json.dumps({**reply, "then_face": "around"}))
        self.assertIn("then_face", RESPONSE_SCHEMA["required"])

    def test_action_order_and_rules(self):
        self.assertEqual(to_env_action("down", True, 1.3, "left"), {"move": "down", "fire": True, "distance": 10.4, "face": "left"})
        self.assertEqual(to_env_action("down", True, None, "left"), {"move": "down", "fire": True})
        self.assertEqual(order_text("down", True, 1.3, "left"), "down 1.3 cells, then face left + fire")
        self.assertEqual(order_text("down", False, None, "left"), "down")
        self.assertIn("The turn happens only if the drive ends within this turn (at most 2.8 cells of driving).", build_rules(30))
        self.assertIn("before your next answer replaces the order", build_rules(30, realtime=True))
        self.assertIn("within the 30 frames the order lasts", build_rules(30, realtime=True, while_thinking="stop"))

    def test_turn_mode_turns_fires_the_new_way_and_replays(self):
        with tempfile.TemporaryDirectory() as tmp:
            log = Path(tmp) / "then-face.jsonl"
            run_episode(Turner(), stage="1", seed=1, decision_ticks=30, max_turns=4, log_path=log, progress_every=0)
            self.assertEqual(verify_log(log), [])
            first, second, third = turns(log)[:3]
            self.assertEqual(first["action"], {"move": "left", "fire": True, "distance": 16.0, "face": "up"})
            self.assertEqual(first["decision"]["then_face"], "up")
            self.assertEqual(first["outcome"], "turned, then moved 2.0 cells left and stopped there, as you asked, then turned up; fired")
            self.assertEqual(second["outcome"], "turned, then moved 1.0 cells left and stopped there, as you asked")
            self.assertIn("then turned down", third["outcome"])

    def test_real_time_log_replays(self):
        with tempfile.TemporaryDirectory() as tmp:
            log = Path(tmp) / "then-face-rt.jsonl"
            run_realtime_episode(Turner(delay_s=0.05), stage="1", seed=1, speed=10, log_path=log, max_turns=6,
                                 progress_every=0)
            self.assertEqual(verify_log(log), [])
            self.assertTrue(any((t.get("action") or {}).get("face") == "up" and t["action"]["move"] == "left" for t in turns(log)))


if __name__ == "__main__":
    unittest.main()
