"""The limited-bullets rule (prompt 1.2-ammo, env `ammo`): the rules state it as facts, every turn shows the bullets
left, the stage ends once the last bullet is gone, and the game replays exactly."""

import difflib
import hashlib
import json
import re
import sys
import tempfile
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from battle_city_bench.env import BattleCityEnv  # noqa: E402
from battle_city_bench.llm import sweep  # noqa: E402
from battle_city_bench.llm.config import load_settings  # noqa: E402
from battle_city_bench.llm.prompt import Labels, Memory, build_rules, build_rules_ammo, describe_outcome, render_turn  # noqa: E402
from battle_city_bench.llm.replay import verify_log  # noqa: E402
from battle_city_bench.llm.run import RandomPlayer, run_episode  # noqa: E402


class AmmoRulesTest(unittest.TestCase):
    def test_the_rules_are_v12_with_the_rule_stated_in_three_places(self):
        changed = [line for line in difflib.ndiff(build_rules(30).splitlines(), build_rules_ammo(30, 25).splitlines())
                   if line.startswith(("+ ", "- "))]
        self.assertEqual(sum(line.startswith("- ") for line in changed), 2)
        self.assertEqual(sum(line.startswith("+ ") for line in changed), 3)
        text = build_rules_ammo(30, 25)
        self.assertIn("you have 25 bullets for the whole stage", text)
        self.assertIn("Each shot uses one of your limited bullets.", text)
        self.assertIn("and how many bullets you have left.", text)

    def test_one_bullet_an_answer_changes_two_lines_and_leaves_1_2_ammo_as_it_was(self):
        changed = [line for line in difflib.ndiff(build_rules_ammo(30, 25).splitlines(), build_rules_ammo(30, 25, once=True).splitlines())
                   if line.startswith(("+ ", "- "))]
        self.assertEqual((sum(line.startswith("- ") for line in changed), sum(line.startswith("+ ") for line in changed)), (2, 2))
        text = build_rules_ammo(30, 25, once=True)
        self.assertIn("whatever it hits, also one that only reaches the map edge. Each answer fires at most one bullet. With none left", text)
        self.assertIn("once, as soon as your gun can fire during the turn. Each shot uses one of your limited bullets.", text)
        self.assertNotIn("again whenever it can during the turn", text)
        self.assertEqual(hashlib.sha256(build_rules_ammo(30, 30).encode()).hexdigest()[:16], "3c26267a230829ea",
                         "the text the first limited-bullets games were played with")

    def test_settings_keep_the_rule_and_its_prompt_together(self):
        with tempfile.TemporaryDirectory() as folder:
            def settings(run):
                path = Path(folder) / "c.toml"
                path.write_text("[run]\n" + run + '\n[p1]\nprovider = "anthropic"\n', encoding="utf-8")
                return load_settings(path)
            self.assertEqual(settings('prompt_version = "1.2-ammo"\nammo = 25').ammo, 25)
            self.assertEqual(settings('prompt_version = "1.2-ammo2"\nammo = 30').prompt_version, "1.2-ammo2")
            for bad in ('prompt_version = "1.2-ammo"', "ammo = 25", 'prompt_version = "1.2-ammo"\nammo = 0', 'prompt_version = "1.2-ammo2"',
                        'prompt_version = "1.2-ammo2"\nammo = 30\nmode = "realtime"',
                        'prompt_version = "1.2-ammo"\nammo = 25\nmode = "realtime"'):
                with self.assertRaises(ValueError, msg=bad):
                    settings(bad)


class AmmoGameTest(unittest.TestCase):
    def test_a_game_ends_when_the_bullets_are_spent_and_replays_exactly(self):
        with tempfile.TemporaryDirectory() as folder:
            log = Path(folder) / "ammo.jsonl"
            summary = run_episode(RandomPlayer(6), stage="1", seed=6, decision_ticks=30, max_seconds=180, ammo=6,
                                  log_path=log, max_turns=200, progress_every=0)
            self.assertEqual(summary["result"], "ammo")
            self.assertEqual((summary["ammo"], summary["bullets_left"]), (6, 0))
            self.assertEqual(verify_log(log), [])
            rows = [json.loads(line) for line in log.read_text().splitlines()]
            self.assertEqual((rows[0]["prompt_version"], rows[0]["ammo"]), ("1.2-ammo", 6))
            self.assertIn("Bullets left: 6.", rows[1]["prompt"])
            # A sweep's report counts a game that ran out of bullets as played to the end (the first paid games, 8 Nov,
            # were reported as "stopped or failed").
            (Path(folder) / "sweeps").mkdir()
            (Path(folder) / "sweeps" / "a.json").write_text(json.dumps({
                "label": "a", "commit": "test", "games": [{"stage": 1, "seed": 6, "log": log.name}],
                "settings": {"model": "random", "effort": "medium", "mode": "turn"}}))
            text = sweep.report("a", Path(folder))
            self.assertIn("1 of 1 games played to the end", text)
            self.assertNotIn("stopped or failed", text)

    def test_one_bullet_an_answer_is_played_logged_and_replayed(self):
        with tempfile.TemporaryDirectory() as folder:
            log = Path(folder) / "once.jsonl"
            summary = run_episode(RandomPlayer(6), stage="1", seed=6, decision_ticks=30, max_seconds=180, ammo=10,
                                  fire_once=True, log_path=log, max_turns=300, progress_every=0)
            rows = [json.loads(line) for line in log.read_text().splitlines()]
            self.assertEqual((rows[0]["prompt_version"], rows[0]["ammo"], rows[0]["fire_once"]), ("1.2-ammo2", 10, True))
            self.assertIn("Each answer fires at most one bullet.", rows[0]["system"])
            self.assertEqual(summary["result"], "ammo")
            outcomes = [r.get("outcome") or "" for r in rows if r["type"] == "turn"]
            self.assertTrue(any("fired" in o for o in outcomes))
            self.assertFalse([o for o in outcomes if re.search(r"fired \d+ times", o)])
            self.assertEqual(verify_log(log), [])
            # Replayed as the first version (a held fire key), the same answers fire more often: the replay must catch it.
            tampered = Path(folder) / "held.jsonl"
            rows[0]["fire_once"] = False
            tampered.write_text("\n".join(json.dumps(r) for r in rows) + "\n")
            self.assertTrue(verify_log(tampered))
        with self.assertRaises(ValueError):
            run_episode(RandomPlayer(6), stage="1", seed=6, fire_once=True, max_turns=1, progress_every=0)

    def test_with_none_left_the_turn_and_the_outcome_say_so(self):
        with BattleCityEnv() as env:
            before, _ = env.reset(stage="1", seed=6, ticks_per_step=30, text=False, ammo=1)
            obs, _, done, _, info = env.step([{"move": "stop", "fire": True}], ticks=2)
            self.assertEqual(info["events"][0]["shots"], 1)
            self.assertFalse(done)
            after, _, _, _, info = env.step([{"move": "stop", "fire": True}], ticks=2)
            self.assertEqual(after["players"][0]["bulletsLeft"], 0)
            self.assertIn("did not fire (you have no bullets left)", describe_outcome(obs, after, "stop", True, info))
            text = render_turn(after, 3, Memory(), Labels(), 30, 180)
            self.assertIn("Bullets left: 0. You can't fire any more; the stage ends when your last bullet is gone.", text)
            self.assertIn("no bullets left", text.split("YOU (P1):")[1].split("\n")[0])
            self.assertNotIn("until your bullet in flight is gone", text)
            self.assertNotIn("gun ready", text)


if __name__ == "__main__":
    unittest.main()
