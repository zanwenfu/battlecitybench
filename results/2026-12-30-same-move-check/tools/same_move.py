"""How often does Haiku give the same answer at the 385 re-asked moments when its teammate's messages change?

Free: reads the saved answers of results/2026-11-16-talk-probes only. Compares version A (messages as played) with the
game's own answer to the same text (the noise of asking twice), and both of these answers with C (the teammate's messages from another match), B (own
messages only) and D (no channel). Intervals: 10,000 resamples of the 35 maps, seed 1.

    python3 -I results/2026-12-30-same-move-check/tools/same_move.py      # from the repo root
"""
import collections
import glob
import json
import random
import re

SRC = "results/2026-11-16-talk-probes/outputs/"
V = collections.defaultdict(dict)
for f in glob.glob(SRC + "answers_*.jsonl"):
    for line in open(f):
        a = json.loads(line)
        V[a["version"]][a["id"]] = a["move"]
OWN = {json.loads(x)["id"]: json.loads(x)["logged"]["move"] for x in open(SRC + "moments.jsonl")}
ids = sorted(V["A"])
assert len(ids) == 385 and all(sorted(V[k]) == ids for k in "ABCD")
by = collections.defaultdict(list)
for i in ids:
    by[int(re.match(r"m(\d+)-", i).group(1))].append(i)
assert len(by) == 35


def interval(f):
    maps, rng = sorted(by), random.Random(1)
    xs = sorted(f([i for _ in maps for i in by[rng.choice(maps)]]) for _ in range(10000))
    return f"({xs[249]:+.1f} to {xs[9749]:+.1f})"


for name, key in (("same move", lambda m: m), ("same choice to stand still or not", lambda m: m == "stop")):
    def same(x, y):
        return lambda s: 100 * sum(key(x[i]) == key(y[i]) for i in s) / len(s)
    again = same(V["A"], OWN)
    print(f"{name}: the same text asked twice (A and the game's own answer) {again(ids):.1f}%")
    for k in "BCD":
        a, o = same(V["A"], V[k]), same(OWN, V[k])
        both = lambda s, a=a, o=o: (a(s) + o(s)) / 2
        for label, f in (("against A", a), ("against the game's answer", o), ("against both, averaged", both)):
            d = lambda s, f=f: f(s) - again(s)
            print(f"  {k} {label}: {f(ids):.1f}%, minus the same text twice {d(ids):+.1f} points {interval(d)}")
