"""Job 1: how stable is Table 1's order of the seven models on kills a game? (free; no model, no network)

    nice -n 10 python3 results/2026-11-08-review-followups/tools/order_stability.py

Reads the per-game rows behind Table 1 (results/paper/per_game.csv, table "common105": every map 1-35 x variations
6-8), checks them against the independent re-read of the logs in results/2026-11-04-statistics/outputs/games.json,
then resamples the 35 maps with replacement (each map keeps its 3 variations; all seven models get the same maps in a
draw, so the pairing is kept), 10,000 draws, seed 1. Standard library only. Writes order_stability.md and
order_stability.json next to this folder's README.
"""
from __future__ import annotations

import collections
import csv
import json
import math
import random
import statistics
from pathlib import Path

HERE = Path(__file__).resolve().parents[1]
ROOT = HERE.parents[1]
DRAWS = 10_000
SEED = 1
MODELS = ["Claude Opus 5.5", "gpt-6.1-sol", "Claude Sonnet 5.5", "Claude Haiku 5.5", "gpt-6-luna",
          "GLM 5 (open weights)", "TypeSafe Jev 1.14"]
SHORT = {"Claude Opus 5.5": "Opus", "gpt-6.1-sol": "Sol", "Claude Sonnet 5.5": "Sonnet", "Claude Haiku 5.5": "Haiku",
         "gpt-6-luna": "Luna", "GLM 5 (open weights)": "GLM 5", "TypeSafe Jev 1.14": "Jev"}
KEYS = [(m, v) for m in range(1, 36) for v in (6, 7, 8)]


# --- data ------------------------------------------------------------------------------------------------------
def load() -> dict[str, dict[tuple[int, int], int]]:
    kills: dict[str, dict[tuple[int, int], int]] = {m: {} for m in MODELS}
    with open(ROOT / "results/paper/per_game.csv", newline="") as f:
        for r in csv.DictReader(f):
            if r["table"] == "common105" and r["player"] in kills:
                key = (int(r["map"]), int(r["variation"]))
                assert key not in kills[r["player"]], ("duplicate", r["player"], key)
                kills[r["player"]][key] = int(r["kills"])
    for m in MODELS:
        assert sorted(kills[m]) == KEYS, (m, len(kills[m]))
    # Independent check: the statistics folder re-read the archived logs itself (results/2026-11-04-statistics/tools/data.py).
    other = json.load(open(ROOT / "results/2026-11-04-statistics/outputs/games.json"))["common105"]
    for m in MODELS:
        theirs = {(g["map"], g["variation"]): g["kills"] for g in other[m]}
        assert theirs == kills[m], f"{m}: per_game.csv and the statistics re-read differ"
    return kills


# --- statistics ------------------------------------------------------------------------------------------------
def kendall_tau_b(x: list[float], y: list[float]) -> float:
    conc = disc = tx = ty = 0
    n = len(x)
    for i in range(n):
        for j in range(i + 1, n):
            dx, dy = x[i] - x[j], y[i] - y[j]
            if dx == 0 and dy == 0:
                continue
            if dx == 0:
                tx += 1
            elif dy == 0:
                ty += 1
            elif dx * dy > 0:
                conc += 1
            else:
                disc += 1
    return (conc - disc) / math.sqrt((conc + disc + tx) * (conc + disc + ty))


def signflip_exact(diffs: list[int]) -> float:
    """Exact two-sided paired sign-flip test on per-map summed differences (integers): under the null each map's
    sum is equally likely to carry either sign. Exact null by convolution over maps."""
    t = abs(sum(diffs))
    dist = {0: 1}
    nz = [abs(d) for d in diffs if d != 0]
    for d in nz:
        nxt: dict[int, int] = collections.defaultdict(int)
        for s, c in dist.items():
            nxt[s + d] += c
            nxt[s - d] += c
        dist = nxt
    return sum(c for s, c in dist.items() if abs(s) >= t) / 2 ** len(nz)


def holm(ps: list[float]) -> list[float]:
    order = sorted(range(len(ps)), key=lambda i: ps[i])
    adj, run = [0.0] * len(ps), 0.0
    for rank, i in enumerate(order):
        run = max(run, min(1.0, (len(ps) - rank) * ps[i]))
        adj[i] = run
    return adj


def pct(sorted_values: list[float], q: float) -> float:
    """The project's percentile convention (results/2026-11-04-statistics/tools/stats.py): v[int(q*n)] for the low end,
    v[int(q*n) - 1] for the high end."""
    n = len(sorted_values)
    return sorted_values[int(q * n)] if q < 0.5 else sorted_values[int(q * n) - 1]


# --- main ------------------------------------------------------------------------------------------------------
def main() -> None:
    kills = load()
    maps = list(range(1, 36))
    msum = {m: [sum(kills[m][(mp, v)] for v in (6, 7, 8)) for mp in maps] for m in MODELS}
    mean = {m: sum(msum[m]) / 105 for m in MODELS}
    order = sorted(MODELS, key=lambda m: -mean[m])
    assert order == MODELS, ("Table 1's kills order changed", order)
    real = [mean[m] for m in order]
    n_models = len(order)
    pairs = [(i, j) for i in range(n_models) for j in range(i + 1, n_models)]

    rng = random.Random(SEED)
    keep = {p: 0 for p in pairs}
    tie = {p: 0 for p in pairs}
    full = 0
    taus: list[float] = []
    ranks = {m: [] for m in order}
    diffs = {p: [] for p in pairs}
    for _ in range(DRAWS):
        idx = [rng.randrange(35) for _ in range(35)]
        means = [sum(msum[m][i] for i in idx) / 105 for m in order]
        for (i, j) in pairs:
            if means[i] > means[j]:
                keep[(i, j)] += 1
            elif means[i] == means[j]:
                tie[(i, j)] += 1
            diffs[(i, j)].append(means[i] - means[j])
        if all(means[k] > means[k + 1] for k in range(n_models - 1)):
            full += 1
        taus.append(kendall_tau_b(means, real))
        for k, m in enumerate(order):
            ranks[m].append(1 + sum(1 for x in means if x > means[k]))  # competition rank: ties share the better rank
    taus.sort()

    # Paired tests, map as the unit, all 21 pairs, Holm over the 21.
    ps = [signflip_exact([msum[order[i]][k] - msum[order[j]][k] for k in range(35)]) for (i, j) in pairs]
    hp = holm(ps)
    out_pairs = []
    for n, (i, j) in enumerate(pairs):
        d = sorted(diffs[(i, j)])
        out_pairs.append({"a": order[i], "b": order[j], "adjacent": j == i + 1, "diff": real[i] - real[j],
                          "lo": pct(d, 0.025), "hi": pct(d, 0.975), "keeps": keep[(i, j)] / DRAWS,
                          "ties": tie[(i, j)] / DRAWS, "p": ps[n], "holm": hp[n]})

    # Tiers: groups in which no pair is told apart (Holm p >= 0.05) while each group is told apart from the next.
    apart = {(p["a"], p["b"]): p["holm"] < 0.05 for p in out_pairs}
    apart |= {(b, a): v for (a, b), v in list(apart.items())}

    summary = {
        "draws": DRAWS, "seed": SEED, "order": order, "means": {m: mean[m] for m in order},
        "adjacent": [p for p in out_pairs if p["adjacent"]],
        "full_order_holds": full / DRAWS,
        "tau": {"median": statistics.median(taus), "lo": pct(taus, 0.025), "hi": pct(taus, 0.975),
                "share_tau_1": sum(t == 1.0 for t in taus) / DRAWS,
                "mean": sum(taus) / DRAWS},
        "tau_values": dict(sorted(collections.Counter(round(t, 4) for t in taus).items(), reverse=True)),
        "ranks": {m: {"median": statistics.median(ranks[m]), "lo": sorted(ranks[m])[int(0.025 * DRAWS)],
                      "hi": sorted(ranks[m])[int(0.975 * DRAWS) - 1],
                      "share_at_table1_rank": sum(r == k + 1 for r in ranks[m]) / DRAWS}
                  for k, m in enumerate(order)},
        "pairs": out_pairs,
    }
    (HERE / "order_stability.json").write_text(json.dumps(summary, indent=1))

    L = ["# Job 1. How stable is Table 1's order of the seven models (kills a game)?", "",
         f"Generated by `tools/order_stability.py`. Data: `results/paper/per_game.csv` (table common105), checked equal game by game to the statistics folder's own re-read of the logs. {DRAWS:,} draws resampling the 35 maps with replacement (each map keeps its 3 variations; one set of maps per draw for all seven models), seed {SEED}. A tie in a draw counts as the order not kept.", "",
         "Table 1's order: " + " > ".join(f"{SHORT[m]} {mean[m]:.2f}" for m in order) + ".", "",
         "## Adjacent pairs", "",
         "| Pair (Table 1 order) | Difference, kills a game | 95% range by map | Draws keeping the order | Draws tied | Draws reversed |",
         "|---|---|---|---|---|---|"]
    for p in summary["adjacent"]:
        L.append(f"| {SHORT[p['a']]} > {SHORT[p['b']]} | {p['diff']:+.2f} | {p['lo']:+.2f} to {p['hi']:+.2f} | {p['keeps']:.1%} | {p['ties']:.1%} | {1 - p['keeps'] - p['ties']:.1%} |")
    t = summary["tau"]
    L += ["", f"**The full order holds** (all six adjacent pairs strictly in Table 1's order) in **{full / DRAWS:.1%}** of draws.", "",
          f"**Kendall's tau-b**, resampled order against Table 1's: median {t['median']:.3f}, 95% range {t['lo']:.3f} to {t['hi']:.3f} (mean {t['mean']:.3f}); tau = 1 in {t['share_tau_1']:.1%} of draws. With 7 models one swapped pair gives 0.905, two give 0.810, three 0.714.", "",
          "Tau values seen (share of draws): " + ", ".join(f"{k:.3f}: {v / DRAWS:.1%}" for k, v in list(summary['tau_values'].items())[:8]) + ".", "",
          "## Each model's rank across draws", "",
          "| Model | Table 1 rank | Median rank | 95% range of rank | Draws at its Table 1 rank |", "|---|---|---|---|---|"]
    for k, m in enumerate(order):
        r = summary["ranks"][m]
        L.append(f"| {SHORT[m]} | {k + 1} | {r['median']:g} | {r['lo']}-{r['hi']} | {r['share_at_table1_rank']:.1%} |")
    L += ["", "(Rank 1 = most kills; a model tied in a draw takes the better rank.)", "",
          "## All 21 pairs: which can be told apart", "",
          "Difference in kills a game, 95% range resampling maps (the same draws), and an exact two-sided sign-flip test on the 35 per-map sums (the paper's Table 2b test), Holm over the 21 pairs. *Told apart* = Holm p under 0.05.", "",
          "| Pair | Difference | 95% range by map | Draws keeping the order | p (sign-flip, by map) | Holm over 21 | Told apart |",
          "|---|---|---|---|---|---|---|"]
    for p in out_pairs:
        L.append(f"| {SHORT[p['a']]} > {SHORT[p['b']]} | {p['diff']:+.2f} | {p['lo']:+.2f} to {p['hi']:+.2f} | {p['keeps']:.1%} | {p['p']:.4f} | {p['holm']:.4f} | {'yes' if p['holm'] < 0.05 else 'no'} |")
    (HERE / "order_stability.md").write_text("\n".join(L) + "\n")
    print("\n".join(L))
    print("\nApart (Holm<0.05):", sorted((SHORT[a], SHORT[b]) for (a, b), v in apart.items() if v and order.index(a) < order.index(b)))


if __name__ == "__main__":
    main()
