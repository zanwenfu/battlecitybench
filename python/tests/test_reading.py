"""The board-reading questions: built from the engine's own view, asked with each provider's schema, scored. No API."""

import json
import tempfile
import unittest
from pathlib import Path
from types import SimpleNamespace
from unittest import mock

from battle_city_bench.llm import reading
from battle_city_bench.llm.claude import ClaudePlayer
from battle_city_bench.llm.openai_compat import OpenAIPlayer
from battle_city_bench.llm.typesafe import TypeSafePlayer


class ReadingTest(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.items = reading.make_items(3, 3, seed=1)

    def test_questions_are_balanced_and_their_answers_come_from_the_engine(self):
        items = self.items
        self.assertEqual([i["type"] for i in items].count("first"), 3)
        self.assertEqual([i["type"] for i in items].count("drive"), 3)
        firsts = [i for i in items if i["type"] == "first"]
        self.assertEqual([reading._category(i["truth"]) for i in firsts], ["enemy", "brick", "other"])
        for i in items:
            self.assertIn(i["truth"], i["options"])
            self.assertTrue(i["user"].endswith(i["question"]))
            self.assertNotIn(reading.ASK_ACTION, i["user"])
            self.assertEqual(i["system"], reading.build_rules_without_hints(reading.DECISION_TICKS))
            self.assertNotIn("LINES OF FIRE", i["user"])
        for i in firsts:
            lane = i["lane"]
            self.assertEqual(i["truth"] == "brick", bool(lane["bricks"]))
            self.assertEqual(i["truth"].startswith("enemy"), lane["kind"] == "bot" and not lane["bricks"])
        drives = [i for i in items if i["type"] == "drive"]
        self.assertEqual([i["truth"] for i in drives], ["yes", "no", "yes"])
        for i in drives:
            self.assertGreaterEqual(abs(i["free_cells"] - i["cells"]), 0.75)
            self.assertEqual(i["truth"], "yes" if i["free_cells"] >= i["cells"] else "no")
        self.assertEqual(reading.make_items(3, 3, seed=1), items)  # the same list every time

    def test_each_provider_gets_the_question_options_as_its_schema(self):
        item = next(i for i in self.items if i["type"] == "first")
        reply = json.dumps({"answer": item["truth"]})
        usage = SimpleNamespace(input_tokens=1000, output_tokens=50, cache_read_input_tokens=5000, cache_creation_input_tokens=0)
        calls = []

        def claude_create(**kw):
            calls.append(kw)
            return SimpleNamespace(content=[SimpleNamespace(type="text", text=reply)], usage=usage, model="claude-haiku-5-5",
                                   stop_reason="end_turn")

        client = SimpleNamespace(messages=SimpleNamespace(create=claude_create), beta=SimpleNamespace(messages=SimpleNamespace(create=claude_create)))
        out = reading.ask(ClaudePlayer(model="claude-haiku-5-5", client=client), item)
        self.assertEqual((out["answer"], out["error"]), (item["truth"], None))
        self.assertEqual(calls[0]["output_config"]["format"]["schema"]["properties"]["answer"]["enum"], item["options"])
        self.assertEqual(calls[0]["output_config"]["effort"], "medium")
        self.assertGreater(out["cost_usd"], 0)

        def openai_create(**kw):
            calls.append(kw)
            details = SimpleNamespace(cached_tokens=5000, cache_write_tokens=0)
            u = SimpleNamespace(prompt_tokens=6000, completion_tokens=40, prompt_tokens_details=details)
            choice = SimpleNamespace(message=SimpleNamespace(content=reply), finish_reason="stop")
            return SimpleNamespace(choices=[choice], usage=u, model="global.openai.gpt-6-luna")

        oai = OpenAIPlayer(model="global.openai.gpt-6-luna", client=SimpleNamespace(chat=SimpleNamespace(completions=SimpleNamespace(create=openai_create))),
                           params={"reasoning_effort": "medium"}, cache_rules=True)
        out = reading.ask(oai, item)
        self.assertEqual(out["answer"], item["truth"])
        self.assertEqual(calls[1]["response_format"]["json_schema"]["schema"]["properties"]["answer"]["enum"], item["options"])
        self.assertEqual(out["usage"]["cache_read_input_tokens"], 5000)

        jev = TypeSafePlayer()
        with mock.patch.object(jev, "_post", return_value=({"answers": {"answer": {"choice": "steel"}}, "usage": {}}, 0)) as post:
            out = reading.ask(jev, item)
        self.assertEqual(out["answer"], "steel")
        sent = post.call_args.args[0]
        self.assertEqual(list(sent["questions"]), ["answer"])
        self.assertEqual(list(sent["questions"]["answer"]["criteria"]), item["options"])

        # An answer that isn't an option is unusable, not a guess.
        bad = SimpleNamespace(messages=SimpleNamespace(create=lambda **kw: SimpleNamespace(
            content=[SimpleNamespace(type="text", text='{"answer": "water"}')], usage=usage, model="claude-haiku-5-5", stop_reason="end_turn")))
        out = reading.ask(ClaudePlayer(model="claude-haiku-5-5", client=bad), item)
        self.assertIsNone(out["answer"])
        self.assertIn("not an option", out["error"])

    def test_the_emergency_stop_sends_no_more_questions_and_scoring_counts_unusable_as_wrong(self):
        class Costly:
            provider, model = "none", "stand-in"
        with tempfile.TemporaryDirectory() as tmp:
            out = Path(tmp) / "answers-Costly.jsonl"
            with mock.patch.object(reading, "ask", side_effect=lambda p, i: {"id": i["id"], "answer": i["options"][0],
                                                                              "error": None, "usage": {}, "cost_usd": 1.0}):
                summary = reading.run(self.items, Costly(), out, parallel=1, estimate=1.0, hard_max=1.5)
            self.assertTrue(summary["stopped"])
            self.assertEqual(summary["asked"], 2)  # the second answer passed the stop; nothing after it was sent
            # Questions go by option set (the schema is part of the cached prefix): the first item's set comes first.
            sent = [json.loads(line)["id"] for line in out.read_text().splitlines()]
            same = [i["id"] for i in self.items if i["options"] == self.items[0]["options"]]
            self.assertEqual(sent, same[:2])
            table = reading.score(self.items, [out])
            self.assertIn(f"| Costly | {self.items[0]['type']} | 2 |", table)


if __name__ == "__main__":
    unittest.main()
