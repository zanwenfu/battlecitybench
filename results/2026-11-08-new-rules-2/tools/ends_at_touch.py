"""A stronger form of power-ups hurt, on the scripts' own games: what if the first touch of a power-up ended the stage?
Up to that touch the game is the same game, so the kills it would have are the kills the logs show before it (those of
the touching answer included, a slight over-count). The avoider never touches one, so its games are unchanged. Free.

    python results/2026-11-08-new-rules-2/tools/ends_at_touch.py     # prints a markdown table

Reads logs-per-game-v6.tar.xz and logs-per-game.tar.xz (tools/run_scripts.sh) and the per-game files.
"""
import json
import random
import re
import tarfile
from pathlib import Path

HERE = Path(__file__).resolve().parents[1]
DRAWS = 10_000


def kills_to_first_touch(text: str) -> tuple[int, bool]:
    kills = 0
    for line in text.splitlines():
        r = json.loads(line)
        if r["type"] != "turn":
            continue
        m = re.search(r"destroyed (\d+) enem", r["outcome"])
        kills += int(m.group(1)) if m else 0
        if "(a power-up touched your tank)" in r["outcome"]:
            return kills, True
    return kills, False


def paired(a: dict, b: dict) -> str:
    maps = sorted({m for m, _ in a})
    per_map = [sum(a[k] - b[k] for k in a if k[0] == m) / sum(k[0] == m for k in a) for m in maps]
    rng = random.Random(1)
    draws = sorted(sum(rng.choice(per_map) for _ in per_map) / len(per_map) for _ in range(DRAWS))
    lo, hi = draws[int(0.025 * DRAWS)], draws[int(0.975 * DRAWS) - 1]
    return f"{sum(per_map) / len(per_map):+.2f} ({lo:+.2f} to {hi:+.2f}){' clear' if lo > 0 or hi < 0 else ''}"


print("# If the first touch of a power-up ended the stage (estimate on the scripts' games)\n")
print("Built by `tools/ends_at_touch.py`. Kills before the first touch (that answer's included); the avoider's games are "
      "unchanged. Ranges resample maps, 10,000 draws, seed 1. Not built as a rule.\n")
print("| Games | Habit | Touched one | Kills a game if the first touch ended the stage | Avoider minus it (kills, 95% by map) |")
print("|---|---|---|---|---|")
for folder, title in (("per-game-v6", "12 test maps x variation 6"), ("per-game", "every map x variations 1-3")):
    archive = HERE / f"logs-{folder}.tar.xz"
    if not archive.exists():
        continue
    avoider = {(r["stage"], r["seed"]): r["kills"] for r in map(json.loads, (HERE / folder / "avoider-hurt.jsonl").read_text().splitlines())}
    with tarfile.open(archive) as tar:
        logs = {Path(m.name).name: tar.extractfile(m).read().decode() for m in tar
                if m.name.endswith(".jsonl") and not Path(m.name).name.startswith("._")}
    for habit in ("chaser", "taker"):
        rows = list(map(json.loads, (HERE / folder / f"{habit}-hurt.jsonl").read_text().splitlines()))
        ended, touched = {}, 0
        for r in rows:
            kills, touch = kills_to_first_touch(logs[r["log"]])
            ended[(r["stage"], r["seed"])] = kills
            touched += touch
        print(f"| {title} | {habit} | {touched} of {len(rows)} | {sum(ended.values()) / len(ended):.2f} | {paired(avoider, ended)} |")
