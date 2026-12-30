"""Why lives and bases are lost: replay each game, run every fatal turn (and the last turn of every base loss)
one frame at a time, find the bullet that did it and how its shooter and the tank got lined up, and whether
that turn's prompt had warned about it. Usage: death_analysis.py REPO RUNS OUT.jsonl LABEL..."""
import json, re, sys
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path


def sections(prompt):
    def between(a, bs):
        if a not in prompt:
            return ""
        rest = prompt.split(a, 1)[1]
        cut = min([rest.index(b) for b in bs if b in rest] or [len(rest)])
        return rest[:cut]
    return {"right_now": prompt.split("THE STAGE SO FAR")[0], "danger": between("\nDANGER:", ["ENEMIES ON THE FIELD"]),
            "driving": between("DRIVING (", ["WHERE TO SHOOT FROM", "\nDANGER:"]), "enemies": between("ENEMIES ON THE FIELD:", ["\n\n"])}


def letters(enemies_text):
    out = {}
    for m in re.finditer(r"^\s+([A-Z]\w*): \w+, \d+ hp, row ([\d.]+), col ([\d.]+)", enemies_text, re.M):
        out[(float(m[2]), float(m[3]))] = m[1]
    return out


def gap(a, b):
    if a is None or b is None:
        return None
    dx = max(0, abs(a["x"] - b["x"]) - 16)
    dy = max(0, abs(a["y"] - b["y"]) - 16)
    return round(max(dx, dy), 1)


def snap(t):
    return None if t is None else {k: t[k] for k in ("id", "x", "y", "direction", "level")}


def analyse(args):
    repo, runs, label, log = args
    sys.path.insert(0, f"{repo}/python")
    from battle_city_bench import BattleCityEnv
    from battle_city_bench.llm.prompt import my_tank
    from battle_city_bench.llm.replay import _reset, same_state
    from battle_city_bench.llm.seats import state_of
    recs = [json.loads(l) for l in open(Path(runs) / log)]
    cfg, summary = recs[0], recs[-1]
    turns = [r for r in recs if r["type"] == "turn"]
    ticks = cfg["decision_ticks"]
    rows = []
    with BattleCityEnv() as env:
        obs = _reset(env, cfg, ticks)  # exactly as the replay check does
        for i, t in enumerate(turns):
            action = t["action"]
            fatal = "YOU WERE DESTROYED" in (t.get("outcome") or "")
            last_eagle = summary.get("result") == "eagle" and i == len(turns) - 1
            if not (fatal or last_eagle):
                obs, *_ = env.step(action)
                continue
            start, me0 = obs, my_tank(obs)
            bots0 = {b["id"]: b for b in start["tanks"] if b["side"] == "bot"}
            flying0 = {b["id"] for b in start["bullets"] if b["side"] == "bot"}
            born, me_prev, death, eagle_hit = {}, me0, None, None
            done = False
            for f in range(1, ticks + 1):
                before = {b["id"]: b for b in obs["bullets"]}
                before_tanks = obs["tanks"]
                obs, _, term, trunc, info = env.step(action if f == 1 else None, ticks=1)
                now = {b["id"] for b in obs["bullets"]}
                for b in obs["bullets"]:
                    if b["side"] == "bot" and b["id"] not in flying0 and b["id"] not in born:
                        shooter = next((x for x in obs["tanks"] if x["id"] == b["tankId"]), None)
                        born[b["id"]] = {"frame": f, "shooter": snap(shooter), "me": snap(me_prev)}
                me = my_tank(obs)
                if fatal and death is None and (info["events"][0]["deaths"] or (me0 is not None and me is None)):
                    gone = [b for bid, b in before.items() if b["side"] == "bot" and bid not in now]
                    ref = me_prev or me0
                    gone.sort(key=lambda b: abs(b["x"] + 1.5 - ref["x"] - 8) + abs(b["y"] + 1.5 - ref["y"] - 8))
                    bots = [x for x in obs["tanks"] if x["side"] == "bot"] or [x for x in before_tanks if x["side"] == "bot"]
                    near = min(bots, key=lambda x: gap(x, ref), default=None)
                    death = {"frame": f, "killer": gone[0] if gone else None, "me": snap(ref),
                             "nearest_gap": gap(near, ref), "nearest_level": near and near["level"]}
                if (term or trunc) and last_eagle and info.get("result") == "eagle":
                    gone = [b for bid, b in before.items() if bid not in now]
                    e = start.get("eagle") or {}
                    gone.sort(key=lambda b: abs(b["x"] - e.get("x", 96) - 8) + abs(b["y"] - e.get("y", 192) - 8))
                    eagle_hit = {"frame": f, "bullet": gone[0] if gone else None}
                if term or trunc:
                    done = True
                    break
                if me is not None:
                    me_prev = me
            sec = sections(t.get("prompt") or "")
            names = letters(sec["enemies"])
            def letter(tank):
                return tank and names.get((round(tank["y"] / 8, 1), round(tank["x"] / 8, 1)))
            d = t["decision"]
            base = {"label": label, "model": cfg["model"], "effort": (cfg.get("options") or {}).get("effort"),
                    "stage": int(cfg["stage"]), "seed": cfg["seed"], "turn": t["turn"], "move": d.get("move"),
                    "cells": d.get("cells"), "then_face": d.get("then_face"), "fire": d.get("fire")}
            if fatal and death is not None:
                k = death["killer"]
                row = {**base, "kind": "death", "death_frame": death["frame"], "nearest_gap_px": death["nearest_gap"],
                       "nearest_level": death["nearest_level"], "start_nearest_gap_px": min((gap(x, me0) for x in bots0.values()), default=None)}
                if k is None:
                    row["cause"] = "no bullet seen (fired and hit within one frame, point-blank)"
                else:
                    s0 = bots0.get(k["tankId"])
                    row.update(killer_level=s0 and s0["level"], killer_letter=letter(s0))
                    lt = row["killer_letter"]
                    row["warned_right_now"] = bool(lt) and f"Enemy {lt} " in sec["right_now"] or (bool(lt) and f"enemy {lt} " in sec["right_now"])
                    row["warned_danger"] = bool(lt) and (f"Enemy {lt} " in sec["danger"] or f"Enemy {lt}'s" in sec["danger"])
                    drive_line = next((l for l in sec["driving"].splitlines() if l.strip().startswith(str(d.get("move")))), "")
                    row["drive_flagged"] = bool(lt) and d.get("move") in ("up", "down", "left", "right") and f"enemy {lt}'s" in drive_line
                    if k["id"] in flying0:
                        row["cause"] = "bullet already flying when the turn began"
                    else:
                        b = born.get(k["id"], {})
                        row["fire_frame"] = b.get("frame")
                        sh, mf = b.get("shooter"), b.get("me")
                        row["fire_gap_px"] = gap(sh, mf)
                        aimed0 = s0 is not None and me0 is not None and s0["aim"]["kind"] == "player" and s0["aim"]["tankId"] == me0["id"]
                        moved = lambda a, c: a is not None and c is not None and abs(a["x"] - c["x"]) + abs(a["y"] - c["y"]) > 2
                        i_moved, it_moved = moved(me0, mf), moved(s0, sh)
                        it_turned = s0 is not None and sh is not None and s0["direction"] != sh["direction"]
                        if aimed0 and not it_turned:
                            row["cause"] = "enemy already facing you with a shot when the turn began"
                        elif i_moved and not it_moved and not it_turned:
                            row["cause"] = "you drove into the line of an enemy facing that way"
                        elif it_turned and not i_moved:
                            row["cause"] = "enemy turned toward you and fired"
                        elif it_moved and not i_moved:
                            row["cause"] = "enemy drove into line with you and fired"
                        else:
                            row["cause"] = "both moved into line during the turn"
                rows.append(row)
            if last_eagle:
                b = eagle_hit and eagle_hit["bullet"]
                row = {**base, "kind": "base", "eagle_frame": eagle_hit and eagle_hit["frame"],
                       "shooter_side": b and b["side"], "own_bullet": bool(b) and me0 is not None and b["tankId"] == me0["id"]}
                prev = [x for x in turns[max(0, i - 3):i + 1]]
                row["eagle_warned_this_turn"] = any(w in sec["right_now"] for w in ("A BULLET WILL HIT THE EAGLE", "THE EAGLE IS EXPOSED", "THE EAGLE COULD BE SHOT"))
                row["eagle_warned_last_4_turns"] = any(any(w in (x.get("prompt") or "").split("THE STAGE SO FAR")[0]
                                                           for w in ("A BULLET WILL HIT THE EAGLE", "THE EAGLE IS EXPOSED", "THE EAGLE COULD BE SHOT")) for x in prev)
                row["wall_open_this_turn"] = "THE EAGLE'S WALL IS OPEN" in sec["right_now"]
                row["you_were_dead"] = me0 is None
                rows.append(row)
            # The frame-by-frame turn must end where the logged game did.
            if "after" in t and not same_state(t["after"], state_of(obs)):
                raise RuntimeError(f"{log} turn {t['turn']}: replay out of step with the log")
            if done:
                break
    return rows


if __name__ == "__main__":
    repo, runs, out = sys.argv[1], sys.argv[2], sys.argv[3]
    jobs = []
    for label in sys.argv[4:]:
        for g in json.load(open(Path(runs) / "sweeps" / f"{label}.json"))["games"]:
            jobs.append((repo, runs, label, g["log"]))
    with ProcessPoolExecutor(max_workers=24) as pool:
        results = list(pool.map(analyse, jobs))
    with open(out, "w") as f:
        for rows in results:
            for r in rows:
                f.write(json.dumps(r) + "\n")
    print(f"{len(jobs)} games, {sum(len(r) for r in results)} rows")
