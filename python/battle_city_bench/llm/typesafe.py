"""Calls a TypeSafe System One model (Jev) once per turn.

Jev is not a chat model: it writes no text, only answers typed questions about a state, a choice
among named options (with probabilities) or a yes/no probability (docs.typesafe.ai, 2026-11-02). So
it gets the same rules and turn text as every other player, without the rules' JSON answer format,
and four questions whose options are exactly what an answer can say: the move, whether to fire, the
drive distance (from a fixed list, or until the next answer) and the way to face when the drive
ends. It writes no plan, so it has no memory between turns beyond the last turns the prompt lists.
Standard library only; the key is read from TYPESAFE_API_KEY.
"""

from __future__ import annotations

import json
import os
import time
import urllib.error
import urllib.request
from typing import Any

from .claude import RATE_LIMIT_PAUSES_S, REQUEST_TIMEOUT_S, Decision, parse_reply
from .prompt import DIRECTIONS, MOVES

DEFAULT_URL = "https://api.typesafe.ai"
DEFAULT_MODEL = "jev-1.14.0"  # an exact version, not the jev-latest alias, so a run names what it used
# Short pauses first (as the SDKs back off), then the long rate-limit pauses the other players use.
RETRY_PAUSES_S = (0.5, 1, 2, 4, 8) + RATE_LIMIT_PAUSES_S
RETRY_STATUS = {429, 500, 502, 503, 504, 529}
KEEP_DRIVING = "until_next_answer"
# Drive distances Jev can choose: half cells up to 6, then whole cells, then every 2 to the map's far side.
CELLS = [x / 2 for x in range(1, 13)] + [7.0, 8.0, 9.0, 10.0] + [float(x) for x in range(12, 25, 2)]
NO_TURN = "none"

MOVE_TEXT = {
    "up": "drive up (toward row 0)", "down": "drive down", "left": "drive left (toward col 0)", "right": "drive right",
    "face_up": "turn in place to face up, without driving", "face_down": "turn in place to face down, without driving",
    "face_left": "turn in place to face left, without driving", "face_right": "turn in place to face right, without driving",
    "stop": "stay where you are",
}


def rules_for_jev(system: str) -> str:
    """The rules without the JSON answer format (Jev answers typed questions instead); the rest is unchanged."""
    head, sep, tail = system.partition("\nYOUR ANSWER\n")
    if not sep:
        return system
    kept = [line for line in tail.splitlines() if line.startswith("- Never fire")]
    return head + "\nYOUR ANSWER\nAnswer the questions about this turn." + "".join("\n" + line for line in kept)


def questions() -> dict[str, Any]:
    return {
        "move": {"type": "choice", "instructions": "Which move should your tank make now (YOUR ACTION in the rules)?",
                 "criteria": {m: MOVE_TEXT[m] for m in MOVES}},
        "fire": {"type": "noul",
                 "instructions": "Should your tank fire: shoot straight ahead, in the direction it faces after this move, "
                                 "whenever its gun can fire while the order lasts?",
                 "criteria": {"true": "fire", "false": "hold fire"}},
        "cells": {"type": "choice",
                  "instructions": "If the move drives (up, down, left or right): how many cells to drive before stopping. "
                                  f"{KEEP_DRIVING} keeps driving until your next answer. Ignored for other moves.",
                  "criteria": {KEEP_DRIVING: "keep driving until the next answer", **{f"{c:g}": None for c in CELLS}}},
        "then_face": {"type": "choice",
                      "instructions": "If the move drives a set number of cells: which way to turn when the drive ends. "
                                      f"{NO_TURN} keeps facing the way it drove. Ignored otherwise.",
                      "criteria": {NO_TURN: "don't turn", **{d: f"turn to face {d}" for d in DIRECTIONS}}},
    }


class TypeSafePlayer:
    provider = "typesafe"

    def __init__(self, model: str = DEFAULT_MODEL, base_url: str | None = None,
                 api_key_env: str = "TYPESAFE_API_KEY") -> None:
        self.model = model
        self.url = (base_url or DEFAULT_URL).rstrip("/") + "/v1/systemone"
        self.key = os.environ.get(api_key_env, "")

    def request(self, system: str, user: str) -> dict[str, Any]:
        return {"model": self.model, "state": {"rules": rules_for_jev(system), "turn": user}, "questions": questions()}

    def _post(self, body: dict[str, Any]) -> tuple[dict[str, Any], int]:
        """The response body, and how many times the request was retried."""
        data = json.dumps(body).encode("utf-8")
        headers = {"Authorization": f"Bearer {self.key}", "Content-Type": "application/json"}
        for retries, pause in enumerate(RETRY_PAUSES_S):
            try:
                req = urllib.request.Request(self.url, data=data, headers=headers, method="POST")
                with urllib.request.urlopen(req, timeout=REQUEST_TIMEOUT_S) as response:
                    return json.loads(response.read()), retries
            except urllib.error.HTTPError as error:
                with error:
                    detail = error.read().decode("utf-8", "replace")[:300]
                if error.code not in RETRY_STATUS:
                    raise RuntimeError(f"TypeSafe API error {error.code}: {detail}") from error
            except (urllib.error.URLError, TimeoutError, ConnectionError):
                pass  # a network failure or timeout: retry
            time.sleep(pause)
        raise RuntimeError(f"TypeSafe API: no answer after {len(RETRY_PAUSES_S)} retries")

    def decide(self, system: str, user: str) -> Decision:
        started = time.monotonic()
        body, retries = self._post(self.request(system, user))
        latency = time.monotonic() - started
        usage = body.get("usage") or {}
        meta = {
            "model": body.get("model"),
            "usage": {"input_tokens": usage.get("input_tokens", 0), "output_tokens": usage.get("output_tokens", 0),
                      "cache_read_input_tokens": 0, "cache_creation_input_tokens": 0},
            "latency_s": round(latency, 3),
            "retries": retries,
        }
        answers = body.get("answers") or {}
        raw = json.dumps(answers)
        try:
            move = answers["move"]["choice"]
            cells = answers["cells"]["choice"]
            face = answers["then_face"]["choice"]
            reply = {"plan": "", "move": move, "fire": answers["fire"]["noul"] >= 0.5,
                     "cells": None if cells == KEEP_DRIVING else float(cells), "then_face": None if face == NO_TURN else face}
        except (KeyError, TypeError, ValueError) as error:
            return Decision(None, None, "", error=f"answers missing or malformed ({error})", raw=raw, **meta)
        try:
            move, fire, plan, cells, then_face = parse_reply(json.dumps(reply))
        except ValueError as error:
            return Decision(None, None, "", error=str(error), raw=raw, **meta)
        return Decision(move, fire, plan, raw=raw, cells=cells, then_face=then_face, **meta)
