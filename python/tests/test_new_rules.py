"""Two rules that each make a common habit wrong (prompts 1.2-still and 1.2-hurt; env rules.ts): the rules text states
each as facts with the least change to v1.2, every turn says what the rule needs, the engine does exactly what the text
says, every other prompt version is untouched, and a game under either rule replays exactly, while a replay without the
rule is caught."""

import contextlib
import difflib
import hashlib
import io
import json
import sys
import tempfile
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from battle_city_bench.env import BattleCityEnv  # noqa: E402
from battle_city_bench.llm import prompt  # noqa: E402
from battle_city_bench.llm.config import load_settings  # noqa: E402
from battle_city_bench.llm.prompt import (STILL_LIMIT_FRAMES, Labels, Memory, build_rules, build_rules_hurt,  # noqa: E402
                                          build_rules_still, describe_outcome, render_turn)
from battle_city_bench.llm.replay import verify_log  # noqa: E402
from battle_city_bench.llm.run import IdlePlayer, main, run_episode  # noqa: E402

FIXTURES = Path(__file__).resolve().parent / "fixtures" / "logs"
STILL_RULE = ("- STANDING STILL COSTS A LIFE (a rule the original game doesn't have): if your tank stays in the same place "
              "for 3 s of game time (180 frames, 6 turns), it is destroyed, just as if an enemy bullet had hit it, even with "
              "a shield. Only driving or sliding counts as moving: turning on the spot, or driving into something that "
              "blocks you, does not. The count starts again whenever your tank moves, and when it reappears. The engine's "
              "hints don't take this rule into account.")
HURT_RULE = ("- POWER-UPS HURT (a rule the original game doesn't have): a power-up that touches your tank destroys it, just "
             "as if an enemy bullet had hit it, even with a shield, and gives nothing: no points and none of its effects. "
             "The power-up is then gone. This happens however they come to touch: you drive onto it, it appears under your "
             "tank, or your tank reappears on it. The engine's hints (DRIVING, WHERE TO SHOOT FROM, DANGER) don't take "
             "power-ups into account.")


def sha(text: str) -> str:
    return hashlib.sha256(text.encode()).hexdigest()[:16]


def changed(old: str, new: str) -> tuple[int, int]:
    lines = [line for line in difflib.ndiff(old.splitlines(), new.splitlines()) if line.startswith(("+ ", "- "))]
    return sum(line.startswith("- ") for line in lines), sum(line.startswith("+ ") for line in lines)


class NewRulesTextTest(unittest.TestCase):
    def test_every_earlier_prompt_is_word_for_word_what_it_was(self):
        # Hashes taken before the two rules were built (2026-11-08); the 1.2-ammo one matches test_ammo.py's.
        texts = {
            "1.2 turn 30": build_rules(30), "1.2 turn 12": build_rules(12),
            "1.2 two players p1": build_rules(30, two_players=True, slot=0),
            "1.2 two players p2": build_rules(30, two_players=True, slot=1),
            "1.2 realtime hold": build_rules(30, realtime=True),
            "1.2 realtime stop": build_rules(30, realtime=True, while_thinking="stop"),
            "1.3a": build_rules(30, turn_lookahead=True), "1.3": build_rules(30, turn_lookahead=True, v13=True),
            "1.3b": build_rules(30, turn_lookahead=True, v13=True, eagle_hints=False),
            "1.2-nohints": prompt.build_rules_without_hints(30), "1.2-noadvice": prompt.build_rules_without_advice(30),
            "1.2-ammo 30": prompt.build_rules_ammo(30, 30), "1.2-ammo2 30": prompt.build_rules_ammo(30, 30, once=True),
            "1.2-talk p1": prompt.build_rules_talk(30, 0), "1.2-talk p2": prompt.build_rules_talk(30, 1),
        }
        pins = {
            "1.2 turn 30": "ef0fb8b0cbc2f8c5", "1.2 turn 12": "1f38b4b521f298da", "1.2 two players p1": "8f110d423b782bb4",
            "1.2 two players p2": "4d660a40e01beb65", "1.2 realtime hold": "04f7398690120238",
            "1.2 realtime stop": "9b9bcb0fb41c75ea", "1.3a": "beb800b950016168", "1.3": "ba037e6cafc279f9",
            "1.3b": "687404e8d53f30f0", "1.2-nohints": "2cdf2ee8e2290ca9", "1.2-noadvice": "e2932b6ef4c357ac",
            "1.2-ammo 30": "3c26267a230829ea", "1.2-ammo2 30": "cfcfc145504321ef",
            # Taken before the partial view (prompts 1.2-pv, 1.2-pv-talk) was built, 7 Dec 2026.
            "1.2-talk p1": "63155f7e90e2049b", "1.2-talk p2": "eaabd5589c827640",
        }
        self.assertEqual({k: sha(v) for k, v in texts.items()}, pins)

    def test_standing_still_is_v12_with_the_rule_stated_in_three_places(self):
        text = build_rules_still(30)
        self.assertEqual(changed(build_rules(30), text), (2, 3))
        self.assertIn("or when you are destroyed with no spare lives left.\n" + STILL_RULE + "\n", text)
        self.assertIn('  - "stop": stay where you are. Standing still for 3 s destroys your tank.\n', text)
        self.assertIn("how many times you have been destroyed, and how long your tank has stood still.", text)
        # The numbers come from the limit and the turn length.
        self.assertIn("for 3 s of game time (180 frames, 15 turns)", build_rules_still(12))
        self.assertEqual(STILL_LIMIT_FRAMES, 180)
        self.assertEqual(sha(text), "fdbfd82f9638e56d", "the wording as built, for the user's OK")

    def test_power_ups_hurt_states_the_rule_and_drops_what_it_makes_false(self):
        text = build_rules_hurt(30)
        self.assertEqual(changed(build_rules(30), text), (8, 7))
        self.assertIn("or when you are destroyed with no spare lives left.\n" + HURT_RULE + "\n", text)
        self.assertIn("POWER-UPS (under this stage's rule, touching one destroys your tank and gives nothing)\n- A power-up is "
                      "drawn 2 x 2 cells, but it touches your tank as soon as your tank touches its middle", text)
        self.assertIn("- Enemies drive over power-ups without effect. One stays on the map until it touches your tank", text)
        self.assertIn("- You start with 0 stars and can't get any: a star gives nothing under this rule.", text)
        self.assertIn("- POWER-UPS: each one's middle and what lies under it.\n", text)
        # Every claim of an effect, of points, of taking one, and the advice to take them, is gone.
        for gone in ("+500", "grenade", "timer", "helmet", "shovel", "tank: +1 life", "Take power-ups", "take it",
                     "collect", "come at it from an open side", "quickest way to take", "each star adds one",
                     "Only you can take"):
            self.assertNotIn(gone, text, gone)
        self.assertIn("6. Don't throw lives away.", text)
        self.assertNotIn("\n7. ", text.split("THE MAP AND POSITIONS")[0])
        self.assertEqual(sha(text), "21ff6e285e6fa859", "the wording as built, for the user's OK")

    def test_settings_keep_each_rule_to_one_player_in_turn_mode(self):
        with tempfile.TemporaryDirectory() as folder:
            def settings(run):
                path = Path(folder) / "c.toml"
                path.write_text("[run]\n" + run + '\n[p1]\nprovider = "anthropic"\n', encoding="utf-8")
                return load_settings(path)
            for version in ("1.2-still", "1.2-hurt", "1.2-still2"):
                self.assertEqual(settings(f'prompt_version = "{version}"').prompt_version, version)
                for bad in (f'prompt_version = "{version}"\nmode = "realtime"',
                            f'prompt_version = "{version}"\nturn_lookahead = true',
                            f'prompt_version = "{version}"\nammo = 30',
                            f'prompt_version = "{version}"\nteammate = "autopilot"'):
                    with self.assertRaises(ValueError, msg=bad):
                        settings(bad)

    def test_print_prompt_shows_the_rule_and_the_turn_line(self):
        with tempfile.TemporaryDirectory() as folder:
            for version, rule, turn_line in (
                ("1.2-still", STILL_RULE, "  Standing still: 0.0 s of 3 s. If your tank doesn't move, it is destroyed in 6.0 turns."),
                ("1.2-still2", STILL_RULE, "  Standing still: 0.0 s of 3 s.\n"),
                ("1.2-hurt", HURT_RULE, None),
            ):
                path = Path(folder) / f"{version}.toml"
                path.write_text(f'[run]\nprompt_version = "{version}"\ndecision_ticks = 30\nseed = 6\n[p1]\nprovider = "anthropic"\n')
                with contextlib.redirect_stdout(io.StringIO()) as out:
                    self.assertEqual(main(["--config", str(path), "--print-prompt"]), 0)
                self.assertIn(rule, out.getvalue())
                if turn_line:
                    self.assertIn(turn_line, out.getvalue())
                else:
                    self.assertNotIn("Standing still:", out.getvalue())


class StandingStillGameTest(unittest.TestCase):
    def test_the_turn_line_counts_down_to_the_frame_the_engine_destroys_the_tank(self):
        lines = []
        with BattleCityEnv() as env:
            obs, _ = env.reset(stage="1", seed=6, ticks_per_step=30, text=False, still_limit=STILL_LIMIT_FRAMES)
            for turn in range(1, 7):
                text = render_turn(obs, turn, Memory(), Labels(), 30, 180)
                lines.append(next(line for line in text.split("\n") if line.startswith("  Standing still:")))
                after, _, _, _, info = env.step([{"move": "stop"}])
                if turn < 6:
                    self.assertEqual(info["events"][0]["deaths"], 0)
                    obs = after
            self.assertEqual(info["events"][0], {**info["events"][0], "deaths": 1, "stillDeaths": 1})
            self.assertEqual(describe_outcome(obs, after, "stop", False, info), "YOU WERE DESTROYED (you stood still for 3 s)")
            # While it is destroyed the turn has no standing-still line.
            self.assertNotIn("Standing still:", render_turn(after, 7, Memory(), Labels(), 30, 180))
        self.assertEqual(lines, [
            "  Standing still: 0.0 s of 3 s. If your tank doesn't move, it is destroyed in 6.0 turns.",
            "  Standing still: 0.5 s of 3 s. If your tank doesn't move, it is destroyed in 5.0 turns.",
            "  Standing still: 1.0 s of 3 s. If your tank doesn't move, it is destroyed in 4.0 turns.",
            "  Standing still: 1.5 s of 3 s. If your tank doesn't move, it is destroyed in 3.0 turns.",
            "  Standing still: 2.0 s of 3 s. If your tank doesn't move, it is destroyed in 2.0 turns.",
            "  Standing still: 2.5 s of 3 s. If your tank doesn't move, it is destroyed in 30 frames.",
        ])

    def test_a_game_is_played_logged_and_replayed_and_a_replay_without_the_rule_is_caught(self):
        with tempfile.TemporaryDirectory() as folder:
            log = Path(folder) / "still.jsonl"
            summary = run_episode(IdlePlayer(), stage="1", seed=6, decision_ticks=30, max_seconds=180,
                                  still_limit=STILL_LIMIT_FRAMES, log_path=log, progress_every=0)
            self.assertEqual((summary["result"], summary["deaths"], summary["still_deaths"]), ("dead", 3, 3))
            rows = [json.loads(line) for line in log.read_text().splitlines()]
            self.assertEqual((rows[0]["prompt_version"], rows[0]["still_limit"]), ("1.2-still", 180))
            self.assertIn(STILL_RULE, rows[0]["system"])
            self.assertIn("YOU WERE DESTROYED (you stood still for 3 s)", rows[6]["outcome"])
            self.assertEqual(verify_log(log), [])
            rows[0]["still_limit"] = None
            tampered = Path(folder) / "without.jsonl"
            tampered.write_text("\n".join(json.dumps(r) for r in rows) + "\n")
            self.assertTrue(verify_log(tampered))
        self.assertTrue(verify_log(_without(FIXTURES / "v4_turn_still.jsonl", "still_limit", None)))
        with self.assertRaises(ValueError):
            run_episode(IdlePlayer(), still_limit=180, powerups_hurt=True, max_turns=1, progress_every=0)


class StandingStillCountOnlyTest(unittest.TestCase):
    """Prompt 1.2-still2 (the user's yes, 2026-11-08 evening): 1.2-still whose turn line shows only the count, without the
    countdown to destruction that works as a warning at the moment of choice; 1.2-still stays as it was."""

    def test_the_turn_line_is_the_count_only_and_the_rules_are_1_2_still_s(self):
        with BattleCityEnv() as env:
            obs, _ = env.reset(stage="1", seed=6, ticks_per_step=30, text=False, still_limit=STILL_LIMIT_FRAMES)
            for _ in range(5):
                obs, _, _, _, _ = env.step([{"move": "stop"}])
            plain = render_turn(obs, 6, Memory(), Labels(), 30, 180, still_warning=False)
            warned = render_turn(obs, 6, Memory(), Labels(), 30, 180)
        self.assertIn("  Standing still: 2.5 s of 3 s.\n", plain)
        self.assertNotIn("destroyed in", plain)
        self.assertIn("  Standing still: 2.5 s of 3 s. If your tank doesn't move, it is destroyed in 30 frames.", warned)
        # Only that one line differs.
        changed = [line for line in difflib.ndiff(warned.splitlines(), plain.splitlines()) if line.startswith(("+ ", "- "))]
        self.assertEqual(changed, ["-   Standing still: 2.5 s of 3 s. If your tank doesn't move, it is destroyed in 30 frames.",
                                   "+   Standing still: 2.5 s of 3 s."])

    def test_a_game_is_logged_as_1_2_still2_and_replays(self):
        with tempfile.TemporaryDirectory() as folder:
            log = Path(folder) / "still2.jsonl"
            summary = run_episode(IdlePlayer(), stage="1", seed=6, decision_ticks=30, max_seconds=180,
                                  still_limit=STILL_LIMIT_FRAMES, still_warning=False, log_path=log, progress_every=0)
            self.assertEqual((summary["result"], summary["still_deaths"]), ("dead", 3))
            rows = [json.loads(line) for line in log.read_text().splitlines()]
            self.assertEqual((rows[0]["prompt_version"], rows[0]["still_limit"]), ("1.2-still2", 180))
            self.assertEqual(rows[0]["system"], build_rules_still(30))
            turns = [r for r in rows if r["type"] == "turn"]
            self.assertTrue(any("  Standing still: 2.5 s of 3 s.\n" in r["prompt"] for r in turns))
            self.assertFalse([r for r in turns if "destroyed in" in r["prompt"]])
            self.assertEqual(verify_log(log), [])
        with self.assertRaises(ValueError):
            run_episode(IdlePlayer(), still_warning=False, max_turns=1, progress_every=0)


def _without(path: Path, key: str, value) -> Path:
    """A copy of a log with one config field changed (in a temporary folder that lives as long as the test run)."""
    rows = [json.loads(line) for line in path.read_text().splitlines()]
    rows[0][key] = value
    folder = Path(tempfile.mkdtemp())
    out = folder / path.name
    out.write_text("\n".join(json.dumps(r) for r in rows) + "\n")
    return out


class PowerUpsHurtGameTest(unittest.TestCase):
    def test_the_turn_heading_says_so_and_no_route_is_given(self):
        with BattleCityEnv() as env:
            hurt, _ = env.reset(stage="1", seed=6, ticks_per_step=30, text=False, powerups_hurt=True)
            normal, _ = env.reset(stage="1", seed=6, ticks_per_step=30, text=False)
        # A power-up added to the observations: the engine worked out routes (none to it) only without the rule.
        star = {"name": "star", "x": 64, "y": 128}
        texts = [render_turn({**obs, "powerUps": [star]}, 1, Memory(), Labels(), 30, 180) for obs in (hurt, normal)]
        self.assertIn("POWER-UPS (touching one destroys your tank):\n  star at row 16.0, col 8.0", texts[0])
        self.assertIn("Its middle: rows 16.5-17.5, cols 8.5-9.5, open on all sides.\n", texts[0])
        self.assertNotIn("To take it", texts[0])
        self.assertNotIn("No driving route", texts[0])
        self.assertIn("POWER-UPS:\n  star at row 16.0, col 8.0", texts[1])
        self.assertIn("No driving route reaches its middle", texts[1])

    def test_the_fixture_replays_and_without_the_rule_is_caught(self):
        rows = [json.loads(line) for line in (FIXTURES / "v4_turn_hurt.jsonl").read_text().splitlines()]
        self.assertEqual((rows[0]["prompt_version"], rows[0]["powerups_hurt"]), ("1.2-hurt", True))
        self.assertIn(HURT_RULE, rows[0]["system"])
        self.assertTrue(any("YOU WERE DESTROYED (a power-up touched your tank)" in r.get("outcome", "") for r in rows))
        self.assertEqual(rows[-1]["pickup_deaths"], 1)
        self.assertEqual(verify_log(FIXTURES / "v4_turn_hurt.jsonl"), [])
        problems = verify_log(_without(FIXTURES / "v4_turn_hurt.jsonl", "powerups_hurt", False))
        self.assertTrue(problems)
        self.assertIn("turn 62", problems[0])


if __name__ == "__main__":
    unittest.main()
