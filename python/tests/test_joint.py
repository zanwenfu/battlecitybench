"""Prompt 1.2-joint (one model controls both tanks of a team). No model is called.

    python -m unittest python/tests/test_joint.py
"""

import json
import sys
import tempfile
import unittest
from pathlib import Path
from types import SimpleNamespace

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from battle_city_bench.llm.claude import Decision, parse_joint_as_p1, parse_joint_reply, parse_reply  # noqa: E402
from battle_city_bench.llm.claude_cli import ClaudeCLIPlayer  # noqa: E402
from battle_city_bench.llm.config import load_settings  # noqa: E402
from battle_city_bench.llm.prompt import (  # noqa: E402
    JOINT_PART_HEADS, JOINT_SCHEMA, JOINT_TURN_END, RESPONSE_SCHEMA, build_rules, build_rules_joint, joint_edits,
    joint_turn)
from battle_city_bench.llm.replay import verify_log  # noqa: E402
from battle_city_bench.llm.run import IdlePlayer, JointIdlePlayer, p2_decision, run_episode  # noqa: E402

TICKS = 30
ORDER = {"fire": False, "cells": None, "then_face": None}


def reply(p1, p2, plan="Team plan."):
    return json.dumps({"plan": plan, "p1": p1, "p2": p2})


class JointRulesTest(unittest.TestCase):
    def test_only_the_edits_differ_from_v12s_team_rules_for_p1(self):
        joint = build_rules_joint(TICKS)
        back = joint
        for old, new in joint_edits():
            self.assertEqual(back.count(new), 1, new[:60])
            back = back.replace(new, old)
        self.assertEqual(back, build_rules(TICKS, two_players=True, slot=0))

    def test_states_control_of_both_tanks_and_the_answer(self):
        joint = build_rules_joint(TICKS)
        self.assertIn("controlling both tanks of a team, P1 and P2", joint)
        self.assertIn("once as P1 sees it and once as P2 sees it, and choose one action for each tank", joint)
        self.assertIn("In P1's part of each turn, YOU is P1 and TEAMMATE is P2; in P2's part, the other way round.", joint)
        self.assertIn("P1 at row 24.0, col 8.0, P2 at row 24.0, col 16.0, facing up", joint)
        self.assertIn('"p2": {the same for P2}', joint)
        for gone in ("Another player controls P2", "You cannot talk", "see each other's plans", "(not its plans)",
                     "as tank P1.", "is you facing up"):
            self.assertNotIn(gone, joint)
        team = joint[joint.index("TEAM PLAY"):joint.index("HOW TO PLAY WELL")]
        self.assertNotIn("your teammate", team.lower())

    def test_schema_has_a_plan_and_two_orders(self):
        self.assertEqual(JOINT_SCHEMA["required"], ["plan", "p1", "p2"])
        for key in ("p1", "p2"):
            order = JOINT_SCHEMA["properties"][key]
            self.assertEqual(set(order["properties"]), set(RESPONSE_SCHEMA["properties"]) - {"plan"})
            self.assertEqual(order["required"], ["move", "fire", "cells", "then_face"])
            self.assertFalse(order["additionalProperties"])
        self.assertIn("plan", RESPONSE_SCHEMA["properties"])  # v1.2's format is untouched


class JointTurnTest(unittest.TestCase):
    def part(self, name):
        return (f"TURN 3 - {name}\nYOUR LAST TURNS:\n  turn 2: stop -> stood\nYOUR PLAN FROM LAST TURN: (none yet)"
                "\n\nChoose your action for the next turn.")

    def test_parts_then_the_plan_once_then_the_closing_line(self):
        text = joint_turn([self.part("one"), self.part("two")], "P1 hunts, P2 guards.")
        self.assertTrue(text.startswith(JOINT_PART_HEADS[0] + "\nTURN 3 - one\n"))
        self.assertIn("\n\n" + JOINT_PART_HEADS[1] + "\nTURN 3 - two\n", text)
        self.assertEqual(text.count("YOUR PLAN FROM LAST TURN:"), 1)
        self.assertEqual(text.count("Choose"), 1)
        self.assertTrue(text.endswith("\n\nYOUR PLAN FROM LAST TURN: P1 hunts, P2 guards." + JOINT_TURN_END))
        self.assertIn("(none yet)", joint_turn([self.part("one"), self.part("two")], ""))

    def test_needs_both_parts_with_their_last_lines(self):
        with self.assertRaises(ValueError):
            joint_turn([self.part("one")], "")
        with self.assertRaises(ValueError):
            joint_turn([self.part("one"), "no plan line"], "")


class JointReplyTest(unittest.TestCase):
    def test_both_orders(self):
        plan, p1, p2 = parse_joint_reply(reply({"move": "up", **ORDER, "cells": 2.5, "then_face": "left", "fire": True},
                                               {"move": "face_right", **ORDER}, plan="  Split up.  "))
        self.assertEqual(plan, "Split up.")
        self.assertEqual(p1, ("up", True, 2.5, "left"))
        self.assertEqual(p2, ("face_right", False, None, None))

    def test_orders_checked_like_one_tank_answers(self):
        # cells and then_face only with a drive, as parse_reply does
        _, _, p2 = parse_joint_reply(reply({"move": "stop", **ORDER}, {"move": "stop", **ORDER, "cells": 3, "then_face": "up"}))
        self.assertEqual(p2, ("stop", False, None, None))
        self.assertEqual(parse_reply(json.dumps({"plan": "", "move": "stop", **ORDER, "cells": 3})),
                         ("stop", False, "", None, None))

    def test_unusable_replies_name_the_tank(self):
        for text, where in ((reply({"move": "up", **ORDER}, {"move": "jump", **ORDER}), "p2:"),
                            (reply({"move": "up", **ORDER, "fire": "yes"}, {"move": "up", **ORDER}), "p1:"),
                            (json.dumps({"plan": "x", "p1": {"move": "up", **ORDER}}), "p2 is not"),
                            (json.dumps({"p1": {}, "p2": {}}), "plan"), ("[]", "not a JSON object"), ("{", "not valid JSON")):
            with self.subTest(text):
                with self.assertRaisesRegex(ValueError, where):
                    parse_joint_reply(text)

    def test_the_players_parse_carries_the_plan_and_p1s_order(self):
        text = reply({"move": "left", **ORDER}, {"move": "right", **ORDER, "fire": True}, plan="Go.")
        self.assertEqual(parse_joint_as_p1(text), ("left", False, "Go.", None, None))
        d = Decision("left", False, "Go.", raw=text, model="m", usage={"output_tokens": 9}, latency_s=2.0)
        p2 = p2_decision(d)
        self.assertEqual((p2.move, p2.fire, p2.plan, p2.model, p2.usage, p2.latency_s), ("right", True, "Go.", "m", {}, 0.0))
        bad = p2_decision(Decision(None, None, "", error="p2: move 'jump' is not one of ...", raw="{}"))
        self.assertEqual((bad.move, bad.fire, bad.error), (None, None, "p2: move 'jump' is not one of ..."))


class ScriptedJointPlayer:
    """Answers from a list of raw replies, read by the parse the runner gives it."""

    model, provider = "scripted-joint", "none"

    def __init__(self, replies):
        self.replies = list(replies)
        self.schema, self.parse, self.seen = {}, None, []

    def decide(self, system, user):
        self.seen.append(user)
        raw = self.replies.pop(0)
        try:
            move, fire, plan, cells, then_face = self.parse(raw)
        except ValueError as problem:
            return Decision(None, None, "", error=str(problem), raw=raw, usage={"output_tokens": 5})
        return Decision(move, fire, plan, raw=raw, cells=cells, then_face=then_face, usage={"output_tokens": 5})


class JointEpisodeTest(unittest.TestCase):
    def play(self, player, turns=3):
        folder = Path(tempfile.mkdtemp())
        log = folder / "joint.jsonl"
        summary = run_episode(player, stage="1", seed=7, decision_ticks=TICKS, max_seconds=180, log_path=log,
                              max_turns=turns, progress_every=0, joint=True)
        return summary, [json.loads(line) for line in log.read_text().splitlines()], log

    def test_each_tank_follows_its_own_order_and_the_log_replays(self):
        summary, records, log = self.play(JointIdlePlayer())
        config = records[0]
        self.assertEqual((config["prompt_version"], config["joint"], config["players"]), ("1.2-joint", True, ["agent", "agent"]))
        self.assertEqual(config["system"], build_rules_joint(TICKS))
        self.assertNotIn("p2_system", config)
        self.assertEqual(config["p2"]["model"], "idle-joint")
        turns = [r for r in records if r["type"] == "turn"]
        for t in turns:
            self.assertEqual(t["actions"], [{"move": "stop", "face": "left", "fire": False},
                                            {"move": "stop", "face": "right", "fire": False}])
            self.assertNotIn("prompt", t["p2"])
            self.assertEqual(t["decision"]["raw"], t["p2"]["decision"]["raw"])
        self.assertEqual(verify_log(log), [])
        self.assertEqual((summary["turns"], summary["p2"]["turns"], summary["joint"]), (3, 0, True))

    def test_the_text_shows_each_tank_its_own_turns_and_the_plan_once(self):
        _, records, _ = self.play(JointIdlePlayer())
        text = [r for r in records if r["type"] == "turn"][1]["prompt"]
        p1, p2 = text.split(JOINT_PART_HEADS[1])
        self.assertIn("YOU (P1):", p1)
        self.assertIn("TEAMMATE (P2):", p1)
        self.assertIn("YOU (P2):", p2)
        self.assertIn("TEAMMATE (P1):", p2)
        self.assertIn("turn 1: face_left -> ", p1)
        self.assertNotIn("face_right", p1)
        self.assertIn("turn 1: face_right -> ", p2)
        self.assertEqual(text.count("YOUR PLAN FROM LAST TURN:"), 1)
        self.assertIn("YOUR PLAN FROM LAST TURN: Both hold, answer 1.", text)

    def test_an_unusable_answer_stops_both_tanks_and_keeps_the_plan(self):
        good = reply({"move": "face_left", **ORDER}, {"move": "face_right", **ORDER}, plan="First plan.")
        bad = reply({"move": "up", **ORDER}, {"move": "jump", **ORDER}, plan="Second plan.")
        player = ScriptedJointPlayer([good, bad, good])
        summary, records, log = self.play(player)
        second = [r for r in records if r["type"] == "turn"][1]
        self.assertEqual(second["actions"], [{"move": "stop", "fire": False}, {"move": "stop", "fire": False}])
        self.assertIn("YOUR REPLY WAS UNUSABLE (p2: move 'jump'", second["outcome"])
        self.assertIn("YOUR REPLY WAS UNUSABLE (p2: move 'jump'", second["p2"]["outcome"])
        self.assertIn("YOUR PLAN FROM LAST TURN: First plan.", player.seen[2])  # an unusable answer keeps the last plan
        self.assertEqual(player.seen[2].count("YOUR REPLY WAS UNUSABLE"), 2)  # in both tanks' last turns
        self.assertEqual((summary["invalid_replies"], summary["p2"]["invalid_replies"]), (1, 0))
        self.assertEqual(summary["tokens"]["output_tokens"], 15)  # three calls, counted once
        self.assertEqual(summary["p2"]["tokens"]["output_tokens"], 0)
        self.assertEqual(verify_log(log), [])

    def test_needs_one_player_that_takes_the_format(self):
        with self.assertRaises(ValueError):
            run_episode(IdlePlayer(), stage="1", seed=7, decision_ticks=TICKS, max_turns=1, joint=True)
        with self.assertRaises(ValueError):
            run_episode(JointIdlePlayer(), p2=JointIdlePlayer(), stage="1", seed=7, decision_ticks=TICKS, max_turns=1,
                        joint=True)
        with self.assertRaises(ValueError):
            run_episode(JointIdlePlayer(), stage="1", seed=7, decision_ticks=TICKS, max_turns=1, joint=True, talk=True)


class JointSettingsTest(unittest.TestCase):
    def settings(self, text):
        with tempfile.NamedTemporaryFile("w", suffix=".toml", delete=False) as f:
            f.write(text)
        return load_settings(f.name, {})

    def test_one_model_only(self):
        ok = self.settings('[run]\nprompt_version = "1.2-joint"\n[p1]\nprovider = "claude-cli"\nmodel = "claude-haiku-5-5"\n')
        self.assertEqual((ok.prompt_version, ok.teammate), ("1.2-joint", None))
        with self.assertRaises(ValueError):
            self.settings('[run]\nprompt_version = "1.2-joint"\n[p1]\nprovider = "claude-cli"\n[p2]\nprovider = "claude-cli"\n')
        with self.assertRaises(ValueError):
            self.settings('[run]\nprompt_version = "1.2-joint"\nmode = "realtime"\n[p1]\nprovider = "claude-cli"\n')


SUCCESS = {"type": "result", "subtype": "success", "is_error": False, "stop_reason": "tool_use",
           "structured_output": {"plan": "Split.", "p1": {"move": "up", "fire": True, "cells": 3, "then_face": None},
                                 "p2": {"move": "left", "fire": False, "cells": None, "then_face": None}},
           "usage": {"input_tokens": 2, "output_tokens": 700, "cache_read_input_tokens": 14000, "cache_creation_input_tokens": 0},
           "modelUsage": {"claude-haiku-5-5": {}}}


class FakeRunner:
    def __init__(self, outputs):
        self.outputs, self.calls = list(outputs), []

    def __call__(self, cmd, **kwargs):
        self.calls.append((cmd, kwargs))
        return SimpleNamespace(stdout=json.dumps(self.outputs.pop(0)), returncode=0)


class JointCommandLineTest(unittest.TestCase):
    def test_the_command_line_player_asks_for_and_reads_both_orders(self):
        runner = FakeRunner([SUCCESS])
        player = ClaudeCLIPlayer(runner=runner, sleep=lambda s: None)
        player.schema, player.parse = JOINT_SCHEMA, parse_joint_as_p1
        d = player.decide("rules", "turn")
        cmd = runner.calls[0][0]
        self.assertEqual(json.loads(cmd[cmd.index("--json-schema") + 1]), JOINT_SCHEMA)
        self.assertEqual((d.move, d.fire, d.cells, d.plan, d.usage["output_tokens"]), ("up", True, 3.0, "Split.", 700))
        p2 = p2_decision(d)
        self.assertEqual((p2.move, p2.fire, p2.cells, p2.plan, p2.usage), ("left", False, None, "Split.", {}))

    def test_a_one_tank_answer_is_unusable_in_joint_mode(self):
        one = {**SUCCESS, "structured_output": {"plan": "x", "move": "up", "fire": False, "cells": None, "then_face": None}}
        player = ClaudeCLIPlayer(runner=FakeRunner([one]), sleep=lambda s: None)
        player.schema, player.parse = JOINT_SCHEMA, parse_joint_as_p1
        d = player.decide("rules", "turn")
        self.assertIsNone(d.move)
        self.assertIn("p1 is not a JSON object", d.error)


if __name__ == "__main__":
    unittest.main()
