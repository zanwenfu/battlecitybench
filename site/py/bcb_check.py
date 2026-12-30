"""For the identity check only (site/test/identity.ts): a provider's answer rebuilt from a logged decision, so a saved game
can be played again through the page's pipeline with the model's logged answers in place of the model."""

from __future__ import annotations

import json
import re
from typing import Any


def logged_response(provider: str, decision: str) -> str:
    """The JSON a provider would have sent for this logged decision: the same text, stop reason, model and token counts."""
    d = json.loads(decision)
    usage = d.get("usage") or {}
    error = d.get("error") or ""
    if provider == "anthropic":
        content = []
        if d.get("thinking"):
            content.append({"type": "thinking", "thinking": d["thinking"], "signature": ""})
        refusal = re.fullmatch(r"refusal \((.*)\)", error)
        if not refusal:
            content.append({"type": "text", "text": d.get("raw", "")})
        data: dict[str, Any] = {"type": "message", "role": "assistant", "model": d.get("model"),
                                "stop_reason": d.get("stop_reason"), "content": content, "usage": dict(usage)}
        if refusal:
            data["stop_details"] = {"category": None if refusal.group(1) == "None" else refusal.group(1)}
        if d.get("fallback"):
            data["usage"]["iterations"] = [{"type": "fallback_message"}]
        return json.dumps(data)
    cached = usage.get("cache_read_input_tokens", 0)
    written = usage.get("cache_creation_input_tokens", 0)
    message: dict[str, Any] = {"role": "assistant", "content": d.get("raw", "")}
    refusal = re.fullmatch(r"refusal \((.*)\)", error)
    if refusal:
        message = {"role": "assistant", "content": None, "refusal": refusal.group(1)}
    if d.get("thinking"):
        message["reasoning_content"] = d["thinking"]
    return json.dumps({"model": d.get("model"),
                       "choices": [{"index": 0, "finish_reason": d.get("stop_reason"), "message": message}],
                       "usage": {"prompt_tokens": usage.get("input_tokens", 0) + cached + written,
                                 "completion_tokens": usage.get("output_tokens", 0),
                                 "prompt_tokens_details": {"cached_tokens": cached, "cache_write_tokens": written}}})
