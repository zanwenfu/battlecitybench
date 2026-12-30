"""Exploratory, chosen after the planned scheme failed (research_notes/games_planning_plan_2026-11-15.md, changes):
tiers from solo play, head-to-head only within a tier (15 Nov 2026; reads saved results only; no model, no replay).

    python3 -I results/2026-11-15-games-planning/tools/tiers_exploratory.py > results/2026-11-15-games-planning/outputs/tiers_exploratory.txt

Two arenas on different maps (the 35 maps shuffled; arena A takes 17, arena B the next 17; 2,000 draws, the same
draws as check 2 of games_planning.py). Each arena, on its own maps only:
- Tiers: screens its solo games (7 players x 17 maps x 3 variations): per pair the paired difference in solo kills a
  game with its 95% interval (its maps resampled, 10,000 times). A clear pair (interval excludes 0) is ordered by its
  solo scores and plays no duels. A close pair plays k maps of duels (both duels a map) and is ordered by wins; level
  is unresolved.
- Even: every pair plays k maps of duels; ordered by wins (Copeland) and, as before, by Bradley-Terry.
The order is by pairs won (Copeland); an order with two agents level is unresolved. Two arenas agree when both orders
are resolved and the same. Also: each arena's order against the full-data order, and how well each arena's screen does.
"""
import csv
import itertools
import json
import random
from pathlib import Path

import numpy as np

R = Path(__file__).resolve().parents[2]
NAMES = {"sol": "Sol", "opus": "Opus", "luna": "Luna", "sonnet": "Sonnet", "haiku": "Haiku", "glm5": "GLM", "jev": "Jev"}
SOLO = {"Claude Opus 5.5": "opus", "gpt-6.1-sol": "sol", "Claude Sonnet 5.5": "sonnet", "Claude Haiku 5.5": "haiku",
        "gpt-6-luna": "luna", "GLM 5 (open weights)": "glm5", "TypeSafe Jev 1.14": "jev"}
DRAWS, SEED, BOOT = 2000, 1, 10000

G = []
for r in csv.DictReader(open(R / "2026-11-04-duel-diagnosis" / "per_game.csv")):
    G.append({"map": int(r["map"]), "p1": r["p1"], "p2": r["p2"], "result": r["result"]})
for line in open(R / "2026-11-12-duels-unseen" / "outputs" / "diag_new.jsonl"):
    r = json.loads(line)
    G.append({"map": r["stage"], "p1": r["p1"], "p2": r["p2"], "result": r["result"]})
PLAYERS = sorted({g["p1"] for g in G} | {g["p2"] for g in G})
K = len(PLAYERS)
IDX = {p: i for i, p in enumerate(PLAYERS)}
PAIRS = list(itertools.combinations(PLAYERS, 2))
P = len(PAIRS)
PIDX = {pr: i for i, pr in enumerate(PAIRS)}
PI = np.array([IDX[a] for a, _ in PAIRS])
PJ = np.array([IDX[b] for _, b in PAIRS])
MAPS = sorted({g["map"] for g in G})
L = len(MAPS)
MIDX = {m: i for i, m in enumerate(MAPS)}
REC = np.zeros((L, P, 3))
for g in G:
    a, b = g["p1"], g["p2"]
    p, flip = (PIDX[(a, b)], False) if (a, b) in PIDX else (PIDX[(b, a)], True)
    m = MIDX[g["map"]]
    if g["result"] == "p1":
        REC[m, p, 1 if flip else 0] += 1
    elif g["result"] == "p2":
        REC[m, p, 0 if flip else 1] += 1
    else:
        REC[m, p, 2] += 1
assert len(G) == 1470 and (REC.sum(axis=2) == 2).all()

solo = {pl: {} for pl in PLAYERS}
for r in csv.DictReader(open(R / "paper" / "per_game.csv")):
    if r["table"] == "common105" and r["player"] in SOLO:
        solo[SOLO[r["player"]]].setdefault(int(r["map"]), []).append(int(r["kills"]))
assert all(sorted(solo[pl]) == MAPS and all(len(v) == 3 for v in solo[pl].values()) for pl in PLAYERS)
SOLO_MAP = np.array([[sum(solo[pl][m]) / 3 for m in MAPS] for pl in PLAYERS])  # K x L: mean solo kills on each map
DIFF = SOLO_MAP[PI] - SOLO_MAP[PJ]  # P x L: the pair's first player minus its second, per map

FULL = REC.sum(axis=0)
FULL_LEAD = np.where(FULL[:, 0] > FULL[:, 1], 0, np.where(FULL[:, 1] > FULL[:, 0], 1, -1))
TRUE_CLOSE = {("haiku", "sonnet"), ("luna", "sonnet"), ("haiku", "luna"), ("opus", "sol")}


def copeland(lead):
    """lead[P]: 0 = first player wins the pair, 1 = second, -1 = unresolved. Returns (order, resolved)."""
    won = np.zeros(K, dtype=int)
    for p in range(P):
        if lead[p] == 0:
            won[PI[p]] += 1
        elif lead[p] == 1:
            won[PJ[p]] += 1
    resolved = len(set(won.tolist())) == K
    return tuple(np.argsort(-won, kind="stable")), resolved


FULL_ORDER, ok = copeland(FULL_LEAD)
assert ok and [PLAYERS[i] for i in FULL_ORDER] == ["sol", "opus", "luna", "sonnet", "haiku", "glm5", "jev"]


def bt_order(rec, iters=150):
    S = np.zeros(K)
    np.add.at(S, PI, rec[:, 0] + 0.5 * rec[:, 2])
    np.add.at(S, PJ, rec[:, 1] + 0.5 * rec[:, 2])
    N = np.zeros((K, K))
    n = rec.sum(axis=1)
    N[PI, PJ] = n
    N[PJ, PI] = n
    p = np.ones(K)
    for _ in range(iters):
        den = (N / (p[:, None] + p[None, :])).sum(axis=1)
        new = np.where(den > 0, (S + 0.1) / np.where(den > 0, den, 1), p)
        p = new / np.exp(np.log(new).mean())
    lp = np.round(np.log(p), 9)
    return tuple(np.argsort(-lp, kind="stable")), len(set(lp.tolist())) == K


def screen(maps, gen):
    """Clear pairs (bool[P]) and the solo leader (0/1, -1 if the mean difference is exactly 0) on the arena's maps."""
    d = DIFF[:, maps]  # P x n
    idx = gen.integers(0, len(maps), size=(BOOT, len(maps)))
    means = d[:, idx].mean(axis=2)  # P x BOOT
    lo, hi = np.percentile(means, [2.5, 97.5], axis=1)
    m = d.mean(axis=1)
    return (lo > 0) | (hi < 0), np.where(m > 0, 0, np.where(m < 0, 1, -1))


def duel_lead(maps):
    rec = REC[maps].sum(axis=0)
    return np.where(rec[:, 0] > rec[:, 1], 0, np.where(rec[:, 1] > rec[:, 0], 1, -1)), rec


rng = random.Random(SEED + 1)  # the same shuffles as check 2 of games_planning.py
perms = []
for _ in range(DRAWS):
    perm = list(range(L))
    rng.shuffle(perm)
    perms.append(perm)
gen = np.random.default_rng(7)
KS = (2, 3, 5, 8, 12, 17)
res = {k: {"tiers": [], "even_cop": [], "even_bt": [], "tiers_right": [], "even_cop_right": [], "even_bt_right": [],
           "tiers_duels": []} for k in KS}
scr = {"n_close": [], "exact": 0, "missed_true_close": 0, "clear_wrong": 0, "clear_total": 0}
for perm in perms:
    halves = (perm[:17], perm[17:34])
    screens = [screen(h, gen) for h in halves]
    for clear, sl in screens:
        close = {PAIRS[p] for p in range(P) if not clear[p]}
        scr["n_close"].append(len(close))
        scr["exact"] += close == TRUE_CLOSE
        scr["missed_true_close"] += len(TRUE_CLOSE - close)
        scr["clear_total"] += int(clear.sum())
        scr["clear_wrong"] += int(((sl != FULL_LEAD) & clear).sum())
    for k in KS:
        out = {}
        for name in ("tiers", "even_cop", "even_bt"):
            out[name] = []
        duels = []
        for h, (clear, sl) in zip(halves, screens):
            dl, rec = duel_lead(h[:k])
            tiers_lead = np.where(clear, sl, dl)
            out["tiers"].append(copeland(tiers_lead))
            out["even_cop"].append(copeland(dl))
            out["even_bt"].append(bt_order(rec))
            duels.append(2 * k * int((~clear).sum()))
        for name in ("tiers", "even_cop", "even_bt"):
            (oa, ra), (ob, rb) = out[name]
            res[k][name].append(ra and rb and oa == ob)
            res[k][name + "_right"].append(ra and oa == FULL_ORDER)
        res[k]["tiers_duels"].append(sum(duels) / 2)

n = 2 * DRAWS
print(f"Exploratory: tiers from solo play, two arenas on different maps (17 maps each), {DRAWS} draws.")
print(f"Each arena's screen (17 maps x 3 solo games a player): close pairs {np.mean(scr['n_close']):.1f} on average "
      f"(range {min(scr['n_close'])}-{max(scr['n_close'])}); exactly the 4 close pairs of the full data in "
      f"{100 * scr['exact'] / n:.1f}% of arenas; true close pairs missed {scr['missed_true_close'] / n:.2f} an arena; "
      f"clear pairs whose solo leader is not the full-data head-to-head leader: {scr['clear_wrong']} of "
      f"{scr['clear_total']} ({100 * scr['clear_wrong'] / scr['clear_total']:.2f}%).")
print("\n  k maps   Tiers: duels an arena   two arenas agree   arena's order = full-data order   |   Even: duels an arena"
      "   agree (pairs won)   agree (Bradley-Terry)   right (pairs won)   right (Bradley-Terry)")
for k in KS:
    r = res[k]
    pc = lambda xs: f"{100 * sum(xs) / len(xs):5.1f}%"  # noqa: E731
    print(f"  {k:5d}    {np.mean(r['tiers_duels']):12.0f}           {pc(r['tiers'])}            {pc(r['tiers_right'])}"
          f"                    |   {2 * k * P:10d}           {pc(r['even_cop'])}              {pc(r['even_bt'])}"
          f"               {pc(r['even_cop_right'])}            {pc(r['even_bt_right'])}")
print("\n  Tiers also uses each arena's solo games: 7 players x 17 maps x 3 variations = 357 a arena; a solo game has one"
      " model answering, a duel two.")
