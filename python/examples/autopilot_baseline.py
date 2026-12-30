"""Run the game's built-in autopilot through the agent interface and report stage-clear rates.

This is the scripted baseline agents are compared against.

    python python/examples/autopilot_baseline.py --stages 1-5 --seeds 1-3 --players 1
"""

import argparse
import sys
from collections import Counter
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from battle_city_bench import BattleCityEnv  # noqa: E402


def parse_range(text: str) -> list[int]:
    first, _, last = text.partition("-")
    return list(range(int(first), int(last or first) + 1))


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("--stages", default="1-35", help="e.g. 1-35 or 7")
    parser.add_argument("--seeds", default="1-3", help="e.g. 1-3 or 5")
    parser.add_argument("--players", type=int, choices=[1, 2], default=1)
    args = parser.parse_args()

    pilots = ["autopilot"] * args.players
    totals: Counter[str] = Counter()
    with BattleCityEnv() as env:
        for stage in parse_range(args.stages):
            row = []
            for seed in parse_range(args.seeds):
                # The autopilot ignores actions, so large steps just cut round trips.
                env.reset(stage=stage, seed=seed, players=pilots, ticks_per_step=600, text=False)
                while True:
                    obs, _, terminated, truncated, info = env.step([])
                    if terminated or truncated:
                        break
                totals[info["result"]] += 1
                row.append(f"{info['result']:>7} {obs['tick'] / 60:4.0f}s")
            print(f"stage {stage:2} | " + " | ".join(row), flush=True)
    games = sum(totals.values())
    print(f"{args.players}P won {totals['won']}/{games} ({100 * totals['won'] / games:.0f}%) · " + " · ".join(
        f"{k} {v}" for k, v in sorted(totals.items()) if k != "won"
    ))


if __name__ == "__main__":
    main()
