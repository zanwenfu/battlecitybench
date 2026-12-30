"""Play a grid of stages x seeds with one model and one prompt version, several games at a time, and
report the results with 95% confidence intervals; or compare two such sweeps game by game.

    python -m battle_city_bench.llm.sweep --label base --stages 1-4 --seeds 3-5 --estimate 1.00
    python -m battle_city_bench.llm.sweep --report base --against v2

Each game runs through `run.py` exactly as the launcher starts one (a TOML config per game), so its
log lands in runs/, opens in the viewer, and carries a series tag per stage for the launcher's Series
table. A manifest in runs/sweeps/<label>.json records the games and the code version.

The cost is projected before the sweep (--estimate, from a small sample, approved by the user), and once it starts
every game plays to its end (user decisions 2026-11-04: "we shouldn't cut off previous games"; "we should project
the cost before starting the game, and once the game start we should let them finish"). Passing the estimate is
reported, not stopped. Only a fault stops running games: the spend passing the emergency stop (--hard-max-cost,
default twice the estimate) or no answer logged for --stall seconds.
"""

from __future__ import annotations

import argparse
import itertools
import json
import math
import random
import re
import subprocess
import sys
import tempfile
import threading
import time
from concurrent.futures import ThreadPoolExecutor
from datetime import datetime, timezone
from pathlib import Path
from typing import Any

from .versus import VERSUS_PROMPTS

REPO = Path(__file__).resolve().parents[3]
LABEL = re.compile(r"[\w.-]{1,40}")
PLAYED_OUT = {"won", "eagle", "dead", "timeout", "turn_limit", "ammo"}  # results that mean the game ran to its end
HARD_STOP = 2.0  # the default emergency stop, as a multiple of --estimate
GUARD_EVERY_S = 10.0  # how often the guard reads the logs
WARM_EVERY_S = 0.5  # how often the first game's log is read for its first answer


def parse_range(text: str) -> list[int]:
    """'1-4' or '1,3,5' or '2' -> a list of ints."""
    out: list[int] = []
    for part in text.split(","):
        lo, _, hi = part.partition("-")
        out += range(int(lo), int(hi or lo) + 1)
    return out


def _seat(seat: str, spec: dict[str, Any]) -> list[str]:
    """One model's table: provider, model and its options (effort, endpoint, key variable, output cap)."""
    provider, effort = spec["provider"], spec.get("effort") or "medium"
    lines = ["", f"[{seat}]", f'provider = "{provider}"', f'model = "{spec["model"]}"']
    if provider == "openai":
        # OpenAI takes the effort as a Chat Completions argument and has no thinking summary option.
        lines += [f'api_key_env = "{spec.get("api_key_env") or "OPENAI_API_KEY"}"', 'json_mode = "schema"']
        if spec.get("base_url"):
            lines.append(f'base_url = "{spec["base_url"]}"')
        if spec.get("cache_rules"):
            lines.append("cache_rules = true")
        lines += ["", f"[{seat}.params]"]
        if effort != "default":  # "default": send no effort, for models that take none (e.g. GLM 5 on Bedrock)
            lines.append(f'reasoning_effort = "{effort}"')
        if spec.get("max_output_tokens"):
            # Bedrock reserves each request's output cap against the account's tokens-per-minute limit.
            lines.append(f"max_completion_tokens = {int(spec['max_output_tokens'])}")
    elif provider == "claude-cli":
        # Claude through the command line and a subscription: the effort only (claude_cli.py).
        lines.append(f'effort = "{effort}"')
    elif provider == "typesafe":
        # Jev takes no effort or output cap: it answers typed questions only.
        if spec.get("api_key_env"):
            lines.append(f'api_key_env = "{spec["api_key_env"]}"')
        if spec.get("base_url"):
            lines.append(f'base_url = "{spec["base_url"]}"')
    else:
        lines += [f'effort = "{effort}"', "thinking_summary = true"]
        if spec.get("base_url"):
            # The same Messages API on another endpoint (Amazon Bedrock), with that endpoint's key.
            lines += [f'base_url = "{spec["base_url"]}"', f'api_key_env = "{spec.get("api_key_env") or "ANTHROPIC_API_KEY"}"']
    return lines


def _toml(stage: int, seed: int, args: argparse.Namespace, cap: float | None, game: dict[str, Any] | None = None) -> str:
    lines = ["# Written by sweep.py for one game.", "[run]", f'mode = "{args.mode}"', f'stage = "{stage}"', f"seed = {seed}",
             f"decision_ticks = {args.decision_ticks}", f"max_seconds = {args.max_seconds}", "assist = true"]
    if game is not None and "p1" in game:
        # A duel: the game's two players, each in its own seat.
        lines.append("versus = true")
        if getattr(args, "game", "duel") == "collect":
            lines += ['versus_game = "collect"', f'collect_hit = "{getattr(args, "collect_hit", "respawn")}"']
        elif getattr(args, "versus_prompt", "versus-2") != "versus-2":
            lines.append(f'versus_prompt = "{args.versus_prompt}"')
        if not getattr(args, "mirrored", True):
            lines.append("mirrored = false")
        if not getattr(args, "fair_pickups", True):
            lines.append("fair_pickups = false")
        if cap is not None:
            lines.append(f"max_cost_usd = {cap:.6f}")
        for seat in ("p1", "p2"):
            lines += _seat(seat, game[seat])
        return "\n".join(lines) + "\n"
    if args.mode == "realtime":
        # The game runs on the wall clock at normal speed; the tank keeps its last order while the model thinks.
        lines += ["speed = 1.0", 'while_thinking = "hold"']
    if getattr(args, "turn_lookahead", False):
        lines.append("turn_lookahead = true")
    if getattr(args, "prompt_version", None) and args.prompt_version != "1.2":
        lines.append(f'prompt_version = "{args.prompt_version}"')
    if getattr(args, "ammo", None) is not None:
        lines.append(f"ammo = {int(args.ammo)}")
    if cap is not None:
        lines.append(f"max_cost_usd = {cap:.6f}")
    seats = ["p1", "p2"] if getattr(args, "team", "none") == "same" else ["p1"]
    spec = {"provider": args.provider, "model": args.model, "effort": args.effort,
            "base_url": getattr(args, "base_url", None), "api_key_env": getattr(args, "api_key_env", None),
            "max_output_tokens": getattr(args, "max_output_tokens", None), "cache_rules": getattr(args, "cache_rules", False)}
    for seat in seats:
        lines += _seat(seat, spec)
    if getattr(args, "team", "none") == "autopilot":
        lines += ["", "[p2]", 'provider = "autopilot"']
    return "\n".join(lines) + "\n"


def _records(path: Path) -> list[dict[str, Any]]:
    out = []
    try:
        for line in path.read_text().splitlines():
            try:
                out.append(json.loads(line))
            except json.JSONDecodeError:
                pass  # a line still being written
    except FileNotFoundError:
        pass
    return out


def _spent(paths: list[Path]) -> float:
    """Every answer's cost, P2's included, and real-time answers that arrived after their game ended (in the summary)."""
    return sum((r.get("cost_usd") or 0) + ((r.get("p2") or {}).get("cost_usd") or 0) if r.get("type") == "turn"
               else (r.get("late_cost_usd") or 0)
               for p in paths for r in _records(p) if r.get("type") in ("turn", "summary"))


def _commit() -> str:
    def git(*a: str) -> str:
        return subprocess.run(["git", *a], cwd=REPO, capture_output=True, text=True).stdout.strip()
    return git("rev-parse", "--short", "HEAD") + (" (uncommitted changes)" if git("status", "--porcelain", "--", "env/src", "python") else "")


def run_sweep(args: argparse.Namespace) -> dict[str, Any]:
    out = Path(args.out)
    (out / "sweeps").mkdir(parents=True, exist_ok=True)
    manifest_path = out / "sweeps" / f"{args.label}.json"
    if manifest_path.exists():
        raise SystemExit(f"a sweep labelled {args.label!r} exists already ({manifest_path}); pick another label")
    stages, seeds = parse_range(args.stages), parse_range(args.seeds)
    stamp = datetime.now(timezone.utc).strftime("%Y%m%dT%H%M%SZ")
    who = "practice" if args.dry_run else re.sub(r"[^\w.-]", "_", f"{args.provider}-{args.model}")
    players = getattr(args, "players", None)
    if players:
        # A round robin of duels: every pair plays every map and variation from both sides. With --self-play, each
        # player plays itself instead, once per map and variation (both sides are then the same model).
        pairs = ([(p, p) for p in players] if getattr(args, "self_play", False) else
                 [(first, second) for a, b in itertools.combinations(players, 2) for first, second in ((a, b), (b, a))])
        games = [{"stage": st, "seed": se, "p1": first, "p2": second,
                  "log": f"{stamp}_{args.label}_{first['name']}_vs_{second['name']}_stage{st}_seed{se}.jsonl"}
                 for first, second in pairs for st in stages for se in seeds]
    else:
        games = [{"stage": st, "seed": se, "log": f"{stamp}_{args.label}_{who}_{args.mode}_stage{st}_seed{se}.jsonl"}
                 for st in stages for se in seeds]
    manifest = {"label": args.label, "started": stamp, "commit": _commit(), "games": games,
                "settings": {k: getattr(args, k) for k in ("provider", "model", "effort", "mode", "decision_ticks",
                                                           "max_seconds", "estimate", "dry_run", "turn_lookahead",
                                                           "base_url", "max_output_tokens", "prompt_version", "team", "cache_rules")}}
    if players:
        manifest["settings"]["versus"] = players
        manifest["settings"]["game"] = getattr(args, "game", "duel")
        if manifest["settings"]["game"] == "collect":
            manifest["settings"]["collect_hit"] = getattr(args, "collect_hit", "respawn")
        else:
            manifest["settings"]["versus_prompt"] = getattr(args, "versus_prompt", "versus-2")
        manifest["settings"]["mirrored"] = getattr(args, "mirrored", True)
        manifest["settings"]["fair_pickups"] = getattr(args, "fair_pickups", True)
    estimate, hard = args.estimate, getattr(args, "hard_max_cost", None)
    if estimate is not None:
        hard = estimate * HARD_STOP if hard is None else hard
        if not (estimate > 0 and hard >= estimate):
            raise ValueError(f"need --estimate > 0 and --hard-max-cost >= --estimate, not {estimate}, {hard}")
    manifest["settings"]["hard_max_cost"] = hard
    manifest_path.write_text(json.dumps(manifest, indent=1))
    logs = [out / g["log"] for g in games]
    configs = Path(tempfile.mkdtemp(prefix="sweep-"))
    stop = threading.Event()
    children: set[subprocess.Popen] = set()
    lock = threading.Lock()
    why: list[str] = []
    warmed = threading.Event()  # the first game has its first answer, so the rules are in the provider's cache

    def play(game: dict[str, Any]) -> None:
        if game is not games[0]:
            warmed.wait()
        if stop.is_set():
            return
        left = None if hard is None else max(0.01, hard - _spent(logs))
        config = configs / game["log"].replace(".jsonl", ".toml")
        config.write_text(_toml(game["stage"], game["seed"], args, left, game))
        index = seeds.index(game["seed"]) + 1
        cmd = [sys.executable, "-u", "-m", "battle_city_bench.llm.run", "--config", str(config), "--out", str(out),
               "--log-name", game["log"], "--series", f"{args.label}-stage{game['stage']}:{index}:{len(seeds)}"]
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
        warmed.set()  # also when the first game ended without an answer: the guard and the next games then decide
        if child.returncode not in (0, None) and not stop.is_set():
            print(f"  stage {game['stage']} seed {game['seed']}: exited {child.returncode}: {err.strip()[-300:]}", flush=True)

    def warm() -> None:
        while not warmed.is_set() and not stop.is_set():
            if any(r.get("type") == "turn" for r in _records(logs[0])):
                warmed.set()
            stop.wait(WARM_EVERY_S)
        warmed.set()

    def guard() -> None:
        last, changed = -1, time.monotonic()
        warned = False
        while not stop.wait(GUARD_EVERY_S):
            answers = sum(1 for p in logs for r in _records(p) if r.get("type") == "turn")
            if answers != last:
                last, changed = answers, time.monotonic()
            spent = _spent(logs)
            if estimate is not None and spent > estimate and not warned:
                warned = True
                print(f"  OVER THE ESTIMATE: the spend ${spent:.3f} passed --estimate ${estimate:.2f}; every game still "
                      f"plays to its end (emergency stop at ${hard:.2f})", flush=True)
            reason = None
            if hard is not None and spent > hard:
                reason = f"the spend ${spent:.3f} passed the emergency stop ${hard:.2f}"
            elif children and time.monotonic() - changed > args.stall:
                reason = f"no answer was logged for {args.stall} s"
            if reason:
                why.append(reason)
                stop.set()
                with lock:
                    for child in children:
                        child.terminate()

    print(f"sweep {args.label}: {len(games)} games, {args.parallel} at a time, code {manifest['commit']}", flush=True)
    watcher = threading.Thread(target=guard, daemon=True)
    watcher.start()
    threading.Thread(target=warm, daemon=True).start()
    with ThreadPoolExecutor(max_workers=args.parallel) as pool:
        list(pool.map(play, games))
    stop.set()
    if why:
        print(f"STOPPED: {why[0]}", flush=True)
    return manifest


# --- Reporting ------------------------------------------------------------------------------------------


def wilson(k: int, n: int, z: float = 1.96) -> tuple[float, float]:
    """95% Wilson interval for a proportion k/n."""
    if n == 0:
        return (0.0, 1.0)
    p = k / n
    centre = (p + z * z / (2 * n)) / (1 + z * z / n)
    half = z * math.sqrt(p * (1 - p) / n + z * z / (4 * n * n)) / (1 + z * z / n)
    return (max(0.0, centre - half), min(1.0, centre + half))


def bootstrap(values: list[float], resamples: int = 4000) -> tuple[float, float]:
    """95% percentile bootstrap interval for the mean (seeded, so a report always reads the same)."""
    if len(values) < 2:
        return (values[0], values[0]) if values else (math.nan, math.nan)
    rng = random.Random(0)
    means = sorted(sum(rng.choice(values) for _ in values) / len(values) for _ in range(resamples))
    return (means[int(0.025 * resamples)], means[int(0.975 * resamples) - 1])


def load(label: str, out: Path) -> tuple[dict[str, Any], dict[tuple[int, int], dict[str, Any]]]:
    """The sweep's manifest and each finished game's summary, keyed by (stage, seed)."""
    manifest = json.loads((out / "sweeps" / f"{label}.json").read_text())
    games = {}
    for g in manifest["games"]:
        summary = next((r for r in _records(out / g["log"]) if r.get("type") == "summary"), None)
        if summary is not None:
            games[(g["stage"], g["seed"])] = summary
    return manifest, games


def clock_lag(path: Path) -> tuple[int, int, float, int]:
    """Real time: answers, answers applied more than 0.1 s of game time before their thinking time had passed, the
    worst such gap in seconds, and answers whose request was retried. A gap means the game fell behind the wall clock
    (an overloaded machine), which would give the model time for free; a retry (rate limit, overload) makes the
    answer slower than the model's own thinking."""
    n, late, worst, retried = 0, 0, 0.0, 0
    for r in _records(path):
        if r.get("type") != "turn" or "asked_tick" not in r:
            continue
        n += 1
        gap = r["decision"]["latency_s"] - (r["tick"] - r["asked_tick"]) / 60
        late += gap > 0.1
        worst = max(worst, gap)
        retried += (r["decision"].get("retries") or 0) > 0
    return n, late, worst, retried


def _row(s: dict[str, Any]) -> dict[str, Any]:
    """One game's numbers; a team of two models counts both tanks' kills, lives lost and answers."""
    mate = s.get("p2") or {}
    return {"won": s["result"] == "won", "eagle": s["result"] == "eagle",
            "kills": sum(s["kills"].values()) + sum((mate.get("kills") or {}).values()),
            # A real-time game can end before a slow model's first answer arrives: no latency then.
            "lives": s["deaths"] + (mate.get("deaths") or 0), "seconds": s["game_seconds"],
            "answers": s["turns"] + (mate.get("turns") or 0), "latency": s["mean_latency_s"] or 0.0,
            "cost": s["total_cost_usd"] or 0.0, "invalid": s["invalid_replies"], "result": s["result"],
            "late": s.get("late_answers") or 0, "late_cost": s.get("late_cost_usd") or 0.0}


VERSUS_ENDS = ("p1", "p2", "draw", "timeout")


def versus_report(manifest: dict[str, Any], out: Path) -> str:
    """A round robin of duels: each game, then per model and per pairing the wins, draws and losses, with the share
    of points (a win 1, a draw 1/2) and its 95% bootstrap interval over games, and how often each side won."""
    names = [p["name"] for p in manifest["settings"]["versus"]]
    games = []
    for g in manifest["games"]:
        s = next((r for r in _records(out / g["log"]) if r.get("type") == "summary"), None)
        if s is not None:
            games.append((g, s))
    done = [(g, s) for g, s in games if s["result"] in VERSUS_ENDS]
    lines = [f"Duels {manifest['label']}: {', '.join(names)}, code {manifest['commit']}",
             f"  {len(done)} of {len(manifest['games'])} games played to the end"
             + (f" ({len(games) - len(done)} stopped or failed)" if len(games) > len(done) else ""),
             "  stage seed  P1           P2           result   how          game s answers   cost"]
    for g, s in sorted(games, key=lambda x: (x[0]["stage"], x[0]["seed"], x[0]["p1"]["name"], x[0]["p2"]["name"])):
        eagles = s.get("eagles") or {}
        how = ("eagle" if any(eagles.values()) else "lives") if s["result"] in ("p1", "p2", "draw") else ""
        if s.get("collected") is not None:
            how = f"{s['collected'][0]}-{s['collected'][1]} power-ups"
        answers = s["turns"] + (s.get("p2") or {}).get("turns", 0)
        lines.append(f"  {g['stage']:>5} {g['seed']:>4}  {g['p1']['name']:<12} {g['p2']['name']:<12} {s['result']:<8} {how:<12} "
                     f"{s['game_seconds']:>6.1f} {answers:>7} {s['total_cost_usd'] or 0:>6.3f}")

    # A model playing itself says nothing about it against others; those games show whether either side is favoured.
    own = [(g, s) for g, s in done if g["p1"]["name"] == g["p2"]["name"]]
    done = [(g, s) for g, s in done if g["p1"]["name"] != g["p2"]["name"]]

    def points(name: str, rows: list[tuple[dict[str, Any], dict[str, Any]]]) -> list[float]:
        out_ = []
        for g, s in rows:
            seat = "p1" if g["p1"]["name"] == name else "p2"
            out_.append(1.0 if s["result"] == seat else 0.0 if s["result"] in ("p1", "p2") else 0.5)
        return out_

    def tally(name: str, rows: list[tuple[dict[str, Any], dict[str, Any]]]) -> str:
        p = points(name, rows)
        if not p:
            return "no games"
        lo, hi = bootstrap(p)
        return (f"{p.count(1.0)} won, {p.count(0.5)} drawn, {p.count(0.0)} lost of {len(p)}; points {sum(p) / len(p):.0%} "
                f"(95% CI {lo:.0%}-{hi:.0%})")

    for name in names:
        mine = [s["result"] for g, s in own if g["p1"]["name"] == name]
        if mine:
            lines.append(f"  {name} against itself: P1 won {mine.count('p1')}, P2 won {mine.count('p2')}, drawn "
                         f"{mine.count('draw')}, timed out {mine.count('timeout')} of {len(mine)}")
    if done:
        lines.append("  per model:")
        for name in names:
            mine = [(g, s) for g, s in done if name in (g["p1"]["name"], g["p2"]["name"])]
            cost = sum((s["cost_usd"] or 0) if g["p1"]["name"] == name else ((s.get("p2") or {}).get("cost_usd") or 0)
                       for g, s in games if name in (g["p1"]["name"], g["p2"]["name"]))
            lines.append(f"    {name:<12} {tally(name, mine)}; cost ${cost:.3f}")
        lines.append("  per pairing (the first model's results):")
        for a, b in itertools.combinations(names, 2):
            pair = [(g, s) for g, s in done if {g["p1"]["name"], g["p2"]["name"]} == {a, b}]
            lines.append(f"    {a} vs {b}: {tally(a, pair)}")
        sides = [s["result"] for _, s in done]
        lines.append(f"  sides: P1 won {sides.count('p1')}, P2 won {sides.count('p2')}, drawn {sides.count('draw')}, "
                     f"timed out {sides.count('timeout')}")
    return "\n".join(lines)


def report(label: str, out: Path) -> str:
    manifest, games = load(label, out)
    if manifest["settings"].get("versus"):
        return versus_report(manifest, out)
    rows = {k: _row(s) for k, s in games.items()}
    done = {k: r for k, r in rows.items() if r["result"] in PLAYED_OUT}
    st = manifest["settings"]
    lines = [f"Sweep {label}: {st['model']} ({st['effort']} effort), {st['mode']} mode, code {manifest['commit']}",
             f"  {len(done)} of {len(manifest['games'])} games played to the end"
             + (f" ({len(rows) - len(done)} stopped or failed)" if len(rows) > len(done) else "")]
    lines.append("  stage seed  result      kills lives  game s answers  s/answer   cost")
    for (stage, seed), r in sorted(rows.items()):
        lines.append(f"  {stage:>5} {seed:>4}  {r['result']:<10} {r['kills']:>5} {r['lives']:>5} {r['seconds']:>7.1f} "
                     f"{r['answers']:>7} {r['latency']:>9.1f} {r['cost']:>6.3f}")
    if done:
        n = len(done)
        wins = sum(r["won"] for r in done.values())
        lo, hi = wilson(wins, n)
        lines.append(f"  wins {wins}/{n} ({wins / n:.0%}, 95% CI {lo:.0%}-{hi:.0%}); base lost {sum(r['eagle'] for r in done.values())}")
        for key, name in (("kills", "kills"), ("lives", "lives lost"), ("seconds", "game seconds")):
            values = [float(r[key]) for r in done.values()]
            a, b = bootstrap(values)
            lines.append(f"  mean {name} {sum(values) / n:.2f} (95% CI {a:.2f}-{b:.2f})")
        cost = sum(r["cost"] for r in rows.values())
        answered = [r for r in done.values() if r["answers"]]
        lines.append(f"  answers per game {sum(r['answers'] for r in done.values()) / n:.0f}, "
                     f"{sum(r['latency'] for r in answered) / max(1, len(answered)):.1f} s per answer"
                     + (f" ({n - len(answered)} games ended before the first answer)" if len(answered) < n else "")
                     + ", unusable replies "
                     f"{sum(r['invalid'] for r in rows.values())}; cost ${cost:.3f} (${cost / max(1, len(rows)):.3f} a game)"
                     + (f", plus ${sum(r['late_cost'] for r in rows.values()):.3f} for "
                        f"{sum(r['late'] for r in rows.values())} answers that arrived after their game ended"
                        if any(r["late"] for r in rows.values()) else ""))
    if st["mode"] == "realtime":
        lags = [clock_lag(out / g["log"]) for g in manifest["games"]]
        n, late, worst = sum(x[0] for x in lags), sum(x[1] for x in lags), max((x[2] for x in lags), default=0.0)
        lines.append(f"  real-time clock: {late} of {n} answers took effect more than 0.1 s early (the game fell behind "
                     f"the wall clock); worst {max(0.0, worst):.2f} s; {sum(x[3] for x in lags)} answers delayed by a "
                     "retried request")
    return "\n".join(lines)


def compare(label: str, against: str, out: Path) -> str:
    """Paired comparison on the (stage, seed) games both sweeps played to the end: `against` minus `label`."""
    _, a = load(label, out)
    _, b = load(against, out)
    pairs = sorted(k for k in a.keys() & b.keys() if a[k]["result"] in PLAYED_OUT and b[k]["result"] in PLAYED_OUT)
    if not pairs:
        return f"No game played to the end in both {label} and {against}."
    lines = [f"{against} against {label}, paired on {len(pairs)} games (same stage and seed):"]
    for key, name in (("won", "wins"), ("kills", "kills"), ("lives", "lives lost"), ("eagle", "base lost")):
        diffs = [float(_row(b[k])[key]) - float(_row(a[k])[key]) for k in pairs]
        lo, hi = bootstrap(diffs)
        better = sum(d > 0 for d in diffs)
        worse = sum(d < 0 for d in diffs)
        lines.append(f"  {name}: {sum(_row(a[k])[key] for k in pairs)} -> {sum(_row(b[k])[key] for k in pairs)}; "
                     f"mean change per game {sum(diffs) / len(diffs):+.2f} (95% CI {lo:+.2f} to {hi:+.2f}); "
                     f"up in {better}, down in {worse}, same in {len(diffs) - better - worse}")
    return "\n".join(lines)


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__.split("\n\n")[0])
    parser.add_argument("--label", help="name for this sweep (letters, digits, '_', '.', '-')")
    parser.add_argument("--stages", default="1", help="e.g. 1-4 or 1,3,5")
    parser.add_argument("--seeds", default="0", help="variations, e.g. 3-5")
    parser.add_argument("--provider", default="anthropic")
    parser.add_argument("--model", default="claude-haiku-5-5")
    parser.add_argument("--effort", default="medium")
    parser.add_argument("--base-url", help="openai provider: an OpenAI-compatible endpoint, e.g. Bedrock's .../openai/v1; "
                                           "anthropic provider: another Messages API endpoint, e.g. Bedrock's .../anthropic")
    parser.add_argument("--api-key-env", help="the variable holding the key for --base-url (default OPENAI_API_KEY for "
                                              "openai, ANTHROPIC_API_KEY for anthropic)")
    parser.add_argument("--max-output-tokens", type=int,
                        help="openai provider: cap on reasoning plus answer tokens per request (max_completion_tokens)")
    parser.add_argument("--cache-rules", action="store_true",
                        help="openai provider on Amazon Bedrock, GPT-5.6 and later: write the rules to the cache once and "
                             "read them from it from then on (the model sees the same text; only the bill changes)")
    parser.add_argument("--prompt-version", choices=["1.2", "1.3", "1.3b", "1.2-nohints", "1.2-noadvice", "1.2-ammo", "1.2-ammo2",
                                                     "1.2-still", "1.2-hurt", "1.2-still2", "1.2-talk", "1.2-joint"], default="1.2",
                        help="1.3 (on trial): v1.3a's look-ahead plus TOO CLOSE, ice, guard posts and the own-goal warning; "
                             "1.3b: 1.3 without the guard posts and the own-goal warning; 1.2-nohints: v1.2 without the "
                             "engine-computed hints (the hint study); 1.2-noadvice (real time): v1.2 without the advice "
                             "against standing still and against firing without a target (the advice test); 1.2-ammo: "
                             "v1.2 with the limited-bullets rule (needs --ammo); 1.2-ammo2: the same, each answer firing at most one bullet; "
                             "1.2-still: v1.2 where standing still for 3 s costs a life (1.2-still2: its turn line shows only the count); 1.2-hurt: v1.2 where touching a power-up "
                             "costs a life and gives nothing")
    parser.add_argument("--ammo", type=int, help="with --prompt-version 1.2-ammo or 1.2-ammo2: the bullets the player has for the stage")
    parser.add_argument("--turn-lookahead", action="store_true",
                        help="prompt v1.3a: the own-tank look-ahead in turn mode (default off: prompt v1.2)")
    parser.add_argument("--team", default="none", choices=["none", "same", "autopilot"],
                        help="P2: none (one player), same (a second copy of the same model, which sees only what's on "
                             "screen, never P1's plans) or autopilot (the game's built-in AI)")
    parser.add_argument("--versus", metavar="PLAYERS.json",
                        help="a round robin of duels between the players listed in this file, each a JSON object with "
                             "name, provider, model and the options above (effort, base_url, api_key_env, "
                             "max_output_tokens); every pair plays every map and variation from both sides")
    parser.add_argument("--game", default="duel", choices=["duel", "collect"],
                        help="with --versus: the duel (defend your eagle) or the power-up race (collect)")
    parser.add_argument("--collect-hit", default="respawn", choices=["respawn", "freeze"],
                        help="with --game collect: a hit sends the other tank back to its start, or freezes it")
    parser.add_argument("--versus-prompt", default="versus-2", choices=list(VERSUS_PROMPTS),
                        help="with --versus (the duel): the prompt version; versus-3 adds routes to the opponent's eagle, "
                             "versus-4 when a shot at an eagle would hit it, versus-5 is versus-4 without \"0.0 cells\" drives")
    parser.add_argument("--mirrored", action=argparse.BooleanOptionalAction, default=True,
                        help="with --versus: the two sides exact mirror images where the engine is not (the default; "
                             "--no-mirrored plays as games did before 2026-11-03)")
    parser.add_argument("--fair-pickups", action=argparse.BooleanOptionalAction, default=True,
                        help="with --mirrored: a power-up both tanks touch at once goes to the tank on whose side it "
                             "lies (the default; --no-fair-pickups plays as games did before 2026-11-04)")
    parser.add_argument("--self-play", action="store_true",
                        help="with --versus: each player plays itself instead, once per map and variation")
    parser.add_argument("--mode", default="turn", choices=["turn", "realtime"],
                        help="turn: the game waits for each answer; realtime: it runs on the wall clock at normal speed "
                             "and the tank keeps its last order while the model thinks")
    parser.add_argument("--decision-ticks", type=int, default=30)
    parser.add_argument("--max-seconds", type=float, default=180)
    parser.add_argument("--parallel", type=int, default=3, help="games at a time")
    parser.add_argument("--estimate", type=float,
                        help="the projected cost of the whole sweep in dollars, as approved (required unless --dry-run); "
                             "every game plays to its end, and passing it is reported, not stopped")
    parser.add_argument("--hard-max-cost", type=float,
                        help="the emergency stop for a fault: past this spend, every running game is stopped (default: "
                             "twice --estimate)")
    parser.add_argument("--stall", type=int, default=300, help="stop if no answer is logged for this many seconds")
    parser.add_argument("--dry-run", action="store_true", help="the free stand-in that never moves (no API)")
    parser.add_argument("--out", default=str(REPO / "runs"))
    parser.add_argument("--report", metavar="LABEL", help="print the report of an earlier sweep")
    parser.add_argument("--against", metavar="LABEL", help="with --report: compare this sweep with it, game by game")
    args = parser.parse_args(argv)
    out = Path(args.out)
    if args.report:
        print(report(args.report, out))
        if args.against:
            print()
            print(report(args.against, out))
            print()
            print(compare(args.report, args.against, out))
        return 0
    if not args.label or not LABEL.fullmatch(args.label):
        parser.error("--label is required: 1-40 letters, digits, '_', '.' or '-'")
    if args.estimate is None and not args.dry_run:
        parser.error("--estimate (the projected cost) is required for a paid sweep")
    if args.hard_max_cost is not None and args.estimate is None:
        parser.error("--hard-max-cost goes with --estimate")
    if args.estimate is not None and not args.estimate > 0:
        parser.error("--estimate must be more than 0")
    if args.hard_max_cost is not None and args.hard_max_cost < args.estimate:
        parser.error("--hard-max-cost can't be below --estimate")
    if args.mode == "realtime" and (args.turn_lookahead or args.prompt_version not in ("1.2", "1.2-noadvice")):
        parser.error("--turn-lookahead and --prompt-version are turn-mode settings, except --prompt-version 1.2-noadvice")
    if args.prompt_version == "1.2-noadvice" and (args.mode != "realtime" or args.team != "none"):
        parser.error("--prompt-version 1.2-noadvice is for one player in real time")
    if (args.prompt_version in ("1.2-ammo", "1.2-ammo2")) != (args.ammo is not None) or (args.ammo is not None and (args.ammo < 1 or args.team != "none")):
        parser.error("--prompt-version 1.2-ammo or 1.2-ammo2 and --ammo go together: one player, turn mode, ammo of 1 or more")
    if args.prompt_version in ("1.2-still", "1.2-hurt", "1.2-still2") and args.team != "none":
        parser.error(f"--prompt-version {args.prompt_version} is for one player in turn mode")
    if args.prompt_version == "1.2-talk" and (args.mode != "turn" or args.team != "same" or args.turn_lookahead):
        parser.error("--prompt-version 1.2-talk is for two LLM teammates (--team same) in turn mode")
    if args.prompt_version == "1.2-joint" and (args.mode != "turn" or args.team != "none" or args.turn_lookahead):
        parser.error("--prompt-version 1.2-joint is one model controlling both tanks (no --team) in turn mode")
    args.players = None
    if args.versus:
        if args.mode != "turn" or args.team != "none" or args.turn_lookahead or args.prompt_version != "1.2":
            parser.error("--versus plays turn-mode duels with the versus prompt; it takes no --team or prompt settings")
        args.players = json.loads(Path(args.versus).read_text())
        names = [p.get("name", "") for p in args.players]
        if (len(names) < (1 if args.self_play else 2) or len(set(names)) < len(names)
                or not all(re.fullmatch(r"[A-Za-z0-9-]{1,20}", n) for n in names)):
            parser.error("--versus needs 2 or more players (1 with --self-play) with different names (letters, digits, '-')")
        if any(not p.get("provider") or not p.get("model") for p in args.players):
            parser.error("every --versus player needs a provider and a model")
    run_sweep(args)
    print(report(args.label, out))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
