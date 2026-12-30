"""Every enemy destroyed, traced to the shot that destroyed it (free; no model; exploratory, 11 Nov 2026).

    python -I results/2026-11-10-moments/tools/kill_frames.py WORKERS OUTDIR PLAYER [PLAYER ...]          # repo root
    python -I results/2026-11-10-moments/tools/kill_frames.py WORKERS OUTDIR search-fair=LOGDIR ...       # search players

Each base game (maps 1-35, variations 6-8) is replayed exactly from its log, once, every answer checked against the
logged state after it. The answers that end with an enemy destroyed, and the three before each, are run one frame at a
time; the rest whole. In those frames: every bullet of the player's as it first appears (the answer and frame it was
fired in, its direction, where the player and every enemy were then), and every enemy that vanishes with a player's
bullet vanishing within 28 px of its centre in that frame or the one before (the killing bullet). For each kill:
the answer the killing bullet was fired in, whether the enemy was in that bullet's path at that frame (else it drove
into it, or was not yet on the field), and where the enemy was at the start of that answer (to find its letter in the
turn text). A bullet fired more than three answers before the kill is marked 'fired earlier'; an enemy destroyed with
no bullet near it is a point-blank shot when the player's tank was next to it and facing it (a bullet fired and
hit within one frame never shows), else it has no shot (a grenade).
Writes OUTDIR/kill_frames_<PLAYER>.jsonl.
"""
import json
import re
import sys
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(ROOT / "python"))
sys.path.insert(0, str(Path(__file__).resolve().parent))
from ahead_whatif import LABELS  # noqa: E402
from attack_frames import trim  # noqa: E402

NEAR_PX = 28
BACK = 3
KILLED = re.compile(r"destroyed (\d+) enem")


def in_path(b, t):
    """Bullet b (3 px, listed by its top-left corner) flying b['direction'] would cross tank t's 16 x 16 box ahead."""
    bx, by, d = b["x"] + 1.5, b["y"] + 1.5, b["direction"]
    if d in ("up", "down"):
        if not (t["x"] - 1.5 < bx < t["x"] + 16 + 1.5):
            return False
        return t["y"] < by if d == "up" else t["y"] + 16 > by
    if not (t["y"] - 1.5 < by < t["y"] + 16 + 1.5):
        return False
    return t["x"] < bx if d == "left" else t["x"] + 16 > bx


def facing(me, t):
    """Tank t lies across the path of a bullet from my front (3 px wide, from the middle of my front), ahead of me."""
    d = me["direction"]
    if d in ("up", "down"):
        if not (t["x"] - 1.5 < me["x"] + 8 < t["x"] + 16 + 1.5):
            return False
        return t["y"] < me["y"] if d == "up" else t["y"] > me["y"]
    if not (t["y"] - 1.5 < me["y"] + 8 < t["y"] + 16 + 1.5):
        return False
    return t["x"] < me["x"] if d == "left" else t["x"] > me["x"]


def pos(t):
    return t and {k: t[k] for k in ("x", "y", "direction", "level", "hp")}


def game_job(args):
    player, path = args
    from battle_city_bench import BattleCityEnv
    from battle_city_bench.llm.replay import _reset
    from battle_city_bench.llm.seats import same_state, state_of
    recs = [json.loads(line) for line in open(path)]
    cfg, turns = recs[0], [r for r in recs if r["type"] == "turn"]
    kill_at = [i for i, t in enumerate(turns) if KILLED.search(t.get("outcome") or "")]
    need = {j for i in kill_at for j in range(max(0, i - BACK), i + 1)}
    born, starts, kills = {}, {}, []
    with BattleCityEnv() as env:
        obs = _reset(env, cfg, cfg["decision_ticks"])
        for j, t in enumerate(turns):
            if j in need:
                prev2 = prev = start = trim(obs)
                starts[j] = {x["id"]: pos(x) for x in start["tanks"] if x["side"] == "bot"}
                me = next((x for x in start["tanks"] if x["side"] == "player"), None)
                for f in range(1, cfg["decision_ticks"] + 1):
                    obs, _, term, trunc, _ = env.step(t["action"] if f == 1 else None, ticks=1)
                    st = trim(obs)
                    me = next((x for x in st["tanks"] if x["side"] == "player"), me)
                    old = {b["id"] for b in prev["bullets"]}
                    for b in st["bullets"]:
                        if b["side"] == "player" and b["id"] not in old and b["id"] not in born:
                            born[b["id"]] = {"j": j, "f": f, "dir": b["direction"], "b": {k: b[k] for k in ("x", "y")},
                                             "me": me and {k: me[k] for k in ("x", "y", "direction")},
                                             "bots": {x["id"]: pos(x) | {"in_path": in_path(b, x)}
                                                      for x in st["tanks"] if x["side"] == "bot"}}
                    now_t = {x["id"] for x in st["tanks"]}
                    now_b = {b["id"] for b in st["bullets"]}
                    seen = {b["id"]: b for b in prev2["bullets"]}
                    seen.update({b["id"]: b for b in prev["bullets"]})
                    gone = [b for b in seen.values() if b["id"] not in now_b and b["side"] == "player"]
                    for x in prev["tanks"]:
                        if x["side"] != "bot" or x["id"] in now_t:
                            continue
                        cx, cy = x["x"] + 8, x["y"] + 8
                        near = [b for b in gone if abs(b["x"] + 1.5 - cx) + abs(b["y"] + 1.5 - cy) <= NEAR_PX]
                        k = {"player": player, "map": int(cfg["stage"]), "variation": int(cfg["seed"]),
                             "turn": t["turn"], "i": j, "tank": x["id"], "level": x.get("level"), "at_kill": pos(x),
                             "bullet": None}
                        # the player as it was in this frame (it may have turned to face the enemy in it) or the one before
                        cands = [y for st_ in (st, prev) for y in st_["tanks"] if y["side"] == "player"]
                        mp = next((y for y in cands if abs(x["x"] - y["x"]) + abs(x["y"] - y["y"]) <= 32 and facing(y, x)), None)
                        if not near and mp:
                            # Point blank: a bullet fired and hit within one frame never shows in a state.
                            k.update(bullet="point blank", fired="found", point_blank=True, fired_turn=t["turn"],
                                     fired_i=j, fired_f=f, dir=mp["direction"],
                                     me_at_fire={q: mp[q] for q in ("x", "y", "direction")}, on_field_at_fire=True,
                                     in_path_at_fire=True, target_at_fire=pos(x),
                                     target_at_start=starts.get(j, {}).get(x["id"]), frames_to_kill=0)
                        elif near:
                            b = min(near, key=lambda b: abs(b["x"] + 1.5 - cx) + abs(b["y"] + 1.5 - cy))
                            k["bullet"] = b["id"]
                            bi = born.get(b["id"])
                            if bi is None:
                                k["fired"] = "earlier"
                            else:
                                tgt = bi["bots"].get(x["id"])
                                k.update(fired="found", fired_turn=turns[bi["j"]]["turn"], fired_i=bi["j"], fired_f=bi["f"],
                                         dir=bi["dir"], me_at_fire=bi["me"], b_at_fire=bi["b"],
                                         on_field_at_fire=tgt is not None, in_path_at_fire=bool(tgt and tgt["in_path"]),
                                         target_at_fire=tgt, target_at_start=starts.get(bi["j"], {}).get(x["id"]),
                                         frames_to_kill=(j - bi["j"]) * cfg["decision_ticks"] + f - bi["f"])
                        kills.append(k)
                    prev2, prev = prev, st
                    if term or trunc:
                        break
            else:
                obs, _, term, trunc, _ = env.step(t["action"])
            if "after" in t and not (term or trunc) and not same_state(t["after"], state_of(obs)):
                raise RuntimeError(f"{Path(path).name} turn {t['turn']}: replay out of step with the log")
            if term or trunc:
                break
    logged = sum(int(KILLED.search(turns[i]["outcome"])[1]) for i in kill_at)
    return kills, logged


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
        rows = [k for ks, _ in results for k in ks]
        logged = sum(n for _, n in results)
        with open(Path(outdir) / f"kill_frames_{player}.jsonl", "w") as f:
            for r in rows:
                f.write(json.dumps(r) + "\n")
        print(player, len(paths), "games,", len(rows), "kills traced of", logged, "logged;",
              sum(r["bullet"] is None for r in rows), "with no bullet;", sum(bool(r.get("point_blank")) for r in rows), "point blank;", sum(r.get("fired") == "earlier" for r in rows),
              "fired earlier", flush=True)


if __name__ == "__main__":
    main(int(sys.argv[1]), sys.argv[2], sys.argv[3:])
