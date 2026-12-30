"""The script ladder on the Table 1 games (maps 1-35 x variations 6-8), set against the careful hint follower and the
models (free; reads play_ladder.py's per-game lines and results/paper/per_game.csv).

    python3 -I results/2026-11-12-script-ladder/tools/ladder_report.py OUTFILE GAMES.jsonl [GAMES.jsonl ...]

Each GAMES.jsonl is one policy's 105 games. Differences are paired by map (the mean of a map's three games), 95%
intervals from 10,000 resamples of the 35 maps, seed 1.
"""
import csv
import json
import random
import sys
from collections import defaultdict
from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
MODELS = {"Claude Opus 5.5": "Opus", "gpt-6.1-sol": "Sol", "Claude Sonnet 5.5": "Sonnet", "Claude Haiku 5.5": "Haiku",
          "gpt-6-luna": "Luna", "GLM 5 (open weights)": "GLM"}
DRAWS = 10_000


def by_map(rows, field):
    m = defaultdict(list)
    for r in rows:
        m[int(r["stage"])].append(float(r[field]))
    return {k: sum(v) / len(v) for k, v in m.items()}


def ci(maps, fn):
    rnd = random.Random(1)
    xs = sorted(fn([maps[rnd.randrange(len(maps))] for _ in maps]) for _ in range(DRAWS))
    return xs[int(0.025 * DRAWS)], xs[int(0.975 * DRAWS) - 1]


def main(outfile, files):
    L = []
    say = L.append
    pol = {}
    for f in files:
        rows = [json.loads(line) for line in open(f)]
        rows = [r for r in rows if 1 <= r["stage"] <= 35 and 6 <= r["seed"] <= 8]
        pol[rows[0]["policy"]] = rows
    models = defaultdict(list)
    for r in csv.DictReader(open(ROOT / "results/paper/per_game.csv")):
        if r["table"] == "common105" and r["player"] in MODELS:
            models[MODELS[r["player"]]].append({"stage": int(r["map"]), "kills": float(r["kills"]),
                                                "lives_lost": float(r["lives_lost"]), "result": r["result"]})
    say("The script ladder on the Table 1 games (ladder_report.py). 105 games a player; per game.")
    say(f"{'player':28}{'kills':>7}{'won':>5}{'eagle lost':>12}{'all lives lost':>16}{'lives lost':>12}"
        f"{'kills, minus careful (95%, by map)':>40}")
    base = by_map(pol["careful"], "kills")
    maps = sorted(base)
    for name, rows in list(pol.items()) + [(n, models[n]) for n in ("Opus", "Sol", "Sonnet", "Haiku", "Luna", "GLM")]:
        k = by_map(rows, "kills")
        fn = lambda ms: sum(k[m] - base[m] for m in ms) / len(ms)  # noqa: E731
        lo, hi = ci(maps, fn)
        res = [r["result"] for r in rows]
        say(f"{name:28}{sum(float(r['kills']) for r in rows) / len(rows):>7.2f}{res.count('won'):>5}{res.count('eagle'):>12}"
            f"{res.count('dead'):>16}{sum(float(r['lives_lost']) for r in rows) / len(rows):>12.2f}"
            f"{fn(maps):>+18.2f} ({lo:+.2f} to {hi:+.2f})")
    top = {m: (by_map(models["Opus"], "kills")[m] + by_map(models["Sol"], "kills")[m]) / 2 for m in maps}
    gap = sum(top[m] - base[m] for m in maps) / len(maps)
    say("")
    say(f"Top two (mean of Opus and Sol) minus careful: {gap:+.2f} kills a game. Share of that gap each policy closes:")
    for name, rows in pol.items():
        if name == "careful":
            continue
        k = by_map(rows, "kills")
        fn = lambda ms: 100 * sum(k[m] - base[m] for m in ms) / max(sum(top[m] - base[m] for m in ms), 1e-9)  # noqa: E731
        lo, hi = ci(maps, fn)
        say(f"  {name:28}{fn(maps):>6.0f}% ({lo:.0f} to {hi:.0f})")
    Path(outfile).write_text("\n".join(L) + "\n")
    print("\n".join(L))


if __name__ == "__main__":
    main(sys.argv[1], sys.argv[2:])
