"""Per-player bookkeeping shared by the turn and real-time loops.

A Seat is one LLM-controlled tank: its player slot (0 = P1, 1 = P2), the model behind it, its own
rules and memory, and its counters. Two seats never share anything the model sees: each model only
gets its own plans and outcomes, plus what is visible on the field.
"""

from __future__ import annotations

from dataclasses import dataclass, field
from typing import Any

from .pricing import answer_cost
from .prompt import Memory, my_tank

LEVELS = ("basic", "fast", "power", "armor")
TOKEN_KEYS = ("input_tokens", "output_tokens", "cache_read_input_tokens", "cache_creation_input_tokens")
# Stop an episode whose replies keep being unusable instead of letting it idle to the time limit.
MAX_CONSECUTIVE_INVALID = 5


def state_of(obs: dict[str, Any]) -> dict[str, Any]:
    """The checkpoint a log records and a replay compares: frame, tank positions and scores."""
    p1 = my_tank(obs, 0)
    state = {"tick": obs["tick"], "p1": None if p1 is None else [p1["x"], p1["y"]], "score": obs["players"][0]["score"]}
    if len(obs["players"]) == 2:
        p2 = my_tank(obs, 1)
        state["p2"] = None if p2 is None else [p2["x"], p2["y"]]
        state["p2_score"] = obs["players"][1]["score"]
    if obs.get("arena"):
        by_slot = {t["player"]: [t["x"], t["y"]] for t in obs["tanks"] if t.get("player") is not None}
        state["tanks"] = [by_slot.get(i) for i in range(len(obs["players"]))]
        state["kills"] = [sum(row) for row in obs["arena"]["kills"]]
    return state


def same_state(expected: dict[str, Any], actual: dict[str, Any]) -> bool:
    """Compare only what the log recorded, so logs written before P2 was checked still verify."""
    return all(actual.get(key) == value for key, value in expected.items())


def ask(player: Any, rules: str, prompt: str, holder: dict[str, Any]) -> None:
    """Call the model; the reply (or the exception) lands in holder. Runs in a background thread."""
    try:
        holder["decision"] = player.decide(rules, prompt)
    except Exception as error:  # noqa: BLE001 - reported by the loop that started the call
        holder["error"] = error


@dataclass
class Seat:
    slot: int
    player: Any
    rules: str
    memory: Memory = field(default_factory=Memory)
    turns: int = 0
    invalid_replies: int = 0
    refusals: int = 0
    fallback_turns: int = 0
    invalid_streak: int = 0
    deaths: int = 0
    tokens: dict[str, int] = field(default_factory=lambda: dict.fromkeys(TOKEN_KEYS, 0))
    latencies: list[float] = field(default_factory=list)
    # Estimated dollars so far, and for the latest answer; None once any answer's price is unknown.
    cost: float | None = 0.0
    last_cost: float | None = None

    @property
    def name(self) -> str:
        return f"P{self.slot + 1}"

    def count(self, decision: Any) -> None:
        """Add one answer to the counters."""
        self.turns += 1
        self.fallback_turns += decision.fallback
        self.latencies.append(decision.latency_s)
        for key in TOKEN_KEYS:
            self.tokens[key] += decision.usage.get(key, 0)
        self.last_cost = answer_cost(decision.model, decision.usage, self.player.model)
        self.cost = None if self.cost is None or self.last_cost is None else self.cost + self.last_cost
        if decision.error:
            self.invalid_replies += 1
            self.refusals += decision.error.startswith("refusal")
            self.invalid_streak += 1
        else:
            self.invalid_streak = 0

    def summary(self, obs: dict[str, Any]) -> dict[str, Any]:
        player = obs["players"][self.slot]
        return {
            "provider": getattr(self.player, "provider", None), "model": self.player.model,
            "score": player["score"], "kills": {level: player["kills"].get(level, 0) for level in LEVELS},
            "deaths": self.deaths, "turns": self.turns, "invalid_replies": self.invalid_replies,
            "refusals": self.refusals, "fallback_turns": self.fallback_turns, "tokens": self.tokens,
            "mean_latency_s": round(sum(self.latencies) / len(self.latencies), 2) if self.latencies else None,
            "cost_usd": None if self.cost is None else round(self.cost, 6),
        }


def total_cost(seats: list[Seat]) -> float | None:
    """Estimated dollars for every model in the run; None when any model's price is unknown."""
    costs = [seat.cost for seat in seats]
    return None if any(c is None for c in costs) else sum(costs)


def known_cost(seats: list[Seat]) -> float:
    """The part of the spend that can be priced, which is what a spending cap can act on."""
    return sum(seat.cost or 0.0 for seat in seats)


def cost_field(seat: Seat) -> dict[str, Any]:
    """The latest answer's estimated cost, for its log record."""
    return {"cost_usd": None if seat.last_cost is None else round(seat.last_cost, 6)}


def episode_summary(seats: list[Seat], obs: dict[str, Any], **fields: Any) -> dict[str, Any]:
    """P1's numbers at the top level (as with one player); P2's under "p2"; the team score when there are two players."""
    summary = {"type": "summary", **fields, **seats[0].summary(obs)}
    if len(seats) == 2:
        summary["p2"] = seats[1].summary(obs)
    if len(obs["players"]) == 2:
        summary["team_score"] = sum(p["score"] for p in obs["players"])
    total = total_cost(seats)
    summary["total_cost_usd"] = None if total is None else round(total, 6)
    return summary
