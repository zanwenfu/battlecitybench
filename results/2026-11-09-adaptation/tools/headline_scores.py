"""The base game's headline scores for every player: kills, a normalised score, kills a minute (no ceiling), wins, eagles
lost, and how often the 20-kill ceiling is reached (free; reads results/paper/per_game.csv; exploratory, written after
three outside reviews of 9 Nov 2026, which asked for one number a benchmark user would report and for the headroom).

    python3 results/2026-11-09-adaptation/tools/headline_scores.py      # from the repo root; a few seconds

Normalised score, as Atari's human-normalised score (Mnih et al. 2015): 100 x (kills - random) / (search that sees the
future - random), with random moves and the search that sees the future as the 0 and 100 anchors, each its mean over the
same 105 base games. Kills a minute: kills over game time, which is not capped (a fast clear scores more). 95% intervals
resample the 35 maps with their three variations (10,000 draws, seed 0). Writes outputs/headline_scores.txt.
"""
import csv
import random
from collections import defaultdict
from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
OUT = Path(__file__).resolve().parents[1] / "outputs"
rows = [r for r in csv.DictReader(open(ROOT / "results/paper/per_game.csv")) if r["table"] == "common105"]
by = defaultdict(dict)
for r in rows:
    by[r["player"]][(int(r["map"]), int(r["variation"]))] = r
ZERO, HUNDRED = "Random moves (baseline)", "Search that sees the future (baseline)"
assert len(by[ZERO]) == len(by[HUNDRED]) == 105
mean = lambda p, f: sum(f(r) for r in by[p].values()) / len(by[p])  # noqa: E731
kills = lambda r: float(r["kills"])  # noqa: E731
lo_anchor, hi_anchor = mean(ZERO, kills), mean(HUNDRED, kills)
MAPS = range(1, 36)
lines = []


def ci(player, stat):
    rng = random.Random(0)
    vals = []
    for _ in range(10_000):
        maps = [rng.choice(MAPS) for _ in MAPS]
        games = [by[player][(m, v)] for m in maps for v in (6, 7, 8)]
        vals.append(stat(games))
    vals.sort()
    return vals[250], vals[9749]


def norm(games):
    return 100 * (sum(kills(g) for g in games) / len(games) - lo_anchor) / (hi_anchor - lo_anchor)


def per_minute(games):
    return 60 * sum(kills(g) for g in games) / sum(float(g["game_seconds"]) for g in games)


lines.append(f"Anchors over the 105 base games: random moves {lo_anchor:.2f} kills (0), the search that sees the future {hi_anchor:.2f} (100).")
lines.append("")
lines.append(f"{'Player':48} {'kills':>6} {'normalised (95% CI)':>22} {'kills/min (95% CI)':>22} {'wins':>5} {'eagles lost':>11} {'at 20':>6}")
order = sorted((p for p in by if len(by[p]) == 105), key=lambda p: -mean(p, kills))
for p in order:
    games = list(by[p].values())
    n_lo, n_hi = ci(p, norm)
    m_lo, m_hi = ci(p, per_minute)
    wins = sum(g["result"] == "won" for g in games)
    eagles = sum(g["result"] == "eagle" for g in games)
    top = sum(kills(g) >= 20 for g in games)
    lines.append(f"{p[:48]:48} {mean(p, kills):6.2f} {norm(games):7.1f} ({n_lo:5.1f} to {n_hi:5.1f}) {per_minute(games):6.2f} ({m_lo:5.2f} to {m_hi:5.2f}) "
                 f"{wins:5} {eagles:11} {top:6}")
OUT.mkdir(exist_ok=True)
(OUT / "headline_scores.txt").write_text("\n".join(lines) + "\n")
print("\n".join(lines))
