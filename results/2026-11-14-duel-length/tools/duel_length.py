"""Is the agreement between playing alone and head to head an artifact of short duels?

For every decided one-on-one game (1,413 of the 1,470), the player with more kills a game alone (the classic game,
the same 105 games for every player) is checked against the winner, split by the game's length. Intervals: 95%, the
maps (the study's unit) resampled, 10,000 draws, seed 1. Reads two saved files only; no model, no replay.

Run from the repo root: python3 -I results/2026-11-14-duel-length/tools/duel_length.py
"""
import csv
import json
import random
import statistics

SOLO = {"opus": 15.69, "sol": 15.45, "sonnet": 10.53, "haiku": 10.43, "luna": 10.24, "glm5": 8.67, "jev": 4.67}
KEYS = [("opus", "opus"), ("sol", "sol"), ("sonnet", "sonnet"), ("haiku", "haiku"), ("luna", "luna"),
        ("glm", "glm5"), ("jev", "jev")]


def norm(x):
    x = x.strip().lower()
    for k, v in KEYS:
        if k in x:
            return v
    raise SystemExit("unknown player " + x)


games = []
with open("results/2026-11-04-duel-diagnosis/per_game.csv") as f:
    for r in csv.DictReader(f):
        games.append((norm(r["p1"]), norm(r["p2"]), r["result"], float(r["game_seconds"]), int(r["map"])))
with open("results/2026-11-12-duels-unseen/outputs/diag_new.jsonl") as f:
    for line in f:
        r = json.loads(line)
        games.append((norm(r["p1"]), norm(r["p2"]), r["result"], float(r["game_seconds"]), int(r["stage"])))
assert len(games) == 1470, len(games)
decided = [g for g in games if g[2] in ("p1", "p2")]
assert len(decided) == 1413, len(decided)


def share(gs):
    ok = sum(1 for p1, p2, res, s, m in gs if (SOLO[p1] > SOLO[p2]) == (res == "p1"))
    return ok, len(gs)


def boot(gs, draws=10000, seed=1):
    by_map = {}
    for g in gs:
        by_map.setdefault(g[4], []).append(g)
    maps = sorted(by_map)
    rng = random.Random(seed)
    vals = []
    for _ in range(draws):
        ok = n = 0
        for m in (rng.choice(maps) for _ in maps):
            o, k = share(by_map[m])
            ok += o
            n += k
        vals.append(ok / n)
    vals.sort()
    return vals[int(0.025 * draws)], vals[int(0.975 * draws) - 1]


secs = [g[3] for g in decided]
med = statistics.median(secs)
q = statistics.quantiles(secs, n=4)
print(f"1,470 games, {len(decided)} decided. Length of decided games: median {med:.1f} s, quartiles {q[0]:.1f} and {q[2]:.1f} s.")
ok, n = share(decided)
lo, hi = boot(decided)
print(f"{'all decided games':34s} better solo player won {ok}/{n} = {ok / n:.1%} (95% {lo:.1%} to {hi:.1%})")
for label, cut in [("at or under the median length", lambda s: s <= med), ("over the median length", lambda s: s > med),
                   ("over 15 s", lambda s: s > 15), ("over 30 s", lambda s: s > 30)]:
    gs = [g for g in decided if cut(g[3])]
    ok, n = share(gs)
    lo, hi = boot(gs)
    print(f"{label:34s} better solo player won {ok}/{n} = {ok / n:.1%} (95% {lo:.1%} to {hi:.1%})")
