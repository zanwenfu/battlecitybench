"""Cost estimates, the spending cap, stopping a game cleanly, and the launcher's setup check: no API needed.

    python -m unittest discover -s python/tests
"""

import contextlib
import io
import json
import os
import sys
import tempfile
import threading
import time
import unittest
from pathlib import Path
from unittest import mock

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from battle_city_bench.llm.claude import ClaudePlayer, Decision  # noqa: E402
from battle_city_bench.llm.pricing import answer_cost  # noqa: E402
from battle_city_bench.llm.realtime import replay_log, run_realtime_episode  # noqa: E402
from battle_city_bench.llm.replay import verify_log  # noqa: E402
from battle_city_bench.llm.run import IdlePlayer, main, run_episode  # noqa: E402
from battle_city_bench.llm.setup_info import key_sources, setup_info  # noqa: E402
from test_llm import GOOD, FakeClient, fake_response  # noqa: E402

HAIKU = "claude-haiku-5-5"
# fake_response's usage: 900 uncached input, 40 output and 1,800 cached input tokens, at Haiku 5.5 prices.
FAKE_TURN_COST = (900 * 0.10 + 40 * 0.50 + 1800 * 0.01) / 1_000_000
# Safe from the start position on stage 1 (firing right or down from there hits your own eagle).
MOVES = ["up", "left", "face_up", "up"]


def records(log):
    return [json.loads(line) for line in Path(log).read_text().splitlines()]


def new_log():
    return Path(tempfile.mkdtemp()) / "run.jsonl"


class Paced:
    """Answers after delay_s with Haiku-priced usage; sets `stop` on answer number `stop_on`."""

    provider = "anthropic"
    model = HAIKU

    def __init__(self, delay_s=0.0, stop=None, stop_on=None, hang_on=None):
        self.delay_s, self.stop, self.stop_on, self.hang_on = delay_s, stop, stop_on, hang_on
        self.calls = 0

    def decide(self, system, user):
        self.calls += 1
        time.sleep(10 if self.calls == self.hang_on else self.delay_s)
        if self.calls == self.stop_on:
            self.stop.set()
        usage = {"input_tokens": 900, "output_tokens": 40, "cache_read_input_tokens": 1800}
        return Decision(MOVES[(self.calls - 1) % len(MOVES)], True, f"plan {self.calls}", model=HAIKU,
                        usage=usage, latency_s=self.delay_s)


class PricingTest(unittest.TestCase):
    def test_answer_cost_counts_every_kind_of_token(self):
        usage = {"input_tokens": 1000, "output_tokens": 2000, "cache_read_input_tokens": 10_000,
                 "cache_creation_input_tokens": 4000}
        expected = (1000 * 0.10 + 2000 * 0.50 + 10_000 * 0.01 + 4000 * 0.125) / 1_000_000
        self.assertAlmostEqual(answer_cost(HAIKU, usage), expected)

    def test_served_ids_with_a_suffix_and_unknown_models(self):
        usage = {"output_tokens": 1_000_000}
        self.assertAlmostEqual(answer_cost("claude-opus-5-5-20261001", usage), 20.0)
        self.assertAlmostEqual(answer_cost("some-served-id", usage, fallback_model="claude-sonnet-5-5"), 10.0)
        self.assertIsNone(answer_cost("gpt-something", usage))


class CostTest(unittest.TestCase):
    def test_turn_mode_logs_each_answers_cost_and_stops_at_the_cap(self):
        log = new_log()
        player = ClaudePlayer(model=HAIKU, client=FakeClient(fake_response(GOOD, model=HAIKU)))
        summary = run_episode(player, stage="1", seed=1, log_path=log, max_cost_usd=4.5 * FAKE_TURN_COST,
                              max_turns=50, progress_every=0)
        self.assertEqual((summary["result"], summary["turns"]), ("cost_limit", 5))
        self.assertAlmostEqual(summary["cost_usd"], 5 * FAKE_TURN_COST)
        self.assertAlmostEqual(summary["total_cost_usd"], 5 * FAKE_TURN_COST)
        for turn in (r for r in records(log) if r["type"] == "turn"):
            self.assertAlmostEqual(turn["cost_usd"], FAKE_TURN_COST)
        self.assertEqual(verify_log(log), [])

    def test_realtime_stops_at_the_cap(self):
        log = new_log()
        summary = run_realtime_episode(Paced(0.02), speed=10, log_path=log, max_cost_usd=2.5 * FAKE_TURN_COST,
                                       max_turns=50, progress_every=0)
        self.assertEqual((summary["result"], summary["turns"]), ("cost_limit", 3))
        self.assertAlmostEqual(summary["total_cost_usd"], 3 * FAKE_TURN_COST)
        self.assertEqual(replay_log(log), [])

    def test_unknown_prices_show_as_unknown_and_never_trip_the_cap(self):
        summary = run_episode(IdlePlayer(), stage="1", seed=1, max_cost_usd=0.000001, max_turns=3, progress_every=0)
        self.assertEqual(summary["result"], "turn_limit")
        self.assertIsNone(summary["cost_usd"])
        self.assertIsNone(summary["total_cost_usd"])


class StopTest(unittest.TestCase):
    def test_turn_mode_stops_between_turns_and_the_log_still_replays(self):
        stop, log = threading.Event(), new_log()
        summary = run_episode(Paced(stop=stop, stop_on=3), stage="1", seed=1, log_path=log, stop=stop,
                              max_turns=50, progress_every=0)
        self.assertEqual((summary["result"], summary["turns"]), ("stopped", 3))
        self.assertEqual(records(log)[-1]["type"], "summary")
        self.assertEqual(verify_log(log), [])

    def test_turn_mode_stops_while_waiting_for_a_slow_model(self):
        stop, log = threading.Event(), new_log()
        threading.Timer(0.5, stop.set).start()
        started = time.monotonic()
        summary = run_episode(Paced(hang_on=2), stage="1", seed=1, log_path=log, stop=stop, progress_every=0)
        self.assertLess(time.monotonic() - started, 5)
        self.assertEqual((summary["result"], summary["turns"]), ("stopped", 1))
        self.assertEqual(verify_log(log), [])

    def test_realtime_stops_cleanly(self):
        stop, log = threading.Event(), new_log()
        threading.Timer(0.6, stop.set).start()
        summary = run_realtime_episode(Paced(0.05), speed=10, log_path=log, stop=stop, max_turns=500,
                                       progress_every=0)
        self.assertEqual(summary["result"], "stopped")
        self.assertGreater(summary["turns"], 2)
        self.assertEqual(replay_log(log), [])


class CommandLineTest(unittest.TestCase):
    def test_log_name(self):
        out = tempfile.mkdtemp()
        with contextlib.redirect_stdout(io.StringIO()), contextlib.redirect_stderr(io.StringIO()):
            self.assertEqual(main(["--dry-run", "--max-turns", "2", "--out", out, "--log-name", "my-run.jsonl"]), 0)
            self.assertEqual(main(["--dry-run", "--out", out, "--log-name", "../escape.jsonl"]), 2)
        self.assertEqual([p.name for p in Path(out).iterdir()], ["my-run.jsonl"])
        self.assertEqual(records(Path(out) / "my-run.jsonl")[-1]["result"], "turn_limit")

    def test_series_tag(self):
        # The launcher's games in a row: each log says which series it belongs to and its place in it.
        out = tempfile.mkdtemp()
        with contextlib.redirect_stdout(io.StringIO()), contextlib.redirect_stderr(io.StringIO()):
            self.assertEqual(main(["--dry-run", "--max-turns", "2", "--out", out, "--log-name", "a.jsonl",
                                   "--series", "20261101T050000Z-ab12:2:3"]), 0)
            for bad in ("x:4:3", "x:0:3", "x:1:101", "has space:1:2", "x:1"):
                with self.assertRaises(SystemExit) as stop:
                    main(["--dry-run", "--out", out, "--series", bad])
                self.assertEqual(stop.exception.code, 2)
        self.assertEqual(records(Path(out) / "a.jsonl")[0]["series"], {"id": "20261101T050000Z-ab12", "game": 2, "games": 3})
        self.assertEqual([p.name for p in Path(out).iterdir()], ["a.jsonl"])


class SetupInfoTest(unittest.TestCase):
    def test_key_sources_follow_the_runner(self):
        folder = Path(tempfile.mkdtemp())
        (folder / ".env").write_text("ANTHROPIC_API_KEY=from-file\nOPENAI_API_KEY=\nSHADOWED=file\n")
        environ = {"SHADOWED": "shell-value", "EMPTY_IN_SHELL": ""}
        sources = key_sources(["ANTHROPIC_API_KEY", "OPENAI_API_KEY", "SHADOWED", "EMPTY_IN_SHELL", "NOWHERE"],
                              [folder / ".env", folder / "missing.env"], environ)
        self.assertEqual(sources, {"ANTHROPIC_API_KEY": ".env", "OPENAI_API_KEY": None, "SHADOWED": "shell",
                                   "EMPTY_IN_SHELL": None, "NOWHERE": None})

    def test_reports_names_never_values(self):
        with mock.patch.dict(os.environ, {"MY_ROUTER_KEY": "sekrit-value-123"}):
            info = setup_info(["MY_ROUTER_KEY", "not a name"])
        self.assertEqual(info["keys"]["MY_ROUTER_KEY"], "shell")
        self.assertNotIn("not a name", info["keys"])
        self.assertNotIn("sekrit-value-123", json.dumps(info))
        haiku = next(m for m in info["models"] if m["model"] == HAIKU)
        self.assertEqual(haiku["price"]["output"], 0.50)
        self.assertEqual(set(info["packages"]), {"anthropic", "openai"})


if __name__ == "__main__":
    unittest.main()
