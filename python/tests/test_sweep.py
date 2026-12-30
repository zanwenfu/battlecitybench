"""The sweep tool: confidence intervals, and a free sweep of stand-in games end to end."""

import os
import tempfile
import unittest
from unittest import mock
from pathlib import Path

from battle_city_bench.llm import sweep


class SweepTest(unittest.TestCase):
    def test_openai_games_pass_the_effort_as_reasoning_effort(self):
        import argparse
        from battle_city_bench.llm.config import load_settings
        from battle_city_bench.llm.players import make_player
        args = argparse.Namespace(mode="turn", decision_ticks=30, max_seconds=180, provider="openai", model="gpt-6-luna",
                                  effort="medium", base_url=None, api_key_env=None, turn_lookahead=False, max_output_tokens=None)
        with tempfile.TemporaryDirectory() as tmp:
            path = Path(tmp) / "game.toml"
            path.write_text(sweep._toml(5, 6, args, 1.0))
            settings = load_settings(path)
            spec = settings.p1
            self.assertEqual((spec.provider, spec.model, spec.options["params"]), ("openai", "gpt-6-luna", {"reasoning_effort": "medium"}))
            # Building the client needs some key; the test only builds the request and sends nothing.
            with mock.patch.dict(os.environ, {"OPENAI_API_KEY": "test-key-not-real"}):
                self.assertEqual(make_player(spec).request("rules", "turn")["reasoning_effort"], "medium")
            self.assertFalse(settings.turn_lookahead)
            # Through Bedrock's OpenAI-compatible endpoint, with its own key variable; and v1.3a's look-ahead on.
            args.base_url, args.api_key_env, args.turn_lookahead = "https://bedrock.example/openai/v1", "AWS_BEARER_TOKEN_BEDROCK", True
            args.max_output_tokens = 4096
            path.write_text(sweep._toml(5, 6, args, 1.0))
            settings = load_settings(path)
            self.assertEqual(settings.p1.options["params"], {"reasoning_effort": "medium", "max_completion_tokens": 4096})
            self.assertEqual((settings.p1.options["base_url"], settings.p1.options["api_key_env"], settings.turn_lookahead),
                             ("https://bedrock.example/openai/v1", "AWS_BEARER_TOKEN_BEDROCK", True))
            self.assertNotIn("cache_rules", settings.p1.options)
            args.cache_rules = True  # after the endpoint, and in the seat's table rather than its params
            path.write_text(sweep._toml(5, 6, args, 1.0))
            self.assertIs(load_settings(path).p1.options["cache_rules"], True)
            with mock.patch.dict(os.environ, {"AWS_BEARER_TOKEN_BEDROCK": "test-key-not-real"}):
                self.assertTrue(make_player(load_settings(path).p1).cache_rules)
            args.cache_rules = False
            args.base_url, args.api_key_env, args.turn_lookahead = None, None, False
            # "default" sends no effort at all.
            args.effort = "default"
            path.write_text(sweep._toml(5, 6, args, 1.0))
            self.assertNotIn("reasoning_effort", load_settings(path).p1.options["params"])
            args.effort = "medium"
            args.provider, args.model = "anthropic", "claude-haiku-5-5"
            path.write_text(sweep._toml(5, 6, args, 1.0))
            spec = load_settings(path).p1
            self.assertEqual((spec.options["effort"], spec.options["thinking_summary"]), ("medium", True))
            self.assertNotIn("base_url", spec.options)
            # Claude through Bedrock's Anthropic route: the same model name and settings, plus the endpoint and its key.
            args.base_url, args.api_key_env = "https://bedrock-runtime.us-east-1.amazonaws.com/anthropic", "AWS_BEARER_TOKEN_BEDROCK"
            path.write_text(sweep._toml(5, 6, args, 1.0))
            spec = load_settings(path).p1
            self.assertEqual((spec.model, spec.options["effort"], spec.options["base_url"], spec.options["api_key_env"]),
                             ("claude-haiku-5-5", "medium", args.base_url, "AWS_BEARER_TOKEN_BEDROCK"))
            with mock.patch.dict(os.environ, {"AWS_BEARER_TOKEN_BEDROCK": "test-key-not-real"}):
                self.assertEqual(make_player(spec).request("rules", "turn")["model"], "global.anthropic.claude-haiku-5-5")

    def test_intervals(self):
        lo, hi = sweep.wilson(3, 5)
        self.assertAlmostEqual(lo, 0.231, places=3)
        self.assertAlmostEqual(hi, 0.882, places=3)
        self.assertEqual(sweep.wilson(0, 0), (0.0, 1.0))
        lo, hi = sweep.bootstrap([1.0, 2.0, 3.0, 4.0])
        self.assertTrue(1.0 <= lo < 2.5 < hi <= 4.0)
        self.assertEqual(sweep.bootstrap([1.0, 2.0, 3.0, 4.0]), (lo, hi))  # seeded: the same every time
        self.assertEqual(sweep.parse_range("1-3,5"), [1, 2, 3, 5])

    def test_free_sweep_report_and_comparison(self):
        with tempfile.TemporaryDirectory() as out:
            common = ["--stages", "1-2", "--seeds", "3", "--max-seconds", "5", "--dry-run", "--out", out]
            self.assertEqual(sweep.main(["--label", "a", "--parallel", "2", *common]), 0)
            self.assertEqual(sweep.main(["--label", "b", *common]), 0)
            with self.assertRaises(SystemExit):  # labels are never reused
                sweep.main(["--label", "a", *common])
            text = sweep.report("a", Path(out))
            self.assertIn("2 of 2 games played to the end", text)
            self.assertIn("wins 0/2", text)
            self.assertIn("paired on 2 games", sweep.compare("a", "b", Path(out)))
            self.assertEqual(len(list(Path(out).glob("*_a_practice_turn_stage*_seed3.jsonl"))), 2)
        with self.assertRaises(SystemExit):  # a paid sweep needs a spending cap
            sweep.main(["--label", "c", "--stages", "1", "--seeds", "1"])

    def test_free_team_sweep(self):
        import json
        from battle_city_bench.llm.config import load_settings
        with tempfile.TemporaryDirectory() as out:
            args = ["--label", "duo", "--team", "same", "--stages", "3", "--seeds", "6", "--max-seconds", "4", "--dry-run",
                    "--out", out]
            self.assertEqual(sweep.main(args), 0)
            log = next(Path(out).glob("*_duo_practice_turn_stage3_seed6.jsonl"))
            records = [json.loads(line) for line in log.read_text().splitlines()]
            self.assertEqual(records[0]["players"], ["agent", "agent"])
            summary = records[-1]
            self.assertEqual(sweep._row(summary)["answers"], summary["turns"] + summary["p2"]["turns"])
            self.assertIn("team", json.loads((Path(out) / "sweeps" / "duo.json").read_text())["settings"])
        # The second seat is configured exactly like the first; with autopilot, P2 is the built-in AI.
        import argparse
        ns = argparse.Namespace(mode="turn", decision_ticks=30, max_seconds=180, provider="openai", model="m", effort="medium",
                                base_url="https://x.example/v1", api_key_env="K", turn_lookahead=False, max_output_tokens=4096,
                                team="same")
        with tempfile.TemporaryDirectory() as tmp:
            path = Path(tmp) / "game.toml"
            path.write_text(sweep._toml(5, 6, ns, 1.0))
            settings = load_settings(path)
            self.assertEqual((settings.p2.provider, settings.p2.model, settings.p2.options), (settings.p1.provider, "m", settings.p1.options))
            ns.team = "autopilot"
            path.write_text(sweep._toml(5, 6, ns, 1.0))
            self.assertIn('[p2]\nprovider = "autopilot"', path.read_text())

    def test_free_round_robin_of_duels(self):
        import json
        from battle_city_bench.llm.config import load_settings
        players = [{"name": "a", "provider": "anthropic", "model": "claude-haiku-5-5", "effort": "low"},
                   {"name": "b", "provider": "openai", "model": "m", "base_url": "https://x.example/v1", "api_key_env": "K",
                    "max_output_tokens": 4096},
                   {"name": "c", "provider": "typesafe", "model": "jev-1.14.0"}]
        with tempfile.TemporaryDirectory() as out:
            roster = Path(out) / "players.json"
            roster.write_text(json.dumps(players))
            args = ["--label", "duels", "--versus", str(roster), "--stages", "2", "--seeds", "1", "--max-seconds", "4",
                    "--dry-run", "--out", out]
            self.assertEqual(sweep.main(args), 0)
            manifest = json.loads((Path(out) / "sweeps" / "duels.json").read_text())
            # Every pair, from both sides.
            self.assertEqual(sorted((g["p1"]["name"], g["p2"]["name"]) for g in manifest["games"]),
                             [("a", "b"), ("a", "c"), ("b", "a"), ("b", "c"), ("c", "a"), ("c", "b")])
            for g in manifest["games"]:
                records = [json.loads(line) for line in (Path(out) / g["log"]).read_text().splitlines()]
                self.assertTrue(records[0]["versus"])
                self.assertIn(records[-1]["result"], sweep.VERSUS_ENDS)
            text = sweep.report("duels", Path(out))
            self.assertIn("a vs b: 0 won, 2 drawn, 0 lost of 2", text)
            self.assertIn("sides: P1 won 0, P2 won 0, drawn 0, timed out 6", text)
            # Each seat gets its own player's settings.
            import argparse
            ns = argparse.Namespace(mode="turn", decision_ticks=30, max_seconds=180)
            path = Path(out) / "game.toml"
            path.write_text(sweep._toml(2, 1, ns, 1.0, {"p1": players[2], "p2": players[1]}))
            settings = load_settings(path)
            self.assertTrue(settings.versus)
            self.assertEqual((settings.p1.provider, settings.p2.provider, settings.p2.model), ("typesafe", "openai", "m"))
            self.assertEqual(settings.p2.options["base_url"], "https://x.example/v1")

    def test_free_self_play(self):
        import json
        with tempfile.TemporaryDirectory() as out:
            roster = Path(out) / "players.json"
            roster.write_text(json.dumps([{"name": "a", "provider": "anthropic", "model": "claude-haiku-5-5"},
                                          {"name": "c", "provider": "typesafe", "model": "jev-1.14.0"}]))
            args = ["--label", "own", "--versus", str(roster), "--self-play", "--stages", "1,2", "--seeds", "6",
                    "--max-seconds", "3", "--dry-run", "--out", out]
            self.assertEqual(sweep.main(args), 0)
            manifest = json.loads((Path(out) / "sweeps" / "own.json").read_text())
            self.assertEqual(sorted((g["p1"]["name"], g["p2"]["name"], g["stage"]) for g in manifest["games"]),
                             [("a", "a", 1), ("a", "a", 2), ("c", "c", 1), ("c", "c", 2)])
            text = sweep.report("own", Path(out))
            self.assertIn("a against itself: P1 won 0, P2 won 0, drawn 0, timed out 2 of 2", text)
            self.assertNotIn("per model", text)

    def test_the_spend_counts_both_models(self):
        import json
        with tempfile.TemporaryDirectory() as out:
            log = Path(out) / "game.jsonl"
            log.write_text(json.dumps({"type": "turn", "cost_usd": 0.25, "p2": {"cost_usd": 0.5}}) + "\n")
            self.assertAlmostEqual(sweep._spent([log]), 0.75)

    def test_every_game_plays_to_its_end_past_the_estimate(self):
        import io
        import json
        from contextlib import redirect_stdout
        real = sweep._spent

        def billed(paths):  # the stand-in's answers are free, so bill each one $0.01
            return real(paths) + 0.01 * sum(1 for p in paths for r in sweep._records(p) if r.get("type") == "turn")

        def results(out, label):
            manifest = json.loads((Path(out) / "sweeps" / f"{label}.json").read_text())
            return [json.loads((Path(out) / g["log"]).read_text().splitlines()[-1])["result"]
                    for g in manifest["games"] if (Path(out) / g["log"]).exists()]

        common = ["--seeds", "6", "--dry-run", "--parallel", "2"]
        with tempfile.TemporaryDirectory() as out, mock.patch.object(sweep, "_spent", billed), \
                mock.patch.object(sweep, "GUARD_EVERY_S", 0.01):
            # Two games of 120 answers at once, estimated at $0.50 in all: the spend passes the estimate a fifth of the
            # way in, which is reported, and both play to the end ($1.20 each).
            printed = io.StringIO()
            with redirect_stdout(printed):
                sweep.main(["--label", "over", "--stages", "1-2", "--max-seconds", "60", "--estimate", "0.5",
                            "--hard-max-cost", "50", "--out", out, *common])
            self.assertEqual(len(results(out, "over")), 2)
            self.assertTrue(all(r in sweep.PLAYED_OUT for r in results(out, "over")), results(out, "over"))
            self.assertIn("OVER THE ESTIMATE", printed.getvalue())
            self.assertNotIn("STOPPED", printed.getvalue())
            # Past the estimate, the games not yet started still start: four games of 9 answers, two at a time, on
            # $0.20 (emergency stop $0.40) all play, $0.36 in all.
            printed = io.StringIO()
            with redirect_stdout(printed):
                sweep.main(["--label", "all", "--stages", "1-4", "--max-seconds", "5", "--estimate", "0.2",
                            "--out", out, *common])
            self.assertEqual(results(out, "all"), ["timeout"] * 4)
            self.assertAlmostEqual(billed([Path(out) / g["log"] for g in json.loads(
                (Path(out) / "sweeps" / "all.json").read_text())["games"]]), 0.36)
            self.assertNotIn("STOPPED", printed.getvalue())
            # The emergency stop (a fault) still stops a running game, between turns.
            printed = io.StringIO()
            with redirect_stdout(printed):
                sweep.main(["--label", "hard", "--stages", "1", "--max-seconds", "180", "--estimate", "0.02",
                            "--hard-max-cost", "0.05", "--out", out, *common])
            self.assertEqual(results(out, "hard"), ["stopped"])
            self.assertIn("STOPPED: the spend", printed.getvalue())
        with self.assertRaises(SystemExit):  # the emergency stop can't sit below the estimate
            sweep.main(["--label", "x", "--estimate", "1", "--hard-max-cost", "0.5", "--dry-run"])

    def test_the_first_game_answers_before_the_others_start(self):
        # So the others read the rules from the provider's cache instead of each writing them.
        import io
        import time
        from contextlib import redirect_stdout

        def sweep_of_four(answers):
            seen = []

            class Child:
                returncode = 0

                def __init__(self, cmd, **kwargs):
                    self.log = Path(cmd[cmd.index("--out") + 1]) / cmd[cmd.index("--log-name") + 1]
                    seen.append(any(p.read_text() for p in self.log.parent.glob("*.jsonl")))

                def communicate(self):
                    time.sleep(0.3)
                    if answers:
                        self.log.write_text('{"type": "turn"}\n')
                    time.sleep(0.3)
                    return "", ""

                def terminate(self):
                    pass

            with tempfile.TemporaryDirectory() as out, mock.patch.object(sweep, "_commit", return_value="test"), \
                    mock.patch.object(sweep.subprocess, "Popen", Child), redirect_stdout(io.StringIO()):
                sweep.main(["--label", "warm", "--stages", "1", "--seeds", "1-4", "--parallel", "4", "--dry-run", "--out", out])
            return seen

        self.assertEqual(sweep_of_four(answers=True), [False, True, True, True])
        # A first game that ends without an answer doesn't hold the others back for ever.
        self.assertEqual(sweep_of_four(answers=False), [False, False, False, False])

    def test_free_realtime_sweep(self):
        import json
        with tempfile.TemporaryDirectory() as out:
            args = ["--label", "rt", "--mode", "realtime", "--stages", "1-2", "--seeds", "3", "--max-seconds", "3",
                    "--parallel", "2", "--dry-run", "--out", out]
            self.assertEqual(sweep.main(args), 0)
            logs = sorted(Path(out).glob("*_rt_practice_realtime_stage*_seed3.jsonl"))
            self.assertEqual(len(logs), 2)
            config = json.loads(logs[0].read_text().splitlines()[0])
            self.assertEqual((config["mode"], config["speed"], config["while_thinking"]), ("realtime", 1.0, "hold"))
            self.assertIn("REAL TIME", config["system"])
            # A game that ended before its first answer (no latency) still reports.
            summary = sweep._row({"result": "dead", "kills": {}, "deaths": 3, "game_seconds": 13.4, "turns": 0,
                                  "mean_latency_s": None, "total_cost_usd": None, "invalid_replies": 0})
            self.assertEqual((summary["answers"], summary["latency"]), (0, 0.0))
            # A late answer's cost counts toward the cap (the stand-in's answers are free, so build one).
            late = Path(out) / "late.jsonl"
            late.write_text(json.dumps({"type": "turn", "cost_usd": 0.5}) + "\n" +
                            json.dumps({"type": "summary", "late_cost_usd": 0.25}) + "\n")
            self.assertEqual(sweep._spent([late]), 0.75)
            n, late, worst, retried = sweep.clock_lag(logs[0])
            self.assertGreater(n, 0)
            self.assertIn("real-time clock:", sweep.report("rt", Path(out)))
            with self.assertRaises(SystemExit):  # turn-mode prompt settings don't apply in real time
                sweep.main(["--label", "rt2", "--mode", "realtime", "--turn-lookahead", "--dry-run", "--out", out])


if __name__ == "__main__":
    unittest.main()
