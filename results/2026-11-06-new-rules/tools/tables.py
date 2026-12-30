"""Tables for the two new rules, from the paid game logs in logs-paid-sample/ (no model, no key).

    python results/2026-11-06-new-rules/tools/tables.py      # writes results/2026-11-06-new-rules/tables.md

Rule 1: one strong model alone against two weaker ones (the user's "1 strong model vs 2 weak models"). Rule 2: all seven
models, every tank for itself, ranked by kills. Only games at 0.5 s a turn (30 frames, the classic pace) count; the two
first games at 2 s a turn are listed apart. Ranges resample the map (one game a map in Rule 2; Rule 1 resamples maps
with their games), 10,000 draws, seed 1.
"""
from __future__ import annotations

import csv
import json
import tarfile
import math
import random
from collections import Counter, defaultdict
from pathlib import Path

HERE = Path(__file__).resolve().parents[1]
ROOT = HERE.parents[1]
LOGS = HERE / "logs-paid-sample"
EXTRA = ROOT / "results/2026-11-09-full-package/logs/full-results.tar.xz"  # the Full package of 9 Nov: the free-for-all on the 23 other maps, Rule 1 completed


def logs():
    """(name, text) of every arena log: this folder's, then the Full package's (read from its archive)."""
    for path in sorted(LOGS.glob("*.jsonl")):
        yield path.name, path.read_text()
    if EXTRA.exists():
        with tarfile.open(EXTRA) as tar:
            for m in sorted(tar.getmembers(), key=lambda m: m.name):
                if m.name.endswith(".jsonl") and ("-ffa_" in m.name or "-r1_" in m.name):
                    yield m.name.rsplit("/", 1)[-1], tar.extractfile(m).read().decode()
DRAWS = 10_000
MODELS = ["sol", "opus", "sonnet", "luna", "glm5", "haiku", "jev"]
SHORT = {"sol": "Sol", "opus": "Opus", "sonnet": "Sonnet", "luna": "Luna", "glm5": "GLM", "haiku": "Haiku", "jev": "Jev"}
NAMES = {"sol": "gpt-6.1-sol", "opus": "Claude Opus 5.5", "sonnet": "Claude Sonnet 5.5", "luna": "gpt-6-luna", "glm5": "GLM 5", "haiku": "Claude Haiku 5.5", "jev": "TypeSafe Jev 1.14"}


def kills_of(seat: dict) -> int:
    return sum(seat["kills"].values()) if isinstance(seat["kills"], dict) else seat["kills"]


def games(rule: str) -> list[dict]:
    out = []
    for name, text in logs():
        rows = [json.loads(line) for line in text.splitlines() if line.strip()]
        config = rows[0]
        if config.get("arena_game") != rule:
            continue
        summary = [r for r in rows if r["type"] == "summary"][-1]
        turns = [r for r in rows if r["type"] == "turn"]
        names = config["names"]
        seats = summary["seats"]
        out.append({
            "log": name, "label": name.split("_")[1], "map": int(config["stage"]), "ticks": config["decision_ticks"],
            "names": names, "result": summary["result"], "seconds": summary.get("seconds", summary.get("game_seconds")),
            "kills": {names[i]: kills_of(s) for i, s in enumerate(seats)}, "lost": {names[i]: s.get("deaths") for i, s in enumerate(seats)},
            "team": {names[i]: s["team"] for i, s in enumerate(seats)}, "winning_team": summary.get("winning_team"),
            "side": "top" if name.endswith("_s1.jsonl") else "bottom",
            "cost": sum((r.get("cost_usd") or 0) for r in turns), "answers": len(turns),
            "unusable": sum(1 for r in turns if (r.get("decision") or {}).get("error")),
        })
    return out


def wilson(wins: int, n: int, z: float = 1.96) -> tuple[float, float]:
    p = wins / n
    centre = (p + z * z / (2 * n)) / (1 + z * z / n)
    half = z * math.sqrt(p * (1 - p) / n + z * z / (4 * n * n)) / (1 + z * z / n)
    return centre - half, centre + half


def by_map(gs: list[dict], value) -> tuple[float, float]:
    """95% range of value(games) resampling maps with all their games."""
    maps = sorted({g["map"] for g in gs})
    per = {m: [g for g in gs if g["map"] == m] for m in maps}
    rng = random.Random(1)
    draws = sorted(value([g for m in (rng.choice(maps) for _ in maps) for g in per[m]]) for _ in range(DRAWS))
    return draws[int(0.025 * DRAWS)], draws[int(0.975 * DRAWS) - 1]


def spearman(a: list[float], b: list[float]) -> float:
    def ranks(x):
        order = sorted(range(len(x)), key=lambda i: x[i])
        r = [0.0] * len(x)
        i = 0
        while i < len(order):
            j = i
            while j + 1 < len(order) and x[order[j + 1]] == x[order[i]]:
                j += 1
            for k in range(i, j + 1):
                r[order[k]] = (i + j) / 2 + 1
            i = j + 1
        return r
    ra, rb = ranks(a), ranks(b)
    ma, mb = sum(ra) / len(ra), sum(rb) / len(rb)
    cov = sum((x - ma) * (y - mb) for x, y in zip(ra, rb))
    return cov / math.sqrt(sum((x - ma) ** 2 for x in ra) * sum((y - mb) ** 2 for y in rb))


L = ["# The two new rules: tables from the game logs", "", "Built by `tools/tables.py` from `logs-paid-sample/`. Only games at 0.5 s a turn (30 frames an answer, the classic pace) count; the two first games at 2 s a turn are listed at the end. Every game replays exactly (checked on the cluster and on the laptop when played).", ""]

# Rule 1
r1 = [g for g in games("one-against-two") if g["ticks"] == 30]
for g in r1:
    g["pair"] = "GLM and Jev" if "glm5" in g["names"] else "Haiku and Luna"
    g["sol_won"] = g["winning_team"] == g["team"]["sol"]
L += ["## Table R1. Rule 1: Sol alone against two weaker models", "",
      "Each tank has 3 lives; Sol wins by destroying the pair 6 times before losing its own 3, or by having more kills when the minute runs out. The pair was Haiku and Luna first (4 games a map on 3 maps: both ends, both pair orders); at the user's word it became the two lowest models in Table 1, GLM and Jev, with 2 games a map (both ends, the pair's order turning between maps) on the 12 core maps; on 9 Nov Haiku and Luna played the 9 core maps they hadn't, laid out map by map as GLM and Jev were.", "",
      "| Pair | Games | Maps | Sol won | 95% range, by game | 95% range, by map | Sol's kills a game | Sol's lives lost a game | Kills per life lost (95% by map) | Games to the time limit | Unusable answers | Logged cost |",
      "|---|---|---|---|---|---|---|---|---|---|---|---|"]
for pair in ("GLM and Jev", "Haiku and Luna"):
    gs = [g for g in r1 if g["pair"] == pair]
    n, w = len(gs), sum(g["sol_won"] for g in gs)
    lo, hi = wilson(w, n)
    mlo, mhi = by_map(gs, lambda x: sum(g["sol_won"] for g in x) / len(x))
    ratio = lambda x: sum(g["kills"]["sol"] for g in x) / max(1, sum(g["lost"]["sol"] for g in x))
    rlo, rhi = by_map(gs, ratio)
    L.append(f"| {pair} | {n} | {len({g['map'] for g in gs})} | {w} ({w / n:.0%}) | {lo:.0%}-{hi:.0%} | {mlo:.0%}-{mhi:.0%} | {sum(g['kills']['sol'] for g in gs) / n:.2f} | {sum(g['lost']['sol'] for g in gs) / n:.2f} | {ratio(gs):.2f} ({rlo:.2f}-{rhi:.2f}) | {sum(g['result'] == 'timeout' for g in gs)} | {sum(g['unusable'] for g in gs)} of {sum(g['answers'] for g in gs)} | ${sum(g['cost'] for g in gs):.2f} |")
L += ["", "For scale: a script alone against two copies of itself takes about a third (0.33; `script-tests/sides.md`). The pair has 6 lives to Sol's 3, so Sol must take more than 2 kills a life lost to win.", "",
      "### Table R1b. Every Rule 1 game", "", "| Pair | Map | Sol started at | Sol's tank number | Winner | How it ended | Sol's kills | Sol's lives lost | The pair's kills | Game s | Cost |", "|---|---|---|---|---|---|---|---|---|---|---|"]
for g in sorted(r1, key=lambda g: (g["pair"], g["map"], g["side"], g["log"])):
    pair_kills = ", ".join(f"{SHORT[m]} {g['kills'][m]}" for m in g["names"] if m != "sol")
    how = "time ran out" if g["result"] == "timeout" else "a side out of lives"
    L.append(f"| {g['pair']} | {g['map']} | {g['side']} | {g['names'].index('sol') + 1} | {'**Sol**' if g['sol_won'] else 'the pair'} | {how} | {g['kills']['sol']} | {g['lost']['sol']} | {pair_kills} | {g['seconds']} | ${g['cost']:.2f} |")
glmjev = [g for g in r1 if g["pair"] == "GLM and Jev"]
L += ["", f"Against GLM and Jev by end: from the bottom {sum(g['sol_won'] for g in glmjev if g['side'] == 'bottom')} of {sum(g['side'] == 'bottom' for g in glmjev)}, from the top {sum(g['sol_won'] for g in glmjev if g['side'] == 'top')} of {sum(g['side'] == 'top' for g in glmjev)}; against Haiku and Luna, from the bottom {sum(g['sol_won'] for g in r1 if g['pair'] == 'Haiku and Luna' and g['side'] == 'bottom')} of 6, from the top {sum(g['sol_won'] for g in r1 if g['pair'] == 'Haiku and Luna' and g['side'] == 'top')} of 6. Wins by map against GLM and Jev: " + ", ".join(f"{m}: {sum(g['sol_won'] for g in glmjev if g['map'] == m)}" for m in sorted({g['map'] for g in glmjev})) + "."]

# Rule 2
r2 = [g for g in games("free-for-all") if g["ticks"] == 30]
table1 = {"opus": 15.7, "sol": 15.4, "sonnet": 10.5, "haiku": 10.4, "luna": 10.2, "glm5": 8.7, "jev": 4.7}
L += ["", "## Table R2. Rule 2: all seven models, every tank for itself", "",
      f"{len(r2)} games, one on each of {len({g['map'] for g in r2})} maps (variation 6), up to 60 s, 3 lives, a tank that's destroyed comes back at a random place; ranked by kills (ties: fewer deaths). The players turn one place along the tank numbers each game" + (", so over the 35 games each model took each tank number 5 times (the 23 games of 9 Nov continue the 12 core maps' turning)" if len(r2) == 35 else ", so each model took each tank number once or twice (12 games for 7 models)") + ". Ranges resample games (one a map).", "",
      "| Model | Kills a game (95% range) | Lives lost a game | Games with the most kills (ties count for each) | Table 1 kills (turn mode) |", "|---|---|---|---|---|"]
rng = random.Random(1)
def boot(values):
    draws = sorted(sum(rng.choice(values) for _ in values) / len(values) for _ in range(DRAWS))
    return draws[int(0.025 * DRAWS)], draws[int(0.975 * DRAWS) - 1]
means = {}
for m in sorted(MODELS, key=lambda m: -sum(g["kills"][m] for g in r2)):
    v = [g["kills"][m] for g in r2]
    lo, hi = boot(v)
    means[m] = sum(v) / len(v)
    top = sum(g["kills"][m] == max(g["kills"].values()) for g in r2)
    L.append(f"| {NAMES[m]} | {means[m]:.2f} ({lo:.2f}-{hi:.2f}) | {sum(g['lost'][m] for g in r2) / len(r2):.2f} | {top} | {table1[m]} |")
order = sorted(MODELS, key=lambda m: -means[m])
L += ["", "Pairs whose paired difference (by game) has a 95% range clear of zero, before any correction for the 21 pairs:", ""]
for i, a in enumerate(order):
    for b in order[i + 1:]:
        d = [g["kills"][a] - g["kills"][b] for g in r2]
        lo, hi = boot(d)
        if lo > 0 or hi < 0:
            L.append(f"- {NAMES[a]} over {NAMES[b]}: {sum(d) / len(d):+.2f} ({lo:+.2f} to {hi:+.2f})")
L += ["", f"Rank correlation of Rule 2 kills with Table 1 kills over the seven models: {spearman([means[m] for m in MODELS], [table1[m] for m in MODELS]):+.2f} (about 0.79 is needed to be clear on 7 points). Results: " + ", ".join(f"{k} {v}" for k, v in Counter(g['result'] for g in r2).items()) + f". Logged cost ${sum(g['cost'] for g in r2):.2f}, ${sum(g['cost'] for g in r2) / len(r2):.2f} a game; unusable answers {sum(g['unusable'] for g in r2)} of {sum(g['answers'] for g in r2)}.", "",
      "### Table R2b. Every Rule 2 game", "", "| Map | How it ended | Game s | " + " | ".join(SHORT[m] for m in MODELS) + " | Cost |", "|---|---|---|" + "---|" * len(MODELS) + "---|"]
for g in sorted(r2, key=lambda g: g["map"]):
    L.append(f"| {g['map']} | {g['result']} | {g['seconds']} | " + " | ".join(f"{g['kills'][m]}/{g['lost'][m]}" for m in MODELS) + f" | ${g['cost']:.2f} |")
L += ["", "Cells are kills/lives lost."]

# The first games at 2 s a turn
slow = [g for g in games("one-against-two") + games("free-for-all") if g["ticks"] == 120]
L += ["", "## The two first games, at 2 s a turn (before the pace became 0.5 s)", ""]
for g in slow:
    L.append(f"- {g['log']}: map {g['map']}, {g['result']}, {g['seconds']} s, kills " + ", ".join(f"{m} {g['kills'][m]}" for m in g["names"]) + f"; ${g['cost']:.2f}.")
(HERE / "tables.md").write_text("\n".join(L) + "\n")
print("\n".join(L))
