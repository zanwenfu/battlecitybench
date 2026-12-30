"""The five predictions of research_notes/duel_unseen_plan_2026-11-12.md, from unseen_run.py's output (free).

    python3 -I results/2026-11-12-duels-unseen/tools/unseen_report.py DIAG.jsonl PREFIX.jsonl > outputs/unseen_report.txt

Measures as in results/2026-11-04-duel-diagnosis/tools/analyse.py (endings, the single-answer swap, j*, the answer
kinds, the side-swap agreement). Intervals: the 35 maps resampled, 10,000 draws, seed 1.
"""
import collections
import json
import random
import statistics as st
import sys
from pathlib import Path

TURN = {"up": "down", "down": "up", "left": "right", "right": "left", "stop": "stop"}
NAMES = {"sol": "Sol", "opus": "Opus", "luna": "Luna", "sonnet": "Sonnet", "haiku": "Haiku", "glm5": "GLM", "jev": "Jev"}
ORDER = list(NAMES)
STANDS = ("stands and fires", "turns and fires")
OLD = json.loads((Path(__file__).resolve().parents[2] / "2026-11-04-duel-diagnosis" / "summary.json").read_text())

rows = [json.loads(x) for x in open(sys.argv[1])]
prefix = {r["log"]: r for r in map(json.loads, open(sys.argv[2]))}
decided = [r for r in rows if r["result"] in ("p1", "p2")]
MAPS = sorted({r["stage"] for r in rows})


def own(a, slot):
    if slot == 0:
        return a
    b = dict(a)
    b["move"] = TURN[a["move"]]
    if "face" in a:
        b["face"] = TURN[a["face"]]
    return b


def kind(a):
    if a["move"] == "stop":
        return ("turns" if "face" in a else "stands") + (" and fires" if a["fire"] else ", holds fire")
    return "drives" + (" and fires" if a["fire"] else ", holds fire")


def pair(r):
    a, b = sorted((r["p1"], r["p2"]), key=ORDER.index)
    return f"{NAMES[a]} - {NAMES[b]}"


def eagle_hit(r):
    e = r["eagles"] or {}
    return bool(e.get("p2" if r["result"] == "p1" else "p1"))


def jstar(r):
    p = prefix.get(r["log"])
    return None if p is None else next((o["j"] for o in p["outcomes"] if o["result"] != r["result"]), None)


def same_a(r):
    return r["counterfactual"]["loser_copies_winner"]["result"] == r["result"]


def boot(stat, games):
    """95% interval of stat(games) with the maps resampled."""
    by = collections.defaultdict(list)
    for g in games:
        by[g["stage"]].append(g)
    rng, vals = random.Random(1), []
    for _ in range(10000):
        sample = [g for m in rng.choices(MAPS, k=len(MAPS)) for g in by[m]]
        v = stat(sample)
        if v is not None:
            vals.append(v)
    vals.sort()
    return vals[int(0.025 * len(vals))], vals[int(0.975 * len(vals)) - 1]


def share(pred):
    return lambda gs: (sum(1 for g in gs if pred(g)) / len(gs)) if gs else None


def line_share(model, what=("drives and fires",)):
    def f(gs):
        n = k = 0
        for g in gs:
            for slot, me in enumerate((g["p1"], g["p2"])):
                if me == model:
                    c = g["line_kinds"][slot]
                    n += sum(c.values())
                    k += sum(c.get(w, 0) for w in what)
        return k / n if n else None
    return f


def fmt(x):
    return "n/a" if x is None else f"{100 * x:.1f}%"


def verdict(ok):
    return "HOLDS" if ok else "DOES NOT HOLD"


print(f"The duel diagnosis on {len(rows)} duels it had not seen ({len(decided)} decided; "
      f"{collections.Counter(r['result'] for r in rows)}).")
print(f"Replay check: {sum(1 for r in rows if r['replay_problems'])} games with a problem (must be 0).")
print("Pairs:", ", ".join(f"{k} {v}" for k, v in sorted(collections.Counter(pair(r) for r in rows).items())))
print("\nReference, the 700 duels of 4 Nov: eagle hit 630 of 674 decided (93.5%), median 7.2 s; loser copies one answer, "
      "winner still wins 561 of 674 (83.2%); one answer enough 113 (16.8%); median answers to copy 6; Sol drives while "
      "firing on 53% of eagle-line answers, Opus 13%; driving and firing beat standing or turning and firing 30 to 6; "
      "side-swapped games agree in 278 of 350 map-pairs (79.4%).")

# Q1
s1 = share(eagle_hit)
v1, (lo1, hi1) = s1(decided), boot(s1, decided)
med = st.median(r["game_seconds"] for r in rows)
print(f"\nQ1. Decided games ending with an eagle hit: {sum(map(eagle_hit, decided))} of {len(decided)} = {fmt(v1)} "
      f"({fmt(lo1)} to {fmt(hi1)}); median game {med:g} s; within 10 s {fmt(sum(r['game_seconds'] <= 10 for r in rows) / len(rows))}.")
print(f"    Predicted: at least 85%, median under 12 s. {verdict(v1 >= 0.85 and med < 12)}")

# Q2
nok = [r for r in decided if r["k"] is None]
dk = [r for r in decided if r["k"] is not None]
s2 = share(same_a)
v2, (lo2, hi2) = s2(dk), boot(s2, dk)
js = [jstar(r) for r in dk]
one = share(lambda r: jstar(r) == 1)
v2b, (lo2b, hi2b) = one(dk), boot(one, dk)
medj = st.median(j for j in js if j is not None)
print(f"\nQ2. The loser gives the winner's answer at the first difference: the winner still wins {sum(map(same_a, dk))} of "
      f"{len(dk)} = {fmt(v2)} ({fmt(lo2)} to {fmt(hi2)}). One copied answer is enough in {sum(j == 1 for j in js)} = {fmt(v2b)} "
      f"({fmt(lo2b)} to {fmt(hi2b)}). Answers the loser must copy: median {medj:g}. "
      f"Decided games with no first difference: {len(nok)}; with no j*: {sum(j is None for j in js)}.")
c = collections.Counter(r["counterfactual"]["loser_copies_winner"]["result"] if not same_a(r) else "same" for r in dk)
print(f"    Outcomes of that swap: {dict(c)}. Other swap (winner gives the loser's answer): "
      f"{dict(collections.Counter('same' if r['counterfactual']['winner_copies_loser']['result'] == r['result'] else r['counterfactual']['winner_copies_loser']['result'] for r in dk))}.")
allcopy = collections.Counter(prefix[r["log"]]["outcomes"][-1]["result"] for r in dk)
print(f"    Check, copying every remaining answer: {dict(allcopy)} (never a win for either side if the rules are fair).")
print(f"    Predicted: at least 70%; at most 30%; median at least 3. {verdict(v2 >= 0.70 and v2b <= 0.30 and medj >= 3)}")

# Q3
print("\nQ3. Answers given with the line of fire on the opponent's eagle: share driving while firing; standing or turning and firing.")
for m in ORDER:
    n = sum(sum(g["line_kinds"][s].values()) for g in rows for s, me in enumerate((g["p1"], g["p2"])) if me == m)
    a, b = line_share(m)(rows), line_share(m, STANDS)(rows)
    still = [sum(v for k, v in g["all_kinds"][s].items() if not k.startswith("drives")) for g in rows for s, me in enumerate((g["p1"], g["p2"])) if me == m]
    tot = [sum(g["all_kinds"][s].values()) for g in rows for s, me in enumerate((g["p1"], g["p2"])) if me == m]
    print(f"    {NAMES[m]:7s} {n:5d} answers: drives and fires {fmt(a)}, stands or turns and fires {fmt(b)}; "
          f"all answers in place {fmt(sum(still) / sum(tot) if sum(tot) else None)}")
diff = lambda gs: (None if line_share("sol")(gs) is None or line_share("opus")(gs) is None else line_share("sol")(gs) - line_share("opus")(gs))
v3 = diff(rows)
lo3, hi3 = boot(diff, rows)
print(f"    Sol minus Opus, driving while firing: {100 * v3:+.1f} points ({100 * lo3:+.1f} to {100 * hi3:+.1f}).")
print(f"    Predicted: at least +20 points. {verdict(v3 >= 0.20)}")

# Q4
at = [r for r in dk if r["eagle_line_at_k"]]
tab = collections.Counter()
for r in at:
    w = 0 if r["result"] == "p1" else 1
    tab[(kind(own(r["k_actions"][w], w)), kind(own(r["k_actions"][1 - w], 1 - w)))] += 1
W = sum(v for (a, b), v in tab.items() if a == "drives and fires" and b in STANDS)
L = sum(v for (a, b), v in tab.items() if b == "drives and fires" and a in STANDS)
print(f"\nQ4. Decided games whose first difference came with the eagle line in view: {len(at)}. Driving and firing beat "
      f"standing or turning and firing {W} times; the reverse {L} times.")
for (a, b), v in tab.most_common(8):
    print(f"    winner {a} / loser {b}: {v}")
print("    Predicted: at least twice as often as the reverse; not testable under 12 such games. "
      + ("NOT TESTABLE" if W + L < 12 else verdict(W >= 2 * L)))

# Q5
cells = collections.defaultdict(list)
for r in rows:
    cells[(pair(r), r["stage"])].append(r)
two = {k: v for k, v in cells.items() if len(v) == 2}
win = lambda r: r["p1"] if r["result"] == "p1" else r["p2"] if r["result"] == "p2" else None
agree = lambda keys: (sum(1 for k in keys if win(two[k][0]) is not None and win(two[k][0]) == win(two[k][1])) / len(keys)) if keys else None
v5 = agree(list(two))
rng, vals = random.Random(1), []
bymap = collections.defaultdict(list)
for k in two:
    bymap[k[1]].append(k)
for _ in range(10000):
    v = agree([k for m in rng.choices(MAPS, k=len(MAPS)) for k in bymap[m]])
    if v is not None:
        vals.append(v)
vals.sort()
split = sum(1 for k in two if None not in (win(two[k][0]), win(two[k][1])) and win(two[k][0]) != win(two[k][1]))
if v5 is None:
    print(f"\nQ5. No map-pair has both side-swapped games ({len(cells)} map-pairs). NOT TESTABLE")
else:
    same = sum(1 for k in two if win(two[k][0]) is not None and win(two[k][0]) == win(two[k][1]))
    print(f"\nQ5. Map-pairs with both side-swapped games: {len(two)} (of {len(cells)}). Same winner in "
          f"{same} = {fmt(v5)} ({fmt(vals[int(0.025 * len(vals))])} to {fmt(vals[int(0.975 * len(vals)) - 1])}); split {split}; "
          f"a draw or time limit in at least one {len(two) - split - same}.")
    print(f"    Predicted: at least 70%. {verdict(v5 >= 0.70)}")

# per pair, no prediction
print("\nEach pair (no prediction): games, decided, eagle hit, winner still wins after one copied answer, one answer enough, median answers to copy")
for name in sorted({pair(r) for r in rows}, key=lambda s: [ORDER.index(k) for k in ORDER if NAMES[k] in s.split(" - ")]):
    rs = [r for r in rows if pair(r) == name]
    d = [r for r in rs if r["result"] in ("p1", "p2") and r["k"] is not None]
    j = [jstar(r) for r in d]
    if not d:
        print(f"    {name}: {len(rs)} games, none decided")
        continue
    print(f"    {name:16s} {len(rs):3d} {len(d):3d}  {fmt(share(eagle_hit)(d)):>6s}  {fmt(share(same_a)(d)):>6s}  "
          f"{fmt(sum(x == 1 for x in j) / len(d)):>6s}  {st.median(x for x in j if x is not None):g}")
