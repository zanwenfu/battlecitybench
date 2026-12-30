"""The power-up race, each model against the text-following script (play_race_floor.Text), from both sides, on the
race games of Table V4: turn mode, 30 frames an answer, 60 s, prompt collect-2, a hit sends the tank back to its start,
the mirrored versus rules without fair pickups (as the models' race games were played, at 3a2eb34). User's yes,
2026-11-04 evening: "yes you can run the race against the script".

Every game plays to its end (user, 2026-11-04: "once the game start we should let them finish"): passing ESTIMATE is
reported, and only the emergency stop, at twice ESTIMATE, stops running games (between turns, so logs stay complete).

Usage: race_vs_script.py LABEL PLAYERS.json MAPS SEEDS PARALLEL ESTIMATE [--dry-run] [--skip MAP:SEED,...]
  PLAYERS.json: entries as the sweep's --versus file (name, provider, model, effort, base_url, api_key_env,
  max_output_tokens). MAPS and SEEDS like 1,3-4. --dry-run: the free stand-in (stands still) in each model's seat.
  --skip: map and variation pairs already played (e.g. by the small sample).
  Logs and a sweep-style manifest go to $BCB_RUNS (default repo/runs on the cluster).
"""
import inspect
import json
import os
import sys
import threading
import time
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

from battle_city_bench.llm.players import PlayerSpec, make_player
from battle_city_bench.llm.run import IdlePlayer, run_episode

sys.path.insert(0, str(Path(__file__).resolve().parent))
from play_race_floor import Text  # noqa: E402

RUNS = Path(os.environ.get("BCB_RUNS", "${BCB_WORK}/repo/runs"))
HARD_STOP = 2.0
GUARD_EVERY_S = 10.0


def spec_of(entry: dict) -> PlayerSpec:
    """A player-list entry as the sweep configures it (sweep._seat; as results/2026-11-04-duel-35-maps/tools)."""
    provider, effort = entry["provider"], entry.get("effort") or "medium"
    if provider == "openai":
        params = {"reasoning_effort": effort} if effort != "default" else {}
        if entry.get("max_output_tokens"):
            params["max_completion_tokens"] = int(entry["max_output_tokens"])
        options = {"api_key_env": entry.get("api_key_env") or "OPENAI_API_KEY", "json_mode": "schema", "params": params}
        if entry.get("base_url"):
            options["base_url"] = entry["base_url"]
    elif provider == "typesafe":
        options = {k: entry[k] for k in ("api_key_env", "base_url") if entry.get(k)}
    else:
        options = {"effort": effort, "thinking_summary": True}
    return PlayerSpec(provider, entry["model"], options)


def maps_of(text: str) -> list[int]:
    return [n for part in text.split(",") for n in range(int(part.split("-")[0]), int(part.split("-")[-1]) + 1)]


def spent_in(paths: list[Path]) -> float:
    """Every answer's logged cost, both seats (the script's answers cost nothing)."""
    total = 0.0
    for p in paths:
        try:
            lines = p.read_text().splitlines()
        except FileNotFoundError:
            continue
        for line in lines:
            try:
                r = json.loads(line)
            except json.JSONDecodeError:
                continue  # a line still being written
            if r.get("type") == "turn":
                total += (r.get("cost_usd") or 0) + ((r.get("p2") or {}).get("cost_usd") or 0)
    return total


def main() -> None:
    label, players, maps, seeds, parallel, estimate = (sys.argv[1], json.loads(Path(sys.argv[2]).read_text()),
                                                       maps_of(sys.argv[3]), maps_of(sys.argv[4]), int(sys.argv[5]),
                                                       float(sys.argv[6]))
    dry = "--dry-run" in sys.argv[7:]
    skip = set()
    if "--skip" in sys.argv[7:]:
        skip = {tuple(map(int, x.split(":"))) for x in sys.argv[sys.argv.index("--skip") + 1].split(",")}
    hard = estimate * HARD_STOP
    stamp = time.strftime("%Y%m%dT%H%M%SZ", time.gmtime())
    # Interleave the models so the games at once mix them; each model plays both sides of every map and variation.
    games = []
    for stage in maps:
        for seed in seeds:
            if (stage, seed) in skip:
                continue
            for entry in players:
                for side in (1, 2):
                    p1, p2 = ("text", entry["name"]) if side == 2 else (entry["name"], "text")
                    games.append({"stage": stage, "seed": seed, "p1": {"name": p1}, "p2": {"name": p2}, "entry": entry,
                                  "log": f"{stamp}_{label}_{p1}_vs_{p2}_stage{stage}_seed{seed}.jsonl"})
    (RUNS / "sweeps").mkdir(parents=True, exist_ok=True)
    manifest_path = RUNS / "sweeps" / f"{label}.json"
    if manifest_path.exists():
        raise SystemExit(f"{manifest_path} exists already; pick another label")
    manifest = {"label": label, "started": stamp, "games": [{k: g[k] for k in ("stage", "seed", "p1", "p2", "log")}
                                                            for g in games],
                "settings": {"game": "collect", "collect_hit": "respawn", "mirrored": True, "fair_pickups": False,
                             "decision_ticks": 30, "max_seconds": 60, "versus": players, "opponent": "text-follower",
                             "estimate": estimate, "hard_max_cost": hard, "dry_run": dry}}
    manifest_path.write_text(json.dumps(manifest, indent=1))
    logs = [RUNS / g["log"] for g in games]
    stop = threading.Event()
    lock = threading.Lock()
    # Code before 2026-11-04 has no fair pickups at all (the same rule as fair_pickups=False).
    extra = {"fair_pickups": False} if "fair_pickups" in inspect.signature(run_episode).parameters else {}

    def one(g: dict) -> None:
        if stop.is_set():
            return
        spec = spec_of(g["entry"])
        model = IdlePlayer() if dry else make_player(spec)
        p1, p2 = (model, Text()) if g["p1"]["name"] != "text" else (Text(), model)
        options = {} if dry else ({"options": spec.options} if p1 is model else {"p2_options": spec.options})
        try:
            s = run_episode(p1, p2=p2, stage=str(g["stage"]), seed=g["seed"], decision_ticks=30, max_seconds=60,
                            versus=True, versus_game="collect", collect_hit="respawn", mirrored=True, stop=stop,
                            log_path=RUNS / g["log"], progress_every=0,
                            config={"series": {"id": f"{label}-stage{g['stage']}", "game": 1, "games": 1}, **options},
                            **extra)
        except Exception as e:  # one broken game must not stop the others
            print(f"FAILED {g['log']}: {type(e).__name__}: {e}", flush=True)
            return
        with lock:
            print(f"{label} map {g['stage']:2} seed {g['seed']}: {g['p1']['name']} vs {g['p2']['name']} -> {s['result']} "
                  f"{s.get('collected')} ${s.get('total_cost_usd') or 0:.3f}; all games ${spent_in(logs):.2f}", flush=True)

    def guard() -> None:
        warned = False
        while not stop.wait(GUARD_EVERY_S):
            spent = spent_in(logs)
            if spent > estimate and not warned:
                warned = True
                print(f"OVER THE ESTIMATE: ${spent:.2f} against ${estimate:.2f}; every game still plays to its end "
                      f"(emergency stop at ${hard:.2f})", flush=True)
            if spent > hard:
                print(f"STOPPED: the spend ${spent:.2f} passed the emergency stop ${hard:.2f}", flush=True)
                stop.set()

    print(f"{label}: {len(games)} games, {parallel} at a time, estimate ${estimate:.2f}, emergency stop ${hard:.2f}"
          f"{', dry run' if dry else ''}", flush=True)
    watcher = threading.Thread(target=guard, daemon=True)
    watcher.start()
    with ThreadPoolExecutor(parallel) as pool:
        list(pool.map(one, games))
    stop.set()
    print(f"{label}: done, ${spent_in(logs):.2f}", flush=True)


if __name__ == "__main__":
    main()
