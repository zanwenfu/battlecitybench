"""Duels with a scripted tank, for the side-bias test and the hint-following baseline (item 4, user's yes 2026-11-04).

bias LABEL POLICY RULES MAPS SEEDS: the scripted tank plays itself (both sides the same policy, the same random stream),
    under the engine's rules (RULES=engine) or the mirrored versus rules (RULES=mirrored). With identical play on both
    sides, any win by one side comes from the rules, not the players. POLICY: hint (follows the versus-4 eagle hints)
    noisy (follows them, but 30% of answers are random moves, from a stream seeded by the game's seed, the same
    stream for both sides) or wild (the same with 60% random).
vs LABEL PLAYERS.json MAPS SEEDS PARALLEL CAP: the hint-following tank against each model in PLAYERS.json, from both
    sides, mirrored rules (as every model duel since 2026-11-03).
redo LABEL GAMES.json PARALLEL CAP: replay exact model-against-model games that ended on an API error (e.g. Jev's
    credit running out): GAMES.json lists {"stage", "seed", "p1": entry, "p2": entry}; versus-4, mirrored rules.

Logs and a sweep-style manifest go to repo/runs (the analysis tools read both); every game replays like any other.
"""
import json
import os
import random
import re
import sys
import threading
import time
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

from battle_city_bench.llm.claude import Decision
from battle_city_bench.llm.players import PlayerSpec, make_player
from battle_city_bench.llm.prompt import MOVES
from battle_city_bench.llm.run import run_episode

RUNS = Path(os.environ.get("BCB_RUNS", "${BCB_WORK}/repo/runs"))
LINE = re.compile(r"Your line of fire reaches THE OPPONENT'S EAGLE: (fire|face (up|down|left|right) and fire)")
SPOT = re.compile(r"The opponent's eagle: drive (up|down|left|right) ([0-9.]+) cells to [^,]+, then face (up|down|left|right)")
ROUTE = re.compile(r"The opponent's eagle, by a longer way: drive (up|down|left|right) ([0-9.]+) cells( FIRING)?")


def follow(user: str) -> Decision:
    """The versus-4 eagle hints, taken literally: fire down a clear line, else the longer route, else the quickest spot."""
    if m := LINE.search(user):
        return Decision("stop" if m.group(1) == "fire" else f"face_{m.group(2)}", True, "Fire at the eagle.")
    # A leg shorter than 0.05 cells is printed "0.0 cells"; a reply must give a positive distance, so take 0.1.
    if m := ROUTE.search(user):
        return Decision(m.group(1), True, "Follow the route.", cells=max(float(m.group(2)), 0.1))
    if m := SPOT.search(user):
        return Decision(m.group(1), True, "To the quickest spot.", cells=max(float(m.group(2)), 0.1),
                        then_face=m.group(3))
    return Decision("stop", False, "Nothing to follow.")


class Hint:
    model = "hint"
    provider = "none"

    def decide(self, system: str, user: str) -> Decision:
        return follow(user)


class Noisy:
    """The hint follower, but 30% of answers are a random move and fire; the draws don't depend on the view, so two
    copies with the same seed make the same choices turn by turn."""
    model = "noisy"
    provider = "none"

    def __init__(self, seed: int, noise: float = 0.3, name: str = "noisy"):
        self.rng = random.Random(seed)
        self.noise = noise
        self.model = name

    def decide(self, system: str, user: str) -> Decision:
        u, move, fire, cells = self.rng.random(), self.rng.choice(MOVES), self.rng.random() < 0.5, self.rng.randint(1, 4)
        if u < self.noise:
            direction = move in ("up", "down", "left", "right")
            return Decision(move, fire, "Random.", cells=float(cells) if direction else None)
        return follow(user)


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


def play(label: str, games: list[dict], parallel: int, cap: float) -> None:
    stamp = time.strftime("%Y%m%dT%H%M%SZ", time.gmtime())
    spent, lock, manifest = [0.0], threading.Lock(), []

    def one(g: dict) -> None:
        with lock:
            if spent[0] >= cap:
                print(f"skipped {g['p1name']} vs {g['p2name']} map {g['stage']}: over the ${cap} cap", flush=True)
                return
        name = f"{stamp}_{label}_{g['p1name']}_vs_{g['p2name']}_stage{g['stage']}_seed{g['seed']}.jsonl"
        try:
            summary = run_episode(g["p1"](), p2=g["p2"](), stage=str(g["stage"]), seed=g["seed"], decision_ticks=30,
                              max_seconds=180, versus=True, versus_prompt="versus-4", mirrored=g["mirrored"],
                              log_path=RUNS / name, max_cost_usd=3.0,
                              config={"series": {"id": f"{label}-stage{g['stage']}", "game": 1, "games": 1},
                                      **({"options": g["options"]} if g.get("options") else {}),
                                      **({"p2_options": g["p2_options"]} if g.get("p2_options") else {})})
        except Exception as e:  # one broken game must not stop the others; it stays out of the manifest
            print(f"FAILED {name}: {type(e).__name__}: {e}", flush=True)
            return
        with lock:
            spent[0] += summary.get("total_cost_usd") or 0
            manifest.append({"stage": g["stage"], "seed": g["seed"], "p1": {"name": g["p1name"]},
                             "p2": {"name": g["p2name"]}, "log": name})
            print(f"{label} map {g['stage']:2} seed {g['seed']}: {g['p1name']} vs {g['p2name']} -> {summary['result']} "
                  f"({summary['game_seconds']} s) spent ${spent[0]:.2f}", flush=True)

    with ThreadPoolExecutor(parallel) as pool:
        list(pool.map(one, games))
    manifest.sort(key=lambda m: (m["stage"], m["seed"], m["p1"]["name"]))
    (RUNS / "sweeps" / f"{label}.json").write_text(json.dumps({"label": label, "games": manifest}, indent=1))
    print(f"{label}: {len(manifest)} games, ${spent[0]:.2f}", flush=True)


def maps_of(text: str) -> list[int]:
    return [n for part in text.split(",") for n in range(int(part.split("-")[0]), int(part.split("-")[-1]) + 1)]


if __name__ == "__main__":
    mode, label = sys.argv[1], sys.argv[2]
    if mode == "bias":
        policy, rules, maps, seeds = sys.argv[3], sys.argv[4], maps_of(sys.argv[5]), maps_of(sys.argv[6])
        noise = {"noisy": 0.3, "wild": 0.6}
        make = (lambda s: (lambda: Hint())) if policy == "hint" else (lambda s: (lambda: Noisy(s, noise[policy], policy)))
        games = [{"stage": m, "seed": s, "p1": make(s), "p2": make(s), "p1name": policy, "p2name": policy,
                  "mirrored": rules == "mirrored"} for m in maps for s in seeds]
        play(label, games, int(sys.argv[7]) if len(sys.argv) > 7 else 16, cap=0.0 + 1e9)
    elif mode == "vs":
        entries = json.loads(Path(sys.argv[3]).read_text())
        maps, seeds, parallel, cap = maps_of(sys.argv[4]), maps_of(sys.argv[5]), int(sys.argv[6]), float(sys.argv[7])
        games = []
        for e in entries:
            spec = spec_of(e)
            model = (lambda spec=spec: make_player(spec))
            for m in maps:
                for s in seeds:
                    games.append({"stage": m, "seed": s, "p1": Hint, "p2": model, "p1name": "hint", "p2name": e["name"],
                                  "mirrored": True, "p2_options": spec.options})
                    games.append({"stage": m, "seed": s, "p1": model, "p2": Hint, "p1name": e["name"], "p2name": "hint",
                                  "mirrored": True, "options": spec.options})
        play(label, games, parallel, cap)
    elif mode == "redo":
        todo = json.loads(Path(sys.argv[3]).read_text())
        games = []
        for t in todo:
            s1, s2 = spec_of(t["p1"]), spec_of(t["p2"])
            games.append({"stage": t["stage"], "seed": t["seed"], "p1": (lambda s1=s1: make_player(s1)),
                          "p2": (lambda s2=s2: make_player(s2)), "p1name": t["p1"]["name"], "p2name": t["p2"]["name"],
                          "mirrored": True, "options": s1.options, "p2_options": s2.options})
        play(label, games, int(sys.argv[4]), float(sys.argv[5]))
    else:
        raise SystemExit(__doc__)
