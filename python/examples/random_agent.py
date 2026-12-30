"""Play one stage with random actions and print how it went.

    python python/examples/random_agent.py --stage 1 --seed 0
"""

import argparse
import random
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from battle_city_bench import BattleCityEnv  # noqa: E402

MOVES = ["up", "down", "left", "right", "stop"]


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("--stage", default="1")
    parser.add_argument("--seed", type=int, default=0)
    parser.add_argument("--ticks-per-step", type=int, default=8)
    parser.add_argument("--show-every", type=int, default=0, help="print the text view every N steps (0 = never)")
    args = parser.parse_args()

    rng = random.Random(args.seed)
    with BattleCityEnv() as env:
        obs, _ = env.reset(stage=args.stage, seed=args.seed, ticks_per_step=args.ticks_per_step)
        total, steps = 0.0, 0
        while True:
            action = {"move": rng.choice(MOVES), "fire": rng.random() < 0.5}
            obs, reward, terminated, truncated, info = env.step(action)
            total += reward
            steps += 1
            if args.show_every and steps % args.show_every == 0:
                print(obs["text"], end="\n\n")
            if terminated or truncated:
                break
        print(obs["text"], end="\n\n")
        print(f"result={info['result']} steps={steps} game_seconds={obs['tick'] / 60:.1f} reward={total:.0f}")


if __name__ == "__main__":
    main()
