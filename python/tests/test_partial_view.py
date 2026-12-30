"""The partial view's Python side (prompts 1.2-pv and 1.2-pv-talk; research_notes/partial_view_plan_2026-12-07.md, section
4, Python tests 2, 13-18 and 24-27; the engine's tests are in env/test/partialview.test.ts). Free: no model is called.

    python -m unittest python/tests/test_partial_view.py
"""

import contextlib
import io
import json
import math
import random
import re
import sys
import tempfile
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from battle_city_bench.env import BattleCityEnv  # noqa: E402
from battle_city_bench.llm import config as run_config  # noqa: E402
from battle_city_bench.llm import prompt, sweep  # noqa: E402
from battle_city_bench.llm.claude import Decision  # noqa: E402
from battle_city_bench.llm.prompt import (CELL, FULL_VIEW_CELLS, MAP_CELLS, PV_PROMPT_VERSION, PV_TALK_PROMPT_VERSION,  # noqa: E402
                                          TANK_PX, VIEW_CELLS_CANDIDATES, Labels, Memory, build_rules, build_rules_pv,
                                          build_rules_talk, pv_edits, render_turn, to_env_action)
from battle_city_bench.llm.replay import _reset, verify_log  # noqa: E402
from battle_city_bench.llm.run import IdlePlayer, TalkingIdlePlayer, run_episode  # noqa: E402

FIXTURES = Path(__file__).resolve().parent / "fixtures" / "logs"
TICKS = 30
SIZES = (*VIEW_CELLS_CANDIDATES, FULL_VIEW_CELLS)
# Fixtures whose logged prompts the code reproduced word for word before the partial view was built (re-rendered with the
# code at HEAD, 7 Dec 2026, about 9:33 pm ET). Not in the list: v4_turn_two_models (no prompts logged, and its rules and
# outcomes predate later wording) and v4_turn_v13 (its prompts predate a later v1.3 hint).
REPRODUCED_BEFORE = ("v4_turn_talk.jsonl", "v4_turn_then_face.jsonl", "v4_turn_lookahead.jsonl", "v4_turn_ammo.jsonl",
                     "v4_turn_ammo2.jsonl", "v4_turn_still.jsonl")
PV_FIXTURES = ("v4_turn_partial_view_talk.jsonl", "v4_turn_partial_view.jsonl", "v4_turn_partial_view_r6.jsonl")
ENEMY_LINE = re.compile(r"^  ([A-Z]+): \w+, \d+ hp, row ([0-9.]+), col ([0-9.]+), facing (up|down|left|right)")


def records_of(path):
    return [json.loads(line) for line in Path(path).read_text().splitlines() if line.strip()]


def rerender(path):
    """Replay a turn-mode log and render every turn's text again with the current code, as run_episode does (memory,
    deaths and TEAM TALK rebuilt from the log; the outcomes recomputed). Returns the turns whose logged prompt or outcome
    differs, and how many prompts were compared."""
    records = records_of(path)
    config = records[0]
    turns = [r for r in records if r["type"] == "turn"]
    version = config.get("prompt_version", "1.2")
    v13, talk, view = version in ("1.3", "1.3b"), config.get("talk") is True, config.get("view_window") is not None
    look = bool(config.get("turn_lookahead")) or v13
    seats = 2 if "p2" in turns[0] else 1
    ticks, max_seconds = config["decision_ticks"], config["max_seconds"]
    problems, compared = [], 0
    with BattleCityEnv() as env:
        obs = _reset(env, config, ticks)
        labels, memories, deaths, said = Labels(), [Memory() for _ in range(seats)], [0] * seats, []
        for record in turns:
            parts = [record] + ([record["p2"]] if seats == 2 else [])
            for slot, part in enumerate(parts):
                text = render_turn(obs["views"][slot] if view else obs, record["turn"], memories[slot], labels, ticks,
                                   max_seconds, config.get("assist", True), slot=slot, deaths=deaths[slot],
                                   turn_lookahead=look, v13=v13, eagle_hints=version != "1.3b",
                                   still_warning=version != "1.2-still2")
                if talk:
                    text = prompt.add_talk(text, prompt.talk_block(said, slot))
                if "prompt" in part:
                    compared += 1
                    if part["prompt"] != text:
                        problems.append((record["turn"], slot, "prompt"))
            after, _, _, _, info = env.step(record.get("actions") or [record["action"]])
            for slot, part in enumerate(parts):
                d = part["decision"]
                move, fire = d["move"] or "stop", bool(d["fire"])
                before_seen, after_seen = (obs["views"][slot], after["views"][slot]) if view else (obs, after)
                outcome = prompt.describe_outcome(before_seen, after_seen, move, fire, info, slot=slot, cells=d.get("cells"),
                                                  then_face=d.get("then_face"))
                if d.get("error"):
                    outcome = f"YOUR REPLY WAS UNUSABLE ({d['error']}), so you stood still; {outcome}"
                if outcome != part["outcome"]:
                    problems.append((record["turn"], slot, "outcome"))
                memories[slot].record(record["turn"], move, fire, d["plan"] or memories[slot].plan, outcome, d.get("cells"),
                                      d.get("then_face"))
                deaths[slot] += info["events"][slot]["deaths"]
                if talk and part.get("message"):
                    said.append((record["turn"], slot, part["message"]))
            obs = after
    return problems, compared


def share_message(user):
    """Section 5's share sender: every enemy in the text's ENEMIES IN YOUR VIEW list, or "" when it sees none."""
    lines = user.split("\n")
    seen = []
    for line in lines[lines.index("ENEMIES IN YOUR VIEW:") + 1:]:
        if not line.strip():
            break
        if m := ENEMY_LINE.match(line):
            seen.append(f"{m.group(1)} row {m.group(2)} col {m.group(3)} {m.group(4)}")
    return "seen: " + "; ".join(seen) if seen else ""


class Script:
    """A stand-in script player for the partial view: faces up and fires, and with talk sends section 5's share message
    (every enemy in its own ENEMIES IN YOUR VIEW list). No model."""

    provider = "none"
    model = "test-share"

    def __init__(self, scripted=True):
        self.scripted = scripted
        self.schema = {}

    def decide(self, system, user):
        message = share_message(user)
        raw = json.dumps({"plan": "Turret.", "move": "face_up", "fire": True, "cells": None, "then_face": None,
                          "message": message})
        return Decision("face_up", True, "Turret.", raw=raw)


def overlaps(box, w):
    """A 16 x 16 px box at (x, y) overlaps the window by more than a touch (the rule the rules text states)."""
    return box["x"] < w["x1"] and box["x"] + TANK_PX > w["x0"] and box["y"] < w["y1"] and box["y"] + TANK_PX > w["y0"]


def middle_inside(bullet, w):
    cx, cy = bullet["x"] + 1.5, bullet["y"] + 1.5  # a bullet is 3 px
    return w["x0"] < cx < w["x1"] and w["y0"] < cy < w["y1"]


def stated_window(obs, slot, cells):
    """The window the text states: `cells` cells beyond the tank (its start position while it is destroyed) on each side."""
    at = prompt.my_tank(obs, slot) or prompt.SPAWNS[slot]
    reach = cells * CELL
    return {"x0": at["x"] - reach, "y0": at["y"] - reach, "x1": at["x"] + TANK_PX + reach, "y1": at["y"] + TANK_PX + reach}


def oracle(obs, slot, cells, owners):
    """What player `slot` should see, worked out here from the global observation with the stated rule. `owners` maps
    every player tank id seen so far in the game to its slot: a tank's own bullets are those of any tank of its slot,
    also one already destroyed."""
    w = stated_window(obs, slot, cells)
    return w, {
        "tanks": [t["id"] for t in obs["tanks"] if t["side"] == "player" or overlaps(t, w)],
        "bullets": [b["id"] for b in obs["bullets"] if owners.get(b["tankId"]) == slot or middle_inside(b, w)],
        "powerUps": [(p["x"], p["y"]) for p in obs["powerUps"] if overlaps(p, w)],
        "spawning": [(s["x"], s["y"], s["side"]) for s in obs["spawning"] if s["side"] == "player" or overlaps(s, w)],
    }


def listed(view):
    return {"tanks": [t["id"] for t in view["tanks"]], "bullets": [b["id"] for b in view["bullets"]],
            "powerUps": [(p["x"], p["y"]) for p in view["powerUps"]],
            "spawning": [(s["x"], s["y"], s["side"]) for s in view["spawning"]]}


def random_order(rng):
    """A seeded random order: (move, fire)."""
    return rng.choice(["up", "down", "left", "right", "stop", "face_up", "face_down", "face_left", "face_right"]), rng.random() < 0.5


def random_action(rng):
    return to_env_action(*random_order(rng))


GUN_FIELDS = ("cooldown", "fireReady")


class SwitchOffTest(unittest.TestCase):
    """Tests 2 and 4 on the Python side: with the switch off, nothing changes."""

    def test_2_old_turn_texts_render_word_for_word(self):
        for name in REPRODUCED_BEFORE:
            with self.subTest(name):
                problems, compared = rerender(FIXTURES / name)
                self.assertGreater(compared, 0)
                self.assertEqual(problems, [])

    def test_2_the_rerender_check_catches_a_changed_word(self):
        records = records_of(FIXTURES / "v4_turn_talk.jsonl")
        turn = next(r for r in records if r["type"] == "turn" and r["turn"] == 3)
        turn["p2"]["prompt"] = turn["p2"]["prompt"].replace("ENEMIES ON THE FIELD:", "ENEMIES IN YOUR VIEW:")
        with tempfile.TemporaryDirectory() as folder:
            changed = Path(folder) / "changed.jsonl"
            changed.write_text("\n".join(json.dumps(r) for r in records) + "\n")
            self.assertEqual(rerender(changed)[0], [(3, 1, "prompt")])

    def test_4_no_partial_view_fields_with_the_switch_off(self):
        with BattleCityEnv() as env:
            obs, _ = env.reset(stage="1", seed=0, players=["agent", "agent"], ticks_per_step=TICKS, text=False)
            obs, _, _, _, info = env.step([{"move": "up", "fire": True}] * 2)
        for key in ("view", "views", "viewWindow"):
            self.assertNotIn(key, obs)
        self.assertNotIn("killed", info)
        self.assertTrue(all("sight" in t for t in obs["tanks"] if t["side"] == "player"))

    def test_v12_text_never_says_view(self):
        with BattleCityEnv() as env:
            obs, _ = env.reset(stage="1", seed=0, players=["agent", "agent"], ticks_per_step=TICKS, text=False)
        text = render_turn(obs, 1, Memory(), Labels(), TICKS, 180, slot=0)
        self.assertNotIn("YOUR VIEW", text)
        self.assertNotIn("in your view", text)


class RulesTextTest(unittest.TestCase):
    """Test 14: the rules differ from v1.2's team rules (or 1.2-talk's) only by the listed edits, each applied once."""

    def test_only_the_listed_edits_differ(self):
        for talk in (False, True):
            for slot in (0, 1):
                base = build_rules_talk(TICKS, slot) if talk else build_rules(TICKS, two_players=True, slot=slot)
                for cells in SIZES:
                    with self.subTest(talk=talk, slot=slot, cells=cells):
                        text = build_rules_pv(TICKS, slot, cells, talk)
                        edits = pv_edits(cells, talk)
                        self.assertEqual(len(edits), 9 if cells == FULL_VIEW_CELLS else 10)
                        back = text
                        for old, new in reversed(edits):
                            self.assertEqual(base.count(old), 1, old)
                            self.assertEqual(back.count(new), 1, new)
                            back = back.replace(new, old)
                        self.assertEqual(back, base)

    def test_what_each_view_says(self):
        six = build_rules_pv(TICKS, 0, 6, talk=True)
        self.assertIn("everything within 6 cells of your tank on each side, a square 14 cells wide", six)
        self.assertIn("TEAM TALK can tell you about things outside your view.", six)
        self.assertNotIn("TEAM TALK can tell you", build_rules_pv(TICKS, 0, 6))
        for cells in VIEW_CELLS_CANDIDATES:
            text = build_rules_pv(TICKS, 1, cells)
            self.assertIn(f"everything within {cells} cells of your tank on each side, a square {2 * cells + 2} cells wide",
                          text)
            self.assertIn("Everything below covers only what is in your view", text)
        full = build_rules_pv(TICKS, 0, FULL_VIEW_CELLS, talk=True)
        self.assertIn("- Your view is the whole map: you see every enemy tank, every bullet and every power-up", full)
        self.assertNotIn("Everything below covers only", full)
        self.assertNotIn("cells of your tank on each side", full)
        for text in (six, full):
            self.assertNotIn("you are always told where every tank is", text)
            self.assertIn("in the order they enter the field, whether you see them or not", text)

    def test_only_the_stated_sizes(self):
        for bad in (0, 3, 5, 7, 12, 25, 27, 6.0, True, "6", None):
            with self.subTest(bad=bad), self.assertRaises(ValueError):
                build_rules_pv(TICKS, 0, bad)

    def test_the_draft_versions_cannot_be_chosen(self):
        # Test 24: neither the launcher (config) nor the sweep can pick them.
        for version in (PV_PROMPT_VERSION, PV_TALK_PROMPT_VERSION):
            self.assertNotIn(version, run_config.PROMPT_VERSIONS)
            with self.subTest(version), self.assertRaises(ValueError):
                run_config.load_settings(None, {"prompt_version": version})
            with self.subTest(version), self.assertRaises(SystemExit), contextlib.redirect_stderr(io.StringIO()):
                sweep.main(["--label", "pv", "--prompt-version", version, "--stages", "1", "--seeds", "1"])


class GuardsTest(unittest.TestCase):
    """Tests 17, 24 and 25: who may play, with which window, and no silent fallback to the full board."""

    def play(self, p1=None, p2="script", **options):
        options = {"stage": "1", "seed": 0, "decision_ticks": TICKS, "max_turns": 1, "progress_every": 0, "view_window": 6,
                   **options}
        return run_episode(p1 or Script(), p2=Script() if p2 == "script" else p2, **options)

    def test_refused_unless_two_scripts_in_the_team_game_with_no_other_change(self):
        cases = {
            "one player": dict(p2=None), "autopilot": dict(p2=None, teammate="autopilot"),
            "a model as P1": dict(p1=Script(scripted=False)), "a model as P2": dict(p2=Script(scripted=False)),
            "an idle model": dict(p1=IdlePlayer(), p2=IdlePlayer()),
            "talking models": dict(p1=TalkingIdlePlayer("P1"), p2=TalkingIdlePlayer("P2"), talk=True),
            "versus": dict(versus=True), "v1.3": dict(v13=True), "look-ahead": dict(turn_lookahead=True),
            "no hints": dict(nohints=True), "assist off": dict(assist=False), "bullets": dict(ammo=30),
            "standing still": dict(still_limit=180), "power-ups hurt": dict(powerups_hurt=True),
            "armor pair": dict(armor_pair=60), "open wall": dict(eagle_open=["top"]),
            "joint": dict(p2=None, joint=True),
        }
        # Each is refused by the partial view's own guards (not by a guard of another rule that happens to come later):
        # models by the scripts-only guard, everything else by "no other change".
        models = ("a model as P1", "a model as P2", "an idle model", "talking models")
        for name, options in cases.items():
            message = "only two scripted players" if name in models else "the partial view .* no other change"
            with self.subTest(name), self.assertRaisesRegex(ValueError, message):
                self.play(**options)

    def test_only_the_stated_window_sizes(self):
        for bad in (0, 3, 5, 7, 27, 6.0, True, "6"):
            with self.subTest(bad=bad), self.assertRaises(ValueError):
                self.play(view_window=bad)
        for cells in SIZES:
            with self.subTest(cells=cells):
                self.assertEqual(self.play(view_window=cells)["view_window"], cells)

    def test_25_the_global_observation_of_a_partial_view_game_is_refused(self):
        with BattleCityEnv() as env:
            obs, _ = env.reset(stage="1", seed=0, players=["agent", "agent"], ticks_per_step=TICKS, text=False, view_window=6)
        self.assertEqual(obs["viewWindow"], 6)
        self.assertNotIn("view", obs)
        with self.assertRaisesRegex(ValueError, "global observation"):
            render_turn(obs, 1, Memory(), Labels(), TICKS, 180, slot=0)
        render_turn(obs["views"][0], 1, Memory(), Labels(), TICKS, 180, slot=0)  # the player's own view is fine

    def test_a_view_the_text_cannot_state_is_refused(self):
        with BattleCityEnv() as env:
            obs, _ = env.reset(stage="1", seed=0, players=["agent", "agent"], ticks_per_step=TICKS, text=False, view_window=6)
        view = obs["views"][0]
        with self.assertRaises(ValueError):  # a size outside the constants
            render_turn({**view, "view": {**view["view"], "cells": 5}}, 1, Memory(), Labels(), TICKS, 180, slot=0)
        with self.assertRaises(ValueError):  # a window that is not the stated one around the tank
            shifted = {**view["view"]["window"], "x1": view["view"]["window"]["x1"] + 8}
            render_turn({**view, "view": {**view["view"], "window": shifted}}, 1, Memory(), Labels(), TICKS, 180, slot=0)
        with self.assertRaises(ValueError):  # P2's view read as P1's
            render_turn(obs["views"][1], 1, Memory(), Labels(), TICKS, 180, slot=0)


class TurnTextTest(unittest.TestCase):
    """Tests 13, 15 and 16 over whole stretches of play: both players' texts on maps 1, 12 and 33 with windows of 4, 6 and
    8 cells, a seeded random policy for both tanks, 300 turns a map (the next variation when a game ends, cycling through
    0-13: variations 14-19 are reserved for the A3a and A3b test games, and 26 and above for any later design). Each text
    is rendered as run_episode renders it, with the player's YOUR LAST TURNS (its outcomes, from describe_outcome on its
    own views) and a TEAM TALK carrying the teammate's share messages (section 5), so every part of the text is checked."""

    GAMES = (("1", 4), ("12", 6), ("33", 8))
    TURNS = 300

    @classmethod
    def setUpClass(cls):
        cls.failures = {k: [] for k in ("membership", "leak", "map", "letters", "same_letter", "counts", "window_line",
                                        "shooter", "gun")}
        cls.counts = {k: 0 for k in ("turns", "hidden", "seen", "partly", "bullets_hidden", "letters_checked",
                                     "players_appearing", "last_turns", "kills_told", "deaths_told", "messages",
                                     "earlier_own", "unnamed")}
        rng = random.Random(7)
        with BattleCityEnv() as env:
            for stage, cells in cls.GAMES:
                played, seed = 0, 0
                while played < cls.TURNS:
                    obs, _ = env.reset(stage=stage, seed=seed, players=["agent", "agent"], ticks_per_step=TICKS, text=False,
                                       view_window=cells)
                    labels, memories, deaths, said, owners = Labels(), [Memory(), Memory()], [0, 0], [], {}
                    done, turn = False, 0
                    while not done and played < cls.TURNS:
                        turn += 1
                        owners.update({t["id"]: t["player"] for t in obs["tanks"] if t["player"] is not None})
                        texts = cls.check_turn(obs, cells, labels, f"map {stage} seed {seed} tick {obs['tick']}", turn,
                                               memories, deaths, said, owners)
                        orders = [random_order(rng), random_order(rng)]
                        after, _, terminated, truncated, info = env.step([to_env_action(*o) for o in orders])
                        for slot, (move, fire) in enumerate(orders):
                            outcome = prompt.describe_outcome(obs["views"][slot], after["views"][slot], move, fire, info,
                                                              slot=slot)
                            memories[slot].record(turn, move, fire, "Random.", outcome)
                            deaths[slot] += info["events"][slot]["deaths"]
                            if message := share_message(texts[slot]):
                                said.append((turn, slot, message))
                        obs = after
                        done = terminated or truncated
                        played += 1
                    seed = (seed + 1) % 14

    @classmethod
    def check_turn(cls, obs, cells, labels, where, turn, memories, deaths, said, owners):
        f, c = cls.failures, cls.counts
        c["turns"] += 1
        entered = obs["views"][0]["view"]["entered"]
        bots = {t["id"]: t for t in obs["tanks"] if t["side"] == "bot"}
        positions = {}
        texts = []
        for slot in (0, 1):
            view = obs["views"][slot]
            window, expected = oracle(obs, slot, cells, owners)
            # 13 / 15: the view holds exactly what the stated rule lets this tank see, and its window is the stated one.
            if listed(view) != expected or view["view"]["window"] != window or view["view"]["cells"] != cells:
                f["membership"].append((where, slot))
            # 13: a bullet names its shooter only when the tank sees that tank or it is a player's (null otherwise); no
            # other tank's gun state (it counts that tank's bullets in flight, which may be out of view).
            in_view = {t["id"] for t in view["tanks"]}
            for b in view["bullets"]:
                shooter = next(g["tankId"] for g in obs["bullets"] if g["id"] == b["id"])
                named = shooter in in_view or shooter in owners
                if b["tankId"] != (shooter if named else None):
                    f["shooter"].append((where, slot, b["id"]))
                c["unnamed"] += not named
                c["earlier_own"] += owners.get(shooter) == slot and shooter not in in_view
            for t in view["tanks"]:
                if any(key in t for key in GUN_FIELDS) != (t["player"] == slot):
                    f["gun"].append((where, slot, t["id"]))
            text = render_turn(view, turn, memories[slot], labels, TICKS, 180, slot=slot, deaths=deaths[slot])
            text = prompt.add_talk(text, prompt.talk_block(said, slot))
            texts.append(text)
            seen = {t["id"] for t in view["tanks"] if t["side"] == "bot"}
            hidden = {i: t for i, t in bots.items() if i not in seen}
            c["hidden"] += len(hidden)
            c["seen"] += len(seen)
            c["bullets_hidden"] += len(obs["bullets"]) - len(view["bullets"])
            letters = {i: labels.enemies[i] for i in bots}
            visible_spots = {prompt._pos(t) for t in view["tanks"]} | {prompt._pos(p) for p in view["powerUps"]} | {
                prompt._pos(s) for s in view["spawning"]} | {prompt._bullet_pos(b) for b in view["bullets"]} | (
                {prompt._pos(obs["eagle"])} if obs["eagle"] else set())
            head, _, rest = text.partition("\nMAP (")
            map_rows = [line[4:] for line in rest.split("\n")[3:29]]
            # Everything but the map rows and TEAM TALK: the turn's sections, YOUR LAST TURNS and the plan.
            body = head + "\n" + "\n".join(rest.split("\n")[29:])
            talk_start = body.index("\nTEAM TALK")
            talk_end = body.index("\n\n", talk_start + 1)
            body = body[:talk_start] + body[talk_end:]
            last = text[text.index("YOUR LAST TURNS:"):]
            c["last_turns"] += "(first turn)" not in last
            c["kills_told"] += "destroyed" in last.replace("YOU WERE DESTROYED", "")
            c["deaths_told"] += "YOU WERE DESTROYED" in last
            c["messages"] += 'teammate: "seen:' in text
            # 13: no hidden enemy's letter or position anywhere in the text but TEAM TALK.
            for i, t in hidden.items():
                letter = letters[i]
                pattern = rf"([Ee]nemy {letter}\b|^  {letter}: |\b{letter}'s |\b{letter} faces)"
                if re.search(pattern, body, re.M) or (prompt._pos(t) in body and prompt._pos(t) not in visible_spots):
                    f["leak"].append((where, slot, letter))
                eagle_cells = set()
                if obs["eagle"]:
                    r0, c0 = prompt.to_cell(obs["eagle"]["y"]), prompt.to_cell(obs["eagle"]["x"])
                    eagle_cells = {(r0 + k // 2, c0 + k % 2) for k in range(4)}
                if any(ch == letter and (r, col) not in eagle_cells for r, row in enumerate(map_rows)
                       for col, ch in enumerate(row)):
                    f["leak"].append((where, slot, letter, "map"))
            # 13: the map draws exactly what the stated rule shows (own bullets everywhere).
            shown = {**obs, "tanks": [t for t in obs["tanks"] if t["id"] in expected["tanks"]],
                     "bullets": [b for b in obs["bullets"] if b["id"] in expected["bullets"]],
                     "powerUps": [p for p in obs["powerUps"] if (p["x"], p["y"]) in expected["powerUps"]],
                     "spawning": [s for s in obs["spawning"] if (s["x"], s["y"], s["side"]) in expected["spawning"]]}
            if prompt._render_map(shown, labels)[2:] != [rest.split("\n")[k] for k in range(3, 29)]:
                f["map"].append((where, slot))
            # 16: letters follow creation order.
            for line in body.split("\n"):
                if m := ENEMY_LINE.match(line):
                    i = entered[ord(m.group(1)) - ord("A")]
                    c["letters_checked"] += 1
                    if i not in bots or prompt._pos(bots[i]) != f"row {m.group(2)}, col {m.group(3)}":
                        f["letters"].append((where, slot, m.group(1)))
                    positions.setdefault(m.group(1), set()).add((m.group(2), m.group(3)))
            # 15: "You see M of the N enemies on the field" and THE STAGE SO FAR match the view's counts.
            n, m_seen = len(bots), len(seen)
            if n == 0:
                count = "No enemy is on the field."
            else:
                count = f"You see {m_seen} of the {n} {'enemy' if n == 1 else 'enemies'} on the field."
            w = {k: min(max(v, 0), MAP_CELLS * CELL) / CELL for k, v in window.items()}
            around = "your tank" if prompt.my_tank(obs, slot) else "your start position"
            line = (f"YOUR VIEW: rows {w['y0']:.1f}-{w['y1']:.1f}, cols {w['x0']:.1f}-{w['x1']:.1f} (everything within "
                    f"{cells} cells of {around}). {count}")
            if f"\n{line}\n" not in text:
                f["window_line"].append((where, slot))
            # T2 and T12: the counts are global, and "appearing" counts enemies only.
            appearing = sum(s["side"] == "bot" for s in obs["spawning"])
            c["players_appearing"] += any(s["side"] == "player" for s in obs["spawning"])
            stage = (f"; {n} on the field (you see {m_seen}){f' and {appearing} appearing' if appearing else ''}; "
                     f"{obs['remainingBots']} still to come")
            if stage not in text:
                f["counts"].append((where, slot))
            c["partly"] += 0 < m_seen < n
        for letter, spots in positions.items():
            if len(spots) != 1:
                f["same_letter"].append((where, letter))
        return texts

    def test_13_the_views_hold_exactly_what_the_stated_window_shows(self):
        self.assertEqual(self.counts["turns"], len(self.GAMES) * self.TURNS)
        self.assertGreater(self.counts["hidden"], 100)
        self.assertGreater(self.counts["seen"], 100)
        self.assertGreater(self.counts["bullets_hidden"], 10)
        self.assertEqual(self.failures["membership"], [])

    def test_13_no_hidden_enemy_in_the_text_or_on_the_map(self):
        self.assertEqual(self.failures["leak"], [])
        self.assertEqual(self.failures["map"], [])
        # The texts carried the player's last turns, kills and deaths told there, and teammates' sightings in TEAM TALK.
        for key in ("last_turns", "kills_told", "deaths_told", "messages"):
            self.assertGreater(self.counts[key], 10, key)

    def test_13_no_hidden_shooter_and_no_other_tanks_gun_in_the_view(self):
        self.assertEqual(self.failures["shooter"], [])
        self.assertEqual(self.failures["gun"], [])
        self.assertGreater(self.counts["unnamed"], 0)
        self.assertGreater(self.counts["earlier_own"], 0)

    def test_15_the_text_states_the_engine_window_and_counts(self):
        self.assertGreater(self.counts["partly"], 50)
        self.assertGreater(self.counts["players_appearing"], 0)  # turns where v1.2 would count a player tank appearing
        self.assertEqual(self.failures["window_line"], [])
        self.assertEqual(self.failures["counts"], [])

    def test_16_letters_follow_creation_order_and_agree_between_teammates(self):
        self.assertGreater(self.counts["letters_checked"], 100)
        self.assertEqual(self.failures["letters"], [])
        self.assertEqual(self.failures["same_letter"], [])


class FullViewTextTest(unittest.TestCase):
    def test_the_full_view_hides_nothing_and_says_so(self):
        rng = random.Random(3)
        with BattleCityEnv() as env:
            obs, _ = env.reset(stage="12", seed=0, players=["agent", "agent"], ticks_per_step=TICKS, text=False,
                               view_window=FULL_VIEW_CELLS)
            checked = 0
            for _ in range(60):
                labels = Labels()
                for slot in (0, 1):
                    view = obs["views"][slot]
                    self.assertEqual(listed(view)["tanks"], [t["id"] for t in obs["tanks"]])
                    self.assertEqual(listed(view)["bullets"], [b["id"] for b in obs["bullets"]])
                    self.assertEqual(len(view["powerUps"]), len(obs["powerUps"]))
                    text = render_turn(view, 1, Memory(), labels, TICKS, 180, slot=slot)
                    n = sum(t["side"] == "bot" for t in obs["tanks"])
                    count = ("No enemy is on the field." if n == 0 else "You see the 1 enemy on the field." if n == 1
                             else f"You see all {n} enemies on the field.")
                    self.assertIn(f"\nYOUR VIEW: the whole map. {count}\n", text)
                    checked += n
                obs, _, terminated, truncated, _ = env.step([random_action(rng), random_action(rng)])
                if terminated or truncated:
                    break
        self.assertGreater(checked, 20)


class LogTest(unittest.TestCase):
    """Tests 18, 26 and 27: the new fixtures, the checks of the new log fields, and messages reaching TEAM TALK."""

    def test_18_the_fixtures_verify_and_their_prompts_render_word_for_word(self):
        for name in PV_FIXTURES:
            with self.subTest(name):
                self.assertEqual(verify_log(FIXTURES / name), [])
                problems, compared = rerender(FIXTURES / name)
                self.assertGreater(compared, 0)
                self.assertEqual(problems, [])

    def test_the_fixtures_carry_the_new_fields(self):
        talk = records_of(FIXTURES / "v4_turn_partial_view_talk.jsonl")
        config, turns, summary = talk[0], [r for r in talk if r["type"] == "turn"], talk[-1]
        self.assertEqual((config["prompt_version"], config["talk"], config["view_window"]), (PV_TALK_PROMPT_VERSION, True, 6))
        self.assertEqual(config["system"], build_rules_pv(TICKS, 0, 6, talk=True))
        self.assertEqual(config["p2_system"], build_rules_pv(TICKS, 1, 6, talk=True))
        self.assertEqual(summary["view_window"], 6)
        self.assertTrue(any(r["killed"] for r in turns))
        self.assertTrue(any(r["message"] or r["p2"]["message"] for r in turns))
        for r in turns:
            self.assertIsInstance(r["on_field"], int)
            self.assertIsInstance(r["seen"], list)
            self.assertIsInstance(r["p2"]["seen"], list)
            for k in r["killed"]:
                self.assertEqual(set(k), {"id", "letter", "by", "how"})
        self.assertEqual(config["team"], "share")  # played by section 5's share team (tools/pv_teams.py)
        for name, cells in (("v4_turn_partial_view.jsonl", FULL_VIEW_CELLS), ("v4_turn_partial_view_r6.jsonl", 6)):
            silent = records_of(FIXTURES / name)
            self.assertEqual((silent[0]["prompt_version"], silent[0]["view_window"]), (PV_PROMPT_VERSION, cells))
            self.assertNotIn("talk", silent[0])
            self.assertEqual(silent[0]["system"], build_rules_pv(TICKS, 0, cells))
            self.assertEqual(silent[0]["p2_system"], build_rules_pv(TICKS, 1, cells))
            self.assertTrue(all("seen" in r and "seen" in r["p2"] for r in silent if r["type"] == "turn"))
        # The silent partial view's rules: E4 without its TEAM TALK clause, and its turn texts say what the view covers.
        r6 = records_of(FIXTURES / "v4_turn_partial_view_r6.jsonl")
        self.assertIn("Everything below covers only what is in your view", r6[0]["system"])
        self.assertNotIn("TEAM TALK", r6[0]["system"])
        self.assertTrue(all("(everything within 6 cells of your" in r["prompt"] for r in r6 if r["type"] == "turn"))

    def test_a_fresh_partial_view_game_logs_what_the_replay_finds(self):
        # The runner's own "seen", "killed" and "on_field", checked by the replay's independent recomputation.
        with tempfile.TemporaryDirectory() as folder:
            log = Path(folder) / "fresh.jsonl"
            run_episode(Script(), p2=Script(), stage="1", seed=0, decision_ticks=TICKS, log_path=log, max_turns=40,
                        progress_every=0, talk=True, view_window=8, log_prompts=False)
            turns = [r for r in records_of(log) if r["type"] == "turn"]
            self.assertEqual(verify_log(log), [])
        self.assertTrue(any(r["killed"] for r in turns))
        self.assertTrue(any(r["seen"] != r["p2"]["seen"] for r in turns))
        self.assertTrue(any(r["on_field"] > len(r["seen"]) for r in turns))

    def tampered(self, change):
        records = records_of(FIXTURES / "v4_turn_partial_view_talk.jsonl")
        change(records)
        with tempfile.TemporaryDirectory() as folder:
            path = Path(folder) / "tampered.jsonl"
            path.write_text("\n".join(json.dumps(r) for r in records) + "\n")
            return verify_log(path)

    def test_26_a_changed_seen_letter_or_kill_is_caught(self):
        def parts(records):
            return [part for r in records if r["type"] == "turn" for part in (r, r["p2"])]

        def seen(records):
            part = next(p for p in parts(records) if p["seen"])
            part["seen"] = ["B"] if part["seen"] != ["B"] else ["A"]

        def unseen(records):
            part = next(p for p in parts(records) if not p["seen"])
            part["seen"] = ["A"]

        def killer(records):
            kill = next(k for r in records if r["type"] == "turn" for k in r["killed"])
            kill["by"] = 1 - kill["by"] if kill["by"] is not None else 0

        def letter(records):
            kill = next(k for r in records if r["type"] == "turn" for k in r["killed"])
            kill["letter"] = "T"

        def dropped(records):
            turn = next(r for r in records if r["type"] == "turn" and r["killed"])
            turn["killed"] = []

        def on_field(records):
            turn = next(r for r in records if r["type"] == "turn")
            turn["on_field"] += 1

        for change in (seen, unseen, killer, letter, dropped, on_field):
            with self.subTest(change.__name__):
                self.assertTrue(self.tampered(change))
        self.assertEqual(self.tampered(lambda records: None), [])

    def test_27_a_message_reaches_the_teammate_word_for_word_one_turn_later(self):
        def check(turns):
            delivered = 0
            by_turn = {r["turn"]: r for r in turns}
            for r in turns:
                after = by_turn.get(r["turn"] + 1)
                if after is None or "prompt" not in after:
                    continue
                for slot, part in enumerate((r, r["p2"])):
                    reader = (after, after["p2"])[1 - slot]
                    if part["message"]:
                        delivered += 1
                        self.assertIn(f'  turn {r["turn"]}, teammate: "{part["message"]}"', reader["prompt"])
            return delivered

        talk = records_of(FIXTURES / "v4_turn_partial_view_talk.jsonl")
        self.assertGreaterEqual(check([r for r in talk if r["type"] == "turn"]), 1)
        with tempfile.TemporaryDirectory() as folder:
            log = Path(folder) / "share.jsonl"
            run_episode(Script(), p2=Script(), stage="1", seed=0, decision_ticks=TICKS, log_path=log, max_turns=6,
                        progress_every=0, talk=True, view_window=FULL_VIEW_CELLS)
            turns = [r for r in records_of(log) if r["type"] == "turn"]
            self.assertGreaterEqual(check(turns), 4)
            self.assertEqual(verify_log(log), [])


if __name__ == "__main__":
    unittest.main()
