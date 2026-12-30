"""Run settings from TOML files and command-line overrides, and choosing a player per provider."""

import os
import sys
import tempfile
import unittest
from pathlib import Path
from unittest import mock

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from battle_city_bench.llm.config import load_settings  # noqa: E402
from battle_city_bench.llm.players import PlayerSpec, missing_key_message  # noqa: E402

CONFIGS = Path(__file__).resolve().parents[2] / "configs"


def toml(text):
    handle = tempfile.NamedTemporaryFile("w", suffix=".toml", delete=False)
    handle.write(text)
    handle.close()
    return handle.name


class SettingsTest(unittest.TestCase):
    def test_defaults_without_a_file(self):
        s = load_settings()
        self.assertEqual((s.stage, s.seed, s.decision_ticks, s.max_turns, s.teammate), ("1", 0, 12, None, None))
        self.assertEqual((s.p1.provider, s.p1.resolved_model()), ("anthropic", "claude-opus-5-5"))

    def test_shipped_example_configs_load(self):
        for name in ("claude", "claude-realtime", "claude-team", "openai", "local-openai-compatible"):
            with self.subTest(name):
                s = load_settings(CONFIGS / f"{name}.toml")
                self.assertEqual(s.max_turns, 50)
        self.assertEqual(load_settings(CONFIGS / "openai.toml").p1.provider, "openai")
        self.assertEqual(load_settings(CONFIGS / "claude.toml").mode, "turn")
        realtime = load_settings(CONFIGS / "claude-realtime.toml")
        self.assertEqual((realtime.mode, realtime.speed, realtime.while_thinking), ("realtime", 1.0, "hold"))
        team = load_settings(CONFIGS / "claude-team.toml")
        self.assertEqual((team.teammate, team.p2.model), ("llm", "claude-sonnet-5-5"))

    def test_mode_settings(self):
        s = load_settings()
        self.assertEqual((s.mode, s.speed, s.while_thinking), ("turn", 1.0, "hold"))
        s = load_settings(toml('[run]\nmode = "realtime"\nspeed = 0.5\n'), {"while_thinking": "stop"})
        self.assertEqual((s.mode, s.speed, s.while_thinking), ("realtime", 0.5, "stop"))
        self.assertEqual(load_settings(toml('[run]\nmode = "realtime"\n'), {"mode": "turn"}).mode, "turn")

    def test_command_line_overrides_the_file(self):
        path = toml('[run]\nstage = "2"\nseed = 4\n[p1]\nprovider = "anthropic"\nmodel = "claude-opus-5-5"\neffort = "low"\n')
        s = load_settings(path, {"seed": 9, "model": "claude-sonnet-5-5", "effort": None, "stage": None})
        self.assertEqual((s.stage, s.seed, s.p1.model, s.p1.options["effort"]), ("2", 9, "claude-sonnet-5-5", "low"))

    def test_switching_provider_drops_the_other_providers_options(self):
        path = toml('[p1]\nprovider = "anthropic"\neffort = "high"\n')
        s = load_settings(path, {"provider": "openai", "model": "some-model", "base_url": "http://localhost:8000/v1"})
        self.assertEqual(s.p1.provider, "openai")
        self.assertEqual(s.p1.options, {"base_url": "http://localhost:8000/v1"})

    def test_autopilot_teammate(self):
        self.assertEqual(load_settings(toml('[p2]\nprovider = "autopilot"\n')).teammate, "autopilot")
        self.assertEqual(load_settings(None, {"teammate": "autopilot"}).teammate, "autopilot")

    def test_llm_teammate(self):
        s = load_settings(toml('[p2]\nprovider = "openai"\nmodel = "m2"\njson_mode = "object"\n'))
        self.assertEqual((s.teammate, s.p2.provider, s.p2.model, s.p2.options), ("llm", "openai", "m2", {"json_mode": "object"}))
        self.assertEqual([spec.provider for spec in s.llm_specs], ["anthropic", "openai"])
        # Command-line flags: switch P2's model, its provider, or back to the autopilot.
        self.assertEqual(load_settings(toml('[p2]\nprovider = "anthropic"\n'), {"p2_model": "claude-sonnet-5-5"}).p2.model,
                         "claude-sonnet-5-5")
        s = load_settings(None, {"p2_provider": "anthropic", "p2_model": "claude-haiku-5-5"})
        self.assertEqual((s.teammate, s.p2.model), ("llm", "claude-haiku-5-5"))
        s = load_settings(toml('[p2]\nprovider = "anthropic"\n'), {"teammate": "autopilot"})
        self.assertEqual((s.teammate, s.p2), ("autopilot", None))
        with self.assertRaisesRegex(ValueError, "--p2-model needs"):
            load_settings(None, {"p2_model": "m"})

    def test_clear_errors(self):
        cases = [
            ('[p1]\nprovider = "gemini"\n', "unknown provider"),
            ('[p1]\nprovider = "openai"\n', "needs a model"),
            ('[p1]\nprovider = "anthropic"\njson_mode = "x"\n', "has no option"),
            ('[p2]\nprovider = "gemini"\n', "unknown provider"),
            ('[p2]\nprovider = "autopilot"\nmodel = "x"\n', "takes no other settings"),
            ('[run]\nstages = "1"\n', "unknown [run] setting"),
            ('[players]\n', "unknown section"),
            ('[run]\nmode = "live"\n', "mode must be one of"),
            ('[run]\nspeed = 0\n', "speed must be greater than 0"),
            ('[run]\nwhile_thinking = "wait"\n', "while_thinking must be one of"),
        ]
        for text, message in cases:
            with self.subTest(message), self.assertRaisesRegex(ValueError, message.replace("[", r"\[")):
                load_settings(toml(text))
        with self.assertRaisesRegex(ValueError, "does not apply"):
            load_settings(None, {"provider": "openai", "model": "m", "effort": "high"})


class KeyCheckTest(unittest.TestCase):
    def test_each_provider_names_its_own_key(self):
        with mock.patch.dict(os.environ, {}, clear=True), mock.patch.object(Path, "home", return_value=Path(tempfile.mkdtemp())):
            self.assertIn("ANTHROPIC_API_KEY", missing_key_message(PlayerSpec("anthropic")))
            self.assertIn("OPENAI_API_KEY", missing_key_message(PlayerSpec("openai", "m")))
            self.assertIn("MY_KEY", missing_key_message(PlayerSpec("openai", "m", {"api_key_env": "MY_KEY"})))
            self.assertIsNone(missing_key_message(PlayerSpec("openai", "m", {"api_key_env": ""})))
        with mock.patch.dict(os.environ, {"OPENAI_API_KEY": "x"}, clear=True):
            self.assertIsNone(missing_key_message(PlayerSpec("openai", "m")))


if __name__ == "__main__":
    unittest.main()
