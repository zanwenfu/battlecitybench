"""v1.3: how often each hint shows, and whether TOO CLOSE or the look-ahead names the actual killer. Would the v1.3a turn-mode look-ahead have warned about the enemies that actually killed under v1.2, and how
often does it warn at all? Replays each v1.2 game, renders every turn with the v1.3a prompt code (CODE dir),
and at each fatal turn checks whether the killer (found frame by frame, as in death_analysis.py) is listed.
Usage: lookahead_check.py CODE_PYTHON_DIR RUNS OUT.json LABEL..."""
import json, re, sys
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path


def check(args):
    code, runs, label, log = args
    sys.path.insert(0, code)
    from battle_city_bench import BattleCityEnv
    from battle_city_bench.llm.prompt import Labels, Memory, my_tank, render_turn
    from battle_city_bench.llm.replay import _reset
    recs = [json.loads(l) for l in open(Path(runs) / log)]
    cfg = recs[0]
    turns = [r for r in recs if r["type"] == "turn"]
    ticks = cfg["decision_ticks"]
    labels, warned_turns, alive_turns, rows, shown = Labels(), 0, 0, [], {}
    with BattleCityEnv() as env:
        obs = _reset(env, cfg, ticks)
        for t in turns:
            me0 = my_tank(obs)
            listed = set()
            if me0 is not None:
                text = render_turn(obs, t["turn"], Memory(), labels, ticks, cfg.get("max_seconds", 180), turn_lookahead=True, v13=True)
                block = text.split("COULD LINE UP WITH YOU SOON", 1)[1].split("ENEMIES ON THE FIELD")[0] if "COULD LINE UP" in text else ""
                listed = set(re.findall(r"Enemy (\w+) \([^)]*\) could get into your line", block))
                close = set(re.findall(r"TOO CLOSE: enemy (\w+) ", text))
                listed |= close
                alive_turns += 1
                warned_turns += bool(listed)
                for key in ("TOO CLOSE", "DON'T FIRE", "Guard post", "You are on ice", "cells of enemy", "could get into your line"):
                    shown[key] = shown.get(key, 0) + (key in text)
            deaths_so_far = locals().get("deaths_so_far", 0)
            if "YOU WERE DESTROYED" not in (t.get("outcome") or ""):
                obs, *_ = env.step(t["action"])
                continue
            bots0 = {b["id"]: b for b in obs["tanks"] if b["side"] == "bot"}
            flying0 = {b["id"] for b in obs["bullets"] if b["side"] == "bot"}
            killer, me_prev = None, me0
            for f in range(1, ticks + 1):
                before = {b["id"]: b for b in obs["bullets"]}
                obs, _, term, trunc, info = env.step(t["action"] if f == 1 else None, ticks=1)
                me = my_tank(obs)
                if killer is None and (info["events"][0]["deaths"] or (me0 is not None and me is None)):
                    now = {b["id"] for b in obs["bullets"]}
                    gone = [b for bid, b in before.items() if b["side"] == "bot" and bid not in now]
                    ref = me_prev or me0
                    gone.sort(key=lambda b: abs(b["x"] + 1.5 - ref["x"] - 8) + abs(b["y"] + 1.5 - ref["y"] - 8))
                    killer = gone[0] if gone else False
                if me is not None:
                    me_prev = me
                if term or trunc:
                    break
            if killer and killer["id"] not in flying0 and killer["tankId"] in bots0:
                k0 = bots0[killer["tankId"]]
                aimed0 = me0 is not None and k0["aim"]["kind"] == "player" and k0["aim"]["tankId"] == me0["id"]
                rows.append({"stage": int(cfg["stage"]), "turn": t["turn"], "aimed_at_start": aimed0,
                             "listed": labels.of(k0) in listed, "listed_count": len(listed)})
            if term or trunc:
                break
    return {"label": label, "log": log, "alive_turns": alive_turns, "warned_turns": warned_turns, "deaths": rows, "shown": shown}


if __name__ == "__main__":
    code, runs, out = sys.argv[1], sys.argv[2], sys.argv[3]
    jobs = [(code, runs, label, g["log"]) for label in sys.argv[4:]
            for g in json.load(open(Path(runs) / "sweeps" / f"{label}.json"))["games"]]
    with ProcessPoolExecutor(max_workers=24) as pool:
        results = list(pool.map(check, jobs))
    Path(out).write_text(json.dumps(results))
    print(f"{len(results)} games")
