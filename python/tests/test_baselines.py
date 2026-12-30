"""The trivial baselines: a tank that never moves or fires, and one that answers at random."""

import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from battle_city_bench.llm.prompt import MOVES  # noqa: E402
from battle_city_bench.llm.run import IdlePlayer, RandomPlayer  # noqa: E402


class BaselineTest(unittest.TestCase):
    def test_random_player_is_reproducible_and_uses_every_move(self):
        first, second = RandomPlayer(seed="1-6"), RandomPlayer(seed="1-6")
        moves = [(first.decide("R", "T"), second.decide("R", "T")) for _ in range(400)]
        self.assertTrue(all((x.move, x.fire) == (y.move, y.fire) for x, y in moves))
        self.assertEqual({x.move for x, _ in moves}, set(MOVES))
        self.assertEqual({x.fire for x, _ in moves}, {True, False})
        self.assertTrue(all(x.error is None and x.cells is None and x.then_face is None for x, _ in moves))
        other = RandomPlayer(seed="1-7")
        self.assertNotEqual([other.decide("R", "T").move for _ in range(50)], [x.move for x, _ in moves[:50]])

    def test_idle_player_never_moves_or_fires(self):
        d = IdlePlayer().decide("R", "T")
        self.assertEqual((d.move, d.fire, d.error), ("stop", False, None))


if __name__ == "__main__":
    unittest.main()
