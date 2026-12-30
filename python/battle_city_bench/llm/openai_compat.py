"""Calls an OpenAI model, or any server with an OpenAI-compatible Chat Completions API, once per turn.

The same prompt and answer format as the Claude player, so results compare directly. Compatible
servers include local runtimes (Ollama, vLLM, LM Studio) and hosted routers; point base_url at
them. Requires the OpenAI SDK (pip install -e "python[llm]").
"""

from __future__ import annotations

import hashlib
import json
import os
import time
from typing import Any

from .claude import RATE_LIMIT_PAUSES_S, REQUEST_TIMEOUT_S, Decision, call_counting_retries, parse_reply
from .prompt import RESPONSE_SCHEMA

JSON_MODES = ("schema", "object", "none")
# A short-lived key that is replaced while games run (17 Nov 2026: a Bedrock key made from an `aws login` sign-in lasts
# only as long as its 15-minute credentials): when the variable <api_key_env>_FILE names a file, the key is read from it
# before every request, and a request the server refuses as unauthorized is retried after these pauses, reading the
# file again each time, before the error ends the game.
KEY_FILE_SUFFIX = "_FILE"
AUTH_RETRY_PAUSES_S = (10, 20, 30, 30, 30)


def extract_json_object(text: str) -> str:
    """The outermost {...} in a reply, for servers that don't enforce JSON (code fences, chatter around it)."""
    start, end = text.find("{"), text.rfind("}")
    return text[start : end + 1] if start != -1 and end > start else text


class OpenAIPlayer:
    provider = "openai"

    def __init__(
        self,
        model: str,
        base_url: str | None = None,
        api_key_env: str = "OPENAI_API_KEY",
        json_mode: str = "schema",
        params: dict[str, Any] | None = None,
        cache_rules: bool = False,
        client: Any = None,
    ) -> None:
        """
        json_mode: "schema" enforces the answer schema (OpenAI and servers that support it),
        "object" asks only for some JSON object, "none" relies on the prompt and extracts the JSON.
        params: extra Chat Completions arguments, e.g. {"reasoning_effort": "medium"}.
        api_key_env: the environment variable holding the key; "" for local servers that need none.
        cache_rules: Amazon Bedrock's explicit prompt caching, for GPT-5.6 and later: the rules are written to the cache
        once and read from it from then on. Without it Bedrock bills every request's whole input as a cache write that
        no later request can read, because each turn differs. The text the model sees is the same either way.
        """
        if json_mode not in JSON_MODES:
            raise ValueError(f"json_mode must be one of {JSON_MODES}, got {json_mode!r}")
        self.key_file = os.environ.get(api_key_env + KEY_FILE_SUFFIX) if api_key_env else None
        if client is None:
            from openai import OpenAI

            # The SDK insists on some key; local servers ignore it.
            key = self._read_key() if self.key_file else os.environ.get(api_key_env) if api_key_env else "not-needed"
            client = OpenAI(api_key=key, base_url=base_url, max_retries=5, timeout=REQUEST_TIMEOUT_S)
        self.client = client
        self.model = model
        self.json_mode = json_mode
        self.params = dict(params or {})
        self.cache_rules = cache_rules
        self.schema: dict[str, Any] = RESPONSE_SCHEMA  # prompt 1.2-talk sets the format with a message

    def request(self, system: str, user: str) -> dict[str, Any]:
        kwargs: dict[str, Any] = {
            "model": self.model,
            "messages": [{"role": "system", "content": system}, {"role": "user", "content": user}],
            **self.params,
        }
        if self.cache_rules:
            kwargs["messages"][0]["content"] = [{"type": "text", "text": system, "prompt_cache_breakpoint": {"mode": "explicit"}}]
            kwargs["extra_body"] = {"prompt_cache_options": {"mode": "explicit"},
                                    "prompt_cache_key": "battle-city-" + hashlib.sha256(system.encode()).hexdigest()[:16]}
        if self.json_mode == "schema":
            kwargs["response_format"] = {
                "type": "json_schema",
                "json_schema": {"name": "battle_city_action", "schema": self.schema, "strict": True},
            }
        elif self.json_mode == "object":
            kwargs["response_format"] = {"type": "json_object"}
        return kwargs

    def _read_key(self) -> str:
        with open(self.key_file, encoding="utf-8") as f:
            return f.read().strip()

    def _fresh_key(self) -> None:
        """With a key file: use the key it holds now (it is replaced while games run)."""
        if self.key_file:
            key = self._read_key()
            if key and key != getattr(self.client, "api_key", key):
                self.client.api_key = key

    def _create(self, kwargs: dict[str, Any]) -> tuple[Any, int]:
        """The request, retried after RATE_LIMIT_PAUSES_S while the provider says it is over its token-rate limit, and,
        with a key file, after AUTH_RETRY_PAUSES_S while it refuses the key; and how many retries it took in all."""
        from openai import AuthenticationError, RateLimitError

        waited = 0
        refused = 0
        while True:
            self._fresh_key()
            try:
                response, retries = call_counting_retries(self.client.chat.completions, kwargs)
                return response, retries + waited
            except RateLimitError:
                if waited >= len(RATE_LIMIT_PAUSES_S):
                    raise
                time.sleep(RATE_LIMIT_PAUSES_S[waited])
                waited += 1
            except AuthenticationError:
                if not self.key_file or refused >= len(AUTH_RETRY_PAUSES_S):
                    raise
                time.sleep(AUTH_RETRY_PAUSES_S[refused])
                refused += 1
                waited += 1

    def decide(self, system: str, user: str) -> Decision:
        started = time.monotonic()
        response, retries = self._create(self.request(system, user))
        latency = time.monotonic() - started

        usage = response.usage
        details = getattr(usage, "prompt_tokens_details", None) if usage else None
        cached = (getattr(details, "cached_tokens", 0) or 0) if details else 0
        written = (getattr(details, "cache_write_tokens", 0) or 0) if details else 0
        choice = response.choices[0]
        message = choice.message
        # Some compatible servers return the model's reasoning alongside the answer.
        extra = getattr(message, "model_extra", None) or {}
        meta = {
            "stop_reason": choice.finish_reason,
            "model": response.model,
            "usage": {
                # Same meaning as the Claude player's fields: uncached input, output, cache reads, cache writes.
                "input_tokens": ((usage.prompt_tokens or 0) - cached - written) if usage else 0,
                "output_tokens": (usage.completion_tokens or 0) if usage else 0,
                "cache_read_input_tokens": cached,
                "cache_creation_input_tokens": written,
            },
            "latency_s": round(latency, 3),
            "retries": retries,
            "thinking": extra.get("reasoning_content") or extra.get("reasoning") or None,
        }
        if getattr(message, "refusal", None):
            return Decision(None, None, "", error=f"refusal ({message.refusal})", **meta)
        text = message.content or ""
        if choice.finish_reason == "length":
            return Decision(None, None, "", error="hit the token limit before answering", raw=text, **meta)
        try:
            move, fire, plan, cells, then_face = parse_reply(text if self.json_mode == "schema" else extract_json_object(text))
        except ValueError as error:
            return Decision(None, None, "", error=str(error), raw=text, **meta)
        return Decision(move, fire, plan, raw=text, cells=cells, then_face=then_face, **meta)
