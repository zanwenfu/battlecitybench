"""How stable the duel results are under fewer maps (free; reads saved per-duel results; no replay, no model).
Plan fixed first: research_notes/how_many_games_plan_2026-11-12.md.

    python3 -I results/2026-11-12-how-many-games/tools/subsample.py > outputs/subsample.txt       # repo root
"""
import collections
import csv
import itertools
import json
import math
import random
from pathlib import Path

R = Path(__file__).resolve().parents[2]
NAMES = {"sol": "Sol", "opus": "Opus", "luna": "Luna", "sonnet": "Sonnet", "haiku": "Haiku", "glm5": "GLM", "jev": "Jev"}
G = []
for r in csv.DictReader(open(R / "2026-11-04-duel-diagnosis" / "per_game.csv")):
    G.append({"map": int(r["map"]), "p1": r["p1"], "p2": r["p2"], "result": r["result"]})
for line in open(R / "2026-11-12-duels-unseen" / "outputs" / "diag_new.jsonl"):
    r = json.loads(line)
    G.append({"map": r["stage"], "p1": r["p1"], "p2": r["p2"], "result": r["result"]})
PLAYERS = sorted({g["p1"] for g in G} | {g["p2"] for g in G})
PAIRS = list(itertools.combinations(PLAYERS, 2))
MAPS = sorted({g["map"] for g in G})
BY_MAP = collections.defaultdict(list)
for g in G:
    BY_MAP[g["map"]].append(g)


def wins(gs):
    w = collections.Counter()
    for g in gs:
        if g["result"] == "p1":
            w[(g["p1"], g["p2"])] += 1
        elif g["result"] == "p2":
            w[(g["p2"], g["p1"])] += 1
    return w


def bt(gs, iters=150):
    w, n = collections.Counter(), collections.Counter()
    for g in gs:
        s = 1.0 if g["result"] == "p1" else 0.0 if g["result"] == "p2" else 0.5
        w[g["p1"]] += s
        w[g["p2"]] += 1 - s
        n[frozenset((g["p1"], g["p2"]))] += 1
    p = {m: 1.0 for m in PLAYERS}
    for _ in range(iters):
        new = {}
        for m in PLAYERS:
            den = sum(n[frozenset((m, o))] / (p[m] + p[o]) for o in PLAYERS if o != m and n[frozenset((m, o))])
            new[m] = (w[m] + 0.1) / den if den else p[m]
        mean = math.exp(sum(math.log(v) for v in new.values()) / len(new))
        p = {m: v / mean for m, v in new.items()}
    return sorted(PLAYERS, key=lambda m: -p[m])


FULL_W = wins(G)
AHEAD = {}
for a, b in PAIRS:
    AHEAD[(a, b)] = a if FULL_W[(a, b)] > FULL_W[(b, a)] else b
FULL_ORDER = bt(G, 400)


def cycle(w):
    beats = lambda a, b: w[(a, b)] > w[(b, a)]
    for a, b, c in itertools.combinations(PLAYERS, 3):
        if (beats(a, b) and beats(b, c) and beats(c, a)) or (beats(a, c) and beats(c, b) and beats(b, a)):
            return True
    return False


print(f"{len(G)} duels, {len(PLAYERS)} players, {len(PAIRS)} pairings, {len(MAPS)} maps. Order on all duels: "
      + ", ".join(NAMES[m] for m in FULL_ORDER) + f". Cycles on all duels: {cycle(FULL_W)}.")
print("Full-data record of the close pairings: " + "; ".join(
    f"{NAMES[a]}-{NAMES[b]} {FULL_W[(a, b)]}-{FULL_W[(b, a)]}" for a, b in (("opus", "sol"), ("luna", "sonnet"), ("haiku", "luna"), ("haiku", "sonnet"))))
NS, DRAWS = (1, 2, 3, 5, 8, 12, 20, 35), 2000
SHOW = [("opus", "sol"), ("luna", "sonnet"), ("haiku", "luna"), ("haiku", "sonnet")]
res = {}
for n in NS:
    rng = random.Random(1)
    c = collections.Counter()
    per = {pr: collections.Counter() for pr in PAIRS}
    for _ in range(DRAWS):
        gs = [g for m in rng.sample(MAPS, n) for g in BY_MAP[m]]
        w = wins(gs)
        for pr in PAIRS:
            a, b = pr
            lead = AHEAD[pr]
            other = b if lead == a else a
            x, y = w[(lead, other)], w[(other, lead)]
            per[pr]["ahead" if x > y else "level" if x == y else "behind"] += 1
        c["no cycle"] += not cycle(w)
        order = bt(gs)
        c["order"] += order == FULL_ORDER
        c["top two"] += order[:2] == FULL_ORDER[:2]
        c["bottom two"] += order[-2:] == FULL_ORDER[-2:]
        c["all pairings"] += all(w[(AHEAD[pr], (set(pr) - {AHEAD[pr]}).pop())] > w[((set(pr) - {AHEAD[pr]}).pop(), AHEAD[pr])] for pr in PAIRS)
    res[n] = (c, per)

pc = lambda x: f"{100 * x / DRAWS:5.1f}%"
print(f"\nShare of {DRAWS} draws of n maps (2n duels a pairing) in which ...")
print("  n maps  duels a pairing   no cycle   order as on all duels   top two Sol, Opus   bottom two GLM, Jev   every pairing's winner right")
for n in NS:
    c = res[n][0]
    print(f"  {n:5d}  {2 * n:10d}        {pc(c['no cycle'])}      {pc(c['order'])}                {pc(c['top two'])}             {pc(c['bottom two'])}               {pc(c['all pairings'])}")
print("\nThe player ahead over all 70 duels is ahead / level / behind in the draw:")
print("  n maps   " + "   ".join(f"{NAMES[AHEAD[pr]]} over {NAMES[(set(pr) - {AHEAD[pr]}).pop()]:7s}        " for pr in SHOW) + "   other 17 pairings: worst, median (ahead)")
others = [pr for pr in PAIRS if pr not in SHOW]
for n in NS:
    per = res[n][1]
    cells = ["/".join(f"{100 * per[pr][k] / DRAWS:.0f}" for k in ("ahead", "level", "behind")) for pr in SHOW]
    rest = sorted(per[pr]["ahead"] / DRAWS for pr in others)
    print(f"  {n:5d}    " + "   ".join(f"{x:28s}" for x in cells) + f"   {100 * rest[0]:.0f}%, {100 * rest[len(rest) // 2]:.0f}%")
print("\nSmallest n (of those tried) at which the full-data winner is ahead in at least 95% of draws:")
for pr in sorted(PAIRS, key=lambda pr: -abs(FULL_W[pr] - FULL_W[pr[::-1]])):
    lead = AHEAD[pr]
    other = (set(pr) - {lead}).pop()
    need = next((n for n in NS if res[n][1][pr]["ahead"] / DRAWS >= 0.95), None)
    print(f"  {NAMES[lead]:7s} over {NAMES[other]:7s} ({FULL_W[(lead, other)]}-{FULL_W[(other, lead)]} over 70 duels): {need if need else 'not reached before all 35'} maps")
