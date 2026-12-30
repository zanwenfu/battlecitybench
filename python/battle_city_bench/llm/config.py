"""Run settings from a TOML file and the command line. Command-line values win over the file.

    [run]
    mode = "turn"             # or "realtime": the game keeps running while the model thinks
    stage = "1"
    max_turns = 50

    [p1]                      # the LLM player
    provider = "anthropic"    # or "openai" (also any OpenAI-compatible server)
    model = "claude-opus-5-5"
    effort = "medium"

    [p2]                      # optional teammate: the game's built-in AI...
    provider = "autopilot"    # ...or a second LLM, configured like [p1]

See configs/ for complete examples.
"""

from __future__ import annotations

from dataclasses import dataclass, field
from pathlib import Path
from typing import Any

try:
    import tomllib
except ModuleNotFoundError:  # Python 3.10
    import tomli as tomllib

from .players import PROVIDER_OPTIONS, PlayerSpec, validate
from .versus import VERSUS_PROMPTS

MODES = ("turn", "realtime")
PROMPT_VERSIONS = ("1.2", "1.3", "1.3b", "1.2-nohints", "1.2-noadvice", "1.2-ammo", "1.2-ammo2", "1.2-still", "1.2-hurt", "1.2-still2",
                   "1.2-talk", "1.2-joint")
# The limited-bullets rule's prompts; "1.2-ammo2" also fires at most one bullet an answer.
AMMO_VERSIONS = ("1.2-ammo", "1.2-ammo2")
# The two rules that make a habit wrong (2026-11-08): standing still costs a life, and power-ups hurt.
RULE_VERSIONS = ("1.2-still", "1.2-hurt", "1.2-still2")
# "1.2-still2" (the user's yes, 2026-11-08 evening): 1.2-still whose turn line shows only the count ("Standing still: 2.5 s
# of 3 s."), without "If your tank doesn't move, it is destroyed in ...", which works as a warning at the moment of choice.
V13_VERSIONS = ("1.3", "1.3b")  # the versions with v1.3's additions (and its look-ahead)
WHILE_THINKING = ("hold", "stop")

RUN_DEFAULTS: dict[str, Any] = {
    "mode": "turn",
    "speed": 1.0,
    "while_thinking": "hold",
    "stage": "1",
    "seed": 0,
    "decision_ticks": 12,
    "max_seconds": 180.0,
    "max_turns": None,
    "max_cost_usd": None,
    "assist": True,
    "log_prompts": True,
    # Turn mode: COULD LINE UP WITH YOU SOON for the player's own tank (v1.3a, on trial). Off is prompt v1.2.
    "turn_lookahead": False,
    # Turn mode: "1.3" (on trial) adds the look-ahead above plus TOO CLOSE, ice slides, the eagle's guard posts and
    # the own-goal warning; "1.3b" is "1.3" without the guard posts and the own-goal warning. "1.2" is the locked prompt.
    # "1.2-nohints" (the hint study, 2026-11-04) is v1.2 without the engine-computed hints, in the turns and the rules.
    # "1.2-noadvice" (the real-time advice test, 2026-11-06) is real-time v1.2 without the advice against standing still
    # and against firing without a target.
    # "1.2-ammo" (the limited-bullets rule, built 2026-11-08; the user's yes to it) is turn-mode v1.2 with the rule
    # stated: the player has `ammo` bullets for the whole stage, and the stage ends once the last one is gone.
    # "1.2-ammo2" (the user's yes, 2026-11-08) is "1.2-ammo" with each answer firing at most one bullet (env fireOnce).
    # "1.2-still" and "1.2-hurt" (built 2026-11-08; "1.2-still" run on the user's yes, 8 Nov ~7 pm ET; "1.2-hurt" not run, by the user's decision) are turn-mode v1.2 with a rule stated:
    # a tank that stands still for 3 s is destroyed (env stillLimit), or a power-up that touches the tank destroys it and
    # gives nothing (env powerUpsHurt). One player, turn mode.
    "prompt_version": "1.2",
    # With prompt_version "1.2-ammo" or "1.2-ammo2": the bullets the player has for the whole stage (env ammo).
    "ammo": None,
    # Turn mode with two models ([p1] and [p2]): a duel (versus.py), no enemy tanks, each defending its own eagle.
    "versus": False,
    # With versus: "duel" (defend your eagle) or "collect" (the power-up race), and what a hit does in the race.
    "versus_game": "duel",
    "collect_hit": "respawn",
    # The duel's prompt: "versus-2" (results of 2026-11-03), "versus-3" (adds routes to the opponent's eagle) or
    # "versus-4" (adds when a shot at an eagle would hit it) or "versus-5" (versus-4 with drives under 0.05 cells given
    # to two places, never "0.0 cells"); versus-3 to versus-5 on trial.
    "versus_prompt": "versus-2",
    # With versus: the two sides exact mirror images where the engine is not (env versus.ts); off only to replay games as
    # they were played before 2026-11-03.
    "mirrored": True,
    # With mirrored: a power-up both tanks touch in the same frame goes to the tank on whose side it lies (env versus.ts);
    # off only to replay games as they were played before 2026-11-04.
    "fair_pickups": True,
}


@dataclass
class RunSettings:
    mode: str = "turn"
    speed: float = 1.0
    while_thinking: str = "hold"
    stage: str = "1"
    seed: int = 0
    decision_ticks: int = 12
    max_seconds: float = 180.0
    max_turns: int | None = None
    # Stop once the estimated spend reaches this many US dollars (models with a known price only).
    max_cost_usd: float | None = None
    assist: bool = True
    log_prompts: bool = True
    turn_lookahead: bool = False
    prompt_version: str = "1.2"
    ammo: int | None = None
    versus: bool = False
    versus_game: str = "duel"
    collect_hit: str = "respawn"
    versus_prompt: str = "versus-2"
    mirrored: bool = True
    fair_pickups: bool = True
    p1: PlayerSpec = field(default_factory=PlayerSpec)
    # P2: None (P1 plays alone), "autopilot" (the built-in AI), or "llm" (a second model, configured in p2).
    teammate: str | None = None
    p2: PlayerSpec | None = None

    @property
    def llm_specs(self) -> list[PlayerSpec]:
        """The LLM players in slot order: P1, then P2 when it is a model too."""
        return [self.p1] + ([self.p2] if self.p2 is not None else [])


def _player(table: dict[str, Any]) -> PlayerSpec:
    table = dict(table)
    return PlayerSpec(provider=table.pop("provider", "anthropic"), model=table.pop("model", None), options=table)


def load_settings(path: str | Path | None = None, overrides: dict[str, Any] | None = None) -> RunSettings:
    """Read the TOML file (if any), apply command-line overrides (None means "not given"), and validate."""
    data: dict[str, Any] = {}
    if path is not None:
        with open(path, "rb") as handle:
            data = tomllib.load(handle)
    unknown = set(data) - {"run", "p1", "p2"}
    if unknown:
        raise ValueError(f"unknown section(s) {sorted(unknown)} in {path}; use [run], [p1] and [p2]")
    run = {**RUN_DEFAULTS, **data.get("run", {})}
    bad = set(run) - set(RUN_DEFAULTS)
    if bad:
        raise ValueError(f"unknown [run] setting(s) {sorted(bad)}; known: {sorted(RUN_DEFAULTS)}")

    p1 = _player(data.get("p1", {}))
    teammate, p2 = None, None
    if "p2" in data:
        if data["p2"].get("provider") == "autopilot":
            if set(data["p2"]) != {"provider"}:
                raise ValueError('[p2] with provider = "autopilot" takes no other settings')
            teammate = "autopilot"
        else:
            teammate, p2 = "llm", _player(data["p2"])

    o = {k: v for k, v in (overrides or {}).items() if v is not None}
    for key in RUN_DEFAULTS:
        if key in o:
            run[key] = o[key]
    if "provider" in o and o["provider"] != p1.provider:
        # A different provider takes different options; the file's options were for the old one.
        p1 = PlayerSpec(provider=o["provider"])
    if "model" in o:
        p1.model = o["model"]
    for key in PROVIDER_OPTIONS.get(p1.provider, set()):
        if key in o:
            p1.options[key] = o[key]
    stray = {k for k in o if k in set().union(*PROVIDER_OPTIONS.values())} - PROVIDER_OPTIONS.get(p1.provider, set())
    if stray:
        raise ValueError(f'--{", --".join(sorted(k.replace("_", "-") for k in stray))} does not apply to provider "{p1.provider}"')
    if "teammate" in o:
        teammate, p2 = o["teammate"], None
    if o.get("p2_provider") == "autopilot":
        teammate, p2 = "autopilot", None
    elif "p2_provider" in o:
        if p2 is None or o["p2_provider"] != p2.provider:
            p2 = PlayerSpec(provider=o["p2_provider"])
        teammate = "llm"
    if "p2_model" in o:
        if p2 is None:
            raise ValueError("--p2-model needs P2 to be a model: set [p2] provider in the config or pass --p2-provider")
        p2.model = o["p2_model"]

    validate(p1)
    if p2 is not None:
        validate(p2)
    if str(run["prompt_version"]) not in PROMPT_VERSIONS:
        raise ValueError(f'prompt_version must be one of {", ".join(PROMPT_VERSIONS)}, not {run["prompt_version"]!r}')
    if run["prompt_version"] == "1.2-nohints" and (teammate or run["mode"] != "turn" or run["turn_lookahead"]):
        raise ValueError('prompt_version "1.2-nohints" is v1.2 without hints: one player, turn mode, no look-ahead')
    if run["prompt_version"] == "1.2-noadvice" and (teammate or run["mode"] != "realtime"):
        raise ValueError('prompt_version "1.2-noadvice" is real-time v1.2 without some advice: one player, real time')
    if run["prompt_version"] in AMMO_VERSIONS and (teammate or run["mode"] != "turn" or run["turn_lookahead"]
                                                   or not isinstance(run["ammo"], int) or run["ammo"] < 1):
        raise ValueError(f'prompt_version "{run["prompt_version"]}" is v1.2 with limited bullets: one player, turn mode, and ammo a whole number of 1 or more')
    if run["ammo"] is not None and run["prompt_version"] not in AMMO_VERSIONS:
        raise ValueError('ammo (limited bullets) needs prompt_version "1.2-ammo" or "1.2-ammo2", whose rules state it')
    if run["prompt_version"] in RULE_VERSIONS and (teammate or run["mode"] != "turn" or run["turn_lookahead"]):
        raise ValueError(f'prompt_version "{run["prompt_version"]}" is v1.2 with a rule of its own: one player, turn mode, no look-ahead')
    if run["prompt_version"] == "1.2-talk" and (teammate != "llm" or run["mode"] != "turn" or run["turn_lookahead"]
                                                 or run["versus"]):
        raise ValueError('prompt_version "1.2-talk" is v1.2 for two LLM teammates who talk: turn mode, an LLM in [p2], no look-ahead')
    if run["prompt_version"] == "1.2-joint" and (teammate or run["mode"] != "turn" or run["turn_lookahead"] or run["versus"]):
        raise ValueError('prompt_version "1.2-joint" is v1.2 for one model controlling both tanks: turn mode, no [p2], no look-ahead')
    if run["versus"] and (teammate != "llm" or run["mode"] != "turn"):
        raise ValueError("versus needs turn mode and a second model in [p2]")
    if run["versus_game"] not in ("duel", "collect") or run["collect_hit"] not in ("respawn", "freeze"):
        raise ValueError('versus_game must be "duel" or "collect", and collect_hit "respawn" or "freeze"')
    if run["versus_prompt"] not in VERSUS_PROMPTS:
        raise ValueError(f"versus_prompt must be one of {', '.join(VERSUS_PROMPTS)}")
    if run["mode"] not in MODES:
        raise ValueError(f'mode must be one of {", ".join(MODES)}, not {run["mode"]!r}')
    if run["while_thinking"] not in WHILE_THINKING:
        raise ValueError(f'while_thinking must be one of {", ".join(WHILE_THINKING)}, not {run["while_thinking"]!r}')
    speed = float(run["speed"])
    if not speed > 0:
        raise ValueError(f"speed must be greater than 0, not {run['speed']!r}")
    max_cost = None if run["max_cost_usd"] is None else float(run["max_cost_usd"])
    if max_cost is not None and not max_cost > 0:
        raise ValueError(f"max_cost_usd must be greater than 0, not {run['max_cost_usd']!r}")
    return RunSettings(
        mode=run["mode"],
        speed=speed,
        while_thinking=run["while_thinking"],
        stage=str(run["stage"]),
        seed=int(run["seed"]),
        decision_ticks=int(run["decision_ticks"]),
        max_seconds=float(run["max_seconds"]),
        max_turns=None if run["max_turns"] is None else int(run["max_turns"]),
        max_cost_usd=max_cost,
        assist=bool(run["assist"]),
        log_prompts=bool(run["log_prompts"]),
        turn_lookahead=bool(run["turn_lookahead"]),
        prompt_version=str(run["prompt_version"]),
        ammo=None if run["ammo"] is None else int(run["ammo"]),
        versus=bool(run["versus"]),
        versus_game=str(run["versus_game"]),
        collect_hit=str(run["collect_hit"]),
        versus_prompt=str(run["versus_prompt"]),
        mirrored=bool(run["mirrored"]),
        fair_pickups=bool(run["fair_pickups"]),
        p1=p1,
        teammate=teammate,
        p2=p2,
    )
