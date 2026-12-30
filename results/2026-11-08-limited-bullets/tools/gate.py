"""The check between a paid job's batches: the next batch starts only if this exits 0 (no model, no key).

    python gate.py OUT_DIR --labels L1 L2 ... --sample LABEL [--max-cost-per-answer 0.0065] [--max-answers 200] [--no-cache-check]

Every game of every label: played to its end (the sweep's own list of endings), no API error, replays exactly. The sample
label (the model about to play the next batch): no unusable, refused or fallback answers, the cached rules read in every
game (unless --no-cache-check, for the free stand-in, which logs no tokens), cost per answer and answers per game within
the bounds. Prints each check; exit 1 at any failure.
"""
import argparse
import json
import sys
from pathlib import Path

from battle_city_bench.llm.replay import verify_log
from battle_city_bench.llm.sweep import PLAYED_OUT

parser = argparse.ArgumentParser()
parser.add_argument("out", type=Path)
parser.add_argument("--labels", nargs="+", required=True)
parser.add_argument("--sample", required=True)
parser.add_argument("--max-cost-per-answer", type=float, default=0.0065)
parser.add_argument("--max-answers", type=int, default=200)
parser.add_argument("--no-cache-check", action="store_true")
args = parser.parse_args()
if args.sample not in args.labels:
    parser.error("--sample must be one of --labels")

failures = []


def check(ok, text):
    print(f"  {'ok  ' if ok else 'FAIL'} {text}")
    if not ok:
        failures.append(text)


for label in args.labels:
    manifest = args.out / "sweeps" / f"{label}.json"
    if not manifest.exists():
        check(False, f"{label}: no sweep record")
        continue
    games = json.loads(manifest.read_text())["games"]
    print(f"{label}: {len(games)} games")
    for game in games:
        log = args.out / game["log"]
        name = f"{label} map {game['stage']}"
        if not log.exists():
            check(False, f"{name}: no log")
            continue
        rows = [json.loads(line) for line in log.read_text().splitlines() if line.strip()]
        end = rows[-1]
        check(end.get("result") in PLAYED_OUT and not end.get("api_error"),
              f"{name}: ended {end.get('result')!r}{', API error' if end.get('api_error') else ''}")
        problems = verify_log(log)
        check(not problems, f"{name}: replays exactly" if not problems else f"{name}: replay differs: {str(problems)[:200]}")
        if label != args.sample:
            continue
        turns = end.get("turns") or 0
        bad = (end.get("invalid_replies") or 0) + (end.get("refusals") or 0) + (end.get("fallback_turns") or 0)
        check(bad == 0, f"{name}: {bad} unusable, refused or fallback answers")
        check(0 < turns <= args.max_answers, f"{name}: {turns} answers (bound {args.max_answers})")
        per = (end.get("total_cost_usd") or 0) / max(1, turns)
        check(per <= args.max_cost_per_answer, f"{name}: ${per:.5f} an answer (bound ${args.max_cost_per_answer})")
        if not args.no_cache_check:
            read = (end.get("tokens") or {}).get("cache_read_input_tokens") or 0
            check(read > 0, f"{name}: {read / max(1, turns):.0f} cached tokens read an answer")

print("GATE PASSED" if not failures else f"GATE FAILED: {len(failures)} check(s)")
sys.exit(1 if failures else 0)
