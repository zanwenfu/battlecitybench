"""Check for T1 (7 Dec 2026; written in a scratch folder, copied here after the fresh-reader check): reproduce the top two's edge over the four from the saved per-game file,
and add a sign-flip test by map for the change in the edge, with Holm over the rows. Free; reads one saved file.

    nice -n 10 python3 -I tools/t1_edge_check.py ${BCB_REPO} > outputs/t1_edge_check.txt
"""
import itertools
import json
import random
import sys
from collections import defaultdict
from pathlib import Path

ROOT = Path(sys.argv[1])
TOP, FOUR = ["Opus", "Sol"], ["Sonnet", "Haiku", "Luna", "GLM"]
ROWS = [("Help off", "help off", "base"), ("30 bullets", "limited bullets", "base"),
        ("Standing still", "standing still", "base"), ("Standing still, count only", "standing still (count only)", "base"),
        ("Real time", "real time", "base"), ("Real time, low effort", "real time, low effort", "real time")]

G = defaultdict(dict)
for line in open(ROOT / "results/2026-11-12-effort/outputs/reasoning_by_condition.jsonl"):
    r = json.loads(line)
    G[(r["condition"], r["model"])][(r["map"], r["variation"])] = r["kills"]


def ci(maps, fn, n=10000):
    rnd = random.Random(1)
    xs = sorted(v for v in (fn([maps[rnd.randrange(len(maps))] for _ in maps]) for _ in range(n)) if v is not None)
    return xs[int(0.025 * len(xs))], xs[int(0.975 * len(xs)) - 1]


def mean_over(games, ms):
    xs = [x for m in ms for x in games.get(m, [])]
    return sum(xs) / len(xs) if xs else None


# Base edge on all 105 games (11-12-numbers says +5.60, +4.65 to +6.59)
base = {p: defaultdict(list) for p in TOP + FOUR}
for p in TOP + FOUR:
    for (m, v), k in G[("base", p)].items():
        base[p][m].append(k)
maps = sorted({m for p in base for m in base[p]})
edge = lambda ms: (sum(mean_over(base[p], ms) for p in TOP) / 2 - sum(mean_over(base[p], ms) for p in FOUR) / 4)
lo, hi = ci(maps, edge)
print(f"Base edge, all 105 games a model: {edge(maps):+.2f} ({lo:+.2f} to {hi:+.2f}); games a model: "
      + ", ".join(f"{p} {len(G[('base', p)])}" for p in TOP + FOUR))

res = []
for name, cond, against in ROWS:
    models_top = [p for p in TOP if G[(cond, p)]]
    models_four = [p for p in FOUR if G[(cond, p)]]
    # per model: map -> list of paired differences (change minus comparison)
    D, CH, BS = {}, {}, {}
    for p in models_top + models_four:
        d, ch, bs = defaultdict(list), defaultdict(list), defaultdict(list)
        for k, v in G[(cond, p)].items():
            d[k[0]].append(v - G[(against, p)][k])
            ch[k[0]].append(v)
            bs[k[0]].append(G[(against, p)][k])
        D[p], CH[p], BS[p] = d, ch, bs
    maps = sorted({m for p in D for m in D[p]})
    n_games = {p: sum(len(x) for x in D[p].values()) for p in D}

    def e(which, ms):
        t = [mean_over(which[p], ms) for p in models_top]
        f = [mean_over(which[p], ms) for p in models_four]
        t, f = [x for x in t if x is not None], [x for x in f if x is not None]
        return sum(t) / len(t) - sum(f) / len(f) if t and f else None
    e_ch, e_bs = e(CH, maps), e(BS, maps)
    stat = e_ch - e_bs
    # weights: stat = sum_m w_m (linear in each map's paired differences, all models on the full map set)
    w = {m: sum(sum(D[p].get(m, [])) / n_games[p] for p in models_top) / len(models_top)
         - sum(sum(D[p].get(m, [])) / n_games[p] for p in models_four) / len(models_four) for m in maps}
    assert abs(sum(w.values()) - stat) < 1e-9
    ws = [w[m] for m in maps]
    if len(ws) <= 16:
        flips = itertools.product((1, -1), repeat=len(ws))
        tot = ext = 0
        for s in flips:
            tot += 1
            ext += abs(sum(a * b for a, b in zip(s, ws))) >= abs(stat) - 1e-12
        p_val, how = ext / tot, f"exact, {tot} sign patterns"
    else:
        rnd = random.Random(1)
        N = 200000
        ext = 0
        for _ in range(N):
            ext += abs(sum(x if rnd.random() < 0.5 else -x for x in ws)) >= abs(stat) - 1e-12
        p_val, how = (ext + 1) / (N + 1), f"random, {N} sign patterns"
    res.append((name, e_bs, e_ch, stat, p_val, how, len(maps), n_games))

print("\nChange in the edge (kills a game), sign-flip by map, two-sided:")
for name, e_bs, e_ch, stat, p_val, how, nm, ng in res:
    print(f"  {name:28s} before {e_bs:+.2f}  under {e_ch:+.2f}  change {stat:+.2f}  p {p_val:.2g}  ({how}; {nm} maps; games: "
          + ", ".join(f"{k} {v}" for k, v in ng.items()) + ")")


def holm(ps):
    order = sorted(range(len(ps)), key=lambda i: ps[i])
    adj, run = [0] * len(ps), 0
    for rank, i in enumerate(order):
        run = max(run, min(1, (len(ps) - rank) * ps[i]))
        adj[i] = run
    return adj


for label, idx in (("five setup rows (no low effort)", [0, 1, 2, 3, 4]), ("all six rows", [0, 1, 2, 3, 4, 5])):
    adj = holm([res[i][4] for i in idx])
    print(f"\nHolm over the {label}: " + "; ".join(f"{res[i][0]} {a:.2g}" for i, a in zip(idx, adj)))
