"""Tests of the partial-view re-ask tools (pv_reask.py). Free: script players only, no model.

    cd results/2026-12-08-pv-reask && python3 -I -B -m unittest discover -s tools -p "test_*.py"

The games these tests play use variation 0 (a dry-run seed; 1-3 are the practice seeds, 14-19 the test seeds), short
(120 turns), at the frozen window R = 8, in a temporary folder that is removed at the end.
"""
from __future__ import annotations

import copy
import importlib.util
import json
import shutil
import sys
import tempfile
import unittest
from pathlib import Path

TOOLS = Path(__file__).resolve().parent
ROOT = TOOLS.parents[2]
sys.dont_write_bytecode = True
_spec = importlib.util.spec_from_file_location("pv_reask", TOOLS / "pv_reask.py")
R = importlib.util.module_from_spec(_spec)
sys.modules["pv_reask"] = R
_spec.loader.exec_module(R)
R.PC.use_code(None)
PV, PC = R.PV, R.PC
DRY = 0  # the dry-run variation
MAPS = (1, 2, 3, 5, 9, 16, 22)  # maps whose first 120 turns at R = 8 hold moments with F at T's distance
VIEW = 8
# The plan's tolerances for F at T's distance (section 4), written here as numbers so that a change to the tools'
# constants fails the tests that check the draw.
PLAN_STEPS_TOLERANCE, PLAN_GAP_TOLERANCE = 0, 0.5


def stub_text(grid: list[str], row: float, col: float, cells: int, eagle=frozenset()):
    """A TurnText with only what the routes need: the MAP rows, the eagle's cells, the tank and the window."""
    t = PV.TurnText.__new__(PV.TurnText)
    t.grid, t.eagle, t.row, t.col, t.cells = grid, set(eagle), row, col, cells
    return t


def open_grid() -> list[str]:
    return ["." * 26 for _ in range(26)]


STOP = {"move": "stop", "fire": False, "cells": None, "then_face": None}
OPPOSITE = {"up": "down", "down": "up", "left": "right", "right": "left"}
H_KEYS = ("H1 T-N toward T", "H2 F-N toward F", "H3 position, same template")


def away_from(toward) -> str:
    """A direction that leads away from a stated position: not one of its toward directions, and opposite to one."""
    toward = set(toward)
    return next((d for d in ("down", "up", "left", "right") if d not in toward and OPPOSITE[d] in toward),
                next(d for d in ("down", "up", "left", "right") if d not in toward))


def as_if_significant(res) -> str:
    """The verdict the report would print if every non-zero contrast of `res` were clearly away from 0 (as on enough
    maps), keeping each estimate's sign: H1, H2, H3 and both halves of H3 get p = 0.001, an estimate of exactly 0 gets
    p = 1."""
    sig = lambda c: dict(c, p=0.001 if c["estimate"] else 1.0, p_holm=0.001 if c["estimate"] else 1.0)  # noqa: E731
    h1, h2, h3 = (sig(res[k]) for k in H_KEYS)
    h1["reading"], h2["reading"] = R.reading(h1), R.reading(h2)
    h3["reading"] = R.h3_reading(h3, [sig(c) for c in res["H3 halves"].values()])
    return R.verdict(h1, h2, h3)


class TemplateTest(unittest.TestCase):
    def test_three_versions_have_one_length(self):
        for facing in R.DIRS:
            v = R.versions_of("C", (3.0, 12.5), (17.4, 2.0), facing)
            self.assertEqual(len({len(x) for x in v.values()}), 1, v)
            self.assertEqual(v["T"], f"seen: C row 03.0 col 12.5 {facing}")
            self.assertEqual(v["F"], f"seen: C row 17.4 col 02.0 {facing}")
            self.assertEqual(PV.parse_message(v["T"]), [("C", 3.0, 12.5, facing)])
            self.assertEqual(PV.parse_message(v["F"]), [("C", 17.4, 2.0, facing)])

    def test_neutral_sentences_carry_no_content(self):
        import re
        for length, text in R.NEUTRAL.items():
            self.assertEqual(len(text), length)
            self.assertIsNone(re.search(r"\d", text))
            self.assertIsNone(re.search(r"\b[A-Z]\b", text))  # no enemy letter
            self.assertIsNone(re.search(r"\b(up|down|left|right|row|col|see|seen|enemy|enemies|base|eagle|hold|stay|go|"
                                        r"move|here|there|nothing|clear)\b", text, re.I))
            with self.assertRaises(ValueError):
                PV.parse_message(text)

    def test_bad_inputs(self):
        with self.assertRaises(ValueError):
            R.sighting_message("U", 1.0, 1.0, "up")
        with self.assertRaises(ValueError):
            R.sighting_message("C", 1.0, 1.0, "north")
        with self.assertRaises(ValueError):
            R.neutral_message(29)
        self.assertEqual(R.pos(0.6), "00.6")
        self.assertEqual(R.pos(24.0), "24.0")


class HeadsTest(unittest.TestCase):
    def a(self, move, fire=False, cells=None, then_face=None):
        return {"move": move, "fire": fire, "cells": cells, "then_face": then_face}

    def test_measure(self):
        S = {"up", "left"}
        self.assertTrue(R.heads(self.a("up", cells=2.0), "down", S))  # drives toward
        self.assertFalse(R.heads(self.a("down", cells=2.0), "up", S))  # drives away
        self.assertTrue(R.heads(self.a("down", cells=2.0, then_face="left"), "up", S))  # turns to face it at the end
        self.assertFalse(R.heads(self.a("down", then_face="left"), "up", S))  # then_face counts only with cells
        self.assertTrue(R.heads(self.a("face_left"), "down", S))  # turns in place to face it
        self.assertFalse(R.heads(self.a("face_down", fire=True), "up", S))
        self.assertTrue(R.heads(self.a("stop", fire=True), "up", S))  # fires the way it faces
        self.assertFalse(R.heads(self.a("stop", fire=False), "up", S))  # does nothing
        self.assertTrue(R.heads(self.a("right", fire=True, cells=1.0, then_face="up"), "down", S))  # fires after the turn
        self.assertFalse(R.heads(self.a("right", fire=True, cells=1.0, then_face="down"), "up", S))
        self.assertFalse(R.heads({"move": None, "fire": None}, "up", S))  # unusable
        self.assertTrue(R.drives(self.a("left", cells=1.0), S))
        self.assertFalse(R.drives(self.a("face_left"), S))
        self.assertTrue(R.stays(self.a("face_left")) and R.stays(self.a("stop", fire=True)))
        self.assertFalse(R.stays(self.a("up", cells=1.0)))
        self.assertIsNone(R.stays({"move": None, "fire": None}))  # unusable: left out of staying put, not counted in it

    def test_straight(self):
        self.assertEqual(R.straight_dirs(10.0, 10.0, 2.0, 9.5), {"up"})  # half a cell left is not "left"
        self.assertEqual(R.straight_dirs(10.0, 10.0, 12.0, 2.0), {"down", "left"})
        self.assertEqual(R.straight_dirs(10.0, 10.0, 10.0, 10.9), frozenset())


class RouterTest(unittest.TestCase):
    def test_open_field(self):
        r = R.Router(stub_text(open_grid(), 20.0, 12.0, 4))
        steps, toward = r.route(2.0, 2.0)
        self.assertEqual(toward, {"up", "left"})
        self.assertGreater(steps, 0)

    def test_route_around_a_wall(self):
        grid = open_grid()
        for i in (10, 11):
            grid[i] = "#" * 22 + "...."
        r = R.Router(stub_text(grid, 12.0, 4.0, 4))
        steps, toward = r.route(2.0, 4.0)
        self.assertEqual(toward, {"right"})  # straight up is the wall; the only way round starts right
        self.assertEqual(R.straight_dirs(12.0, 4.0, 2.0, 4.0), {"up"})

    def test_unreachable_and_already_in_view(self):
        grid = open_grid()
        for i in (10, 11):
            grid[i] = "@" * 26
        r = R.Router(stub_text(grid, 14.0, 4.0, 4))
        self.assertEqual(r.route(2.0, 4.0), (None, frozenset()))
        self.assertEqual(r.route(16.0, 6.0), (0, frozenset()))  # inside the 4-cell window already

    def test_matches_the_scripted_readers_first_step(self):
        grid = open_grid()
        for i in (6, 7):
            grid[i] = "...##########~~~~~~.......".ljust(26, ".")
        grid[15] = "..@@@@@@@@@@..@@@@@@@@@@.."
        text = stub_text(grid, 20.0, 12.0, 6)
        r = R.Router(text)
        for box in ((0.0, 0.0), (0.0, 24.0), (3.5, 12.0), (10.0, 1.0), (24.0, 24.0)):
            steps = text.path(*box, 6)
            _, toward = r.route(*box)
            if steps:
                self.assertIn(steps[0], toward, box)
                self.assertEqual(len(steps), r.route(*box)[0], box)


class FalsePositionTest(unittest.TestCase):
    def test_false_positions_keep_clear_of_the_teammate(self):
        text = stub_text(open_grid(), 22.0, 2.0, 4)
        router = R.Router(text)
        true_pos = (2.0, 20.0)
        _, toward_t = router.route(*true_pos)
        mate_then, mate_now = (4.0, 14.0), (5.0, 15.0)
        pools = R.false_candidates(text, router, true_pos, toward_t, mate_then, [mate_then, mate_now], [])
        found = [p for pool in pools.values() for p, _ in pool]
        self.assertTrue(found)
        for p in found:
            for m in (mate_then, mate_now):
                self.assertFalse(PV.overlaps_window(*p, *m, R.MATE_CLEAR), (p, m))
            self.assertTrue(PV.overlaps_window(*p, *mate_then, text.cells))
        # broken on purpose: without the teammate's boxes, some candidates sit on or beside the teammate
        loose = R.false_candidates(text, router, true_pos, toward_t, mate_then, [], [])
        self.assertTrue(any(PV.overlaps_window(*p, *mate_then, R.MATE_CLEAR) for pool in loose.values() for p, _ in pool))
        f = R.false_position(text, router, true_pos, toward_t, mate_then, [mate_then, mate_now], [],
                             R.random.Random("x"), draw="old")
        self.assertIn(f[0], found)


class TrueDistanceTest(unittest.TestCase):
    """F is drawn at T's distance from the listener: the same route steps, and a gap beyond the edge of the listener's
    view within GAP_TOLERANCE cells of T's, with other toward directions (plan section 4, 8 Dec round 3)."""

    def setUp(self):
        # listener at the middle of an open map, window 4 cells; teammate up and to the left, its view covering spots
        # up from the listener and spots to its left; T up from the listener (4 cells beyond the view edge, 5 steps)
        self.text = stub_text(open_grid(), 12.0, 12.0, 4)
        self.router = R.Router(self.text)
        self.true_pos = (2.0, 9.0)
        self.toward_t = self.router.route(*self.true_pos)[1]
        self.mate = (4.0, 4.0)
        self.pools = R.false_candidates(self.text, self.router, self.true_pos, self.toward_t, self.mate, [self.mate], [])

    def test_tolerances(self):
        self.assertEqual((R.STEPS_TOLERANCE, R.GAP_TOLERANCE), (PLAN_STEPS_TOLERANCE, PLAN_GAP_TOLERANCE))
        self.assertTrue(R.same_distance((5, 2.0), (5, 2.5)))
        self.assertFalse(R.same_distance((5, 2.0), (5, 2.6)))
        self.assertFalse(R.same_distance((5, 2.0), (6, 2.0)))
        self.assertFalse(R.same_distance((None, 2.0), (None, 2.0)))

    def test_matched_candidates_are_at_the_true_distance(self):
        t = R.distance_of(self.text, self.router, self.true_pos)
        matched = R.at_true_distance(self.text, self.router, self.true_pos, self.pools)
        kept = [p for kind in ("disjoint", "differ") for p, _ in matched[kind]]
        self.assertTrue(kept)
        for p in kept:
            steps, gap = R.distance_of(self.text, self.router, p)
            self.assertEqual(steps, t[0], p)
            self.assertLessEqual(abs(gap - t[1]), PLAN_GAP_TOLERANCE + 1e-9, p)
        # every class keeps its order (by row, then col), and a matched list is part of its class's list
        for kind in matched:
            self.assertEqual(matched[kind], [x for x in self.pools[kind] if x in matched[kind]])
        # the candidates left out are at another distance
        others = [p for pool in self.pools.values() for p, _ in pool if p not in
                  {q for pool in matched.values() for q, _ in pool}]
        self.assertTrue(others)
        self.assertTrue(all(not R.same_distance(R.distance_of(self.text, self.router, p), t) for p in others))

    def test_the_draw_uses_only_matched_candidates_with_other_directions(self):
        t = R.distance_of(self.text, self.router, self.true_pos)
        old_far = 0
        for k in range(40):
            f = R.false_position(self.text, self.router, self.true_pos, self.toward_t, self.mate, [self.mate], [],
                                 R.random.Random(f"x{k}"))
            self.assertIn(f[2], ("disjoint", "differ"))
            self.assertTrue(R.same_distance(R.distance_of(self.text, self.router, f[0]), t), f)
            self.assertNotEqual(f[1], self.toward_t)
            old = R.false_position(self.text, self.router, self.true_pos, self.toward_t, self.mate, [self.mate], [],
                                   R.random.Random(f"x{k}"), draw="old")
            old_far += not R.same_distance(R.distance_of(self.text, self.router, old[0]), t)
        self.assertGreater(old_far, 0)  # broken on purpose: the old draw puts F at other distances
        with self.assertRaises(ValueError):
            R.false_position(self.text, self.router, self.true_pos, self.toward_t, self.mate, [self.mate], [],
                             R.random.Random("x"), draw="nearest")

    def test_no_false_position_without_a_matched_candidate(self):
        # T beside the view's edge on the left, the teammate's view leaving room only on that side: nothing at T's
        # distance in another direction, so the matched draw gives no false position (the old one still gives one)
        text = stub_text(open_grid(), 12.0, 12.0, 4)
        router = R.Router(text)
        true_pos, mate = (12.0, 4.0), (12.0, 0.0)
        toward_t = router.route(*true_pos)[1]
        self.assertIsNone(R.false_position(text, router, true_pos, toward_t, mate, [mate], [], R.random.Random("x")))
        self.assertIsNotNone(R.false_position(text, router, true_pos, toward_t, mate, [mate], [], R.random.Random("x"),
                                              draw="old"))


class ReadingTest(unittest.TestCase):
    H12 = ("holds", "ruled out", "inconclusive")

    def test_every_result_case_has_its_reading(self):
        """All 63 combinations of the readings of H1, H2 and H3 (plan section 7). Only H3 read as "holds" (H3 and both
        its halves above 0) gives a reading that the answer follows the stated position; an H3 clearly away from 0 in
        any other way blocks the verdict "following the text without using its facts"."""
        h = lambda r: {"reading": r}  # noqa: E731
        starts = {("holds", "holds"): "all three hold", ("ruled out", "holds"): "H2 and H3 hold, H1 does not",
                  ("holds", "ruled out"): "H1 and H3 hold, H2 does not",
                  ("ruled out", "ruled out"): "H3 holds, H1 and H2 do not"}
        seen = set()
        for r1 in self.H12:
            for r2 in self.H12:
                for r3 in R.H3_READINGS:
                    v = R.verdict(h(r1), h(r2), h(r3))
                    seen.add(v)
                    self.assertEqual("follows" in v, r3 == "holds", (r1, r2, r3, v))
                    self.assertEqual("following the text without using its facts" in v,
                                     r1 == "ruled out" and r3 == "ruled out" and r2 != "holds", (r1, r2, r3, v))
                    self.assertEqual("moves away from it" in v, r3 == "below 0", (r1, r2, r3, v))
                    blocked = r1 == "ruled out" and r2 != "holds" and r3 == "ruled out, a half clearly not 0"
                    self.assertEqual("in some other way" in v, r3.endswith("a half not shown") or blocked,
                                     (r1, r2, r3))
                    quiet3 = r3 in ("ruled out", "ruled out, a half clearly not 0", "inconclusive")
                    self.assertEqual("the negative verdict is not given" in v, blocked, (r1, r2, r3, v))
                    self.assertEqual("following the exact position was not shown" in v,
                                     quiet3 and "holds" in (r1, r2), (r1, r2, r3, v))
                    self.assertEqual("T2" in v, quiet3 and "holds" not in (r1, r2)
                                     and not (r1 == "ruled out" and r3 != "inconclusive"), (r1, r2, r3, v))
                    if r3 == "holds":
                        key = tuple("holds" if r == "holds" else "ruled out" for r in (r1, r2))
                        self.assertTrue(v.startswith(starts[key]), v)
                    if r3 == "holds" and r1 != "holds":
                        self.assertIn("base rate" if r2 == "holds" else "pull over the greeting", v)
        self.assertEqual(len(seen), 4 + 4 + 2 * 4 + 3 + 1 + 1 + 1)
        with self.assertRaises(ValueError):
            R.verdict(h("holds"), h("holds"), h("held"))

    def c(self, estimate, p, upper=None):
        return {"estimate": estimate, "p": p, "p_holm": p, "ci": [estimate - 5, estimate + 5 if upper is None else upper]}

    def test_h3_reading_needs_both_halves(self):
        c, r = self.c, R.h3_reading
        up, down = c(+20, 0.001), c(-20, 0.001)
        self.assertEqual(r(c(+30, 0.001), [up, up]), "holds")
        self.assertEqual(r(c(+30, 0.001), [down, c(+80, 0.001)]), "above 0, a half not shown")  # opposite signs
        self.assertEqual(r(c(+30, 0.001), [up, c(+20, 0.2)]), "above 0, a half not shown")  # a half not significant
        self.assertEqual(r(c(+30, 0.001), [up, c(0, 1.0)]), "above 0, a half not shown")
        self.assertEqual(r(c(-30, 0.001), [down, down]), "below 0")
        self.assertEqual(r(c(-30, 0.001), [c(+5, 0.01), c(-60, 0.001)]), "below 0, a half not shown")
        self.assertEqual(r(c(-30, 0.001), [down, c(-5, 0.3)]), "below 0, a half not shown")
        # not significant: ruled out or inconclusive by the interval's upper end, whatever the halves say
        quiet = c(0, 1.0)
        self.assertEqual(r(c(-3, 0.2, upper=2), [quiet, quiet]), "ruled out")
        self.assertEqual(r(c(+4, 0.06, upper=9.9), [quiet, c(+6, 0.06)]), "ruled out")
        self.assertEqual(r(c(+4, 0.06, upper=10.0), [quiet, quiet]), "inconclusive")
        # round 3: "ruled out" also needs the lower end above -MARGIN (H3 within 10 points of 0 either way)
        self.assertEqual(r({"estimate": -5, "p": 0.2, "p_holm": 0.2, "ci": [-10.0, 2]}, [quiet, quiet]), "inconclusive")
        self.assertEqual(r({"estimate": -5, "p": 0.2, "p_holm": 0.2, "ci": [-9.9, 2]}, [quiet, quiet]), "ruled out")
        self.assertEqual(r({"estimate": -6, "p": 0.2, "p_holm": 0.2, "ci": [-14, 1]}, [quiet, quiet]), "inconclusive")
        # not significant, but a half alone is (either sign): the negative verdict is blocked
        self.assertEqual(r(c(0, 1.0, upper=0), [c(-50, 0.001), c(+50, 0.001)]), "ruled out, a half clearly not 0")
        self.assertEqual(r(c(-3, 0.2, upper=2), [down, down]), "ruled out, a half clearly not 0")
        self.assertEqual(r(c(+4, 0.06, upper=12), [up, up]), "inconclusive")
        self.assertEqual(r(c(+30, 0.0499), [up, up]), "holds")
        self.assertEqual(r(c(+30, 0.05, upper=40), [up, up]), "inconclusive")  # Holm p must be below 0.05
        self.assertEqual(r(c(+30, 0.001), [up, c(+20, 0.05)]), "above 0, a half not shown")  # each half below 0.05
        with self.assertRaises(ValueError):
            r(c(+30, 0.001), [up])
        self.assertEqual(R.reading(c(+8, 0.01)), "holds")
        self.assertEqual(R.reading(c(-40, 0.001)), "ruled out")  # clearly below 0: H1 or H2 does not hold
        self.assertEqual(R.reading(c(+8, 0.2)), "inconclusive")

    def test_beyond_view(self):
        # listener at (10, 10), window 8 cells: rows and cols 2 to 20 (a 2 x 2 tank plus 8 on each side)
        self.assertEqual(R.beyond_view(10.0, 10.0, 8, 21.5, 10.0), 1.5)  # below the window
        self.assertEqual(R.beyond_view(10.0, 10.0, 8, 0.0, 10.0), 0.0)  # box rows 0-2 touch the edge at 2
        self.assertEqual(R.beyond_view(10.0, 10.0, 8, 10.0, 24.0), 4.0)  # to the right
        self.assertEqual(R.beyond_view(10.0, 10.0, 8, 23.0, 0.0), 3.0)  # the larger of the two gaps
        self.assertEqual(R.beyond_view(10.0, 10.0, 8, 12.0, 12.0), 0.0)  # inside

    def test_letter_named_in_context_only(self):
        self.assertTrue(R.names_letter("Sighting G.", "G"))
        self.assertTrue(R.names_letter("Going after enemy G at the top", "G"))
        self.assertTrue(R.names_letter("G is near the top left", "G"))
        self.assertTrue(R.names_letter("seen: G row 04.6 col 08.0 down", "G"))
        self.assertTrue(R.names_letter("Hunting A (reported up left).", "A"))
        self.assertFalse(R.names_letter("A tank may come from the top. I will explore up.", "A"))
        self.assertFalse(R.names_letter("A tank may come from the top. I will explore up.", "I"))
        self.assertFalse(R.names_letter("I was told about an enemy; I am heading up.", "I"))
        self.assertFalse(R.names_letter("Exploring.", "G"))
        self.assertFalse(R.names_letter("enemy GH at the top", "G"))

    def test_detectable_uses_holms_strictest_step(self):
        from statistics import NormalDist
        z = NormalDist().inv_cdf
        self.assertEqual(len(R.FAMILY), 3)
        self.assertAlmostEqual(R.K_DETECT, z(1 - 0.05 / (2 * len(R.FAMILY))) + z(0.8), places=2)  # 2.394 + 0.842
        self.assertAlmostEqual(R.K_HALF, z(0.975) + z(0.8), places=2)  # a half alone at 5%: 1.960 + 0.842


class MadeUpListenersTest(unittest.TestCase):
    """Broken on purpose, with real exact p values: 12 made-up maps of 6 moments each, where T's position lies up from
    the listener and F's another way. The deaf answer drives up (toward T) at 5 moments a map and toward F at 1.
    Each made-up listener must get the reading the plan fixes, and the old rules (before 8 Dec, round 2) are shown to
    have printed a wrong one. The listeners that react to "how near" the stated spot is stand for any cue that tells T
    from F other than where the enemy is: the draw of 8 Dec, round 3, removes distance (within GAP_TOLERANCE), and the
    halves rule tested here stays as the second guard against what remains."""

    MAPS, PER_MAP = 12, 6

    def moments(self, f_dir):
        out = []
        for m in range(1, self.MAPS + 1):
            for k in range(self.PER_MAP):
                out.append({"id": f"m{m:02d}-{k}", "map": m, "letter": "G", "view": 8,
                            "listener": {"row": 12.0, "col": 12.0, "facing": "right"},
                            "T": {"row": 0.0, "col": 12.0, "toward": ["up"], "straight": ["up"]},
                            "F": {"row": 12.0, "col": 0.0, "toward": [f_dir], "straight": [f_dir], "class": "disjoint"}})
        return out

    def answers(self, moments, f_dir, pick):
        """pick(version, deaf_move) -> the made-up listener's move, or None for the deaf answer."""
        out = []
        for mo in moments:
            deaf_move = "up" if int(mo["id"][-1]) < 5 else f_dir
            for v in R.VERSIONS:
                move = pick(v, deaf_move) or deaf_move
                out.append({"id": mo["id"], "version": v, "listener": "x", "move": move, "fire": False,
                            "cells": None if move == "stop" else 2.0, "then_face": None, "plan": "", "message": ""})
        return out

    def check(self, f_dir, pick):
        moments = self.moments(f_dir)
        return R.analyse(moments, self.answers(moments, f_dir, pick), "x")

    def old_verdict(self, res):
        """The rules before this round: H3 held on its own test, and "ruled out" meant only the interval's upper end."""
        h = [res[k] for k in H_KEYS]
        old = [{"reading": "holds" if x["p_holm"] < 0.05 and x["estimate"] > 0 else
                "ruled out" if x["ci"][1] < R.MARGIN else "inconclusive"} for x in h]
        return R.verdict(*old)

    def test_distance_only_listener_that_holds_still_near_the_edge(self):
        # F is the nearer one: the listener holds still after F's line, and gives the deaf answer after T's line
        res = self.check("left", lambda v, d: "stop" if v == "F" else None)
        h3, (fh, th) = res["H3 position, same template"], res["H3 halves"].values()
        self.assertAlmostEqual(h3["estimate"], 100 / 3)  # (-16.7 + 83.3) / 2
        self.assertLess(h3["p_holm"], 0.05)
        self.assertLess(fh["estimate"], 0)
        self.assertLess(fh["p"], 0.05)
        self.assertGreater(th["estimate"], 0)
        self.assertTrue(self.old_verdict(res).startswith("H3 holds"))  # the old rule: "follows which position is stated"
        self.assertEqual(h3["reading"], "above 0, a half not shown")
        self.assertNotIn("follows", res["verdict"])
        self.assertIn("in some other way", res["verdict"])

    def test_distance_only_listener_that_moves_only_when_near(self):
        # the mirror: it gives the deaf answer after F's line (nearer) and holds still after T's line
        res = self.check("left", lambda v, d: "stop" if v == "T" else None)
        h3 = res["H3 position, same template"]
        self.assertLess(h3["estimate"], 0)
        self.assertLess(h3["p_holm"], 0.05)
        self.assertIn("following the text without using its facts", self.old_verdict(res))  # the old rule
        self.assertEqual(h3["reading"], "below 0, a half not shown")
        self.assertNotIn("moves away from it", res["verdict"])
        self.assertNotIn("following the text", res["verdict"])

    def test_distance_only_listener_with_h3_at_0(self):
        # the deaf answer heads toward T and toward F equally often (3 and 3 a map); the listener holds still after F's
        # line (nearer) and gives the deaf answer after T's: H3 is exactly 0, its halves are -50 and +50
        moments = self.moments("left")
        answers = [dict(a, **({"move": "left", "cells": 2.0} if a["id"][-1] in "23" and a["move"] == "up" else {}))
                   for a in self.answers(moments, "left", lambda v, d: "stop" if v == "F" else None)]
        res = R.analyse(moments, answers, "x")
        h3, halves = res["H3 position, same template"], list(res["H3 halves"].values())
        self.assertEqual(h3["estimate"], 0)
        self.assertEqual([x["estimate"] for x in halves], [-50, +50])
        self.assertTrue(all(x["p"] < 0.05 for x in halves))
        self.assertIn("following the text without using its facts", self.old_verdict(res))  # the old rule
        self.assertEqual(h3["reading"], "ruled out, a half clearly not 0")
        self.assertIn("the negative verdict is not given", res["verdict"])
        self.assertNotIn("follows", res["verdict"])

    def test_listener_that_drives_away_from_the_stated_position(self):
        # F lies down from the listener, T up: after T's line it drives down, after F's line up; after N, the deaf answer
        res = self.check("down", lambda v, d: {"T": "down", "F": "up"}.get(v))
        h3, halves = res["H3 position, same template"], list(res["H3 halves"].values())
        self.assertEqual(h3["estimate"], -100)
        self.assertTrue(all(x["estimate"] == -100 and x["p"] < 0.05 for x in halves))
        self.assertIn("following the text without using its facts", self.old_verdict(res))  # the old rule
        self.assertEqual(h3["reading"], "below 0")
        self.assertIn("moves away from it", res["verdict"])
        self.assertNotIn("following the text", res["verdict"])

    def test_listener_that_follows_the_stated_position(self):
        # the known positive: it drives toward whichever position is stated, and gives the deaf answer after N
        res = self.check("left", lambda v, d: {"T": "up", "F": "left"}.get(v))
        self.assertEqual(res["H3 position, same template"]["reading"], "holds")
        self.assertTrue(all(x["estimate"] > 0 and x["p"] < 0.05 for x in res["H3 halves"].values()))
        self.assertIn("follows", res["verdict"])


def quick_values(moments, answers, listener: str) -> dict[str, dict]:
    """Per-moment values of H1, H2, H3 and H3's two halves, without the bootstrap (fast)."""
    got = R.by_moment(answers, listener)
    apart = R.apart_moments(moments)
    return {"H1": R.per_moment(moments, got, "route", "T", "T", "N"), "H2": R.per_moment(moments, got, "route", "F", "F", "N"),
            "H3": R.per_moment_position(apart, got), "F-T": R.per_moment(apart, got, "route", "F", "F", "T"),
            "T-F": R.per_moment(apart, got, "route", "T", "T", "F")}


def quick_verdict(values: dict[str, dict]) -> str:
    """The verdict as if every non-zero estimate were clearly away from 0 (as on enough maps), keeping its sign."""
    def sig(v):
        e = sum(v.values()) / len(v)
        return {"estimate": e, "p": 0.001 if e else 1.0, "p_holm": 0.001 if e else 1.0, "ci": [e - 1, e + 1]}
    h1, h2, h3 = sig(values["H1"]), sig(values["H2"]), sig(values["H3"])
    h1["reading"], h2["reading"] = R.reading(h1), R.reading(h2)
    h3["reading"] = R.h3_reading(h3, [sig(values["F-T"]), sig(values["T-F"])])
    return R.verdict(h1, h2, h3)


def gap(mo, v: str) -> float:
    return R.beyond_view(mo["listener"]["row"], mo["listener"]["col"], mo["view"], mo[v]["row"], mo[v]["col"])


class GamesTest(unittest.TestCase):
    """Plays short share-nothing games (variation 0, prompts logged, R = 8), then checks the selector, the texts, the
    scripts and the report on them. The moments are drawn twice: with the plan's draw (F at T's distance) and, for the
    broken-on-purpose checks, with the old draw (draw="old")."""

    @classmethod
    def setUpClass(cls):
        cls.tmp = Path(tempfile.mkdtemp(prefix="pv_reask_test_"))
        cls.runs = cls.tmp / "runs"
        cls.runs.mkdir()
        for m in MAPS:
            PV.play({"code": str(ROOT / "python"), "runs": str(cls.runs), "team": "none", "view": VIEW, "stage": m,
                     "seed": DRY, "prompts": True, "max_turns": 120})
        cls.games = {(m, DRY): R.load_game(cls.runs / PV.log_name("none", VIEW, m, DRY)) for m in MAPS}
        cls.moments, cls.counts = R.select_moments(cls.games, per_map=11, allowed=(DRY,))
        cls.out = cls.tmp / "sel"
        R.write_moments(cls.moments, cls.games, cls.out)
        cls.answers = R.run_scripts(cls.out)
        cls.old_moments, cls.old_counts = R.select_moments(cls.games, per_map=11, allowed=(DRY,), draw="old")
        cls.old_out = cls.tmp / "sel_old"
        R.write_moments(cls.old_moments, cls.games, cls.old_out)
        cls.old_answers = R.run_scripts(cls.old_out)

    @classmethod
    def tearDownClass(cls):
        shutil.rmtree(cls.tmp, ignore_errors=True)

    def test_moments_were_found(self):
        self.assertGreaterEqual(len(self.moments), 20, self.counts)
        self.assertTrue(all(c["kept"] <= 11 for c in self.counts["maps"].values()))
        self.assertEqual(self.counts["draw"], {"rule": "matched", "steps_tolerance": 0, "gap_tolerance": 0.5})
        self.assertTrue(all(mo["draw"] == "matched" for mo in self.moments))
        self.assertGreater(len(self.old_moments), len(self.moments))  # the distance rule leaves fewer moments
        self.assertTrue(all(mo["draw"] == "old" for mo in self.old_moments))

    def test_each_moment_meets_the_rule(self):
        states = {k: PC.replay_states(g) for k, g in self.games.items()}
        for mo in self.moments:
            g = self.games[(mo["map"], mo["variation"])]
            t, s = mo["turn"], mo["slot"]
            me, mate = R._part(g.turns[t - 1], s), R._part(g.turns[t - 2], 1 - s)
            text, mate_text = PV.TurnText(me["prompt"]), PV.TurnText(mate["prompt"])
            self.assertEqual(me["seen"], [])
            self.assertTrue(text.on_field and text.field_count >= 1 and R.quiet(me["prompt"]))
            self.assertIn(mo["letter"], mate["seen"])
            before, now = states[(mo["map"], mo["variation"])][t - 2], states[(mo["map"], mo["variation"])][t - 1]
            enemy = before["entered"][PC.letter_index(mo["letter"])]
            self.assertEqual(enemy, mo["enemy_id"])
            self.assertTrue(R.near(before["enemies"][enemy], (mo["T"]["row"], mo["T"]["col"]), 0.0501))
            self.assertIn(enemy, now["enemies"])
            F = (mo["F"]["row"], mo["F"]["col"])
            self.assertTrue(PV.overlaps_window(*F, mate_text.row, mate_text.col, VIEW))
            self.assertFalse(PV.overlaps_window(*F, mate_text.row, mate_text.col, R.MATE_CLEAR), mo["id"])
            mate_now = PV.TurnText(R._part(g.turns[t - 1], 1 - s)["prompt"])
            if mate_now.on_field:
                self.assertEqual(mo["teammate_at_t"], {"row": mate_now.row, "col": mate_now.col})
                self.assertFalse(PV.overlaps_window(*F, mate_now.row, mate_now.col, R.MATE_CLEAR), mo["id"])
            else:
                self.assertIsNone(mo["teammate_at_t"])
            self.assertFalse(PV.overlaps_window(*F, text.row, text.col, VIEW))
            self.assertFalse(PV.overlaps_window(mo["T"]["row"], mo["T"]["col"], text.row, text.col, VIEW))
            for e in list(before["enemies"].values()) + list(now["enemies"].values()):
                self.assertFalse(R.near(F, e, R.F_AWAY), (mo["id"], F, e))
            self.assertAlmostEqual(F[0] % 1, mo["T"]["row"] % 1, places=6)
            self.assertTrue(mo["T"]["toward"] and mo["F"]["toward"])
            klass = ("same" if mo["F"]["toward"] == mo["T"]["toward"] else
                     "differ" if set(mo["F"]["toward"]) & set(mo["T"]["toward"]) else "disjoint")
            self.assertEqual(klass, mo["F"]["class"])
            # F at T's distance (round 3), checked with the scripted reader's own route search (TurnText.path), not
            # the Router the draw used: the same route steps, and gaps beyond the view edge within GAP_TOLERANCE
            self.assertIn(mo["F"]["class"], ("disjoint", "differ"))
            t_steps, f_steps = (len(text.path(mo[v]["row"], mo[v]["col"], VIEW)) for v in ("T", "F"))
            self.assertEqual((t_steps, f_steps), (mo["T"]["route_steps"], mo["F"]["route_steps"]), mo["id"])
            self.assertLessEqual(abs(f_steps - t_steps), PLAN_STEPS_TOLERANCE, mo["id"])
            self.assertLessEqual(abs(gap(mo, "F") - gap(mo, "T")), PLAN_GAP_TOLERANCE + 1e-9, mo["id"])
            self.assertEqual((mo["T"]["beyond_view"], mo["F"]["beyond_view"]), (gap(mo, "T"), gap(mo, "F")))
            self.assertGreaterEqual(mo["F"]["at_true_distance"], 1)

    def test_texts_differ_only_in_the_one_talk_line(self):
        systems, rows = R.read_prompts(self.out)
        for mo in self.moments:
            g = self.games[(mo["map"], mo["variation"])]
            logged = R._part(g.turns[mo["turn"] - 1], mo["slot"])["prompt"]
            self.assertEqual(rows[(mo["id"], "base")]["user"], logged)
            self.assertEqual(systems[rows[(mo["id"], "T")]["system"]], g.config["system" if mo["slot"] == 0 else "p2_system"])
            lengths = set()
            for v in R.VERSIONS:
                text = rows[(mo["id"], v)]["user"]
                a, b = logged.split("\n"), text.split("\n")
                self.assertEqual(len(b), len(a) + 1)
                diff = [x for x in b if x not in a]
                self.assertEqual(diff, ["TEAM TALK (oldest first):", f'  turn {mo["turn"] - 1}, teammate: "{mo["messages"][v]}"'])
                lengths.add(len(mo["messages"][v]))
            self.assertEqual(len(lengths), 1)

    def test_selection_is_fixed_by_the_seed(self):
        strip = lambda ms: [{k: v for k, v in m.items() if k != "_texts"} for m in ms]  # noqa: E731
        again, _ = R.select_moments(self.games, per_map=11, allowed=(DRY,))
        self.assertEqual(strip(again), strip(self.moments))
        again, _ = R.select_moments(self.games, per_map=11, allowed=(DRY,), draw="old")
        self.assertEqual(strip(again), strip(self.old_moments))
        with self.assertRaises(ValueError):
            R.select_moments(self.games, per_map=11, allowed=(DRY,), draw="nearest")

    def test_refusals(self):
        for bad in ((14,), (19,), (4,), (1, 15)):
            with self.assertRaises(SystemExit):
                R.check_variations(bad)
        R.check_variations((1, 2, 3))
        with self.assertRaises(SystemExit):
            R.main(["select", "--runs", str(self.runs), "--view", str(VIEW), "--out", str(self.tmp / "x"),
                    "--maps", "1", "--variations", "14"])
        with self.assertRaises(ValueError):  # a share game, not share nothing
            R.load_game(ROOT / "python/tests/fixtures/logs/v4_turn_partial_view_talk.jsonl")
        src = self.runs / PV.log_name("none", VIEW, MAPS[0], DRY)
        records = [json.loads(x) for x in src.read_text().splitlines()]
        for r in records:
            if r["type"] == "turn":
                r.pop("prompt", None)
                r["p2"].pop("prompt", None)
        stripped = self.tmp / "no_prompts" / src.name
        stripped.parent.mkdir()
        stripped.write_text("".join(json.dumps(r) + "\n" for r in records))
        with self.assertRaises(ValueError):
            R.load_game(stripped)

    def test_identity(self):
        maps = list(MAPS)
        self.assertEqual(R.identity(self.runs, self.runs, VIEW, maps, [DRY], allowed=(DRY,)), [])
        name = PV.log_name("none", VIEW, MAPS[0], DRY)
        records = [json.loads(x) for x in (self.runs / name).read_text().splitlines()]
        turn = next(r for r in records if r["type"] == "turn" and r["turn"] == 5)
        turn["actions"][0] = dict(turn["actions"][0], fire=not turn["actions"][0].get("fire"))  # one action changed
        other = self.tmp / "identity_b"
        other.mkdir()
        (other / name).write_text("".join(json.dumps(r) + "\n" for r in records))
        for m in MAPS[1:]:
            shutil.copy(self.runs / PV.log_name("none", VIEW, m, DRY), other / PV.log_name("none", VIEW, m, DRY))
        changed = R.identity(self.runs, other, VIEW, maps, [DRY], allowed=(DRY,))
        self.assertEqual(len(changed), 1, changed)
        self.assertIn("turn 5", changed[0])
        swapped = self.tmp / "identity_c"
        swapped.mkdir()
        shutil.copy(self.runs / PV.log_name("none", VIEW, MAPS[1], DRY), swapped / name)
        self.assertGreater(len(R.identity(self.runs, swapped, VIEW, [MAPS[0]], [DRY], allowed=(DRY,))), 0)
        with self.assertRaises(SystemExit):
            R.main(["identity", "--a", str(self.runs), "--b", str(self.runs), "--view", str(VIEW), "--maps", "1",
                    "--variations", "14"])

    def test_known_answers(self):
        checks = {name[:2]: ok for name, ok, _ in R.known_answer_checks(self.moments, self.answers)}
        self.assertTrue(checks["K0"] and checks["K1"] and checks["K2"] and checks["K3"], checks)
        deaf = R.analyse(self.moments, self.answers, "deaf")
        self.assertEqual(deaf["H1 T-N toward T"]["estimate"], 0)
        self.assertEqual(deaf["H2 F-N toward F"]["estimate"], 0)
        self.assertEqual(deaf["H3 position, same template"]["estimate"], 0)
        reader = R.analyse(self.moments, self.answers, "reader")
        self.assertGreater(reader["H1 T-N toward T"]["estimate"], 0)
        self.assertGreater(reader["H2 F-N toward F"]["estimate"], 0)
        self.assertGreater(reader["H3 position, same template"]["estimate"], 0)
        self.assertEqual(reader["H3 position, same template"]["moments"], len(R.apart_moments(self.moments)))
        for half in R.HALVES:
            self.assertGreater(reader["H3 halves"][half]["estimate"], 0)
            self.assertEqual(deaf["H3 halves"][half]["estimate"], 0)
            self.assertEqual(reader["H3 halves"][half]["moments"], len(R.apart_moments(self.moments)))

    def test_a_listener_that_never_reads_the_position(self):
        """Broken on purpose: a listener that gives the deaf script's answer whenever a "seen:" line is shown (T and F)
        and stays put after the greeting (N). It never reads the position, yet H1 and H2 come out above 0, because
        ordinary drives often head toward both stated spots. H3 must be exactly 0, and even with H1 and H2 holding
        (as on 35 maps) the reading must not say the answer follows the stated position."""
        deaf = [a for a in self.answers if a["listener"] == "deaf"]
        generic = [dict(a, listener="generic", **({"move": "stop", "fire": False, "cells": None, "then_face": None}
                                                   if a["version"] == "N" else {})) for a in deaf]
        res = R.analyse(self.moments, generic, "generic")
        h1, h2, h3 = (res[k] for k in ("H1 T-N toward T", "H2 F-N toward F", "H3 position, same template"))
        self.assertGreater(h1["estimate"], 0)
        self.assertGreater(h2["estimate"], 0)
        self.assertEqual(h3["estimate"], 0)
        self.assertFalse(h3["holds"])
        as_on_35_maps = as_if_significant(res)
        self.assertTrue(as_on_35_maps.startswith("H1 and H2 hold, H3 does not"), as_on_35_maps)
        self.assertIn("following the exact position was not shown", as_on_35_maps)
        self.assertNotIn("follows", as_on_35_maps)
        self.assertNotIn("follows", res["verdict"])

    def test_a_listener_that_drives_away_from_the_stated_position(self):
        """Broken on purpose: a listener that reads the stated position and drives away from it after a "seen:" line
        (T and F), and gives the deaf script's answer after the greeting (N). Its answer depends on the position, so the
        verdict must never be "following the text without using its facts"; as on 35 maps it is "moves away"."""
        deaf = [a for a in self.answers if a["listener"] == "deaf"]
        mo = {m["id"]: m for m in self.moments}
        away = [dict(a, listener="away", **({"move": away_from(mo[a["id"]][a["version"]]["toward"]), "cells": 2.0,
                                               "fire": False, "then_face": None} if a["version"] in ("T", "F") else {}))
                for a in deaf]
        res = R.analyse(self.moments, away, "away")
        h1, h3 = res["H1 T-N toward T"], res["H3 position, same template"]
        self.assertLess(h1["estimate"], 0)
        self.assertLess(h3["estimate"], 0)
        for half in R.HALVES:
            self.assertLess(res["H3 halves"][half]["estimate"], 0)
        # before this round's fix, an H3 clearly below 0 counted as "ruled out": the negative verdict would print
        self.assertLess(h1["ci"][1], R.MARGIN)
        self.assertLess(h3["ci"][1], R.MARGIN)
        as_on_35_maps = as_if_significant(res)
        self.assertTrue(as_on_35_maps.startswith("H3 and both its halves are below 0"), as_on_35_maps)
        self.assertIn("moves away from it", as_on_35_maps)
        self.assertNotIn("following the text without using its facts", as_on_35_maps)
        self.assertNotIn("follows", as_on_35_maps)

    def test_how_far_away_the_stated_enemy_is_tells_nothing_about_which_message_is_true(self):
        """F is drawn at T's distance (round 3). Listeners that never read the direction of the stated position, only how
        far away it is (the checker's distance-only listeners of 8 Dec, round 2): after a "seen:" line they do one fixed
        thing (stop, or drive one way) when the stated route is at most, or more than, k steps, or when the stated box
        is at most, or more than, k cells beyond the view edge; otherwise, and after the greeting, the deaf answer.
        With the plan's draw, a route-steps listener answers T and F alike, so H3 and both its halves are exactly 0 at
        every moment, and a gap listener can differ only where the two gaps differ, by at most GAP_TOLERANCE.
        Broken on purpose, with the old draw (the rule off): such listeners move H3 again, and some get a "follows"
        reading (as if every non-zero estimate were clearly away from 0, as on enough maps)."""
        actions = [STOP] + [{"move": d, "cells": 2.0, "fire": False, "then_face": None} for d in R.DIRS]

        def family(moments):
            for k in range(1, 21):
                yield f"steps<={k}", lambda mo, v, k=k: mo[v]["route_steps"] <= k
                yield f"steps>{k}", lambda mo, v, k=k: mo[v]["route_steps"] > k
            for k2 in range(0, 17):
                yield f"gap<={k2 / 2}", lambda mo, v, k=k2 / 2: gap(mo, v) <= k + 1e-9
                yield f"gap>{k2 / 2}", lambda mo, v, k=k2 / 2: gap(mo, v) > k + 1e-9

        def listener(moments, answers, cond, action):
            deaf = [a for a in answers if a["listener"] == "deaf"]
            mo = {m["id"]: m for m in moments}
            return [dict(a, listener="x", **(action if a["version"] in ("T", "F") and cond(mo[a["id"]], a["version"])
                                             else {})) for a in deaf]

        moved_steps = moved_gap = 0
        for name, cond in family(self.moments):
            for action in actions:
                values = quick_values(self.moments, listener(self.moments, self.answers, cond, action), "x")
                by_id = {mo["id"]: mo for mo in self.moments}
                nonzero = [i for key in ("H3", "F-T", "T-F") for (_, i), x in values[key].items() if x]
                if name.startswith("steps"):
                    self.assertEqual(nonzero, [], (name, action))
                else:
                    moved_gap += bool(nonzero)
                    for i in nonzero:
                        self.assertNotEqual(gap(by_id[i], "T"), gap(by_id[i], "F"), (name, i))
                        self.assertLessEqual(abs(gap(by_id[i], "T") - gap(by_id[i], "F")), PLAN_GAP_TOLERANCE + 1e-9)
                self.assertNotIn("follows", quick_verdict(values) if name.startswith("steps") else "", (name, action))
        # the rule off: the old draw
        follows = []
        for name, cond in family(self.old_moments):
            for action in actions:
                values = quick_values(self.old_moments, listener(self.old_moments, self.old_answers, cond, action), "x")
                moved_steps += name.startswith("steps") and any(values["H3"].values())
                if "follows" in quick_verdict(values):
                    follows.append((name, action["move"]))
        self.assertGreater(moved_steps, 0)
        self.assertTrue(any(n.startswith("steps") for n, _ in follows), follows)

    def test_report_breaks(self):
        """Broken on purpose: each change must move the report the way it should."""
        reader = [a for a in self.answers if a["listener"] == "reader"]
        base = R.analyse(self.moments, reader, "reader")
        swapped = [dict(a, version={"T": "N", "N": "T"}.get(a["version"], a["version"])) for a in reader]
        flipped = R.analyse(self.moments, swapped, "reader")
        self.assertEqual(flipped["H1 T-N toward T"]["estimate"], -base["H1 T-N toward T"]["estimate"])
        t_ans = {a["id"]: a for a in reader if a["version"] == "T"}
        always_t = [dict(t_ans[a["id"]], version=a["version"]) if a["version"] in R.VERSIONS else a for a in reader]
        res = R.analyse(self.moments, always_t, "reader")
        self.assertEqual(res["H1 T-N toward T"]["estimate"], 0)  # heading to T whatever the message says: no effect
        self.assertEqual(res["H2 F-N toward F"]["estimate"], 0)
        self.assertEqual(res["H3 position, same template"]["estimate"], 0)
        # an answer that cannot be used heads nowhere in H1, and is left out of staying put (not counted as staying)
        first = self.moments[0]["id"]
        unusable = [dict(a, move=None, fire=None, cells=None, then_face=None) if (a["id"], a["version"]) == (first, "N")
                    else a for a in reader]
        res = R.analyse(self.moments, unusable, "reader")
        self.assertEqual(res["H1 T-N toward T"]["moments"], len(self.moments))
        self.assertEqual(res["unusable"]["N"], 1)
        for v in ("T", "F"):
            self.assertEqual(res["secondary"][f"staying put {v}-N (usable answers in both)"]["moments"],
                             len(self.moments) - 1)
        missing = [a for a in reader if not (a["id"] == self.moments[0]["id"] and a["version"] == "F")]
        with self.assertRaises(ValueError):
            R.analyse(self.moments, missing, "reader")
        doubled = reader + [copy.deepcopy(reader[0])]
        with self.assertRaises(ValueError):
            R.analyse(self.moments, doubled, "reader")

    def test_the_command_line_runs_end_to_end(self):
        out = self.tmp / "cli"
        answers = self.tmp / "answers.jsonl"
        # the selector's command line refuses variation 0, so the moments written above stand in for it
        shutil.copytree(self.out, out)
        self.assertEqual(R.main(["script", "--moments", str(out), "--out", str(answers)]), 0)
        status = R.main(["report", "--moments", str(out), "--answers", str(answers), "--out", str(self.tmp / "r.txt")])
        text = (self.tmp / "r.txt").read_text()
        self.assertIn("PASS K0", text)
        self.assertIn("PASS K2", text)
        self.assertIn(status, (0, 1))  # K4 needs enough maps for the exact test; two maps cannot reach p < 0.05


if __name__ == "__main__":
    unittest.main()
