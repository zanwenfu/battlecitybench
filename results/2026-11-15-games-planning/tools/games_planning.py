"""Two free checks of how many games it takes (15 Nov 2026; reads saved results only; no model, no replay).
Plan fixed first: research_notes/games_planning_plan_2026-11-15.md.

    python3 -I results/2026-11-15-games-planning/tools/games_planning.py > results/2026-11-15-games-planning/outputs/games_planning.txt

Check 1: two arenas on different maps, n maps each: how often they name the same leader for each pair, the same whole
order, every pair's leader the same; beside it, the earlier measure (n maps against all 70 duels) on the same draws.
Check 2: spending a budget of duels evenly, by a pre-screen on the solo scores, or by a two-stage rule; judged by (a)
two arenas on different maps and (b) all 70 duels. The duels and the order are read and fitted exactly as in
results/2026-11-12-how-many-games/tools/subsample.py (checked here against a copy of its fitting code), with one rule
added (the plan's changes): fitted strengths equal to 9 significant digits count as tied, and an order with a tie counts
as neither right nor agreeing. (The earlier code broke such ties by rounding noise; 10 of 300 random sub-tournaments
have one.)
"""
import collections
import csv
import itertools
import json
import math
import random
from pathlib import Path

import numpy as np

R = Path(__file__).resolve().parents[2]
NAMES = {"sol": "Sol", "opus": "Opus", "luna": "Luna", "sonnet": "Sonnet", "haiku": "Haiku", "glm5": "GLM", "jev": "Jev"}
SOLO = {"Claude Opus 5.5": "opus", "gpt-6.1-sol": "sol", "Claude Sonnet 5.5": "sonnet", "Claude Haiku 5.5": "haiku",
        "gpt-6-luna": "luna", "GLM 5 (open weights)": "glm5", "TypeSafe Jev 1.14": "jev"}
DRAWS, SEED = 2000, 1

# ---- the duels, read as in subsample.py ----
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
REC = np.zeros((L, P, 3))  # per map and pair: wins of the pair's first player, of its second, draws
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
assert len(G) == 1470 and (REC.sum(axis=2) == 2).all(), "expected 2 duels for every pair on every map"


def bt_batch(rec, iters=150):
    """Bradley-Terry orders for a batch of records rec[D, P, 3], as subsample.bt: draws as halves, prior 0.1."""
    D = rec.shape[0]
    S = np.zeros((D, K))
    np.add.at(S, (slice(None), PI), rec[:, :, 0] + 0.5 * rec[:, :, 2])
    np.add.at(S, (slice(None), PJ), rec[:, :, 1] + 0.5 * rec[:, :, 2])
    N = np.zeros((D, K, K))
    n = rec.sum(axis=2)
    N[:, PI, PJ] = n
    N[:, PJ, PI] = n
    p = np.ones((D, K))
    for _ in range(iters):
        den = (N / (p[:, :, None] + p[:, None, :])).sum(axis=2)
        new = np.where(den > 0, (S + 0.1) / np.where(den > 0, den, 1), p)
        p = new / np.exp(np.log(new).mean(axis=1, keepdims=True))
    lp = np.round(np.log(p), 9)  # strengths equal to 9 significant digits are tied
    tied = (np.diff(np.sort(lp, axis=1), axis=1) == 0).any(axis=1)
    return np.argsort(-lp, axis=1, kind="stable"), tied


def leaders(rec):
    """Per pair: 0 if its first player has more wins, 1 if its second, -1 if level (draws not counted)."""
    return np.where(rec[..., 0] > rec[..., 1], 0, np.where(rec[..., 1] > rec[..., 0], 1, -1))


def records(orders, k):
    """orders[D, M]: each arena's maps in order; k[D, P]: maps a pair plays (from the start). Returns rec[D, P, 3]."""
    C = np.cumsum(REC[orders], axis=1)  # D, M, P, 3
    idx = np.clip(k - 1, 0, None)[:, None, :, None]
    rec = np.take_along_axis(C, np.broadcast_to(idx, (k.shape[0], 1, P, 3)), axis=1)[:, 0]
    return np.where((k > 0)[:, :, None], rec, 0.0)


# ---- a copy of subsample.py's fitting code, to check bt_batch against it ----
def bt_reference(rec, iters=150):
    w, n = collections.Counter(), collections.Counter()
    for (a, b), (x, y, d) in zip(PAIRS, rec):
        w[a] += x + 0.5 * d
        w[b] += y + 0.5 * d
        n[frozenset((a, b))] += x + y + d
    p = {m: 1.0 for m in PLAYERS}
    for _ in range(iters):
        new = {}
        for m in PLAYERS:
            den = sum(n[frozenset((m, o))] / (p[m] + p[o]) for o in PLAYERS if o != m and n[frozenset((m, o))])
            new[m] = (w[m] + 0.1) / den if den else p[m]
        mean = math.exp(sum(math.log(v) for v in new.values()) / len(new))
        p = {m: v / mean for m, v in new.items()}
    lp = {m: round(math.log(v), 9) for m, v in p.items()}
    return sorted(PLAYERS, key=lambda m: -p[m]), len(set(lp.values())) < len(lp)


FULL = REC.sum(axis=0)[None]
_o, _t = bt_batch(FULL, 400)
FULL_ORDER = _o[0]
FULL_LEAD = leaders(FULL)[0]
assert not _t[0] and [PLAYERS[i] for i in FULL_ORDER] == bt_reference(FULL[0], 400)[0] == \
    ["sol", "opus", "luna", "sonnet", "haiku", "glm5", "jev"], "the full-data order differs from the earlier analysis"
assert (FULL_LEAD >= 0).all(), "a pair is level over all 70 duels"
rng = random.Random(99)
n_tied = 0
for _ in range(300):  # the batch fit gives the reference's order and ties on random sub-tournaments
    n = rng.choice((1, 2, 3, 5, 8, 12, 17))
    maps = rng.sample(range(L), n)
    rec = REC[maps].sum(axis=0)
    o, t = bt_batch(rec[None])
    ref_order, ref_tied = bt_reference(rec)
    assert t[0] == ref_tied, "the two fits disagree about a tie"
    assert t[0] or [PLAYERS[i] for i in o[0]] == ref_order, "bt_batch differs from the reference"
    n_tied += int(t[0])
print(f"{len(G)} duels, {K} players, {P} pairs, {L} maps. Order on all duels: "
      + ", ".join(NAMES[PLAYERS[i]] for i in FULL_ORDER) + " (as in the earlier analysis). Check of the fast fit against "
      f"a copy of the earlier code on 300 random sub-tournaments: the same order on all {300 - n_tied} without a tie, "
      f"and the same {n_tied} ties.")


def name(p):
    a, b = PAIRS[p]
    lead, other = (a, b) if FULL_LEAD[p] == 0 else (b, a)
    x = FULL[0, p, 0] if FULL_LEAD[p] == 0 else FULL[0, p, 1]
    y = FULL[0, p, 1] if FULL_LEAD[p] == 0 else FULL[0, p, 0]
    return f"{NAMES[lead]} over {NAMES[other]} ({int(x)}-{int(y)})"


def shuffles(seed):
    rng = random.Random(seed)
    out = []
    for _ in range(DRAWS):
        perm = list(range(L))
        rng.shuffle(perm)
        out.append(perm)
    return np.array(out)


# ---- Check 1: two arenas on different maps ----
print("\n== Check 1: two arenas on different maps (n maps each, no map shared), 2,000 draws ==")
NS = (1, 2, 3, 5, 8, 12, 17)
perms = shuffles(SEED)
c1 = {}
for n in NS:
    kfull = np.full((DRAWS, P), n)
    A, B = records(perms[:, :n], kfull), records(perms[:, n:2 * n], kfull)
    la, lb = leaders(A), leaders(B)
    (oa, ta), (ob, tb) = bt_batch(A), bt_batch(B)
    c1[n] = {"pair_same": ((la == lb) & (la >= 0)).mean(axis=0),
             "pair_in": (la == FULL_LEAD[None]).mean(axis=0),
             "order_same": ((oa == ob).all(axis=1) & ~ta & ~tb).mean(),
             "order_in": ((oa == FULL_ORDER[None]).all(axis=1) & ~ta).mean(),
             "tied": ta.mean(),
             "all_same": ((la == lb) & (la >= 0)).all(axis=1).mean(),
             "all_in": (la == FULL_LEAD[None]).all(axis=1).mean()}
pc = lambda x: f"{100 * x:5.1f}%"  # noqa: E731
print("  n maps  duels a pair   whole order: two arenas agree | arena right (earlier measure)   every pair's leader: agree | right")
for n in NS:
    c = c1[n]
    print(f"  {n:5d}  {2 * n:9d}       {pc(c['order_same'])}                    {pc(c['order_in'])}"
          f"                       {pc(c['all_same'])}       {pc(c['all_in'])}      (an arena's order has a tie: {pc(c['tied'])})")
order_pairs = sorted(range(P), key=lambda p: abs(FULL[0, p, 0] - FULL[0, p, 1]))
print("\n  Each pair: two arenas name the same leader | the arena's leader is the full-data leader (earlier measure)")
print("  pair (record over 70 duels)          " + "  ".join(f"n={n:<2d}       " for n in NS))
for p in order_pairs:
    print(f"  {name(p):36s} " + "  ".join(f"{100 * c1[n]['pair_same'][p]:3.0f}% | {100 * c1[n]['pair_in'][p]:3.0f}%" for n in NS))
print("\n  Smallest n tried at which two arenas agree on the pair's leader in at least 95% of draws, "
      "and (earlier measure) the arena is right in 95%:")
for p in order_pairs:
    same = next((n for n in NS if c1[n]["pair_same"][p] >= 0.95), None)
    right = next((n for n in NS if c1[n]["pair_in"][p] >= 0.95), None)
    print(f"  {name(p):36s} two arenas agree: {str(same) + ' maps' if same else 'not by 17 maps'}; "
          f"right: {str(right) + ' maps' if right else 'not by 17 maps'}")

# ---- Check 2: plan the games with the solo scores ----
print("\n== Check 2: planning an arena's games with the solo scores ==")
solo = collections.defaultdict(lambda: collections.defaultdict(dict))
for r in csv.DictReader(open(R / "paper" / "per_game.csv")):
    if r["table"] == "common105" and r["player"] in SOLO:
        solo[SOLO[r["player"]]][int(r["map"])][r["variation"]] = int(r["kills"])
VARS = sorted({v for pl in solo.values() for m in pl.values() for v in m})
assert len(VARS) == 3 and all(sorted(solo[pl]) == MAPS and all(sorted(solo[pl][m]) == VARS for m in MAPS) for pl in PLAYERS), \
    "expected 35 maps x 3 variations for every player"


def screen(variations):
    """Per pair: the paired difference in solo kills a game (first minus second), its 95% interval (maps resampled)."""
    out = []
    for a, b in PAIRS:
        d = [sum(solo[a][m][v] - solo[b][m][v] for v in variations) / len(variations) for m in MAPS]
        rng = random.Random(1)
        draws = sorted(sum(rng.choice(d) for _ in range(L)) / L for _ in range(10000))
        out.append((sum(d) / L, draws[249], draws[9749]))
    return out


SCREEN = screen(VARS)
CLEAR = np.array([lo > 0 or hi < 0 for _, lo, hi in SCREEN])
print("  Solo kills a game (105 games a player): " + ", ".join(
    f"{NAMES[pl]} {sum(sum(solo[pl][m].values()) for m in MAPS) / (3 * L):.2f}" for pl in PLAYERS))
print(f"  Pre-screen: {int((~CLEAR).sum())} close pairs (the paired solo interval includes 0), {int(CLEAR.sum())} clear:")
for p in order_pairs:
    a, b = PAIRS[p]
    mean, lo, hi = SCREEN[p]
    agrees = (mean > 0) == (FULL_LEAD[p] == 0)
    print(f"    {name(p):36s} solo {NAMES[a]} minus {NAMES[b]}: {mean:+.2f} ({lo:+.2f} to {hi:+.2f})  "
          f"{'CLOSE' if not CLEAR[p] else 'clear'}; the solo leader {'is' if agrees else 'is NOT'} the head-to-head leader")
for v in VARS:
    s = screen([v])
    close = [p for p in range(P) if not (s[p][1] > 0 or s[p][2] < 0)]
    print(f"  With variation {v} alone (35 games a player): close pairs: "
          + ", ".join(f"{NAMES[PAIRS[p][0]]}-{NAMES[PAIRS[p][1]]}" for p in close))


def plan(scheme, budget, orders, cap):
    """Maps per pair, k[D, P], for one arena per row of orders."""
    D = orders.shape[0]
    if scheme == "even":
        return np.full((D, P), min(budget // (2 * P), cap))
    if scheme == "solo":
        n_close = int((~CLEAR).sum())
        rest = budget - 2 * int(CLEAR.sum())
        each = min(rest // (2 * n_close), cap) if n_close else 0
        return np.tile(np.where(CLEAR, 1, max(each, 1)), (D, 1))
    if scheme == "two-stage":
        first = REC[orders[:, 0]]  # D, P, 3: the first map's two duels
        settled = (first[:, :, 0] == 2) | (first[:, :, 1] == 2)
        n_open = (~settled).sum(axis=1)
        rest = budget - 2 * P
        extra = np.where(n_open > 0, rest // (2 * np.maximum(n_open, 1)), 0)
        return np.where(settled, 1, np.minimum(1 + extra[:, None], cap))
    raise ValueError(scheme)


BUDGETS = (84, 126, 168, 210, 252, 336, 504, 714)
SCHEMES = ("even", "solo", "two-stage")
LABEL = {"even": "Even", "solo": "Solo-planned", "two-stage": "Two-stage"}
perms2 = shuffles(SEED + 1)
half_a, half_b = perms2[:, :17], perms2[:, 17:34]
rows = []
for budget in BUDGETS:
    for scheme in SCHEMES:
        ka, kb = plan(scheme, budget, half_a, 17), plan(scheme, budget, half_b, 17)
        A, B = records(half_a, ka), records(half_b, kb)
        la, lb = leaders(A), leaders(B)
        (oa, ta), (ob, tb) = bt_batch(A), bt_batch(B)
        agree_order = ((oa == ob).all(axis=1) & ~ta & ~tb).mean()
        agree_all = ((la == lb) & (la >= 0)).all(axis=1).mean()
        close_agree = ((la == lb) & (la >= 0))[:, ~CLEAR].all(axis=1).mean()
        kf = plan(scheme, budget, perms2, 35)
        F = records(perms2, kf)
        of, tf = bt_batch(F)
        right_order = ((of == FULL_ORDER[None]).all(axis=1) & ~tf).mean()
        right_all = (leaders(F) == FULL_LEAD[None]).all(axis=1).mean()
        rows.append((budget, scheme, 2 * ka.sum(axis=1).mean(), agree_order, agree_all, close_agree, 2 * kf.sum(axis=1).mean(),
                     right_order, right_all))
print("\n  (a) Two arenas on different maps (each its own 17 maps; a pair at most 17 maps), and (b) one arena against "
      "all 70 duels (a pair at most 35 maps; once a close pair has all 35 its record is the truth by construction):")
print("  budget  scheme         (a) duels used  whole order agrees  every leader agrees  close pairs' leaders agree"
      "   (b) duels used  whole order right  every leader right")
for budget, scheme, used_a, ao, aa, ca, used_b, ro, ra in rows:
    print(f"  {budget:5d}   {LABEL[scheme]:13s}  {used_a:12.0f}    {pc(ao)}              {pc(aa)}               {pc(ca)}"
          f"                {used_b:12.0f}    {pc(ro)}             {pc(ra)}")
even_17 = next(r for r in rows if r[0] == 714 and r[1] == "even")
print(f"\n  Even at 17 maps a pair ({even_17[2]:.0f} duels an arena): two arenas agree on the whole order in {pc(even_17[3])}.")
for scheme in ("solo", "two-stage"):
    hit = next((r for r in rows if r[1] == scheme and r[3] >= even_17[3]), None)
    print(f"  {LABEL[scheme]} first matches or passes it at: "
          + (f"budget {hit[0]} ({hit[2]:.0f} duels used, {pc(hit[3])})" if hit else "no budget tried"))
