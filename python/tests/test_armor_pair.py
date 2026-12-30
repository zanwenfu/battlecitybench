"""Armor needs both tanks (the coordination control, 18 Nov 2026; env armorpair.ts): the harness plays it only with two
scripted players, passes it to the engine and logs it. The engine's own tests are in env/test/armorpair.test.ts."""

import sys
import tempfile
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from battle_city_bench.env import BattleCityEnv  # noqa: E402
from battle_city_bench.llm.claude import Decision  # noqa: E402
from battle_city_bench.llm.replay import verify_log  # noqa: E402
from battle_city_bench.llm.run import run_episode  # noqa: E402


class Still:
    provider = "none"
    model = "still"

    def __init__(self, scripted=True):
        self.scripted = scripted

    def decide(self, system, user):
        return Decision("stop", True, "Wait.")


class ArmorPairTest(unittest.TestCase):
    def test_the_engine_gets_the_rule(self):
        with BattleCityEnv() as env:
            obs, _ = env.reset(stage="2", seed=6, players=["agent", "agent"], ticks_per_step=30, text=False, armor_pair=60)
            self.assertEqual((obs["armorPair"], obs["armorPairKills"]), (60, [0, 0]))
            obs, _ = env.reset(stage="2", seed=6, players=["agent", "agent"], ticks_per_step=30, text=False)
            self.assertNotIn("armorPair", obs)

    def test_only_two_scripted_players(self):
        with self.assertRaises(ValueError):
            run_episode(Still(), stage="2", seed=6, armor_pair=60, max_turns=1, progress_every=0)
        with self.assertRaises(ValueError):
            run_episode(Still(scripted=False), p2=Still(), stage="2", seed=6, armor_pair=60, max_turns=1, progress_every=0)
        with self.assertRaises(ValueError):
            run_episode(Still(), p2=Still(scripted=False), stage="2", seed=6, armor_pair=60, max_turns=1, progress_every=0)

    def test_the_open_wall_reaches_the_engine_and_needs_scripted_players(self):
        with BattleCityEnv() as env:
            obs, _ = env.reset(stage="2", seed=6, players=["agent", "agent"], ticks_per_step=30, text=False,
                               eagle_open=["top", "left"])
            self.assertEqual(obs["eagleOpen"], ["top", "left"])
        with self.assertRaises(ValueError):
            run_episode(Still(scripted=False), p2=Still(), stage="2", seed=6, eagle_open=["top"], max_turns=1,
                        progress_every=0)
        with tempfile.TemporaryDirectory() as folder:
            log = Path(folder) / "open.jsonl"
            run_episode(Still(), p2=Still(), stage="2", seed=6, decision_ticks=30, eagle_open=["top"], max_turns=4,
                        log_path=log, progress_every=0)
            self.assertIn('"eagle_open": ["top"]', log.read_text().splitlines()[0])
            self.assertEqual(verify_log(log), [])

    def test_logged_and_replayed(self):
        with tempfile.TemporaryDirectory() as folder:
            log = Path(folder) / "armor.jsonl"
            s = run_episode(Still(), p2=Still(), stage="2", seed=6, decision_ticks=30, armor_pair=60, max_turns=4,
                            log_path=log, progress_every=0)
            self.assertEqual((s["armor_pair"], s["armor_pair_kills"]), (60, [0, 0]))
            self.assertIn('"armor_pair": 60', log.read_text().splitlines()[0])
            self.assertEqual(verify_log(log), [])


if __name__ == "__main__":
    unittest.main()
