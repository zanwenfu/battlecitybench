"""Board reading: can a model read the board from the text alone, without the engine's hints?

The third run of the final list (the user's yes, 2026-11-08; plan: research_notes/analysis_plan_reading_2026-11-08.md).
Each question shows a model the turn text of prompt 1.2-nohints (the rules and a turn exactly as in the hints-off games)
for a state reached by random play on the 12 test maps, and asks one thing the hints would have told it:
- first: if your tank faced a way and fired, what would its bullet hit first (LINES OF FIRE: an enemy, brick, steel or
  the map edge)?
- drive: could your tank drive a way at least N cells before brick, steel, water, the eagle or the map edge stops it
  (DRIVING; N at least a cell away from the true distance)?
The answer key is the engine's own view of that state (the `sight` and `drives` the hints are written from). Each model
answers with its game settings, through a JSON schema (Jev: a typed choice) whose options are the question's options.

    python -m battle_city_bench.llm.reading make --out items.jsonl
    python -m battle_city_bench.llm.reading ask --items items.jsonl --model Haiku --out answers-Haiku.jsonl --estimate 0.1
    python -m battle_city_bench.llm.reading score --items items.jsonl answers-*.jsonl
"""

from __future__ import annotations

import argparse
import json
import random
import sys
import threading
import time
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
from typing import Any

from .. import BattleCityEnv
from .players import PlayerSpec, make_player
from .pricing import answer_cost
from .prompt import (
    CELL, DIRECTIONS, Labels, Memory, build_rules_without_hints, describe_outcome, my_tank, render_turn, to_env_action,
)

CORE_MAPS = [1, 10, 12, 13, 15, 17, 20, 25, 28, 29, 30, 34]
DECISION_TICKS, MAX_SECONDS = 30, 180  # the games' settings: 0.5 s a turn, 180 s
OTHERS = ["brick", "steel", "the map edge"]
ASK_ACTION = "Choose your action for the next turn."  # the last line of every turn text
BEDROCK_ANTHROPIC = "https://bedrock-runtime.us-east-1.amazonaws.com/anthropic"
BEDROCK_OPENAI = "https://bedrock-runtime.us-east-1.amazonaws.com/openai/v1"
AWS_KEY = "AWS_BEARER_TOKEN_BEDROCK"


def _claude(model: str) -> PlayerSpec:
    return PlayerSpec("anthropic", model, {"effort": "medium", "thinking_summary": True, "base_url": BEDROCK_ANTHROPIC,
                                           "api_key_env": AWS_KEY})


def _bedrock(model: str, params: dict[str, Any], cache_rules: bool) -> PlayerSpec:
    options: dict[str, Any] = {"base_url": BEDROCK_OPENAI, "api_key_env": AWS_KEY, "json_mode": "schema", "params": params}
    return PlayerSpec("openai", model, {**options, **({"cache_rules": True} if cache_rules else {})})


# Each model with the settings of its games (sweep._seat), Claude through Bedrock's Anthropic route.
SPECS: dict[str, PlayerSpec] = {
    "Opus": _claude("claude-opus-5-5"),
    "Sonnet": _claude("claude-sonnet-5-5"),
    "Haiku": _claude("claude-haiku-5-5"),
    "Sol": _bedrock("global.openai.gpt-6.1-sol", {"reasoning_effort": "medium", "max_completion_tokens": 2048}, True),
    "Luna": _bedrock("global.openai.gpt-6-luna", {"reasoning_effort": "medium", "max_completion_tokens": 4096}, True),
    "GLM": _bedrock("zai.glm-5", {"max_completion_tokens": 4096}, False),
    "Jev": PlayerSpec("typesafe", "jev-1.14.0", {}),
}

HEAD = ("QUESTION ABOUT THE BOARD ABOVE. This is not a turn: no move is played and the game doesn't go on. Answer from "
        "the board as the text shows it.")


def first_question(d: str, facing: str, options: list[str]) -> str:
    turn = (f"You already face {d}." if d == facing else
            "Turning to face another way snaps your tank onto the cell grid, as the rules say.")
    return (f"{HEAD}\nIf your tank faced {d} now and fired, what would its bullet hit first? {turn}\n"
            f"Answer with exactly one of: {', '.join(options)}.\n"
            'Reply with a JSON object: {"answer": "..."}.')


def drive_question(d: str, n: float) -> str:
    return (f"{HEAD}\nIf your tank drove {d} from where it is now (turning first if it faces another way), could it go at "
            f"least {n:.1f} cells before brick, steel, water, the eagle or the map edge stops it? Don't count other tanks.\n"
            "Answer with exactly one of: yes, no.\n"
            'Reply with a JSON object: {"answer": "yes" or "no"}.')


def first_truth(lane: dict[str, Any], tanks: dict[int, dict[str, Any]], labels: Labels) -> str | None:
    """What a bullet hits first, as an option; None for lanes left out (the eagle or a teammate behind them)."""
    if lane["kind"] in ("eagle", "player"):
        return None
    if lane["bricks"]:
        return "brick"
    if lane["kind"] == "bot":
        t = tanks.get(lane["tankId"])
        return f"enemy {labels.of(t)}" if t else None
    return {"steel": "steel", "edge": "the map edge"}.get(lane["kind"])


def _category(truth: str) -> str:
    return "enemy" if truth.startswith("enemy") else "brick" if truth == "brick" else "other"


def _random_order(rng: random.Random) -> tuple[str, bool, float | None]:
    move = rng.choice(list(DIRECTIONS) * 2 + ["stop", "face_up", "face_down", "face_left", "face_right"])
    cells = rng.choice([None, 1.0, 2.0, 3.0, 5.0]) if move in DIRECTIONS else None
    return move, rng.random() < 0.5, cells


def _state(env: BattleCityEnv, stage: int, seed: int, target: int, rng: random.Random):
    """Random play on a map to turn `target`; the state then, or None if the stage ended or the tank isn't on the field."""
    obs, _ = env.reset(stage=str(stage), seed=seed, players=["agent"], ticks_per_step=DECISION_TICKS,
                       max_ticks=int(MAX_SECONDS * 60), text=False)
    labels, memory, deaths = Labels(), Memory(), 0
    for turn in range(1, target):
        for t in sorted(obs["tanks"], key=lambda t: t["id"]):
            labels.of(t)  # letters in order of appearance, as in a game
        move, fire, cells = _random_order(rng)
        next_obs, _, terminated, truncated, info = env.step([to_env_action(move, fire, cells, None)])
        memory.record(turn, move, fire, "", describe_outcome(obs, next_obs, move, fire, info, slot=0, cells=cells))
        deaths += info["events"][0]["deaths"]
        obs = next_obs
        if terminated or truncated:
            return None
    me = my_tank(obs, 0)
    if me is None or obs["players"][0].get("stars", 0) >= 3 or not any(t["side"] == "bot" for t in obs["tanks"]):
        return None
    user = render_turn(obs, target, memory, labels, DECISION_TICKS, MAX_SECONDS, False, slot=0, deaths=deaths)
    return obs, me, labels, user


def make_items(n_first: int, n_drive: int, seed: int = 1) -> list[dict[str, Any]]:
    """n_first + n_drive questions, one a state, alternating types; the same list for every model."""
    rng = random.Random(seed)
    system = build_rules_without_hints(DECISION_TICKS)
    items: list[dict[str, Any]] = []
    with BattleCityEnv() as env:
        while len(items) < n_first + n_drive:
            kind = "first" if sum(i["type"] == "first" for i in items) < n_first and (
                len(items) % 2 == 0 or sum(i["type"] == "drive" for i in items) >= n_drive) else "drive"
            stage, var, target = rng.choice(CORE_MAPS), rng.choice([6, 7, 8]), rng.randint(8, 150)
            got = _state(env, stage, var, target, rng)
            if got is None:
                continue
            obs, me, labels, user = got
            tanks = {t["id"]: t for t in obs["tanks"]}
            item = {"id": len(items) + 1, "type": kind, "stage": stage, "variation": var, "turn": target,
                    "facing": me["direction"]}
            if kind == "first":
                truths = {d: first_truth(me["sight"][d], tanks, labels) for d in DIRECTIONS}
                # A third each: an enemy, brick, and steel or the map edge (random play mostly faces brick or the edge).
                want = ("enemy", "brick", "other")[sum(i["type"] == "first" for i in items) % 3]
                ways = [d for d in DIRECTIONS if truths[d] is not None and _category(truths[d]) == want]
                if not ways:
                    continue
                d = rng.choice(ways)
                enemies = sorted(labels.of(t) for t in obs["tanks"] if t["side"] == "bot")
                options = [f"enemy {e}" for e in enemies] + OTHERS
                question = first_question(d, me["direction"], options)
                item.update(direction=d, options=options, truth=truths[d], lane=me["sight"][d])
            else:
                d = rng.choice(DIRECTIONS)
                free = me["drives"][d]["free"] / CELL
                gap = rng.choice([1.0, 1.5, 2.0])
                yes = sum(i["type"] == "drive" for i in items) % 2 == 0  # half yes, half no
                n = max(0.5, round((free - gap if yes else free + gap) * 2) / 2)
                if abs(free - n) < 0.75 or n > 26 or (free >= n) != yes:
                    continue
                options = ["yes", "no"]
                question = drive_question(d, n)
                item.update(direction=d, cells=n, free_cells=round(free, 2), options=options,
                            truth="yes" if free >= n else "no")
            # The question takes the place of the turn's last line, which asks for an action.
            turn_text = user.removesuffix(ASK_ACTION).rstrip("\n")
            item.update(question=question, system=system, user=turn_text + "\n\n" + question)
            items.append(item)
    return items


def _schema(options: list[str]) -> dict[str, Any]:
    return {"type": "object", "properties": {"answer": {"type": "string", "enum": options}}, "required": ["answer"],
            "additionalProperties": False}


class StandIn:
    """The free practice player: always the first option, no API, no cost."""

    provider = "none"
    model = "stand-in"


def ask(player: Any, item: dict[str, Any]) -> dict[str, Any]:
    """One question to one model: its answer (None if unusable), tokens and cost."""
    started = time.monotonic()
    out: dict[str, Any] = {"id": item["id"], "answer": None, "error": None, "usage": {}, "model": player.model}
    if player.provider == "none":
        out["answer"] = item["options"][0]
        return {**out, "cost_usd": 0.0, "latency_s": 0.0}
    if player.provider == "anthropic":
        kw = player.request(item["system"], item["user"])
        kw["output_config"] = {**kw["output_config"], "format": {"type": "json_schema", "schema": _schema(item["options"])}}
        response, out["retries"] = player._create(kw)
        u = response.usage
        out["usage"] = {"input_tokens": u.input_tokens or 0, "output_tokens": u.output_tokens or 0,
                        "cache_read_input_tokens": getattr(u, "cache_read_input_tokens", 0) or 0,
                        "cache_creation_input_tokens": getattr(u, "cache_creation_input_tokens", 0) or 0}
        out["model"], out["stop_reason"] = response.model, response.stop_reason
        text = next((b.text for b in response.content if b.type == "text"), "")
    elif player.provider == "openai":
        kw = player.request(item["system"], item["user"])
        kw["response_format"] = {"type": "json_schema",
                                 "json_schema": {"name": "board_question", "schema": _schema(item["options"]), "strict": True}}
        response, out["retries"] = player._create(kw)
        u = response.usage
        details = getattr(u, "prompt_tokens_details", None) if u else None
        cached = (getattr(details, "cached_tokens", 0) or 0) if details else 0
        written = (getattr(details, "cache_write_tokens", 0) or 0) if details else 0
        out["usage"] = {"input_tokens": ((u.prompt_tokens or 0) - cached - written) if u else 0,
                        "output_tokens": (u.completion_tokens or 0) if u else 0,
                        "cache_read_input_tokens": cached, "cache_creation_input_tokens": written}
        out["model"], out["stop_reason"] = response.model, response.choices[0].finish_reason
        text = response.choices[0].message.content or ""
    else:  # typesafe: one typed choice whose options are the question's
        body = player.request(item["system"], item["user"])
        body["questions"] = {"answer": {"type": "choice", "instructions": item["question"],
                                        "criteria": {o: None for o in item["options"]}}}
        reply, out["retries"] = player._post(body)
        u = reply.get("usage") or {}
        out["usage"] = {"input_tokens": u.get("input_tokens", 0), "output_tokens": u.get("output_tokens", 0),
                        "cache_read_input_tokens": 0, "cache_creation_input_tokens": 0}
        out["model"] = reply.get("model") or player.model
        text = json.dumps({"answer": ((reply.get("answers") or {}).get("answer") or {}).get("choice")})
    try:
        answer = json.loads(text).get("answer")
        if answer not in item["options"]:
            raise ValueError(f"answer {answer!r} is not an option")
        out["answer"] = answer
    except (ValueError, AttributeError) as error:
        out["error"], out["raw"] = str(error), text[:300]
    out["cost_usd"] = answer_cost(out["model"], out["usage"], player.model) or 0.0
    out["latency_s"] = round(time.monotonic() - started, 3)
    return out


def run(items: list[dict[str, Any]], player: Any, out_path: Path, parallel: int, estimate: float | None,
        hard_max: float | None) -> dict[str, Any]:
    """Every question to one model, by option set: a set's first question alone (it writes the rules to the cache),
    then the rest of the set `parallel` at a time. Past `hard_max` dollars no further question is sent."""
    spend, lock, stopped = [0.0], threading.Lock(), threading.Event()
    with out_path.open("w", encoding="utf-8") as f:
        def one(item: dict[str, Any]) -> None:
            if stopped.is_set():
                return
            try:
                result = ask(player, item)
            except Exception as error:  # an API failure: logged as unusable, the rest go on
                result = {"id": item["id"], "answer": None, "error": f"{type(error).__name__}: {error}"[:300],
                          "usage": {}, "cost_usd": 0.0, "model": player.model}
            with lock:
                spend[0] += result["cost_usd"]
                f.write(json.dumps(result) + "\n")
                f.flush()
                if hard_max is not None and spend[0] > hard_max:
                    stopped.set()

        # The answer schema (the question's options) is part of the cached prefix, so the questions go by option set:
        # each set's first question alone, which caches the rules with that schema, then the rest of the set, which read it.
        groups: dict[tuple[str, ...], list[dict[str, Any]]] = {}
        for item in items:
            groups.setdefault(tuple(item["options"]), []).append(item)
        with ThreadPoolExecutor(max_workers=max(1, parallel)) as pool:
            for group in groups.values():
                one(group[0])
                list(pool.map(one, group[1:]))
    answers = [json.loads(line) for line in out_path.read_text(encoding="utf-8").splitlines()]
    summary = {"model": player.model, "asked": len(answers), "of": len(items), "unusable": sum(a["answer"] is None for a in answers),
               "cost_usd": round(spend[0], 6), "estimate": estimate, "stopped": stopped.is_set()}
    if estimate is not None and spend[0] > estimate:
        summary["over_estimate"] = True
    return summary


def _boot(values: list[float], draws: int = 10_000, seed: int = 1) -> tuple[float, float]:
    rng = random.Random(seed)
    means = sorted(sum(rng.choice(values) for _ in values) / len(values) for _ in range(draws))
    return means[int(0.025 * draws)], means[int(0.975 * draws) - 1]


def score(items: list[dict[str, Any]], answer_files: list[Path]) -> str:
    """Accuracy per model and question type, with 95% ranges resampling questions, against chance."""
    by_id = {i["id"]: i for i in items}
    chance = {t: sum(1 / len(i["options"]) for i in items if i["type"] == t) / max(1, sum(i["type"] == t for i in items))
              for t in ("first", "drive")}
    rows = ["| Model | Question | Asked | Unusable | Correct | 95% range | Chance |", "|---|---|---|---|---|---|---|"]
    for path in answer_files:
        answers = [json.loads(line) for line in path.read_text(encoding="utf-8").splitlines()]
        name = path.stem.removeprefix("answers-")
        for t in ("first", "drive"):
            mine = [a for a in answers if by_id[a["id"]]["type"] == t]
            hits = [float(a["answer"] == by_id[a["id"]]["truth"]) for a in mine]  # unusable counts as wrong
            if not hits:
                continue
            lo, hi = _boot(hits)
            rows.append(f"| {name} | {t} | {len(mine)} | {sum(a['answer'] is None for a in mine)} | "
                        f"{sum(hits) / len(hits):.0%} | {lo:.0%} to {hi:.0%} | {chance[t]:.0%} |")
    return "\n".join(rows)


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__.split("\n\n")[0])
    sub = parser.add_subparsers(dest="cmd", required=True)
    m = sub.add_parser("make")
    m.add_argument("--out", required=True, type=Path)
    m.add_argument("--first", type=int, default=50)
    m.add_argument("--drive", type=int, default=50)
    m.add_argument("--seed", type=int, default=1)
    a = sub.add_parser("ask")
    a.add_argument("--items", required=True, type=Path)
    a.add_argument("--model", required=True, choices=sorted(SPECS))
    a.add_argument("--out", required=True, type=Path)
    a.add_argument("--parallel", type=int, default=5)
    a.add_argument("--first-n", type=int, help="only the first N questions (a sample)")
    a.add_argument("--skip", type=int, default=0, help="leave out the first N questions (asked in a sample)")
    a.add_argument("--estimate", type=float, help="the approved cost in dollars (required unless --dry-run)")
    a.add_argument("--hard-max-cost", type=float, help="the emergency stop: no question is sent past this spend")
    a.add_argument("--dry-run", action="store_true", help="the stand-in answers: no API, no cost")
    s = sub.add_parser("score")
    s.add_argument("--items", required=True, type=Path)
    s.add_argument("answers", nargs="+", type=Path)
    args = parser.parse_args(argv)
    if args.cmd == "make":
        items = make_items(args.first, args.drive, args.seed)
        args.out.write_text("".join(json.dumps(i) + "\n" for i in items), encoding="utf-8")
        print(f"{len(items)} questions written to {args.out}")
        return 0
    items = [json.loads(line) for line in args.items.read_text(encoding="utf-8").splitlines()]
    if args.cmd == "score":
        print(score(items, args.answers))
        return 0
    if args.out.exists():
        print(f"{args.out} exists: pick another name", file=sys.stderr)
        return 2
    if not args.dry_run and args.estimate is None:
        print("--estimate is required for a paid run", file=sys.stderr)
        return 2
    items = items[args.skip:]
    items = items[: args.first_n] if args.first_n else items
    player = StandIn() if args.dry_run else make_player(SPECS[args.model])
    hard_max = args.hard_max_cost if args.hard_max_cost is not None else (2 * args.estimate if args.estimate else None)
    summary = run(items, player, args.out, args.parallel, args.estimate, hard_max)
    print(json.dumps(summary, indent=2))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
