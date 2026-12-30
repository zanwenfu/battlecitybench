"""The models the launcher offers, and their prices, for showing and capping what a run costs.

Prices are US dollars per million tokens on each provider's own API: Claude models from Anthropic's
model table (2026-10), gpt-6-luna from OpenAI's pricing page (standard tier, prompts up to 272K tokens,
read 2026-11-02; "cache_write" is its 30-minute write rate). They are estimates for display and for the spending cap; the bill is what the provider
charges. A model that isn't listed has no known price, so its cost shows as unknown and the
spending cap can't stop it (use the answer limit instead).
"""

from __future__ import annotations

from typing import Any

# input, output, cache reads, and 5-minute cache writes (1.25x input). Haiku 5.5's rates hold for
# prompts up to 100K tokens; a turn here is about 3K.
PRICES: dict[str, dict[str, float]] = {
    "claude-haiku-5-5": {"input": 0.10, "output": 0.50, "cache_read": 0.01, "cache_write": 0.125},
    "claude-sonnet-5-5": {"input": 2.00, "output": 10.00, "cache_read": 0.20, "cache_write": 2.50},
    "claude-opus-5-5": {"input": 4.00, "output": 20.00, "cache_read": 0.20, "cache_write": 5.00},
    "claude-fable-5-1": {"input": 10.00, "output": 50.00, "cache_read": 0.25, "cache_write": 12.50},
    "gpt-6-luna": {"input": 0.10, "output": 0.50, "cache_read": 0.01, "cache_write": 0.125},
    # The same model through Amazon Bedrock's OpenAI-compatible endpoint (global inference profile), at the same
    # list prices (as Bedrock users of this account record them, 2026-11-02).
    "global.openai.gpt-6-luna": {"input": 0.10, "output": 0.50, "cache_read": 0.01, "cache_write": 0.125},
    # gpt-6.1-sol: OpenAI's price page (user screenshot, 2026-11-02) $2 in, $10 out, $0.10 cached, $2.50 30-minute write;
    # on Bedrock the global profile matches it and the us. profile is 10% more (this account's AWS bill, 2026-11-05).
    # By default Bedrock bills all the input of GPT-5.6 and later as 30-minute writes; openai_compat.py logs them as such.
    "global.openai.gpt-6.1-sol": {"input": 2.00, "output": 10.00, "cache_read": 0.10, "cache_write": 2.50},
    "us.openai.gpt-6.1-sol": {"input": 2.20, "output": 11.00, "cache_read": 0.11, "cache_write": 2.75},
    # Grok 4.7, Bedrock global profile: $2 in, $6 out, $0.50 cache reads (AWS model card via third-party listings,
    # 2026-11-02); no cache-write price is listed, so input price is assumed.
    "global.xai.grok-4.7": {"input": 2.00, "output": 6.00, "cache_read": 0.50, "cache_write": 2.00},
    # GLM 5 on Bedrock (on-demand): $1.20 in, $3.20 out (this account's AWS bill, 2026-11-05; no caching seen).
    "zai.glm-5": {"input": 1.20, "output": 3.20, "cache_read": 1.20, "cache_write": 1.20},
    # TypeSafe Jev (docs.typesafe.ai/models, 2026-11-02): $42 per billion input tokens; output tokens are free.
    "jev-1.14.0": {"input": 0.042, "output": 0.0, "cache_read": 0.042, "cache_write": 0.042},
    "jev-1.13.0": {"input": 0.042, "output": 0.0, "cache_read": 0.042, "cache_write": 0.042},
}

# What the launcher's model menu lists, cheapest first. Other providers take a typed-in model id.
CATALOG: list[dict[str, Any]] = [
    {"provider": "anthropic", "model": "claude-haiku-5-5", "label": "Claude Haiku 5.5", "note": "Cheapest and fastest"},
    {"provider": "anthropic", "model": "claude-sonnet-5-5", "label": "Claude Sonnet 5.5", "note": "Balanced"},
    {"provider": "anthropic", "model": "claude-opus-5-5", "label": "Claude Opus 5.5", "note": "Strong, slower"},
    {"provider": "anthropic", "model": "claude-fable-5-1", "label": "Claude Fable 5.1", "note": "Most capable, most expensive"},
]


def price_of(model: str | None) -> dict[str, float] | None:
    """The price table entry for a model id, also for a served id with a suffix (e.g. a dated snapshot)."""
    if not model:
        return None
    return next((p for name, p in PRICES.items() if model == name or model.startswith(name + "-")), None)


def answer_cost(model: str | None, usage: dict[str, int], fallback_model: str | None = None) -> float | None:
    """Estimated dollars for one answer, from its token usage; None when the model's price is unknown.

    `model` is the model that served the answer (a refusal fallback can differ from the one asked);
    `fallback_model` is the one that was asked, used when the served id isn't priced.
    """
    price = price_of(model) or price_of(fallback_model)
    if price is None:
        return None
    return (usage.get("input_tokens", 0) * price["input"]
            + usage.get("output_tokens", 0) * price["output"]
            + usage.get("cache_read_input_tokens", 0) * price["cache_read"]
            + usage.get("cache_creation_input_tokens", 0) * price["cache_write"]) / 1_000_000
