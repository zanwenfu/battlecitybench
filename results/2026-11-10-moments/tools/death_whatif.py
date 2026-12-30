"""Every lost life, replayed: what killed the tank, and would standing still have saved it (free; no model; exploratory,
11 Nov 2026).

    python -I results/2026-11-10-moments/tools/death_whatif.py WORKERS OUTDIR PLAYER [PLAYER ...]          # repo root
    python -I results/2026-11-10-moments/tools/death_whatif.py WORKERS OUTDIR search-fair=LOGDIR ...       # search players

For every answer during which the player's tank was destroyed (answer i), in every base game (maps 1-35, variations
6-8), each from a fresh exact replay of the log (each replayed turn checked against the logged state after it):
  real       the logged answer i, frame by frame (must reproduce the loss: the check). The killing bullet is the enemy
             bullet that vanished in the frame the tank did or the one before, nearest the tank (within 28 px of its box centre); recorded:
             its owner, whether it was already flying when answer i began, the owner's position and facing then, and
             whether the owner was on the field then (else it appeared during the answer). A bullet fired and hit
             within one frame never shows: then the owner is the adjacent enemy facing the tank ('point_blank').
  stay       stand still without firing for answers i and i+1 (facing as before): destroyed during answer i? within 1 s?
  stay_prev  stand still without firing for answers i-1 and i: destroyed within those two answers?
Read together: 'stay' survives answer i -> answer i's own move took the tank into the shot; 'stay' dies but 'stay_prev'
survives -> answer i-1 put it there; both die -> standing still for the last second would not have saved it.
The enemies draw from one seeded random stream, so a changed answer can change later draws: each outcome is one draw.
Writes OUTDIR/death_whatif_<PLAYER>.jsonl.
"""
import json
import sys
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(ROOT / "python"))
sys.path.insert(0, str(Path(__file__).resolve().parent))
from ahead_whatif import LABELS  # noqa: E402
from duel_whatif import run  # noqa: E402

STAY = {"move": "stop", "fire": False}
NEAR_PX = 28  # a bullet touching the tank's box edge can be ~20 px (Manhattan) from its centre
DEAD = "YOU WERE DESTROYED"


def me_of(state):
    return next((t for t in state["tanks"] if t["side"] == "player"), None)


def lined(owner, me):
    """The owner's bullet path (3 px wide, from the middle of its front) crosses my 16 x 16 box, ahead of it."""
    d = owner["direction"]
    if d in ("up", "down"):
        if not (me["x"] - 1.5 < owner["x"] + 8 < me["x"] + 16 + 1.5):
            return False
        return me["y"] < owner["y"] if d == "up" else me["y"] > owner["y"]
    if not (me["y"] - 1.5 < owner["y"] + 8 < me["y"] + 16 + 1.5):
        return False
    return me["x"] < owner["x"] if d == "left" else me["x"] > owner["x"]


def died_in(start, frames):
    me0 = me_of(start)
    if me0 is None:
        return None
    for f, st in enumerate(frames, 1):
        if not any(t["id"] == me0["id"] for t in st["tanks"]):
            return f
    return None


def killer(start, frames):
    me0 = me_of(start)
    res = {"died_f": None, "bullet": None, "owner": None, "in_flight": None, "owner_at_start": None,
           "owner_lined_at_start": None, "me0": me0 and {k: me0[k] for k in ("x", "y", "direction")}}
    if me0 is None:
        return res
    prev = prev2 = start
    for f, st in enumerate(frames, 1):
        if not any(t["id"] == me0["id"] for t in st["tanks"]):
            me_prev = next((t for t in prev["tanks"] if t["id"] == me0["id"]), me0)
            cx, cy = me_prev["x"] + 8, me_prev["y"] + 8
            now = {b["id"] for b in st["bullets"]}
            seen = {b["id"]: b for b in prev2["bullets"]}
            seen.update({b["id"]: b for b in prev["bullets"]})
            gone = [b for b in seen.values() if b["id"] not in now and b["side"] != "player"]
            gone = [b for b in gone if abs(b["x"] + 1.5 - cx) + abs(b["y"] + 1.5 - cy) <= NEAR_PX]
            res["died_f"] = f
            if gone:
                b = min(gone, key=lambda b: abs(b["x"] + 1.5 - cx) + abs(b["y"] + 1.5 - cy))
                res["bullet"] = {k: b[k] for k in ("id", "tankId", "x", "y", "direction")}
                res["owner"] = b["tankId"]
                b0 = next((x for x in start["bullets"] if x["id"] == b["id"]), None)
                res["in_flight"] = b0 is not None
                res["bullet_at_start"] = b0 and {k: b0[k] for k in ("x", "y", "direction")}
                o0 = next((t for t in start["tanks"] if t["id"] == b["tankId"]), None)
                res["owner_at_start"] = o0 and {k: o0[k] for k in ("x", "y", "direction", "level", "hp")}
                res["owner_lined_at_start"] = o0 is not None and lined(o0, me0)
            if not gone:
                # Point blank: a bullet fired and hit within one frame never shows in a state. The owner is the enemy
                # next to the tank in the frame before, facing it with its path across the tank.
                near = [t for t in prev["tanks"] if t["side"] == "bot" and lined(t, me_prev)
                        and abs(t["x"] - me_prev["x"]) + abs(t["y"] - me_prev["y"]) <= 32]
                if near:
                    o = min(near, key=lambda t: abs(t["x"] - me_prev["x"]) + abs(t["y"] - me_prev["y"]))
                    res["owner"], res["in_flight"], res["point_blank"] = o["id"], False, True
                    o0 = next((t for t in start["tanks"] if t["id"] == o["id"]), None)
                    res["owner_at_start"] = o0 and {k: o0[k] for k in ("x", "y", "direction", "level", "hp")}
                    res["owner_lined_at_start"] = o0 is not None and lined(o0, me0)
            me_at = next((t for t in prev["tanks"] if t["id"] == me0["id"]), None)
            res["me_last"] = me_at and {k: me_at[k] for k in ("x", "y", "direction")}
            return res
        prev2, prev = prev, st
    return res


def game_job(args):
    player, path = args
    from battle_city_bench import BattleCityEnv
    recs = [json.loads(line) for line in open(path)]
    cfg, turns = recs[0], [r for r in recs if r["type"] == "turn"]
    deaths = [i for i, t in enumerate(turns) if DEAD in (t.get("outcome") or "")]
    rows = []
    if not deaths:
        return rows
    with BattleCityEnv() as env:
        for i in deaths:
            row = {"player": player, "map": int(cfg["stage"]), "variation": int(cfg["seed"]), "turn": turns[i]["turn"],
                   "i": i, "action": turns[i]["action"], "prev_action": turns[i - 1]["action"] if i else None}
            start, frames = run(env, cfg, turns, i, [turns[i]["action"]])
            row["real"] = killer(start, frames)
            row["check"] = row["real"]["died_f"] is not None
            start, frames = run(env, cfg, turns, i, [STAY, STAY])
            f = died_in(start, frames)
            row["stay"] = {"died_f": f, "died_now": f is not None and f <= cfg["decision_ticks"], "died_1s": f is not None}
            if i:
                start, frames = run(env, cfg, turns, i - 1, [STAY, STAY])
                f = died_in(start, frames)
                row["stay_prev"] = {"died_f": f, "died": f is not None,
                                    "on_field": me_of(start) is not None}
            rows.append(row)
    return rows


def main(workers, outdir, specs):
    Path(outdir).mkdir(parents=True, exist_ok=True)
    for spec in specs:
        if "=" in spec:
            player, logdir = spec.split("=", 1)
            paths = []
            for path in sorted(Path(logdir).glob("*.jsonl")):
                cfg = json.loads(open(path).readline())
                if 1 <= int(cfg["stage"]) <= 35 and 6 <= int(cfg["seed"]) <= 8 and cfg.get("mode") == "turn":
                    paths.append(path)
        else:
            player = spec
            manifest = json.loads(next((ROOT / "results").glob(f"*/sweeps/{LABELS[player]}.json")).read_text())
            paths = [ROOT / "runs" / g["log"] for g in manifest["games"]
                     if 1 <= int(g["stage"]) <= 35 and 6 <= int(g["seed"]) <= 8]
        with ProcessPoolExecutor(max_workers=workers) as pool:
            results = list(pool.map(game_job, [(player, p) for p in paths]))
        rows = [r for rs in results for r in rs]
        with open(Path(outdir) / f"death_whatif_{player}.jsonl", "w") as f:
            for r in rows:
                f.write(json.dumps(r) + "\n")
        print(player, len(paths), "games,", len(rows), "lives lost;", sum(not r["check"] for r in rows), "failed the check",
              flush=True)


if __name__ == "__main__":
    main(int(sys.argv[1]), sys.argv[2], sys.argv[3:])
