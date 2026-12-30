"""Two duel prompts side by side on the same games, from duel_endings.py rows: games decided, how they ended, length,
each model's record in the cross games, head to head, and self-play (P1 against P2 wins: a fairness check)."""
import json, sys
from collections import Counter, defaultdict

def report(name, rows):
    cross = [r for r in rows if r["label"] == "cross"]
    self_ = [r for r in rows if r["label"] == "self"]
    decided = [r for r in cross if r["result"] in ("p1", "p2")]
    secs = sorted(r["secs"] for r in cross)
    print(f"== {name}: {len(cross)} cross games, {len(decided)} decided; median {secs[len(secs) // 2]:.0f} s, "
          f"{sum(s >= 179 for s in secs)} ran to the time limit")
    print("   how:", dict(Counter("own goal" if r["how"].startswith("OWN") else "eagle" if "eagle" in r["how"] else r["how"]
                                  for r in cross)))
    rec = defaultdict(Counter)
    h2h = defaultdict(Counter)
    for r in cross:
        for me, them, slot in ((r["p1"], r["p2"], "p1"), (r["p2"], r["p1"], "p2")):
            out = "won" if r["result"] == slot else "lost" if r["result"] in ("p1", "p2") else "undecided"
            rec[me][out] += 1
            h2h[tuple(sorted((me, them)))][me if out == "won" else "-"] += out == "won"
    for m in sorted(rec):
        c = rec[m]
        print(f"   {m:5}: won {c['won']:2}, lost {c['lost']:2}, undecided {c['undecided']:2} of {sum(c.values())}")
    for pair, c in sorted(h2h.items()):
        a, b = pair
        print(f"   {a} against {b}: {c[a]}-{c[b]}")
    for m in sorted({r["p1"] for r in self_}):
        g = [r for r in self_ if r["p1"] == m]
        print(f"   {m} against itself: P1 won {sum(r['result'] == 'p1' for r in g)}, P2 won "
              f"{sum(r['result'] == 'p2' for r in g)}, undecided {sum(r['result'] not in ('p1', 'p2') for r in g)} of {len(g)}")
    own = [r for r in rows if r["how"].startswith("OWN")]
    print(f"   own goals: {len(own)}")

# Arguments: NAME=FILE ... (duel_endings.py rows); Jev against itself is left out where a set lacks it.
sets = [(a.split("=", 1)[0], json.load(open(a.split("=", 1)[1]))) for a in sys.argv[1:]]
for name, rows in sets:
    report(name, rows)
    sides = Counter(r["result"] for r in rows if r["label"] == "cross")
    print(f"   sides (cross games): P1 won {sides['p1']}, P2 won {sides['p2']}")
