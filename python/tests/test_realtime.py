"""Tests of real-time mode with stand-in players that take a fixed time to answer: no API needed.

    python -m unittest discover -s python/tests
"""

import json
import re
import sys
import tempfile
import threading
import time
import unittest
from pathlib import Path
from unittest.mock import patch

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from battle_city_bench.llm import prompt  # noqa: E402
from battle_city_bench.llm.claude import Decision  # noqa: E402
from battle_city_bench.llm.prompt import TOTAL_ENEMIES, build_rules, build_rules_without_advice  # noqa: E402
from battle_city_bench.llm.realtime import replay_log, run_realtime_episode  # noqa: E402

# Safe from the start position on stage 1 (firing right or down from there hits your own eagle).
MOVES = ["up", "left", "face_up", "up"]


class SlowPlayer:
    """Answers after delay_s; reply number `bad` is unusable, and reply number `crash` raises."""

    model, provider = "slow", "none"

    def __init__(self, delay_s, bad=None, crash=None):
        self.delay_s, self.bad, self.crash = delay_s, bad, crash
        self.calls, self.prompts = 0, []

    def decide(self, system, user):
        self.calls += 1
        self.prompts.append(user)
        time.sleep(self.delay_s)
        if self.calls == self.crash:
            raise ConnectionError("network down")
        if self.calls == self.bad:
            return Decision(None, None, "", error="reply is not JSON", latency_s=self.delay_s)
        return Decision(MOVES[(self.calls - 1) % len(MOVES)], True, f"plan {self.calls}", latency_s=self.delay_s)


def play(player, **kwargs):
    log = Path(tempfile.mkdtemp()) / "run.jsonl"
    summary = run_realtime_episode(player, log_path=log, progress_every=0, **kwargs)
    records = [json.loads(line) for line in log.read_text().splitlines()]
    return summary, records, log


class RealtimeTest(unittest.TestCase):
    def test_the_game_keeps_running_while_the_model_thinks(self):
        # 0.25 s per answer at 10x speed is about 150 frames of game time per answer.
        summary, records, _ = play(SlowPlayer(0.25), speed=10, max_turns=4)
        turns = [r for r in records if r["type"] == "turn"]
        self.assertEqual((summary["result"], summary["turns"]), ("turn_limit", 4))
        for turn in turns:
            waited = turn["tick"] - turn["asked_tick"]
            self.assertGreaterEqual(waited, 140, turn)   # the answer cannot land before its time is up
            self.assertLess(waited, 400, turn)           # and the loop is not starved
        # The game clock follows the wall clock: about 600 frames per second of real time.
        self.assertGreater(summary["end_tick"] - turns[0]["asked_tick"], 500)
        self.assertEqual(summary["mode"], "realtime")

    def test_each_answer_takes_effect_at_the_frame_it_arrives(self):
        summary, records, log = play(SlowPlayer(0.05), speed=10, max_turns=5)
        inputs = [r for r in records if r["type"] == "input"]
        turns = {r["turn"]: r for r in records if r["type"] == "turn"}
        self.assertEqual([r["source"] for r in inputs], ["model"] * 5)
        for record in inputs:
            self.assertEqual(record["tick"], turns[record["turn"]]["tick"])
            self.assertEqual(record["action"], turns[record["turn"]]["action"])
        self.assertEqual(replay_log(log), [])

    def test_hold_keeps_the_keys_and_stop_releases_them_after_decision_ticks(self):
        _, held, _ = play(SlowPlayer(0.05), speed=10, max_turns=3, while_thinking="hold")
        self.assertNotIn("release", [r["source"] for r in held if r["type"] == "input"])

        _, records, log = play(SlowPlayer(0.05), speed=10, max_turns=3, while_thinking="stop", decision_ticks=12)
        inputs = [r for r in records if r["type"] == "input"]
        models = [r for r in inputs if r["source"] == "model"]
        releases = [r for r in inputs if r["source"] == "release"]
        self.assertEqual(len(releases), 2)  # after the last answer the run ends before the release is due
        for order, release in zip(models, releases):
            self.assertEqual(release["tick"], order["tick"] + 12)
            self.assertEqual(release["action"], {"move": "stop", "fire": False})
        self.assertEqual(replay_log(log), [])

    def test_unusable_reply_keeps_the_keys_and_is_remembered(self):
        player = SlowPlayer(0.05, bad=2)
        summary, records, log = play(player, speed=10, max_turns=4)
        self.assertEqual(summary["invalid_replies"], 1)
        bad = next(r for r in records if r["type"] == "turn" and r["turn"] == 2)
        self.assertIsNone(bad["action"])
        self.assertNotIn(2, [r["turn"] for r in records if r["type"] == "input"])
        self.assertIn("turn 2: YOUR REPLY WAS UNUSABLE", player.prompts[2])
        self.assertEqual(replay_log(log), [])

    def test_prompt_says_the_game_runs_on_and_how_long_a_turn_is(self):
        player = SlowPlayer(0.1)
        play(player, speed=10, max_turns=3)
        self.assertIn("This is your first answer; assume it takes about 2 s", player.prompts[0])
        self.assertIn("so the game will be about 1200 frames (20.0 s of game time) further on", player.prompts[0])
        # After answers come in, the estimate is measured: 0.1 s at 10x is about 60 frames.
        self.assertRegex(player.prompts[2], r"answers took about 0\.1 s of real time, so the game will be about \d+ frames")
        self.assertIn("Right now your tank is doing: up + fire (your order from turn 1; it keeps doing this until your "
                      "answer takes effect)", player.prompts[1])

    def test_noadvice_rules_differ_from_v12_only_by_the_listed_edits(self):
        v12, bare = build_rules(30, realtime=True), build_rules_without_advice(30)
        for advice in ("hunter", "Hunt;", "don't wait", "Standing still", "wastes the stage", "and fire.", "Keep your gun ready",
                       "Fire when your first hit", "far wall", "just when an enemy"):
            self.assertIn(advice, v12)
            self.assertNotIn(advice, bare)
        self.assertEqual(bare.count("\n"), v12.count("\n"))
        # Line by line: only the three lines of the edits differ, and every other line is v1.2's word for word.
        changed = [(a, b) for a, b in zip(v12.split("\n"), bare.split("\n")) if a != b]
        self.assertEqual([a[:12] for a, _ in changed], ["You win by d", "2. Hunt; don", "5. Keep your"])
        self.assertEqual(changed[0][1], "You win by destroying enemies, and you lose if they reach the eagle.")
        self.assertEqual(changed[1][1], f"2. Destroy them all. The stage is won only when all {TOTAL_ENEMIES} enemies are destroyed "
                                        "before the time limit, and every enemy left alive will sooner or later go for the eagle. "
                                        "WHERE TO SHOOT FROM lists the nearest spots from which your first hit is an enemy.")
        self.assertEqual(changed[2][1], "5. Your gun. You have one bullet at a time (two with 2 stars), and a bullet in flight "
                                        "keeps your gun busy until it lands.")
        # Turn-mode rules and the default real-time rules still carry the advice: the locked prompt is untouched.
        self.assertIn("2. Hunt; don't wait.", build_rules(30))

    def test_a_change_to_v12_stops_the_noadvice_rules(self):
        with patch.object(prompt, "build_rules", return_value="the text moved on"):
            with self.assertRaisesRegex(ValueError, "doesn't apply exactly once"):
                build_rules_without_advice(30)

    def test_a_noadvice_game_logs_its_version_and_replays(self):
        player = SlowPlayer(0.1)
        summary, records, log = play(player, speed=10, max_turns=3, noadvice=True)
        self.assertEqual(records[0]["prompt_version"], "1.2-noadvice")
        self.assertEqual(records[0]["system"], build_rules_without_advice(12, speed=10))
        self.assertEqual(replay_log(log), [])
        with self.assertRaises(ValueError):  # one player
            run_realtime_episode(SlowPlayer(0.1), max_turns=1, teammate="autopilot", noadvice=True, progress_every=0)
        v12 = play(SlowPlayer(0.1), speed=10, max_turns=1)[1][0]
        self.assertNotIn("prompt_version", v12)
        self.assertEqual(v12["system"], build_rules(12, realtime=True, speed=10))

    def test_look_ahead_projects_the_order_for_as_long_as_it_lasts(self):
        # Turn 2 is asked as turn 1's "up" lands. With "hold" the tank drives up until the next answer
        # (about 60 frames at 10x); with "stop" only until the order's 12 frames run out.
        def projected(while_thinking):
            player = SlowPlayer(0.1)
            play(player, speed=10, max_turns=3, while_thinking=while_thinking, decision_ticks=12)
            text = player.prompts[1]
            self.assertIn("COULD LINE UP WITH YOU SOON", text)
            if while_thinking == "stop":
                self.assertRegex(text, r"up \+ fire \(your order from turn 1; for \d+ more frames?, then it stands still and holds its fire\)")
            you = float(re.search(r"YOU \(P1\): row ([\d.]+)", text).group(1))
            to = float(re.search(r"Your tank keeps driving up: by then it will be at about row ([\d.]+), col 8\.0", text).group(1))
            return you - to

        hold, stop = projected("hold"), projected("stop")
        self.assertLessEqual(stop, 12 * 0.75 / 8 + 0.05)  # 12 frames at 0.75 px per frame
        self.assertGreater(hold, 2 * stop)

    def test_api_error_ends_the_run(self):
        summary, records, _ = play(SlowPlayer(0.02, crash=2), speed=10, max_turns=5)
        self.assertEqual(summary["result"], "error")
        self.assertIn("network down", summary["api_error"])
        self.assertEqual(records[-2]["type"], "error")

    def test_an_answer_still_on_its_way_when_the_game_ends_is_counted_with_its_cost(self):
        class Priced(SlowPlayer):
            model = "claude-haiku-5-5"

            def decide(self, system, user):
                d = super().decide(system, user)
                d.model, d.usage = self.model, {"input_tokens": 1000, "output_tokens": 100}
                return d

        # 0.4 s an answer at 10x speed; the game ends at 1.0 s of game time (0.1 s of wall clock), so the first
        # answer is still on its way: it is waited for, not applied, and its cost is reported apart.
        summary, records, log = play(Priced(0.4), speed=10, max_seconds=1.0)
        self.assertEqual((summary["turns"], summary["late_answers"], summary["late_unfinished"]), (0, 1, 0))
        self.assertGreater(summary["late_cost_usd"], 0)
        self.assertEqual(replay_log(log), [])

    def test_no_threads_are_left_behind(self):
        before = threading.active_count()
        play(SlowPlayer(0.02), speed=10, max_turns=2)
        time.sleep(0.1)
        self.assertLessEqual(threading.active_count(), before)


if __name__ == "__main__":
    unittest.main()
