"""Every run-log format ever written must still replay and verify (the viewer reads them too).

python/tests/fixtures/logs/ holds one real log per format, recorded with the code of the time:
    v1  turn mode before checkpoints existed (commit 7f0092f)
    v2  turn mode with checkpoints, no "mode" field (b6aad0e)
    v3  real time with one model, no "player" field (4b90056)
    v4  current: turn mode solo / with autopilot / two models; real time with two models ("stop");
        real time stopped mid-game, with the cost fields added later in v4;
        turn mode and real time with a drive distance ("distance" in actions, "cells" in decisions);
        turn mode and real time with a drive that ends in a turn ("face" with a drive in actions,
        "then_face" in decisions); turn mode with the own-tank look-ahead on ("turn_lookahead" in config); prompt v1.3 ("prompt_version" in config); the two arena games (up to 7 models, "arena" in config, "step" records in turn mode, "tanks" and "kills" in checkpoints);
        real time with each request's retry count ("retries" in decisions); real time with the answers still on their way
        when the game ended ("late_answers", "late_cost_usd", "late_unfinished" in the summary); a versus duel ("versus"
        in config and summary, results "p1"/"p2"/"draw", "winner"; actions as the game took them, P2's turned back); the
        power-up race ("versus_game": "collect", "collect_hit" in config; "collected" in the summary); a duel with the
        mirrored rules ("mirrored" in config) and with the fair pickups too ("fair_pickups" in config, prompt versus-5);
        a person playing on the play-it-yourself page, paused and in real time (provider "human", "player", "practice",
        "controls" and "human_page" in config; "source": "human" in inputs; written by env/test/human-game.test.ts);
        the limited-bullets rule ("prompt_version": "1.2-ammo" and "ammo" in config, which replay passes to the engine;
        result "ammo"; "ammo" and "bullets_left" in the summary); standing still costs a life ("prompt_version":
        "1.2-still" and "still_limit" in config, which replay passes to the engine; "still_limit" and "still_deaths" in
        the summary) and power-ups hurt ("prompt_version": "1.2-hurt" and "powerups_hurt" in config; "powerups_hurt" and
        "pickup_deaths" in the summary), both written by results/2026-11-08-new-rules-2/tools/make_fixtures.py;
        two LLM teammates who talk ("prompt_version": "1.2-talk" and "talk" in config, "message" in each player's part
        of a turn record, TEAM TALK in the prompts; written by results/2026-11-14-talk-test/tools/make_fixture.py);
        one model controlling both tanks ("prompt_version": "1.2-joint", "joint" and "p2" in config, no "p2_system";
        P2's part of a turn record without a prompt or cost of its own; "joint" in the summary; written by
        results/2026-11-17-joint-control/tools/make_fixture.py); armor needs both tanks, the coordination control for
        scripted players ("armor_pair" in config, which replay passes to the engine; "armor_pair" and "armor_pair_kills"
        in the summary; written by results/2026-11-18-coordination-control/tools/make_fixture.py); the partial view, two
        script players who each see only a window around their tank ("prompt_version": "1.2-pv-talk" or "1.2-pv" and
        "view_window" in config and summary, which replay passes to the engine; "seen" in each player's part of a turn
        record, "killed" and "on_field" in each turn record, all three recomputed by the replay; three fixtures: talking at
        a window of 6 cells, silent in the full view, silent at a window of 6; written by
        results/2026-12-07-partial-view/tools/make_fixture.py)
When the log format changes, add a fixture of the new format here and keep the old ones passing.

    python -m unittest discover -s python/tests
"""

import contextlib
import io
import json
import sys
import tempfile
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from battle_city_bench.llm.replay import NO_CHECKPOINTS, main, verify_log  # noqa: E402

FIXTURES = Path(__file__).resolve().parent / "fixtures" / "logs"


class LogFormatsTest(unittest.TestCase):
    def test_every_fixture_format_is_present(self):
        names = {p.stem for p in FIXTURES.glob("*.jsonl")}
        self.assertEqual({n.split("_")[0] for n in names}, {"v1", "v2", "v3", "v4"})

    def test_every_log_with_checkpoints_reproduces_exactly(self):
        for path in sorted(FIXTURES.glob("*.jsonl")):
            if path.stem.startswith("v1"):
                continue
            with self.subTest(path.name):
                self.assertEqual(verify_log(path), [])

    def test_a_tampered_human_game_is_caught(self):
        # A key a person pressed, changed: the replay must disagree at a later checkpoint.
        records = [json.loads(line) for line in (FIXTURES / "v4_realtime_human.jsonl").read_text().splitlines()]
        change = next(r for r in records if r["type"] == "input" and r["tick"] > 300 and r["action"]["move"] == "left")
        change["action"]["move"] = "right"
        with tempfile.TemporaryDirectory() as folder:
            tampered = Path(folder) / "tampered.jsonl"
            tampered.write_text("\n".join(json.dumps(r) for r in records) + "\n")
            self.assertTrue(verify_log(tampered))

    def test_the_armor_rule_log_replayed_without_its_rule_is_caught(self):
        text = (FIXTURES / "v4_turn_armor_pair.jsonl").read_text()
        self.assertIn('"armor_pair": 60', text.splitlines()[0])
        with tempfile.TemporaryDirectory() as folder:
            off = Path(folder) / "off.jsonl"
            off.write_text(text.replace('"armor_pair": 60', '"armor_pair": null', 1))
            self.assertTrue(verify_log(off))

    def test_logs_without_checkpoints_replay_but_say_they_were_not_checked(self):
        self.assertEqual(verify_log(FIXTURES / "v1_turn_no_checkpoints.jsonl"), [NO_CHECKPOINTS])

    def test_a_tampered_log_is_caught(self):
        # Change P2's first action: the replay must then disagree with the logged checkpoints.
        lines = (FIXTURES / "v4_turn_two_models.jsonl").read_text().splitlines()
        turn = json.loads(lines[1])
        turn["actions"][1] = {"move": "left", "fire": False}
        lines[1] = json.dumps(turn)
        with tempfile.TemporaryDirectory() as folder:
            tampered = Path(folder) / "tampered.jsonl"
            tampered.write_text("\n".join(lines) + "\n")
            problems = verify_log(tampered)
        self.assertTrue(problems and problems[0].startswith("turn 1:"), problems)

    def test_command_line(self):
        with contextlib.redirect_stdout(io.StringIO()) as out:
            self.assertEqual(main([str(p) for p in sorted(FIXTURES.glob("*.jsonl"))]), 0)
        self.assertEqual(out.getvalue().count("reproduced exactly"), 33)

    def test_the_drive_distance_is_what_the_replay_follows(self):
        # Without "distance" the tanks drive on, so the replay must disagree with the checkpoints.
        for name in ("v4_turn_drive_distance.jsonl", "v4_realtime_drive_distance.jsonl"):
            with self.subTest(name), tempfile.TemporaryDirectory() as folder:
                text = (FIXTURES / name).read_text()
                stripped = Path(folder) / name
                stripped.write_text("\n".join(json.dumps(_without_distance(json.loads(l))) for l in text.splitlines()) + "\n")
                self.assertEqual(verify_log(FIXTURES / name), [])
                self.assertNotEqual(verify_log(stripped), [])


def _without_distance(record):
    for key in ("action", "actions"):
        value = record.get(key)
        for action in value if isinstance(value, list) else [value]:
            if isinstance(action, dict):
                action.pop("distance", None)
    return record


if __name__ == "__main__":
    unittest.main()
