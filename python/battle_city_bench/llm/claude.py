"""Calls a Claude model once per turn and turns its reply into a validated decision.

Requires the Anthropic SDK (pip install -e "python[llm]") and credentials the SDK can find,
such as ANTHROPIC_API_KEY or an `ant auth login` profile.
"""

from __future__ import annotations

import json
import os
import time
from dataclasses import dataclass, field
from typing import Any

from .prompt import DIRECTIONS, MOVES, RESPONSE_SCHEMA

DEFAULT_MODEL = "claude-opus-5-5"
# Models that accept server-side refusal fallbacks in the "default" form on the Claude API.
FALLBACK_MODELS = {"claude-fable-5-1", "claude-opus-5-5", "claude-opus-5", "claude-sonnet-5-5"}
FALLBACK_BETA = "server-side-fallback-2026-07-01"
# Thinking counts toward max_tokens; the JSON answer itself is tiny.
MAX_TOKENS = 16_000
# An API key for all of an organization's workspaces must name one on every request. The SDK's
# credential profiles carry it, but a plain key doesn't, so it comes from this variable (the name
# the `ant` CLI uses), sent as the anthropic-workspace-id header.
WORKSPACE_ENV = "ANTHROPIC_WORKSPACE_ID"
# Amazon Bedrock's Anthropic Messages route takes the same request with a Bedrock API key and its own model id: the
# global cross-region profile, which AWS prices about 10% below the US-only profiles.
BEDROCK_PREFIX = "global.anthropic."


def wire_model(model: str, base_url: str | None) -> str:
    """The model id sent on the wire: Bedrock's id for a Bedrock endpoint, else the model as named."""
    return BEDROCK_PREFIX + model if base_url and "bedrock" in base_url else model


@dataclass
class Decision:
    """One model reply. move/fire are None when the reply was unusable (see error)."""

    move: str | None
    fire: bool | None
    plan: str
    error: str | None = None
    raw: str = ""
    stop_reason: str | None = None
    model: str | None = None
    fallback: bool = False
    usage: dict[str, int] = field(default_factory=dict)
    latency_s: float = 0.0
    thinking: str | None = None
    cells: float | None = None  # drive only this far (with a direction move); None drives the whole order
    then_face: str | None = None  # with a direction move and cells: turn this way when the drive ends
    retries: int = 0  # times the request was retried (rate limit, overload, network); in real time that wait counts as thinking


def parse_reply(text: str) -> tuple[str, bool, str, float | None, str | None]:
    """Validate a JSON reply against RESPONSE_SCHEMA; raises ValueError with a readable reason."""
    try:
        data = json.loads(text)
    except json.JSONDecodeError as error:
        raise ValueError(f"reply is not valid JSON: {error}") from error
    if not isinstance(data, dict):
        raise ValueError("reply is not a JSON object")
    move, fire, plan = data.get("move"), data.get("fire"), data.get("plan")
    if move not in MOVES:
        raise ValueError(f"move {move!r} is not one of {MOVES}")
    if not isinstance(fire, bool):
        raise ValueError(f"fire {fire!r} is not true or false")
    if not isinstance(plan, str):
        raise ValueError("plan is not a string")
    cells = data.get("cells")
    if cells is not None:
        if isinstance(cells, bool) or not isinstance(cells, (int, float)) or not cells > 0:
            raise ValueError(f"cells {cells!r} is not a positive number or null")
        if move not in DIRECTIONS:
            cells = None  # only a drive has a distance
    then_face = data.get("then_face")
    if then_face is not None:
        if then_face not in DIRECTIONS:
            raise ValueError(f"then_face {then_face!r} is not one of {DIRECTIONS} or null")
        if cells is None:
            then_face = None  # only a drive of a set distance ends in a turn
    return move, fire, plan.strip()[:500], None if cells is None else float(cells), then_face


Order = tuple[str, bool, float | None, str | None]  # move, fire, cells, then_face


def parse_joint_reply(text: str) -> tuple[str, Order, Order]:
    """Prompt 1.2-joint: validate {"plan", "p1": {order}, "p2": {order}}; each order is checked as parse_reply checks a
    one-tank answer. Returns (plan, P1's order, P2's order); raises ValueError with a readable reason."""
    try:
        data = json.loads(text)
    except json.JSONDecodeError as error:
        raise ValueError(f"reply is not valid JSON: {error}") from error
    if not isinstance(data, dict):
        raise ValueError("reply is not a JSON object")
    plan = data.get("plan")
    if not isinstance(plan, str):
        raise ValueError("plan is not a string")
    orders = []
    for key in ("p1", "p2"):
        order = data.get(key)
        if not isinstance(order, dict):
            raise ValueError(f"{key} is not a JSON object")
        try:
            move, fire, _, cells, then_face = parse_reply(json.dumps({**order, "plan": ""}))
        except ValueError as problem:
            raise ValueError(f"{key}: {problem}") from problem
        orders.append((move, fire, cells, then_face))
    return plan.strip()[:500], orders[0], orders[1]


def parse_joint_as_p1(text: str) -> tuple[str, bool, str, float | None, str | None]:
    """A player's parse for prompt 1.2-joint: usable only if both orders are; the decision carries the team's plan and
    P1's order, and the runner reads P2's from the same reply."""
    plan, (move, fire, cells, then_face), _ = parse_joint_reply(text)
    return move, fire, plan, cells, then_face


# Give up on a request after this long and retry it (the SDK's default is 10 minutes). The slowest of 2,679
# Haiku answers took 40 s; a connection broken by the computer sleeping hung a game for an hour.
REQUEST_TIMEOUT_S = 120.0
# Pauses before retrying a request the provider refused for its rate limit (429) or as overloaded (529). The SDK's own
# retries span seconds; a token-rate limit can need a minute or more. Turn mode waits for the answer, so a wait changes
# no result; in real time it counts as thinking time, like any slow answer.
RATE_LIMIT_PAUSES_S = (10, 20, 40, 60, 60, 60, 60)


def call_counting_retries(endpoint: Any, kwargs: dict[str, Any]) -> tuple[Any, int]:
    """endpoint.create(**kwargs), and how many times the SDK retried it. Test fakes have no raw-response view."""
    raw = getattr(endpoint, "with_raw_response", None)
    if raw is None:
        return endpoint.create(**kwargs), 0
    response = raw.create(**kwargs)
    return response.parse(), response.retries_taken


class ClaudePlayer:
    provider = "anthropic"

    def __init__(
        self,
        model: str = DEFAULT_MODEL,
        effort: str | None = "medium",
        fallbacks: bool | None = None,
        thinking_summary: bool = False,
        client: Any = None,
        base_url: str | None = None,
        api_key_env: str | None = None,
    ) -> None:
        if client is None:
            import anthropic

            if base_url:
                # Another endpoint for the same Messages API (Amazon Bedrock): its own key, no workspace header.
                client = anthropic.Anthropic(base_url=base_url, api_key=os.environ[api_key_env or "ANTHROPIC_API_KEY"],
                                             max_retries=5, timeout=REQUEST_TIMEOUT_S)
            else:
                workspace = os.environ.get(WORKSPACE_ENV)
                client = anthropic.Anthropic(
                    max_retries=5, timeout=REQUEST_TIMEOUT_S,
                    default_headers={"anthropic-workspace-id": workspace} if workspace else None,
                )
        self.client = client
        self.base_url = base_url
        self.model = model
        self.effort = effort
        # Bedrock's route refuses the fallbacks field (400, "Extra inputs are not permitted"), so "auto" leaves it off there.
        self.fallbacks = model in FALLBACK_MODELS and not base_url if fallbacks is None else fallbacks
        self.thinking_summary = thinking_summary

    def request(self, system: str, user: str) -> dict[str, Any]:
        """The Messages API arguments for one turn; the rules are a cached prefix shared by every turn."""
        output_config: dict[str, Any] = {"format": {"type": "json_schema", "schema": RESPONSE_SCHEMA}}
        if self.effort:
            output_config["effort"] = self.effort
        kwargs: dict[str, Any] = {
            "model": wire_model(self.model, self.base_url),
            "max_tokens": MAX_TOKENS,
            "system": [{"type": "text", "text": system, "cache_control": {"type": "ephemeral"}}],
            "messages": [{"role": "user", "content": user}],
            "output_config": output_config,
        }
        if self.thinking_summary:
            kwargs["thinking"] = {"type": "adaptive", "display": "summarized"}
        if self.fallbacks:
            kwargs["betas"] = [FALLBACK_BETA]
            kwargs["fallbacks"] = "default"
        return kwargs

    def _create(self, kwargs: dict[str, Any]) -> tuple[Any, int]:
        """The request, retried after RATE_LIMIT_PAUSES_S while the API says it is over its rate limit or overloaded;
        and how many retries it took in all."""
        import anthropic

        endpoint = self.client.beta.messages if self.fallbacks else self.client.messages
        for waited, pause in enumerate(RATE_LIMIT_PAUSES_S):
            try:
                response, retries = call_counting_retries(endpoint, kwargs)
                return response, retries + waited
            except anthropic.APIStatusError as error:
                if not isinstance(error, anthropic.RateLimitError) and getattr(error, "status_code", None) != 529:
                    raise
                time.sleep(pause)
        response, retries = call_counting_retries(endpoint, kwargs)
        return response, retries + len(RATE_LIMIT_PAUSES_S)

    def decide(self, system: str, user: str) -> Decision:
        kwargs = self.request(system, user)
        started = time.monotonic()
        response, retries = self._create(kwargs)
        latency = time.monotonic() - started

        usage = response.usage
        decision_meta = {
            "stop_reason": response.stop_reason,
            "model": response.model,
            "fallback": any(getattr(i, "type", None) == "fallback_message" for i in (getattr(usage, "iterations", None) or [])),
            "usage": {
                "input_tokens": usage.input_tokens or 0,
                "output_tokens": usage.output_tokens or 0,
                "cache_read_input_tokens": getattr(usage, "cache_read_input_tokens", 0) or 0,
                "cache_creation_input_tokens": getattr(usage, "cache_creation_input_tokens", 0) or 0,
            },
            "latency_s": round(latency, 3),
            "retries": retries,
            "thinking": "\n".join(b.thinking for b in response.content if b.type == "thinking" and b.thinking) or None,
        }
        if response.stop_reason == "refusal":
            details = getattr(response, "stop_details", None)
            category = getattr(details, "category", None) if details else None
            return Decision(None, None, "", error=f"refusal ({category})", **decision_meta)
        text = next((b.text for b in response.content if b.type == "text"), "")
        if response.stop_reason == "max_tokens":
            return Decision(None, None, "", error="hit max_tokens before answering", raw=text, **decision_meta)
        try:
            move, fire, plan, cells, then_face = parse_reply(text)
        except ValueError as error:
            return Decision(None, None, "", error=str(error), raw=text, **decision_meta)
        return Decision(move, fire, plan, raw=text, cells=cells, then_face=then_face, **decision_meta)
