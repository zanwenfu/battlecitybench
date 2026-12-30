"""The game's built-in AI as a two-player team on the same games the model teams play: same stages, seeds and 180 s
limit. Writes one JSON line per game (stage, seed, result, kills and lives lost by both tanks, game seconds).
Usage: autopilot_team_games.py REPO OUT.jsonl STAGES SEEDS (ranges like 1-35 and 6)."""
import json, sys
from concurrent.futures import ProcessPoolExecutor
MAX_SECONDS = 180  # as in every model game (sweep default)


def rng(text):
    lo, _, hi = text.partition("-")
    return range(int(lo), int(hi or lo) + 1)


def play(args):
    repo, stage, seed = args
    sys.path.insert(0, f"{repo}/python")
    from battle_city_bench import BattleCityEnv
    deaths = 0
    with BattleCityEnv() as env:
        env.reset(stage=stage, seed=seed, players=["autopilot", "autopilot"], ticks_per_step=600,
                  max_ticks=MAX_SECONDS * 60, text=False)
        while True:
            obs, _, terminated, truncated, info = env.step([])
            deaths += sum(e["deaths"] for e in info["events"])
            if terminated or truncated:
                break
    return {"stage": stage, "seed": seed, "result": info["result"],
            "kills": sum(sum(p["kills"].values()) for p in obs["players"]), "lives_lost": deaths,
            "game_seconds": round(obs["tick"] / 60, 1)}


if __name__ == "__main__":
    repo = sys.argv[1]
    games = [(repo, st, se) for st in rng(sys.argv[3]) for se in rng(sys.argv[4])]
    with ProcessPoolExecutor(max_workers=16) as pool:
        rows = list(pool.map(play, games))
    with open(sys.argv[2], "w") as f:
        for r in rows:
            f.write(json.dumps(r) + "\n")
    won = sum(r["result"] == "won" for r in rows)
    print(f"built-in AI team: {won}/{len(rows)} won; results {sorted(__import__('collections').Counter(r['result'] for r in rows).items())}; "
          f"kills {sum(r['kills'] for r in rows) / len(rows):.1f} a game, lives lost {sum(r['lives_lost'] for r in rows) / len(rows):.2f}")
