"""The OpenAI-compatible player with a fake client: no key or network needed."""

import json
import sys
import unittest
from pathlib import Path
from types import SimpleNamespace
from unittest import mock

import openai

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from battle_city_bench.llm.openai_compat import OpenAIPlayer, extract_json_object  # noqa: E402
from battle_city_bench.llm.prompt import RESPONSE_SCHEMA  # noqa: E402

GOOD = json.dumps({"plan": "Shoot up.", "move": "face_up", "fire": True})


def completion(content, finish="stop", refusal=None, cached=300, extra=None):
    message = SimpleNamespace(content=content, refusal=refusal, model_extra=extra or {})
    usage = SimpleNamespace(prompt_tokens=1000, completion_tokens=50,
                            prompt_tokens_details=SimpleNamespace(cached_tokens=cached))
    return SimpleNamespace(choices=[SimpleNamespace(message=message, finish_reason=finish)], usage=usage, model="m-1")


class FakeClient:
    def __init__(self, response):
        self.calls = []
        self.chat = SimpleNamespace(completions=SimpleNamespace(create=self._create))
        self.response = response

    def _create(self, **kwargs):
        self.calls.append(kwargs)
        return self.response


class OpenAIPlayerTest(unittest.TestCase):
    def test_schema_mode_request_and_reply(self):
        client = FakeClient(completion(GOOD))
        d = OpenAIPlayer("m-1", client=client, params={"reasoning_effort": "low"}).decide("RULES", "TURN")
        kw = client.calls[0]
        self.assertEqual(kw["messages"], [{"role": "system", "content": "RULES"}, {"role": "user", "content": "TURN"}])
        self.assertEqual(kw["response_format"]["json_schema"]["schema"], RESPONSE_SCHEMA)
        self.assertTrue(kw["response_format"]["json_schema"]["strict"])
        self.assertEqual(kw["reasoning_effort"], "low")
        self.assertEqual((d.move, d.fire, d.plan, d.error), ("face_up", True, "Shoot up.", None))
        self.assertEqual(d.usage, {"input_tokens": 700, "output_tokens": 50, "cache_read_input_tokens": 300,
                                   "cache_creation_input_tokens": 0})

    def test_the_talk_format_is_asked_for_and_the_message_kept(self):
        from battle_city_bench.llm.prompt import TALK_SCHEMA
        from battle_city_bench.llm.run import message_of
        said = json.dumps({"plan": "Up.", "move": "up", "fire": False, "cells": 2, "then_face": None, "message": "I go left."})
        client = FakeClient(completion(said))
        player = OpenAIPlayer("m-1", client=client)
        player.schema = TALK_SCHEMA
        d = player.decide("RULES", "TURN")
        self.assertEqual(client.calls[0]["response_format"]["json_schema"]["schema"], TALK_SCHEMA)
        self.assertEqual((d.move, d.cells, message_of(d)), ("up", 2.0, "I go left."))

    def test_cache_rules_marks_the_rules_and_the_model_reads_the_same_text(self):
        plain = OpenAIPlayer("m-1", client=FakeClient(None)).request("RULES", "TURN")
        self.assertNotIn("extra_body", plain)  # off: the request is as it always was
        marked = OpenAIPlayer("m-1", client=FakeClient(None), cache_rules=True)
        kw = marked.request("RULES", "TURN")
        self.assertEqual(kw["messages"][0]["content"], [{"type": "text", "text": "RULES", "prompt_cache_breakpoint": {"mode": "explicit"}}])
        self.assertEqual(kw["messages"][1], plain["messages"][1])
        self.assertEqual(kw["extra_body"]["prompt_cache_options"], {"mode": "explicit"})
        # Every game and every turn with the same rules shares one cache; other rules never do.
        self.assertEqual(kw["extra_body"]["prompt_cache_key"], marked.request("RULES", "OTHER TURN")["extra_body"]["prompt_cache_key"])
        self.assertNotEqual(kw["extra_body"]["prompt_cache_key"], marked.request("RULES 2", "TURN")["extra_body"]["prompt_cache_key"])
        for key in set(plain) - {"messages"}:
            self.assertEqual(kw[key], plain[key])

    def test_cache_writes_are_read_from_the_real_sdk_reply_and_priced(self):
        from openai.types.chat import ChatCompletion
        from battle_city_bench.llm.pricing import answer_cost
        reply = ChatCompletion.model_validate({
            "id": "x", "object": "chat.completion", "created": 1, "model": "global.openai.gpt-6.1-sol",
            "choices": [{"index": 0, "finish_reason": "stop", "message": {"role": "assistant", "content": GOOD}}],
            # As Bedrock answered in the test of 2026-11-05 (the shape, with round numbers).
            "usage": {"prompt_tokens": 4000, "completion_tokens": 100, "total_tokens": 4100,
                      "prompt_tokens_details": {"cached_tokens": 1000, "cache_write_tokens": 2000}}})
        d = OpenAIPlayer("global.openai.gpt-6.1-sol", client=FakeClient(reply)).decide("R", "T")
        self.assertEqual(d.usage, {"input_tokens": 1000, "output_tokens": 100, "cache_read_input_tokens": 1000,
                                   "cache_creation_input_tokens": 2000})
        self.assertAlmostEqual(answer_cost(d.model, d.usage), (1000 * 2 + 100 * 10 + 1000 * 0.10 + 2000 * 2.50) / 1e6)

    def test_loose_modes_find_the_json_in_chatty_replies(self):
        chatty = "Sure! Here is my move:\n```json\n" + GOOD + "\n```"
        for mode, expected_format in (("object", {"type": "json_object"}), ("none", None)):
            with self.subTest(mode):
                client = FakeClient(completion(chatty))
                d = OpenAIPlayer("m-1", client=client, json_mode=mode).decide("R", "T")
                self.assertEqual(client.calls[0].get("response_format"), expected_format)
                self.assertEqual((d.move, d.error), ("face_up", None))

    def test_unusable_replies_become_errors(self):
        for response, message in [
            (completion("", refusal="can't help"), "refusal"),
            (completion('{"plan": "x", "mo', finish="length"), "token limit"),
            (completion("I will go up"), "not valid JSON"),
        ]:
            with self.subTest(message):
                d = OpenAIPlayer("m-1", client=FakeClient(response)).decide("R", "T")
                self.assertIsNone(d.move)
                self.assertIn(message, d.error)

    def test_reasoning_from_compatible_servers_is_kept(self):
        d = OpenAIPlayer("m-1", client=FakeClient(completion(GOOD, extra={"reasoning_content": "enemy above"}))).decide("R", "T")
        self.assertEqual(d.thinking, "enemy above")

    def test_extract_json_object(self):
        self.assertEqual(extract_json_object('pre {"a": 1} post'), '{"a": 1}')
        self.assertEqual(extract_json_object("no json"), "no json")

    def test_rejects_unknown_json_mode(self):
        with self.assertRaises(ValueError):
            OpenAIPlayer("m-1", client=FakeClient(None), json_mode="strict")

    def test_a_rate_limit_is_waited_out(self):
        # Built without an HTTP response, whose library the SDK has renamed across versions.
        refused = openai.RateLimitError.__new__(openai.RateLimitError)
        Exception.__init__(refused, "Too many tokens, please wait before trying again.")
        answers = iter([refused, refused, completion(GOOD)])

        class Throttled(FakeClient):
            def _create(self, **kwargs):
                self.calls.append(kwargs)
                result = next(answers)
                if isinstance(result, Exception):
                    raise result
                return result

        client = Throttled(None)
        with mock.patch("battle_city_bench.llm.openai_compat.time.sleep") as sleep:
            d = OpenAIPlayer("m-1", client=client).decide("R", "T")
        self.assertEqual((d.move, d.error, len(client.calls)), ("face_up", None, 3))
        self.assertEqual([c.args[0] for c in sleep.call_args_list], [10, 20])
        # Past the last pause the error goes to the caller, which ends the game with it.
        answers = iter([refused] * 8)
        with mock.patch("battle_city_bench.llm.openai_compat.time.sleep"):
            with self.assertRaises(openai.RateLimitError):
                OpenAIPlayer("m-1", client=Throttled(None)).decide("R", "T")

    def test_a_key_file_is_read_before_every_request_and_a_refused_key_waited_out(self):
        # A short-lived key replaced while games run (17 Nov 2026): the key is read from <api_key_env>_FILE before each
        # request; a refusal as unauthorized waits, reads the file again and retries, and only then ends the game.
        import tempfile
        refused = openai.AuthenticationError.__new__(openai.AuthenticationError)
        Exception.__init__(refused, "Authentication failed: Please make sure your API Key is valid.")
        folder = Path(tempfile.mkdtemp())
        key_file = folder / "key"
        key_file.write_text("key-1\n")
        seen = []

        class Keyed(FakeClient):
            api_key = "key-0"

            def _create(self, **kwargs):
                seen.append(self.api_key)
                if self.api_key != "key-2":
                    key_file.write_text("key-2")  # the refresher replaces the file
                    raise refused
                return completion(GOOD)

        with mock.patch.dict("os.environ", {"BEDROCK_KEY_TEST_FILE": str(key_file)}):
            player = OpenAIPlayer("m-1", api_key_env="BEDROCK_KEY_TEST", client=Keyed(None))
            with mock.patch("battle_city_bench.llm.openai_compat.time.sleep") as sleep:
                d = player.decide("R", "T")
        self.assertEqual((d.move, d.error, d.retries), ("face_up", None, 1))
        self.assertEqual(seen, ["key-1", "key-2"])  # the file's key, then the replaced one
        self.assertEqual([c.args[0] for c in sleep.call_args_list], [10])
        # Without a key file a refused key ends the game at once, as before.
        with self.assertRaises(openai.AuthenticationError):
            OpenAIPlayer("m-1", api_key_env="BEDROCK_KEY_NONE", client=Keyed(None)).decide("R", "T")
        # A key that stays refused is given up on after the last pause.
        class Refusing(Keyed):
            def _create(self, **kwargs):
                raise refused
        with mock.patch.dict("os.environ", {"BEDROCK_KEY_TEST_FILE": str(key_file)}):
            with mock.patch("battle_city_bench.llm.openai_compat.time.sleep") as sleep:
                with self.assertRaises(openai.AuthenticationError):
                    OpenAIPlayer("m-1", api_key_env="BEDROCK_KEY_TEST", client=Refusing(None)).decide("R", "T")
            self.assertEqual(len(sleep.call_args_list), 5)


if __name__ == "__main__":
    unittest.main()
