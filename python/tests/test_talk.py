"""Prompt 1.2-talk (two LLM teammates who talk) and the Claude Code command-line player. No model is called.

    python -m unittest python/tests/test_talk.py
"""

import json
import os
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path
from types import SimpleNamespace

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from battle_city_bench.llm.claude_cli import KEY_VARIABLES, ClaudeCLIPlayer, call_environment  # noqa: E402
from battle_city_bench.llm.prompt import (  # noqa: E402
    RESPONSE_SCHEMA, TALK_MAX_CHARS, TALK_SCHEMA, TALK_SHOWN, add_talk, build_rules, build_rules_talk, clean_message,
    talk_block, talk_edits)
from battle_city_bench.llm.replay import verify_log  # noqa: E402
from battle_city_bench.llm.run import IdlePlayer, TalkingIdlePlayer, message_of, run_episode  # noqa: E402
from battle_city_bench.llm.claude import Decision  # noqa: E402

TICKS = 30


class TalkRulesTest(unittest.TestCase):
    def test_only_the_four_edits_differ_from_v12(self):
        for slot in (0, 1):
            talk = build_rules_talk(TICKS, slot)
            back = talk
            for old, new in talk_edits(TICKS):
                self.assertEqual(back.count(new), 1)
                back = back.replace(new, old)
            self.assertEqual(back, build_rules(TICKS, two_players=True, slot=slot))

    def test_states_talking_and_the_answer_field(self):
        talk = build_rules_talk(TICKS, 0)
        self.assertNotIn("You cannot talk", talk)
        self.assertIn("You can talk to each other", talk)
        self.assertIn("one turn (500 ms of game time) later", talk)
        self.assertIn('"message": "..."', talk)
        self.assertIn(f"- TEAM TALK: the last {TALK_SHOWN} messages", talk)

    def test_schema_adds_a_required_message(self):
        self.assertEqual(TALK_SCHEMA["properties"]["message"], {"type": "string"})
        self.assertIn("message", TALK_SCHEMA["required"])
        self.assertNotIn("message", RESPONSE_SCHEMA["properties"])  # v1.2's format is untouched


class TalkBlockTest(unittest.TestCase):
    def test_nothing_yet(self):
        self.assertEqual(talk_block([], 0), "TEAM TALK: nothing said yet.")

    def test_labels_and_order(self):
        said = [(1, 0, "I take B."), (1, 1, "Guarding the eagle."), (2, 0, "B is down.")]
        self.assertEqual(talk_block(said, 0), 'TEAM TALK (oldest first):\n  turn 1, you: "I take B."\n'
                                              '  turn 1, teammate: "Guarding the eagle."\n  turn 2, you: "B is down."')
        self.assertIn('turn 1, teammate: "I take B."', talk_block(said, 1))

    def test_last_ones_only_and_silence_skipped(self):
        said = [(t, t % 2, f"m{t}") for t in range(1, 11)] + [(11, 0, "")]
        block = talk_block(said, 0)
        self.assertEqual(block.count("\n  turn "), TALK_SHOWN)
        self.assertIn('"m10"', block)
        self.assertNotIn('"m4"', block)

    def test_clean_message(self):
        self.assertEqual(clean_message("  two\nlines \t here "), "two lines here")
        self.assertEqual(len(clean_message("x" * 1000)), TALK_MAX_CHARS)
        self.assertEqual(clean_message(None), "")
        self.assertEqual(clean_message(7), "")

    def test_add_talk_goes_before_the_closing_line(self):
        text = "YOUR PLAN FROM LAST TURN: (none yet)\n\nChoose your action for the next turn."
        self.assertEqual(add_talk(text, "TEAM TALK: nothing said yet."),
                         "YOUR PLAN FROM LAST TURN: (none yet)\nTEAM TALK: nothing said yet.\n\nChoose your action for the next turn.")
        with self.assertRaises(ValueError):
            add_talk("no closing line", "TEAM TALK: nothing said yet.")

    def test_message_of(self):
        self.assertEqual(message_of(Decision("stop", False, "p", raw=json.dumps({"message": " hi  there "}))), "hi there")
        self.assertEqual(message_of(Decision(None, None, "", error="bad", raw=json.dumps({"message": "x"}))), "")
        self.assertEqual(message_of(Decision("stop", False, "p", raw="not json")), "")


class TalkEpisodeTest(unittest.TestCase):
    def play(self, turns: int = 3):
        folder = Path(tempfile.mkdtemp())
        log = folder / "talk.jsonl"
        summary = run_episode(TalkingIdlePlayer("P1"), p2=TalkingIdlePlayer("P2"), stage="1", seed=6, decision_ticks=TICKS,
                              max_seconds=180, log_path=log, max_turns=turns, progress_every=0, talk=True)
        records = [json.loads(line) for line in log.read_text().splitlines()]
        return summary, records, log

    def test_messages_arrive_one_turn_later_for_both(self):
        _, records, _ = self.play()
        config = records[0]
        self.assertEqual((config["prompt_version"], config["talk"]), ("1.2-talk", True))
        self.assertEqual(config["system"], build_rules_talk(TICKS, 0))
        self.assertEqual(config["p2_system"], build_rules_talk(TICKS, 1))
        turns = [r for r in records if r["type"] == "turn"]
        self.assertIn("TEAM TALK: nothing said yet.", turns[0]["prompt"])
        self.assertIn("TEAM TALK: nothing said yet.", turns[0]["p2"]["prompt"])
        p1, p2 = turns[1]["prompt"], turns[1]["p2"]["prompt"]
        self.assertIn('turn 1, you: "P1 holding, answer 1."', p1)
        self.assertIn('turn 1, teammate: "P2 holding, answer 1."', p1)
        self.assertIn('turn 1, you: "P2 holding, answer 1."', p2)
        self.assertIn('turn 1, teammate: "P1 holding, answer 1."', p2)
        self.assertNotIn("answer 2", p1 + p2)  # this turn's messages arrive next turn
        self.assertEqual((turns[1]["message"], turns[1]["p2"]["message"]), ("P1 holding, answer 2.", "P2 holding, answer 2."))

    def test_the_log_replays(self):
        _, _, log = self.play()
        self.assertEqual(verify_log(log), [])

    def test_needs_two_players_that_take_the_format(self):
        with self.assertRaises(ValueError):
            run_episode(TalkingIdlePlayer("P1"), stage="1", seed=6, decision_ticks=TICKS, max_turns=1, talk=True)
        with self.assertRaises(ValueError):
            run_episode(IdlePlayer(), p2=IdlePlayer(), stage="1", seed=6, decision_ticks=TICKS, max_turns=1, talk=True)


SUCCESS = {"type": "result", "subtype": "success", "is_error": False, "stop_reason": "tool_use",
           "structured_output": {"plan": "Go up.", "move": "up", "fire": False, "cells": 6, "then_face": None, "message": "On my way."},
           "usage": {"input_tokens": 2, "output_tokens": 500, "cache_read_input_tokens": 7000, "cache_creation_input_tokens": 0},
           "modelUsage": {"claude-haiku-5-5": {}}}
LIMIT = {"type": "result", "subtype": "success", "is_error": True, "api_error_status": 429, "result": "rate limited"}


class FakeRunner:
    def __init__(self, outputs):
        self.outputs = list(outputs)
        self.calls = []

    def __call__(self, cmd, **kwargs):
        self.calls.append((cmd, kwargs))
        out = self.outputs.pop(0)
        return SimpleNamespace(stdout=out if isinstance(out, str) else json.dumps(out), returncode=0)


class ClaudeCLIPlayerTest(unittest.TestCase):
    def setUp(self):
        folder = Path(tempfile.mkdtemp())
        self.token = folder / "token"
        self.token.write_text("test-token-value\n")
        self.saved = {k: os.environ.get(k) for k in ("CLAUDE_CLI_TOKEN_FILE", "ANTHROPIC_API_KEY", "CLAUDE_CLI_PATH")}
        os.environ["CLAUDE_CLI_TOKEN_FILE"] = str(self.token)
        os.environ["ANTHROPIC_API_KEY"] = "must-not-reach-the-call"
        os.environ["CLAUDE_CLI_PATH"] = "/bin/false"

    def tearDown(self):
        for k, v in self.saved.items():
            if v is None:
                os.environ.pop(k, None)
            else:
                os.environ[k] = v

    def test_a_good_answer(self):
        runner = FakeRunner([SUCCESS])
        player = ClaudeCLIPlayer(runner=runner, sleep=lambda s: None)
        player.schema = TALK_SCHEMA
        d = player.decide("RULES", "TURN")
        self.assertEqual((d.move, d.fire, d.plan, d.cells, d.error), ("up", False, "Go up.", 6.0, None))
        self.assertEqual(message_of(d), "On my way.")
        self.assertEqual(d.model, "claude-haiku-5-5")
        self.assertEqual(d.usage["cache_read_input_tokens"], 7000)
        cmd, kwargs = runner.calls[0]
        self.assertEqual(cmd[:7], ["/bin/false", "-p", "--safe-mode", "--model", "claude-haiku-5-5", "--effort", "medium"])
        self.assertEqual(cmd[cmd.index("--tools") + 1], "")
        self.assertEqual(json.loads(cmd[cmd.index("--json-schema") + 1]), TALK_SCHEMA)
        self.assertEqual(Path(cmd[cmd.index("--system-prompt-file") + 1]).read_text(), "RULES")
        self.assertEqual(kwargs["input"], "TURN")
        env = kwargs["env"]
        self.assertEqual(env["CLAUDE_CODE_OAUTH_TOKEN"], "test-token-value")
        for name in KEY_VARIABLES:
            self.assertNotIn(name, env)
        self.assertEqual(sorted(Path(kwargs["cwd"]).iterdir()), [])  # an empty working folder

    def test_waits_out_a_limit(self):
        waits = []
        player = ClaudeCLIPlayer(runner=FakeRunner([LIMIT, SUCCESS]), sleep=waits.append)
        d = player.decide("RULES", "TURN")
        self.assertIsNone(d.error)
        self.assertEqual((d.retries, len(waits)), (1, 1))

    def test_gives_up_on_garbage(self):
        player = ClaudeCLIPlayer(runner=FakeRunner(["not json"] * 20), sleep=lambda s: None)
        d = player.decide("RULES", "TURN")
        self.assertIsNotNone(d.error)
        self.assertNotIn("test-token-value", d.error)

    def test_environment_without_a_token_file(self):
        env = call_environment({"PATH": "/bin", "ANTHROPIC_API_KEY": "x", "CLAUDE_CODE_SESSION_ID": "y", "CLAUDECODE": "1"})
        self.assertEqual(env, {"PATH": "/bin"})

    def test_a_timeout_is_retried(self):
        class Slow(FakeRunner):
            def __call__(self, cmd, **kwargs):
                if not self.calls:
                    self.calls.append(cmd)
                    raise subprocess.TimeoutExpired(cmd, 1)
                return super().__call__(cmd, **kwargs)
        player = ClaudeCLIPlayer(runner=Slow([SUCCESS]), sleep=lambda s: None)
        self.assertIsNone(player.decide("RULES", "TURN").error)


if __name__ == "__main__":
    unittest.main()
