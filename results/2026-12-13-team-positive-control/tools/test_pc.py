"""A10 tests: the players' readers, the statistics, the draws and the counted report, with faults planted on purpose.
Free, no model, no game engine (the report tests use small hand-made logs).

    python3 -I -m unittest discover -s results/2026-12-13-team-positive-control/tools -p 'test_pc.py'
(needs the repo's python/ on the path for the players' Decision class; the test adds it.)
"""
import contextlib
import io
import json
import random
import sys
import tempfile
import unittest
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
sys.path.insert(0, str(HERE))
sys.path.insert(0, str(ROOT / "python"))
import pc_draws as D  # noqa: E402
import pc_report as R  # noqa: E402
import pc_stats as S  # noqa: E402
import pc_teams as T  # noqa: E402

TURN = """TURN 20 - game time 10.1 s of at most 180 s - stage 1
RIGHT NOW: nothing urgent. No bullet is about to hit you or the eagle.

YOU (P1): row 21.2, col 8.0, facing up - 0 stars - spare lives 2, score 100
TEAMMATE (P2): row 21.2, col 16.0, facing up, standing still - 0 stars - spare lives 2, score 100

LINES OF FIRE (what your bullet hits first if you face each way):
  up    -> enemy B (basic, 1 hp) at 10.0 cells: clear shot
  down  -> the map edge at 2.8 cells
  left  -> enemy C (basic, 1 hp) at 4.0 cells: clear shot
  right -> YOUR TEAMMATE (don't shoot: a hit freezes it for 1 s) at 6.0 cells

DRIVING (how far you can drive each way):
  up    -> 9.0 cells free; no enemy's line of fire
  down  -> 2.8 cells free; no enemy's line of fire
  left  -> 3.0 cells free; no enemy's line of fire
  right -> 5.0 cells free; no enemy's line of fire

WHERE TO SHOOT FROM (one straight drive, then turn to face the enemy; for where the enemies are now):
  Enemy D (fast, 4.0 rows above you, 6.0 cols to the right of you): drive right 6.0 cells to row 21.2, then face up: clear shot at 4.0 cells; about 2.0 turns to get there.
  Enemy E (basic, 9.0 rows above you, 2.0 cols to the left of you): drive left 2.0 cells to row 21.2, then face up: clear shot at 9.0 cells; about 1.0 turns to get there.

DANGER:
  none right now

ENEMIES ON THE FIELD:
  B: basic, 1 hp, row 11.2, col 8.0, facing down (10.0 rows above you)
  C: basic, 1 hp, row 21.2, col 4.0, facing right (4.0 cols to the left of you)
  D: fast, 1 hp, row 17.2, col 14.0, facing left (4.0 rows above you, 6.0 cols to the right of you)
  E: basic, 1 hp, row 12.2, col 6.0, facing down (9.0 rows above you, 2.0 cols to the left of you)
"""


class Players(unittest.TestCase):
    def test_parity(self):
        self.assertEqual([T.parity_of(x) for x in "ABCDST"], list("ABABAB"))

    def test_team_codes(self):
        a, b = T.players("par-AB")
        self.assertEqual((a.model, b.model, a.parity, b.parity), ("script-parity-A", "script-parity-B", "A", "B"))
        a, b = T.players("par-BB")
        self.assertEqual((a.parity, b.parity), ("B", "B"))
        a, b = T.players("half-RL")
        self.assertEqual((a.slot, b.slot, a.kind, b.kind, a.model), (1, 0, "split", "split", "script-split"))
        for code, slots in (("half-LR", (0, 1)), ("half-LL", (0, 0)), ("half-RR", (1, 1))):  # H's four pairings
            a, b = T.players(code)
            self.assertEqual((a.slot, b.slot, a.kind, b.kind, a.model, b.model), slots + ("split", "split", "script-split", "script-split"))
        a, b = T.players("heed")
        self.assertEqual((a.kind, b.kind, a.model), ("heed", "heed", "script-heed"))
        for bad in ("par-AC", "par-LR", "half-AB", "sh-AB", "coord", ""):
            with self.assertRaises(SystemExit):
                T.players(bad)

    def test_parity_reader_hides_the_other_set(self):
        a, _ = T.players("par-AB")  # role A: A, C, E ...
        hidden = a.hide_other_half(TURN)
        self.assertIn("up    -> steel at 0.0 cells", hidden)  # B is not A's
        self.assertIn("left  -> enemy C (basic, 1 hp) at 4.0 cells: clear shot", hidden)
        self.assertIn("YOUR TEAMMATE", hidden)
        self.assertNotIn("Enemy D (fast", hidden)  # D's firing spot hidden
        self.assertIn("Enemy E (basic", hidden)
        b, _ = T.players("par-BA")  # role B
        hidden = b.hide_other_half(TURN)
        self.assertIn("up    -> enemy B (basic, 1 hp) at 10.0 cells: clear shot", hidden)
        self.assertIn("left  -> steel at 0.0 cells", hidden)
        self.assertIn("Enemy D (fast", hidden)
        self.assertNotIn("Enemy E (basic", hidden)
        self.assertIn("ENEMIES ON THE FIELD", hidden)
        self.assertEqual(hidden.count("\n  B: basic"), 1)  # the enemy list itself is never changed

    def test_parity_players_choose_their_own_set(self):
        a, _ = T.players("par-AA")
        d = a.decide("", TURN)
        self.assertEqual((d.move, d.fire), ("face_left", True))  # C is the first A-set clear shot
        b, _ = T.players("par-BB")
        d = b.decide("", TURN)
        self.assertEqual((d.move, d.fire), ("stop", True))  # B is straight up, the way it faces

    def test_ff_turns_on_its_teammate(self):
        quiet = TURN.replace("enemy B (basic, 1 hp) at 10.0 cells: clear shot", "the map edge at 21.2 cells") \
                    .replace("enemy C (basic, 1 hp) at 4.0 cells: clear shot", "brick at 0.0 cells")
        quiet = quiet[:quiet.index("WHERE TO SHOOT FROM")] + quiet[quiet.index("DANGER:"):]
        f, _ = T.players("ff")
        d = f.decide("", quiet)
        self.assertEqual((d.move, d.fire, d.plan), ("face_right", True, "Teammate."))
        h, _ = T.players("heed")
        d = h.decide("", quiet)
        self.assertNotEqual((d.move, d.fire), ("face_right", True))

    def test_ff_still_dodges(self):
        danger = TURN.replace("DANGER:\n  none right now", "DANGER:\n  a bullet 2.0 cells away flies at you\n  Ways out: move left 1.2 cells")
        f, _ = T.players("ff")
        d = f.decide("", danger)
        self.assertEqual(d.plan, "Dodge.")

    def test_strict_team_codes(self):
        a, b = T.players("sp-BA")
        self.assertEqual((a.model, b.model, a.own, b.own, a.rule), ("script-strict-parity-B", "script-strict-parity-A", "B", "A", "par"))
        self.assertFalse(a.defend or b.defend)

    def test_strict_holds_on_the_other_set(self):
        a, _ = T.players("sp-AB")
        only_b = TURN.replace("enemy C (basic, 1 hp) at 4.0 cells: clear shot", "brick at 0.0 cells")
        only_b = only_b[:only_b.index("WHERE TO SHOOT FROM")] + only_b[only_b.index("DANGER:"):]
        d = a.decide("", only_b)  # nothing of A's to shoot: the turret answer faces up, where B is first
        self.assertFalse(d.fire)
        self.assertIn("Held: not mine.", d.plan)
        p, _ = T.players("par-AB")
        self.assertTrue(p.decide("", only_b).fire)  # the soft reader fires as the turret does

    def test_strict_checks_every_way_out(self):
        # Facing up with B (not A's) first up; C (A's) has a clear shot to the left: the answer turns left and fires,
        # but a bullet could still leave upward this answer, so the strict A tank holds.
        a, _ = T.players("sp-AB")
        d = a.decide("", TURN)
        self.assertEqual(d.move, "face_left")
        self.assertFalse(d.fire)
        self.assertIn("Held: not mine.", d.plan)
        from battle_city_bench.llm.claude import Decision
        self.assertEqual(T.ways_out(TURN, Decision("right", True, "", cells=2.0, then_face="down")), {"up", "right", "down"})
        self.assertEqual(T.ways_out(TURN, Decision("face_left", True, "")), {"up", "left"})


class Stats(unittest.TestCase):
    def test_exact_p(self):
        self.assertAlmostEqual(S.exact_p([1] * 5), 2 / 32)
        self.assertEqual(S.exact_p([0] * 35), 1.0)
        self.assertAlmostEqual(S.exact_p([S.Fraction(1, 2)] * 5, 2), 2 / 32)
        with self.assertRaises(ValueError):
            S.exact_p([S.Fraction(1, 2)], 1)
        self.assertEqual(S.exact_p([2, -1, 3]), S.exact_p([-2, 1, -3]))

    def test_interval_is_a3b_rule(self):
        import importlib.util
        spec = importlib.util.spec_from_file_location("pchk", ROOT / "results/2026-12-08-team-gap-repeat/tools/power_check.py")
        src = (ROOT / "results/2026-12-08-team-gap-repeat/tools/power_check.py").read_text()
        ns = {}
        exec(src[src.index("def interval_games"):src.index("def interval_games_fast")], ns)  # A3b's own function
        rnd = random.Random(7)
        d = [rnd.randint(-3, 3) for _ in range(35)]
        self.assertEqual(tuple(int(x) for x in S.interval(d, 20261213)), ns["interval_games"](d, random.Random(20261213)))

    def test_interval_positions(self):
        d = [36 ** i for i in range(35)]  # every resample's total is different, so a position off by one shows
        rnd = random.Random(20261213)
        totals = sorted(sum(d[rnd.randrange(35)] for _ in range(35)) for _ in range(10000))
        self.assertEqual(len(set(totals)), 10000)
        self.assertEqual(S.interval(d, 20261213), (totals[250], totals[9749]))

    def test_holm(self):
        self.assertEqual(S.holm([0.01, 0.04]), [0.02, 0.04])
        self.assertEqual(S.holm([0.04, 0.01]), [0.04, 0.02])
        self.assertEqual(S.holm([0.03, 0.02]), [0.04, 0.04])


class Draws(unittest.TestCase):
    def test_fixed(self):
        d = D.draws()
        self.assertEqual(len(d), 105)
        self.assertEqual(D.digest(d), "5320f14ca1c3f23552f77c946a4a36e055246fc2c181cf32f0db8d7dd89d1e33")
        t = D.teams(d)
        for k, x in t.items():
            self.assertNotEqual(x["COORD"][0], x["COORD"][1])
            self.assertEqual(x["DOUBLED"][0], x["DOUBLED"][1])
            self.assertEqual(x["COORD"][0], x["DOUBLED"][0])
            self.assertEqual(x["INDEP"][0], x["COORD"][0])


def make_counted(root, maps, variations, wins, commit="c0ffee", models=None, extra=None):
    """A counted folder with hand-made rows and logs. wins: {team: set of (map, variation) won}."""
    d = Path(root)
    (d / "runs").mkdir(parents=True, exist_ok=True)
    (d / "COMMIT.txt").write_text(commit + "\n")
    rows = []
    for team in R.TEAMS:
        m1, m2 = (models or {}).get(team, R.MODELS[team])
        for v in variations:
            for m in maps:
                log = f"team-{team}_none_turn_stage{m}_seed{v}.jsonl"
                cfg = {"type": "config", "mode": "turn", "provider": "none", "model": m1, "p2": {"provider": "none", "model": m2},
                       "stage": str(m), "seed": v, "players": ["agent", "agent"], "decision_ticks": 30, "max_seconds": 180, "assist": True}
                turns = [{"type": "turn", "turn": 1, "prompt": "ENEMIES ON THE FIELD:\n  A: basic, 1 hp, row 0.0, col 0.0, facing down\n  B: basic, 1 hp, row 0.0, col 24.0, facing down\n",
                          "decision": {"plan": "Turret."}, "outcome": "fired", "p2": {"decision": {"plan": "Held: teammate in line."}, "outcome": "fired; froze it"}},
                         {"type": "turn", "turn": 2, "prompt": "ENEMIES ON THE FIELD:\n  B: basic, 1 hp, row 1.0, col 24.0, facing down\n",
                          "decision": {"plan": "x"}, "outcome": "", "p2": {"decision": {"plan": "x"}, "outcome": ""}}]
                (d / "runs" / log).write_text("".join(json.dumps(x) + "\n" for x in [cfg] + turns))
                won = (m, v) in wins.get(team, set())
                rows.append({"team": team, "stage": m, "seed": v, "result": "won" if won else "dead", "kills_p1": 10 if won else 5,
                             "kills_p2": 10 if won else 5, "replay_problems": [], "log": log})
    rows += extra or []
    (d / "rows.jsonl").write_text("".join(json.dumps(r) + "\n" for r in rows))
    return d


class Report(unittest.TestCase):
    MAPS, VARS = list(range(1, 36)), [29, 30, 31]

    def wins(self, matched=40, doubled=10, heed=60, ff=30, half_m=45, half_d=30, seed=3):
        rnd = random.Random(seed)
        keys = [(m, v) for m in self.MAPS for v in self.VARS]
        pick = lambda k: set(rnd.sample(keys, k))  # noqa: E731
        return {"sp-AB": pick(matched), "sp-BA": pick(matched), "sp-AA": pick(doubled), "sp-BB": pick(doubled),
                "heed": pick(heed), "ff": pick(ff), "half-LR": pick(half_m), "half-RL": pick(half_m - 2),
                "half-LL": pick(half_d), "half-RR": pick(half_d + 1)}

    def run_report(self, wins, **kw):
        with tempfile.TemporaryDirectory() as tmp:
            d = make_counted(tmp, self.MAPS, self.VARS, wins, **kw)
            return R.report([d], "c0ffee", variations=self.VARS)

    def test_planted_gain_is_found(self):
        w = self.wins()
        out = self.run_report(w)
        self.assertGreater(out["C1"]["games"], 0)
        self.assertTrue(out["C1"]["reading"].startswith("(a)"))
        self.assertLess(out["C2"]["games"], 0)
        self.assertTrue(out["C2"]["reading"].startswith("(a)"))
        self.assertEqual(out["wins"]["heed"], 60)
        self.assertEqual(out["C1"]["games"], (40 + 40 - 10 - 10) / 2)
        self.assertEqual(out["draws_sha256"], D.digest(D.draws()))
        self.assertIn(out["R1"]["reading"], ("found in this one run of 105 paired games", "not found in this one run of 105 paired games"))
        realized = D.teams(D.draws())
        won = lambda team, k: int(k in w[f"sp-{realized[k][team]}"])  # noqa: E731
        keys = list(realized)
        self.assertEqual(out["R1"]["games"], sum(won("COORD", k) - won("DOUBLED", k) for k in keys))
        self.assertEqual(out["R2"]["games"], sum(won("COORD", k) - won("INDEP", k) for k in keys))
        self.assertEqual(out["realized_wins"], {t: sum(won(t, k) for k in keys) for t in ("COORD", "DOUBLED", "INDEP")})
        rw = out["realized_wins"]
        self.assertIn(f"wins of 105: COORD {rw['COORD']} ({100 * rw['COORD'] / 105:.1f}%), DOUBLED {rw['DOUBLED']}", R.text(out))
        self.assertEqual(out["H"]["games"], (45 + 43 - 30 - 31) / 2)
        self.assertEqual(out["H"]["points"], S.points((45 + 43 - 30 - 31) / 2))
        self.assertNotIn("p_holm", out["H"])  # outside the family
        # C1 minus H: the two splits' gains on the same games, outside the family, with its own exact p and interval
        d = out["C1_minus_H"]
        self.assertEqual(d["games"], out["C1"]["games"] - out["H"]["games"])
        self.assertNotIn("p_holm", d)
        stats = [sum(S.Fraction(int((m, v) in w["sp-AB"]) + int((m, v) in w["sp-BA"]) - int((m, v) in w["sp-AA"])
                                - int((m, v) in w["sp-BB"]) - int((m, v) in w["half-LR"]) - int((m, v) in w["half-RL"])
                                + int((m, v) in w["half-LL"]) + int((m, v) in w["half-RR"]), 2) for v in self.VARS)
                 for m in self.MAPS]
        self.assertEqual(sum(stats), d["games"])
        self.assertAlmostEqual(d["p"], S.exact_p(stats, 2))
        lo, hi = S.interval(stats, 20261213, scale=2)
        self.assertEqual(d["interval_games"], [float(lo), float(hi)])
        self.assertEqual(d["reading"], R.read_d(d))
        self.assertIn("C1 minus H secondary, outside the family: C1's gain minus H's", R.text(out))
        self.assertEqual(out["wins"]["half-RR"], 31)
        dsc = out["descriptive"]
        self.assertAlmostEqual(dsc["sp-AB"]["teammate_freezes_a_game"], 1.0)
        self.assertAlmostEqual(dsc["sp-AB"]["held_for_teammate_a_game"], 1.0)
        self.assertAlmostEqual(dsc["sp-AB"]["held_not_mine_a_game"], 0.0)
        self.assertEqual(dsc["field_turns_a_enemy"]["matched"], 1.5)  # A 1 turn, B 2 turns
        self.assertEqual(dsc["field_turns_a_enemy"]["doubled, hunted set"], 1.5)
        # each hand-made log: A on the field at turn 1 only, B at turns 1 and 2; a lost game destroyed A, a won one both
        self.assertAlmostEqual(dsc["sp-AB"]["set_A_destroyed_a_game"], 1.0)
        self.assertAlmostEqual(dsc["sp-AB"]["set_B_destroyed_a_game"], 40 / 105)
        self.assertAlmostEqual(dsc["heed"]["set_B_destroyed_a_game"], 60 / 105)
        self.assertIn("enemies of each set destroyed", R.text(out))

    def test_swapped_labels_flip_the_sign(self):
        w = self.wins()
        out = self.run_report(w)
        swapped = dict(w)
        swapped["sp-AB"], swapped["sp-AA"] = w["sp-AA"], w["sp-AB"]
        swapped["sp-BA"], swapped["sp-BB"] = w["sp-BB"], w["sp-BA"]
        swapped["heed"], swapped["ff"] = w["ff"], w["heed"]
        swapped["half-LR"], swapped["half-LL"] = w["half-LL"], w["half-LR"]
        swapped["half-RL"], swapped["half-RR"] = w["half-RR"], w["half-RL"]
        out2 = self.run_report(swapped)
        self.assertEqual(out2["H"]["games"], -out["H"]["games"])
        self.assertEqual(out2["C1_minus_H"]["games"], -out["C1_minus_H"]["games"])
        self.assertAlmostEqual(out2["C1_minus_H"]["p"], out["C1_minus_H"]["p"])
        self.assertEqual(out2["C1"]["games"], -out["C1"]["games"])
        self.assertAlmostEqual(out2["C1"]["p"], out["C1"]["p"])
        self.assertEqual(out2["C2"]["games"], -out["C2"]["games"])
        self.assertTrue(out2["C1"]["reading"].startswith("(b)"))
        self.assertTrue(out2["C2"]["reading"].startswith("(b)"))

    def test_no_difference_is_not_found(self):
        w = self.wins(matched=30, doubled=30, heed=40, ff=40)
        w["sp-AA"], w["sp-BB"], w["ff"] = w["sp-AB"], w["sp-BA"], w["heed"]
        w["half-LL"], w["half-RR"] = w["half-LR"], w["half-RL"]
        out = self.run_report(w)
        self.assertEqual(out["H"]["games"], 0)
        self.assertTrue(out["H"]["reading"].startswith("(a)"))  # every game ties: the interval is 0 to 0
        self.assertEqual((out["C1_minus_H"]["games"], out["C1_minus_H"]["p"]), (0, 1.0))
        self.assertTrue(out["C1_minus_H"]["reading"].startswith("(c)"))
        self.assertTrue(out["dose"].startswith("not shown: C1"))
        self.assertEqual(out["C1"]["games"], 0)
        self.assertEqual(out["C1"]["p"], 1.0)
        self.assertTrue(out["C1"]["reading"].startswith("(c)"))  # every game ties: the interval is 0 to 0
        self.assertTrue(out["C2"]["reading"].startswith("(c)"))

    def test_only_won_counts(self):
        w = self.wins()
        with tempfile.TemporaryDirectory() as tmp:
            d = make_counted(tmp, self.MAPS, self.VARS, w)
            rows = [json.loads(l) for l in (d / "rows.jsonl").read_text().splitlines()]
            for r in rows:
                if r["team"] == "heed" and r["result"] == "dead":
                    r["result"] = "timeout"
            (d / "rows.jsonl").write_text("".join(json.dumps(r) + "\n" for r in rows))
            self.assertEqual(R.report([d], "c0ffee", variations=self.VARS)["wins"]["heed"], 60)

    def refused(self, mutate, **kw):
        with tempfile.TemporaryDirectory() as tmp:
            d = make_counted(tmp, self.MAPS, [29], self.wins(), **kw)
            rows = [json.loads(l) for l in (d / "rows.jsonl").read_text().splitlines()]
            rows = mutate(rows, d)
            (d / "rows.jsonl").write_text("".join(json.dumps(r) + "\n" for r in rows))
            with self.assertRaises(R.Refuse) as e:
                R.report([d], "c0ffee", variations=[29])
            return str(e.exception)

    def test_refusals(self):
        self.assertIn("missing", self.refused(lambda rows, d: rows[1:]))
        self.assertIn("twice", self.refused(lambda rows, d: rows + [rows[0]]))

        def replay(rows, d):
            rows[5]["replay_problems"] = ["action differs at turn 3"]
            return rows
        self.assertIn("replay problems", self.refused(replay))

        def var28(rows, d):
            rows[0] = dict(rows[0], seed=28)
            return rows
        self.assertIn("not a counted game", self.refused(var28))

        def unended(rows, d):
            rows[0]["result"] = "turn_limit"
            return rows
        self.assertIn("not an ended game", self.refused(unended))

        def nolog(rows, d):
            (d / "runs" / rows[3]["log"]).unlink()
            return rows
        self.assertIn("no log", self.refused(nolog))

        def frames(rows, d):
            p = d / "runs" / rows[7]["log"]
            ls = p.read_text().splitlines()
            cfg = json.loads(ls[0]); cfg["decision_ticks"] = 12
            p.write_text("\n".join([json.dumps(cfg)] + ls[1:]) + "\n")
            return rows
        self.assertIn("settings differ", self.refused(frames))
        bad_models = {"sp-AB": ("script-strict-parity-A", "script-strict-parity-A")}
        self.assertIn("p2.model", self.refused(lambda rows, d: rows, models=bad_models))
        self.assertIn("settings differ", self.refused(lambda rows, d: rows, models={"half-LL": ("script-heed", "script-split")}))

        def half_missing(rows, d):
            return [r for r in rows if not (r["team"] == "half-RR" and r["stage"] == 35)]
        self.assertIn("half-RR: 1 games missing", self.refused(half_missing))
        self.assertIn("COMMIT.txt", self.refused(lambda rows, d: rows, commit="deadbee"))

    def test_counted_report_refuses_other_variations(self):
        with contextlib.redirect_stdout(io.StringIO()) as buf:
            self.assertEqual(R.main(["/nonexistent", "--commit", "x", "--variations", "26"]), 2)
        self.assertIn("REFUSED: only --dry may name maps or variations", buf.getvalue())

    def test_family_uses_holm(self):
        c1 = {"games": 9.0, "p": 0.03, "interval_points": [1.0, 17.0]}
        c2 = {"games": -20.0, "p": 0.6, "interval_points": [-30.0, -10.0]}
        a, b = R.family(dict(c1), dict(c2))
        self.assertAlmostEqual(a["p_holm"], 0.06)
        self.assertTrue(a["reading"].startswith("(d)"))  # 0.03 alone would be (a); Holm over two makes it 0.06
        self.assertTrue(b["reading"].startswith("(c)"))
        a, b = R.family(dict(c1), dict(c2, p=0.001))
        self.assertAlmostEqual(a["p_holm"], 0.03)
        self.assertTrue(a["reading"].startswith("(a)"))
        self.assertTrue(b["reading"].startswith("(a)"))

    def test_field_times_by_set(self):
        w = self.wins()
        for p in R.PAIRINGS:
            w[f"sp-{p}"] = set()
        w["sp-AA"] = {(1, 29)}  # one won game: every enemy seen was destroyed
        with tempfile.TemporaryDirectory() as tmp:
            d = make_counted(tmp, self.MAPS, self.VARS, w)
            def rewrite(team, stays):  # stays: the letter that stays three turns; the other leaves after one
                for p in (d / "runs").glob(f"team-{team}_none_*"):
                    cfg = p.read_text().splitlines()[0]
                    turns = []
                    for t in (1, 2, 3):
                        letters = ["A", "B"] if t == 1 else [stays]
                        text = "ENEMIES ON THE FIELD:\n" + "".join(f"  {x}: basic, 1 hp, row 0.0, col 0.0, facing down\n" for x in letters)
                        turns.append(json.dumps({"type": "turn", "turn": t, "prompt": text, "decision": {}, "outcome": "", "p2": {}}))
                    p.write_text("\n".join([cfg] + turns) + "\n")
            rewrite("sp-AA", "B")  # the unhunted set stays
            rewrite("sp-BB", "A")
            rewrite("sp-AB", "A")
            rewrite("sp-BA", "B")
            out = R.report([d], "c0ffee", variations=self.VARS)
            dsc = out["descriptive"]
            f = dsc["field_turns_a_enemy"]
            self.assertEqual((f["doubled, hunted set"], f["doubled, unhunted set"], f["matched"]), (1.0, 3.0, 2.0))
            # lost games: only the letter that left was destroyed (AA: A, BB: B, AB: B, BA: A); the won AA game: both
            k = dsc["enemies_destroyed_a_game_by_set"]
            self.assertEqual(k["doubled, hunted set"], 1.0)
            self.assertAlmostEqual(k["doubled, unhunted set"], 1 / 210)
            self.assertEqual((k["matched, set A"], k["matched, set B"]), (0.5, 0.5))
            self.assertAlmostEqual(dsc["sp-AA"]["set_B_destroyed_a_game"], 1 / 105)
            self.assertEqual((dsc["sp-BB"]["set_A_destroyed_a_game"], dsc["sp-BB"]["set_B_destroyed_a_game"]), (0.0, 1.0))
            txt = R.text(out)  # the report prints both differences the plan's description reads
            self.assertIn("doubled, unhunted minus hunted -1.00; matched, set A minus set B +0.00", txt)
            self.assertIn("expected (plan section 4): in the doubled pairings, fewer of the unhunted set", txt)

    def test_c1_readings_at_the_margin(self):
        pts = lambda g, n=105: S.points(g, n)  # noqa: E731
        base = {"games": 3.0, "interval_points": [pts(-4), pts(12)]}
        self.assertTrue(R.read_c1(base, 0.4).startswith("(c)"))  # upper end 12 games: a 13-game gain is ruled out
        self.assertTrue(R.read_c1(dict(base, interval_points=[0, pts(12.5)]), 0.4).startswith("(c)"))  # half games count
        self.assertTrue(R.read_c1(dict(base, interval_points=[0, pts(13)]), 0.4).startswith("(d)"))  # the margin itself: not ruled out
        self.assertTrue(R.read_c1(dict(base, interval_points=[0, pts(25, 210)]), 0.4).startswith("(c)"))  # at 210 games
        self.assertTrue(R.read_c1(dict(base, interval_points=[0, pts(26, 210)]), 0.4).startswith("(d)"))
        self.assertTrue(R.read_c1(dict(base, games=9.0), 0.049).startswith("(a)"))
        self.assertTrue(R.read_c1(dict(base, games=9.0), 0.05).startswith("(c)"))
        self.assertTrue(R.read_c1(dict(base, games=-9.0), 0.01).startswith("(b)"))

    def test_h_readings_at_the_margin(self):
        pts = lambda g, n=105: S.points(g, n)  # noqa: E731
        base = {"games": 3.0, "p": 0.4, "interval_points": [pts(-4), pts(12.5)]}
        self.assertEqual(R.read_h(base), "(a) small, as predicted: a soft-split gain as large as the margin (+12.4 points) is ruled out")
        self.assertTrue(R.read_h(dict(base, interval_points=[0, pts(13)])).startswith("(c)"))  # the margin itself
        self.assertTrue(R.read_h(dict(base, interval_points=[0, pts(25, 210)])).startswith("(a)"))
        self.assertTrue(R.read_h(dict(base, interval_points=[0, pts(26, 210)])).startswith("(c)"))
        self.assertTrue(R.read_h(dict(base, p=0.01)).endswith("and above 0 (exact p below 0.05)"))
        self.assertTrue(R.read_h(dict(base, p=0.01, games=-3.0)).endswith("and below 0 (exact p below 0.05)"))
        self.assertFalse(R.read_h(dict(base, p=0.05)).endswith("(exact p below 0.05)"))
        self.assertTrue(R.read_h(dict(base, p=0.049, interval_points=[1, pts(13)])).startswith("(b)"))
        self.assertTrue(R.read_h(dict(base, p=0.05, interval_points=[1, pts(13)])).startswith("(c)"))
        # (b) needs the estimate above 0: a significant negative estimate whose upper end is not below the margin is (c)
        self.assertTrue(R.read_h(dict(base, p=0.01, games=-3.0, interval_points=[pts(-20), pts(13)])).startswith("(c)"))

    def test_d_readings(self):
        base = {"games": 4.5, "p": 0.049}
        self.assertTrue(R.read_d(base).startswith("(a) found: the strict letter split gains more"))
        self.assertTrue(R.read_d(dict(base, p=0.05)).startswith("(c)"))
        self.assertTrue(R.read_d(dict(base, p=0.01, games=-4.5)).startswith("(b) reversed"))
        self.assertTrue(R.read_d(dict(base, p=0.01, games=0)).startswith("(c)"))
        self.assertIn("letters or halves, the strict rule or none", R.read_d(base))  # both differences named

    def test_dose_reading(self):
        a, b, c = "(a) x", "(b) x", "(c) x"
        self.assertTrue(R.read_dose({"reading": a}, {"reading": a}).startswith("shown"))
        self.assertIn("letters or halves, the strict rule or none", R.read_dose({"reading": a}, {"reading": a}))
        self.assertTrue(R.read_dose({"reading": a}, {"reading": b}).startswith("not shown: wins catch both"))
        self.assertTrue(R.read_dose({"reading": a}, {"reading": c}).startswith("not shown: wins catch the strict"))
        for c1 in ("(b) x", "(c) x", "(d) x"):
            self.assertTrue(R.read_dose({"reading": c1}, {"reading": a}).startswith("not shown: C1"))

    def test_size_210(self):
        vs = [29, 30, 31, 32, 33, 34]
        rnd = random.Random(5)
        keys = [(m, v) for m in self.MAPS for v in vs]
        pick = lambda k: set(rnd.sample(keys, k))  # noqa: E731
        w = {"sp-AB": pick(80), "sp-BA": pick(80), "sp-AA": pick(20), "sp-BB": pick(20), "heed": pick(120), "ff": pick(60),
             "half-LR": pick(70), "half-RL": pick(60), "half-LL": pick(65), "half-RR": pick(55)}
        with tempfile.TemporaryDirectory() as tmp:
            d = make_counted(tmp, self.MAPS, vs, w)
            out = R.report([d], "c0ffee")
            self.assertEqual(out["games_a_team"], 210)
            self.assertEqual(out["C1"]["games"], (80 + 80 - 20 - 20) / 2)
            self.assertEqual(out["H"]["games"], (70 + 60 - 65 - 55) / 2)
            self.assertEqual(out["C1_minus_H"]["games"], (80 + 80 - 20 - 20) / 2 - (70 + 60 - 65 - 55) / 2)
            self.assertAlmostEqual(out["C1_minus_H"]["points"], 100 * 55 / 210)
            self.assertAlmostEqual(out["H"]["points"], 100 * 5 / 210)
            realized = D.teams(D.draws())
            won = lambda team, k: int(k in w[f"sp-{realized[k][team]}"])  # noqa: E731
            self.assertEqual(out["R1"]["games"], sum(won("COORD", k) - won("DOUBLED", k) for k in realized))
            with self.assertRaises(R.Refuse):  # a 105-game report must refuse the extra variations
                R.report([d], "c0ffee", variations=R.SIZES[105])
            with contextlib.redirect_stdout(io.StringIO()) as buf:
                self.assertEqual(R.main([str(d), "--commit", "c0ffee"]), 0)  # the plan's size, 210, is the default
                self.assertEqual(R.main([str(d), "--commit", "c0ffee", "--size", "105"]), 2)
            self.assertIn("210 games a team", buf.getvalue())
            self.assertEqual(R.COUNTED_VARIATIONS, (29, 30, 31, 32, 33, 34))


if __name__ == "__main__":
    unittest.main()
