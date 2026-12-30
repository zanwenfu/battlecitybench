"""A fake model provider for testing the Play page end to end without any real key or real model.

It answers like Anthropic's Messages API (POST /v1/messages) and OpenAI's Chat Completions API (POST /v1/chat/completions,
and OpenRouter's /api/v1/chat/completions) with canned JSON answers, over HTTPS with a self-signed certificate for the
providers' host names, so a browser told to resolve those names to this server (Chrome's --host-resolver-rules) runs
the page's real requests, CORS preflights included. It records every request (never a header's value, only whether the
key header held the expected test key) for the test to check.

    python3 test/fake_provider.py --port 8443 --cert cert.pem --key key.pem --log requests.jsonl --expect-key <test key>
"""

from __future__ import annotations

import argparse
import itertools
import json
import re
import ssl
import threading
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer

# A cycle of answers that exercises every kind of order: drives (whole turn, a set distance, then a turn), turns in place,
# firing, standing still, and one answer that isn't usable (an unknown move), as a model sometimes gives.
ANSWERS = [
    {"plan": "Drive up the open column to meet the enemies.", "move": "up", "fire": False, "cells": 2.0, "then_face": None},
    {"plan": "Shoot up the column.", "move": "face_up", "fire": True, "cells": None, "then_face": None},
    {"plan": "Line up from the left side.", "move": "left", "fire": True, "cells": 1.5, "then_face": "up"},
    {"plan": "Hunt to the right.", "move": "right", "fire": True, "cells": None, "then_face": None},
    {"plan": "Hold and shoot.", "move": "stop", "fire": True, "cells": None, "then_face": None},
    {"plan": "Back down toward the eagle.", "move": "down", "fire": False, "cells": 3.0, "then_face": "left"},
    {"plan": "Turn to face right and fire.", "move": "face_right", "fire": True, "cells": None, "then_face": None},
    {"plan": "Up again.", "move": "up", "fire": True, "cells": None, "then_face": None},
]
UNUSABLE = {"plan": "Jump over the wall.", "move": "jump", "fire": True, "cells": None, "then_face": None}


class State:
    def __init__(self, log_path: str, expect_key: str) -> None:
        self.lock = threading.Lock()
        self.log_path = log_path
        self.expect_key = expect_key
        self.counts: dict[str, itertools.count] = {}
        self.refused_once: set[str] = set()

    def next(self, host: str) -> int:
        with self.lock:
            return next(self.counts.setdefault(host, itertools.count()))

    def record(self, entry: dict) -> None:
        with self.lock, open(self.log_path, "a", encoding="utf-8") as f:
            f.write(json.dumps(entry) + "\n")


TURN = re.compile(r"TURN (\d+) - game time [\d.]+ s of at most \d+ s - stage (\d+)")
SLOT = re.compile(r"YOU \(P([12])\)")


def answer_for(body: dict) -> tuple[dict, str]:
    """The answer for this turn of this game, chosen from the turn, the map and the player named in the text the model
    reads, so a game gets the same answers however many requests came before it or in which order two arrived."""
    messages = body.get("messages") or [{}]
    text = messages[-1].get("content") or ""
    text = text if isinstance(text, str) else json.dumps(text)
    found, slot = TURN.search(text), SLOT.search(text)
    turn, stage = (int(found.group(1)), int(found.group(2))) if found else (0, 0)
    player = int(slot.group(1)) if slot else 1
    where = f"stage {stage} turn {turn} P{player}"
    if turn > 0 and turn % 29 == 0:
        return UNUSABLE, where
    return ANSWERS[(turn + 3 * stage + 5 * (player - 1)) % len(ANSWERS)], where


class Handler(BaseHTTPRequestHandler):
    server_version = "fake-provider"
    state: State

    def log_message(self, format: str, *args) -> None:  # quiet
        pass

    def cors(self) -> None:
        self.send_header("access-control-allow-origin", "*")
        self.send_header("access-control-expose-headers", "*")

    def do_OPTIONS(self) -> None:
        host = (self.headers.get("host") or "").split(":")[0]
        self.state.record({"host": host, "method": "OPTIONS", "path": self.path,
                           "requested_headers": self.headers.get("access-control-request-headers"),
                           "origin": self.headers.get("origin")})
        self.send_response(204)
        self.cors()
        self.send_header("access-control-allow-methods", "POST, OPTIONS")
        self.send_header("access-control-allow-headers", self.headers.get("access-control-request-headers") or "*")
        self.send_header("access-control-max-age", "600")
        self.end_headers()

    def do_POST(self) -> None:
        host = (self.headers.get("host") or "").split(":")[0]
        body = json.loads(self.rfile.read(int(self.headers.get("content-length") or 0)) or b"{}")
        anthropic = host == "api.anthropic.com" and self.path == "/v1/messages"
        openai = (host == "api.openai.com" and self.path == "/v1/chat/completions") or (
            host == "openrouter.ai" and self.path == "/api/v1/chat/completions")
        key_header = self.headers.get("x-api-key") if anthropic else (self.headers.get("authorization") or "").removeprefix("Bearer ")
        entry = {
            "host": host, "method": "POST", "path": self.path, "origin": self.headers.get("origin"),
            "header_names": sorted(k.lower() for k in self.headers.keys()),
            "key_ok": key_header == self.state.expect_key,
            "key_in_body": self.state.expect_key in json.dumps(body),
            "cookie": self.headers.get("cookie") is not None, "referer": self.headers.get("referer") is not None,
            "anthropic_beta": self.headers.get("anthropic-beta"), "browser_access": self.headers.get("anthropic-dangerous-direct-browser-access"),
            "anthropic_version": self.headers.get("anthropic-version"),
            "model": body.get("model"), "body_keys": sorted(body),
            "settings": {k: body.get(k) for k in ("max_tokens", "thinking", "fallbacks", "reasoning_effort",
                                                   "max_completion_tokens") if k in body},
            "output_format": ((body.get("output_config") or {}).get("format") or {}).get("type"),
            "effort": (body.get("output_config") or {}).get("effort"),
            "response_format": (body.get("response_format") or {}).get("type"),
            "system_cached": isinstance(body.get("system"), list) and bool(body["system"][0].get("cache_control")),
        }
        if not (anthropic or openai) or not entry["key_ok"]:
            entry["status"] = 404 if not (anthropic or openai) else 401
            self.state.record(entry)
            self.send_response(entry["status"])
            self.cors()
            self.send_header("content-type", "application/json")
            self.end_headers()
            self.wfile.write(json.dumps({"type": "error", "error": {"type": "authentication_error", "message": "invalid key"}}).encode())
            return
        n = self.state.next(host)
        if n == 3 and host not in self.state.refused_once:
            # Once per host: "too busy", so the page's retrying runs too.
            self.state.refused_once.add(host)
            entry["status"] = 429
            self.state.record(entry)
            self.send_response(429)
            self.cors()
            self.send_header("retry-after", "1")
            self.send_header("content-type", "application/json")
            self.end_headers()
            self.wfile.write(b'{"type":"error","error":{"type":"rate_limit_error","message":"slow down"}}')
            return
        answer, where = answer_for(body)
        text = json.dumps(answer)
        if anthropic:
            content = ([{"type": "thinking", "thinking": f"Reasoning summary {n}: the enemies come down column 12.", "signature": "x"}]
                       if body.get("thinking") else []) + [{"type": "text", "text": text}]
            reply = {"id": f"msg_{n}", "type": "message", "role": "assistant", "model": body.get("model"), "content": content,
                     "stop_reason": "end_turn", "stop_sequence": None,
                     "usage": {"input_tokens": 1300, "output_tokens": 420, "cache_read_input_tokens": 5600 if n else 0,
                               "cache_creation_input_tokens": 0 if n else 5600}}
        else:
            reply = {"id": f"chatcmpl-{n}", "object": "chat.completion", "model": body.get("model"),
                     "choices": [{"index": 0, "finish_reason": "stop", "message": {"role": "assistant", "content": text}}],
                     "usage": {"prompt_tokens": 6900, "completion_tokens": 300, "total_tokens": 7200,
                               "prompt_tokens_details": {"cached_tokens": 5600 if n else 0}}}
        entry["status"] = 200
        entry["answer"] = where
        self.state.record(entry)
        payload = json.dumps(reply).encode()
        self.send_response(200)
        self.cors()
        self.send_header("content-type", "application/json")
        self.send_header("content-length", str(len(payload)))
        self.end_headers()
        self.wfile.write(payload)


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--port", type=int, required=True)
    parser.add_argument("--cert", required=True)
    parser.add_argument("--key", required=True)
    parser.add_argument("--log", required=True)
    parser.add_argument("--expect-key", required=True)
    args = parser.parse_args()
    Handler.state = State(args.log, args.expect_key)
    server = ThreadingHTTPServer(("127.0.0.1", args.port), Handler)
    context = ssl.SSLContext(ssl.PROTOCOL_TLS_SERVER)
    context.load_cert_chain(args.cert, args.key)
    # The handshake happens in each request's own thread, so one slow client never holds up the others.
    server.socket = context.wrap_socket(server.socket, server_side=True, do_handshake_on_connect=False)
    print(f"fake provider on https://127.0.0.1:{args.port}", flush=True)
    server.serve_forever()


if __name__ == "__main__":
    main()
