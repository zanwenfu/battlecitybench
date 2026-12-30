"""The optional "cells" in an answer: drive only that far, in both modes, and the logs still replay."""

import json
import sys
import tempfile
import time
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from battle_city_bench.llm.claude import Decision, parse_reply  # noqa: E402
from battle_city_bench.llm.prompt import RESPONSE_SCHEMA, build_rules, to_env_action  # noqa: E402
from battle_city_bench.llm.realtime import replay_log, run_realtime_episode  # noqa: E402
from battle_city_bench.llm.replay import verify_log  # noqa: E402
from battle_city_bench.llm.run import run_episode  # noqa: E402

# P1 starts at row 24, col 8, facing up, on stage 1; the bottom row is open to the left.
ORDERS = [("left", 2.0), ("left", 0.4), ("right", 1.2), ("face_up", None), ("up", 1.5)]


class Measured:
    """Answers ORDERS in turn, after delay_s; records every prompt it is shown."""

    model, provider = "measured", "none"

    def __init__(self, delay_s=0.0):
        self.delay_s, self.prompts = delay_s, []

    def decide(self, system, user):
        self.prompts.append(user)
        time.sleep(self.delay_s)
        move, cells = ORDERS[(len(self.prompts) - 1) % len(ORDERS)]
        return Decision(move, False, f"plan {len(self.prompts)}", cells=cells, latency_s=self.delay_s)


def turns(log):
    return [r for r in map(json.loads, log.read_text().splitlines()) if r["type"] == "turn"]


class ReplyTest(unittest.TestCase):
    def test_cells_is_an_optional_positive_number(self):
        reply = {"plan": "p", "move": "right", "fire": False}
        self.assertEqual(parse_reply(json.dumps({**reply, "cells": 0.8}))[3], 0.8)
        self.assertEqual(parse_reply(json.dumps({**reply, "cells": 7}))[3], 7.0)
        self.assertIsNone(parse_reply(json.dumps({**reply, "cells": None}))[3])
        self.assertIsNone(parse_reply(json.dumps(reply))[3])  # servers without the schema may leave it out
        self.assertIsNone(parse_reply(json.dumps({**reply, "move": "face_up", "cells": 2}))[3])
        for bad in (0, -1, True, "2"):
            with self.assertRaises(ValueError):
                parse_reply(json.dumps({**reply, "cells": bad}))
        self.assertIn("cells", RESPONSE_SCHEMA["required"])

    def test_to_env_action(self):
        self.assertEqual(to_env_action("right", True, 0.8), {"move": "right", "fire": True, "distance": 6.4})
        self.assertEqual(to_env_action("right", True), {"move": "right", "fire": True})
        self.assertEqual(to_env_action("face_up", False, 2.0), {"move": "stop", "face": "up", "fire": False})

    def test_the_rules_explain_cells_in_each_mode(self):
        self.assertIn('"cells": a number or null', build_rules(30))
        self.assertIn("In one turn you drive at most 2.8 cells", build_rules(30))
        self.assertIn("If your next answer takes effect before the tank gets there, it replaces the order",
                      build_rules(30, realtime=True, while_thinking="hold"))
        self.assertIn("Your order lasts only 30 frames, which is 2.8 cells of driving",
                      build_rules(30, realtime=True, while_thinking="stop"))


class TurnModeTest(unittest.TestCase):
    def test_the_tank_stops_where_it_was_told_and_the_log_replays(self):
        log = Path(tempfile.mkdtemp()) / "run.jsonl"
        player = Measured()
        run_episode(player, stage="1", seed=1, decision_ticks=30, log_path=log, max_turns=5, progress_every=0)
        records = turns(log)
        self.assertEqual(records[0]["action"], {"move": "left", "fire": False, "distance": 16.0})
        self.assertEqual(records[0]["decision"]["cells"], 2.0)
        self.assertIn("turn 1: left 2 cells -> turned, then moved 2.0 cells left and stopped there, as you asked",
                      player.prompts[1])
        self.assertIn("turn 2: left 0.4 cells -> moved 0.4 cells left and stopped there, as you asked", player.prompts[2])
        self.assertIn("turn 3: right 1.2 cells -> turned, then moved 1.2 cells right and stopped there, as you asked",
                      player.prompts[3])
        xs = [64] + [r["after"]["p1"][0] for r in records[:3]]
        driven = [abs(b - a) for a, b in zip(xs, xs[1:])]
        for got, asked in zip(driven, [16, 3.2, 9.6]):
            self.assertLessEqual(abs(got - asked), 0.375)  # within half a frame's travel (0.75 px), as the rules say
        self.assertEqual(verify_log(log), [])

    def test_a_drive_longer_than_a_turn_says_how_far_it_got(self):
        global ORDERS
        saved, ORDERS = ORDERS, [("up", 5.0)]
        try:
            player = Measured()
            run_episode(player, stage="1", seed=1, decision_ticks=30, max_turns=2, progress_every=0)
        finally:
            ORDERS = saved
        self.assertIn("turn 1: up 5 cells -> moved 2.8 of the 5 cells up you asked for", player.prompts[1])


class RealTimeTest(unittest.TestCase):
    def test_the_tank_stops_while_the_model_thinks_and_the_log_replays(self):
        log = Path(tempfile.mkdtemp()) / "run.jsonl"
        player = Measured(delay_s=0.1)
        run_realtime_episode(player, stage="1", seed=1, speed=10, max_turns=5, log_path=log, progress_every=0)
        # Each question is asked as the previous answer lands, so the tank has only just set off.
        self.assertRegex(player.prompts[1], r"Right now your tank is doing: left 2 cells \(your order from turn 1; it drives "
                                            r"[12]\.\d more cells, then stands still, facing left\)")
        # About 60 frames pass per answer at 10x, far more than 2 cells take, so it stopped long before answer 2.
        self.assertIn("turn 1: left 2 cells -> turned, then moved 2.0 cells left and stopped there, as you asked",
                      player.prompts[2])
        self.assertEqual(replay_log(log), [])


if __name__ == "__main__":
    unittest.main()
