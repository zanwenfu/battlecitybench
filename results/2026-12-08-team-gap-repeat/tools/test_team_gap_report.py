"""Known-answer tests of team_gap_report.py (plan sections 4, 5 and 9). Free; no game is played.

    python3 -I results/2026-12-08-team-gap-repeat/tools/test_team_gap_report.py [REPO]

Every expected value below was worked out by hand (the reasoning is in each test). Tests of the real report's rules use
rows held in memory only; tests that write files use practice variations (1, 2), never 17, 18 or 19. With REPO (or the
repo this file sits in), November's saved games are reproduced and compared with tools/power_check.py's own output.
"""
import contextlib
import io
import json
import random
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import team_gap_report as R  # noqa: E402

REPO = Path(sys.argv[1]) if len(sys.argv) > 1 and not sys.argv[1].startswith("-") else HERE.parents[2]
MAPS = list(range(1, 36))


def wins_from(stats, variations=(17, 18, 19)):
    """Five arms' wins such that each contrast's per-map statistic is the given list (one value a map, from -3 to +3).
    stats: {"G": [...], "T": [...], "E": [...]}; missing ones are 0 on every map. Built as: SEP3 loses everything; HEED
    wins on G's positive maps; SEP5 wins on E's positive maps; JNT3 wins on E's negative maps; JNT5 = SEP5 plus T."""
    G, T, E = (stats.get(k, [0] * 35) for k in ("G", "T", "E"))
    w = {a: {} for a in R.ARMS}
    for i, m in enumerate(MAPS):
        for j, v in enumerate(variations):
            # j-th variation counts towards a statistic s when j < |s|
            def on(s):
                return j < abs(s[i])
            w["SEP3"][(m, v)] = 1 if (G[i] < 0 and on(G)) else 0
            w["HEED"][(m, v)] = 1 if (G[i] > 0 and on(G)) else 0
            sep5 = 1 if (E[i] > 0 and on(E)) else 0
            w["SEP5"][(m, v)] = sep5
            w["JNT3"][(m, v)] = 1 if (E[i] < 0 and on(E)) else 0
            # T = JNT5 - SEP5: when T needs JNT5 above SEP5 and SEP5 already won, the test cases avoid that overlap
            if T[i] > 0 and on(T):
                assert sep5 == 0, "test construction: T and E overlap"
                w["JNT5"][(m, v)] = 1
            elif T[i] < 0 and on(T):
                assert sep5 == 1, "test construction: T below 0 needs SEP5 to win there"
                w["JNT5"][(m, v)] = 0
            else:
                w["JNT5"][(m, v)] = sep5
    return w


class Power(unittest.TestCase):
    """The functions of tools/power_check.py, loaded unchanged, on cases small enough to count by hand."""

    def test_loaded_unchanged(self):
        # Each function is power_check.py's own definition, compiled alone; the two thresholds are power_check.py's
        import ast
        import collections
        tree = ast.parse((HERE / "power_check.py").read_text())
        for name in ("exact_p", "interval_games", "holm", "tie_reading"):
            node = next(n for n in tree.body if isinstance(n, ast.FunctionDef) and n.name == name)
            ns = {"collections": collections}
            exec(compile(ast.Module(body=[node], type_ignores=[]), str(HERE / "power_check.py"), "exec"), ns)
            self.assertEqual(ns[name].__code__.co_code, R._PC[name].__code__.co_code, name)
            self.assertEqual(ns[name].__code__.co_consts, R._PC[name].__code__.co_consts, name)
            self.assertEqual(ns[name].__defaults__, R._PC[name].__defaults__, name)
        consts = {n.targets[0].id: n.value.value for n in tree.body if isinstance(n, ast.Assign)
                  and isinstance(n.targets[0], ast.Name) and isinstance(n.value, ast.Constant)}
        self.assertEqual((consts["SEED"], consts["MARGIN_GAMES"], consts["WITHIN_GAMES"]),
                         (R.SEED, R.MARGIN_GAMES, R.WITHIN_GAMES))
        self.assertEqual(R.interval_games.__defaults__, (10000,))

    def test_exact_p_by_hand(self):
        # 6 maps at +1, 29 at 0: of the 2^6 sign patterns of the six, only all + (+6) and all - (-6) are as far from 0
        self.assertEqual(R.exact_p([1] * 6 + [0] * 29), 2 / 64)          # 0.03125
        self.assertEqual(R.exact_p([1] * 5 + [0] * 30), 2 / 32)          # 0.0625
        self.assertEqual(R.exact_p([1] * 7 + [0] * 28), 2 / 128)         # 0.015625
        self.assertEqual(R.exact_p([-1] * 7 + [0] * 28), 2 / 128)        # the sign of the total does not matter
        self.assertEqual(R.exact_p([0] * 35), 1.0)                       # total 0: every flip is as far
        self.assertEqual(R.exact_p([1, 1] + [0] * 33), 0.5)               # totals +2, 0, 0, -2: two of four reach |2|
        self.assertEqual(R.exact_p([3, 1] + [0] * 33), 0.5)               # totals +4, +2, -2, -4: two reach |4|
        self.assertEqual(R.exact_p([3, -1] + [0] * 33), 1.0)              # observed 2: all four reach |2|
        self.assertEqual(R.exact_p([1] * 35), 2 / 2 ** 35)

    def test_interval_by_hand(self):
        # Every map the same: every resample total is 35 times that value
        self.assertEqual(R.interval_games([0] * 35, random.Random(R.SEED)), (0, 0))
        self.assertEqual(R.interval_games([1] * 35, random.Random(R.SEED)), (35, 35))
        self.assertEqual(R.interval_games([-2] * 35, random.Random(R.SEED)), (-70, -70))

    def test_interval_mirrors_when_the_arms_swap(self):
        # The same seed draws the same maps, so every total changes sign: the sorted ends swap and change sign
        rnd = random.Random(5)
        for _ in range(20):
            d = [rnd.randint(-3, 3) for _ in range(35)]
            lo, hi = R.interval_games(d, random.Random(R.SEED))
            self.assertEqual(R.interval_games([-x for x in d], random.Random(R.SEED)), (-hi, -lo))
            self.assertEqual(R.exact_p([-x for x in d]), R.exact_p(d))

    def test_interval_positions(self):
        # Positions 250 and 9,749 of 10,000 sorted totals: with one map at +1 and 34 at 0 a total is the number of
        # draws of that map; the ends must be the 251st and the 9,750th smallest of the same draws
        rnd = random.Random(R.SEED)
        totals = sorted(sum(1 for _ in range(35) if rnd.randrange(35) == 0) for _ in range(10000))
        self.assertEqual(R.interval_games([1] + [0] * 34, random.Random(R.SEED)), (totals[250], totals[9749]))

    def test_interval_positions_distinct_totals(self):
        # The test above is heavily tied: positions 249 and 250 hold the same total there. Here map i's statistic is 36^i,
        # so a resample's total is its draw counts written in base 36 (each count is at most 35): two resamples have the
        # same total only if they drew the same maps. The 10,000 totals around both ends are then distinct, and the
        # interval must be exactly the 251st and the 9,750th smallest (positions 250 and 9,749), not their neighbours.
        d = [36 ** i for i in range(35)]
        rnd = random.Random(R.SEED)
        totals = sorted(sum(d[rnd.randrange(35)] for _ in range(35)) for _ in range(10000))
        self.assertTrue(totals[249] < totals[250] < totals[251] and totals[9748] < totals[9749] < totals[9750])
        self.assertEqual(R.interval_games(d, random.Random(R.SEED)), (totals[250], totals[9749]))

    def test_holm_by_hand(self):
        self.assertEqual(R.holm([0.01, 0.04]), [0.02, 0.04])
        self.assertEqual(R.holm([0.03, 0.04]), [0.06, 0.06])
        self.assertEqual(R.holm([0.04, 0.01]), [0.04, 0.02])
        self.assertEqual(R.holm([0.02, 0.5]), [0.04, 0.5])
        self.assertEqual(R.holm([0.6, 0.7]), [1.0, 1.0])


class Tie(unittest.TestCase):
    """The tie's readings in the order of section 5, at the boundaries."""

    def test_boundaries(self):
        p = 0.5
        self.assertEqual(R.read_tie(p, -11, 11), "b")      # both ends exactly 11 games (10.48 points): inside
        self.assertEqual(R.read_tie(p, -12, 11), "c")      # lower end 12 games out: not inside; upper end 11 <= 12
        self.assertEqual(R.read_tie(p, -11, 12), "c")      # upper end exactly 12 games (11.43 points): rules out 13
        self.assertEqual(R.read_tie(p, -5, 13), "d")       # upper end exactly 13: the margin is not ruled out
        self.assertEqual(R.read_tie(p, -30, 12), "c")      # the lower end plays no part in (c)
        self.assertEqual(R.read_tie(p, 12, 12), "c")       # an interval above 0 with p >= 0.05 cannot occur, but rules hold
        self.assertEqual(R.read_tie(0.0499, -3, 9), "a")   # (a) and (b) both apply: (a) comes first
        self.assertEqual(R.read_tie(0.05, -3, 9), "b")     # p exactly 0.05 is not below 0.05
        self.assertEqual(R.read_tie(0.0499, 2, 20), "a")
        self.assertTrue(R.inside(-11, 11) and not R.inside(-12, 11) and not R.inside(-11, 12))
        self.assertAlmostEqual(R.pts(11, 105), 10.476, places=3)
        self.assertAlmostEqual(R.pts(12, 105), 11.429, places=3)
        self.assertAlmostEqual(R.pts(13, 105), 12.381, places=3)

    def test_overlap_b_and_c_gives_b(self):
        # every interval inside +-10.5 also has its upper end at 12 or fewer: (b) comes first
        self.assertEqual(R.read_tie(0.9, -10, 10), "b")

    def test_margin_declined(self):
        self.assertEqual(R.read_tie(0.5, -12, 11, margin=False), "d")
        self.assertEqual(R.read_tie(0.5, -11, 11, margin=False), "b")

    def test_agrees_with_power_check(self):
        rnd = random.Random(7)
        for _ in range(300):
            d = [rnd.randint(-2, 2) for _ in range(35)]
            lo = rnd.randint(-20, 5)
            hi = lo + rnd.randint(0, 30)
            self.assertEqual(R.read_tie(R.exact_p(d), lo, hi), R._PC["tie_reading"](d, lo, hi))


class Readings(unittest.TestCase):
    """G and E with Holm, through analyse() on rows built in memory."""

    def run_case(self, stats, **kw):
        return R.analyse(wins_from(stats), MAPS, (17, 18, 19), R.ARMS, **kw)["contrasts"]

    def test_both_hold(self):
        # G: 7 maps at +1 -> +7 games, p = 2/128; E the same. Holm: 2 x 0.015625 = 0.03125 for both -> both hold
        c = self.run_case({"G": [1] * 7 + [0] * 28, "E": [0] * 28 + [1] * 7})
        self.assertEqual((c["G"]["games"], c["G"]["p"], c["G"]["adj_p"], c["G"]["reading"]), (7, 2 / 128, 2 / 64, "holds"))
        self.assertEqual((c["E"]["games"], c["E"]["adj_p"], c["E"]["reading"]), (7, 2 / 64, "holds"))

    def test_holm_takes_g_below_the_line(self):
        # G: 6 maps at +1 -> p = 2/64 = 0.03125; E: 0 everywhere -> p = 1. Holm: G 2 x 0.03125 = 0.0625 -> not found
        c = self.run_case({"G": [1] * 6 + [0] * 29})
        self.assertEqual((c["G"]["p"], c["G"]["adj_p"], c["G"]["reading"]), (2 / 64, 2 / 32, "not found"))
        self.assertEqual((c["E"]["adj_p"], c["E"]["reading"]), (1.0, "not found"))
        # had JNT3 not run, G would be tested alone: 0.03125 < 0.05 -> holds
        c2 = self.run_case({"G": [1] * 6 + [0] * 29}, jnt3=False)
        self.assertNotIn("E", c2)
        self.assertEqual((c2["G"]["adj_p"], c2["G"]["reading"]), (2 / 64, "holds"))

    def test_g_reversed(self):
        # G: 7 maps at -1 -> -7 games; Holm with E (p 1): 0.03125 -> reversed
        c = self.run_case({"G": [-1] * 7 + [0] * 28})
        self.assertEqual((c["G"]["games"], c["G"]["adj_p"], c["G"]["reading"]), (-7, 2 / 64, "reversed"))

    def test_e_reversed(self):
        # E: 7 maps at -1 -> SEP5 wins 7 fewer than JNT3; adjusted 0.03125 -> "not found", said to go the other way
        c = self.run_case({"E": [-1] * 7 + [0] * 28})
        self.assertEqual((c["E"]["games"], c["E"]["adj_p"], c["E"]["reading"], c["E"]["other_way"]),
                         (-7, 2 / 64, "not found", True))
        self.assertEqual(c["G"]["reading"], "not found")

    def test_tie_all_equal_is_b(self):
        # JNT5 = SEP5 everywhere: total 0, p 1, interval (0, 0): inside +-10.5 -> (b), though (c) applies too
        c = self.run_case({})
        self.assertEqual((c["T"]["games"], c["T"]["p"], c["T"]["lo"], c["T"]["hi"], c["T"]["reading"]), (0, 1.0, 0, 0, "b"))

    def test_tie_detectable(self):
        # T: 7 maps at +1 -> p = 2/128 < 0.05 -> (a), joint wins more
        c = self.run_case({"T": [1] * 7 + [0] * 28})
        self.assertEqual((c["T"]["games"], c["T"]["reading"]), (7, "a"))
        # T: 7 maps at -1 (SEP5 wins there, JNT5 does not) -> (a), separate wins more
        c = self.run_case({"T": [-1] * 7 + [0] * 28, "E": [1] * 7 + [0] * 28})
        self.assertEqual((c["T"]["games"], c["T"]["reading"]), (-7, "a"))

    def test_tie_wired_to_the_interval(self):
        # The interval replaced by fixed ends, to check the wiring from analyse() to the reading at the boundaries
        real = R.interval_games
        try:
            for ends, want in (((-5, 13), "d"), ((-5, 12), "c"), ((-11, 11), "b"), ((-12, 11), "c")):
                R.interval_games = lambda d, rnd, b=10000, e=ends: e
                c = self.run_case({})
                self.assertEqual(c["T"]["reading"], want, ends)
        finally:
            R.interval_games = real

    def test_swapped_arms_flip_every_estimate(self):
        rnd = random.Random(3)
        w = {a: {(m, v): rnd.randint(0, 1) for m in MAPS for v in (17, 18, 19)} for a in R.ARMS}
        for _, _, a, b in R.CONTRASTS:
            d = R.per_map(w, a, b, MAPS, (17, 18, 19))
            c1, c2 = R.contrast(d), R.contrast(R.per_map(w, b, a, MAPS, (17, 18, 19)))
            self.assertEqual((c2["games"], c2["p"], c2["lo"], c2["hi"]), (-c1["games"], c1["p"], -c1["hi"], -c1["lo"]))


def heed_row(m, v, result):
    return {"arm": "HEED", "stage": m, "seed": v, "team": "heed", "result": result, "kills_p1": 5, "kills_p2": 4,
            "game_seconds": 60.0, "log": f"team-script_none_turn_stage{m}_seed{v}.jsonl"}


def search_row(arm, m, v, result):
    kind = R.KIND[arm][0]
    return {"stage": m, "seed": v, "arm": kind, "log": f"search-team-{kind}_none_turn_stage{m}_seed{v}.jsonl",
            "predicted": [result, [5, 5], [1, 1], 100], "joint_differs": 10 if kind == "joint" else None,
            "search_seconds": 1, "result": result, "kills": [5, 5], "lives_lost": [1, 1], "game_seconds": 50.0,
            "turns": 100, "as_predicted": True, "problems": 0}


def plan_of(arm, m, v, result, k=None):
    kind, kk = R.KIND[arm]
    return {"player": f"search-team-{kind}", "arm": kind, "settings": {"k": kk if k is None else k}, "stage": m, "seed": v,
            "result": result, "answers": [[], []], "wall_s": 1}


class Files(unittest.TestCase):
    """The report on files, practice mode (variations 1 and 2), and the refusals of section 9."""

    def write(self, folder, maps, variations, wins=None, k=None, arms=R.ARMS, logs=False):
        folder = Path(folder)
        folder.mkdir(parents=True, exist_ok=True)
        wins = wins or {}
        for arm in arms:
            rows, plans = [], []
            for m in maps:
                for v in variations:
                    res = "won" if wins.get((arm, m, v)) else "eagle"
                    rows.append(heed_row(m, v, res) if arm == "HEED" else search_row(arm, m, v, res))
                    if arm != "HEED":
                        plans.append(plan_of(arm, m, v, res, k))
                    if logs:
                        (folder / f"runs_{arm}").mkdir(exist_ok=True)
                        t = {"type": "turn", "outcome": "x " + R.FF, "p2": {"outcome": "nothing"}}
                        (folder / f"runs_{arm}" / rows[-1]["log"]).write_text(
                            json.dumps({"type": "config"}) + "\n" + json.dumps(t) + "\n" + json.dumps(t) + "\n")
            (folder / f"rows_{arm}.jsonl").write_text("".join(json.dumps(r) + "\n" for r in rows))
            if plans:
                (folder / f"plans_{arm}.jsonl").write_text("".join(json.dumps(p) + "\n" for p in plans))

    def report(self, *args):
        buf = io.StringIO()
        with contextlib.redirect_stdout(buf):
            code = R.main(list(args))
        return code, buf.getvalue()

    def test_practice_report_and_two_folders(self):
        with tempfile.TemporaryDirectory() as t:
            wins = {("HEED", m, 1): 1 for m in (1, 2, 3)}
            self.write(f"{t}/a", [1, 2, 3, 4], [1], wins, k=1, logs=True)
            self.write(f"{t}/b", [1, 2, 3, 4], [2], wins, k=1, logs=True)
            code, out = self.report("report", "--practice", "--maps", "1-4", "--variations", "1,2", f"{t}/a", f"{t}/b",
                                    "--json", f"{t}/r.json")
            self.assertEqual(code, 0, out)
            self.assertIn("PRACTICE REPORT OK (not a result): G: not found; T: (b); E: not found", out)
            r = json.loads(Path(f"{t}/r.json").read_text())
            self.assertEqual(r["analysis"]["contrasts"]["G"]["games"], 3)   # HEED won 3 games, SEP3 none
            self.assertEqual(r["analysis"]["n_pairs"], 8)
            self.assertEqual(r["descriptive"]["HEED"]["hits_on_teammate_mean"], 2.0)   # two turns, one hit each
            self.assertEqual(r["descriptive"]["JNT5"]["joint_differs_share"], 0.1)
            self.assertIn("futures in its plans {1: 8}", out)
            # The same games in one folder give the same analysis
            self.write(f"{t}/c", [1, 2, 3, 4], [1, 2], wins, k=1)
            code, out2 = self.report("report", "--practice", "--maps", "1-4", "--variations", "1,2", f"{t}/c", "--no-logs")
            self.assertEqual(code, 0)
            pick = lambda o: [x for x in o.splitlines() if "games of" in x or "reading:" in x]
            self.assertEqual(len(pick(out)), 6)
            self.assertEqual(pick(out), pick(out2))

    def test_missing_doubled_outside(self):
        with tempfile.TemporaryDirectory() as t:
            self.write(f"{t}/a", [1, 2], [1], k=1)
            # a missing game
            p = Path(f"{t}/a/rows_SEP5.jsonl")
            keep = p.read_text()
            p.write_text("".join(keep.splitlines(True)[:-1]))
            code, out = self.report("report", "--practice", "--maps", "1,2", "--variations", "1", f"{t}/a")
            self.assertEqual(code, 2)
            self.assertIn("SEP5: 1 of 2 games missing", out)
            self.assertIn("REFUSED", out.splitlines()[-1])
            # a doubled game, inside one file
            p.write_text(keep + keep.splitlines(True)[0])
            code, out = self.report("report", "--practice", "--maps", "1,2", "--variations", "1", f"{t}/a")
            self.assertEqual(code, 2)
            self.assertIn("SEP5: a doubled game, map 1 variation 1", out)
            p.write_text(keep)
            # a doubled game across two folders (two batches holding the same game)
            self.write(f"{t}/b", [2], [1], k=1, arms=("HEED",))
            code, out = self.report("report", "--practice", "--maps", "1,2", "--variations", "1", f"{t}/a", f"{t}/b")
            self.assertEqual(code, 2)
            self.assertIn("HEED: a doubled game, map 2 variation 1", out)
            # all present: OK
            code, out = self.report("report", "--practice", "--maps", "1,2", "--variations", "1", f"{t}/a")
            self.assertEqual(code, 0, out)

    def test_label_swaps_are_caught(self):
        with tempfile.TemporaryDirectory() as t:
            self.write(f"{t}/a", [1, 2], [1], k=1)
            a = Path(f"{t}/a")
            # JNT5's and SEP5's files swapped: the rows' and plans' kinds of team are wrong
            for kind in ("rows", "plans"):
                x, y = a / f"{kind}_JNT5.jsonl", a / f"{kind}_SEP5.jsonl"
                tx, ty = x.read_text(), y.read_text()
                x.write_text(ty), y.write_text(tx)
            code, out = self.report("report", "--practice", "--maps", "1,2", "--variations", "1", f"{t}/a")
            self.assertEqual(code, 2)
            self.assertIn("JNT5 map 1 variation 1: the row is of arm 'separate', not 'joint'", out)

    def test_futures_checked_in_the_real_report(self):
        # SEP3's and SEP5's files swapped: same kind of team, but the plans' futures give it away (real-mode rule)
        rows, plans = {}, {}
        for arm in R.ARMS:
            k = {"SEP3": 5, "SEP5": 3}.get(arm)
            rows[arm] = [("mem", Path("."), heed_row(m, v, "won") if arm == "HEED" else search_row(arm, m, v, "won"))
                         for m in MAPS for v in R.VARIATIONS]
            plans[arm] = [("mem", Path("."), plan_of(arm, m, v, "won", k)) for m in MAPS for v in R.VARIATIONS] \
                if arm != "HEED" else []
        _, _, problems, _ = R.check(rows, plans, MAPS, R.VARIATIONS, R.ARMS, practice=False)
        self.assertTrue(any("SEP3 map 1 variation 17: the plan has k = 5 futures, not 3" in p for p in problems), problems[:3])
        self.assertEqual(len(problems), 2 * 105)
        # with the right futures: no problem
        for arm in ("SEP3", "SEP5"):
            plans[arm] = [("mem", Path("."), plan_of(arm, m, v, "won")) for m in MAPS for v in R.VARIATIONS]
        _, _, problems, _ = R.check(rows, plans, MAPS, R.VARIATIONS, R.ARMS, practice=False)
        self.assertEqual(problems, [])
        # a game outside the plan refuses the real report (it is only left out in practice)
        rows["HEED"].append(("mem", Path("."), heed_row(1, 16, "won")))
        _, _, problems, _ = R.check(rows, plans, MAPS, R.VARIATIONS, R.ARMS, practice=False)
        self.assertEqual(problems, ["HEED: a game outside the plan, map 1 variation 16 (mem)"])
        # a game not ended, and a harness check failed
        rows["HEED"].pop()
        rows["SEP3"][0][2]["as_predicted"] = False
        rows["JNT3"][0][2]["result"] = "running"
        _, _, problems, _ = R.check(rows, plans, MAPS, R.VARIATIONS, R.ARMS, practice=False)
        self.assertEqual(len(problems), 3, problems)   # SEP3 harness; JNT3 not ended; JNT3's plan result differs

    def test_only_won_counts_as_a_win(self):
        # Every ended result but "won" is a loss: base lost (eagle), both tanks out (dead) and out of time (timeout).
        # HEED's games are dead or timeout only and SEP3's are eagle only, so G must be 0 games; JNT5 wins exactly the
        # games where its result is "won" (one variation of each map), SEP5 none, so T must be +35 games.
        cycle = {17: "dead", 18: "timeout", 19: "dead"}
        res = {"HEED": lambda m, v: cycle[v], "SEP3": lambda m, v: "eagle", "JNT3": lambda m, v: "timeout",
               "SEP5": lambda m, v: "dead" if v == 17 else "timeout", "JNT5": lambda m, v: "won" if v == 18 else "dead"}
        rows, plans = {}, {}
        for arm in R.ARMS:
            rows[arm] = [("mem", Path("."), heed_row(m, v, res[arm](m, v)) if arm == "HEED" else
                          search_row(arm, m, v, res[arm](m, v))) for m in MAPS for v in R.VARIATIONS]
            plans[arm] = [("mem", Path("."), plan_of(arm, m, v, res[arm](m, v))) for m in MAPS for v in R.VARIATIONS] \
                if arm != "HEED" else []
        wins, kept, problems, _ = R.check(rows, plans, MAPS, R.VARIATIONS, R.ARMS, practice=False)
        self.assertEqual(problems, [])
        for arm in R.ARMS:
            self.assertEqual(sum(wins[arm].values()), 35 if arm == "JNT5" else 0, arm)
        c = R.analyse(wins, MAPS, R.VARIATIONS, R.ARMS)["contrasts"]
        self.assertEqual((c["G"]["games"], c["T"]["games"], c["E"]["games"]), (0, 35, 0))
        d = R.describe(kept, R.ARMS, logs=False)
        self.assertEqual((d["HEED"]["won"], d["HEED"]["both_out"], d["HEED"]["timeout"], d["HEED"]["base_lost"]), (0, 70, 35, 0))
        self.assertEqual((d["JNT5"]["won"], d["JNT5"]["both_out"]), (35, 70))

    def test_real_report_refuses_other_settings(self):
        refused = "maps 1-35 x variations 17, 18 and 19"
        with tempfile.TemporaryDirectory() as t:
            code, out = self.report("report", "--maps", "1-34", t)
            self.assertEqual(code, 2)
            self.assertIn(refused, out)
            code, out = self.report("report", "--arms", "HEED SEP3 SEP5 JNT5", t)
            self.assertEqual(code, 2)
            self.assertIn("Amendment 1: JNT3 runs", out)
            # Other variations are refused by the settings rule itself (an empty folder would be refused anyway, so the
            # message is what shows the rule)
            for bad in ("1", "17,18", "18,19", "17-20", "16-18", "17,18,19,19", "19,18,17"):
                code, out = self.report("report", "--variations", bad, t)
                self.assertEqual(code, 2, bad)
                self.assertIn(refused, out, bad)
            code, out = self.report("report", "--practice", "--november", ".", "--maps", "1", "--variations", "1", t)
            self.assertEqual(code, 2)
            code, out = self.report("report", "--practice", "--commit", "a" * 40, "--maps", "1", "--variations", "1", t)
            self.assertEqual(code, 2)
            self.assertIn("belong to the real report", out)

    def test_every_batch_ran_one_commit(self):
        # Each counted folder sits in its batch's job folder beside COMMIT.txt. No rows are written, so a report that
        # passes the commit check is then refused for the missing rows; only the reason differs.
        c1, c2 = "1" * 40, "2" * 40
        with tempfile.TemporaryDirectory() as t:
            def batch(name, commit):
                (Path(t) / name / "counted").mkdir(parents=True)
                if commit is not None:
                    (Path(t) / name / "COMMIT.txt").write_text(commit + "\n")
                return str(Path(t) / name / "counted")
            a, b, c, nc, dry = batch("b1", c1), batch("b2", c1), batch("b3", c2), batch("b4", None), \
                batch("b5", "dry-worktree-" + c1)
            self.assertEqual(R.batch_commits([a, b]), (c1, []))
            self.assertEqual(R.batch_commits([a, b], c1), (c1, []))
            for dirs, want, why in (([a, c], None, "ran different commits"), ([a, nc], None, "no COMMIT.txt beside"),
                                    ([a, dry], None, "does not name a commit"), ([a, b], c2, "another commit than")):
                commit, problems = R.batch_commits(dirs, want)
                self.assertIsNone(commit)
                self.assertTrue(any(why in p for p in problems), (why, problems))
                code, out = self.report("report", *dirs, *(["--commit", want] if want else []))
                self.assertEqual(code, 2)
                self.assertIn(why, out)
                self.assertIn("do not all name the same commit", out.splitlines()[-1])
            code, out = self.report("report", a, b, "--commit", c1)
            self.assertEqual(code, 2)
            self.assertNotIn("commit", out.splitlines()[-1])
            self.assertIn("HEED: no rows", out)


class November(unittest.TestCase):
    """Plan section 9: the tool reproduces November from the saved games exactly as tools/power_check.py prints it."""

    def test_same_lines_as_power_check(self):
        if not (REPO / "results/2026-11-15-positive-control/outputs/games.jsonl").exists():
            self.skipTest("no repo")
        mine, r = R.november_lines(str(REPO))
        pc = subprocess.run([sys.executable, "-I", str(HERE / "power_check.py"), str(REPO), "1"], capture_output=True,
                            text=True, check=True).stdout.splitlines()
        self.assertEqual(mine[:6], pc[:6])
        c = r["contrasts"]
        self.assertEqual([(k, c[k]["games"], c[k]["lo"], c[k]["hi"]) for k in ("G", "T", "E")],
                         [("G", 15, 2, 28), ("T", 0, -12, 11), ("E", 12, 1, 23)])
        self.assertEqual(round(c["G"]["p"], 4), 0.0426)
        self.assertEqual(round(c["E"]["p"], 4), 0.0639)
        self.assertEqual(c["T"]["reading"], "c")
        # Holm over 0.0426 and 0.0639: the smaller doubled is 0.0851; the larger is max(0.0851, 0.0639) -> both 0.0851
        self.assertAlmostEqual(c["G"]["adj_p"], 2 * c["G"]["p"])
        self.assertAlmostEqual(c["E"]["adj_p"], 2 * c["G"]["p"])
        self.assertEqual((c["G"]["reading"], c["E"]["reading"]), ("not found", "not found"))
        self.assertEqual((r["descriptive"]["JNT3 - SEP3"]["games"], r["descriptive"]["JNT3 - SEP3"]["lo"],
                          r["descriptive"]["JNT3 - SEP3"]["hi"]), (13, 4, 22))


if __name__ == "__main__":
    unittest.main(argv=[sys.argv[0], "-v"])
