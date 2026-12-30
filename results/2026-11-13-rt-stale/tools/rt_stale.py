"""Real-time answers, replayed frame by frame: what each in-place shot met when the answer took effect (free; no model).
Plan: research_notes/rt_stale_plan_2026-11-13.md.

    python -I results/2026-11-13-rt-stale/tools/rt_stale.py WORKERS OUT.jsonl LABEL [LABEL ...]     # repo root; e.g. rt35-opus

One row per answer that fires in place (stay or turn, and fire) of player 0, with: delay (frames), the direction, what
LINES OF FIRE showed that way in the text the model read, the target's id, whether the target is in the tank's line at
the frame the answer took effect, and the kills by bullets fired in the 60 frames from then (victim id, bullet direction).
A 'game' row per game with the replay check.
"""
import json
import sys
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(ROOT / "python"))
sys.path.insert(0, str(ROOT / "results/2026-11-10-moments/tools"))
from attack_frames import trim  # noqa: E402
from turn_table import parse  # noqa: E402

NEAR_PX = 28
DIRS = ("up", "down", "left", "right")
WINDOW = 60


def in_line(me, bot, d):
    if me is None or bot is None:
        return False
    if d in ("up", "down"):
        ahead = bot["y"] < me["y"] if d == "up" else bot["y"] > me["y"]
        return ahead and abs(bot["x"] - me["x"]) < 16
    ahead = bot["x"] < me["x"] if d == "left" else bot["x"] > me["x"]
    return ahead and abs(bot["y"] - me["y"]) < 16


def game_job(path):
    from battle_city_bench import BattleCityEnv
    from battle_city_bench.llm.replay import _reset
    from battle_city_bench.llm.seats import same_state, state_of
    recs = [json.loads(l) for l in open(path, encoding="utf-8") if l.strip()]
    cfg = next(r for r in recs if r["type"] == "config")
    inputs = {r["tick"]: r["action"] for r in recs if r["type"] == "input" and r.get("player", 0) == 0}
    turns = [r for r in recs if r["type"] == "turn" and r.get("player", 0) == 0]
    checks = {r["tick"]: r["at"] for r in turns if "at" in r}
    summ = next((r for r in recs if r["type"] == "summary"), None)
    end = summ["end_tick"] if summ else max(checks) + 1
    frames, problems, kills, born = {}, [], [], {}
    with BattleCityEnv() as env:
        obs = _reset(env, cfg, 1)
        prev2 = prev = trim(obs)
        while obs["tick"] < end:
            tick = obs["tick"]
            frames[tick] = prev
            if tick in checks and not same_state(checks[tick], state_of(obs)):
                problems.append(tick)
            obs, _, term, trunc, _ = env.step(inputs.get(tick), ticks=1)
            st = trim(obs)
            old = {b["id"] for b in prev["bullets"]}
            for b in st["bullets"]:
                if b["side"] == "player" and b["id"] not in old and b["id"] not in born:
                    born[b["id"]] = (obs["tick"], b["direction"])
            now_t, now_b = {x["id"] for x in st["tanks"]}, {b["id"] for b in st["bullets"]}
            seen = {b["id"]: b for b in prev2["bullets"]}
            seen.update({b["id"]: b for b in prev["bullets"]})
            gone = [b for b in seen.values() if b["id"] not in now_b and b["side"] == "player"]
            for x in prev["tanks"]:
                if x["side"] != "bot" or x["id"] in now_t:
                    continue
                cx, cy = x["x"] + 8, x["y"] + 8
                near = [b for b in gone if abs(b["x"] + 1.5 - cx) + abs(b["y"] + 1.5 - cy) <= NEAR_PX]
                if near:
                    b = min(near, key=lambda b: abs(b["x"] + 1.5 - cx) + abs(b["y"] + 1.5 - cy))
                    kills.append({"tick": obs["tick"], "victim": x["id"], "born": born.get(b["id"], (None, None))[0],
                                  "bdir": born.get(b["id"], (None, None))[1]})
            prev2, prev = prev, st
            if term or trunc:
                break
        frames[obs["tick"]] = prev
    rows = [{"type": "game", "log": Path(path).name, "map": int(cfg["stage"]), "variation": int(cfg["seed"]),
             "problems": problems[:5], "n_problems": len(problems), "answers": len(turns), "kills": len(kills),
             "logged_kills": sum((summ or {}).get("kills", {}).values()) if summ else None}]
    for t in turns:
        p, d = t.get("prompt") or "", t.get("decision") or {}
        mv = d.get("move") or "stop"
        if not p or not d.get("fire") or mv in DIRS or d.get("error"):
            continue
        row = parse(p)
        if not row.get("me"):
            continue
        way = mv[5:] if mv.startswith("face_") else row["me"][2]
        lof = (row.get("lof") or {}).get(way)
        a, b = t["asked_tick"], t["tick"]
        sa, sb = frames.get(a), frames.get(b)
        if sa is None or sb is None or not lof:
            continue
        kind = "shown" if lof[0] == "enemy" else "empty" if lof[0] in ("map edge", "steel") else "other"
        target = None
        if kind == "shown" and lof[2] in (row.get("en") or {}):
            e = row["en"][lof[2]]
            best = min((x for x in sa["tanks"] if x["side"] == "bot"), default=None,
                       key=lambda x: abs(x["y"] / 8 - e[2]) + abs(x["x"] / 8 - e[3]))
            if best is not None and abs(best["y"] / 8 - e[2]) + abs(best["x"] / 8 - e[3]) <= 0.3:
                target = best["id"]
        me_b = next((x for x in sb["tanks"] if x["side"] == "player"), None)
        bot_b = next((x for x in sb["tanks"] if x["id"] == target), None) if target is not None else None
        after = [k for k in kills if k["born"] is not None and b <= k["born"] < b + WINDOW]
        rows.append({"type": "shot", "log": Path(path).name, "map": int(cfg["stage"]), "turn": t["turn"], "asked": a, "applied": b,
                     "delay": b - a, "dir": way, "kind": kind, "target": target,
                     "target_on_field": bot_b is not None, "in_line": in_line(me_b, bot_b, way) if bot_b else False,
                     "target_killed": any(k["victim"] == target for k in after) if target is not None else False,
                     "kill_this_way": any(k["bdir"] == way for k in after)})
    return rows


def main(workers, out, labels):
    paths = []
    for label in labels:
        man = json.loads(next(p for p in (ROOT / "results").glob(f"*/sweeps/{label}.json")).read_text())
        paths += [(label, ROOT / "runs" / g["log"]) for g in man["games"] if int(g["seed"]) == 6 and 1 <= int(g["stage"]) <= 35]
    with ProcessPoolExecutor(max_workers=workers) as pool, open(out, "w") as f:
        for (label, _), rows in zip(paths, pool.map(game_job, [p for _, p in paths])):
            for r in rows:
                f.write(json.dumps(dict(r, label=label)) + "\n")
    print(len(paths), "games")


if __name__ == "__main__":
    main(int(sys.argv[1]), sys.argv[2], sys.argv[3:])
