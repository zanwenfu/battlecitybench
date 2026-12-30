"""Reading settings such as ANTHROPIC_API_KEY from a .env file."""

import os
import sys
import tempfile
import unittest
from pathlib import Path
from unittest import mock

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from battle_city_bench.envfile import load_env_file  # noqa: E402


class EnvFileTest(unittest.TestCase):
    def write(self, text):
        handle = tempfile.NamedTemporaryFile("w", suffix=".env", delete=False)
        handle.write(text)
        handle.close()
        self.addCleanup(os.unlink, handle.name)
        return handle.name

    def test_reads_keys_and_strips_quotes_comments_and_export(self):
        path = self.write('# my key\nANTHROPIC_API_KEY="sk-test-123"\nexport OTHER=\'two words\'\n\nnot a setting\n')
        with mock.patch.dict(os.environ, {}, clear=True):
            self.assertEqual(load_env_file(path), ["ANTHROPIC_API_KEY", "OTHER"])
            self.assertEqual(os.environ["ANTHROPIC_API_KEY"], "sk-test-123")
            self.assertEqual(os.environ["OTHER"], "two words")

    def test_never_overrides_a_variable_that_is_already_set(self):
        path = self.write("ANTHROPIC_API_KEY=from-file\n")
        with mock.patch.dict(os.environ, {"ANTHROPIC_API_KEY": "from-shell"}, clear=True):
            self.assertEqual(load_env_file(path), [])
            self.assertEqual(os.environ["ANTHROPIC_API_KEY"], "from-shell")


if __name__ == "__main__":
    unittest.main()
