"""The duel diagnosis: replay every finished game of the duel round robin in the engine, find where the two sides stop
being mirror images, and play two single-answer counterfactuals at that point. No model is called.

For each game (the 700 of results/paper/make_versus_tables.py's Table V1):
- replay check: every logged checkpoint and the final result must come out exactly as logged;
- per turn: are the two answers mirror images (env actions turned 180 degrees: move and face turned, fire and distance
  the same), are the tank positions mirror images, is the whole state a mirror image (the two players' views give the
  same game state: tanks with facing, cooldowns, shields and motion, bullets, terrain, eagles, power-ups, lives;
  physical() leaves out ids, colours and the hints worked out from the state);
- k = the first turn after which the state is not a mirror image (the first answer that made a difference);
- for a decided game, two counterfactuals from turn k on: (a) the loser plays the winner's answer at k (turned), (b) the
  winner plays the loser's answer at k (turned); every other answer of both sides as logged (open loop). The result is
  the new outcome, or "unresolved" when the logged answers run out before the game ends.

Usage, from the repository root: python results/2026-11-04-duel-diagnosis/tools/diagnose.py LOGDIR OUT.jsonl [WORKERS]
LOGDIR holds the unpacked .jsonl logs (tools/unpack.py)."""
from __future__ import annotations

import json
import sys
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path

REPO = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(REPO / "python"))

# Table V1's sweeps (results/paper/make_versus_tables.py)
SWEEPS = ("v4m-hl", "v4m-lj", "v4m-hj", "d35-hl", "d35-lj", "d35-hj", "top-oh-t", "top-ol-t", "top-oj-t", "top-sh-t",
          "top-sl-t", "top-sj-t", "top-os-t", "top-oh", "top-ol", "top-oj", "top-sh", "top-sl", "top-sj", "top-os",
          "top-sl-r", "jev-r1", "jev-r2", "cut8-r1", "cut8-r2")
FINISHED = {"p1", "p2", "draw", "timeout"}
TURN = {"up": "down", "down": "up", "left": "right", "right": "left", "stop": "stop"}
SIZE = 208 - 16  # field size minus a tank: a tank at (x, y) turned is at (SIZE - x, SIZE - y)
IGNORE = {"id", "tankId", "color"}


def turned(action: dict) -> dict:
    out = dict(action)
    out["move"] = TURN[action["move"]]
    if "face" in action:
        out["face"] = TURN[action["face"]]
    return out


def strip(x):
    if isinstance(x, dict):
        return {k: strip(v) for k, v in x.items() if k not in IGNORE}
    if isinstance(x, list):
        return [strip(v) for v in x]
    return x


TANK = ("side", "level", "x", "y", "direction", "hp", "helmet", "frozen", "slide", "withPowerUp", "player", "cooldown",
        "fireReady", "moving")
BULLET = ("side", "x", "y", "direction", "speed", "owner")


def physical(view: dict) -> dict:
    """The game state in a player's view, without the hints worked out from it (sight, shots, threats, routes...) and
    without ids, which differ between the two sides by construction."""
    key = lambda d: json.dumps(d, sort_keys=True)
    return {
        "tanks": sorted(({k: t.get(k) for k in TANK} for t in view["tanks"]), key=key),
        "bullets": sorted(({k: b.get(k) for k in BULLET} for b in view["bullets"]), key=key),
        "players": [strip(p) for p in view["players"]],
        "powerUps": sorted((strip(p) for p in view["powerUps"]), key=key),
        "spawning": sorted((strip(p) for p in view["spawning"]), key=key),
        **{k: view.get(k) for k in ("eagle", "topEagle", "terrain", "status", "loseReason")},
    }


def mirrored_state(obs: dict) -> bool:
    a, b = obs["views"]
    return physical(a) == physical(b)


def mirrored_positions(after: dict) -> bool:
    p1, p2 = after.get("p1"), after.get("p2")
    if p1 is None or p2 is None:
        return p1 is None and p2 is None
    return [SIZE - p1[0], SIZE - p1[1]] == list(p2)


def table_games(logdir: Path) -> list[dict]:
    manifests = {p.stem: json.loads(p.read_text()) for p in sorted(REPO.glob("results/*/sweeps/*.json"))}
    out = []
    for label in SWEEPS:
        for g in manifests[label]["games"]:
            path = logdir / Path(g["log"]).name
            recs = [json.loads(line) for line in path.read_text().splitlines() if line.strip()]
            s = recs[-1]
            if s["type"] != "summary" or s.get("api_error") or s["result"] not in FINISHED:
                continue
            if g["p1"]["name"] == g["p2"]["name"]:
                continue
            out.append({"sweep": label, "log": path.name, "stage": int(g["stage"]), "seed": g["seed"],
                        "p1": g["p1"]["name"], "p2": g["p2"]["name"], "path": str(path)})
    return out


def play(env, config: dict, actions: list[list[dict]]) -> dict:
    """Play these actions from the start; stop at the game's end. Returns the end and per-turn states."""
    from battle_city_bench.llm.replay import _reset
    from battle_city_bench.llm.seats import state_of
    _reset(env, config, config.get("decision_ticks", 30))
    states, mirror = [], []
    for pair in actions:
        obs, _, terminated, truncated, info = env.step(pair)
        states.append(state_of(obs))
        mirror.append(mirrored_state(obs))
        if terminated or truncated:
            return {"result": info.get("result"), "tick": obs["tick"], "turns": len(states), "states": states,
                    "mirror": mirror, "eagles": [obs["eagle"]["broken"] if obs.get("eagle") else None,
                                                  obs["topEagle"]["broken"] if obs.get("topEagle") else None]}
    return {"result": "unresolved", "tick": obs["tick"], "turns": len(states), "states": states, "mirror": mirror,
            "eagles": None}


def diagnose(game: dict) -> dict:
    from battle_city_bench.env import BattleCityEnv
    from battle_city_bench.llm.seats import same_state
    recs = [json.loads(line) for line in Path(game["path"]).read_text().splitlines() if line.strip()]
    config = next(r for r in recs if r["type"] == "config")
    summary = recs[-1]
    turns = [r for r in recs if r["type"] == "turn"]
    actions = [t["actions"] for t in turns]
    out = dict(game)
    out.pop("path")
    out.update(result=summary["result"], game_seconds=summary["game_seconds"], turns=len(turns),
               eagles=summary.get("eagles"), deaths=[summary.get("deaths"), summary.get("p2", {}).get("deaths")])
    with BattleCityEnv() as env:
        base = play(env, config, actions)
        problems = [t["turn"] for t, s in zip(turns, base["states"]) if t.get("after") and not same_state(t["after"], s)]
        if base["result"] != summary["result"] or base["turns"] != len(turns):
            problems.append(f"end: replay {base['result']} after {base['turns']} turns, log {summary['result']} after "
                            f"{len(turns)}")
        out["replay_problems"] = problems
        out["end_tick"] = base["tick"]
        out["answer_mirror"] = [a[1] == turned(a[0]) for a in actions]
        out["position_mirror"] = [mirrored_positions(t["after"]) for t in turns]
        out["state_mirror"] = base["mirror"]
        k = next((i for i, m in enumerate(base["mirror"]) if not m), None)  # 0-based index of the first such turn
        out["k"] = None if k is None else k + 1
        out["k_tick"] = None if k is None else turns[k]["tick"]
        out["k_actions"] = None if k is None else actions[k]
        out["k_decisions"] = None if k is None else [
            {f: turns[k]["decision"].get(f) for f in ("move", "fire", "cells", "then_face", "plan")},
            {f: turns[k]["p2"]["decision"].get(f) for f in ("move", "fire", "cells", "then_face", "plan")}]
        out["k_prompt"] = None if k is None else turns[k]["prompt"]
        out["k_p2_prompt"] = None if k is None else turns[k]["p2"]["prompt"]
        out["counterfactual"] = {}
        if k is not None and summary["result"] in ("p1", "p2"):
            w = 0 if summary["result"] == "p1" else 1
            for name, src in (("loser_copies_winner", w), ("winner_copies_loser", 1 - w)):
                alt = [list(a) for a in actions]
                alt[k][1 - src] = turned(actions[k][src])  # the other side plays src's answer, turned
                cf = play(env, config, alt)
                out["counterfactual"][name] = {"result": cf["result"], "tick": cf["tick"], "turns": cf["turns"],
                                               "mirror_after_k": cf["mirror"][k] if len(cf["mirror"]) > k else None}
    return out


if __name__ == "__main__":
    logdir, target = Path(sys.argv[1]), Path(sys.argv[2])
    workers = int(sys.argv[3]) if len(sys.argv) > 3 else 4
    games = table_games(logdir)
    print(len(games), "games", flush=True)
    only = sys.argv[4:]  # optional: only these log names (for a quick check)
    if only:
        games = [g for g in games if g["log"] in only]
    with ProcessPoolExecutor(max_workers=workers) as pool, open(target, "w") as f:
        for i, row in enumerate(pool.map(diagnose, games, chunksize=4)):
            f.write(json.dumps(row) + "\n")
            if (i + 1) % 50 == 0:
                print(i + 1, "done", flush=True)
