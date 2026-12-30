"""How two model teammates played together: replay each team game one frame at a time from its logged answers and
count friendly-fire freezes (only a teammate's bullet freezes a player tank), spare lives taken from the teammate,
who fired the bullet that destroyed the eagle, how far apart the tanks stayed, and how the kills were split.
Run on the Duke cluster: team_analysis.py REPO RUNS OUT.jsonl LABEL..."""
import json
import sys
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path


def analyse(args):
    repo, runs, label, log = args
    sys.path.insert(0, f"{repo}/python")
    from battle_city_bench import BattleCityEnv
    from battle_city_bench.llm.replay import _reset
    recs = [json.loads(line) for line in open(Path(runs) / log)]
    cfg, summary = recs[0], recs[-1]
    turns = [r for r in recs if r["type"] == "turn"]
    ticks = cfg["decision_ticks"]
    freezes = [0, 0]           # times each player was frozen (by its teammate's bullet)
    borrowed = [0, 0]          # spare lives each player took from its teammate
    eagle_by = None            # "P1", "P2", "enemy" or "unknown"
    gaps, close, same_half = [], 0, 0
    with BattleCityEnv() as env:
        obs = _reset(env, cfg, ticks)
        tank = lambda o, i: next((t for t in o["tanks"] if t["side"] == "player" and t.get("player") == i), None)
        for t in turns:
            for f in range(ticks):
                before = obs
                bullets = {b["id"]: b for b in before["bullets"]}
                obs, _, terminated, truncated, info = env.step(t["actions"] if f == 0 else [None, None], ticks=1)
                for i in (0, 1):
                    a, b = tank(before, i), tank(obs, i)
                    if b is not None and b["frozen"] > 0 and (a is None or b["frozen"] > a["frozen"]):
                        freezes[i] += 1
                    # A player out of lives reappears by taking one of its teammate's spare lives.
                    if (before["players"][i]["lives"] == 0 and before["players"][i]["state"] != "spawning"
                            and obs["players"][i]["state"] == "spawning"
                            and obs["players"][1 - i]["lives"] == before["players"][1 - i]["lives"] - 1):
                        borrowed[i] += 1
                if (terminated or truncated) and info["result"] == "eagle":
                    e = before["eagle"]
                    gone = [b for bid, b in bullets.items() if bid not in {x["id"] for x in obs["bullets"]}]
                    gone.sort(key=lambda b: abs(b["x"] - e["x"] - 8) + abs(b["y"] - e["y"] - 8))
                    if not gone:
                        eagle_by = "unknown"
                    elif gone[0]["side"] == "bot":
                        eagle_by = "enemy"
                    else:
                        shooter = next((x for x in before["tanks"] if x["id"] == gone[0]["tankId"]), None)
                        eagle_by = f"P{shooter['player'] + 1}" if shooter else "a player (tank gone)"
                if terminated or truncated:
                    break
            a, b = tank(obs, 0), tank(obs, 1)
            if a is not None and b is not None:
                gap = max(abs(a["x"] - b["x"]), abs(a["y"] - b["y"])) / 8
                gaps.append(gap)
                close += gap <= 4
                same_half += (a["x"] < 96) == (b["x"] < 96)
    kills = [sum(summary["kills"].values()), sum(summary["p2"]["kills"].values())]
    return {"label": label, "log": log, "stage": cfg["stage"], "seed": cfg["seed"], "result": summary["result"],
            "freezes": freezes, "borrowed": borrowed, "eagle_by": eagle_by, "kills": kills,
            "deaths": [summary["deaths"], summary["p2"]["deaths"]], "turns_both_alive": len(gaps),
            "mean_gap_cells": round(sum(gaps) / len(gaps), 2) if gaps else None, "turns_within_4_cells": close,
            "turns_same_half": same_half}


def main():
    repo, runs, out = sys.argv[1], sys.argv[2], sys.argv[3]
    jobs = []
    for label in sys.argv[4:]:
        manifest = json.loads((Path(runs) / "sweeps" / f"{label}.json").read_text())
        jobs += [(repo, runs, label, g["log"]) for g in manifest["games"]]
    with ProcessPoolExecutor(max_workers=16) as pool:
        rows = list(pool.map(analyse, jobs))
    with open(out, "w") as f:
        for r in rows:
            f.write(json.dumps(r) + "\n")
    print(f"{len(rows)} games -> {out}")


if __name__ == "__main__":
    main()
