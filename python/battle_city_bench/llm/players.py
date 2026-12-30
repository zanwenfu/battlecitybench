"""Which model drives a tank: one place that turns a player setting into a player object.

To add a provider, write a class with `model` and `decide(system, user) -> Decision` (see
claude.py and openai_compat.py), then add it to PROVIDERS, PROVIDER_OPTIONS and
missing_key_message below. To offer it in the launcher, add it to env/viewer/settings.ts and setup.ts.
"""

from __future__ import annotations

import os
from dataclasses import dataclass, field
from pathlib import Path
from typing import Any, Callable

from .claude import DEFAULT_MODEL, ClaudePlayer

# Settings each provider accepts besides provider and model.
PROVIDER_OPTIONS = {
    "anthropic": {"effort", "fallbacks", "thinking_summary", "base_url", "api_key_env"},
    "openai": {"base_url", "api_key_env", "json_mode", "params", "cache_rules"},
    "typesafe": {"base_url", "api_key_env"},
    # Claude through the Claude Code command line and a subscription (claude_cli.py): the token file and the program
    # are named by environment variables, so no path or secret enters a config or a log.
    "claude-cli": {"effort"},
}
DEFAULT_MODELS = {"anthropic": DEFAULT_MODEL, "typesafe": "jev-1.14.0", "claude-cli": "claude-haiku-5-5"}


@dataclass
class PlayerSpec:
    """One LLM player as configured: a provider, a model, and that provider's options."""

    provider: str = "anthropic"
    model: str | None = None
    options: dict[str, Any] = field(default_factory=dict)

    def resolved_model(self) -> str:
        model = self.model or DEFAULT_MODELS.get(self.provider)
        if not model:
            raise ValueError(f'provider "{self.provider}" needs a model, e.g. model = "your-model-id"')
        return model


def _anthropic(spec: PlayerSpec) -> ClaudePlayer:
    o = spec.options
    effort = o.get("effort", "medium")
    fallbacks = {"auto": None, "on": True, "off": False}[o.get("fallbacks", "auto")]
    return ClaudePlayer(
        model=spec.resolved_model(),
        effort=None if effort == "default" else effort,
        fallbacks=fallbacks,
        thinking_summary=bool(o.get("thinking_summary", False)),
        base_url=o.get("base_url"),
        api_key_env=o.get("api_key_env"),
    )


def _openai(spec: PlayerSpec):
    from .openai_compat import OpenAIPlayer

    o = spec.options
    return OpenAIPlayer(
        model=spec.resolved_model(),
        base_url=o.get("base_url"),
        api_key_env=o.get("api_key_env", "OPENAI_API_KEY"),
        json_mode=o.get("json_mode", "schema"),
        params=o.get("params"),
        cache_rules=o.get("cache_rules", False),
    )


def _typesafe(spec: PlayerSpec):
    from .typesafe import TypeSafePlayer

    o = spec.options
    return TypeSafePlayer(model=spec.resolved_model(), base_url=o.get("base_url"),
                          api_key_env=o.get("api_key_env", "TYPESAFE_API_KEY"))


def _claude_cli(spec: PlayerSpec):
    from .claude_cli import ClaudeCLIPlayer

    effort = spec.options.get("effort", "medium")
    return ClaudeCLIPlayer(model=spec.resolved_model(), effort=None if effort == "default" else effort)


PROVIDERS: dict[str, Callable[[PlayerSpec], Any]] = {"anthropic": _anthropic, "openai": _openai, "typesafe": _typesafe,
                                                    "claude-cli": _claude_cli}


def validate(spec: PlayerSpec) -> None:
    if spec.provider not in PROVIDERS:
        raise ValueError(f'unknown provider "{spec.provider}"; available: {", ".join(sorted(PROVIDERS))}')
    unknown = set(spec.options) - PROVIDER_OPTIONS[spec.provider]
    if unknown:
        allowed = ", ".join(sorted(PROVIDER_OPTIONS[spec.provider]))
        raise ValueError(f'provider "{spec.provider}" has no option(s) {", ".join(sorted(unknown))}; it accepts: {allowed}')
    spec.resolved_model()
    if spec.provider == "anthropic" and spec.options.get("fallbacks", "auto") not in ("auto", "on", "off"):
        raise ValueError('fallbacks must be "auto", "on" or "off"')


def make_player(spec: PlayerSpec):
    validate(spec)
    return PROVIDERS[spec.provider](spec)


def missing_key_message(spec: PlayerSpec) -> str | None:
    """Why this player can't authenticate, or None if a key (or a no-key setup) is in place."""
    if spec.provider == "anthropic":
        if spec.options.get("api_key_env"):
            env = spec.options["api_key_env"]
            return None if os.environ.get(env) else f"No key found in {env}: set it."
        if os.environ.get("ANTHROPIC_API_KEY") or os.environ.get("ANTHROPIC_AUTH_TOKEN"):
            return None
        # The SDK can also use an `ant auth login` profile, which lives under ~/.config/anthropic.
        if (Path.home() / ".config" / "anthropic").exists():
            return None
        return "No Anthropic API key found: set ANTHROPIC_API_KEY (or run `ant auth login`)."
    if spec.provider == "openai":
        env = spec.options.get("api_key_env", "OPENAI_API_KEY")
        if not env or os.environ.get(env):
            return None
        return f"No key found in {env}: set it, or set api_key_env = \"\" for a local server that needs no key."
    if spec.provider == "typesafe":
        env = spec.options.get("api_key_env", "TYPESAFE_API_KEY")
        return None if os.environ.get(env) else f"No TypeSafe API key found: set {env}."
    if spec.provider == "claude-cli":
        # With CLAUDE_CLI_TOKEN_FILE the subscription token comes from that file; without it, the command line's own login.
        named = os.environ.get("CLAUDE_CLI_TOKEN_FILE")
        if named and not (Path(named).expanduser().is_file() and Path(named).expanduser().stat().st_size > 0):
            return "CLAUDE_CLI_TOKEN_FILE names no token file (or an empty one)."
        return None
    return None
