"""The check between the Full package's batches: the next batch is submitted only if this exits 0 (no model, no key).

    python gate_full.py OUT_DIR --labels L1 L2 ... [--seats] [--replay-first N] [--max-answers 360] [--no-cache-check]

Reads solo, duel and arena (free-for-all, one against two) logs alike. Every game of every label: a sweep record, a log,
played to its end (not stopped, cut by a spending cap, or ended on an API error), no seat with an API error, and it
replays exactly (all games, or with --replay-first N only the first N of each label: the free practice's duels run the
full 3 minutes, so replaying all of them takes hours). With --seats, every model seat of every game: no unusable, refused
or fallback answers, at most --max-answers answers, cost an answer within its model's bound, and the cached rules read
(models with a cache: Claude and GPT; unless --no-cache-check, for the free stand-ins, which log no tokens). Prints each
check; exit 1 at any failure.
"""
import argparse
import json
import sys
from pathlib import Path

from battle_city_bench.llm.replay import verify_log

UNFINISHED = {None, "stopped", "error", "cost_limit", "invalid"}
# Dollars an answer, about twice each model's measured cost with its cache read (Opus $0.012-0.020, Sonnet $0.004-0.006,
# Sol $0.0044, GLM $0.006, Haiku and Luna $0.0005-0.0008, Jev $0.0003): a cache that stops working passes the bound.
BOUND = {"claude-opus-5-5": 0.030, "claude-sonnet-5-5": 0.012, "claude-haiku-5-5": 0.002, "global.openai.gpt-6.1-sol": 0.0075,
         "global.openai.gpt-6-luna": 0.002, "zai.glm-5": 0.012, "jev-1.14.0": 0.001}
CACHED = {"claude-opus-5-5", "claude-sonnet-5-5", "claude-haiku-5-5", "global.openai.gpt-6.1-sol", "global.openai.gpt-6-luna"}

parser = argparse.ArgumentParser()
parser.add_argument("out", type=Path)
parser.add_argument("--labels", nargs="+", required=True)
parser.add_argument("--seats", action="store_true", help="check every model seat's answers, cost and cache")
parser.add_argument("--replay-first", type=int, help="replay only the first N games of each label")
parser.add_argument("--max-answers", type=int, default=360)
parser.add_argument("--no-cache-check", action="store_true")
parser.add_argument("--max-unusable", type=int, default=0,
                    help="unusable answers allowed in the whole batch after reading each (a model's own mistake the rules handle),"
                         " each still listed; any more fail")
args = parser.parse_args()

failures = []
unusable = []


def check(ok, text):
    print(f"  {'ok  ' if ok else 'FAIL'} {text}")
    if not ok:
        failures.append(text)


def seats_of(end):
    """(model, summary) for every model seat: a solo game's one, a duel's two, an arena game's three or seven."""
    if end.get("arena_game"):
        return [(s.get("model"), s) for s in end.get("seats") or []]
    seats = [(end.get("model"), end)]
    if end.get("versus"):
        seats.append(((end.get("p2") or {}).get("model"), end.get("p2") or {}))
    return seats


for label in args.labels:
    manifest = args.out / "sweeps" / f"{label}.json"
    if not manifest.exists():
        check(False, f"{label}: no sweep record")
        continue
    games = json.loads(manifest.read_text())["games"]
    print(f"{label}: {len(games)} games")
    check(len(games) > 0, f"{label}: has games")
    for i, game in enumerate(games):
        log = args.out / game["log"]
        name = f"{label} map {game['stage']} ({game['log'].rsplit('_', 2)[-2] if 'rotation' in game else i})"
        if not log.exists():
            check(False, f"{name}: no log")
            continue
        rows = [json.loads(line) for line in log.read_text().splitlines() if line.strip()]
        end = rows[-1] if rows else {}
        check(end.get("type") == "summary" and end.get("result") not in UNFINISHED and not end.get("api_error"),
              f"{name}: ended {end.get('result')!r}{', API error' if end.get('api_error') else ''}")
        seats = seats_of(end)
        check(all(not s.get("api_errors") for _, s in seats), f"{name}: no seat with an API error")
        if args.replay_first is None or i < args.replay_first:
            problems = verify_log(log)
            check(not problems, f"{name}: replays exactly" if not problems else f"{name}: replay differs: {str(problems)[:200]}")
        if not args.seats:
            continue
        for model, s in seats:
            turns = s.get("turns") or 0
            bad = (s.get("invalid_replies") or 0) + (s.get("refusals") or 0) + (s.get("fallback_turns") or 0)
            if bad:
                unusable.append(f"{name} {model}: {bad}")
            print(f"  {'ok  ' if not bad else 'NOTE'} {name} {model}: {bad} unusable, refused or fallback answers")
            check(0 < turns <= args.max_answers, f"{name} {model}: {turns} answers (bound {args.max_answers})")
            per = (s.get("cost_usd") or 0) / max(1, turns)
            bound = BOUND.get(model)
            check(bound is not None and per <= bound, f"{name} {model}: ${per:.5f} an answer (bound ${bound})")
            if model in CACHED and not args.no_cache_check:
                read = (s.get("tokens") or {}).get("cache_read_input_tokens") or 0
                check(read > 0, f"{name} {model}: {read / max(1, turns):.0f} cached tokens read an answer")

n_bad = sum(int(u.rsplit(": ", 1)[1]) for u in unusable)
print(f"unusable answers in the batch: {n_bad} (allowed {args.max_unusable}): {unusable or 'none'}")
check(n_bad <= args.max_unusable, f"at most {args.max_unusable} unusable answers in the batch")
print("GATE PASSED" if not failures else f"GATE FAILED: {len(failures)} check(s)")
sys.exit(1 if failures else 0)
