"""The TypeSafe (Jev) player against a local fake server: the request it sends, how answers become a move, retries,
errors, and its price. No key or network needed."""

import json
import os
import threading
import unittest
from http.server import BaseHTTPRequestHandler, HTTPServer
from unittest import mock

from battle_city_bench.llm import typesafe
from battle_city_bench.llm.players import PlayerSpec, make_player, missing_key_message
from battle_city_bench.llm.pricing import answer_cost
from battle_city_bench.llm.prompt import MOVES, build_rules


def answers(move="down", fire=0.7, cells="1.5", face="left"):
    return {"move": {"type": "choice", "choice": move, "confidence": 0.9, "probabilities": {move: 0.9}},
            "fire": {"type": "noul", "noul": fire},
            "cells": {"type": "choice", "choice": cells, "confidence": 0.5, "probabilities": {cells: 0.5}},
            "then_face": {"type": "choice", "choice": face, "confidence": 0.8, "probabilities": {face: 0.8}}}


class FakeTypeSafe:
    """Answers each POST with the next scripted (status, body)."""

    def __init__(self, replies):
        self.replies, self.requests = list(replies), []
        fake = self

        class Handler(BaseHTTPRequestHandler):
            def log_message(self, *args):
                pass

            def do_POST(self):
                body = json.loads(self.rfile.read(int(self.headers["Content-Length"])))
                fake.requests.append((self.path, self.headers.get("Authorization"), body))
                status, reply = fake.replies.pop(0)
                data = json.dumps(reply).encode()
                self.send_response(status)
                self.send_header("Content-Type", "application/json")
                self.send_header("Content-Length", str(len(data)))
                self.end_headers()
                self.wfile.write(data)

        self.server = HTTPServer(("127.0.0.1", 0), Handler)
        threading.Thread(target=self.server.serve_forever, daemon=True).start()
        self.url = f"http://127.0.0.1:{self.server.server_port}"

    def close(self):
        self.server.shutdown()
        self.server.server_close()


def ok(a):
    return 200, {"model": "jev-1.14.0", "answers": a, "usage": {"input_tokens": 5000, "output_tokens": 40}}


class TypeSafePlayerTest(unittest.TestCase):
    def player(self, fake):
        with mock.patch.dict(os.environ, {"TYPESAFE_API_KEY": "test-key-not-real"}):
            return typesafe.TypeSafePlayer(base_url=fake.url)

    def test_request_and_answer(self):
        fake = FakeTypeSafe([ok(answers())])
        try:
            rules = build_rules(30)
            d = self.player(fake).decide(rules, "TURN 1 ...")
        finally:
            fake.close()
        path, auth, body = fake.requests[0]
        self.assertEqual((path, auth, body["model"]), ("/v1/systemone", "Bearer test-key-not-real", "jev-1.14.0"))
        # The same rules, without the JSON answer format, which Jev can't write; the eagle rule stays.
        self.assertNotIn("Reply with a JSON object", body["state"]["rules"])
        self.assertIn("Never fire in a direction whose line of fire hits your eagle", body["state"]["rules"])
        self.assertTrue(body["state"]["rules"].startswith(rules.split("\nYOUR ANSWER\n")[0]))
        self.assertEqual(body["state"]["turn"], "TURN 1 ...")
        q = body["questions"]
        self.assertEqual({k: v["type"] for k, v in q.items()}, {"move": "choice", "fire": "noul", "cells": "choice", "then_face": "choice"})
        self.assertEqual(list(q["move"]["criteria"]), MOVES)
        self.assertEqual((d.move, d.fire, d.plan, d.cells, d.then_face, d.error), ("down", True, "", 1.5, "left", None))
        self.assertEqual((d.usage["input_tokens"], d.retries, d.model), (5000, 0, "jev-1.14.0"))

    def test_keep_driving_and_turns_only_after_a_set_distance(self):
        fake = FakeTypeSafe([ok(answers("up", 0.2, typesafe.KEEP_DRIVING, "right")), ok(answers("stop", 0.9, "3", "up"))])
        try:
            p = self.player(fake)
            a, b = p.decide("R", "T"), p.decide("R", "T")
        finally:
            fake.close()
        self.assertEqual((a.move, a.fire, a.cells, a.then_face), ("up", False, None, None))
        self.assertEqual((b.move, b.fire, b.cells, b.then_face), ("stop", True, None, None))

    def test_retries_errors_and_malformed_answers(self):
        fake = FakeTypeSafe([(429, {"detail": "slow down"}), (529, {"detail": "busy"}), ok(answers()),
                             ok({"move": {"type": "choice", "choice": "jump"}}), (401, {"detail": "bad key"})])
        try:
            p = self.player(fake)
            with mock.patch("battle_city_bench.llm.typesafe.time.sleep") as sleep:
                d = p.decide("R", "T")
            self.assertEqual((d.move, d.retries), ("down", 2))
            self.assertEqual([c.args[0] for c in sleep.call_args_list], [0.5, 1])
            bad = p.decide("R", "T")
            self.assertIsNone(bad.move)
            self.assertIn("malformed", bad.error)
            with self.assertRaisesRegex(RuntimeError, "401"):
                p.decide("R", "T")
        finally:
            fake.close()

    def test_config_key_check_and_price(self):
        spec = PlayerSpec(provider="typesafe")
        with mock.patch.dict(os.environ, {}, clear=True):
            self.assertIn("TYPESAFE_API_KEY", missing_key_message(spec))
        with mock.patch.dict(os.environ, {"TYPESAFE_API_KEY": "test-key-not-real"}):
            self.assertIsNone(missing_key_message(spec))
            self.assertEqual(make_player(spec).model, "jev-1.14.0")
        with self.assertRaises(ValueError):
            make_player(PlayerSpec(provider="typesafe", options={"effort": "high"}))
        # $42 per billion input tokens, output free.
        self.assertAlmostEqual(answer_cost("jev-1.14.0", {"input_tokens": 1_000_000, "output_tokens": 500}), 0.042)


if __name__ == "__main__":
    unittest.main()
