"""The game's built-in autopilot on the same games the models play: same stages, seeds and 180 s limit,
one player. Writes one JSON line per game (stage, seed, result, kills, lives lost, game seconds).
Usage: autopilot_games.py OUT.jsonl STAGES SEEDS (ranges like 1-35 and 6-13)."""
import json, sys
from concurrent.futures import ProcessPoolExecutor
sys.path.insert(0, "${BCB_WORK}/repo/python")
MAX_SECONDS = 180  # as in every model game (sweep default)


def rng(text):
    lo, _, hi = text.partition("-")
    return range(int(lo), int(hi or lo) + 1)


def play(game):
    from battle_city_bench import BattleCityEnv
    stage, seed = game
    deaths = 0
    with BattleCityEnv() as env:
        env.reset(stage=stage, seed=seed, players=["autopilot"], ticks_per_step=600, max_ticks=MAX_SECONDS * 60, text=False)
        while True:
            obs, _, terminated, truncated, info = env.step([])
            deaths += info["events"][0]["deaths"]
            if terminated or truncated:
                break
    p = obs["players"][0]
    return {"stage": stage, "seed": seed, "result": info["result"], "kills": sum(p["kills"].values()),
            "lives_lost": deaths, "game_seconds": round(obs["tick"] / 60, 1)}


if __name__ == "__main__":
    games = [(st, se) for st in rng(sys.argv[2]) for se in rng(sys.argv[3])]
    with ProcessPoolExecutor(max_workers=16) as pool:
        rows = list(pool.map(play, games))
    with open(sys.argv[1], "w") as f:
        for r in rows:
            f.write(json.dumps(r) + "\n")
    won = sum(r["result"] == "won" for r in rows)
    print(f"autopilot: {won}/{len(rows)} won; results {sorted(__import__('collections').Counter(r['result'] for r in rows).items())}")
