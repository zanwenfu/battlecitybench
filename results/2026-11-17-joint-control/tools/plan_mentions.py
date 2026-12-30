"""How often the one Haiku's team plan names both tanks, and the paper's example plan (exploratory, added 17 Nov 2026
evening, after the results, for the paper's one-Haiku paragraph).

A plan "names both tanks" when it contains both "P1" and "P2" as words. The example is the plan of map 10, seed 6,
turn 96, picked from a random sample of 12 plans (random.seed(16)) as one that gives each tank a job; it is an
illustration, not a measure.

    python3 -I results/2026-11-17-joint-control/tools/plan_mentions.py      # from the repo root
"""
import json
import re
import tarfile
from pathlib import Path

ARCHIVE = Path(__file__).resolve().parents[1] / "outputs" / "joint_runs.tar.xz"


def main():
    plans = both = 0
    games = set()
    example = None
    with tarfile.open(ARCHIVE, "r:xz") as tar:
        for member in tar.getmembers():
            if not member.name.endswith(".jsonl"):
                continue
            m = re.search(r"stage(\d+)_seed(\d+)", member.name)
            key = (int(m.group(1)), int(m.group(2)))
            games.add(key)
            for line in tar.extractfile(member):
                rec = json.loads(line)
                if rec.get("type") != "turn":
                    continue
                dec = rec.get("decision") or {}
                plan = dec.get("plan") if isinstance(dec, dict) else None
                if plan is None:
                    continue
                plans += 1
                if re.search(r"\bP1\b", plan) and re.search(r"\bP2\b", plan):
                    both += 1
                if key == (10, 6) and rec.get("turn") == 96:
                    example = plan
    print(f"{len(games)} games, {plans} plans; {both} name both tanks ({100 * both / plans:.1f}%)")
    print(f"example (map 10, seed 6, turn 96): {example}")


if __name__ == "__main__":
    main()
