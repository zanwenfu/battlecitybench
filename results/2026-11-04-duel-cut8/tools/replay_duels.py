"""Re-play duels between two models from the start, with the settings of the 35-map round robin: versus-4, mirrored
rules without fair pickups (code 3a2eb34), turn mode, 30 frames an answer, 180 s. For the 8 duels a spend cap cut off on
2026-11-04 (user's yes, 2026-11-04 evening: "yes to both").

Every game plays to its end (user, 2026-11-04: "once the game start we should let them finish"): passing ESTIMATE is
reported, and only the emergency stop (STOP dollars, a fault) stops running games, between turns, so logs stay complete.
This replaces the round robin's re-play tool (results/2026-11-04-duel-35-maps/tools/scripted_duels.py redo), which
capped each game at $3 and skipped games once its cap was spent.

Usage: replay_duels.py LABEL GAMES.json PARALLEL ESTIMATE STOP [--dry-run]
  GAMES.json: [{"stage", "seed", "p1": entry, "p2": entry, "was": old log}], entries as the sweep's --versus file.
  --dry-run: the free stand-in (stands still) in both seats. Logs and a sweep-style manifest go to $BCB_RUNS.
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

RUNS = Path(os.environ.get("BCB_RUNS", "${BCB_WORK}/repo/runs"))
GUARD_EVERY_S = 10.0


def spec_of(entry: dict) -> PlayerSpec:
    """A player-list entry as the sweep configures it (sweep._seat)."""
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


def spent_in(paths: list[Path]) -> float:
    """Every answer's logged cost, both seats."""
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
    label, todo, parallel, estimate, hard = (sys.argv[1], json.loads(Path(sys.argv[2]).read_text()), int(sys.argv[3]),
                                             float(sys.argv[4]), float(sys.argv[5]))
    dry = "--dry-run" in sys.argv[6:]
    if not 0 < estimate <= hard:
        raise SystemExit("need 0 < ESTIMATE <= STOP")
    stamp = time.strftime("%Y%m%dT%H%M%SZ", time.gmtime())
    games = [{"stage": t["stage"], "seed": t["seed"], "p1": t["p1"], "p2": t["p2"], "was": t.get("was"),
              "log": f"{stamp}_{label}_{t['p1']['name']}_vs_{t['p2']['name']}_stage{t['stage']}_seed{t['seed']}.jsonl"}
             for t in todo]
    (RUNS / "sweeps").mkdir(parents=True, exist_ok=True)
    manifest_path = RUNS / "sweeps" / f"{label}.json"
    if manifest_path.exists():
        raise SystemExit(f"{manifest_path} exists already; pick another label")
    manifest = {"label": label, "started": stamp,
                "games": [{"stage": g["stage"], "seed": g["seed"], "p1": {"name": g["p1"]["name"]},
                           "p2": {"name": g["p2"]["name"]}, "log": g["log"], "was": g["was"]} for g in games],
                "settings": {"game": "duel", "versus_prompt": "versus-4", "mirrored": True, "fair_pickups": False,
                             "decision_ticks": 30, "max_seconds": 180, "estimate": estimate, "hard_max_cost": hard,
                             "dry_run": dry, "versus": sorted({json.dumps(g[s], sort_keys=True) for g in games
                                                               for s in ("p1", "p2")})}}
    manifest["settings"]["versus"] = [json.loads(x) for x in manifest["settings"]["versus"]]
    manifest_path.write_text(json.dumps(manifest, indent=1))
    logs = [RUNS / g["log"] for g in games]
    stop = threading.Event()
    lock = threading.Lock()
    # Code before 2026-11-04 has no fair pickups at all (the same rule as fair_pickups=False).
    extra = {"fair_pickups": False} if "fair_pickups" in inspect.signature(run_episode).parameters else {}

    def one(g: dict) -> None:
        if stop.is_set():
            return
        s1, s2 = spec_of(g["p1"]), spec_of(g["p2"])
        p1, p2 = (IdlePlayer(), IdlePlayer()) if dry else (make_player(s1), make_player(s2))
        options = {} if dry else {"options": s1.options, "p2_options": s2.options}
        try:
            s = run_episode(p1, p2=p2, stage=str(g["stage"]), seed=g["seed"], decision_ticks=30, max_seconds=180,
                            versus=True, versus_prompt="versus-4", mirrored=True, stop=stop, log_path=RUNS / g["log"],
                            progress_every=0,
                            config={"series": {"id": f"{label}-stage{g['stage']}", "game": 1, "games": 1}, **options},
                            **extra)
        except Exception as e:  # one broken game must not stop the others
            print(f"FAILED {g['log']}: {type(e).__name__}: {e}", flush=True)
            return
        with lock:
            print(f"{label} map {g['stage']:2} seed {g['seed']}: {g['p1']['name']} vs {g['p2']['name']} -> {s['result']} "
                  f"({s['game_seconds']} s); all games ${spent_in(logs):.2f}", flush=True)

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
