"""The Python half of a game played in the browser, on the site's Play page.

What a model reads and how its answer becomes a move come from the study's own modules, loaded unchanged:
prompt.py (the locked prompt v1.2), claude.py and openai_compat.py (each provider's request and the parsing of its
answer), seats.py and pricing.py (counters, cost estimates and the log's checkpoints). This module only strings them
together the way run.py's run_episode does for a turn-mode game, one call at a time, because in the page the engine runs
in JavaScript and the model is called from JavaScript, which holds the visitor's API key. No key ever reaches Python.

Each call takes and returns JSON text, so the observations Python reads are exactly the engine's JSON, as when the
Python client reads them from the Node process.
"""

from __future__ import annotations

import json
import sys
import types
from dataclasses import asdict, replace
from typing import Any


def _stand_in_sdks() -> None:
    """claude.py and openai_compat.py import their SDK inside the call only to name the errors they retry on. The page
    does its own retrying and hands over a finished answer, so modules with those names are all that's needed."""
    for name, errors in (("anthropic", ("APIStatusError", "RateLimitError")), ("openai", ("RateLimitError",))):
        if name not in sys.modules:
            module = types.ModuleType(name)
            for error in errors:
                setattr(module, error, type(error, (Exception,), {}))
            sys.modules[name] = module


_stand_in_sdks()

from battle_city_bench.llm import pricing  # noqa: E402
from battle_city_bench.llm.claude import ClaudePlayer, Decision  # noqa: E402
from battle_city_bench.llm.openai_compat import OpenAIPlayer  # noqa: E402
from battle_city_bench.llm.prompt import Labels, build_rules, describe_outcome, render_turn, to_env_action  # noqa: E402
from battle_city_bench.llm.seats import MAX_CONSECUTIVE_INVALID, Seat, cost_field, episode_summary, known_cost, state_of  # noqa: E402

PROMPT_VERSION = "1.2"


def _ns(value: Any) -> Any:
    """JSON as the SDKs' response objects look to the players: attributes instead of keys, all the way down."""
    if isinstance(value, dict):
        return types.SimpleNamespace(**{key: _ns(item) for key, item in value.items()})
    if isinstance(value, list):
        return [_ns(item) for item in value]
    return value


def anthropic_response(data: dict[str, Any]) -> Any:
    """A Messages API answer as the Anthropic SDK returns it (fields the API may leave out read as None)."""
    usage = {"input_tokens": None, "output_tokens": None, **(data.get("usage") or {})}
    return types.SimpleNamespace(**{"stop_reason": None, "stop_details": None, "model": None,
                                    **{k: _ns(v) for k, v in data.items() if k not in ("usage", "content")},
                                    "usage": _ns(usage), "content": _ns(data.get("content") or [])})


# The fields of the OpenAI SDK's ChatCompletionMessage; anything else a server adds lands in its model_extra.
MESSAGE_FIELDS = ("content", "refusal", "role", "annotations", "audio", "function_call", "tool_calls")


def openai_response(data: dict[str, Any]) -> Any:
    """A Chat Completions answer as the OpenAI SDK returns it, extra message fields (a router's reasoning) in model_extra."""
    choices = []
    for choice in data.get("choices") or []:
        message = choice.get("message") or {}
        fields = {name: _ns(message.get(name)) for name in MESSAGE_FIELDS}
        extra = {k: v for k, v in message.items() if k not in MESSAGE_FIELDS}
        choices.append(types.SimpleNamespace(finish_reason=choice.get("finish_reason"),
                                             message=types.SimpleNamespace(**fields, model_extra=extra)))
    usage = data.get("usage")
    if usage is not None:
        usage = _ns({"prompt_tokens": None, "completion_tokens": None, **usage})
    return types.SimpleNamespace(model=data.get("model"), choices=choices, usage=usage)


class _Answered:
    """Stands in for an SDK client: its create() returns the answer the page has already fetched."""

    def __init__(self) -> None:
        self.answer: Any = None
        self.messages = self
        self.beta = self
        self.chat = self
        self.completions = self

    def create(self, **kwargs: Any) -> Any:
        return self.answer


def make_player(spec: dict[str, Any]) -> Any:
    """A player as players.py makes one from a [p1] or [p2] table, but on an already-answered client."""
    options = spec.get("options") or {}
    if spec["provider"] == "anthropic":
        effort = options.get("effort", "medium")
        return ClaudePlayer(model=spec["model"], effort=None if effort == "default" else effort,
                            fallbacks={"auto": None, "on": True, "off": False}[options.get("fallbacks", "auto")],
                            thinking_summary=bool(options.get("thinking_summary", False)), client=_Answered())
    if spec["provider"] == "openai":
        return OpenAIPlayer(model=spec["model"], json_mode=options.get("json_mode", "schema"), params=options.get("params"),
                            client=_Answered())
    raise ValueError(f"the page can't play provider {spec['provider']!r}")


def _turn_part(seat: Seat, prompt: str | None, decision: Decision, action: dict[str, Any], outcome: str) -> dict[str, Any]:
    """One model's half of a turn record (run.py _turn_part)."""
    return {**({"prompt": prompt} if prompt is not None else {}), "decision": asdict(decision), "action": action,
            "outcome": outcome, **cost_field(seat)}


class Game:
    """One turn-mode game on prompt v1.2: one model alone, or two models as teammates. Driven by the page:

        start(observation) -> ask() -> request(slot) and answer(slot, ...) per model -> actions()
        -> the engine's step -> after(step) -> ask() ...  -> summary()
    """

    def __init__(self, setup: str) -> None:
        s = json.loads(setup)
        self.stage, self.seed = str(s["stage"]), int(s["seed"])
        self.decision_ticks = int(s.get("decision_ticks", 30))
        self.max_seconds = float(s.get("max_seconds", 180))
        self.max_cost_usd = None if s.get("max_cost_usd") is None else float(s["max_cost_usd"])
        self.max_turns = None if s.get("max_turns") is None else int(s["max_turns"])
        self.log_prompts = bool(s.get("log_prompts", True))
        # List prices for models the study's price table doesn't have under the name a provider serves them by.
        for name, price in (s.get("prices") or {}).items():
            pricing.PRICES.setdefault(name, {k: float(v) for k, v in price.items()})
        specs = s["players"]
        if len(specs) not in (1, 2):
            raise ValueError("a game has one model, or two as teammates")
        self.models = [make_player(spec) for spec in specs]
        self.options = [spec.get("options") or {} for spec in specs]
        two = len(self.models) == 2
        self.players = ["agent", "agent"] if two else ["agent"]
        self.seats = [Seat(slot, model, build_rules(self.decision_ticks, two_players=two, slot=slot, turn_lookahead=False,
                                                    v13=False, eagle_hints=True))
                      for slot, model in enumerate(self.models)]
        self.config_extra = s.get("config") or {}
        self.labels = Labels()  # shared, so an enemy has the same letter in both players' prompts
        self.turn = 0
        self.obs: dict[str, Any] | None = None
        self.prompts: list[str] = []
        self.decisions: list[Decision | None] = [None] * len(self.seats)
        self.actions_now: list[dict[str, Any]] = []
        self.result: str | None = None
        self.api_error: str | None = None

    # --- what the engine and the log need first -----------------------------------------------------------------------

    def reset_options(self) -> str:
        """The options the Python client passes to the engine's reset() for this game (env.py BattleCityEnv.reset)."""
        return json.dumps({"stage": self.stage, "seed": self.seed, "players": self.players,
                           "ticksPerStep": self.decision_ticks, "maxTicks": int(self.max_seconds * 60), "text": False})

    def config_line(self) -> str:
        """The log's first line (run_episode's config record)."""
        player = self.models[0]
        p2 = self.models[1] if len(self.models) == 2 else None
        extra = {"options": self.options[0], **({"p2_options": self.options[1]} if p2 is not None else {}),
                 **self.config_extra}
        return json.dumps({"type": "config", "mode": "turn", "provider": getattr(player, "provider", None),
                           "model": player.model,
                           **({"p2": {"provider": getattr(p2, "provider", None), "model": p2.model}} if p2 is not None else {}),
                           "stage": self.stage, "seed": self.seed, "players": self.players,
                           "decision_ticks": self.decision_ticks, "max_seconds": self.max_seconds, "assist": True,
                           **extra, "system": self.seats[0].rules,
                           **({"p2_system": self.seats[1].rules} if len(self.seats) == 2 else {})})

    def rules(self) -> str:
        return json.dumps([seat.rules for seat in self.seats])

    def start(self, observation: str) -> None:
        self.obs = json.loads(observation)

    # --- one turn ------------------------------------------------------------------------------------------------------

    def ask(self) -> str:
        """The next turn's text for each model (a JSON list), from the state the game is in."""
        self.turn += 1
        self.prompts = [render_turn(self.obs, self.turn, seat.memory, self.labels, self.decision_ticks, self.max_seconds,
                                    True, slot=seat.slot, deaths=seat.deaths, turn_lookahead=False, v13=False,
                                    eagle_hints=True, still_warning=True)
                        for seat in self.seats]
        self.decisions = [None] * len(self.seats)
        return json.dumps(self.prompts)

    def request(self, slot: int) -> str:
        """What the study's player would send for this turn: the request's body, and the headers the SDK makes of it."""
        seat = self.seats[slot]
        body = seat.player.request(seat.rules, self.prompts[slot])
        headers: dict[str, str] = {}
        betas = body.pop("betas", None)
        if betas:
            headers["anthropic-beta"] = ",".join(betas)  # the Anthropic SDK sends betas as this header
        body.update(body.pop("extra_body", None) or {})  # the OpenAI SDK merges extra_body into the body
        return json.dumps({"body": body, "headers": headers})

    def answer(self, slot: int, response: str, latency_s: float, retries: int = 0) -> str:
        """The provider's answer for one model, made into a decision by the study's own player code (its decide())."""
        seat = self.seats[slot]
        data = json.loads(response)
        seat.player.client.answer = anthropic_response(data) if seat.player.provider == "anthropic" else openai_response(data)
        decision = seat.player.decide(seat.rules, self.prompts[slot])
        # decide() timed a call that had already happened; the page timed the real one, and did any retrying.
        decision = replace(decision, latency_s=round(float(latency_s), 3), retries=decision.retries + int(retries))
        self.decisions[slot] = decision
        return json.dumps(asdict(decision))

    def fail(self, slot: int, message: str) -> str:
        """A model could not be reached: the game ends with an error record, as run_episode writes it."""
        self.api_error = f"{self.seats[slot].name}: {message}"
        self.result = "error"
        return json.dumps({"type": "error", "turn": self.turn, "player": slot, "error": self.api_error})

    def stop(self) -> None:
        """The visitor stopped the game (or a cap did) before the next turn's answers were used."""
        self.result = self.result or "stopped"

    def actions(self) -> str:
        """The answers as the engine's actions (a JSON list in slot order); each answer is counted."""
        if any(d is None for d in self.decisions):
            raise RuntimeError("every model must answer before the turn can be played")
        self.actions_now = [to_env_action(d.move or "stop", bool(d.fire), d.cells, d.then_face) for d in self.decisions]
        for seat, decision in zip(self.seats, self.decisions):
            seat.count(decision)
        return json.dumps(self.actions_now)

    def after(self, step: str) -> str:
        """The engine's step result: what each model is told happened, its memory, the turn's log line, and whether the
        game is over (run_episode's checks, in its order)."""
        r = json.loads(step)
        next_obs, reward, info = r["observation"], r["reward"], r["info"]
        obs = self.obs
        parts, outcomes = [], []
        for seat, decision, action, prompt in zip(self.seats, self.decisions, self.actions_now, self.prompts):
            move, fire = decision.move or "stop", bool(decision.fire)
            outcome = describe_outcome(obs, next_obs, move, fire, info, slot=seat.slot, cells=decision.cells,
                                       then_face=decision.then_face)
            if decision.error:
                outcome = f"YOUR REPLY WAS UNUSABLE ({decision.error}), so you stood still; {outcome}"
            seat.memory.record(self.turn, move, fire, decision.plan or seat.memory.plan, outcome, decision.cells,
                               decision.then_face)
            seat.deaths += info["events"][seat.slot]["deaths"]
            parts.append(_turn_part(seat, prompt if self.log_prompts else None, decision, action, outcome))
            outcomes.append(outcome)
        record = {"type": "turn", "turn": self.turn, "tick": obs["tick"], **parts[0], "reward": reward,
                  "result": info["result"], "after": state_of(next_obs)}
        if len(parts) == 2:
            record["p2"] = parts[1]
            record["actions"] = self.actions_now
        self.obs = next_obs
        if r["terminated"] or r["truncated"]:
            self.result = info["result"]
        elif any(seat.invalid_streak >= MAX_CONSECUTIVE_INVALID for seat in self.seats):
            self.result = "invalid"
        elif self.max_cost_usd is not None and known_cost(self.seats) >= self.max_cost_usd:
            self.result = "cost_limit"
        elif self.max_turns is not None and self.turn >= self.max_turns:
            self.result = "turn_limit"
        return json.dumps({"line": json.dumps(record), "done": self.result is not None, "result": self.result,
                           "outcomes": outcomes, "spent": known_cost(self.seats), "costs": [seat.cost for seat in self.seats]})

    def summary(self, wall_seconds: float) -> str:
        """The log's last line (run_episode's summary)."""
        obs = self.obs
        return json.dumps(episode_summary(
            self.seats, obs, mode="turn", stage=self.stage, seed=self.seed, players=self.players,
            decision_ticks=self.decision_ticks, assist=True, result=self.result, won=self.result == "won",
            game_seconds=round(obs["tick"] / 60, 1), wall_seconds=round(float(wall_seconds), 1), api_error=self.api_error))
