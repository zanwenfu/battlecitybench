"""The partial view's run tools (results/2026-12-07-partial-view/tools/pv_common.py, pv_window.py, pv_report.py and
pv_gate.py; research_notes/partial_view_plan_2026-12-07.md, sections 2, 5, 7 and 8). Free: script players only, no model.

The whole games here use variations 0 and 4 only: 1-3 are the practice seeds and 14-19 the test seeds. No outcome is
read, only whether the tools compute what the plan says.

    python -m unittest python/tests/test_pv_tools.py
"""

import importlib.util
import json
import random
import sys
import tempfile
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

ROOT = Path(__file__).resolve().parents[2]
TOOLS = ROOT / "results" / "2026-12-07-partial-view" / "tools"


def load(name, path):
    spec = importlib.util.spec_from_file_location(name, path)
    module = importlib.util.module_from_spec(spec)
    write, sys.dont_write_bytecode = sys.dont_write_bytecode, True  # no compiled copies beside the tools
    try:
        sys.modules[name] = module
        spec.loader.exec_module(module)
    finally:
        sys.dont_write_bytecode = write
    return module


C = load("pv_common", TOOLS / "pv_common.py")
W = load("pv_window", TOOLS / "pv_window.py")
G = load("pv_gate", TOOLS / "pv_gate.py")
REP = load("pv_report", TOOLS / "pv_report.py")
HP = load("haiku_power_for_test", ROOT / "results" / "2026-11-15-haiku-team-power" / "tools" / "haiku_power.py")


class StatisticsTest(unittest.TestCase):
    def test_the_interval_is_the_house_helper_line_for_line(self):
        mean = lambda ms: sum(sum(g) for g in ms) / sum(len(g) for g in ms)  # noqa: E731
        wins = {m: [100.0 * ((m * 7 + v) % 3 == 0) - 100.0 * ((m + v) % 4 == 0) for v in (1, 2, 3)] for m in range(1, 36)}
        rnd = random.Random(5)  # values with no ties, so neighbouring order statistics differ
        spread = {m: [rnd.uniform(-50, 50) for _ in range(3)] for m in range(1, 36)}
        for groups in (wins, spread):
            self.assertEqual(C.boot(groups), HP.boot([groups[m] for m in sorted(groups)], mean))

    def test_the_exact_test_is_the_house_sign_flip(self):
        self.assertEqual(C.exact_p({1: [100.0], 2: [100.0], 3: [100.0]}), 0.25)
        groups = {m: [100.0 * (m % 2), -100.0 * (m % 3 == 0)] for m in range(1, 36)}
        self.assertEqual(C.exact_p(groups), C.ST.signflip(groups))
        with self.assertRaises(ValueError):
            C.exact_p({1: [0.5], 2: [1.0]})

    def test_p2b_is_tested_doubled_and_estimated_undoubled(self):
        pairs = {(m, v): (-50.0 if (m + v) % 2 else 50.0) - 50.0 * (m % 3 == 0) for m in range(1, 36) for v in (14, 15, 16)}
        c = C.contrast(pairs, scale=2.0)
        self.assertAlmostEqual(c["estimate"], sum(pairs.values()) / len(pairs))
        self.assertEqual(c["p"], C.ST.signflip({m: [2 * x for x in v] for m, v in C.by_map(pairs).items()}))

    def test_holm_is_the_house_helper(self):
        self.assertEqual(C.holm([0.01, 0.04, 0.03]), [0.03, 0.06, 0.06])


class WindowRuleTest(unittest.TestCase):
    """Section 2, steps 3-5."""

    def test_the_largest_size_within_two_points_of_the_best(self):
        self.assertEqual(W.pick_size({4: 10.0, 6: 12.0, 8: 10.5, 10: 9.0}), 8)
        self.assertEqual(W.pick_size({6: 12.0, 10: 10.0}), 10)  # exactly 2 points: within
        self.assertEqual(W.pick_size({6: 12.0, 10: 9.9}), 6)
        self.assertEqual(W.pick_size({4: -3.0}), 4)
        self.assertIsNone(W.pick_size({}))

    def test_rules_a_and_b(self):
        self.assertTrue(W.rule_a_holds(20, 100))
        self.assertFalse(W.rule_a_holds(21, 100))
        self.assertFalse(W.rule_a_holds(0, 0))
        self.assertTrue(W.rule_b_holds(95, 10))
        self.assertFalse(W.rule_b_holds(96, 10))
        self.assertFalse(W.rule_b_holds(95, 9))


def write_log(folder, turns, team="share", view=6, stage=1, seed=0):
    """A hand-made partial-view log: config, turn records, summary."""
    path = Path(folder) / f"pv-{team}_r{view}_stage{stage}_seed{seed}.jsonl"
    config = {"type": "config", "stage": str(stage), "seed": seed, "team": team, "view_window": view, "decision_ticks": 30}
    summary = {"type": "summary", "result": "won", "kills": {"basic": 1}, "p2": {"kills": {"basic": 1}}}
    path.write_text("\n".join(json.dumps(r) for r in [config, *turns, summary]) + "\n")
    return path


def turn(n, p1_seen=(), p2_seen=(), on_field=2, after=((64, 192), (128, 192)), killed=(), p1_msg="", p2_msg="",
         p1_plan="Turret.", p2_plan="Turret."):
    return {"type": "turn", "turn": n, "seen": list(p1_seen), "message": p1_msg, "decision": {"plan": p1_plan},
            "p2": {"seen": list(p2_seen), "message": p2_msg, "decision": {"plan": p2_plan}},
            "on_field": on_field, "killed": list(killed), "after": {"p1": after[0], "p2": after[1]},
            "actions": [{}, {}]}


class LogMeasuresTest(unittest.TestCase):
    def test_rule_a_counts_tanks_on_the_field_at_the_state_read(self):
        with tempfile.TemporaryDirectory() as folder:
            path = write_log(folder, [
                turn(1, p1_seen=["A", "B"], p2_seen=["A"], on_field=2, after=(None, (128, 192))),  # P1 then destroyed
                turn(2, p1_seen=[], p2_seen=["A", "B"], on_field=2),  # P1 was off the field at this state
                turn(3, p1_seen=[], p2_seen=[], on_field=1),  # one enemy: not a rule (a) turn
            ])
            c = C.Game(path).view_counts()
        self.assertEqual((c["rule_a_turns"], c["rule_a_sees_all"]), (3, 2))
        self.assertEqual(c["tank_turns"], 5)
        self.assertEqual((c["turns_seeing_none"], c["turns_seeing_all"]), (2, 2))

    def test_sightings_scramble_checks_and_message_first_kills(self):
        # Enemies A (id 10) and B (id 11). P1 writes at turn 1 that B is at row 3.0, col 12.0, and a false sighting of A;
        # P2 reads it at turn 2 and acts on B; P2 first sees B at turn 3 and destroys it then. P1 destroys A, never
        # reported near where it was; a grenade takes a third enemy.
        msg = "seen: B row 3.0 col 12.0 down; A row 20.0 col 1.5 left"
        turns = [
            turn(1, p1_seen=["B"], p1_msg=msg),
            turn(2, p2_plan="Sighting B."),
            turn(3, p2_seen=["B"], killed=[{"id": 11, "letter": "B", "by": 1, "how": "bullet"},
                                          {"id": 10, "letter": "A", "by": 0, "how": "bullet"},
                                          {"id": 12, "letter": "C", "by": 0, "how": "grenade"}]),
        ]
        states = [{"enemies": {10: (10.0, 10.0), 11: (3.0, 12.5)}, "entered": [10, 11, 12]}] * 3
        with tempfile.TemporaryDirectory() as folder:
            game = C.Game(write_log(folder, turns))
            sightings = C.deliveries(game)
            s = C.scramble_counts(game, states)
            m = C.message_first_counts(game, states)
        self.assertEqual([(x["turn"], x["reader"], x["ref"], x["letter"], x["acted"]) for x in sightings],
                         [(2, 1, 1, "B", True), (2, 1, 1, "A", False)])
        self.assertEqual(s, {"acted": 1, "acted_near_any": 1, "sightings": 2, "sightings_near_letter": 1, "answers": 6,
                             "sighting_answers": 1})
        self.assertEqual(m, {"bullet_kills_credited": 2, "message_first": 1, "grenade_kills": 1})
        # Seen before the message arrived: not first learned of from it. And a cell 1.5 away is not near.
        turns[1]["p2"]["seen"] = ["B"]
        far = [{"enemies": {10: (10.0, 10.0), 11: (4.5, 12.0)}, "entered": [10, 11, 12]}] * 3
        with tempfile.TemporaryDirectory() as folder:
            game = C.Game(write_log(folder, turns))
            self.assertEqual(C.message_first_counts(game, states)["message_first"], 0)
            turns[1]["p2"]["seen"] = []
            game = C.Game(write_log(folder, turns))
            self.assertEqual(C.message_first_counts(game, far)["message_first"], 0)
            self.assertEqual(C.scramble_counts(game, far)["acted_near_any"], 0)


class GateTest(unittest.TestCase):
    def test_the_haiku_pairs_give_the_published_talk_result(self):
        pairs = G.haiku_talk_pairs()
        c = C.contrast(pairs)
        self.assertEqual(len(pairs), 105)
        self.assertEqual(round(c["estimate"], 1), -5.7)
        self.assertEqual([round(x, 1) for x in c["ci"]], [-14.3, 2.9])
        self.assertAlmostEqual(c["se"], 4.4, delta=0.05)  # the plan's "SE_H about 4.4"

    def test_the_one_comparison(self):
        th = {"MDE_105": 20.0, "MDE_210": 14.0}

        def report(p1, holds=True, m2=True):
            fam = {"P1": {"estimate": p1, "holds": holds}, "P2a": {"estimate": 5.0, "holds": True},
                   "P2b": {"estimate": -3.0, "holds": False}}
            return {"family": fam, "M1": {"holds": True}, "M2": {"holds": m2}, "M3": {"holds": True},
                    "secondary": {"interaction_T": {"estimate": 12.0}}}

        self.assertTrue(G.compare(th, report(25.0))["verdict"].startswith("pass at 105"))
        self.assertTrue(G.compare(th, report(20.0))["verdict"].startswith("pass at 105"))
        self.assertTrue(G.compare(th, report(15.0))["verdict"].startswith("pass only at 210"))
        self.assertTrue(G.compare(th, report(10.0))["verdict"].startswith("fail"))
        self.assertTrue(G.compare(th, report(25.0, holds=False))["verdict"].startswith("fail"))
        self.assertTrue(G.compare(th, report(25.0, m2=False))["verdict"].startswith("fail"))
        self.assertTrue(G.compare(th, report(25.0))["interaction_below_MDE_105"])


class WholeArmsTest(unittest.TestCase):
    """The tools over real script games: every arm on map 1, variation 0 as the test games, the donors at variation 4."""

    @classmethod
    def setUpClass(cls):
        cls.folder = tempfile.TemporaryDirectory()
        cls.runs = Path(cls.folder.name)
        jobs = [("share", 6, 4), ("share", 26, 4)]
        jobs += [(team, view, 0) for team in ("share", "none", "share-trusting") for view in (6, 26)]
        for team, view, seed in jobs:
            cls.play(team, view, seed)
        for view in (6, 26):
            cls.play("scrambled", view, 0, donor=cls.runs / C.PV.log_name("share", view, 1, 4))
        cls.play(C.PV.HEED, None, 0)

    @classmethod
    def play(cls, team, view, seed, donor=None):
        job = {"code": str(ROOT / "python"), "runs": str(cls.runs), "team": team, "view": view, "stage": 1, "seed": seed,
               "prompts": False, "max_turns": None}
        if donor is not None:
            job.update(donor=str(donor), scramble=C.PV.SCRAMBLES[0])
        row = C.PV.play(job)
        assert row["result"] in C.PV.GAME_RESULTS, row

    @classmethod
    def tearDownClass(cls):
        cls.folder.cleanup()

    def test_the_report_runs_and_its_validity_checks_pass(self):
        out = REP.report(self.runs, self.runs, 6, variations=(0,), maps=(1,), verify=True)
        self.assertTrue(out["validity"]["ok"], out["validity"])
        self.assertTrue(out["P3"]["identical_full_view_arms"])
        self.assertTrue(out["P4"]["equals_P1_pair_by_pair"])
        # True sightings are where the enemy with that letter really was (the share team's own rate (ii) is 100%), so
        # the letters, the reference turn and the replayed positions line up; the full view has no message-first kill.
        ps = self.share_rates()
        self.assertGreater(ps["sightings"], 0)
        self.assertEqual(ps["sightings_near_letter"], ps["sightings"])
        self.assertEqual(ps["acted_near_any"], ps["acted"])
        self.assertEqual(out["measures"]["FS"]["message_first"], 0)
        for name in ("P1", "P2a", "P2b"):
            self.assertIn("p_holm", out["family"][name])
            self.assertIn("p_holm_45_for_comparison", out["family"][name])

    def share_rates(self):
        game = C.Game(self.runs / C.PV.log_name("share", 6, 1, 0))
        return C.scramble_counts(game, C.replay_states(game))

    def test_a_changed_full_view_action_is_caught(self):
        # Test 22 broken on purpose: one changed action in the full-view share game.
        path = self.runs / C.PV.log_name("none", 26, 1, 0)
        original = path.read_text()
        records = [json.loads(line) for line in original.splitlines()]
        records[3]["actions"][0] = {"move": "left", "fire": False}
        try:
            path.write_text("\n".join(json.dumps(r) for r in records) + "\n")
            out = REP.report(self.runs, self.runs, 6, variations=(0,), maps=(1,))
            self.assertFalse(out["validity"]["ok"])
            self.assertTrue(out["validity"]["test22"])
            self.assertNotIn("family", out)
        finally:
            path.write_text(original)

    def test_a_scrambled_message_not_from_its_donor_is_caught(self):
        # Test 23 broken on purpose: one scrambled message with its letters not moved on.
        path = self.runs / C.PV.log_name("scrambled", 6, 1, 0)
        original = path.read_text()
        records = [json.loads(line) for line in original.splitlines()]
        donor = C.PV.donor_messages(self.runs / records[0]["donor"])
        turn = next(r for r in records if r["type"] == "turn" and r["message"])
        turn["message"] = donor[turn["turn"] + 10][0]
        try:
            path.write_text("\n".join(json.dumps(r) for r in records) + "\n")
            out = REP.report(self.runs, self.runs, 6, variations=(0,), maps=(1,))
            self.assertTrue(out["validity"]["test23"])
        finally:
            path.write_text(original)

    def test_the_window_tools_run_on_these_games(self):
        ident = W.identity(self.runs, variations=(0,), maps=(1,))
        self.assertTrue(ident["holds"], ident)
        scr = W.scramble(self.runs, 6, C.PV.SCRAMBLES[0], variations=(0,), maps=(1,))
        self.assertEqual(scr["problems"], [])
        self.assertEqual(set(scr["checks"]), {"i", "ii", "iii"})
        self.assertEqual(scr["share"]["ii"], 1.0)


if __name__ == "__main__":
    unittest.main()
