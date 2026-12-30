"""Which format orders the players more reliably per model answer: one-on-one duels or the seven-player free-for-all?
(free; reads saved per-game results). Plan: research_notes/format_reliability_plan_2026-11-13.md.

    python3 -I results/2026-11-13-format-reliability/tools/format_reliability.py > outputs/format_reliability.txt
"""
import csv
import itertools
import json
import random
from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
R = ROOT / "results"
PLAYERS = ["sol", "opus", "luna", "sonnet", "haiku", "glm5", "jev"]
NAME = {"sol": "Sol", "opus": "Opus", "luna": "Luna", "sonnet": "Sonnet", "haiku": "Haiku", "glm5": "GLM", "jev": "Jev"}
PAIRS = list(itertools.combinations(PLAYERS, 2))
BUDGETS = (1000, 2000, 4000, 6000)


def load():
    ffa = []
    for r in map(json.loads, open(R / "2026-11-12-heldout/outputs/arena_trace.jsonl")):
        if r["rule"] == "free-for-all":
            ffa.append({"kills": dict(zip(r["names"], r["summary_kills"])), "answers": sum(a["answers"] for a in r["answers"])})
    duels = []
    for r in csv.DictReader(open(R / "2026-11-04-duel-diagnosis/per_game.csv")):
        duels.append({"p1": r["p1"], "p2": r["p2"], "result": r["result"], "answers": 2 * int(r["answers"])})
    for r in map(json.loads, open(R / "2026-11-12-duels-unseen/outputs/diag_new.jsonl")):
        duels.append({"p1": r["p1"], "p2": r["p2"], "result": r["result"], "answers": 2 * r["turns"]})
    return ffa, duels


def order_ffa(gs):
    m = {p: sum(g["kills"][p] for g in gs) / len(gs) for p in PLAYERS}
    return {(a, b): (m[a] > m[b]) - (m[a] < m[b]) for a, b in PAIRS}


def order_duel(gs):
    w = {pr: 0 for pr in PAIRS}
    for g in gs:
        pr = (g["p1"], g["p2"]) if (g["p1"], g["p2"]) in w else (g["p2"], g["p1"])
        if g["result"] == "p1":
            w[pr] += 1 if pr[0] == g["p1"] else -1
        elif g["result"] == "p2":
            w[pr] += 1 if pr[0] == g["p2"] else -1
    return {pr: (v > 0) - (v < 0) for pr, v in w.items()}


def halves(pool, budget, rnd):
    idx = list(range(len(pool)))
    rnd.shuffle(idx)
    sets, cur, tot = [], [], 0
    for i in idx:
        cur.append(pool[i])
        tot += pool[i]["answers"]
        if tot >= budget:
            sets.append(cur)
            cur, tot = [], 0
            if len(sets) == 2:
                return sets
    return None


def main():
    ffa, duels = load()
    print(f"Free-for-all: {len(ffa)} games, {sum(g['answers'] for g in ffa):,} answers ({sum(g['answers'] for g in ffa) / len(ffa):.0f} a game). "
          f"Duels: {len(duels)} games, {sum(g['answers'] for g in duels):,} answers ({sum(g['answers'] for g in duels) / len(duels):.0f} a game).\n")
    print("Split-half agreement: two disjoint random sets of games, each with at least B model answers; the share of the 21 pairs")
    print("of players ordered the same way in both (undecided in either = not agreeing). 2,000 draws each.\n")
    print(f"{'answers B':>10s}   {'free-for-all: agree':>20s} {'decided in both':>16s} {'games a set':>12s}   {'duels: agree':>13s} {'decided in both':>16s} {'games a set':>12s}")
    res = {}
    for B in BUDGETS:
        out = []
        for name, pool, fn in (("ffa", ffa, order_ffa), ("duel", duels, order_duel)):
            rnd = random.Random(1)
            ag, dec, ng, n = 0.0, 0.0, 0.0, 0
            for _ in range(2000):
                s = halves(pool, B, rnd)
                if s is None:
                    continue
                o1, o2 = fn(s[0]), fn(s[1])
                ag += sum(o1[p] != 0 and o1[p] == o2[p] for p in PAIRS) / len(PAIRS)
                dec += sum(o1[p] != 0 and o2[p] != 0 for p in PAIRS) / len(PAIRS)
                ng += (len(s[0]) + len(s[1])) / 2
                n += 1
            out.append((100 * ag / n, 100 * dec / n, ng / n) if n else None)
        res[B] = out
        f, d = out
        print(f"{B:10,d}   {f[0]:19.1f}% {f[1]:15.1f}% {f[2]:12.1f}   {d[0]:12.1f}% {d[1]:15.1f}% {d[2]:12.1f}")
    of, od = order_ffa(ffa), order_duel(duels)
    same = [p for p in PAIRS if of[p] != 0 and of[p] == od[p]]
    print("\nFull-data orders. Free-for-all, kills a game: " + ", ".join(
        f"{NAME[p]} {sum(g['kills'][p] for g in ffa) / len(ffa):.2f}" for p in sorted(PLAYERS, key=lambda p: -sum(g['kills'][p] for g in ffa))))
    print(f"The free-for-all and the duels order the same way {len(same)} of 21 pairs; differently: " + ", ".join(
        f"{NAME[a]}-{NAME[b]} (duels: {NAME[a] if od[(a, b)] > 0 else NAME[b]} ahead)" for a, b in PAIRS if (a, b) not in same))
    h1 = all(res[B][1][0] > res[B][0][0] for B in BUDGETS)
    print(f"\nH1. At every budget the duels' halves agree on more pairs than the free-for-all's: {'RIGHT' if h1 else 'WRONG'}")
    print(f"H2. The free-for-all order agrees with the duels' on at least 17 of 21 pairs: {len(same)}. {'RIGHT' if len(same) >= 17 else 'WRONG'}")


if __name__ == "__main__":
    main()
