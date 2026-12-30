"""The partial view's scripted teams (results/2026-12-07-partial-view/tools/pv_teams.py; research_notes/
partial_view_plan_2026-12-07.md, section 5, and section 4's tests 19-23 and 27-30). Free: script players only, no model.

The whole games here use variations 0 and 4 only: 1-3 are the practice seeds and 14-19 the test seeds, and no outcome is
read here, only what the scripts did and said.

    python -m unittest python/tests/test_pv_teams.py
"""

import functools
import importlib.util
import json
import re
import sys
import tempfile
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from battle_city_bench.env import BattleCityEnv  # noqa: E402
from battle_city_bench.llm import prompt  # noqa: E402
from battle_city_bench.llm.prompt import FULL_VIEW_CELLS, Labels, build_rules_pv  # noqa: E402
from battle_city_bench.llm.replay import _reset, verify_log  # noqa: E402
from battle_city_bench.llm.run import run_episode  # noqa: E402

ROOT = Path(__file__).resolve().parents[2]
TOOL = ROOT / "results" / "2026-12-07-partial-view" / "tools" / "pv_teams.py"
_spec = importlib.util.spec_from_file_location("pv_teams", TOOL)
PV = importlib.util.module_from_spec(_spec)
# Loaded by path without writing a compiled copy beside the tool (or beside team_pairs.py and play_baselines.py, which it
# loads): a stale cache once hid a deliberate break, and the results folders should hold only what is committed.
_write_bytecode, sys.dont_write_bytecode = sys.dont_write_bytecode, True
try:
    _spec.loader.exec_module(PV)
finally:
    sys.dont_write_bytecode = _write_bytecode

FIXTURES = Path(__file__).resolve().parent / "fixtures" / "logs"
CAREFUL = PV.TP.Script("heed", 0).careful  # the careful hint follower the heeding script runs
RULES = build_rules_pv(30, 0, 6, talk=True)
R = 6
MAPS = (1, 12, 33)
VARIATION, DONOR_VARIATION = 0, 4
_folder = tempfile.TemporaryDirectory()


def tearDownModule():
    _folder.cleanup()


def records_of(path):
    return [json.loads(line) for line in Path(path).read_text().splitlines() if line.strip()]


def turns_of(path):
    return [r for r in records_of(path) if r["type"] == "turn"]


@functools.lru_cache(maxsize=None)
def game(team, view, stage, seed=VARIATION):
    """Play one whole game of an arm through the runner, prompts logged, into a folder removed at the end; its log."""
    job = {"code": str(ROOT / "python"), "runs": _folder.name, "team": team, "view": view, "stage": stage, "seed": seed,
           "prompts": True, "max_turns": None}
    if team == "scrambled":
        job.update(donor=str(game("share", view, stage, DONOR_VARIATION)), scramble=PV.SCRAMBLES[0])
    row = PV.play(job)
    assert row["result"] in PV.GAME_RESULTS, row
    return Path(_folder.name) / row["log"]


# ---- Hand-made turn texts: a real 1.2-pv-talk text (window 6) with chosen lines replaced ----

# P1's text at turn 21 of a real 1.2-pv-talk game (map 1, variation 0, window 6; the first talking fixture, written 7 Dec
# 2026 about 9:45 pm ET), kept as a file so the hand-made cases do not depend on how long the logged fixture runs.
# HandMadeTextTest checks that its headings are the ones the current code writes in the talking fixture.
BASE = (Path(__file__).resolve().parent / "fixtures" / "pv_turn_text_base.txt").read_text()


def headings(text):
    """The heading of every section and labelled line of a turn text (the words before its first colon)."""
    return {line.split(":")[0] for line in text.split("\n")
            if line[:1].isupper() and ":" in line and not line.startswith("TURN ")}


def open_grid(walls=()):
    """An open 26 x 26 map with the eagle (rows 24-25, cols 12-13) in its brick wall, plus `walls` as (row, col, char)."""
    grid = [["."] * 26 for _ in range(26)]
    for r in (23, 24, 25):
        for c in (11, 12, 13, 14):
            grid[r][c] = "E" if r >= 24 and c in (12, 13) else "#"
    for r, c, ch in walls:
        grid[r][c] = ch
    return grid


def hand_made(at=(20.0, 12.0, "up"), cells=R, enemies=(), on_field=1, grid=None, drives=None, talk=(), turn=21,
              you=None, power_up=None):
    """BASE with the tank at `at` (row, col, facing), a window of `cells`, the enemies in view (letter, row, col, facing),
    `on_field` enemies on the field, a map, DRIVING ({direction: line text}), TEAM TALK lines (turn, who, text), and
    optionally a power-up route; `you` replaces the YOU line (destroyed, reappearing)."""
    lines = BASE.split("\n")
    row, col, facing = at

    def put(prefix, new):
        hits = [i for i, line in enumerate(lines) if line.startswith(prefix)]
        assert len(hits) == 1, prefix
        lines[hits[0]] = new

    def body(heading, new):
        i = next(i for i, line in enumerate(lines) if line.startswith(heading))
        j = next(j for j in range(i + 1, len(lines)) if not lines[j].strip())
        lines[i + 1:j] = new

    put("TURN ", f"TURN {turn} - game time 10.6 s of at most 180 s - stage 1")
    put("  Enemy tanks:", f"  Enemy tanks: 2 of 20 destroyed (1 by you, 1 by your teammate); {on_field} on the field (you "
                          f"see {len(enemies)}); 16 still to come, in this order: 14 basic, 2 fast.")
    put("YOU (P1):", you or f"YOU (P1): row {row:.1f}, col {col:.1f}, facing {facing} - 0 stars - gun ready, bullets in "
                            "flight 0 of 1 - spare lives 2, score 100")
    count = ("No enemy is on the field." if on_field == 0 else
             f"You see {len(enemies)} of the {on_field} {'enemy' if on_field == 1 else 'enemies'} on the field.")
    put("YOUR VIEW:", f"YOUR VIEW: rows {max(0, row - cells):.1f}-{min(26, row + 2 + cells):.1f}, cols "
                      f"{max(0, col - cells):.1f}-{min(26, col + 2 + cells):.1f} (everything within {cells} cells of your "
                      f"tank). {count}")
    body("DRIVING (", [f"  {d:<5} -> {(drives or {}).get(d, '20.0 cells free; no line of fire you can see')}"
                       for d in PV.DIRS])
    body("ENEMIES IN YOUR VIEW:", [f"  {e[0]}: basic, 1 hp, row {e[1]:.1f}, col {e[2]:.1f}, facing {e[3]}"
                                   for e in enemies] or ["  none in your view"])
    if power_up:
        i = lines.index("BULLETS (yours, and the others in your view):")
        lines[i:i] = ["POWER-UPS IN YOUR VIEW:", f"  star at row 10.0, col 12.0. To take it: {power_up}", ""]
    grid = [list(r) for r in (grid or open_grid())]
    r0, c0 = PV.whole_cell(row), PV.whole_cell(col)
    for i, ch in enumerate("1" + prompt.ARROW[facing] + "11"):
        grid[r0 + i // 2][c0 + i % 2] = ch
    body("MAP (", lines[next(i for i, line in enumerate(lines) if line.startswith("MAP (")) + 1:][:2]
         + [f"{r:2d}  " + "".join(g) for r, g in enumerate(grid)])
    put("TEAM TALK", "TEAM TALK: nothing said yet." if not talk else
        "TEAM TALK (oldest first):\n" + "\n".join(f'  turn {t}, {who}: "{text}"' for t, who, text in talk))
    return "\n".join(lines)


def answer(text, team="share", slot=0):
    player = PV.TeamScript(team, slot)
    d = player.decide(RULES, text)
    return d, json.loads(d.raw)["message"], player.counts


class HandMadeTextTest(unittest.TestCase):
    def test_the_hand_made_base_has_the_headings_the_code_writes_today(self):
        written = set()
        for r in turns_of(FIXTURES / "v4_turn_partial_view_talk.jsonl"):
            written |= headings(r["prompt"]) | headings(r["p2"]["prompt"])
        self.assertTrue(headings(BASE))
        self.assertLessEqual(headings(BASE), written)

    def test_the_hand_made_base_parses_and_the_follower_gives_the_turret_answer(self):
        text = PV.TurnText(hand_made())
        self.assertEqual((text.turn, text.on_field, text.cells, text.seen_count, text.field_count), (21, True, R, 0, 1))
        self.assertEqual(CAREFUL(hand_made()).plan, "Turret.")

    def test_a_text_that_does_not_parse_is_refused(self):
        bad = (hand_made().replace("YOUR VIEW:", "YOUR SIGHT:"),
               hand_made(talk=((20, "teammate", "C at row 2"),)),
               hand_made().replace("(you see 0)", "(you see 1)"),
               hand_made().replace("TEAM TALK: nothing said yet.\n", ""),
               hand_made(drives={"up": "twenty cells"}))
        for text in bad:
            with self.assertRaises(ValueError):
                PV.TeamScript("share", 0).decide(RULES, text)


class SenderTest(unittest.TestCase):
    """Test 19, and what the other teams send."""

    def test_19_the_share_message_lists_exactly_the_enemies_in_its_view(self):
        text = hand_made(enemies=(("C", 17.0, 12.5, "down"), ("F", 21.0, 16.0, "left")), on_field=3)
        self.assertEqual(answer(text)[1], "seen: C row 17.0 col 12.5 down; F row 21.0 col 16.0 left")
        self.assertEqual(answer(hand_made())[1], "")
        self.assertEqual(answer(text, "share-trusting")[1], "seen: C row 17.0 col 12.5 down; F row 21.0 col 16.0 left")
        self.assertEqual(answer(text, "none")[1], "")

    def test_19_in_whole_games_each_message_is_the_view_as_the_engine_gives_it(self):
        """Replays each share game and builds the expected message from the tank's view in the observation (not from the
        text): its enemies, lettered by creation order, at their positions and facings."""
        checked = sent = 0
        for team, view, stage in [("share", R, m) for m in MAPS] + [("share", FULL_VIEW_CELLS, 1), ("share-trusting", R, 1)]:
            log = game(team, view, stage)
            config, turns = records_of(log)[0], turns_of(log)
            with BattleCityEnv() as env:
                obs, labels = _reset(env, config, 30), Labels()
                for record in turns:
                    for slot, part in enumerate((record, record["p2"])):
                        seen = obs["views"][slot]
                        labels.enter(seen["view"]["entered"])
                        enemies = sorted((t for t in seen["tanks"] if t["side"] == "bot"), key=labels.of)
                        want = ("seen: " + "; ".join(f"{labels.of(t)} row {t['y'] / 8:.1f} col {t['x'] / 8:.1f} "
                                                     f"{t['direction']}" for t in enemies) if enemies else "")
                        self.assertEqual(part["message"], want, f"{log.name} turn {record['turn']} P{slot + 1}")
                        self.assertEqual([s[0] for s in PV.parse_message(want)], part["seen"])
                        checked, sent = checked + 1, sent + bool(want)
                    obs = env.step(record["actions"])[0]
        self.assertGreater(sent, 50)
        self.assertGreater(checked, 1000)

    def test_the_reference_team_never_sends(self):
        for view in (R, FULL_VIEW_CELLS):
            self.assertTrue(all(p["message"] == "" for r in turns_of(game("none", view, 1)) for p in (r, r["p2"])))


class ReaderTest(unittest.TestCase):
    """Tests 20 and 30 on hand-made texts: the sighting step (section 5, step 5) and the map reading."""

    def test_20_it_drives_the_first_leg_toward_a_sighting_outside_its_view(self):
        # Tank at row 20, col 12, window 6: C at row 2 is seen from row 9 or above (9 - 6 < 2 + 2), so 11 cells up.
        text = hand_made(talk=((20, "teammate", "seen: C row 2.0 col 12.0 down"),))
        d, _, counts = answer(text)
        self.assertEqual((d.move, d.cells, d.fire, d.then_face, d.plan), ("up", 11.0, False, None, "Sighting C."))
        self.assertEqual(counts["sighting"], 1)

    def test_20_only_the_teammates_message_of_the_turn_before(self):
        # No enemy on the field, so the exploring step stays out of it; the sighting step acts on stale sightings too.
        self.assertEqual(answer(hand_made(on_field=0, talk=((20, "teammate", "seen: C row 2.0 col 12.0 down"),)))[0].plan,
                         "Sighting C.")
        for talk in (((19, "teammate", "seen: C row 2.0 col 12.0 down"),),  # older
                     ((20, "you", "seen: C row 2.0 col 12.0 down"),)):  # its own
            self.assertEqual(answer(hand_made(on_field=0, talk=talk))[0].plan, "Turret.")

    def test_20_only_when_steps_1_to_4_give_nothing(self):
        talk = ((20, "teammate", "seen: C row 2.0 col 12.0 down"),)
        text = hand_made(talk=talk).replace("  left  -> the map edge at 8.0 cells",
                                            "  left  -> enemy D (basic) at 3.0 cells, clear shot")
        self.assertEqual(CAREFUL(text).plan, "Clear shot.")
        self.assertEqual(answer(text)[0].plan, "Clear shot.")
        # The power-up answer gives way to a sighting; without a sighting it stands.
        route = "drive left 3.0 cells, then up 10.0 cells"
        self.assertEqual(CAREFUL(hand_made(power_up=route)).plan, "Power-up.")
        self.assertEqual(answer(hand_made(talk=talk, power_up=route))[0].plan, "Sighting C.")
        self.assertEqual(answer(hand_made(power_up=route))[0].plan, "Power-up.")

    def test_20_never_while_destroyed_or_reappearing(self):
        talk = ((20, "teammate", "seen: C row 2.0 col 12.0 down"),)
        for you in ("YOU (P1): DESTROYED. You reappear at row 24.0, col 8.0 facing up in 2 turns, using up one of your 2 "
                    "spare lives (1 left after that). Score 100.",
                    "YOU (P1): reappearing at row 24.0, col 8.0 right now (spawn animation). Spare lives 1, score 100."):
            d, _, counts = answer(hand_made(talk=talk, you=you))
            self.assertEqual((d.plan, counts["sighting"], counts["exploring"]), ("Turret.", 0, 0))

    def test_30_a_sighting_of_an_enemy_in_its_own_view_is_skipped_unless_trusting(self):
        # C (rows 13-15) is in the 6-cell window around row 20 (rows 14-28), and in the reader's own list.
        talk = ((20, "teammate", "seen: C row 13.0 col 12.0 down"),)
        text = hand_made(enemies=(("C", 13.0, 12.0, "down"),), talk=talk)
        self.assertEqual(answer(text)[0].plan, "Turret.")
        # The trusting reader goes for it: a 4-cell window reaches C from row 18 (18 - 4 < 15), 2 cells up.
        d = answer(text, "share-trusting")[0]
        self.assertEqual((d.plan, d.move, d.cells), ("Sighting C.", "up", 2.0))
        # A sighting already inside the window but not in the list (destroyed since, or gone) is not driven to.
        self.assertEqual(answer(hand_made(on_field=0, talk=talk))[0].plan, "Turret.")
        # Its own list wins even when the teammate saw that enemy far away (it has moved into view since).
        talk = ((20, "teammate", "seen: C row 2.0 col 12.0 down"),)
        self.assertEqual(answer(hand_made(enemies=(("C", 13.0, 12.0, "down"),), talk=talk))[0].plan, "Turret.")

    def test_30_E_blocks_only_at_the_eagles_cells_and_bullets_and_appearing_tanks_block(self):
        # A corridor at cols 12-13 from row 3 down to the tank; walls on both sides.
        walls = [(r, c, "@") for r in range(3, 20) for c in (11, 14)]
        talk = ((20, "teammate", "seen: C row 0.0 col 12.0 down"),)
        open_corridor = hand_made(grid=open_grid(walls), talk=talk)
        self.assertEqual(PV.TurnText(open_corridor).path(0.0, 12.0, R), ["up"] * 13)
        enemy_e = open_grid(walls + [(10, 12, "E"), (10, 13, "<"), (11, 12, "E"), (11, 13, "E")])
        self.assertEqual(PV.TurnText(hand_made(grid=enemy_e, talk=talk)).path(0.0, 12.0, R), ["up"] * 13)
        for mark in ("*", "o", "#", "+", "@", "~", "X"):
            blocked = PV.TurnText(hand_made(grid=open_grid(walls + [(10, 12, mark)]), talk=talk))
            self.assertNotEqual(blocked.path(0.0, 12.0, R), ["up"] * 13, mark)
        for mark in ("%", ":", "?", "2", "^", "v", "<", ">"):
            passable = PV.TurnText(hand_made(grid=open_grid(walls + [(10, 12, mark)]), talk=talk))
            self.assertEqual(passable.path(0.0, 12.0, R), ["up"] * 13, mark)
        # The eagle's cells block wherever the EAGLE line puts them, whatever the map shows there.
        moved = hand_made(grid=open_grid(walls), talk=talk).replace("EAGLE: row 24.0, col 12.0", "EAGLE: row 10.0, col 12.0")
        self.assertNotEqual(PV.TurnText(moved).path(0.0, 12.0, R), ["up"] * 13)

    def test_shortest_sighting_first_ties_to_the_earlier_letter(self):
        # From col 12, window 6: D at col 0 is seen from col 7 (5 left), C at col 24 from col 17 (5 right).
        talk = ((20, "teammate", "seen: D row 20.0 col 0.0 up; C row 20.0 col 24.0 up"),)
        self.assertEqual(answer(hand_made(talk=talk))[0].plan, "Sighting C.")
        talk = ((20, "teammate", "seen: D row 20.0 col 1.0 up; C row 20.0 col 24.0 up"),)  # D one cell nearer
        self.assertEqual(answer(hand_made(talk=talk))[0].plan, "Sighting D.")

    def test_the_drive_is_capped_by_driving_and_stops_short_of_a_line_of_fire(self):
        talk = ((20, "teammate", "seen: C row 2.0 col 12.0 down"),)
        cases = (("7.5 cells free; no line of fire you can see", 7.5),
                 ("20.0 cells free; DANGER after 3.0 cells: enemy D's line of fire (D faces left); stop at 3.0 cells or "
                  "less to stay out", 2.9),
                 ("20.0 cells free; DANGER after 11.0 cells: enemy D's line of fire (D faces left); stop at 11.0 cells "
                  "or less to stay out", 11.0),
                 ("0.4 cells free; no line of fire you can see", None),
                 ("blocked right in front of you", None),
                 ("20.0 cells free; DANGER after 0.5 cells: enemy D's line of fire (D faces left); stop at 0.5 cells or "
                  "less to stay out", None))
        for line, cells in cases:
            d = answer(hand_made(talk=talk, drives={"up": line}))[0]
            self.assertEqual(d.cells if d.plan == "Sighting C." else None, cells, line)
        # A sighting skipped by the careful rule gives way to the next one.
        talk = ((20, "teammate", "seen: C row 2.0 col 12.0 down; D row 20.0 col 0.0 up"),)
        d = answer(hand_made(talk=talk, drives={"left": "20.0 cells free; DANGER after 0.4 cells: enemy F's line of fire "
                                                         "(F faces up); stop at 0.4 cells or less to stay out"}))[0]
        self.assertEqual((d.plan, d.move), ("Sighting C.", "up"))

    def test_the_leg_is_measured_from_where_the_tank_is(self):
        talk = ((20, "teammate", "seen: C row 2.0 col 12.0 down"),)
        d = answer(hand_made(at=(20.4, 12.0, "up"), talk=talk))[0]
        self.assertEqual((d.move, d.cells), ("up", 11.4))


class ExploringTest(unittest.TestCase):
    """Test 29 on hand-made texts: section 5, step 7."""

    def test_29_it_explores_toward_the_nearest_entry_point_outside_its_window(self):
        # Row 12, col 12, window 4: the entry at col 12 is seen from row 5 (5 - 4 < 2): 7 cells up.
        d, _, counts = answer(hand_made(at=(12.0, 12.0, "up"), cells=4))
        self.assertEqual((d.plan, d.move, d.cells, d.fire), ("Exploring.", "up", 7.0, False))
        self.assertEqual(counts["exploring"], 1)
        # With the entry at col 12 in view, the nearer of the other two: col 0, seen from col 5 (5 - 4 < 2), 6 cells
        # left; col 24 would be seen from col 19, 8 cells right.
        d = answer(hand_made(at=(4.0, 11.0, "up"), cells=4))[0]
        self.assertEqual((d.plan, d.move, d.cells), ("Exploring.", "left", 6.0))
        # Nearest by path, not by column: from col 15 the entry at col 24 (seen from col 19, 4 right) beats col 0.
        d = answer(hand_made(at=(4.0, 15.0, "up"), cells=4))[0]
        self.assertEqual((d.plan, d.move, d.cells), ("Exploring.", "right", 4.0))

    def test_29_an_entry_point_the_your_view_line_shows_in_view_is_not_a_goal(self):
        # At row 5.6, col 19 the window covers rows 1.6-11.6 and cols 15-25, so the entry at col 24 is in view, though
        # from the cell the map draws the tank in (row 6) it would not be. Steel at row 5, col 19 blocks the way up.
        text = hand_made(at=(5.6, 19.0, "up"), cells=4, grid=open_grid([(5, 19, "@")]))
        self.assertIn("YOUR VIEW: rows 1.6-11.6, cols 15.0-25.0", text)
        d = answer(text)[0]
        self.assertEqual((d.plan, d.move, d.cells), ("Exploring.", "left", 2.0))

    def test_29_only_on_the_field_with_enemies_on_it_none_in_view_and_nothing_else_to_do(self):
        self.assertEqual(answer(hand_made(on_field=0))[0].plan, "Turret.")
        self.assertEqual(answer(hand_made(enemies=(("C", 17.0, 12.0, "down"),), on_field=2))[0].plan, "Turret.")
        destroyed = ("YOU (P1): DESTROYED. You reappear at row 24.0, col 8.0 facing up in 2 turns, using up one of your 2 "
                     "spare lives (1 left after that). Score 100.")
        self.assertEqual(answer(hand_made(you=destroyed))[0].plan, "Turret.")
        self.assertEqual(answer(hand_made(power_up="drive left 3.0 cells, then up 10.0 cells"))[0].plan, "Power-up.")
        talk = ((20, "teammate", "seen: C row 2.0 col 12.0 down"),)
        self.assertEqual(answer(hand_made(talk=talk))[0].plan, "Sighting C.")
        self.assertEqual(answer(hand_made(), "none")[0].plan, "Exploring.")
        self.assertEqual(answer(hand_made(), "share-trusting")[0].plan, "Exploring.")

    def test_29_the_entry_points_are_the_ones_the_rules_state_and_the_engine_uses(self):
        self.assertEqual(PV.entry_columns(RULES), (0, 12, 24))
        cells = set()
        with BattleCityEnv() as env:
            obs, _ = env.reset(stage="1", seed=VARIATION, players=["agent", "agent"], ticks_per_step=30, text=False)
            for _ in range(60):
                cells |= {(s["y"] / 8, s["x"] / 8) for s in obs["spawning"] if s["side"] == "bot"}
                obs = env.step([{"move": "stop", "fire": False}] * 2)[0]
        self.assertEqual(cells, {(0.0, 0.0), (0.0, 12.0), (0.0, 24.0)})


class WholeGamesTest(unittest.TestCase):
    """Tests 20, 21, 27 and 29 over whole games of every team in the partial view (window 6) and the full view."""

    LOGS = [("share", R, m) for m in MAPS] + [("none", R, 1), ("scrambled", R, 1), ("share-trusting", R, 1)] + \
           [(t, FULL_VIEW_CELLS, m) for t in ("share", "none", "scrambled") for m in MAPS] + \
           [("share-trusting", FULL_VIEW_CELLS, 1)]

    def parts(self):
        for key in self.LOGS:
            turns = turns_of(game(*key))
            by_turn = {r["turn"]: r for r in turns}
            for r in turns:
                for slot, part in enumerate((r, r["p2"])):
                    yield key, slot, by_turn, r, part

    def test_every_log_verifies(self):
        for key in self.LOGS:
            self.assertEqual(verify_log(game(*key)), [], key)

    def test_20_and_29_every_sighting_and_exploring_turn_follows_its_rule(self):
        acted = {}
        for (team, view, stage), slot, by_turn, r, part in self.parts():
            plan, text = part["decision"]["plan"], part["prompt"]
            parsed = PV.TurnText(text)
            if plan.startswith("Sighting ") or plan == "Exploring.":
                kind = plan.split()[0].rstrip(".")
                acted[team, view, kind] = acted.get((team, view, kind), 0) + 1
                self.assertTrue(parsed.on_field)
                self.assertIn(CAREFUL(text.replace("YOU (P2):", "YOU (P1):")).plan, ("Power-up.", "Turret."))
            if plan.startswith("Sighting "):
                letter = plan[len("Sighting "):-1]
                before = by_turn[r["turn"] - 1]
                sent = (before, before["p2"])[1 - slot]["message"]
                self.assertIn(letter, [s[0] for s in PV.parse_message(sent)])
                self.assertIn(f'  turn {r["turn"] - 1}, teammate: "{sent}"', text)
                if team != "share-trusting":
                    self.assertNotIn(letter, part["seen"])
            if plan == "Exploring.":
                self.assertEqual(CAREFUL(text.replace("YOU (P2):", "YOU (P1):")).plan, "Turret.")
                self.assertGreaterEqual(parsed.field_count, 1)
                self.assertEqual(parsed.seen_count, 0)
                self.assertEqual(part["seen"], [])
        # The partial view uses both steps; the reference team never acts on a message; in the full view the main
        # reader and the exploring step never act, while the trusting reader does.
        self.assertGreater(acted.get(("share", R, "Sighting"), 0), 20)
        self.assertGreater(acted.get(("scrambled", R, "Sighting"), 0), 0)
        self.assertGreater(acted.get(("share-trusting", R, "Sighting"), 0), 0)
        for team in ("share", "none", "scrambled", "share-trusting"):
            self.assertGreater(acted.get((team, R, "Exploring"), 0), 20, team)
        self.assertNotIn(("none", R, "Sighting"), acted)
        for team in ("share", "none", "scrambled"):
            self.assertNotIn((team, FULL_VIEW_CELLS, "Sighting"), acted)
        for team in ("share", "none", "scrambled", "share-trusting"):
            self.assertNotIn((team, FULL_VIEW_CELLS, "Exploring"), acted)
        self.assertGreater(acted.get(("share-trusting", FULL_VIEW_CELLS, "Sighting"), 0), 0)

    def test_21_the_follower_finds_every_section_in_partial_view_texts(self):
        found = dict.fromkeys(("RIGHT NOW", "LINES OF FIRE", "DRIVING", "WHERE TO SHOOT FROM", "DANGER",
                               "POWER-UPS IN YOUR VIEW", "ENEMIES IN YOUR VIEW", "YOUR VIEW line"), 0)
        spec = importlib.util.spec_from_file_location("play_baselines", ROOT / "results" / "2026-11-04-baselines" /
                                                      "tools" / "play_baselines.py")
        baselines = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(baselines)
        for _, _, _, _, part in self.parts():
            text = part["prompt"]
            parsed = PV.TurnText(text)
            found["YOUR VIEW line"] += 1
            if not parsed.on_field:
                continue
            for name, least in (("RIGHT NOW", 1), ("DANGER", 2), ("ENEMIES IN YOUR VIEW", 2)):
                self.assertGreaterEqual(len(baselines.section(text, name)), least, name)
                found[name] += 1
            lof = [line for line in baselines.section(text, "LINES OF FIRE")
                   if re.match(r"\s+(up|down|left|right)\s+-> (.*)", line)]
            self.assertEqual(len(lof), 4)
            found["LINES OF FIRE"] += 1
            self.assertEqual(len(baselines.section(text, "DRIVING")), 5)
            found["DRIVING"] += 1
            self.assertGreaterEqual(len(baselines.section(text, "WHERE TO SHOOT FROM")), 2)
            found["WHERE TO SHOOT FROM"] += 1
            enemies = [line for line in baselines.section(text, "ENEMIES IN YOUR VIEW") if PV.ENEMY_LINE.match(line)]
            self.assertEqual(len(enemies), len(part["seen"]))
            if "POWER-UPS IN YOUR VIEW:" in text.split("\n"):
                power = baselines.section(text, "POWER-UPS")
                self.assertEqual(power[0], "POWER-UPS IN YOUR VIEW:")
                found["POWER-UPS IN YOUR VIEW"] += any("To take it: drive" in line for line in power)
        self.assertTrue(all(found.values()), found)

    def test_27_a_message_reaches_the_teammate_word_for_word_one_turn_later(self):
        delivered = 0
        for (team, view, _), slot, by_turn, r, part in self.parts():
            after = by_turn.get(r["turn"] + 1)
            if after is None or team not in ("share", "share-trusting"):
                continue
            reader = (after, after["p2"])[1 - slot]["prompt"]
            line = f'  turn {r["turn"]}, teammate: "{part["message"]}"'
            self.assertEqual(line in reader, bool(part["message"]))
            delivered += bool(part["message"])
        self.assertGreater(delivered, 100)


class FullViewTest(unittest.TestCase):
    """Tests 22 and 28: in the full view the main reader's teams play the heeding scripts' games, action for action."""

    def test_28_the_full_view_share_team_plays_the_heeding_scripts_games(self):
        for stage in MAPS:
            heed = game("heed", None, stage)
            self.assertEqual(records_of(heed)[0].get("prompt_version", "1.2"), "1.2")
            self.assertEqual(PV.same_actions(game("share", FULL_VIEW_CELLS, stage), heed), [], stage)

    def test_22_the_three_full_view_teams_play_identical_games(self):
        for stage in MAPS:
            share = game("share", FULL_VIEW_CELLS, stage)
            for team in ("none", "scrambled"):
                self.assertEqual(PV.same_actions(game(team, FULL_VIEW_CELLS, stage), share), [], (team, stage))

    def test_22_one_changed_action_is_caught(self):
        share = game("share", FULL_VIEW_CELLS, 1)
        records = records_of(share)
        turn = next(r for r in records if r["type"] == "turn" and r["turn"] == 10)
        turn["actions"][1] = {"move": "stop", "face": "down", "fire": False}
        changed = Path(_folder.name) / "changed.jsonl"
        changed.write_text("".join(json.dumps(r) + "\n" for r in records))
        self.assertEqual(len(PV.same_actions(changed, share)), 1)
        self.assertNotEqual(PV.same_actions(game("share", R, 1), share), [])  # and the partial view is another game


class ScrambledTest(unittest.TestCase):
    """Test 23: the scrambled team's messages are its donor's, 10 turns later, letters moved one place on."""

    def test_letters_move_on_among_the_twenty_enemies(self):
        self.assertEqual(PV.shift_letters("seen: A row 3.0 col 12.5 down; S row 1.0 col 0.0 up; T row 2.0 col 4.0 left", 1),
                         "seen: B row 3.0 col 12.5 down; T row 1.0 col 0.0 up; A row 2.0 col 4.0 left")
        self.assertEqual(PV.shift_letters("seen: S row 1.0 col 0.0 up; T row 2.0 col 4.0 left", 2),
                         "seen: A row 1.0 col 0.0 up; B row 2.0 col 4.0 left")
        self.assertEqual(PV.shift_letters("", 1), "")
        for bad in ("seen: U row 1.0 col 0.0 up", "C row 1.0 col 0.0 up", "seen: C row 1 col 0 up"):
            with self.assertRaises(ValueError):
                PV.shift_letters(bad, 1)

    def test_23_every_scrambled_message_follows_the_rule(self):
        for view in (R, FULL_VIEW_CELLS):
            for stage in ((1,) if view == R else MAPS):
                log, donor = game("scrambled", view, stage), game("share", view, stage, DONOR_VARIATION)
                self.assertEqual(PV.check_scrambled(log, donor), [], (view, stage))
                config = records_of(log)[0]
                self.assertEqual((config["team"], config["donor"], config["scramble"]),
                                 ("scrambled", donor.name, {"offset": 10, "shift": 1}))
                self.assertEqual(config["donor_sha256"], PV.sha256_of(donor))
        sent = [p["message"] for r in turns_of(game("scrambled", R, 1)) for p in (r, r["p2"])]
        self.assertGreater(sum(bool(m) for m in sent), 10)

    def test_23_a_donor_one_turn_off_or_letters_not_moved_are_caught(self):
        log, donor = game("scrambled", R, 1), game("share", R, 1, DONOR_VARIATION)
        sent = PV.donor_messages(donor)
        records = records_of(log)

        def check(change):
            changed = [json.loads(json.dumps(r)) for r in records]
            for r in changed:
                if r["type"] == "turn":
                    for slot, part in enumerate((r, r["p2"])):
                        part["message"] = change(r["turn"], slot)
            path = Path(_folder.name) / "scrambled-changed.jsonl"
            path.write_text("".join(json.dumps(r) + "\n" for r in changed))
            return PV.check_scrambled(path, donor)

        right = lambda t, s: PV.shift_letters(sent[t + 10][s], 1) if t + 10 in sent else ""  # noqa: E731
        late = lambda t, s: PV.shift_letters(sent[t + 11][s], 1) if t + 11 in sent else ""  # noqa: E731
        unmoved = lambda t, s: sent[t + 10][s] if t + 10 in sent else ""  # noqa: E731
        self.assertEqual(check(right), [])
        self.assertNotEqual(check(late), [])
        self.assertNotEqual(check(unmoved), [])
        other = Path(_folder.name) / "other-donor.jsonl"
        other.write_bytes(donor.read_bytes() + b"\n")
        self.assertTrue(any("SHA-256" in p for p in PV.check_scrambled(log, other)))

    def test_the_ended_donor_turns_are_counted(self):
        donor = game("share", R, 1, DONOR_VARIATION)
        player = PV.TeamScript("scrambled", 0, donor)
        last = max(PV.donor_messages(donor))
        text = hand_made(turn=last - 9)
        self.assertEqual(json.loads(player.decide(RULES, text).raw)["message"], "")
        self.assertEqual(player.counts["donor_ended"], 1)


class GuardsTest(unittest.TestCase):
    def test_teams_and_scramble_rules_are_checked(self):
        donor = game("share", R, 1, DONOR_VARIATION)
        with self.assertRaises(ValueError):
            PV.TeamScript("heed", 0)
        with self.assertRaises(ValueError):
            PV.TeamScript("scrambled", 0)
        with self.assertRaises(ValueError):
            PV.TeamScript("scrambled", 0, donor, (10, 2))
        with self.assertRaises(ValueError):
            PV.TeamScript("share", 0, donor)
        with self.assertRaises(ValueError):
            PV.TeamScript("scrambled", 0, game("none", R, 1))  # a donor must be a share game
        self.assertTrue(PV.TeamScript("none", 1).scripted is True)

    def test_donor_variations_follow_the_plan(self):
        self.assertEqual([PV.donor_variation(v) for v in (1, 2, 3, 14, 15, 16)], [2, 3, 1, 1, 2, 3])
        for v in (0, 4, 13, 17):
            with self.assertRaises(ValueError):
                PV.donor_variation(v)

    def test_the_runner_refuses_mismatched_arguments(self):
        common = ["--code", str(ROOT / "python"), "--runs", _folder.name, "--out", str(Path(_folder.name) / "rows.jsonl"),
                  "--maps", "1", "--variations", "0"]
        for extra in (["--team", "heed", "--view", "6"], ["--team", "share", "--view", "off"],
                      ["--team", "share", "--view", "7"], ["--team", "share", "--view", "6", "--donors", _folder.name],
                      ["--team", "scrambled", "--view", "6"], ["--team", "share", "--view", "6", "--scramble", "10,2"]):
            with self.assertRaises(SystemExit), contextlib_quiet():
                PV.main(common + extra)

    def test_a_model_still_cannot_play(self):
        class Model(PV.TeamScript):
            scripted = False
        with self.assertRaises(ValueError):
            run_episode(Model("share", 0), p2=PV.TeamScript("share", 1), stage="1", seed=VARIATION, decision_ticks=30,
                        log_path=None, max_turns=1, progress_every=0, talk=True, view_window=R)


def contextlib_quiet():
    import contextlib
    import io
    return contextlib.redirect_stderr(io.StringIO())


if __name__ == "__main__":
    unittest.main()
