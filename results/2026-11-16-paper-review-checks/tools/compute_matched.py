"""Is the joint team's gain coordination or more search? Equal-compute comparison from saved games (16 Nov 2026).

The joint search team (3 imagined futures, plus 64 joint pair tries a turn) runs about as many simulations as a separate
team with 5 imagined futures: 2 x 50 x 3 + 64 x 3 = 492 against 2 x 50 x 5 = 500 rollouts a turn. Both were played on
the same 105 games (results/2026-11-15-positive-control and results/2026-11-16-strong-control, outputs/games.jsonl).
This prints each arm's wins, its search time per turn (the games' own "search_seconds" over "turns"), and the paired
differences in wins with 95% intervals from 10,000 resamples of the 35 maps (seed 1). Saved results only.

    python3 -I results/2026-11-16-paper-review-checks/tools/compute_matched.py      # from the repo root
"""
import collections
import json
import random
from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]


def load(folder, tag):
    out = {}
    for g in map(json.loads, open(ROOT / "results" / folder / "outputs" / "games.jsonl")):
        out[(f"{tag}-{g['arm']}", g["stage"], g["seed"])] = g
    return out


def main():
    games = {**load("2026-11-15-positive-control", "3 futures"), **load("2026-11-16-strong-control", "5 futures")}
    arms = sorted({k[0] for k in games})
    keys = sorted({(k[1], k[2]) for k in games})
    for arm in arms:
        gs = [games[(arm, s, v)] for s, v in keys if (arm, s, v) in games]
        wins = sum(g["result"] == "won" for g in gs)
        per_turn = sum(g["search_seconds"] for g in gs) / sum(g["turns"] for g in gs)
        print(f"{arm:20s} games {len(gs):3d}  wins {wins:3d}  search seconds a turn {per_turn:.2f}")

    def contrast(a, b):
        by_map = collections.defaultdict(list)
        for s, v in keys:
            if (a, s, v) in games and (b, s, v) in games:
                by_map[s].append(int(games[(a, s, v)]["result"] == "won") - int(games[(b, s, v)]["result"] == "won"))
        maps = sorted(by_map)
        n = sum(len(x) for x in by_map.values())
        point = 100 * sum(sum(x) for x in by_map.values()) / n
        rng = random.Random(1)
        draws = []
        for _ in range(10000):
            rows = [d for _ in maps for d in by_map[rng.choice(maps)]]
            draws.append(100 * sum(rows) / len(rows))
        draws.sort()
        print(f"  {a} minus {b}: {point:+.1f} points ({draws[249]:+.1f} to {draws[9749]:+.1f}), {n} paired games")

    contrast("3 futures-joint", "3 futures-separate")
    contrast("5 futures-separate", "3 futures-joint")
    contrast("5 futures-separate", "3 futures-separate")
    contrast("5 futures-joint", "5 futures-separate")


if __name__ == "__main__":
    main()
