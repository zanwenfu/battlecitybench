"""Part 1 of research_notes/group_games_plan_2026-11-12.md: scripts only, one against one and one against two under
the rules of the model games of one against two, at nine levels of strength (free: no model, no key).

    python -I results/2026-11-12-group-games/tools/ladder_play.py OUT.jsonl [WORKERS]            # the 2,592 games
    python -I results/2026-11-12-group-games/tools/ladder_play.py OUT.jsonl [WORKERS] check      # the known-answer check
    python -I results/2026-11-12-group-games/tools/ladder_play.py OUT.jsonl [WORKERS] small      # 1 map, 1 seed (a smoke test)

Rules: sides start, a destroyed tank returns at its start, no eagles, 3 lives a tank, 60 s, one answer every 30 frames,
all tanks answering together (results/2026-11-06-new-rules/tools/arena_scripts.py's side_games at pace 30, 60 s).
The lone tank is slot 0 and always plays at full strength; the other side's tanks give a random answer with
probability eps each turn. Every game records each kill (frame, killer, victim) and, with two opponents, where every
tank was after each turn.
check: the dodger against two dodgers on the 72 games of script-tests/per-game-paced.jsonl (tag
ota-pace30-dodger-v-2dodgers) must give that file's kills, deaths and result, game by game.
"""
import json
import random
import sys
from multiprocessing import Pool
from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(ROOT / "python"))

DIRS = ("up", "down", "left", "right")
CORE = (1, 10, 12, 13, 15, 17, 20, 25, 28, 29, 30, 34)
SEEDS = (6, 7, 8)
LEVELS = (0.0, 0.1, 0.2, 0.3, 0.4, 0.5, 0.6, 0.7, 0.8)


# ---- copied unchanged from results/2026-11-06-new-rules/tools/arena_scripts.py ----
def me_of(view, slot):
    t = view["tanks"][0] if view["tanks"] else None
    return t if t is not None and t.get("player") == slot else None


def enemies(view, slot):
    teams = view["arena"]["teams"]
    return [t for t in view["tanks"] if t.get("player") not in (None, slot) and teams[t["player"]] != teams[slot]]


def clear_line(me):
    best = [(me["sight"][d]["distance"], d) for d in DIRS if me["sight"][d]["kind"] == "bot" and me["sight"][d]["bricks"] == 0]
    return min(best)[1] if best else None


def toward(me, target):
    dx, dy = target["x"] - me["x"], target["y"] - me["y"]
    if abs(dx) >= abs(dy):
        return "right" if dx > 0 else "left"
    return "down" if dy > 0 else "up"


def wander(view, slot, rng):
    return {"move": rng.choice(DIRS + ("stop",)), "fire": rng.random() < 0.5}


def hunter(view, slot, rng):
    """Shoots when it has a clear line; otherwise drives to the nearest spot it can shoot from, then toward the nearest enemy."""
    me = me_of(view, slot)
    if me is None:
        return {"move": "stop", "fire": True}
    d = clear_line(me)
    if d:
        return {"move": "stop", "face": d, "fire": True}
    if me.get("shots"):
        s = min(me["shots"], key=lambda x: x["ticks"])
        return {"move": s["drive"], "distance": max(1.0, s["distance"]), "face": s["face"], "fire": True}
    foes = enemies(view, slot)
    if foes:
        near = min(foes, key=lambda t: abs(t["x"] - me["x"]) + abs(t["y"] - me["y"]))
        return {"move": toward(me, near), "fire": True}
    return {"move": "stop", "fire": True}


def dodger(view, slot, rng):
    """A hunter that first gets out of incoming bullets and lines of fire, and prefers shooting spots no one else covers."""
    me = me_of(view, slot)
    if me is None:
        return {"move": "stop", "fire": True}
    for threat in sorted(me.get("threats") or [], key=lambda x: x["ticks"]):
        ways = [w for w in threat.get("dodges") or [] if w.get("clear", True)]
        if ways:
            return {"move": ways[0]["direction"], "distance": max(1.0, ways[0].get("distance") or 16.0), "fire": True}
    d = clear_line(me)
    if d:
        return {"move": "stop", "face": d, "fire": True}
    for t in enemies(view, slot):
        aim = t.get("aim") or {}
        if aim.get("kind") == "bot" and aim.get("tankId") == me["id"] and aim.get("bricks") == 0:
            ways = [w for w in aim.get("dodges") or [] if w.get("clear", True)]
            if ways:
                return {"move": ways[0]["direction"], "distance": max(1.0, ways[0].get("distance") or 16.0), "fire": True}
    if me.get("shots"):
        safe = [s for s in me["shots"] if not [x for x in s.get("intoLineOf") or [] if x != s["tankId"]]] or me["shots"]
        s = min(safe, key=lambda x: x["ticks"])
        return {"move": s["drive"], "distance": max(1.0, s["distance"]), "face": s["face"], "fire": True}
    foes = enemies(view, slot)
    if foes:
        near = min(foes, key=lambda t: abs(t["x"] - me["x"]) + abs(t["y"] - me["y"]))
        return {"move": toward(me, near), "fire": True}
    return {"move": "stop", "fire": True}
# ---- end of the copy ----


BASE = {"hunter": hunter, "dodger": dodger}


def policy(family, eps):
    base = BASE[family]
    if eps <= 0:
        return base

    def weaker(view, slot, rng):
        return wander(view, slot, rng) if rng.random() < eps else base(view, slot, rng)
    return weaker


def play(g):
    from battle_city_bench.env import BattleCityEnv
    n = 1 + g["n_team"]
    teams = ([0] + [1] * g["n_team"]) if g["lone_end"] == 0 else ([1] + [0] * g["n_team"])
    pol = [policy(g["family"], 0.0)] + [policy(g["family"], g["eps"])] * g["n_team"]
    rng = random.Random(f"{g['family']}/{g['eps']}/{g['n_team']}/{g['stage']}/{g['seed']}/{g['lone_end']}")
    events, pos = [], []
    with BattleCityEnv() as env:
        obs, _ = env.reset(stage=str(g["stage"]), seed=g["seed"], players=["agent"] * n, ticks_per_step=1, max_ticks=60 * 60,
                           text=False, arena={"teams": teams, "starts": "sides", "respawn": "start", "eagles": False})
        start = obs["tick"]
        prev = [[0] * n for _ in range(n)]
        done, info = False, {}
        while not done:
            actions = [pol[i](obs["views"][i], i, rng) for i in range(n)]
            obs, _, term, trunc, info = env.step(actions, ticks=30)
            done = term or trunc
            a = obs["arena"]
            for q in range(n):
                for v in range(n):
                    for _ in range(a["kills"][q][v] - prev[q][v]):
                        events.append([obs["tick"], q, v])
            prev = [row[:] for row in a["kills"]]
            if g["n_team"] == 2:
                where = {t["player"]: [t["x"], t["y"]] for t in obs["tanks"] if t.get("player") is not None}
                pos.append([where.get(i) for i in range(n)])
        a = obs["arena"]
    return {**g, "teams": teams, "lone": 0, "result": info.get("result"), "start_tick": start, "end_tick": obs["tick"],
            "kills": [sum(r) for r in a["kills"]], "matrix": a["kills"], "deaths": a["deaths"], "freezes": a["freezes"],
            "events": events, "pos": pos}


def games(mode):
    if mode == "check":
        return [{"family": "dodger", "eps": 0.0, "n_team": 2, "stage": m, "seed": s, "lone_end": e}
                for m in CORE for s in SEEDS for e in (0, 1)]
    maps, seeds = ((1,), (6,)) if mode == "small" else (CORE, SEEDS)
    return [{"family": f, "eps": eps, "n_team": k, "stage": m, "seed": s, "lone_end": e}
            for f in ("dodger", "hunter") for eps in LEVELS for k in (1, 2) for m in maps for s in seeds for e in (0, 1)]


if __name__ == "__main__":
    out = Path(sys.argv[1])
    workers = int(sys.argv[2]) if len(sys.argv) > 2 else 1
    mode = sys.argv[3] if len(sys.argv) > 3 else "full"
    todo = games(mode)
    print(len(todo), "games", flush=True)
    with Pool(workers) as pool:
        rows = pool.map(play, todo, chunksize=4)
    out.parent.mkdir(parents=True, exist_ok=True)
    out.write_text("".join(json.dumps(r) + "\n" for r in rows))
    if mode == "check":
        ref = [json.loads(x) for x in open(ROOT / "results/2026-11-06-new-rules/script-tests/per-game-paced.jsonl")]
        ref = {(r["stage"], r["seed"], tuple(r["teams"])): r for r in ref if r["tag"] == "ota-pace30-dodger-v-2dodgers"}
        bad = 0
        for r in rows:
            want = ref[(r["stage"], r["seed"], tuple(r["teams"]))]
            same = r["kills"] == want["kills"] and r["deaths"] == want["deaths"] and r["result"] == want["result"]
            bad += not same
        print(f"check: {len(rows) - bad} of {len(rows)} games give the earlier run's kills, deaths and result;",
              "passed" if not bad else "FAILED")
        sys.exit(1 if bad else 0)
