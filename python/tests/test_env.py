"""End-to-end tests of the Python client against the built Node server.

    cd env && npm install && npm run build && cd .. && python -m unittest discover -s python/tests
"""

import json
import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from battle_city_bench import BattleCityEnv, EnvError  # noqa: E402


def p1(obs):
    return next(t for t in obs["tanks"] if t["player"] == 0)


def play(seed, steps=200):
    """A fixed action script; returns every step's result serialized, for determinism checks."""
    moves = ["up", "left", "up", "right", "stop", "down"]
    out = []
    with BattleCityEnv() as env:
        obs, _ = env.reset(seed=seed)
        out.append(json.dumps(obs, sort_keys=True))
        for i in range(steps):
            result = env.step({"move": moves[(i // 10) % len(moves)], "fire": i % 3 == 0})
            out.append(json.dumps(result, sort_keys=True))
            if result[2] or result[3]:
                break
    return out


class ClientTest(unittest.TestCase):
    def test_info(self):
        with BattleCityEnv() as env:
            info = env.info()
        self.assertEqual(info["stages"], [str(n) for n in range(1, 36)])
        self.assertAlmostEqual(info["stepMs"], 1000 / 60)

    def test_reset_and_step(self):
        with BattleCityEnv() as env:
            obs, info = env.reset(stage=1, seed=1)
            self.assertEqual(info["stage"], "1")
            self.assertEqual((p1(obs)["x"], p1(obs)["y"]), (64, 192))
            obs, reward, terminated, truncated, info = env.step({"move": "up", "fire": True})
            self.assertEqual(p1(obs)["y"], 189)
            self.assertEqual(len(obs["bullets"]), 1)
            self.assertEqual(reward, 0)
            self.assertFalse(terminated or truncated)
            self.assertEqual(info["ticks"], 4)

    def test_two_players(self):
        with BattleCityEnv() as env:
            obs, _ = env.reset(players=["agent", "agent"])
            self.assertEqual([p["pilot"] for p in obs["players"]], ["agent", "agent"])
            obs, *_ = env.step([{"move": "up"}, {"move": "up"}])
            self.assertEqual(len([t for t in obs["tanks"] if t["player"] is not None]), 2)

    def test_errors_keep_the_env_usable(self):
        with BattleCityEnv() as env:
            with self.assertRaisesRegex(EnvError, "unknown stage"):
                env.reset(stage="99")
            with self.assertRaisesRegex(EnvError, "reset"):
                env.step({"move": "up"})
            env.reset()
            with self.assertRaisesRegex(EnvError, "unknown move"):
                env.step({"move": "jump"})
            env.step({"move": "stop"})

    def test_deterministic_across_processes(self):
        self.assertEqual(play(seed=5), play(seed=5))
        self.assertNotEqual(play(seed=5), play(seed=6))

    def test_close_stops_the_server(self):
        env = BattleCityEnv()
        env.close()
        self.assertIsNotNone(env._proc.poll())


if __name__ == "__main__":
    unittest.main()
