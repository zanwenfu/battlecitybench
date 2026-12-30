"""Does it matter which way the never-moving tank fires? It stands at its start, turns once and holds the gun on, on the 105 games of Table 1. Free, no model. Exploratory.
Usage: lanes.py CODE_DIR OUT_DIR [WORKERS] (run with the code's own Python). Writes per-game.jsonl and lanes.md."""
import json
import random
import statistics as st
import sys
from multiprocessing import Pool
from pathlib import Path

code, out = Path(sys.argv[1]), Path(sys.argv[2])
workers = int(sys.argv[3]) if len(sys.argv) > 3 else 14
sys.path.insert(0, str(code / "python"))

from battle_city_bench.env import BattleCityEnv  # noqa: E402

CHOICES = {"faces up": {"move": "stop", "face": "up", "fire": True}, "faces left": {"move": "stop", "face": "left", "fire": True}, "faces right": {"move": "stop", "face": "right", "fire": True}, "faces up, gun off": {"move": "stop", "face": "up", "fire": False}}


def play(task):
    name, stage, seed = task
    with BattleCityEnv() as env:
        obs, _ = env.reset(stage=str(stage), seed=seed, players=["agent"], ticks_per_step=1, max_ticks=180 * 60, text=False)
        kills = deaths = 0
        obs, _, done, cut, info = env.step([CHOICES[name]], ticks=1)
        while True:
            ev = info["events"][0]
            kills += sum(ev["kills"].values())
            deaths += ev["deaths"]
            if done or cut:
                break
            obs, _, done, cut, info = env.step([None], ticks=60)
    return {"choice": name, "stage": stage, "seed": seed, "kills": kills, "deaths": deaths, "result": info.get("result"), "end": obs["tick"]}


if __name__ == "__main__":
    work = [(name, stage, seed) for name in CHOICES for stage in range(1, 36) for seed in (6, 7, 8)]
    with Pool(workers) as pool:
        rows = pool.map(play, work, chunksize=3)
    out.mkdir(parents=True, exist_ok=True)
    (out / "per-game.jsonl").write_text("".join(json.dumps(r) + "\n" for r in rows))
    index = {(r["choice"], r["stage"], r["seed"]): r for r in rows}
    L = ["# Which way the never-moving tank fires", "", "It stands at its start, turns once at the first frame and holds that order: 35 maps x variations 6-8. Exploratory. Firing right hits its own eagle's wall on most maps, so it's a floor, not an option. Differences are against facing up, 95% by map.", "",
         "| Choice | Kills | Wins | Eagle lost | Lives lost | Game s | Against facing up |", "|---|---|---|---|---|---|---|"]
    for name in CHOICES:
        g = [r for r in rows if r["choice"] == name]
        by_map = {m: st.mean(index[(name, m, s)]["kills"] - index[("faces up", m, s)]["kills"] for s in (6, 7, 8)) for m in range(1, 36)}
        rng = random.Random(0)
        means = sorted(st.mean(by_map[rng.choice(range(1, 36))] for _ in range(35)) for _ in range(4000))
        L.append(f"| {name} | {st.mean(r['kills'] for r in g):.2f} | {sum(r['result'] == 'won' for r in g)} | {sum(r['result'] == 'eagle' for r in g)} | {st.mean(r['deaths'] for r in g):.2f} | {st.mean(r['end'] / 60 for r in g):.1f} | {st.mean(by_map.values()):+.2f} ({means[100]:+.2f} to {means[3899]:+.2f}) |")
    text = "\n".join(L) + "\n"
    (out / "lanes.md").write_text(text)
    print(text)
