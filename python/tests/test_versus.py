"""Versus mode: the duel's facts as the prompt states them, the fairness of the two players' prompts, and its logs.

    python -m unittest discover -s python/tests
"""

import json
import re
import sys
import tempfile
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from battle_city_bench import BattleCityEnv  # noqa: E402
from battle_city_bench.llm import versus  # noqa: E402
from battle_city_bench.llm.prompt import Memory, my_tank, to_env_action  # noqa: E402
from battle_city_bench.llm.replay import verify_log  # noqa: E402
from battle_city_bench.llm.run import RandomPlayer, run_episode  # noqa: E402

REPO = Path(__file__).resolve().parents[2]


def duel(env: BattleCityEnv, stage: str = "1", seed: int = 0, ticks: int = 30, routes: bool = False) -> dict:
    obs, _ = env.reset(stage=stage, seed=seed, players=["agent", "agent"], ticks_per_step=ticks, max_ticks=10_800,
                       text=False, versus=True, base_routes=routes)
    return obs


class VersusConstantsTest(unittest.TestCase):
    """The versus numbers the prompt states must be the engine's."""

    def test_versus_facts_match_the_engine(self):
        source = (REPO / "env/src/versus.ts").read_text(encoding="utf-8")
        pair_ms = int(re.search(r"POWER_UP_PAIR_MS = ([\d_]+)", source).group(1).replace("_", ""))
        self.assertEqual(versus.POWER_UP_PAIR_S * 1000, pair_ms)
        kinds = re.search(r"VERSUS_POWER_UPS: PowerUpName\[\] = \[([^\]]*)\]", source).group(1)
        self.assertEqual(versus.POWER_UP_KINDS, re.findall(r"'(\w+)'", kinds))
        constants = (REPO / "battle-city/src/engine/constants.ts").read_text(encoding="utf-8")
        frames = lambda name: int(re.search(rf"{name} = frame\((\d+)\)", constants).group(1))  # noqa: E731
        self.assertLessEqual(abs(versus.HELMET_S - frames("HELMET_POWERUP_DURATION") / 60), 0.5)
        self.assertLessEqual(abs(2 - frames("SPAWN_HELMET_DURATION") / 60), 0.5)  # "a shield for about 2 s"
        self.assertEqual(versus.START_SPARE_LIVES, int(re.search(r"INITIAL_LIVES = (\d+)", constants).group(1)) - 1)
        with BattleCityEnv() as env:
            obs = duel(env)
        for view in obs["views"]:
            self.assertEqual([p["lives"] for p in view["players"]], [versus.START_SPARE_LIVES] * 2)
            me, them = my_tank(view, 0), my_tank(view, 1)
            self.assertEqual(({"x": me["x"], "y": me["y"]}, me["direction"]), (versus.MY_START, "up"))
            self.assertEqual(({"x": them["x"], "y": them["y"]}, them["direction"]), (versus.THEIR_START, "down"))
            self.assertEqual({"x": view["eagle"]["x"], "y": view["eagle"]["y"]}, versus.MY_EAGLE)
            self.assertEqual({"x": view["topEagle"]["x"], "y": view["topEagle"]["y"]}, versus.THEIR_EAGLE)


class CollectTest(unittest.TestCase):
    """The power-up race: its facts, the same text for both players, and its logs."""

    def test_collect_facts_match_the_engine(self):
        source = (REPO / "env/src/versus.ts").read_text(encoding="utf-8")
        pair_ms = int(re.search(r"COLLECT_PAIR_MS = ([\d_]+)", source).group(1).replace("_", ""))
        self.assertEqual(versus.COLLECT_PAIR_S * 1000, pair_ms)
        for hit in ("respawn", "freeze"):
            rules = versus.build_collect_rules(30, 60, hit)
            self.assertNotIn("eagle", rules.lower().replace("there are no eagles in this game", ""))
            self.assertIn(f"Every {versus.COLLECT_PAIR_S} s", rules)

    def test_a_hit_tank_reappears_after_about_the_stated_time(self):
        with BattleCityEnv() as env:
            env.reset(stage="1", seed=0, players=["agent", "agent"], ticks_per_step=1, max_ticks=3600, text=False,
                      versus=True, versus_game="collect")
            # P1 shoots its way right into P2's column (the old eagle's wall stays as brick), then fires up at P2.
            env.step([{"move": "right", "distance": 64, "fire": True}, None])
            for _ in range(300):
                env.step([None, None])
            env.step([{"move": "stop", "face": "up", "fire": True}, None])
            gone = back = None
            for tick in range(1, 2400):
                obs, *_ = env.step([None, None])
                if gone is None and my_tank(obs, 1) is None:
                    gone, told = tick, obs["players"][1]["spawn"]["reappearIn"]
                elif gone is not None and my_tank(obs, 1) is not None:
                    back = tick
                    break
        self.assertIsNotNone(back, "P2 was not hit, or never came back")
        self.assertLessEqual(abs((back - gone) / 60 - versus.REAPPEAR_S), 0.1)
        self.assertLessEqual(abs(told / 1000 - versus.REAPPEAR_S), 0.1)

    def test_both_players_read_the_same_text_at_the_start_of_every_map(self):
        with BattleCityEnv() as env:
            for stage in range(1, 36):
                obs, _ = env.reset(stage=str(stage), seed=6, players=["agent", "agent"], ticks_per_step=30, max_ticks=3600,
                                   text=False, versus=True, versus_game="collect")
                texts = [versus.render_versus_turn(v, 1, Memory(), 30, 60, game="collect") for v in obs["views"]]
                self.assertEqual(texts[0], texts[1], f"map {stage}")
                self.assertNotIn("EAGLE", texts[0])

    def test_a_race_runs_logs_and_replays_exactly(self):
        for hit in ("respawn", "freeze"):
            with tempfile.TemporaryDirectory() as d:
                log = Path(d) / "race.jsonl"
                summary = run_episode(RandomPlayer(3), p2=RandomPlayer(4), stage="15", seed=6, versus=True,
                                      versus_game="collect", collect_hit=hit, decision_ticks=30, max_seconds=20,
                                      log_path=log, progress_every=0)
                a, b = summary["collected"]
                self.assertEqual(summary["result"], "p1" if a > b else "p2" if b > a else "draw")
                self.assertEqual(verify_log(log), [])
                config = json.loads(log.read_text().splitlines()[0])
                self.assertEqual((config["versus_game"], config["collect_hit"], config["prompt_version"]),
                                 ("collect", hit, versus.COLLECT_PROMPT_VERSION))


class TextFollower:
    """A scripted race player that reads only the turn text: the power-up RIGHT NOW names (or the other one it names), else
    the waiting spot; it drives the route's first drive, firing on FIRING drives. No API."""

    model = "text-follower"
    provider = "none"
    DRIVE = re.compile(r"drive (up|down|left|right) ([0-9.]+) cells( FIRING)?")

    def __init__(self) -> None:
        self.waited = 0

    def decide(self, system: str, user: str):
        from battle_city_bench.llm.claude import Decision
        lines = user.splitlines()
        m = (re.search(r"The soonest power-up you get to before the opponent: at (row [0-9.]+, col [0-9.]+)", user)
             or re.search(r"Your soonest power-up other than that one: at (row [0-9.]+, col [0-9.]+)", user))
        route = None
        if m:
            line = next((l for l in lines if l.startswith(f"  power-up at {m.group(1)}")), "")
            route = self.DRIVE.search(line.split("To take it:")[1]) if "To take it:" in line else None
        elif "Where to wait for the next pair" in user:
            route = self.DRIVE.search(next(l for l in lines if "Where to wait" in l).split("To get there:")[1])
            self.waited += 1
        if route is None:
            return Decision("stop", False, "nothing to do")
        return Decision(route.group(1), bool(route.group(3)), "following the text", cells=float(route.group(2)))


class RaceTextTest(unittest.TestCase):
    """The race's text is enough to play well: a player that only follows it collects most power-ups."""

    def test_following_the_text_beats_a_random_player_and_uses_the_waiting_spot(self):
        follower = TextFollower()
        with tempfile.TemporaryDirectory() as d:
            log = Path(d) / "race.jsonl"
            summary = run_episode(follower, p2=RandomPlayer(9), stage="15", seed=6, versus=True, versus_game="collect",
                                  decision_ticks=30, max_seconds=60, log_path=log, progress_every=0)
            self.assertEqual(verify_log(log), [])
            prompts = [json.loads(l).get("prompt", "") for l in log.read_text().splitlines()]
        self.assertEqual(summary["result"], "p1")
        self.assertGreaterEqual(summary["collected"][0], 10)
        self.assertGreater(follower.waited, 0)
        self.assertTrue(any("Where to wait for the next pair" in p for p in prompts))


class VersusFairnessTest(unittest.TestCase):
    """Both players read text built the same way from their own side, so a symmetric state reads the same to both."""

    def test_both_players_read_the_same_text_at_the_start_of_every_map(self):
        with BattleCityEnv() as env:
            for stage in range(1, 36):
                views = duel(env, str(stage))["views"]
                texts = [versus.render_versus_turn(v, 1, Memory(), 30, 180) for v in views]
                self.assertEqual(texts[0], texts[1], f"map {stage}")
        rules = versus.build_versus_rules(30, 180)
        self.assertNotIn("P1", rules)
        self.assertNotIn("P2", rules)

    def test_mirrored_driving_keeps_both_texts_the_same(self):
        # P2 drives the mirror image of P1's moves (no firing; maps without ice): the state stays symmetric, and so
        # does what each reads. Firing and ice would show the original game's own small asymmetries (env tests).
        moves = ["up", "left", "up", "right", "down", "face_left", "up", "face_right", "left", "down"]
        with BattleCityEnv() as env:
            for stage in ("2", "5"):
                duel(env, stage)
                for i in range(60):
                    move = moves[(i * 7 + int(stage)) % len(moves)]
                    cells = None if move.startswith("face_") else 1.0 + i % 3
                    a = to_env_action(move, False, cells)
                    obs, _, terminated, truncated, _ = env.step([a, versus.turn_action(a)])
                    texts = [versus.render_versus_turn(v, i + 2, Memory(), 30, 180) for v in obs["views"]]
                    self.assertEqual(texts[0], texts[1], f"map {stage}, turn {i + 2}")
                    if terminated or truncated:
                        break

    def test_p2s_answers_are_turned_back(self):
        self.assertEqual(versus.turn_action({"move": "up", "fire": True, "distance": 8.0, "face": "left"}),
                         {"move": "down", "fire": True, "distance": 8.0, "face": "right"})
        self.assertEqual(versus.turn_action({"move": "stop", "face": "down", "fire": False}),
                         {"move": "stop", "face": "up", "fire": False})


class Versus3Test(unittest.TestCase):
    """Prompt versus-3: versus-2 plus routes to the opponent's eagle; the same text for both players."""

    def test_rules_add_the_routes_and_keep_versus_2(self):
        v2, v3 = versus.build_versus_rules(30, 180), versus.build_versus_rules(30, 180, "versus-3")
        self.assertEqual(versus.build_versus_rules(30, 180, "versus-2"), v2)
        self.assertIn("A drive marked FIRING", v3)
        self.assertNotIn("FIRING", v2)
        with self.assertRaises(ValueError):
            versus.build_versus_rules(30, 180, "versus-9")

    def test_both_players_read_the_same_text(self):
        moves = ["up", "left", "up", "right", "down", "face_left", "up", "face_right", "left", "down"]
        with BattleCityEnv() as env:
            for stage in range(1, 36):
                views = duel(env, str(stage), routes=True)["views"]
                texts = [versus.render_versus_turn(v, 1, Memory(), 30, 180, version="versus-3") for v in views]
                self.assertEqual(texts[0], texts[1], f"map {stage}")
            # And while P2 drives the mirror image of P1's moves (maps without ice; see the versus-2 test).
            for stage in ("2", "12"):
                duel(env, stage, routes=True)
                for i in range(40):
                    move = moves[(i * 7 + int(stage)) % len(moves)]
                    a = to_env_action(move, False, None if move.startswith("face_") else 1.0 + i % 3)
                    obs, _, terminated, truncated, _ = env.step([a, versus.turn_action(a)])
                    texts = [versus.render_versus_turn(v, i + 2, Memory(), 30, 180, version="versus-3") for v in obs["views"]]
                    self.assertEqual(texts[0], texts[1], f"map {stage}, turn {i + 2}")
                    if terminated or truncated:
                        break

    def test_map_12_gets_a_route(self):
        with BattleCityEnv() as env:
            text = versus.render_versus_turn(duel(env, "12", routes=True)["views"][0], 1, Memory(), 30, 180, version="versus-3")
        self.assertIn("The opponent's eagle, by a longer way: drive ", text)
        self.assertIn("The opponent's quickest way by any route", text)

    def test_a_versus_3_duel_logs_and_replays(self):
        with tempfile.TemporaryDirectory() as d:
            log = Path(d) / "duel3.jsonl"
            run_episode(RandomPlayer(1), p2=RandomPlayer(2), stage="12", seed=6, versus=True, versus_prompt="versus-3",
                        decision_ticks=30, max_seconds=20, log_path=log, progress_every=0)
            self.assertEqual(verify_log(log), [])
            config = json.loads(log.read_text().splitlines()[0])
            self.assertEqual(config["prompt_version"], "versus-3")
            self.assertIn("A drive marked FIRING", config["system"])


class Versus4Test(unittest.TestCase):
    """Prompt versus-4: versus-3 plus when a shot at an eagle would hit it (the engine plays the shots out; the engine
    test 'hit times' pins every number to the tick), with the spots listed by it."""

    HIT = re.compile(r"(shot would hit (?:the|your) eagle about )[\d.]+ (turns|frames?)( from now)")

    def test_rules_add_the_hit_times_and_keep_versus_3(self):
        v3, v4 = versus.build_versus_rules(30, 180, "versus-3"), versus.build_versus_rules(30, 180, "versus-4")
        self.assertIn("each next shot waits for the last bullet to land", v4)
        self.assertNotIn("shot would hit", v3)
        self.assertEqual(v4.count("A drive marked FIRING"), 1)

    def test_spots_are_listed_by_when_the_shot_would_hit(self):
        # Map 1 after P1 drives up 2.8 cells (a game of 2026-11-03 where the old order led a model to shoot at 10 brick
        # layers 19 cells away): the long drive up to 2 layers comes first now.
        texts = {}
        with BattleCityEnv() as env:
            for version in ("versus-3", "versus-4"):
                env.reset(stage="1", seed=6, players=["agent", "agent"], ticks_per_step=30, max_ticks=10_800, text=False,
                          versus=True, base_routes=True, hit_times=version == "versus-4")
                obs, *_ = env.step([to_env_action("up", True, 2.8), None])
                texts[version] = versus.render_versus_turn(obs["views"][0], 2, Memory(), 30, 180, version=version)
        text, old = texts["versus-4"], texts["versus-3"]
        spots = [line for line in text.splitlines() if line.startswith("  The opponent's eagle: drive ")]
        hits = [float(re.search(r"would hit the eagle about ([\d.]+) turns", line).group(1)) for line in spots]
        self.assertEqual(hits, sorted(hits))
        self.assertIn("drive up 20.2 cells", spots[0])
        self.assertIn("2 brick layers", spots[0])
        self.assertIn("26 brick layers", spots[-1])
        first_old = next(line for line in old.splitlines() if line.startswith("  The opponent's eagle: drive "))
        self.assertIn("26 brick layers", first_old)

    def test_both_players_read_the_same_text_but_for_the_hit_times(self):
        # The engine's muzzle sits 6 px from a tank's left (or top) edge whichever way it faces, so P2's bullets fly
        # 1 px off the mirror image of P1's and a wall can take a few frames more or less: the times are each one's
        # own. Everything else, and the order of the spots, is the same.
        with BattleCityEnv() as env:
            for stage in range(1, 36):
                obs, _ = env.reset(stage=str(stage), seed=6, players=["agent", "agent"], ticks_per_step=30,
                                   max_ticks=10_800, text=False, versus=True, base_routes=True, hit_times=True)
                texts = [self.HIT.sub(r"\1T \2\3", versus.render_versus_turn(v, 1, Memory(), 30, 180, version="versus-4"))
                         for v in obs["views"]]
                self.assertEqual(texts[0], texts[1], f"map {stage}")

    def test_a_versus_4_duel_logs_and_replays(self):
        with tempfile.TemporaryDirectory() as d:
            log = Path(d) / "duel4.jsonl"
            run_episode(RandomPlayer(1), p2=RandomPlayer(2), stage="1", seed=6, versus=True, versus_prompt="versus-4",
                        decision_ticks=30, max_seconds=20, log_path=log, progress_every=0)
            self.assertEqual(verify_log(log), [])
            records = [json.loads(line) for line in log.read_text().splitlines()]
            self.assertEqual(records[0]["prompt_version"], "versus-4")
            self.assertIn("each next shot waits for the last bullet to land", records[0]["system"])
            self.assertTrue(any("would hit the eagle about" in r["prompt"] for r in records if r["type"] == "turn"))


class MirroredRulesTest(unittest.TestCase):
    """Mirrored versus rules (env versus.ts; the engine test 'mirrored rules' plays every map): on by default for new
    games, logged, and used by the replay."""

    def test_new_games_log_them_and_replay_with_them(self):
        with tempfile.TemporaryDirectory() as d:
            for mirrored in (True, False):
                log = Path(d) / f"duel-{mirrored}.jsonl"
                kwargs = {} if mirrored else {"mirrored": False}
                run_episode(RandomPlayer(1), p2=RandomPlayer(2), stage="1", seed=6, versus=True, decision_ticks=30,
                            max_seconds=10, log_path=log, progress_every=0, **kwargs)
                self.assertIs(json.loads(log.read_text().splitlines()[0])["mirrored"], mirrored)
                self.assertEqual(verify_log(log), [])

    def test_the_replay_starts_the_game_with_the_logged_rules(self):
        from battle_city_bench.llm.replay import _reset
        config = {"stage": "1", "seed": 0, "players": ["agent", "agent"], "max_seconds": 10, "versus": True}
        for mirrored, offset in ((True, 6), (False, 7)):
            with BattleCityEnv() as env:
                obs = _reset(env, {**config, "mirrored": mirrored}, 1)
                while my_tank(obs["views"][0], 0) is None or my_tank(obs["views"][0], 1) is None:
                    obs, *_ = env.step([None, None])
                obs, *_ = env.step([{"move": "stop", "fire": True}, {"move": "stop", "fire": True}])
                for view in obs["views"]:
                    bullet = next(b for b in view["bullets"] if b["owner"] == 0)
                    shift = 6 if view is obs["views"][0] else offset
                    self.assertEqual(bullet["x"] - my_tank(view, 0)["x"], shift, f"mirrored {mirrored}")

    def test_both_players_read_exactly_the_same_text_firing_included(self):
        moves = ["up", "left", "up", "right", "down", "face_left", "up", "face_right", "left", "down"]
        with BattleCityEnv() as env:
            for stage in ("1", "12", "15", "34"):
                obs, _ = env.reset(stage=stage, seed=6, players=["agent", "agent"], ticks_per_step=30, max_ticks=10_800,
                                   text=False, versus=True, base_routes=True, hit_times=True, mirrored=True)
                for i in range(40):
                    move = moves[(i * 7 + int(stage)) % len(moves)]
                    a = to_env_action(move, i % 3 != 2, None if move.startswith("face_") else 1.0 + i % 3)
                    obs, _, terminated, truncated, _ = env.step([a, versus.turn_action(a)])
                    texts = [versus.render_versus_turn(v, i + 2, Memory(), 30, 180, version="versus-4") for v in obs["views"]]
                    self.assertEqual(texts[0], texts[1], f"map {stage}, turn {i + 2}")
                    if terminated or truncated:
                        break


class HintFollower:
    """A scripted duel player that takes the versus-4 eagle hints literally (as the side-bias test of 2026-11-04)."""

    model = "hint"
    provider = "none"
    LINE = re.compile(r"Your line of fire reaches THE OPPONENT'S EAGLE: (fire|face (up|down|left|right) and fire)")
    SPOT = re.compile(r"The opponent's eagle: drive (up|down|left|right) ([0-9.]+) cells to [^,]+, then face (up|down|left|right)")
    ROUTE = re.compile(r"The opponent's eagle, by a longer way: drive (up|down|left|right) ([0-9.]+) cells")

    def decide(self, system: str, user: str):
        from battle_city_bench.llm.claude import Decision
        if m := self.LINE.search(user):
            return Decision("stop" if m.group(1) == "fire" else f"face_{m.group(2)}", True, "Fire at the eagle.")
        if m := self.ROUTE.search(user):
            return Decision(m.group(1), True, "Follow the route.", cells=max(float(m.group(2)), 0.01))
        if m := self.SPOT.search(user):
            return Decision(m.group(1), True, "To the spot.", cells=max(float(m.group(2)), 0.01), then_face=m.group(3))
        return Decision("stop", False, "Nothing to follow.")


class FairPickupsTest(unittest.TestCase):
    """The fifth asymmetry (found 2026-11-04 by a scripted tank playing itself): the engine gives a power-up to the
    first player slot touching it, so when the tanks met between a pair P1 took both; fair_pickups gives a power-up both
    touch to the tank on whose side it lies (env versus.ts). Maps 15 and 11, variation 6: the games where it showed."""

    def play(self, d: str, stage: str, fair: bool) -> list[dict]:
        log = Path(d) / f"self-{stage}-{fair}.jsonl"
        run_episode(HintFollower(), p2=HintFollower(), stage=stage, seed=6, versus=True, versus_prompt="versus-4",
                    decision_ticks=30, max_seconds=95, log_path=log, progress_every=0, fair_pickups=fair)
        self.assertEqual(verify_log(log), [])
        return [json.loads(line) for line in log.read_text().splitlines()]

    def test_a_tank_playing_itself_stays_a_mirror_image_and_each_takes_one_of_the_pair(self):
        with tempfile.TemporaryDirectory() as d:
            for stage in ("15", "11"):
                records = self.play(d, stage, True)
                self.assertIs(records[0]["fair_pickups"], True)
                turns = [r for r in records if r["type"] == "turn"]
                self.assertTrue(all(t["prompt"] == t["p2"]["prompt"] for t in turns), f"map {stage}")
                self.assertNotIn(records[-1]["result"], ("p1", "p2"), f"map {stage}")
                both = [t for t in turns if "power-up" in t["outcome"] and "power-up" in t["p2"]["outcome"]]
                self.assertTrue(both, f"map {stage}: the tanks never took a pair at once")

    def test_without_them_p1_takes_both_and_a_side_wins(self):
        with tempfile.TemporaryDirectory() as d:
            for stage in ("15", "11"):
                records = self.play(d, stage, False)
                self.assertIs(records[0]["fair_pickups"], False)
                turns = [r for r in records if r["type"] == "turn"]
                split = next(t for t in turns if t["prompt"] != t["p2"]["prompt"])
                before = turns[turns.index(split) - 1]
                self.assertIn("power-up", before["outcome"])
                self.assertNotIn("power-up", before["p2"]["outcome"])
                self.assertIn(records[-1]["result"], ("p1", "p2"), f"map {stage}")


class Versus5Test(unittest.TestCase):
    """versus-5: versus-4, but a drive shorter than 0.05 cells in a route reads to two places, never "0.0 cells"."""

    def test_rules_are_versus_4s(self):
        self.assertEqual(versus.build_versus_rules(30, 180, "versus-5"), versus.build_versus_rules(30, 180, "versus-4"))

    def test_small_drives_read_to_two_places(self):
        legs = [{"direction": "down", "distance": 0.24}, {"direction": "left", "distance": 0.02},
                {"direction": "up", "distance": 8.0}]
        self.assertEqual(versus._drives_text(legs), "down 0.0 cells, then left 0.0 cells, then up 1.0 cells (3 drives)")
        self.assertEqual(versus._drives_text(legs, small=True),
                         "down 0.03 cells, then left 0.01 cells, then up 1.0 cells (3 drives)")

    def test_a_drive_shorter_than_half_a_frames_travel_does_not_move_the_tank(self):
        # What makes "down 0.03 cells" true: the drive ends at once, still within 0.05 cells of the point asked for.
        with BattleCityEnv() as env:
            obs, _ = env.reset(stage="1", seed=6, players=["agent", "agent"], ticks_per_step=30, max_ticks=10_800,
                               text=False, versus=True, mirrored=True)
            while my_tank(obs["views"][0], 0) is None:
                obs, *_ = env.step([None, None])
            obs, *_ = env.step([{"move": "up", "fire": False, "distance": 8.0}, None])
            before = my_tank(obs["views"][0], 0)
            obs, *_ = env.step([{"move": "up", "fire": False, "distance": 0.24}, None])
            after = my_tank(obs["views"][0], 0)
            self.assertEqual((after["x"], after["y"], after["direction"]), (before["x"], before["y"], before["direction"]))

    def test_turn_text_is_versus_4s_but_for_small_drives(self):
        moves = ["up", "left", "up", "right", "down", "face_left", "up", "face_right", "left", "down"]
        small = 0
        with BattleCityEnv() as env:
            for stage in ("1", "12", "15", "34"):
                obs, _ = env.reset(stage=stage, seed=6, players=["agent", "agent"], ticks_per_step=30, max_ticks=10_800,
                                   text=False, versus=True, base_routes=True, hit_times=True, mirrored=True,
                                   fair_pickups=True)
                for i in range(40):
                    move = moves[(i * 7 + int(stage)) % len(moves)]
                    a = to_env_action(move, i % 3 != 2, None if move.startswith("face_") else 1.0 + i % 3)
                    obs, _, terminated, truncated, _ = env.step([a, versus.turn_action(a)])
                    for v in obs["views"]:
                        v4 = versus.render_versus_turn(v, i + 2, Memory(), 30, 180, version="versus-4")
                        v5 = versus.render_versus_turn(v, i + 2, Memory(), 30, 180, version="versus-5")
                        self.assertNotRegex(v5, r"(drive|then) (up|down|left|right) 0\.0 cells")
                        if re.search(r"(drive|then) (up|down|left|right) 0\.0 cells", v4):
                            small += 1
                            self.assertEqual(re.sub(r"0\.0[0-9] cells", "0.0 cells", v5), v4)
                        else:
                            self.assertEqual(v5, v4)
                    if terminated or truncated:
                        break


class VersusEpisodeTest(unittest.TestCase):
    def test_a_duel_runs_logs_and_replays_exactly(self):
        with tempfile.TemporaryDirectory() as d:
            log = Path(d) / "duel.jsonl"
            summary = run_episode(RandomPlayer(1), p2=RandomPlayer(2), stage="2", seed=3, versus=True, decision_ticks=30,
                                  max_seconds=60, log_path=log, progress_every=0)
            self.assertIn(summary["result"], ("p1", "p2", "draw", "timeout"))
            self.assertTrue(summary["versus"])
            self.assertEqual(summary["winner"], summary["result"] if summary["result"] in ("p1", "p2") else None)
            self.assertEqual(verify_log(log), [])
            records = [json.loads(line) for line in log.read_text().splitlines()]
            config = records[0]
            self.assertTrue(config["versus"])
            self.assertEqual(config["prompt_version"], versus.VERSUS_PROMPT_VERSION)
            self.assertEqual(config["system"], config["p2_system"])
            turn = records[1]
            self.assertIn("p2", turn)
            self.assertEqual(len(turn["actions"]), 2)

    def test_versus_needs_two_models(self):
        with self.assertRaises(ValueError):
            run_episode(RandomPlayer(1), versus=True, max_turns=1)


if __name__ == "__main__":
    unittest.main()
