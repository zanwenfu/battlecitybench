"""The two new games (env arena.ts, llm/arena.py) with stand-in players: no API is called.

    python -m unittest discover -s python/tests
"""

import io
import json
import random
import re
import sys
import tempfile
import threading
import time
import unittest
from contextlib import redirect_stdout
from pathlib import Path
from unittest import mock

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from battle_city_bench.env import BattleCityEnv  # noqa: E402
from battle_city_bench.llm import arena as A  # noqa: E402
from battle_city_bench.llm import arena_sweep  # noqa: E402
from battle_city_bench.llm.claude import Decision  # noqa: E402
from battle_city_bench.llm.prompt import DIRECTIONS, FREEZE_S, MOVES, Memory, my_tank  # noqa: E402
from battle_city_bench.llm.replay import verify_log  # noqa: E402
from battle_city_bench.llm.sweep import _spent  # noqa: E402

GAMES = (("free-for-all", 7), ("one-against-two", 3))
# Words of the classic game that are false in these games: a rules text mentioning them would mislead.
CLASSIC_ONLY = ("eagle", "power-up", "stars?", "stage", "points", "grenade", "shovel", "20 enemy", "P1", "P2", "your start position \\(")
ALLOWED = ("no eagle to defend", "no eagles", "no power-ups")


def whole_order(rng, delay_s=0.0):
    """A random order using every field a model can send, as the stand-ins do."""
    move = rng.choice(MOVES)
    cells = then_face = None
    if move in DIRECTIONS and rng.random() < 0.6:
        cells = round(rng.uniform(0.5, 8.0), 1)
        then_face = rng.choice(DIRECTIONS) if rng.random() < 0.5 else None
    return Decision(move, rng.random() < 0.7, "Random.", latency_s=delay_s, cells=cells, then_face=then_face)


class Roller:
    """Random orders from its own generator, keeping every prompt it was given."""

    provider = "none"

    def __init__(self, name, delay_s=0.0):
        self.model, self.delay_s, self.rng, self.prompts = name, delay_s, random.Random(name), []

    def decide(self, system, user):
        self.prompts.append(user)
        if self.delay_s:
            time.sleep(self.delay_s)
        return whole_order(self.rng, self.delay_s)


class Script:
    """Replays a fixed list of (move, fire) orders, then stands still."""

    provider = "none"

    def __init__(self, name, orders):
        self.model, self.orders, self.prompts = name, list(orders), []

    def decide(self, system, user):
        self.prompts.append(user)
        move, fire = self.orders.pop(0) if self.orders else ("stop", False)
        return Decision(move, fire, "Script.")


def records(path):
    return [json.loads(line) for line in Path(path).read_text(encoding="utf-8").splitlines()]


def play(game, players, **options):
    with tempfile.TemporaryDirectory() as folder:
        log = Path(folder) / "game.jsonl"
        summary = A.run_arena_episode(players, game=game, stage=options.pop("stage", "1"), seed=options.pop("seed", 6), log_path=log, **options)
        return summary, records(log), verify_log(log)


class RulesTextTest(unittest.TestCase):
    def test_no_word_of_the_classic_game_is_left(self):
        for game, n in GAMES:
            for realtime in (False, True):
                text = A.build_arena_rules(game, n, 30, 60, realtime)
                for allowed in ALLOWED:
                    text = text.replace(allowed, "")
                for word in CLASSIC_ONLY:
                    with self.subTest(game=game, realtime=realtime, word=word):
                        self.assertIsNone(re.search(rf"\b{word}\b", text, re.I))

    def test_no_coaching_section(self):
        for game, n in GAMES:
            self.assertNotIn("HOW TO PLAY WELL", A.build_arena_rules(game, n, 30, 60, True))

    def test_the_game_and_lives_are_stated(self):
        text = A.build_arena_rules("free-for-all", 7, 30, 60, True)
        self.assertIn("7 tanks on one map", text)
        self.assertIn("2 spare lives besides", text)
        self.assertIn("at most 60 s", text)
        self.assertIn("1 spare life besides", A.build_arena_rules("free-for-all", 7, 30, 60, True, lives=2))
        self.assertIn(f"freezes your tank for {FREEZE_S:g} s", A.build_arena_rules("one-against-two", 3, 30, 60, True))

    def test_the_locked_prompt_changing_would_stop_the_build_not_slip_through(self):
        with self.assertRaises(ValueError):
            A._edit("some other text", (("not there", "x"),))
        with self.assertRaises(ValueError):
            A._drop("- a line\n- a line", "- a line")

    def test_the_options_of_each_game(self):
        self.assertEqual(A.arena_options("free-for-all", 3)["teams"], [0, 1, 2])
        self.assertEqual(A.arena_options("one-against-two", 3, lone_side=1)["teams"], [1, 0, 0])
        self.assertEqual(A.arena_options("one-against-two", 3, lone_side=1, lone_slot=2)["teams"], [0, 0, 1])
        self.assertEqual(A.arena_options("one-against-two", 3)["respawn"], "start")
        with self.assertRaises(ValueError):
            A.arena_options("one-against-two", 4)


class TurnTextTest(unittest.TestCase):
    def setUp(self):
        self.env = BattleCityEnv()
        self.addCleanup(self.env.close)

    def _walk(self, game, n, steps=240, seed=6):
        """Random orders; yields each observation and text for every seat."""
        obs, _ = self.env.reset(stage="1", seed=seed, players=["agent"] * n, ticks_per_step=30, max_ticks=3600, text=False, arena=A.arena_options(game, n))
        rng = random.Random(seed)
        for turn in range(1, steps + 1):
            yield obs, [A.render_arena_turn(obs["views"][i], i, turn, Memory(), 30, 60, game) for i in range(n)]
            actions = [{"move": rng.choice(["up", "down", "left", "right"]), "fire": rng.random() < 0.8} for _ in range(n)]
            obs, _, end, cut, _ = self.env.step(actions)
            if end or cut:
                return

    def test_the_score_lines_are_the_engine_counts(self):
        for game, n in GAMES:
            kills = 0
            for seed in (6, 7, 8):
                seen = 0
                for obs, texts in self._walk(game, n, seed=seed):
                    arena = obs["arena"]
                    seen = max(seen, sum(map(sum, arena["kills"])))
                    for i in range(n):
                        self.assertEqual(sum(arena["kills"][i]), obs["players"][i]["kills"]["basic"], "the kill map and the engine's count disagree")
                        for text in texts:
                            line = re.search(rf"^  Tank {i + 1}( \(.*?\))?: (\d+) kills?, destroyed (\d+) times?$", text, re.M)
                            self.assertIsNotNone(line, text)
                            self.assertEqual(int(line[2]), sum(arena["kills"][i]))
                            self.assertEqual(int(line[3]), arena["deaths"][i])
                kills += seen
            self.assertGreater(kills, 0, f"{game}: the walks should have had some kills, or this test proves nothing")

    def test_every_tank_is_where_the_text_says(self):
        for game, n in GAMES:
            for obs, texts in self._walk(game, n, steps=60):
                for viewer in range(n):
                    me = my_tank(obs, viewer)
                    if me is not None:
                        self.assertIn(f"YOU (tank {viewer + 1}): row {me['y'] / 8:.1f}, col {me['x'] / 8:.1f}, facing {me['direction']}", texts[viewer])
                    for t in obs["tanks"]:
                        if t["player"] != viewer:
                            self.assertRegex(texts[viewer], rf"Tank {t['player'] + 1}( \(your teammate\))?: row {t['y'] / 8:.1f}, col {t['x'] / 8:.1f}, facing {t['direction']}")

    def test_no_tank_is_called_by_a_classic_label_and_each_viewer_gets_its_own_view(self):
        for game, n in GAMES:
            for obs, texts in self._walk(game, n, steps=60):
                for viewer in range(n):
                    self.assertNotIn("YOUR EAGLE", texts[viewer])
                    self.assertNotIn("reappeared at your start", texts[viewer])
                    self.assertEqual(obs["views"][viewer]["arena"]["viewer"], viewer)

    def test_a_teammate_is_named_and_only_the_other_side_is_an_enemy(self):
        seen = False
        for obs, texts in self._walk("one-against-two", 3, steps=60):
            self.assertIn("You are on your own; the other side is tanks 2 and 3.", texts[0])
            self.assertIn("Your teammate is tank 3; the other side is tank 1.", texts[1])
            self.assertIn("Your teammate is tank 2; the other side is tank 1.", texts[2])
            self.assertNotIn("Enemy 3", texts[1])
            self.assertNotIn("enemy 3", texts[1])
            seen = seen or "Enemy 1" in texts[1]
        self.assertTrue(seen)

    def test_a_clear_shot_is_only_claimed_when_the_engine_says_so(self):
        claims = 0
        for game, n in GAMES:
            for obs, texts in self._walk(game, n):
                for viewer in range(n):
                    me = my_tank(obs["views"][viewer], viewer)
                    for number, cells in re.findall(r"You have a clear shot at enemy (\d+), ([\d.]+) cells away", texts[viewer]):
                        claims += 1
                        target = my_tank(obs, int(number) - 1)
                        self.assertIsNotNone(target)
                        lanes = [me["sight"][d] for d in me["sight"]]
                        self.assertTrue(any(l["kind"] == "bot" and l.get("tankId") == target["id"] and not l["bricks"] and f"{l['distance'] / 8:.1f}" == cells for l in lanes))
                        self.assertNotEqual(obs["arena"]["teams"][int(number) - 1], obs["arena"]["teams"][viewer])
        self.assertGreater(claims, 0)

    def test_a_tank_aimed_at_the_viewer_is_reported_and_the_viewer_is_named_in_its_aim(self):
        faced = 0
        for game, n in GAMES:
            for obs, texts in self._walk(game, n):
                for viewer in range(n):
                    view = obs["views"][viewer]
                    me = my_tank(view, viewer)
                    if me is None or me["helmet"] > 0:
                        continue
                    for t in view["tanks"]:
                        if t["player"] != viewer and A._aimed_at_me(t, me) and obs["arena"]["teams"][t["player"]] != obs["arena"]["teams"][viewer]:
                            faced += 1
                            self.assertIn(f"nemy {t['player'] + 1}", texts[viewer])
                            self.assertRegex(texts[viewer], rf"Tank {t['player'] + 1}[^\n]*Its bullet would hit first: you at ")
        self.assertGreater(faced, 0)


class GamesTest(unittest.TestCase):
    def test_a_turn_game_of_each_kind_replays_exactly(self):
        for game, n in GAMES:
            with self.subTest(game):
                summary, log, problems = play(game, [Roller(f"m{i}") for i in range(n)], mode="turn", max_seconds=20)
                self.assertEqual(problems, [])
                self.assertEqual(summary["result"], "timeout")
                self.assertEqual(summary["game_seconds"], 20.0)
                self.assertEqual(len(summary["seats"]), n)
                self.assertTrue(all(r.get("after") for r in log if r["type"] == "step"))

    def test_a_real_time_game_of_each_kind_replays_exactly(self):
        for game, n in GAMES:
            with self.subTest(game):
                summary, log, problems = play(game, [Roller(f"m{i}", delay_s=0.1 + i / 50) for i in range(n)], mode="realtime", max_seconds=6)
                self.assertEqual(problems, [])
                self.assertEqual(summary["game_seconds"], 6.0)
                self.assertEqual({r["player"] for r in log if r["type"] == "turn"}, set(range(n)))

    def test_changing_a_logged_position_fails_the_replay(self):
        with tempfile.TemporaryDirectory() as folder:
            log = Path(folder) / "game.jsonl"
            A.run_arena_episode([Roller(f"m{i}") for i in range(3)], game="free-for-all", stage="1", seed=6, mode="turn", max_seconds=5, log_path=log)
            rows = records(log)
            steps = [r for r in rows if r["type"] == "step"]
            steps[3]["after"]["tanks"][1] = [0, 0]
            log.write_text("\n".join(json.dumps(r) for r in rows) + "\n", encoding="utf-8")
            self.assertTrue(verify_log(log))

    def test_changing_a_logged_kill_count_fails_the_replay(self):
        with tempfile.TemporaryDirectory() as folder:
            log = Path(folder) / "game.jsonl"
            A.run_arena_episode([Roller(f"m{i}") for i in range(3)], game="free-for-all", stage="1", seed=6, mode="turn", max_seconds=5, log_path=log)
            rows = records(log)
            next(r for r in rows if r["type"] == "step")["after"]["kills"][0] = 9
            log.write_text("\n".join(json.dumps(r) for r in rows) + "\n", encoding="utf-8")
            self.assertTrue(verify_log(log))

    def test_every_seat_gets_the_same_rules_and_its_own_number(self):
        players = [Roller(f"m{i}") for i in range(3)]
        _, log, _ = play("free-for-all", players, mode="turn", max_seconds=2)
        config = log[0]
        self.assertEqual(config["prompt_version"], "arena-1")
        self.assertEqual(config["system"], A.build_arena_rules("free-for-all", 3, 30, 2, False))
        for i, player in enumerate(players):
            self.assertIn(f"you are tank {i + 1}", player.prompts[0])
            self.assertIn(f"Tank {i + 1} (you):", player.prompts[0])

    def _asked_after_out(self, log):
        """Answers logged for a tank after the turn it went out, with one life each."""
        gone = {}
        for r in log:
            if r["type"] == "step":
                for slot, place in enumerate(r["after"]["tanks"]):
                    if place is None and r["turn"] > 1:
                        gone.setdefault(slot, r["turn"])
        return sum(1 for r in log if r["type"] == "turn" and r["player"] in gone and r["turn"] > gone[r["player"]]), len(gone)

    def test_a_tank_out_of_lives_is_not_asked_again_and_the_check_can_fail(self):
        _, log, problems = play("free-for-all", [Roller(f"m{i}") for i in range(5)], mode="turn", max_seconds=60, lives=1, seed=8)
        self.assertEqual(problems, [])
        asked, gone = self._asked_after_out(log)
        self.assertGreater(gone, 0, "the game should have had someone go out")
        self.assertEqual(asked, 0)
        with mock.patch.object(A, "_out", return_value=False):
            _, broken, _ = play("free-for-all", [Roller(f"m{i}") for i in range(5)], mode="turn", max_seconds=60, lives=1, seed=8)
        self.assertGreater(self._asked_after_out(broken)[0], 0, "with the check switched off they are asked again")

    def test_a_destroyed_tank_is_asked_only_if_it_comes_back_within_the_turn(self):
        players = [Roller(f"m{i}") for i in range(7)]
        summary, log, problems = play("free-for-all", players, mode="turn", max_seconds=40)
        self.assertEqual(problems, [])
        self.assertGreater(sum(r["deaths_total"] for r in summary["seats"]), 0)
        for r in log:
            if r["type"] == "turn" and "DESTROYED" in r["prompt"].split("OTHER TANKS")[0]:
                due = re.search(r"You reappear [^\n]* in (\d+) frames", r["prompt"])
                self.assertIsNotNone(due, r["prompt"][:600])
                self.assertLessEqual(int(due[1]), 30)
        # At a 2 s pace a restart always falls within the turn, so the tank is asked.
        self.assertFalse(A._back_too_late({"tanks": [], "players": [{"state": "respawning", "lives": 2, "spawn": {"reappearIn": 1200}}]}, 0, 120))
        self.assertTrue(A._back_too_late({"tanks": [], "players": [{"state": "respawning", "lives": 2, "spawn": {"reappearIn": 1200}}]}, 0, 30))

    def test_real_time_asks_nobody_out_of_lives(self):
        _, log, problems = play("free-for-all", [Roller(f"m{i}", delay_s=0.05) for i in range(5)], mode="realtime", max_seconds=25, lives=1, seed=8)
        self.assertEqual(problems, [])
        gone = {}
        for r in (x for x in log if x["type"] == "turn"):
            for slot, place in enumerate(r["at"]["tanks"]):
                if place is None and r["tick"] > 60:
                    gone.setdefault(slot, r["tick"])
        late = [r for r in log if r["type"] == "turn" and r["player"] in gone and r["asked_tick"] > gone[r["player"]]]
        self.assertTrue(gone)
        self.assertEqual(late, [])

    def test_every_field_of_an_order_reaches_the_replay(self):
        for game, n in GAMES:
            summary, log, problems = play(game, [Roller(f"m{i}") for i in range(n)], mode="turn", max_seconds=12)
            self.assertEqual(problems, [])
            actions = [a for r in log if r["type"] == "step" for a in r["actions"]]
            self.assertTrue(any("distance" in a for a in actions))
            self.assertTrue(any("face" in a and "distance" in a for a in actions))
            answered = {r["player"] for r in log if r["type"] == "turn" and "fired" in (r["outcome"] or "")}
            self.assertEqual(answered, set(range(n)), "every tank's shots are seen, tanks 5-7 too")

    def test_a_dead_shooters_bullet_still_gives_the_kill_and_ties_share_a_place(self):
        seats = [A.Seat(i, Roller(f"m{i}"), "r") for i in range(3)]
        obs = {"arena": {"teams": [0, 1, 2], "kills": [[0, 1, 0], [0, 0, 1], [0, 0, 0]], "deaths": [0, 1, 1]},
               "players": [{"score": 0, "kills": {}, "lives": 1} for _ in range(3)]}
        book = A._Book(seats, lambda r: None)
        rows = A.game_summary(seats, obs, book)["seats"]
        self.assertEqual([r["place"] for r in rows], [1, 2, 3])
        obs["arena"]["deaths"] = [1, 1, 1]
        rows = A.game_summary(seats, obs, book)["seats"]
        self.assertEqual([r["place"] for r in rows], [1, 1, 3])

    def test_a_game_ends_when_one_player_is_left_and_the_ranks_follow_the_kills(self):
        summary, _, problems = play("free-for-all", [Roller(f"m{i}") for i in range(3)], mode="turn", max_seconds=240, lives=1, seed=8)
        self.assertEqual(problems, [])
        rows = sorted(summary["seats"], key=lambda r: r["place"])
        for a, b in zip(rows, rows[1:]):
            self.assertGreaterEqual((a["kills_total"], -a["deaths_total"]), (b["kills_total"], -b["deaths_total"]))
        if summary["result"] == "last_standing":
            self.assertEqual(sum(r["deaths_total"] == 0 for r in summary["seats"]), 1)

    def test_equal_kills_and_deaths_share_a_place(self):
        summary, _, _ = play("free-for-all", [Script(f"m{i}", []) for i in range(3)], mode="turn", max_seconds=2)
        self.assertEqual([r["place"] for r in summary["seats"]], [1, 1, 1])

    def test_a_side_with_more_kills_wins_at_the_time_limit_and_a_fault_has_no_winner(self):
        obs = {"arena": {"teams": [0, 1, 1], "kills": [[0, 1, 1], [0, 0, 0], [1, 0, 0]]}}
        self.assertEqual(A.side_winner(obs, "timeout"), 0)
        for result in ("draw", "error", "invalid", "cost_limit", "stopped"):
            self.assertIsNone(A.side_winner(obs, result), result)
        obs["arena"]["kills"] = [[0, 1, 0], [0, 0, 0], [1, 0, 0]]
        self.assertIsNone(A.side_winner(obs, "timeout"))
        self.assertEqual(A.side_winner(obs, "team1"), 1)

    def test_a_seat_whose_calls_keep_failing_ends_the_game_with_every_answer_logged(self):
        class Broken(Roller):
            def decide(self, system, user):
                raise RuntimeError("no such model")

        for mode in ("turn", "realtime"):
            with self.subTest(mode):
                good = [Roller("m0", delay_s=0.02), Roller("m2", delay_s=0.02)]
                summary, log, problems = play("free-for-all", [good[0], Broken("m1"), good[1]], mode=mode, max_seconds=60)
                self.assertEqual(problems, [])
                self.assertEqual(summary["result"], "error")
                self.assertLess(summary["game_seconds"], 10, "it shouldn't go on costing money")
                self.assertEqual(summary["seats"][1]["retired"], "api_errors")
                self.assertEqual(summary["seats"][1]["api_errors"], A.API_ERRORS_TO_RETIRE)
                self.assertIn("no such model", summary["api_error"])
                self.assertEqual(sum(1 for r in log if r["type"] == "error"), A.API_ERRORS_TO_RETIRE)
                self.assertEqual(summary["seats"][0]["turns"], sum(1 for r in log if r["type"] == "turn" and r["player"] == 0))
                logged = sum(r.get("cost_usd") or 0 for r in log if r["type"] == "turn")
                self.assertAlmostEqual(logged, summary["total_cost_usd"] or 0, places=4)

    def test_a_passing_error_costs_that_seat_one_answer_only(self):
        class Hiccup(Roller):
            calls = 0

            def decide(self, system, user):
                Hiccup.calls += 1
                if Hiccup.calls == 2:
                    raise RuntimeError("overloaded")
                return super().decide(system, user)

        summary, _, problems = play("free-for-all", [Roller("m0"), Hiccup("m1")], mode="turn", max_seconds=5)
        self.assertEqual(problems, [])
        self.assertEqual(summary["seats"][1]["api_errors"], 1)
        self.assertIsNone(summary["seats"][1]["retired"])

    def test_unusable_replies_retire_that_seat_only_and_count_against_it(self):
        class Bad(Roller):
            def decide(self, system, user):
                return Decision("stop", False, "", error="not JSON")

        summary, _, problems = play("free-for-all", [Roller("m0"), Bad("m1"), Roller("m2")], mode="turn", max_seconds=8)
        self.assertEqual(problems, [])
        self.assertEqual(summary["result"], "timeout")
        self.assertEqual(summary["seats"][1]["retired"], "unusable_replies")
        self.assertEqual(summary["seats"][1]["turns"], 5)

    def test_when_nobody_can_answer_the_game_ends(self):
        class Bad(Roller):
            def decide(self, system, user):
                return Decision("stop", False, "", error="not JSON")

        summary, _, _ = play("free-for-all", [Bad("m0"), Bad("m1")], mode="turn", max_seconds=60)
        self.assertEqual(summary["result"], "invalid")

    def test_the_cost_cap_ends_a_game_and_its_answers_are_all_recorded(self):
        class Priced(Roller):
            def decide(self, system, user):
                decision = super().decide(system, user)
                decision.model, decision.usage = "claude-haiku-5-5", {"input_tokens": 1_000_000}
                return decision

        summary, log, _ = play("free-for-all", [Priced("m0"), Priced("m1")], mode="turn", max_seconds=60, max_cost_usd=3.0)
        self.assertEqual(summary["result"], "cost_limit")
        logged = sum(r["cost_usd"] for r in log if r["type"] == "turn")
        self.assertAlmostEqual(logged, summary["total_cost_usd"], places=4)

    def test_settings_are_in_the_log(self):
        with tempfile.TemporaryDirectory() as folder:
            cfg = Path(folder) / "g.json"
            cfg.write_text(json.dumps({"game": "free-for-all", "stage": 1, "seed": 6, "mode": "turn", "decision_ticks": 30, "max_seconds": 2, "seat_rotation": 2, "commit": "abc",
                                       "seats": [{"name": "a", "provider": "anthropic", "model": "claude-haiku-5-5", "effort": "low"},
                                                 {"name": "b", "provider": "openai", "model": "x", "cache_rules": True, "max_output_tokens": 900}]}), encoding="utf-8")
            with redirect_stdout(io.StringIO()):
                A.main(["--config", str(cfg), "--log", str(Path(folder) / "g.jsonl"), "--dry-run"])
            first = records(Path(folder) / "g.jsonl")[0]
            self.assertEqual(first["seat_rotation"], 2)
            self.assertEqual(first["commit"], "abc")
            self.assertEqual(first["seat_settings"][0]["effort"], "low")
            self.assertTrue(first["seat_settings"][1]["cache_rules"])
            self.assertEqual(first["arena"]["teams"], [0, 1], "the engine's own start rotation isn't used")
            self.assertNotIn("rotation", first["arena"])


class RealPlayersTest(unittest.TestCase):
    """The players the paid plan would use, built with fake keys; nothing is called."""

    FILES = Path(__file__).resolve().parents[2] / "results" / "2026-11-06-new-rules" / "players"

    def test_every_planned_player_builds_with_its_settings_and_passes_the_paid_checks(self):
        fake = {"ANTHROPIC_API_KEY": "test-key-not-real", "AWS_BEARER_TOKEN_BEDROCK": "test-key-not-real", "TYPESAFE_API_KEY": "test-key-not-real"}
        with mock.patch.dict("os.environ", fake):
            for name, count in (("free-for-all", 7), ("one-against-two", 3)):
                specs = json.loads((self.FILES / f"{name}.json").read_text(encoding="utf-8"))
                self.assertEqual(len(specs), count)
                players = A.load_players(specs)
                self.assertEqual([p.model for p in players], [spec["model"] for spec in specs])
                arena_sweep.check_paid(name, specs, [{}] * (7 if name == "free-for-all" else 4), 1, 2)
                for spec, player in zip(specs, players):
                    if "gpt" in spec["model"]:
                        self.assertTrue(player.cache_rules, spec["name"])
                        self.assertEqual(player.params["max_completion_tokens"], spec["max_output_tokens"])
                        self.assertEqual(player.params["reasoning_effort"], "medium")


class TurnTextBitsTest(unittest.TestCase):
    """Situations a random walk rarely reaches, set up on a real view."""

    def setUp(self):
        with BattleCityEnv() as env:
            obs, _ = env.reset(stage="1", seed=6, players=["agent"] * 3, ticks_per_step=30, max_ticks=3600, text=False, arena=A.arena_options("free-for-all", 3))
        self.view = obs["views"][0]
        self.me = my_tank(self.view, 0)
        self.me["helmet"] = 0
        self.other = my_tank(self.view, 1)
        self.other["helmet"] = 0

    def text(self, **kw):
        return A.render_arena_turn(self.view, 0, 5, Memory(), 30, 60, "free-for-all", **kw)

    def threat(self, **extra):
        bullet = {"id": 900, "tankId": self.other["id"], "x": self.me["x"] + 6, "y": self.me["y"] - 40, "direction": "down", "speed": 0.12}
        self.view["bullets"] = [bullet]
        dodge = {"direction": "left", "distance": 8.0, "ticks": 20, "clear": True, "intoLineOf": []}
        self.me["threats"] = [{"bulletId": 900, "ticks": 25, "canShootDown": False, "lineUp": False, "cancelledBy": None, "dodges": [dodge], **extra}]

    def test_a_frozen_tank_is_told_and_its_ways_out_count_the_freeze(self):
        self.threat()
        self.assertIn("move left", self.text().split("DANGER:")[1])
        self.me["frozen"] = 900
        text = self.text()
        self.assertIn("You are FROZEN", text.split("THE SCORE")[0])
        ways = text.split("DANGER:")[1]
        self.assertIn("Not possible: shooting it down", ways)
        self.assertIn("move left (too slow", ways, "54 frames of freeze and 20 of driving don't beat a bullet 25 frames away")

    def test_a_bullet_with_a_tank_in_the_way_says_so_and_isnt_urgent(self):
        self.threat(inWay=my_tank(self.view, 2)["id"])
        text = self.text()
        self.assertIn("Tank 3 is in its way now", text.split("DANGER:")[1])
        self.assertNotIn("bullet hits you", text.split("THE SCORE")[0])

    def test_whose_bullet_will_meet_it_is_named(self):
        self.threat(cancelledBy=901)
        self.view["bullets"].append({"id": 901, "tankId": my_tank(self.view, 2)["id"], "x": self.me["x"] + 6, "y": self.me["y"] - 20, "direction": "up", "speed": 0.12})
        self.assertIn("Tank 3's bullet flying up is in the same lane", self.text())

    def test_a_tank_facing_you_is_still_told_while_you_are_shielded(self):
        self.other["aim"] = {"kind": "bot", "tankId": self.me["id"], "bricks": 0, "distance": 40, "dodges": []}
        self.assertIn("is facing you with a clear shot", self.text().split("THE SCORE")[0])
        self.me["helmet"] = 900
        top = self.text().split("THE SCORE")[0]
        self.assertIn("is facing you with a clear shot", top)
        self.assertIn("Your shield lasts", top)
        self.assertNotIn("no enemy faces you", top)

    def test_a_clear_shot_at_a_shielded_tank_says_the_shield_outlasts_the_bullet(self):
        self.me["sight"]["up"] = {"kind": "bot", "tankId": self.other["id"], "bricks": 0, "distance": 16}
        self.other["helmet"] = 2000
        top = self.text().split("THE SCORE")[0]
        self.assertIn("Its shield lasts", top)
        self.other["helmet"] = 0
        top = self.text().split("THE SCORE")[0]
        self.assertIn("You have a clear shot at enemy 2", top)
        self.assertNotIn("Its shield lasts", top)
        self.assertNotIn(": fire", top, "the text describes; it doesn't give the order")

    def test_a_bullet_in_flight_doesnt_rule_out_shooting_down_for_good(self):
        self.threat(lineUp=True)
        self.me["fireReady"] = False
        self.view["bullets"].append({"id": 902, "tankId": self.me["id"], "x": self.me["x"] + 6, "y": self.me["y"] - 10, "direction": "up", "speed": 0.12})
        text = self.text().split("DANGER:")[1]
        self.assertIn("shooting it down, unless your bullet in flight lands first", text)
        self.assertNotIn("can't fire before it hits", text)

    def test_the_last_spare_life_is_named(self):
        self.assertIn("using up your last spare life", A._you_line({"players": [{"lives": 1, "state": "respawning", "spawn": {"reappearIn": 500, "x": 8, "y": 8}}], "bullets": []}, None, 0, "free-for-all", 120))
        self.assertIn("one of your 2 spare lives", A._you_line({"players": [{"lives": 2, "state": "respawning", "spawn": {"reappearIn": 500, "x": 8, "y": 8}}], "bullets": []}, None, 0, "free-for-all", 120))

    def _before_after(self, cooldown=0, flying=False, facing="up", tick=120):
        tank = {"player": 0, "id": 1, "x": 80, "y": 80, "direction": "up", "cooldown": cooldown, "frozen": 0}
        arena = {"kills": [[0]], "freezes": [0]}
        before = {"tick": 0, "tanks": [tank], "bullets": [{"id": 5, "tankId": 1}], "arena": arena, "players": [{}], "terrain": ["." * 52] * 52, "eagle": None}
        after = {"tick": tick, "tanks": [{**tank, "direction": facing, "y": 40}], "bullets": [{"id": 5, "tankId": 1}] if flying else [], "arena": arena, "players": [{}], "terrain": ["." * 52] * 52, "eagle": None}
        return before, after, {"events": [{"deaths": 0, "shots": 0, "kills": {}, "score": 0}]}

    def test_the_reason_for_not_firing_fits_the_length_of_the_turn(self):
        before, after, info = self._before_after(cooldown=300)
        self.assertNotIn("reloading", A.arena_outcome(before, after, "up", True, info, 0, None, None), "300 ms can't block 2 s")
        before, after, info = self._before_after(cooldown=300, tick=10)
        self.assertIn("reloading", A.arena_outcome(before, after, "up", True, info, 0, None, None))
        before, after, info = self._before_after(flying=True)
        self.assertIn("still flying", A.arena_outcome(before, after, "up", True, info, 0, None, None))
        before, after, info = self._before_after()
        self.assertIn('with "then_face", fire waits', A.arena_outcome(before, after, "up", True, info, 0, 15.1, "left"))

    def test_no_order_is_given_where_the_classic_text_gives_one(self):
        text = self.text()
        self.assertNotIn("check DRIVING", text)
        self.assertNotIn("be ready to shoot first", text)
        self.assertNotIn("within 12 cells", text)

    def test_a_tank_that_came_back_isnt_told_a_distance_measured_from_its_old_position(self):
        start = {"tanks": [{"player": 0, "id": 1, "x": 0, "y": 0}]}
        now = {"tanks": [{"player": 0, "id": 2, "x": 160, "y": 160}]}
        order = {"turn": 3, "move": "right", "fire": False, "cells": 2.0, "then_face": None, "start": start}
        self.assertIn("counts from where it reappeared", A._doing(order, now, 0))
        self.assertNotIn("more cells", A._doing(order, now, 0))
        self.assertIn("destroyed now", A._doing(order, {"tanks": []}, 0))
        same = {"tanks": [{"player": 0, "id": 1, "x": 8, "y": 0}]}
        self.assertIn("it drives 1.0 more cells", A._doing(order, same, 0))


class SweepGridTest(unittest.TestCase):
    PLAYERS = [{"name": f"m{i}", "provider": "anthropic", "model": f"m{i}"} for i in range(7)]

    def test_over_seven_maps_each_model_takes_each_tank_number_once(self):
        games = arena_sweep.grid("free-for-all", self.PLAYERS, list(range(1, 8)), [6])
        self.assertEqual([g["stage"] for g in games], list(range(1, 8)))
        for slot in range(7):
            self.assertEqual({g["seats"][slot]["name"] for g in games}, {p["name"] for p in self.PLAYERS})

    def test_all_rotations_on_each_map_when_asked(self):
        games = arena_sweep.grid("free-for-all", self.PLAYERS, [1, 2], [6], 7)
        self.assertEqual(len(games), 14)
        for stage in (1, 2):
            rows = [g["seats"] for g in games if g["stage"] == stage]
            for slot in range(7):
                self.assertEqual({row[slot]["name"] for row in rows}, {p["name"] for p in self.PLAYERS})
        with self.assertRaises(ValueError):
            arena_sweep.grid("free-for-all", self.PLAYERS, [1], [6], 8)

    def test_one_against_two_plays_both_ends_and_both_pair_orders(self):
        games = arena_sweep.grid("one-against-two", self.PLAYERS[:3], [1], [6])
        self.assertEqual(len(games), 4)
        self.assertEqual({(g["lone_side"], [s["name"] for s in g["seats"] if s["name"] != "m0"][0]) for g in games}, {(0, "m1"), (0, "m2"), (1, "m1"), (1, "m2")})
        self.assertEqual([g["seats"][g["lone_slot"]]["name"] for g in games], ["m0"] * 4)
        self.assertEqual({g["lone_slot"] for g in games}, {0, 1, 2}, "the lone tank doesn't always move first")

    def test_one_against_two_can_play_one_pair_order_a_map_turning_between_maps(self):
        games = arena_sweep.grid("one-against-two", self.PLAYERS[:3], [1, 10, 12, 13], [6], pair_orders="alternate")
        self.assertEqual([(g["stage"], g["lone_side"]) for g in games], [(1, 0), (1, 1), (10, 0), (10, 1), (12, 0), (12, 1), (13, 0), (13, 1)])
        first = [[s["name"] for s in g["seats"] if s["name"] != "m0"][0] for g in games]
        self.assertEqual(first, ["m1", "m1", "m2", "m2", "m1", "m1", "m2", "m2"])
        self.assertEqual([g["rotation"] for g in games], [0, 0, 1, 1, 0, 0, 1, 1])
        self.assertEqual([g["seats"][g["lone_slot"]]["name"] for g in games], ["m0"] * 8)
        self.assertEqual([g["lone_slot"] for g in games], [0, 1, 2, 0, 1, 2, 0, 1])
        self.assertEqual(arena_sweep.grid("one-against-two", self.PLAYERS[:3], [1, 2], [6]),
                         arena_sweep.grid("one-against-two", self.PLAYERS[:3], [1, 2], [6], pair_orders="both"), "the default is unchanged")
        with self.assertRaises(ValueError):
            arena_sweep.grid("free-for-all", self.PLAYERS, [1], [6], pair_orders="alternate")
        with self.assertRaises(ValueError):
            arena_sweep.grid("one-against-two", self.PLAYERS[:3], [1], [6], pair_orders="one")

    def test_a_paid_sweep_needs_a_projection_and_a_stop(self):
        with tempfile.TemporaryDirectory() as folder:
            players = Path(folder) / "p.json"
            players.write_text(json.dumps(self.PLAYERS[:3]), encoding="utf-8")
            with self.assertRaises(SystemExit):
                arena_sweep.main(["--label", "x", "--game", "free-for-all", "--players", str(players), "--out", folder])
            with self.assertRaises(SystemExit):
                arena_sweep.main(["--label", "y", "--game", "free-for-all", "--players", str(players), "--out", folder, "--estimate", "5", "--hard-max-cost", "4"])

    def test_a_paid_sweep_refuses_what_the_guard_could_not_see_or_would_cost_more(self):
        haiku = {"name": "h", "provider": "anthropic", "model": "claude-haiku-5-5"}
        gpt = {"name": "g", "provider": "openai", "model": "global.openai.gpt-6-luna", "cache_rules": True}
        games = [{}] * 2
        arena_sweep.check_paid("free-for-all", [haiku, gpt], games, 1, 2)
        for players, count in (([haiku, {"name": "u", "provider": "openai", "model": "mystery-1", "cache_rules": True}], 2),  # no price
                               ([haiku, {**gpt, "cache_rules": False}], 2),  # three times the cost
                               ([haiku, gpt], 3)):  # the players don't turn through every number
            with self.subTest(players=players, count=count), self.assertRaises(SystemExit):
                arena_sweep.check_paid("free-for-all", players, [{}] * count, 1, 2)

    def test_a_dry_sweep_plays_every_game_and_logs_them(self):
        with tempfile.TemporaryDirectory() as folder:
            players = Path(folder) / "p.json"
            players.write_text(json.dumps(self.PLAYERS[:3]), encoding="utf-8")
            arena_sweep.main(["--label", "dry", "--game", "free-for-all", "--players", str(players), "--stages", "1-3", "--seeds", "6", "--mode", "turn",
                              "--max-seconds", "3", "--dry-run", "--out", folder, "--parallel", "2"])
            manifest = json.loads((Path(folder) / "sweeps" / "dry.json").read_text(encoding="utf-8"))
            self.assertEqual(len(manifest["games"]), 3)
            self.assertEqual(manifest["settings"]["decision_ticks"], 120)
            for game in manifest["games"]:
                log = Path(folder) / game["log"]
                self.assertEqual(verify_log(log), [])
                self.assertEqual(records(log)[-1]["type"], "summary")
                self.assertEqual([s["model"] for s in records(log)[0]["seats"]], [f"stand-in-for-{s['name']}" for s in game["seats"]])

    PRICED = [{"name": f"m{i}", "provider": "anthropic", "model": "claude-haiku-5-5", "dry_delay_s": 0.05, "dry_usage": {"input_tokens": 200_000}} for i in range(3)]

    def _sweep(self, folder, *extra):
        players = Path(folder) / "p.json"
        players.write_text(json.dumps(self.PRICED), encoding="utf-8")
        out = io.StringIO()
        with redirect_stdout(out), mock.patch.object(arena_sweep, "GUARD_EVERY_S", 0.2):
            arena_sweep.main(["--label", "guard", "--game", "free-for-all", "--players", str(players), "--stages", "1-2", "--seeds", "6", "--mode", "turn",
                              "--dry-run", "--out", folder, "--parallel", "2", *extra])
        manifest = json.loads((Path(folder) / "sweeps" / "guard.json").read_text(encoding="utf-8"))
        return out.getvalue(), [Path(folder) / g["log"] for g in manifest["games"]]

    def test_every_answer_is_priced_and_the_guard_counts_the_same_as_the_summary(self):
        with tempfile.TemporaryDirectory() as folder:
            _, logs = self._sweep(folder, "--max-seconds", "4")
            spent = _spent(logs)
            self.assertGreater(spent, 0)
            total = sum(records(p)[-1]["total_cost_usd"] for p in logs)
            self.assertAlmostEqual(spent, total, places=3)

    def test_passing_the_estimate_is_reported_and_every_game_still_finishes(self):
        with tempfile.TemporaryDirectory() as folder:
            printed, logs = self._sweep(folder, "--max-seconds", "4", "--estimate", "0.01", "--hard-max-cost", "1000")
            self.assertIn("OVER THE ESTIMATE", printed)
            self.assertNotIn("STOPPED", printed)
            for path in logs:
                self.assertEqual(records(path)[-1]["result"], "timeout")

    def test_the_emergency_stop_stops_the_games_on_purpose(self):
        with tempfile.TemporaryDirectory() as folder:
            printed, logs = self._sweep(folder, "--max-seconds", "600", "--estimate", "0.5", "--hard-max-cost", "1")
            ends = [records(p)[-1].get("result") for p in logs if p.exists()]
            self.assertTrue("STOPPED: the spend" in printed or set(ends) == {"cost_limit"}, (printed, ends))
            self.assertLess(_spent(logs), 2.5, "each game was held to what was left of the stop")

    def test_the_game_is_told_what_is_left_of_the_stop(self):
        seen = []

        class Child:
            returncode = 0

            def __init__(self, cmd, **_):
                seen.append(json.loads(Path(cmd[cmd.index("--config") + 1]).read_text(encoding="utf-8")))
                self.log = Path(cmd[cmd.index("--log") + 1])

            def communicate(self):
                self.log.write_text(json.dumps({"type": "summary", "result": "timeout"}) + "\n", encoding="utf-8")
                return "", ""

            def terminate(self):
                pass

        with tempfile.TemporaryDirectory() as folder, mock.patch.object(arena_sweep, "_commit", return_value="test"), \
                mock.patch.object(arena_sweep.subprocess, "Popen", Child):
            self._sweep(folder, "--max-seconds", "4", "--estimate", "1", "--hard-max-cost", "2")
        self.assertEqual([c["max_cost_usd"] for c in seen], [2, 2])
        self.assertEqual({c["decision_ticks"] for c in seen}, {120})
        self.assertEqual({c["commit"] for c in seen}, {"test"})

    def _child(self, results, started, stopped):
        class Child:
            returncode = 0

            def __init__(self, cmd, **_):
                self.n = len(started)
                started.append(cmd)
                self.log = Path(cmd[cmd.index("--log") + 1])
                self.done = threading.Event()

            def communicate(self):
                result = results[min(self.n, len(results) - 1)]
                if result == "slow-error":
                    # The first game answers, so the others start; then it fails while they run.
                    if self.n == 0:
                        for seat in range(3):
                            with self.log.open("a", encoding="utf-8") as f:
                                f.write(json.dumps({"type": "turn", "player": seat}) + "\n")
                        time.sleep(1.5)
                        self.log.write_text(json.dumps({"type": "summary", "result": "error", "api_error": "no such model"}) + "\n", encoding="utf-8")
                    else:
                        self.done.wait(6)
                        if not self.done.is_set():
                            stopped.append("played on")
                else:
                    self.log.write_text(json.dumps({"type": "summary", "result": result, "api_error": "no such model"}) + "\n", encoding="utf-8")
                return "", ""

            def terminate(self):
                stopped.append("terminated")
                self.done.set()

        return Child

    def test_a_first_game_that_fails_stops_the_sweep(self):
        started, stopped = [], []
        with tempfile.TemporaryDirectory() as folder, mock.patch.object(arena_sweep, "_commit", return_value="test"), \
                mock.patch.object(arena_sweep.subprocess, "Popen", self._child(["error"], started, stopped)):
            printed, _ = self._sweep(folder, "--max-seconds", "4", "--parallel", "1")
        self.assertEqual(len(started), 1)
        self.assertIn("STOPPED: the first game ended on a fault: no such model", printed)

    def test_a_failing_first_game_also_stops_games_already_running(self):
        started, stopped = [], []

        with tempfile.TemporaryDirectory() as folder, mock.patch.object(arena_sweep, "_commit", return_value="test"), \
                mock.patch.object(arena_sweep.subprocess, "Popen", self._child(["slow-error"], started, stopped)):
            printed, _ = self._sweep(folder, "--max-seconds", "4", "--parallel", "2")
        self.assertIn("STOPPED: the first game", printed)
        self.assertNotIn("played on", stopped)

    def test_three_games_on_a_fault_stop_the_sweep(self):
        started, stopped = [], []
        with tempfile.TemporaryDirectory() as folder, mock.patch.object(arena_sweep, "_commit", return_value="test"), \
                mock.patch.object(arena_sweep.subprocess, "Popen", self._child(["timeout", "error", "error", "error", "timeout"], started, stopped)):
            printed, _ = self._sweep(folder, "--max-seconds", "4", "--parallel", "1", "--rotations", "3", "--stages", "1-2")
        self.assertIn("STOPPED: 3 games ended on a fault", printed)
        self.assertEqual(len(started), 4)

    def test_skipping_games_already_played_keeps_the_players_turning_from_there(self):
        started, stopped = [], []
        seen = []

        class Child:
            returncode = 0

            def __init__(self, cmd, **_):
                seen.append(json.loads(Path(cmd[cmd.index("--config") + 1]).read_text(encoding="utf-8")))
                self.log = Path(cmd[cmd.index("--log") + 1])

            def communicate(self):
                self.log.write_text(json.dumps({"type": "summary", "result": "timeout"}) + "\n", encoding="utf-8")
                return "", ""

            def terminate(self):
                pass

        with tempfile.TemporaryDirectory() as folder, mock.patch.object(arena_sweep, "_commit", return_value="test"), \
                mock.patch.object(arena_sweep.subprocess, "Popen", Child):
            self._sweep(folder, "--max-seconds", "4", "--stages", "1,10,12", "--skip", "1", "--parallel", "1")
        self.assertEqual([c["stage"] for c in seen], [10, 12])
        self.assertEqual([c["seat_rotation"] for c in seen], [1, 2])
        self.assertEqual([s["name"] for s in seen[0]["seats"]], ["m1", "m2", "m0"])
        whole = arena_sweep.grid("free-for-all", self.PRICED, [1, 10, 12], [6])
        arena_sweep.check_paid("free-for-all", [{**p, "provider": "anthropic"} for p in self.PRICED], whole, 1, 2)

    def test_a_sample_plays_only_the_first_games_and_may_be_any_number(self):
        started, stopped = [], []
        with tempfile.TemporaryDirectory() as folder, mock.patch.object(arena_sweep, "_commit", return_value="test"), \
                mock.patch.object(arena_sweep.subprocess, "Popen", self._child(["timeout"], started, stopped)):
            self._sweep(folder, "--max-seconds", "4", "--sample", "1")
        self.assertEqual(len(started), 1)
        arena_sweep.check_paid("free-for-all", [{"name": "h", "provider": "anthropic", "model": "claude-haiku-5-5"}] * 2, [{}], 1, 2, sample=True)


if __name__ == "__main__":
    unittest.main()
