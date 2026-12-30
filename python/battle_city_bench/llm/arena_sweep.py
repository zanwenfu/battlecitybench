"""Play a grid of the two new games (the free-for-all and one against two), several games at a time.

    python -m battle_city_bench.llm.arena_sweep --label ffa1 --game free-for-all --players players.json --stages 1-7 --seeds 6 --decision-ticks 120 --mode turn --estimate 3 --hard-max-cost 5

players.json lists the models as for duels (name, provider, model, effort, and for Bedrock base_url, api_key_env,
max_output_tokens and cache_rules). Each game runs as its own process, its log goes to --out, and a manifest in
<out>/sweeps/<label>.json records the games and the code.

- free-for-all: one game on each map and variation, with the players turned one place along the tank numbers from one
  game to the next, so that over n games each model takes each tank number, restart sequence and place in the engine's
  order; a paid sweep must be a whole number of such rounds. More maps for the money than all n rotations on one map;
  --rotations n plays them all on every map instead.
- one-against-two: the first player alone, the other two together. For each map and variation, four games: the lone
  tank at the bottom or the top, and the pair in either order; its tank number moves on from game to game.

As in sweep.py the cost is projected first and every game plays to its end (user decisions 2026-11-04). Passing the
estimate is reported, not stopped; only a fault stops running games: the spend passing --hard-max-cost (each game is also
given what is left of it as its own cap) or no answer logged for --stall seconds. A paid sweep refuses a model with no
price and a GPT model on Bedrock without explicit cache marks. If a seat's API calls keep failing, that game ends at once
and doesn't count; if that is the first game, or the third such game, the sweep stops. --sample N plays only the first N
games of the grid, to look at them before going on.
"""

from __future__ import annotations

import argparse
import json
import re
import subprocess
import sys
import tempfile
import threading
import time
from collections import Counter
from concurrent.futures import ThreadPoolExecutor
from datetime import datetime, timezone
from pathlib import Path
from typing import Any

from .arena import ARENA_GAMES, ARENA_PROMPT_VERSION, LIVES
from .pricing import price_of
from .sweep import GUARD_EVERY_S, LABEL, REPO, WARM_EVERY_S, _commit, _records, _spent, parse_range

FAULTS_TO_STOP = 3  # this many games ended by failing API calls stop the sweep: the provider is probably down


def grid(game: str, players: list[dict[str, Any]], stages: list[int], seeds: list[int], rotations: int = 1, pair_orders: str = "both") -> list[dict[str, Any]]:
    """Every game of a sweep: which map and variation, which player in which tank.

    One against two plays both ends of every map; with pair_orders "both" each end in both pair orders (4 games a map),
    with "alternate" in one order a map, turning from one map to the next (2 games a map).
    """
    names = [p["name"] for p in players]
    if len(set(names)) != len(names):
        raise ValueError("every player needs its own name")
    games = []
    if game == "free-for-all":
        n = len(players)
        if not 2 <= n <= 7:
            raise ValueError("a free-for-all has 2 to 7 players")
        if pair_orders != "both":
            raise ValueError("pair_orders is for one against two")
        if not 1 <= rotations <= n:
            raise ValueError(f"between 1 and {n} rotations for {n} players")
        for st in stages:
            for se in seeds:
                for _ in range(rotations):
                    r = len(games) % n
                    games.append({"stage": st, "seed": se, "rotation": r, "lone_side": 0, "lone_slot": 0, "seats": players[r:] + players[:r]})
    else:
        if pair_orders not in ("both", "alternate"):
            raise ValueError("pair_orders is 'both' or 'alternate'")
        if len(players) != 3:
            raise ValueError("one against two has 3 players: the lone tank first, then the pair")
        lone, a, b = players
        for k, (st, se) in enumerate((st, se) for st in stages for se in seeds):
            orders = ((a, b), (b, a)) if pair_orders == "both" else (((a, b), (b, a))[k % 2],)
            for side in (0, 1):
                for pair in orders:
                    at = len(games) % 3
                    seats = list(pair)
                    seats.insert(at, lone)
                    games.append({"stage": st, "seed": se, "rotation": 0 if pair[0] is a else 1, "lone_side": side, "lone_slot": at, "seats": seats})
    return games


def check_paid(game: str, players: list[dict[str, Any]], games: list[dict[str, Any]], estimate: float | None, hard: float | None, sample: bool = False) -> None:
    """What must hold before a sweep may spend anything."""
    if estimate is None or hard is None or not 0 < estimate <= hard:
        raise SystemExit("a paid sweep needs --estimate and --hard-max-cost, with the stop at or above the estimate")
    for p in players:
        if price_of(p["model"]) is None:
            raise SystemExit(f"{p['name']}: no price for {p['model']}, so the spending guard couldn't see it")
        if p["provider"] == "openai" and "gpt" in p["model"] and not p.get("cache_rules"):
            raise SystemExit(f"{p['name']}: a GPT model on Bedrock without cache_rules costs about three times as much")
    if game == "free-for-all" and not sample and len(games) % len(players):
        raise SystemExit(f"{len(games)} games don't turn {len(players)} players through every tank number: use a multiple of {len(players)}")


def run_sweep(args: argparse.Namespace) -> dict[str, Any]:
    if not LABEL.fullmatch(args.label):
        raise SystemExit("--label: letters, digits, '_', '.', '-', at most 40")
    out = Path(args.out)
    (out / "sweeps").mkdir(parents=True, exist_ok=True)
    manifest_path = out / "sweeps" / f"{args.label}.json"
    if manifest_path.exists():
        raise SystemExit(f"a sweep labelled {args.label!r} exists already ({manifest_path}); pick another label")
    players = json.loads(Path(args.players).read_text(encoding="utf-8"))
    stamp = datetime.now(timezone.utc).strftime("%Y%m%dT%H%M%SZ")
    whole = grid(args.game, players, parse_range(args.stages), parse_range(args.seeds), args.rotations, args.pair_orders)
    games = whole[args.skip:][: args.sample]
    if not games:
        raise SystemExit("no games left to play: check --skip and --sample")
    for g in games:
        g["log"] = f"{stamp}_{args.label}_stage{g['stage']}_seed{g['seed']}_r{g['rotation']}_s{g['lone_side']}.jsonl"
    estimate, hard = args.estimate, args.hard_max_cost
    if not args.dry_run:
        check_paid(args.game, players, whole, estimate, hard, args.sample is not None)
    manifest = {"label": args.label, "started": stamp, "commit": _commit(), "prompt_version": ARENA_PROMPT_VERSION, "games": games,
                "settings": {"game": args.game, "mode": args.mode, "max_seconds": args.max_seconds, "lives": args.lives, "decision_ticks": args.decision_ticks,
                             "estimate": estimate, "hard_max_cost": hard, "dry_run": args.dry_run, "parallel": args.parallel,
                             "pair_orders": args.pair_orders}}
    manifest_path.write_text(json.dumps(manifest, indent=1), encoding="utf-8")
    logs = [out / g["log"] for g in games]
    configs = Path(tempfile.mkdtemp(prefix="arena-sweep-"))
    stop = threading.Event()
    children: set[subprocess.Popen] = set()
    lock = threading.Lock()
    why: list[str] = []
    warmed = threading.Event()  # the first game has an answer from every seat, so every rules text is in its provider's cache
    faults: list[str] = []

    def play(game: dict[str, Any]) -> None:
        if game is not games[0]:
            warmed.wait()
        if stop.is_set():
            return
        config = configs / game["log"].replace(".jsonl", ".json")
        left = None if hard is None else max(0.01, hard - _spent(logs))
        config.write_text(json.dumps({"game": args.game, "stage": game["stage"], "seed": game["seed"], "mode": args.mode, "lone_side": game["lone_side"], "lone_slot": game["lone_slot"],
                                      "seat_rotation": game["rotation"], "decision_ticks": args.decision_ticks, "max_seconds": args.max_seconds, "lives": args.lives,
                                      "seats": game["seats"], "max_cost_usd": left, "commit": manifest["commit"]}), encoding="utf-8")
        cmd = [sys.executable, "-u", "-m", "battle_city_bench.llm.arena", "--config", str(config), "--log", str(out / game["log"])]
        if args.dry_run:
            cmd.append("--dry-run")
        with lock:
            if stop.is_set():
                return
            child = subprocess.Popen(cmd, cwd=REPO / "python", stdout=subprocess.DEVNULL, stderr=subprocess.PIPE, text=True)
            children.add(child)
        _, err = child.communicate()
        with lock:
            children.discard(child)
        if child.returncode not in (0, None) and not stop.is_set():
            print(f"  {game['log']}: exited {child.returncode}: {err.strip()[-300:]}", flush=True)
        ended = next((r for r in _records(out / game["log"]) if r.get("type") == "summary"), None)
        failed = ended is None or ended["result"] == "error"
        if failed and not stop.is_set():
            with lock:
                faults.append(game["log"])
            if game is games[0] or len(faults) >= FAULTS_TO_STOP:
                which = "the first game" if game is games[0] else f"{len(faults)} games"
                stop_all(f"{which} ended on a fault: {'no record' if ended is None else ended.get('api_error')}")
        warmed.set()

    def warm() -> None:
        seats = len(games[0]["seats"])
        while not warmed.is_set() and not stop.is_set():
            if len({r.get("player") for r in _records(logs[0]) if r.get("type") == "turn"}) >= seats:
                warmed.set()
            stop.wait(WARM_EVERY_S)
        warmed.set()

    def stop_all(reason: str) -> None:
        why.append(reason)
        stop.set()
        with lock:
            for child in children:
                child.terminate()

    def guard() -> None:
        try:
            watch()
        except Exception as error:  # noqa: BLE001 - with no guard, nothing may go on spending
            stop_all(f"the spending guard itself failed: {type(error).__name__}: {error}")

    def watch() -> None:
        last, changed, warned = -1, time.monotonic(), False
        while not stop.wait(GUARD_EVERY_S):
            answers = sum(1 for p in logs for r in _records(p) if r.get("type") == "turn")
            if answers != last:
                last, changed = answers, time.monotonic()
            spent = _spent(logs)
            if estimate is not None and spent > estimate and not warned:
                warned = True
                print(f"  OVER THE ESTIMATE: the spend ${spent:.3f} passed ${estimate:.2f}; every game still plays to its end (emergency stop at ${hard:.2f})", flush=True)
            reason = None
            if hard is not None and spent > hard:
                reason = f"the spend ${spent:.3f} passed the emergency stop ${hard:.2f}"
            elif children and time.monotonic() - changed > args.stall:
                reason = f"no answer was logged for {args.stall} s"
            if reason:
                stop_all(reason)

    print(f"arena sweep {args.label}: {len(games)} games of {args.game}, {args.mode}, {args.parallel} at a time, code {manifest['commit']}", flush=True)
    threading.Thread(target=guard, daemon=True).start()
    threading.Thread(target=warm, daemon=True).start()
    with ThreadPoolExecutor(max_workers=args.parallel) as pool:
        list(pool.map(play, games))
    stop.set()
    if why:
        print(f"STOPPED: {why[0]}", flush=True)
    summaries = [r for p in logs for r in _records(p) if r.get("type") == "summary"]
    retired = sum(any(seat.get("retired") for seat in r.get("seats", [])) for r in summaries)
    print(f"spent ${_spent(logs):.3f}; of {len(games)} games: {dict(Counter(r.get('result') for r in summaries))}, {retired} with a seat that stopped answering usably, {len(games) - len(summaries)} with no result", flush=True)
    return manifest


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("--label", required=True)
    parser.add_argument("--game", required=True, choices=ARENA_GAMES)
    parser.add_argument("--players", required=True, help="a JSON list; one against two: the lone tank first")
    parser.add_argument("--stages", default="1", help="e.g. 1-4 or 1,3,5")
    parser.add_argument("--seeds", default="6", help="variations, e.g. 6-8")
    parser.add_argument("--rotations", type=int, default=1, help="free-for-all: games per map and variation, each with the players turned one place on")
    parser.add_argument("--pair-orders", default="both", choices=["both", "alternate"],
                        help="one against two: both pair orders at each end of every map (4 games a map), or one order a map, alternating (2)")
    parser.add_argument("--mode", default="realtime", choices=["turn", "realtime"])
    parser.add_argument("--decision-ticks", type=int, default=120, help="turn mode: frames an answer plays (120 = 2 s)")
    parser.add_argument("--sample", type=int, help="play only the first N games of the grid, to read them before going on")
    parser.add_argument("--skip", type=int, default=0, help="leave out the first N games of the grid, already played, so that the players keep turning from where they were")
    parser.add_argument("--max-seconds", type=float, default=60)
    parser.add_argument("--lives", type=int, default=LIVES)
    parser.add_argument("--parallel", type=int, default=2, help="games at a time")
    parser.add_argument("--estimate", type=float, help="the projected cost in dollars; passing it is reported, not stopped")
    parser.add_argument("--hard-max-cost", type=float, help="the emergency stop in dollars")
    parser.add_argument("--stall", type=int, default=300, help="stop if no answer is logged for this many seconds")
    parser.add_argument("--dry-run", action="store_true", help="free stand-ins that give random orders (no API)")
    parser.add_argument("--out", default=str(REPO / "runs"))
    run_sweep(parser.parse_args(argv))
    return 0


if __name__ == "__main__":
    sys.exit(main())
