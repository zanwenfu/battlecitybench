"""Tests of the LLM harness with a fake Claude client: no API key or network needed.

    python -m unittest discover -s python/tests
"""

import itertools
import json
import os
import re
import sys
import tempfile
import unittest
from pathlib import Path
from types import SimpleNamespace

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from battle_city_bench import BattleCityEnv  # noqa: E402
from battle_city_bench.llm.claude import FALLBACK_BETA, ClaudePlayer, parse_reply  # noqa: E402
from battle_city_bench.llm.prompt import (  # noqa: E402
    DIRECTIONS, OPPOSITE, RESPONSE_SCHEMA, Labels, Memory, _duel, build_rules, describe_outcome, my_tank, render_turn,
    to_env_action,
)
from battle_city_bench.llm import prompt  # noqa: E402
from battle_city_bench.llm.run import IdlePlayer, run_episode  # noqa: E402


def fake_response(text, stop_reason="end_turn", iterations=None, model="claude-opus-5-5"):
    usage = SimpleNamespace(input_tokens=900, output_tokens=40, cache_read_input_tokens=1800,
                            cache_creation_input_tokens=0, iterations=iterations)
    return SimpleNamespace(content=[SimpleNamespace(type="text", text=text)], stop_reason=stop_reason,
                           stop_details=SimpleNamespace(category="cyber"), usage=usage, model=model)


class FakeClient:
    """Records each request and replies with the queued responses (the last one repeats)."""

    def __init__(self, *responses):
        self.responses = list(responses)
        self.calls = []
        self.messages = SimpleNamespace(create=lambda **kw: self._reply("messages", kw))
        self.beta = SimpleNamespace(messages=SimpleNamespace(create=lambda **kw: self._reply("beta", kw)))

    def _reply(self, endpoint, kwargs):
        self.calls.append((endpoint, kwargs))
        return self.responses.pop(0) if len(self.responses) > 1 else self.responses[0]


GOOD = json.dumps({"plan": "Hold and shoot up.", "move": "face_up", "fire": True})


class RequestTest(unittest.TestCase):
    def test_rate_limits_and_overload_are_waited_out(self):
        from unittest import mock

        import anthropic

        def refusal(cls, status):
            # Built without an HTTP response, whose library the SDK has renamed across versions.
            error = cls.__new__(cls)
            Exception.__init__(error, "slow down")
            error.status_code = status
            return error

        replies = iter([refusal(anthropic.RateLimitError, 429), refusal(anthropic.APIStatusError, 529), fake_response(GOOD)])

        def create(**kw):
            reply = next(replies)
            if isinstance(reply, Exception):
                raise reply
            return reply

        client = SimpleNamespace(messages=SimpleNamespace(create=create), beta=SimpleNamespace(messages=SimpleNamespace(create=create)))
        with mock.patch("battle_city_bench.llm.claude.time.sleep") as sleep:
            d = ClaudePlayer(model="claude-opus-5-5", client=client).decide("R", "T")
        self.assertEqual((d.move, d.error), ("face_up", None))
        self.assertEqual([c.args[0] for c in sleep.call_args_list], [10, 20])
        self.assertEqual(d.retries, 2)  # the two waits; the fake has no SDK retry count
        # With the SDK's raw-response view, its own retries are added.
        from battle_city_bench.llm.claude import call_counting_retries
        raw = SimpleNamespace(parse=lambda: "reply", retries_taken=3)
        endpoint = SimpleNamespace(with_raw_response=SimpleNamespace(create=lambda **kw: raw))
        self.assertEqual(call_counting_retries(endpoint, {}), ("reply", 3))
        # Other API errors still go straight to the caller.
        replies = iter([refusal(anthropic.APIStatusError, 400)])
        with mock.patch("battle_city_bench.llm.claude.time.sleep"), self.assertRaises(anthropic.APIStatusError):
            ClaudePlayer(model="claude-opus-5-5", client=client).decide("R", "T")

    def test_opus_request_caches_rules_enforces_schema_and_opts_into_fallbacks(self):
        client = FakeClient(fake_response(GOOD))
        ClaudePlayer(model="claude-opus-5-5", client=client).decide("RULES", "TURN")
        endpoint, kw = client.calls[0]
        self.assertEqual(endpoint, "beta")
        self.assertEqual(kw["system"], [{"type": "text", "text": "RULES", "cache_control": {"type": "ephemeral"}}])
        self.assertEqual(kw["messages"], [{"role": "user", "content": "TURN"}])
        self.assertEqual(kw["output_config"], {"format": {"type": "json_schema", "schema": RESPONSE_SCHEMA}, "effort": "medium"})
        self.assertEqual((kw["betas"], kw["fallbacks"]), ([FALLBACK_BETA], "default"))
        self.assertNotIn("thinking", kw)

    def test_models_without_server_fallbacks_use_the_plain_endpoint(self):
        client = FakeClient(fake_response(GOOD))
        ClaudePlayer(model="claude-haiku-5-5", effort=None, client=client).decide("RULES", "TURN")
        endpoint, kw = client.calls[0]
        self.assertEqual(endpoint, "messages")
        self.assertNotIn("fallbacks", kw)
        self.assertNotIn("effort", kw["output_config"])

    def test_workspace_from_the_environment_goes_in_a_header(self):
        try:
            import anthropic  # noqa: F401
        except ImportError:
            self.skipTest("the anthropic SDK is not installed")
        from unittest import mock

        with mock.patch.dict(os.environ, {"ANTHROPIC_API_KEY": "fake", "ANTHROPIC_WORKSPACE_ID": "wrkspc_test"}):
            with_workspace = ClaudePlayer().client
        with mock.patch.dict(os.environ, {"ANTHROPIC_API_KEY": "fake"}, clear=True):
            without = ClaudePlayer().client
        self.assertEqual(with_workspace.default_headers.get("anthropic-workspace-id"), "wrkspc_test")
        self.assertNotIn("anthropic-workspace-id", without.default_headers)

    def test_bedrock_endpoint_sends_the_same_request_with_its_model_id_and_key(self):
        client = FakeClient(fake_response(GOOD))
        bedrock = "https://bedrock-runtime.us-east-1.amazonaws.com/anthropic"
        ClaudePlayer(model="claude-sonnet-5-5", client=client, base_url=bedrock).decide("RULES", "TURN")
        plain = FakeClient(fake_response(GOOD))
        ClaudePlayer(model="claude-sonnet-5-5", client=plain).decide("RULES", "TURN")
        (endpoint, kw), (_, kw_plain) = client.calls[0], plain.calls[0]
        self.assertEqual(kw["model"], "global.anthropic.claude-sonnet-5-5")
        # Nothing else differs, except that Bedrock's route refuses the server-side fallbacks, so they stay off there.
        self.assertEqual(endpoint, "messages")
        self.assertEqual({**kw, "model": kw_plain["model"]}, {k: v for k, v in kw_plain.items() if k not in ("betas", "fallbacks")})
        try:
            import anthropic  # noqa: F401
        except ImportError:
            self.skipTest("the anthropic SDK is not installed")
        from unittest import mock

        with mock.patch.dict(os.environ, {"AWS_BEARER_TOKEN_BEDROCK": "bedrock-fake", "ANTHROPIC_WORKSPACE_ID": "wrkspc_test"},
                             clear=True):
            real = ClaudePlayer(model="claude-sonnet-5-5", base_url=bedrock, api_key_env="AWS_BEARER_TOKEN_BEDROCK").client
        self.assertEqual((str(real.base_url).rstrip("/"), real.api_key), (bedrock, "bedrock-fake"))
        self.assertNotIn("anthropic-workspace-id", real.default_headers)

    def test_thinking_summary_is_opt_in(self):
        client = FakeClient(fake_response(GOOD))
        ClaudePlayer(client=client, thinking_summary=True).decide("R", "T")
        self.assertEqual(client.calls[0][1]["thinking"], {"type": "adaptive", "display": "summarized"})


class DecisionTest(unittest.TestCase):
    def test_valid_reply(self):
        fallback = [SimpleNamespace(type="message"), SimpleNamespace(type="fallback_message")]
        d = ClaudePlayer(client=FakeClient(fake_response(GOOD, iterations=fallback))).decide("R", "T")
        self.assertEqual((d.move, d.fire, d.plan, d.error), ("face_up", True, "Hold and shoot up.", None))
        self.assertTrue(d.fallback)
        self.assertEqual(d.usage["cache_read_input_tokens"], 1800)

    def test_unusable_replies_become_errors_not_actions(self):
        cases = [
            (fake_response("not json"), "not valid JSON"),
            (fake_response(json.dumps({"plan": "x", "move": "jump", "fire": False})), "not one of"),
            (fake_response("", stop_reason="refusal"), "refusal (cyber)"),
            (fake_response('{"plan": "x", "mo', stop_reason="max_tokens"), "max_tokens"),
        ]
        for response, error in cases:
            d = ClaudePlayer(client=FakeClient(response)).decide("R", "T")
            self.assertIsNone(d.move)
            self.assertIn(error, d.error)

    def test_parse_reply_checks_types(self):
        with self.assertRaises(ValueError):
            parse_reply(json.dumps({"plan": "x", "move": "up", "fire": "yes"}))

    def test_face_moves_become_turn_in_place(self):
        self.assertEqual(to_env_action("face_left", True), {"move": "stop", "face": "left", "fire": True})
        self.assertEqual(to_env_action("up", False), {"move": "up", "fire": False})


class PromptTest(unittest.TestCase):
    def setUp(self):
        with BattleCityEnv() as env:
            self.obs, _ = env.reset(stage="1", seed=1, ticks_per_step=12, text=False)
        self.text = render_turn(self.obs, 1, Memory(), Labels(), 12, 180)

    def test_states_the_agent_and_eagle_positions(self):
        self.assertIn("YOU (P1): row 24.0, col 8.0, facing up - 0 stars - gun ready", self.text)
        self.assertIn("EAGLE: row 24.0, col 12.0 (2 x 2 cells), intact", self.text)
        self.assertIn("BULLETS:\n  none", self.text)

    def test_lines_of_fire_warn_about_the_eagle(self):
        self.assertIn("right -> YOUR EAGLE or its wall at 1.0 cells - never fire this way", self.text)
        self.assertIn("up    -> the map edge at 24.0 cells  <- you face this way", self.text)

    def test_map_matches_the_listed_positions(self):
        lines = self.text.split("positions rounded to whole cells):\n")[1].splitlines()
        grid = lines[2:28]
        self.assertEqual(len(grid), 26)
        self.assertEqual(grid[24][4 + 8:4 + 10], "1^")
        self.assertEqual(grid[25][4 + 12:4 + 14], "EE")

    def test_no_assist_omits_engine_facts(self):
        text = render_turn(self.obs, 1, Memory(), Labels(), 12, 180, assist=False)
        self.assertNotIn("LINES OF FIRE", text)
        self.assertNotIn("DANGER", text)

    def test_rules_scale_with_the_turn_length(self):
        self.assertIn("held for 12 frames (200 ms", build_rules(12))
        self.assertIn("In one turn you drive 1.1 cells", build_rules(12))
        self.assertIn("In one turn you drive 2.8 cells", build_rules(30))

    def test_rules_mention_a_teammate_only_when_there_is_one(self):
        solo, team = build_rules(12), build_rules(12, two_players=True)
        self.assertIn("at most 4 on the field", solo)
        self.assertNotIn("TEAM PLAY", solo)
        self.assertIn("when you are destroyed with no spare lives left", solo)
        self.assertIn("at most 6 on the field", team)
        self.assertIn("TEAM PLAY", team)
        self.assertIn("a hit freezes it for 1 s", team)
        self.assertIn("when both you and your teammate are destroyed", team)
        self.assertIn("cannot talk to each other or see each other's plans", team)

    def test_rules_are_written_for_the_players_own_tank(self):
        p2 = build_rules(12, two_players=True, slot=1)
        self.assertIn("as tank P2.", p2)
        self.assertIn("your teammate, tank P1", p2)
        self.assertIn("(row 24.0, col 16.0, facing up)", p2)  # P2's start position
        self.assertIn('"2^" over "22" is you', p2)

    def test_outcome_says_who_froze_whom(self):
        def tank(slot, frozen):
            return {"player": slot, "side": "player", "x": 64, "y": 160, "direction": "up", "cooldown": 0, "frozen": frozen}

        def obs(f1, f2):
            return {"tanks": [tank(0, f1), tank(1, f2)], "players": [{}, {}]}

        quiet = {"score": 0, "kills": {"basic": 0}, "deaths": 0, "shots": 0}
        info = {"events": [quiet, quiet]}
        self.assertIn("YOUR BULLET HIT YOUR TEAMMATE", describe_outcome(obs(0, 0), obs(0, 900), "stop", True, info, slot=0))
        self.assertIn("FROZEN by your teammate's bullet", describe_outcome(obs(0, 0), obs(0, 900), "stop", False, info, slot=1))
        self.assertNotIn("FROZEN", describe_outcome(obs(0, 900), obs(0, 700), "stop", False, info, slot=1))  # still thawing

    def test_each_player_sees_the_game_from_its_own_tank(self):
        with BattleCityEnv() as env:
            obs, _ = env.reset(stage="1", seed=3, players=["agent", "agent"], ticks_per_step=12, text=False)
            for _ in range(3):
                obs, *_ = env.step([{"move": "up"}, {"move": "stop"}])
        labels = Labels()
        p1 = render_turn(obs, 4, Memory(), labels, 12, 180, slot=0)
        p2 = render_turn(obs, 4, Memory(), labels, 12, 180, slot=1)
        self.assertIn("YOU (P1): row 20.6, col 8.0", p1)
        self.assertIn("TEAMMATE (P2): row 24.0, col 16.0, facing up, standing still", p1)
        self.assertIn("YOU (P2): row 24.0, col 16.0", p2)
        self.assertIn("TEAMMATE (P1): row 20.6, col 8.0, facing up, driving up", p2)
        for text in (p1, p2):
            self.assertNotIn("agent", text)  # nothing says who or what controls the teammate

    def test_bullets_are_drawn_where_listed_and_never_over_a_tank(self):
        with BattleCityEnv() as env:
            obs, _ = env.reset(stage="1", seed=1, ticks_per_step=12, text=False)
            for _ in range(80):
                obs, *_ = env.step({"move": "stop", "fire": True})
                if len(obs["bullets"]) >= 2:
                    break
        text = render_turn(obs, 2, Memory(), Labels(), 12, 180)
        grid = text.split("positions rounded to whole cells):\n")[1].splitlines()[2:28]
        for b in obs["bullets"]:
            r, c = int((b["y"] + 1.5) // 8), int((b["x"] + 1.5) // 8)
            self.assertIn(f"row {(b['y'] + 1.5) / 8:.1f}, col {(b['x'] + 1.5) / 8:.1f}", text)
            self.assertIn(grid[r][4 + c], "*12ABCDEFGHIJKLMNOPQRST^v<>")

    def test_a_shot_that_hits_at_once_is_reported_as_fired(self):
        from battle_city_bench.llm.prompt import describe_outcome

        with BattleCityEnv() as env:
            before, _ = env.reset(stage="1", seed=1, text=False)
            after, _, _, _, info = env.step({"move": "stop", "face": "down", "fire": True})
        self.assertIn("fired", describe_outcome(before, after, "face_down", True, info))
        self.assertNotIn("did not fire", describe_outcome(before, after, "face_down", True, info))


class EngineConstantsTest(unittest.TestCase):
    """The numbers the prompt states must be the engine's (env.info()["facts"] reads them from the engine)."""

    def test_prompt_constants_match_the_engine(self):
        with BattleCityEnv() as env:
            facts = env.info()["facts"]
        enemies = ["basic", "fast", "power", "armor"]
        self.assertEqual(prompt.SPEED_PX_PER_MS["player"], facts["playerSpeed"])
        self.assertEqual({t: prompt.SPEED_PX_PER_MS[t] for t in enemies}, facts["enemySpeed"])
        self.assertEqual(prompt.BULLET_PX_PER_MS, facts["enemyBulletSpeed"])
        self.assertEqual(prompt.PLAYER_BULLET_PX_PER_MS, facts["playerBulletSpeed"])
        self.assertEqual(prompt.PLAYER_RELOAD_MS, facts["playerReloadMs"])
        self.assertEqual(prompt.PLAYER_BULLET_LIMIT, facts["playerBulletLimit"])
        # The map size the rules and the real-time note state: the terrain grid is 2 x 2 quarters a cell.
        with BattleCityEnv() as env:
            obs, _ = env.reset(stage="1", seed=0, text=False)
        self.assertEqual((len(obs["terrain"]), len(obs["terrain"][0])), (2 * prompt.MAP_CELLS, 2 * prompt.MAP_CELLS))
        self.assertEqual(prompt.ENEMY_POINTS, facts["enemyPoints"])
        self.assertEqual(prompt.SPAWNS, facts["playerSpawns"])
        self.assertEqual(prompt.MAX_ENEMIES, {1: facts["maxEnemiesOnField"]["single"], 2: facts["maxEnemiesOnField"]["multi"]})
        self.assertEqual(facts["enemyFireRange"], {"eagle": prompt.ENEMY_FIRE_RANGE_PX, "player": prompt.ENEMY_FIRE_RANGE_PX})
        self.assertIn(f"within {prompt.ENEMY_FIRE_RANGE_PX // prompt.CELL} cells", build_rules(12))
        self.assertEqual(facts["enemyAimOffset"], prompt.ENEMY_AIM_OFFSET_PX)
        self.assertEqual(facts["bulletLane"], {"offset": prompt.BULLET_OFFSET_PX, "width": prompt.BULLET_WIDTH_PX})
        self.assertEqual(round(facts["shovelSteelMs"] / 1000), prompt.SHOVEL_S)
        self.assertEqual([n - 1 for n in prompt.POWER_UP_CARRIERS], facts["powerUpCarriers"])
        with BattleCityEnv() as env:
            obs, _ = env.reset(stage="7", seed=0, text=False)
        on_field = len(obs["spawning"]) + sum(t["side"] == "bot" for t in obs["tanks"])
        self.assertEqual(obs["remainingBots"] + on_field, prompt.TOTAL_ENEMIES)
        # How seldom an enemy turns to shoot a player beside or behind it: private constants in the source.
        brain = (Path(__file__).resolve().parents[2] / "battle-city/src/engine/ai/bot-brain.ts").read_text()
        const = lambda name: re.search(rf"^const {name} = (.+)$", brain, re.M).group(1).strip()
        self.assertEqual(const("AIM_RANGE"), f"{prompt.ENEMY_TURN_RANGE_PX // 16} * BLOCK_SIZE")  # BLOCK_SIZE is 16 px
        self.assertEqual(float(const("AIM_CHANCE")), prompt.ENEMY_TURN_CHANCE)
        self.assertEqual(int(const("AIM_RAMP").replace("_", "")), prompt.ENEMY_TURN_RAMP_S * 1000)
        self.assertEqual(int(const("AIM_HOLD")), prompt.ENEMY_TURN_HOLD_MS)
        self.assertIn("rising to 1 chance in 20 each time it could fire after the first 60 s", build_rules(12))
        # v1.3: the too-close gap and the ice slide (perception.ts, pinned by env.test.ts "v1.3 facts").
        self.assertEqual(facts["closeGapPx"], prompt.CLOSE_GAP_PX)
        self.assertEqual(facts["ice"], {"minPx": prompt.ICE_MIN_PX, "overshootPx": prompt.ICE_OVERSHOOT_PX,
                                        "lockPx": prompt.ICE_LOCK_PX})

    def test_view_window_sizes_match_the_engine(self):
        # The partial view: the only window sizes the text may state are the engine test's (env/test/partialview.test.ts
        # places an enemy R cells minus 1 px, R cells and R + 0.25 cells from the tank for each), and the engine's window
        # is "everything within R cells of your tank on each side" in the prompt's own cells.
        source = (Path(__file__).resolve().parents[2] / "env/test/partialview.test.ts").read_text()
        self.assertEqual(re.search(r"^const CANDIDATES = \[(.+)\]$", source, re.M).group(1),
                         ", ".join(str(r) for r in prompt.VIEW_CELLS_CANDIDATES))
        self.assertEqual(int(re.search(r"^const FULL = (\d+)$", source, re.M).group(1)), prompt.FULL_VIEW_CELLS)
        self.assertEqual(prompt.FULL_VIEW_CELLS, prompt.MAP_CELLS)
        self.assertIn(prompt.VIEW_CELLS, (None, *prompt.VIEW_CELLS_CANDIDATES))
        with BattleCityEnv() as env:
            for cells in (*prompt.VIEW_CELLS_CANDIDATES, prompt.FULL_VIEW_CELLS):
                obs, _ = env.reset(stage="1", seed=0, players=["agent", "agent"], ticks_per_step=30, text=False,
                                   view_window=cells)
                for _ in range(3):
                    self.assertEqual(obs["viewWindow"], cells)
                    for slot, view in enumerate(obs["views"]):
                        at = prompt.my_tank(obs, slot) or prompt.SPAWNS[slot]
                        reach = cells * prompt.CELL
                        self.assertEqual(view["view"]["cells"], cells)
                        self.assertEqual(view["view"]["window"], {"x0": at["x"] - reach, "y0": at["y"] - reach,
                                                                  "x1": at["x"] + prompt.TANK_PX + reach,
                                                                  "y1": at["y"] + prompt.TANK_PX + reach})
                        width = view["view"]["window"]["x1"] - view["view"]["window"]["x0"]
                        self.assertEqual(width, (2 * cells + prompt.TANK_PX // prompt.CELL) * prompt.CELL)
                    obs, *_ = env.step([{"move": "up", "fire": False}, {"move": "left", "fire": False}])

    def test_enemy_hp_matches_what_spawns(self):
        # Enemy hp is set inside BattleScene.spawnBot, so check it on real spawned tanks instead.
        # Stage 2 sends 2 armor, then fast tanks. Nobody shoots them, so their hp stays at full.
        seen = {}
        with BattleCityEnv() as env:
            env.reset(stage="2", seed=0, ticks_per_step=60, text=False)
            for _ in range(60):
                obs, _, terminated, truncated, _ = env.step({"move": "stop"})
                seen.update({t["level"]: t["hp"] for t in obs["tanks"] if t["side"] == "bot"})
                if terminated or truncated:
                    break
        self.assertIn("armor", seen)
        self.assertGreaterEqual(len(seen), 2, seen)
        for level, hp in seen.items():
            self.assertEqual(hp, prompt.ENEMY_HP[level], level)


class SituationTest(unittest.TestCase):
    """The stage summary, the eagle's wall and the real-time look-ahead, against the engine."""

    def test_the_wall_report_opens_exactly_when_a_bullet_can_reach_the_eagle(self):
        # P1 starts left of the eagle on stage 1; firing right chips the eagle's left wall one layer per shot.
        states = []
        with BattleCityEnv() as env:
            obs, _ = env.reset(stage="1", seed=1, ticks_per_step=1, text=False)
            self.assertEqual({w.side for w in prompt.eagle_wall(obs)}, {"top", "left", "right"})  # bottom: map edge
            for _ in range(600):
                left = next(w for w in prompt.eagle_wall(obs) if w.side == "left")
                state = "open" if left.open else "intact" if left.pieces == left.total else "damaged"
                if not states or states[-1] != state:
                    states.append(state)
                obs, _, terminated, truncated, info = env.step({"move": "stop", "face": "right", "fire": True})
                if terminated or truncated:
                    break
        self.assertEqual(states, ["intact", "damaged", "open"])
        self.assertEqual(info["result"], "eagle")  # the next shot through the opening reached the eagle
        text = render_turn(obs, 9, Memory(), Labels(), 12, 180)
        self.assertIn("EAGLE: row 24.0, col 12.0 (2 x 2 cells), DESTROYED", text)

    def test_the_stage_summary(self):
        with BattleCityEnv() as env:
            obs, _ = env.reset(stage="2", seed=0, ticks_per_step=12, text=False)
        text = render_turn(obs, 1, Memory(), Labels(), 12, 180, deaths=1)
        self.assertIn("Enemy tanks: 0 of 20 destroyed (0 by you); 0 on the field and 1 appearing; 19 still to come, "
                      "in this order: 1 armor, 4 fast, 14 basic.", text)
        self.assertIn("Still to come with a power-up: the 3rd of them (enemy #4), the 10th of them (enemy #11), "
                      "the 17th of them (enemy #18).", text)
        self.assertIn("You have been destroyed 1 time so far.", text)
        self.assertIn("Its wall: top intact (brick); left intact (brick); right intact (brick).", text)

    def test_the_rules_teach_hunting_not_hiding(self):
        rules = build_rules(12)
        self.assertIn("2. Hunt; don't wait.", rules)
        self.assertIn("4. When an enemy faces you with a clear shot, take the safest way", rules)
        self.assertIn("Shooting first wins only when you are exactly lined up with it (your bullet paths at most 3 px apart)", rules)
        self.assertNotIn("Don't stay in an enemy's line of fire", rules)
        self.assertNotIn("stay out of those lines", build_rules(90, realtime=True))

    def test_the_rules_say_what_the_tank_does_while_the_model_thinks(self):
        hold = build_rules(30, realtime=True, while_thinking="hold")
        stop = build_rules(30, realtime=True, while_thinking="stop")
        self.assertIn("WHILE YOU THINK, YOUR TANK KEEPS CARRYING OUT YOUR LAST ORDER, the whole time", hold)
        self.assertIn('If it says "fire": true, the tank keeps firing whenever its gun is ready.', hold)
        self.assertIn("WHILE YOU THINK, YOUR TANK CARRIES OUT YOUR LAST ORDER FOR ONLY 30 FRAMES (500 ms), driving and "
                      "firing as you said. Then it stands still and holds its fire until your next answer.", stop)
        self.assertNotIn("WHILE YOU THINK", build_rules(30))

    def test_where_to_shoot_from_lists_the_engine_spots(self):
        found = 0
        with BattleCityEnv() as env:
            for seed in range(1, 6):
                obs, _ = env.reset(stage="1", seed=seed, ticks_per_step=30, text=False)
                for _ in range(40):
                    me = my_tank(obs)
                    if me and me["shots"]:
                        labels = Labels()
                        text = render_turn(obs, 1, Memory(), labels, 30, 180)
                        s = me["shots"][0]
                        t = next(t for t in obs["tanks"] if t["id"] == s["tankId"])
                        self.assertRegex(text, rf"  Enemy {labels.of(t)} \({t['level']}, .*\): drive {s['drive']} "
                                               rf"{s['distance'] / 8:.1f} cells to .*, then face {s['face']}: clear shot")
                        found += 1
                        break
                    obs, _, terminated, truncated, _ = env.step({"move": "stop"})
                    if terminated or truncated:
                        break
        self.assertGreaterEqual(found, 3)
        self.assertNotIn("WHERE TO SHOOT FROM", render_turn(obs, 1, Memory(), Labels(), 30, 180, assist=False))

    def test_facing_you_lists_the_ways_safest_first_with_the_engine_windows(self):
        seen = {"busy": 0, "ready": 0, "step first": 0, "shoot first": 0}
        with BattleCityEnv() as env:
            for seed in range(1, 9):
                obs, _ = env.reset(stage="1", seed=seed, ticks_per_step=6, text=False)
                for _ in range(200):
                    me = my_tank(obs)
                    lines = render_turn(obs, 1, Memory(), Labels(), 6, 180).splitlines() if me else []
                    for i, line in enumerate(lines):
                        if "is facing you with a clear shot" not in line or "lined up" not in line:
                            continue
                        block = [line] + [x for x in itertools.takewhile(lambda x: x.startswith("    "), lines[i + 1:])]
                        options = [x.strip() for x in block[1:]]
                        busy = any(b["tankId"] == me["id"] for b in obs["bullets"]) and not me["fireReady"]
                        shoot = [o for o in options if o.partition(": ")[2].startswith("shoot it")]
                        if busy and "Your gun can't fire" not in line:
                            continue  # its shot back is blocked
                        if busy:
                            self.assertIn("Your gun can't fire until your bullet in flight is gone", line)
                            self.assertEqual(shoot, [])
                        elif not shoot:
                            continue  # its shot back is blocked
                        elif "hits," not in shoot[0]:
                            self.assertRegex(shoot[0], r"none of its shots can hit you|still hits you, even after yours destroys it")
                        seen["busy" if busy else "ready"] += 1
                        if options and not options[0].startswith("You can't"):
                            seen["shoot first" if options[0].startswith("Safest: shoot it") else "step first"] += 1
                    obs, _, terminated, truncated, _ = env.step({"move": "stop", "face": "up", "fire": True})
                    if terminated or truncated:
                        break
        for key, n in seen.items():
            self.assertGreater(n, 0, seen)

    def test_duel_options_are_sorted_by_the_engine_windows(self):
        with BattleCityEnv() as env:
            obs, _ = env.reset(stage="1", seed=1, ticks_per_step=1, text=False)
        me = my_tank(obs)
        bot = {"id": 99, "side": "bot", "level": "basic", "hp": 1, "x": me["x"] + 8, "y": me["y"] - 32, "direction": "down",
               "aim": {"kind": "player", "tankId": me["id"], "distance": 16, "bricks": 0, "replyOffset": 8, "shootWindow": 9,
                       "dodges": [{"direction": "left", "distance": 2, "ticks": 4, "clear": True, "intoLineOf": [], "window": 0},
                                  {"direction": "right", "distance": 18, "ticks": 24, "clear": True, "intoLineOf": [], "window": 15}]}}
        me["sight"]["up"] = {"kind": "bot", "tankId": 99, "distance": 16, "bricks": 0}
        labels = Labels()
        how, options = _duel(me, bot, 0, 30, {99: bot}, labels)
        self.assertEqual(how, "Not exactly lined up (its bullet path is 1.0 cells beside yours): your bullets would pass each other.")
        self.assertEqual([o.text for o in options], [
            "move left 0.4 cells (out of its line in 4 frames): none of its shots can hit you",
            "shoot it (fire): a shot it fires in the next 9 frames still hits you, even after yours destroys it",
            "move right 2.4 cells (out of its line in 24 frames): a shot it fires in the next 15 frames still hits you",
        ])
        # Exactly lined up with a ready gun: shooting first comes first, and a tie goes to the shot.
        bot["aim"].update(replyOffset=0, shootWindow=0)
        self.assertTrue(_duel(me, bot, 0, 30, {99: bot}, labels)[1][0].text.startswith("shoot it (fire): none of its shots"))
        # An armor tank: never judged safe to shoot out head-on.
        bot.update(level="armor", hp=4)
        bot["aim"]["shootWindow"] = None
        options = _duel(me, bot, 0, 30, {99: bot}, labels)[1]
        self.assertEqual(options[-1].text, "shoot it (fire): it takes 4 hits, one every 0.3 s at best, and its shots can "
                                           "get through between yours")

    def test_power_ups_say_where_they_are_taken_and_what_lies_under_them(self):
        # Game 1 of the first series (2026-11-01): a star half over the brick column at cols 14-15, the
        # tank lined up with the star's listed col 15, its way up blocked by that brick.
        with BattleCityEnv() as env:
            obs, _ = env.reset(stage="1", seed=1, ticks_per_step=1, text=False)
        me = my_tank(obs)
        me.update(x=120, y=168, direction="right")
        obs["powerUps"] = [{"name": "star", "x": 120, "y": 152}]
        me["pickups"] = [{"x": 120, "y": 152, "legs": [{"direction": "right", "distance": 8},
                                                       {"direction": "up", "distance": 4}], "ticks": 9}]
        text = render_turn(obs, 1, Memory(), Labels(), 30, 180)
        self.assertIn("star at row 19.0, col 15.0 (2.0 rows above you, in line with you). Its middle: rows 19.5-20.5, "
                      "cols 15.5-16.5, with brick under its left half. To take it: drive right 1.0 cells, then up 0.7 "
                      "cells (about 9 frames).", text)
        rows = {line[:3]: line[4:] for line in text.split("MAP (")[1].splitlines() if line[:2].strip().isdigit()}
        self.assertEqual(rows["19 "][14:18], "##?.")  # the brick under the star's left half stays visible
        self.assertNotIn("To take it", render_turn(obs, 1, Memory(), Labels(), 30, 180, assist=False))
        me["pickups"] = []
        self.assertIn("No driving route reaches its middle from where you are: brick, steel or water walls it off",
                      render_turn(obs, 1, Memory(), Labels(), 30, 180))
        # A long route shows its first drives and how many more follow.
        legs = [("up", 16), ("left", 8), ("up", 24), ("right", 40), ("up", 8), ("left", 4)]
        me["pickups"] = [{"x": 120, "y": 152, "legs": [{"direction": d, "distance": n} for d, n in legs], "ticks": 140}]
        self.assertIn("To take it: drive up 2.0 cells, then left 1.0 cells, then up 3.0 cells, then 3 more drives "
                      "(6 drives, about 4.7 turns).", render_turn(obs, 1, Memory(), Labels(), 30, 180))
        self.assertIn("Power-ups appear where part of that middle lies over brick, steel, water or the eagle",
                      build_rules(30))
        # Driving up from there is blocked, and the outcome says by what.
        before, after = json.loads(json.dumps(obs)), json.loads(json.dumps(obs))
        my_tank(after)["direction"] = "up"
        info = {"events": [{"deaths": 0, "kills": {}, "shots": 0, "score": 0}]}
        self.assertEqual(describe_outcome(before, after, "up", False, info), "turned, then blocked by brick, did not move up")

    def test_right_now_puts_the_eagle_and_your_tank_first(self):
        with BattleCityEnv() as env:
            obs, _ = env.reset(stage="1", seed=1, ticks_per_step=90, text=False)
            obs, *_ = env.step([{"move": "stop"}])
        self.assertIn("RIGHT NOW: nothing urgent.", render_turn(obs, 1, Memory(), Labels(), 30, 180))
        self.assertNotIn("RIGHT NOW", render_turn(obs, 1, Memory(), Labels(), 30, 180, assist=False))
        # Enemy A straight above the eagle (row 24, col 12) facing down, and you level with it, facing it.
        bot = next(t for t in obs["tanks"] if t["side"] == "bot")
        bot.update(x=96, y=112, direction="down")
        obs["tanks"] = [t for t in obs["tanks"] if t["side"] != "bot" or t is bot]
        me = my_tank(obs)
        me.update(x=40, y=112, direction="right")
        me["sight"]["up"] = {"kind": "edge", "tankId": None, "distance": 96, "bricks": 0, "brickDistance": None}
        me["sight"]["right"] = {"kind": "bot", "tankId": bot["id"], "distance": 40, "bricks": 0, "brickDistance": None}
        gap = 192 - (112 + 16)
        # The engine's aim reaches the eagle itself: nothing in between.
        bot["aim"] = {"kind": "eagle", "distance": gap, "bricks": 0, "brickDistance": None, "tankId": None}
        text = render_turn(obs, 1, Memory(), Labels(), 30, 180)
        self.assertIn("RIGHT NOW (most urgent first; the details are below):\n  - THE EAGLE IS EXPOSED: enemy A faces it "
                      "with nothing in between, 8.0 cells away: one shot from it ends the stage. To stop it: fire.\n"
                      "  - Your gun: ready.", text)
        self.assertLess(text.index("RIGHT NOW"), text.index("THE STAGE SO FAR"))
        # It reaches the top of the eagle's wall instead.
        bot["aim"]["distance"] = gap - 8
        self.assertIn("  - Enemy A is shooting at the eagle's top wall (8 of 8 pieces left), 7.0 cells away; once through, "
                      "it hits the eagle. To stop it: fire.", render_turn(obs, 1, Memory(), Labels(), 30, 180))
        obs["botsFrozen"] = True  # frozen enemies don't fire
        self.assertIn("RIGHT NOW: nothing urgent.", render_turn(obs, 1, Memory(), Labels(), 30, 180))
        obs["botsFrozen"] = False
        bot["aim"] = {"kind": "edge", "distance": 300, "bricks": 0, "brickDistance": None, "tankId": None}

        # Its bullet flying down at the eagle: the wall's top stops it, until that is shot away.
        obs["bullets"] = [{"id": 5, "tankId": bot["id"], "side": "bot", "direction": "down", "x": 102, "y": 150, "speed": 0.12}]
        self.assertNotIn("A BULLET WILL HIT THE EAGLE", render_turn(obs, 1, Memory(), Labels(), 30, 180))
        terrain = obs["terrain"]
        obs["terrain"] = [row[:24] + "...." + row[28:] if r in (46, 47) else row for r, row in enumerate(terrain)]
        text = render_turn(obs, 1, Memory(), Labels(), 30, 180)
        self.assertIn("  - A BULLET WILL HIT THE EAGLE: Enemy A's bullet at row 18.9, col 12.9, flying down, has nothing in "
                      "its way and hits the eagle in 20 frames, unless a bullet or a tank gets in its path first.\n"
                      "  - THE EAGLE'S WALL IS OPEN at the top: any enemy that lines up with the eagle from that side has "
                      "a clear shot, and one bullet ends the stage. Nearest enemy on that side: A (10.0 rows above the "
                      "eagle, in line with the eagle, facing down).", text)
        me.update(x=96, y=160)  # your tank in its path stops it
        self.assertNotIn("A BULLET WILL HIT THE EAGLE", render_turn(obs, 1, Memory(), Labels(), 30, 180))
        obs["terrain"] = terrain

        # A bullet that hits you this turn, and an enemy close by with a clear shot at you.
        me.update(x=40, y=112)
        obs["bullets"][0].update(x=80, y=118, direction="left")
        me["threats"] = [{"bulletId": 5, "ticks": 10, "canShootDown": False, "lineUp": False, "cancelledBy": None, "dodges": []}]
        bot["aim"] = {"kind": "player", "distance": 40, "bricks": 0, "brickDistance": None, "tankId": me["id"]}
        me["fireReady"], me["cooldown"], me["helmet"] = False, 100, 0
        text = render_turn(obs, 1, Memory(), Labels(), 30, 180)
        self.assertIn("  - Enemy A's bullet hits you in 10 frames if you stay put: DANGER gives the ways out.\n"
                      "  - Your gun: reloading, ready in 6 frames.", text)
        me["threats"] = []
        self.assertIn("  - Enemy A faces you with a clear shot, 5.0 cells away, and fires about half the time this close. "
                      "To stop it: fire (your gun reloads in 6 frames). Or get out of its line (DANGER).",
                      render_turn(obs, 1, Memory(), Labels(), 30, 180))
        me["helmet"] = 500  # a shield blocks both
        self.assertIn("RIGHT NOW: nothing urgent.", render_turn(obs, 1, Memory(), Labels(), 30, 180))
        self.assertIn("RIGHT NOW, at the top: the most urgent things this turn", build_rules(30))

    def test_driving_says_how_far_and_which_lines_of_fire(self):
        with BattleCityEnv() as env:
            obs, _ = env.reset(stage="1", seed=1, ticks_per_step=90, text=False)
            obs, *_ = env.step([{"move": "stop"}])
        me = my_tank(obs)
        self.assertIn("DRIVING (how far you can drive each way", render_turn(obs, 1, Memory(), Labels(), 30, 180))
        bot = next(t for t in obs["tanks"] if t["side"] == "bot")
        bot["direction"] = "left"
        me["drives"] = {"up": {"free": 24, "lines": [{"tankId": bot["id"], "enter": 9.9}]},
                        "down": {"free": 0, "lines": []},
                        "left": {"free": 67.2, "lines": []},
                        "right": {"free": 16, "lines": [{"tankId": bot["id"], "enter": 0}]}}
        text = render_turn(obs, 1, Memory(), Labels(), 30, 180)
        self.assertIn("  up    -> 3.0 cells free; DANGER after 1.2 cells: enemy A's line of fire (A faces left); stop at 1.2 "
                      "cells or less to stay out\n"
                      "  down  -> blocked right in front of you\n"
                      "  left  -> 8.4 cells free; no enemy's line of fire\n"
                      "  right -> 2.0 cells free; you are IN enemy A's line of fire now (A faces left)", text)
        self.assertNotIn("DRIVING (", render_turn(obs, 1, Memory(), Labels(), 30, 180, assist=False))
        del me["drives"]  # logs from before DRIVING
        self.assertNotIn("DRIVING (", render_turn(obs, 1, Memory(), Labels(), 30, 180))
        # A shooting spot whose drive enters another enemy's line says so.
        me["shots"] = [{"tankId": bot["id"], "drive": "up", "distance": 48, "ticks": 65, "face": "left", "x": me["x"],
                        "y": me["y"] - 48, "shot": 40, "intoLineOf": [], "crosses": [bot["id"]]}]
        self.assertIn("DANGER: on the way there you cross the line of fire of enemy A.",
                      render_turn(obs, 1, Memory(), Labels(), 30, 180))
        rules = build_rules(30)
        self.assertIn(f"Only the part of each line within {prompt.ENEMY_FIRE_RANGE_PX // prompt.CELL} cells in front of its "
                      "enemy counts", rules)
        self.assertIn("Before every drive, check DRIVING", rules)

    def test_requests_give_up_after_two_minutes(self):
        from unittest import mock

        from battle_city_bench.llm.claude import REQUEST_TIMEOUT_S, ClaudePlayer

        with mock.patch.dict(os.environ, {"ANTHROPIC_API_KEY": "fake-test-key"}):
            self.assertEqual(ClaudePlayer().client.timeout, REQUEST_TIMEOUT_S)
        self.assertEqual(REQUEST_TIMEOUT_S, 120)

    def test_right_now_looks_ahead_for_the_eagle(self):
        # The eagle's left side opened; enemy A sits level with the eagle, 5 cells to its left, facing away.
        with BattleCityEnv() as env:
            obs, _ = env.reset(stage="1", seed=1, ticks_per_step=90, text=False)
            obs, *_ = env.step([{"move": "stop"}])
        bot = next(t for t in obs["tanks"] if t["side"] == "bot")
        bot.update(x=40, y=192, direction="left", aim={"kind": "edge", "distance": 40, "bricks": 0, "brickDistance": None, "tankId": None})
        obs["tanks"] = [t for t in obs["tanks"] if t["side"] != "bot" or t is bot]
        obs["terrain"] = [row[:22] + ".." + row[24:] if 48 <= r <= 51 else row for r, row in enumerate(obs["terrain"])]
        me = my_tank(obs)
        me.update(x=160, y=112)
        text = render_turn(obs, 1, Memory(), Labels(), 30, 180)
        self.assertIn("  - THE EAGLE COULD BE SHOT BEFORE YOUR NEXT ANSWER: enemy A (level with the eagle, 7.0 cols to the left "
                      "of the eagle, facing left) only has to turn right to have a clear shot at it; its bullet would take "
                      "20 frames to arrive.", text)
        self.assertIn("THE EAGLE'S WALL IS OPEN on the left", text)
        me.update(x=64, y=192)  # your tank in between takes the shot instead
        self.assertNotIn("COULD BE SHOT", render_turn(obs, 1, Memory(), Labels(), 30, 180))
        me.update(x=160, y=112)
        obs["botsFrozen"] = True  # frozen enemies don't turn or fire
        self.assertNotIn("COULD BE SHOT", render_turn(obs, 1, Memory(), Labels(), 30, 180))
        self.assertIn("an enemy that could get a clear shot at the eagle before your next answer", build_rules(30))

    def test_right_now_eagle_exposed_agrees_with_the_terrain(self):
        # THE EAGLE IS EXPOSED is read off the engine's aim distance: it reaches the eagle itself, not a wall brick in
        # front of it. Check that against the terrain: no brick or steel in the enemy's 3-px bullet path to the eagle.
        checked = 0
        with BattleCityEnv() as env:
            for seed in range(1, 13):
                obs, _ = env.reset(stage=str(1 + seed % 5), seed=seed, ticks_per_step=6, max_ticks=180 * 60, text=False)
                for _ in range(1200):
                    e = obs["eagle"]
                    for bot in (t for t in obs["tanks"] if t["side"] == "bot"):
                        aim = bot["aim"]
                        gap = prompt._eagle_gap(e, bot) if e and not e["broken"] else None
                        if aim["kind"] != "eagle" or aim["bricks"] > 0 or gap is None:
                            continue
                        vertical = bot["direction"] in ("up", "down")
                        lane = bot["x" if vertical else "y"] + prompt.BULLET_OFFSET_PX
                        front = {"down": bot["y"] + 16, "up": e["y"] + 16, "right": bot["x"] + 16, "left": e["x"] + 16}[bot["direction"]]
                        box = ((lane, front, lane + prompt.BULLET_WIDTH_PX, front + gap) if vertical
                               else (front, lane, front + gap, lane + prompt.BULLET_WIDTH_PX))
                        clear = not any(ch in prompt.SOLID for ch in prompt._cells(obs["terrain"], *box))
                        self.assertEqual(aim["distance"] >= gap - 1, clear, (seed, obs["tick"], bot, aim))
                        checked += 1
                    obs, _, terminated, truncated, _ = env.step([{"move": "stop"}])
                    if terminated or truncated:
                        break
        self.assertGreaterEqual(checked, 20)

    def test_look_ahead_in_both_modes_with_their_own_time_window(self):
        with BattleCityEnv() as env:
            obs, _ = env.reset(stage="1", seed=1, ticks_per_step=30, text=False)
        # Turn mode (v1.3a): the answer plays at once, for the turn's 30 frames, at the tank's own spot.
        turn = render_turn(obs, 1, Memory(), Labels(), 30, 180, turn_lookahead=True)
        self.assertIn("COULD LINE UP WITH YOU SOON (if you stay where you are: your answer plays for the next 30 frames", turn)
        self.assertNotIn("keeps driving", turn)
        self.assertIn("COULD LINE UP WITH YOU SOON (part of DANGER): enemies that could get a clear shot at you by one "
                      "straight move during the 30 frames your answer plays, if you stay where you are, and whose shot would "
                      "hit you before your next answer.", build_rules(30, turn_lookahead=True))
        realtime = render_turn(obs, 1, Memory(), Labels(), 90, 180, lookahead=True, driving=("up", 90))
        self.assertIn("COULD LINE UP WITH YOU SOON (your answer takes effect in about 90 frames and lasts until the next one, about 180 frames", realtime)
        self.assertIn("Your tank keeps driving up: by then it will be at about row 15.6, col 8.0", realtime)  # 90 x 0.75 px
        self.assertIn("COULD LINE UP WITH YOU SOON", build_rules(90, realtime=True))
        # Off by default: prompt v1.2.
        self.assertNotIn("COULD LINE UP WITH YOU SOON", render_turn(obs, 1, Memory(), Labels(), 30, 180))
        self.assertNotIn("COULD LINE UP WITH YOU SOON", build_rules(30))

    def test_turn_look_ahead_names_enemies_that_can_line_up_within_the_turn(self):
        seen = 0
        with BattleCityEnv() as env:
            for seed in (1, 2, 3):
                obs, _ = env.reset(stage="2", seed=seed, ticks_per_step=30, text=False)
                for _ in range(120):
                    me = my_tank(obs)
                    if me is not None:
                        text = render_turn(obs, 1, Memory(), Labels(), 30, 180, turn_lookahead=True)
                        block = text.split("COULD LINE UP WITH YOU SOON", 1)[1].split("ENEMIES ON THE FIELD")[0]
                        for r in prompt.could_shoot(obs, (me["x"], me["y"]), 30):
                            if r.drives is not None and r.align_ticks + r.shot_ticks > 30:
                                # It would hit only after the next answer: DANGER covers it then.
                                self.assertNotIn(f"in about {r.align_ticks} frame{'s' if r.align_ticks != 1 else ''} by driving "
                                                 f"{r.drives}, then fire {r.shoots} at you (its bullet takes {r.shot_ticks}", block)
                            elif r.drives is not None:
                                self.assertIn(f"by driving {r.drives}", block)
                                self.assertIn("which wins only if you end up exactly lined up with it", block)
                                self.assertNotIn("to shoot it first, or don't be there", block)
                                seen += 1
                                break
                    obs, _, terminated, truncated, _ = env.step({"move": "stop", "fire": True})
                    if terminated or truncated:
                        break
        self.assertGreater(seen, 3)

    def test_look_ahead_clear_shots_agree_with_the_engine_aim(self):
        # When an enemy is already lined up and facing a player, our clear-shot check must say what the
        # engine's own line-of-fire scan (the observation's `aim`) says.
        import random

        checked = 0
        with BattleCityEnv() as env:
            for seed in range(1, 9):
                stage, rng = str(1 + seed % 5), random.Random(seed)
                obs, _ = env.reset(stage=stage, seed=seed, ticks_per_step=6, text=False)
                for _ in range(300):
                    me = my_tank(obs)
                    for bot in (t for t in obs["tanks"] if t["side"] == "bot") if me else ():
                        vertical = bot["direction"] in ("up", "down")
                        across = "x" if vertical else "y"
                        if abs(bot[across] - me[across]) > prompt.ENEMY_AIM_OFFSET_PX:
                            continue
                        r = prompt._line_up(obs, bot, (me["x"], me["y"]), vertical)
                        ours = r is not None and r.drives is None and r.shoots == bot["direction"]
                        aim = bot["aim"]
                        engine = aim["kind"] == "player" and aim["tankId"] == me["id"] and aim["bricks"] == 0
                        self.assertEqual(ours, engine, (stage, seed, obs["tick"], bot, me["x"], me["y"]))
                        checked += 1
                    move = rng.choice(["up", "left", "right", "stop", "down"])
                    obs, _, terminated, truncated, _ = env.step({"move": move, "fire": rng.random() < 0.3})
                    if terminated or truncated:
                        break
        self.assertGreater(checked, 20)


class EpisodeTest(unittest.TestCase):
    def test_idle_episode_logs_every_turn(self):
        with tempfile.TemporaryDirectory() as tmp:
            log = Path(tmp) / "run.jsonl"
            summary = run_episode(IdlePlayer(), stage="1", seed=1, log_path=log, max_turns=30, progress_every=0)
            records = [json.loads(line) for line in log.read_text().splitlines()]
        self.assertEqual(summary["result"], "turn_limit")
        self.assertEqual(summary["turns"], 30)
        self.assertEqual([r["type"] for r in records], ["config"] + ["turn"] * 30 + ["summary"])
        self.assertIn("HOW TURNS WORK", records[0]["system"])
        self.assertIn("YOU (P1)", records[1]["prompt"])

    def test_repeated_unusable_replies_end_the_episode(self):
        player = ClaudePlayer(client=FakeClient(fake_response("garbage")))
        summary = run_episode(player, stage="1", seed=1, progress_every=0)
        self.assertEqual((summary["result"], summary["invalid_replies"]), ("invalid", 5))

    def test_api_failure_ends_the_episode_as_error(self):
        class Broken:
            model = "broken"

            def decide(self, system, user):
                raise ConnectionError("network down")

        summary = run_episode(Broken(), stage="1", seed=1, progress_every=0)
        self.assertEqual(summary["result"], "error")
        self.assertIn("network down", summary["api_error"])

    def test_memory_tells_the_model_what_happened(self):
        client = FakeClient(fake_response(json.dumps({"plan": "Go left.", "move": "left", "fire": False})))
        with tempfile.TemporaryDirectory() as tmp:
            log = Path(tmp) / "run.jsonl"
            run_episode(ClaudePlayer(client=client), stage="1", seed=1, log_path=log, max_turns=12, progress_every=0)
        prompt = client.calls[-1][1]["messages"][0]["content"]
        self.assertIn("YOUR PLAN FROM LAST TURN: Go left.", prompt)
        self.assertIn("turn 7: left -> moved 1.1 cells left", prompt)
        self.assertIn("turn 11: left -> blocked by the map edge, did not move left", prompt)  # the map edge at col 0
        self.assertNotIn("turn 6:", prompt)  # only the last 5 turns are kept


class FactsTest(unittest.TestCase):
    """The DANGER advice against the engine: replay games and try what the prompt says."""

    def test_shoot_it_down_advice_saves_the_tank(self):
        import random

        advised = survived = 0
        with BattleCityEnv() as env, BattleCityEnv() as probe:
            for seed in range(1, 25):
                stage, rng, actions = str(1 + seed % 5), random.Random(seed), []
                obs, _ = env.reset(stage=stage, seed=seed, ticks_per_step=12, text=False)
                for _ in range(400):
                    me = my_tank(obs)
                    if me is not None and me["helmet"] <= 0:
                        bullets = {b["id"]: b for b in obs["bullets"]}
                        for threat in me["threats"]:
                            if threat["ticks"] <= 12 and threat["canShootDown"]:
                                probe.reset(stage=stage, seed=seed, ticks_per_step=12, text=False)
                                for a in actions:
                                    probe.step(a)
                                face = OPPOSITE[bullets[threat["bulletId"]]["direction"]]
                                *_, info = probe.step({"move": "stop", "face": face, "fire": True})
                                advised += 1
                                survived += info["events"][0]["deaths"] == 0
                            break
                    move = rng.choice(["up", "up", "left", "right", "stop", "face_up", "face_left", "face_right", "down"])
                    facing = move[5:] if move.startswith("face_") else (move if move in ("up", "down", "left", "right") else (me or {}).get("direction", "up"))
                    fire = me is not None and me["sight"][facing]["kind"] != "eagle" and rng.random() < 0.6
                    action = to_env_action(move, fire)
                    actions.append(action)
                    obs, _, terminated, truncated, _ = env.step(action)
                    if terminated or truncated:
                        break
        self.assertGreaterEqual(advised, 3)
        self.assertGreaterEqual(survived / advised, 0.9)

    def test_listed_dodges_get_out_of_the_way(self):
        import random

        listed = survived = 0
        with BattleCityEnv() as env, BattleCityEnv() as probe:
            for seed in range(1, 13):
                stage, rng, actions = str(1 + seed % 5), random.Random(seed), []
                obs, _ = env.reset(stage=stage, seed=seed, ticks_per_step=12, text=False)
                for _ in range(300):
                    me = my_tank(obs)
                    if me is not None and me["helmet"] <= 0 and me["threats"]:
                        threat = me["threats"][0]
                        for dodge in threat["dodges"]:
                            # The prompt offers a dodge as a way out only when it is clear and fast enough.
                            if dodge["clear"] and dodge["ticks"] < threat["ticks"] and dodge["ticks"] <= 12:
                                probe.reset(stage=stage, seed=seed, ticks_per_step=12, text=False)
                                for a in actions:
                                    probe.step(a)
                                *_, info = probe.step({"move": dodge["direction"]})
                                listed += 1
                                survived += info["events"][0]["deaths"] == 0
                    move = rng.choice(["up", "up", "left", "right", "stop", "face_up", "face_left", "face_right", "down"])
                    facing = move[5:] if move.startswith("face_") else (move if move in ("up", "down", "left", "right") else (me or {}).get("direction", "up"))
                    fire = me is not None and me["sight"][facing]["kind"] != "eagle" and rng.random() < 0.6
                    action = to_env_action(move, fire)
                    actions.append(action)
                    obs, _, terminated, truncated, _ = env.step(action)
                    if terminated or truncated:
                        break
        self.assertGreaterEqual(listed, 10)
        self.assertEqual(survived, listed)


if __name__ == "__main__":
    unittest.main()


class PromptV13Test(unittest.TestCase):
    """Prompt v1.3 (on trial): TOO CLOSE, ice slides, the eagle's guard posts and the own-goal warning; off is v1.2."""

    MARKERS = ("TOO CLOSE", "DON'T FIRE", "Guard post", "You are on ice", "cells of enemy", "On ice", "COULD LINE UP")

    def test_rules_change_only_with_the_switch(self):
        v12, v13 = build_rules(30), build_rules(30, turn_lookahead=True, v13=True)
        self.assertIn("- ice: your tank keeps sliding about 2 cells after you press a direction on it.", v12)
        self.assertNotIn("Keep your distance", v12)
        self.assertIn("Keep your distance: don't end a drive within 2 cells of an enemy", v13)
        self.assertIn("a bullet it fires reaches you within about 8 frames", v13)  # 2 cells at the slowest enemy bullet
        self.assertIn("A drive on ice goes about 1 cell further than the \"cells\" you give, and at least about 2 cells", v13)
        self.assertIn("happens only after more than 1 cell of driving", v13)
        self.assertIn("RIGHT NOW gives the guard post on that side", v13)
        self.assertIn("a direction in which your bullet would hit your own eagle (or its wall, the way you face)", v13)

    def test_off_renders_none_of_it(self):
        with BattleCityEnv() as env:
            obs, _ = env.reset(stage="17", seed=6, ticks_per_step=30, text=False)
            for _ in range(30):
                text = render_turn(obs, 1, Memory(), Labels(), 30, 180)
                for marker in self.MARKERS:
                    self.assertNotIn(marker, text)
                obs, *_ = env.step({"move": "left", "fire": False})

    def test_own_goal_tells_the_eagle_from_its_wall(self):
        with BattleCityEnv() as env:
            obs, _ = env.reset(stage="1", seed=1, ticks_per_step=30, text=False)
            obs, *_ = env.step({"move": "stop"})
            obs, *_ = env.step({"move": "stop"})
            me = my_tank(obs)
            self.assertEqual((me["x"], me["y"], me["sight"]["right"]["kind"]), (64, 192, "eagle"))
            text = render_turn(obs, 1, Memory(), Labels(), 30, 180, v13=True)
            # Only the way it faces, for the wall: LINES OF FIRE covers the other directions.
            self.assertNotIn("DON'T FIRE", text)
            obs, *_ = env.step(to_env_action("face_right", False))
            text = render_turn(obs, 1, Memory(), Labels(), 30, 180, v13=True)
            self.assertIn("DON'T FIRE RIGHT (you face this way now): your bullet would hit your own eagle's wall, 1.0 cells "
                          "away, and break it open.", text)
            # Shoot the wall away (two layers), and the next bullet would hit the eagle itself.
            for _ in range(8):
                obs, *_ = env.step(to_env_action("face_right", True))
                if "end the stage" in render_turn(obs, 1, Memory(), Labels(), 30, 180, v13=True):
                    break
            text = render_turn(obs, 1, Memory(), Labels(), 30, 180, v13=True)
            self.assertIn("DON'T FIRE RIGHT (you face this way now): your bullet would hit your own eagle, 2.0 cells away, "
                          "and end the stage.", text)
            # The left side is open now: the guard post is in the wall's place, 2 cells to the right.
            self.assertIn("THE EAGLE'S WALL IS OPEN on the left", text)
            self.assertIn("Guard post on the left: row 24.0, col 10.0, facing left; to get there drive right 2.0 cells, then "
                          "face left", text)

    def test_too_close_is_the_gap_between_the_tanks(self):
        seen = 0
        with BattleCityEnv() as env:
            for stage in ("1", "2", "15"):
                obs, _ = env.reset(stage=stage, seed=6, ticks_per_step=30, text=False)
                for _ in range(160):
                    me = my_tank(obs)
                    if me is not None and not obs["botsFrozen"] and me["helmet"] <= 0:
                        text = render_turn(obs, 1, Memory(), Labels(), 30, 180, v13=True)
                        labels = Labels()
                        for t in sorted(obs["tanks"], key=lambda t: t["id"]):
                            labels.of(t)
                        for t in obs["tanks"]:
                            if t["side"] != "bot":
                                continue
                            gap = max(abs(t["x"] - me["x"]) - 16, abs(t["y"] - me["y"]) - 16, 0)
                            listed = f"TOO CLOSE: enemy {labels.of(t)} (" in text
                            facing_me = f"Enemy {labels.of(t)} faces you with a clear shot" in text
                            self.assertEqual(listed, gap <= 16 and not facing_me, (stage, gap))
                            if listed:
                                self.assertIn(f"is {gap / 8:.1f} cells from you", text)
                                seen += 1
                    obs, _, term, trunc, _ = env.step({"move": ["up", "left", "right", "down"][len(obs["bullets"]) % 4], "fire": True})
                    if term or trunc:
                        break
        self.assertGreater(seen, 0)

    def test_stop_distances_on_ice_count_the_slide(self):
        self.assertEqual(prompt._stop_before(30, False), 3.7)
        self.assertEqual(prompt._stop_before(30, True), 2.6)  # 30 - 7.75 - 1 px of margin
        self.assertIsNone(prompt._stop_before(16, True))  # a drive on ice goes at least 2 cells
        with BattleCityEnv() as env:
            obs, _ = env.reset(stage="17", seed=6, ticks_per_step=30, text=False)
            for move in ["stop"] * 4 + ["up"] * 12:  # drive up from the start onto the ice
                obs, *_ = env.step({"move": move})
                me = my_tank(obs)
                if me is not None and any(me["drives"][d]["ice"] for d in DIRECTIONS):
                    break
            self.assertTrue(any(me["drives"][d]["ice"] for d in DIRECTIONS))
            text = render_turn(obs, 1, Memory(), Labels(), 30, 180, v13=True)
            self.assertIn("You are on ice: a drive goes about 1 cell further than the \"cells\" you give", text)

    def test_v13b_leaves_out_the_eagle_hints_only(self):
        rules = build_rules(30, turn_lookahead=True, v13=True, eagle_hints=False)
        self.assertNotIn("guard post", rules)
        self.assertNotIn("hit your own eagle (or its wall", rules)
        self.assertIn("Keep your distance", rules)
        self.assertIn("A drive on ice goes about 1 cell further", rules)
        self.assertIn("an enemy within 2 cells of you, and whether your gun can fire", rules)
        with BattleCityEnv() as env:
            obs, _ = env.reset(stage="1", seed=1, ticks_per_step=30, text=False)
            for _ in range(2):
                obs, *_ = env.step({"move": "stop"})
            for _ in range(8):  # shoot the eagle's left wall open, and stop before the eagle is hit
                obs, *_ = env.step(to_env_action("face_right", True))
                if "THE EAGLE'S WALL IS OPEN on the left" in render_turn(obs, 1, Memory(), Labels(), 30, 180):
                    break
            full = render_turn(obs, 1, Memory(), Labels(), 30, 180, v13=True)
            lean = render_turn(obs, 1, Memory(), Labels(), 30, 180, v13=True, eagle_hints=False)
            self.assertIn("Guard post", full)
            self.assertIn("DON'T FIRE", full)
            self.assertNotIn("Guard post", lean)
            self.assertNotIn("DON'T FIRE", lean)
            self.assertIn("THE EAGLE'S WALL IS OPEN on the left", lean)  # as in v1.2



class PromptNoHintsTest(unittest.TestCase):
    """Prompt 1.2-nohints (the hint study, 2026-11-04): v1.2 without the engine-computed hints, in the turns and the rules;
    everything else v1.2's word for word."""

    SECTIONS = ("RIGHT NOW", "LINES OF FIRE", "DRIVING", "WHERE TO SHOOT FROM", "DANGER", "computed by the game engine")

    def test_rules_differ_from_v12_only_by_the_listed_edits(self):
        v12, bare = build_rules(30), prompt.build_rules_without_hints(30)
        for section in self.SECTIONS:
            self.assertIn(section, v12)
            self.assertNotIn(section, bare)
        # Rebuild the no-hints text from v1.2 by hand: drop the five lines, apply the edits; nothing else may differ.
        lines = [line for line in v12.split("\n") if not line.startswith(prompt.NOHINTS_DROPPED_LINES)]
        expected = "\n".join(lines)
        for old, new in prompt.NOHINTS_EDITS:
            expected = expected.replace(old, new)
        self.assertEqual(bare, expected)
        self.assertEqual(len(v12.split("\n")) - len(bare.split("\n")), 5)
        # The rules facts themselves are untouched.
        for fact in ("- water: stops tanks; bullets fly over it.", "An armor tank takes 4 hits", "Each turn says what lies under it.",
                     "- POWER-UPS: each one's middle and what lies under it."):
            self.assertIn(fact, bare)

    def test_turns_keep_everything_but_the_hints(self):
        with BattleCityEnv() as env:
            obs, _ = env.reset(stage="17", seed=6, ticks_per_step=30, text=False)
            for _ in range(40):
                full = render_turn(obs, 1, Memory(), Labels(), 30, 180, True)
                bare = render_turn(obs, 1, Memory(), Labels(), 30, 180, False)
                for section in self.SECTIONS:
                    self.assertNotIn(section, bare)
                # Every line of the bare turn is a line of v1.2's turn, in the same order (power-up lines lose their routes).
                rest = iter(full.split("\n"))
                for line in bare.split("\n"):
                    self.assertTrue(any(f == line or (line.startswith("  ") and f.startswith(line)) for f in rest), line)
                obs, *_ = env.step({"move": "up", "fire": True})

    def test_a_game_runs_and_logs_the_version(self):
        with tempfile.TemporaryDirectory() as tmp:
            log = Path(tmp) / "nohints.jsonl"
            summary = run_episode(IdlePlayer(), stage="1", seed=6, decision_ticks=30, max_seconds=6, log_path=log,
                                  nohints=True, progress_every=0)
            records = [json.loads(line) for line in log.read_text().splitlines()]
        self.assertEqual((records[0]["prompt_version"], records[0]["assist"]), ("1.2-nohints", False))
        self.assertEqual(records[0]["system"], prompt.build_rules_without_hints(30))
        self.assertNotIn("RIGHT NOW", records[1]["prompt"])
        self.assertEqual(summary["result"], "timeout")
        with self.assertRaises(ValueError):  # one player, no v1.3 additions
            run_episode(IdlePlayer(), stage="1", seed=6, max_seconds=1, nohints=True, v13=True)
