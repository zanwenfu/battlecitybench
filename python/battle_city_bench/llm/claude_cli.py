"""Claude through the Claude Code command line, signed in to a Claude subscription: no API key is used.

Used for some Claude Haiku 5.5 team games of the talk test (14 Nov 2026), run on a compute cluster with the sign-in
token in a private file (`CLAUDE_CLI_TOKEN_FILE`). These games are not pooled with games played through the API.

Each answer is one `claude -p` call:
- in safe mode: no CLAUDE.md, memory, skills, plugins, hooks or MCP servers;
- with the rules as the whole system prompt, no tools, the answer format as a JSON schema, and no saved session;
- from an empty working folder.

Measured on 14 Nov:
- Claude Code adds a fixed amount around every request: 419 tokens around a 15-token prompt, 498 more with a JSON
  schema (it asks for the answer through a structured-output tool).
- One game turn read 7,536 tokens this way, against 6,921 through the Messages API.
- Both arms of a test must therefore run through this player; its games are not to be pooled with API games.

The call can only use the subscription:
- every API-key variable is removed from its environment;
- the subscription token comes from the file named by CLAUDE_CLI_TOKEN_FILE (never logged; nothing about it is
  stored). Without that variable, the command line's own login is used (the laptop's).

CLAUDE_CLI_PATH names the `claude` program (default: the one on PATH, else ~/.local/bin/claude).
"""

from __future__ import annotations

import json
import os
import shutil
import subprocess
import tempfile
import time
from pathlib import Path
from typing import Any

from .claude import RATE_LIMIT_PAUSES_S, Decision, parse_reply
from .prompt import RESPONSE_SCHEMA

DEFAULT_CLI_MODEL = "claude-haiku-5-5"
# Variables that would make the command line use an API key or another provider instead of the subscription.
KEY_VARIABLES = ("ANTHROPIC_API_KEY", "ANTHROPIC_AUTH_TOKEN", "ANTHROPIC_BASE_URL", "CLAUDE_CODE_USE_BEDROCK",
                 "CLAUDE_CODE_USE_VERTEX", "CLAUDE_CODE_USE_FOUNDRY", "ANTHROPIC_BEDROCK_BASE_URL",
                 "AWS_BEARER_TOKEN_BEDROCK")
# A call that takes longer than this is abandoned and tried again (the slowest of 2,679 API Haiku answers took 40 s).
CALL_TIMEOUT_S = 180.0
# Waiting out the subscription's usage limit: turn mode waits for every answer, so a pause changes no result.
LIMIT_PAUSE_S = 900.0
LIMIT_WAIT_MAX_S = 8 * 3600.0


def _cli_path() -> str:
    named = os.environ.get("CLAUDE_CLI_PATH")
    if named:
        return named
    found = shutil.which("claude")
    if found:
        return found
    return str(Path.home() / ".local" / "bin" / "claude")


def call_environment(base: dict[str, str] | None = None, token_file: str | None = None) -> dict[str, str]:
    """The environment for one call: no API-key variables, no outer Claude Code session's variables, and the
    subscription token from token_file when one is named."""
    env = {k: v for k, v in (os.environ if base is None else base).items()
           if k not in KEY_VARIABLES and not k.startswith("CLAUDE_CODE_") and k not in ("CLAUDECODE", "CLAUDE_EFFORT", "CLAUDE_PID")}
    if token_file:
        token = Path(token_file).expanduser().read_text().strip()
        if not token:
            raise ValueError("the token file named by CLAUDE_CLI_TOKEN_FILE is empty")
        env["CLAUDE_CODE_OAUTH_TOKEN"] = token
    return env


def _is_limit(output: dict[str, Any]) -> bool:
    """A refusal for rate or usage limits, which waiting cures."""
    status = output.get("api_error_status")
    text = str(output.get("result") or "").lower()
    return status in (429, 529) or "usage limit" in text or "rate limit" in text or "overloaded" in text


class ClaudeCLIPlayer:
    provider = "claude-cli"

    def __init__(self, model: str = DEFAULT_CLI_MODEL, effort: str | None = "medium",
                 runner: Any = None, sleep: Any = None) -> None:
        self.model = model
        self.effort = effort
        self.schema: dict[str, Any] = RESPONSE_SCHEMA  # the talk test sets the format with a message
        self.parse = parse_reply  # prompt 1.2-joint sets the parse of a two-tank answer
        self.cli = _cli_path()
        self.token_file = os.environ.get("CLAUDE_CLI_TOKEN_FILE") or None
        self._run = runner or subprocess.run  # tests pass a fake
        self._sleep = sleep or time.sleep
        self._dir = Path(tempfile.mkdtemp(prefix="claude-cli-"))
        (self._dir / "work").mkdir()
        self._system_files: dict[str, Path] = {}

    def _system_file(self, system: str) -> Path:
        path = self._system_files.get(system)
        if path is None:
            path = self._dir / f"system-{len(self._system_files)}.txt"
            path.write_text(system, encoding="utf-8")
            self._system_files[system] = path
        return path

    def command(self, system: str) -> list[str]:
        return ([self.cli, "-p", "--safe-mode", "--model", self.model]
                + (["--effort", self.effort] if self.effort else [])
                + ["--tools", "", "--system-prompt-file", str(self._system_file(system)),
                   "--json-schema", json.dumps(self.schema), "--no-session-persistence", "--output-format", "json"])

    def _call(self, system: str, user: str) -> tuple[dict[str, Any] | None, str | None, float, int]:
        """One answer, waiting out limits. Returns (output, error, seconds, retries)."""
        env = call_environment(token_file=self.token_file)
        retries, waited = 0, 0.0
        while True:
            started = time.monotonic()
            try:
                done = self._run(self.command(system), input=user, capture_output=True, text=True,
                                 timeout=CALL_TIMEOUT_S, cwd=str(self._dir / "work"), env=env)
            except subprocess.TimeoutExpired:
                output, error = None, f"no answer within {CALL_TIMEOUT_S:.0f} s"
            else:
                try:
                    output = json.loads(done.stdout)
                    error = None
                except json.JSONDecodeError:
                    # stderr is not kept: nothing the command line prints is stored
                    output, error = None, f"the command line gave no JSON (exit code {done.returncode})"
            seconds = time.monotonic() - started
            if output is not None and not output.get("is_error") and output.get("subtype") == "success":
                return output, None, seconds, retries
            limited = output is not None and _is_limit(output)
            if output is not None and error is None:
                error = f"the command line reported an error: {str(output.get('result') or output.get('subtype'))[:200]}"
            if retries < len(RATE_LIMIT_PAUSES_S) and not limited:
                pause = RATE_LIMIT_PAUSES_S[retries]
            elif limited and waited < LIMIT_WAIT_MAX_S:
                pause = LIMIT_PAUSE_S if retries >= len(RATE_LIMIT_PAUSES_S) else RATE_LIMIT_PAUSES_S[retries]
            else:
                return output, error, seconds, retries
            self._sleep(pause)
            waited += pause
            retries += 1

    def decide(self, system: str, user: str) -> Decision:
        output, error, seconds, retries = self._call(system, user)
        if output is None or error is not None:
            return Decision(None, None, "", error=error or "no answer", latency_s=round(seconds, 3), retries=retries)
        usage = output.get("usage") or {}
        models = list((output.get("modelUsage") or {}).keys())
        structured = output.get("structured_output")
        text = json.dumps(structured) if structured is not None else str(output.get("result") or "")
        meta = {
            "stop_reason": output.get("stop_reason"),
            "model": models[0] if models else self.model,
            "usage": {
                "input_tokens": usage.get("input_tokens") or 0,
                "output_tokens": usage.get("output_tokens") or 0,
                "cache_read_input_tokens": usage.get("cache_read_input_tokens") or 0,
                "cache_creation_input_tokens": usage.get("cache_creation_input_tokens") or 0,
            },
            "latency_s": round(seconds, 3),
            "retries": retries,
        }
        try:
            move, fire, plan, cells, then_face = self.parse(text)
        except ValueError as problem:
            return Decision(None, None, "", error=str(problem), raw=text, **meta)
        return Decision(move, fire, plan, raw=text, cells=cells, then_face=then_face, **meta)
