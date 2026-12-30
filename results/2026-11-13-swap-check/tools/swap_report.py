"""The report of swap_check.py (free; reads its rows). Plan: research_notes/swap_check_plan_2026-11-13.md.

    python3 -I results/2026-11-13-swap-check/tools/swap_report.py outputs/swap_check.jsonl > outputs/swap_report.txt
"""
import json
import random
import sys
from collections import Counter


def boot(rows, fn, n=10000):
    maps = sorted({r["stage"] for r in rows})
    by = {m: [r for r in rows if r["stage"] == m] for m in maps}
    rnd = random.Random(1)
    xs = sorted(fn([x for _ in maps for x in by[maps[rnd.randrange(len(maps))]]]) for _ in range(n))
    return xs[int(0.025 * n)], xs[int(0.975 * n) - 1]


def kind(result, original):
    return "winner still wins" if result == original else "loser wins" if result in ("p1", "p2") else result


def main(path):
    rows = [json.loads(l) for l in open(path)]
    print(f"{len(rows)} scripted duels. Checks: replay problems in {sum(bool(r['replay_problems']) for r in rows)}; the closed loop with no "
          f"swap gives the logged game exactly in {sum(r['closed_reproduces'] for r in rows)} of {len(rows)}.")
    dec = [r for r in rows if r["closed"]]
    same = sum(v["same_as_open_through_k"] for r in dec for v in r["closed"].values())
    print(f"Decided with a first difference: {len(dec)}. The closed loop plays the same actions as the open loop through the swapped "
          f"answer in {same} of {2 * len(dec)} replays.\n")
    S = {}
    groups = [("all", dec)] + [(f"noise {int(100 * n)}%", [r for r in dec if r["noise"] == n]) for n in sorted({r["noise"] for r in dec})] + \
             [(lab, [r for r in dec if r["sweep"].endswith(lab)]) for lab in ("mixed", "control-stand", "control-drive")]
    for test, title in (("loser_copies_winner", "A. The loser plays the winner's answer at the first difference"),
                        ("winner_copies_loser", "B. The winner plays the loser's answer at the first difference")):
        print(title)
        for gname, rs in groups:
            if not rs:
                continue
            op = lambda xs: 100 * sum(r["counterfactual"][test]["result"] == r["result"] for r in xs) / len(xs)
            cl = lambda xs: 100 * sum(r["closed"][test]["result"] == r["result"] for r in xs) / len(xs)
            d = lambda xs: op(xs) - cl(xs)
            lo, hi = boot(rs, d)
            co = Counter(kind(r["counterfactual"][test]["result"], r["result"]) for r in rs)
            cc = Counter(kind(r["closed"][test]["result"], r["result"]) for r in rs)
            print(f"  {gname:14s} ({len(rs):3d}): original winner still wins: open loop {op(rs):5.1f}%, closed loop {cl(rs):5.1f}%; "
                  f"open minus closed {d(rs):+5.1f} points ({lo:+.1f} to {hi:+.1f})")
            if gname == "all":
                print("     open:   " + ", ".join(f"{k} {v}" for k, v in co.most_common()))
                print("     closed: " + ", ".join(f"{k} {v}" for k, v in cc.most_common()))
                both = Counter((kind(r["counterfactual"][test]["result"], r["result"]) == "winner still wins",
                                kind(r["closed"][test]["result"], r["result"]) == "winner still wins") for r in rs)
                print(f"     agree on 'still wins': {both[(True, True)] + both[(False, False)]} of {len(rs)}; open yes / closed no {both[(True, False)]}; "
                      f"open no / closed yes {both[(False, True)]}")
                S[test] = (op(rs), cl(rs), d(rs), lo, hi)
        print()
    a, b = S["loser_copies_winner"], S["winner_copies_loser"]
    print("For scale, the model duels (open loop, all 1,470): the winner still wins 80.6% after the loser plays its answer.\n")
    print(f"S1. In A the open loop says 'still wins' at least 10 points more often than the closed loop: {a[2]:+.1f} ({a[3]:+.1f} to {a[4]:+.1f}). "
          f"{'RIGHT' if a[2] >= 10 else 'WRONG'}")
    print(f"S2. In B the open loop says 'still wins' less often than the closed loop: {b[2]:+.1f} ({b[3]:+.1f} to {b[4]:+.1f}). "
          f"{'RIGHT' if b[2] < 0 else 'WRONG'}")


if __name__ == "__main__":
    main(sys.argv[1])
