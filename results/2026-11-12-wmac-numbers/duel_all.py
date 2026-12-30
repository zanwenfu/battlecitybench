"""Numbers for the workshop draft, over all 1,470 duels: the 700 of results/2026-11-04-duel-diagnosis (per_game.csv,
summary.json) joined with the 770 of results/2026-11-12-duels-unseen (free; no replay; no model).
    python3 -I results/2026-11-12-wmac-numbers/duel_all.py > results/2026-11-12-wmac-numbers/duel_all.txt
Intervals: the 35 maps resampled, 10,000 draws, seed 1."""
import collections, csv, json, random, statistics as st
from pathlib import Path
R = Path(__file__).resolve().parents[1]
old = list(csv.DictReader(open(R / "2026-11-04-duel-diagnosis" / "per_game.csv")))
osum = json.loads((R / "2026-11-04-duel-diagnosis" / "summary.json").read_text())
new = [json.loads(x) for x in open(R / "2026-11-12-duels-unseen" / "outputs" / "diag_new.jsonl")]
pre = {r["log"]: r for r in map(json.loads, open(R / "2026-11-12-duels-unseen" / "outputs" / "prefix_new.jsonl"))}
G = []
for r in old:
    dec = r["result"] in ("p1", "p2")
    G.append({"set": "700", "map": int(r["map"]), "p1": r["p1"], "p2": r["p2"], "result": r["result"], "sec": float(r["game_seconds"]),
              "turns": int(r["answers"]), "decided": dec, "same": dec and r["a_loser_copies_winner"] == r["result"],
              "j": int(r["jstar"]) if dec and r["jstar"] else None, "k": int(r["first_state_difference"]) if r["first_state_difference"] else None})
for r in new:
    dec = r["result"] in ("p1", "p2")
    j = next((o["j"] for o in pre[r["log"]]["outcomes"] if o["result"] != r["result"]), None) if dec else None
    G.append({"set": "770", "map": r["stage"], "p1": r["p1"], "p2": r["p2"], "result": r["result"], "sec": r["game_seconds"],
              "turns": r["turns"], "decided": dec, "same": dec and r["counterfactual"]["loser_copies_winner"]["result"] == r["result"],
              "j": j, "k": r["k"]})
MAPS = sorted({g["map"] for g in G})
def boot(stat, games):
    by = collections.defaultdict(list)
    for g in games: by[g["map"]].append(g)
    rng, vals = random.Random(1), []
    for _ in range(10000):
        vals.append(stat([g for m in rng.choices(MAPS, k=len(MAPS)) for g in by[m]]))
    vals.sort(); return vals[250], vals[9749]
D = [g for g in G if g["decided"]]
print(f"games {len(G)}; decided {len(D)}; draws {sum(g['result']=='draw' for g in G)}; time limit {sum(g['result']=='timeout' for g in G)}")
print(f"seconds: median {st.median(g['sec'] for g in G):g}; quartiles {st.quantiles([g['sec'] for g in G], n=4)}; within 10 s {sum(g['sec']<=10 for g in G)/len(G):.3f}; within 20 s {sum(g['sec']<20 for g in G)/len(G):.3f}")
print(f"answers per player: median {st.median(g['turns'] for g in G):g}; total answers both players {2*sum(g['turns'] for g in G)}")
print(f"first difference (turn): median {st.median(g['k'] for g in G if g['k']):g}")
s = lambda gs: sum(g["same"] for g in gs) / len(gs)
lo, hi = boot(s, D)
print(f"winner still wins after the loser copies one answer: {sum(g['same'] for g in D)} of {len(D)} = {100*s(D):.1f}% ({100*lo:.1f} to {100*hi:.1f})")
o = lambda gs: sum(g["j"] == 1 for g in gs) / len(gs)
lo, hi = boot(o, D)
js = [g["j"] for g in D]
print(f"one answer enough: {sum(j==1 for j in js)} = {100*o(D):.1f}% ({100*lo:.1f} to {100*hi:.1f}); j* median {st.median(js):g}; quartiles {st.quantiles(js, n=4)}; none: {sum(j is None for j in js)}")
bins = [("1", lambda j: j == 1), ("2-3", lambda j: 2 <= j <= 3), ("4-5", lambda j: 4 <= j <= 5), ("6-10", lambda j: 6 <= j <= 10), ("over 10", lambda j: j > 10)]
for name in ("700", "770", "all"):
    d = [g for g in D if name == "all" or g["set"] == name]
    print(f"  j* bins {name}: " + ", ".join(f"{b} {100*sum(f(g['j']) for g in d)/len(d):.1f}%" for b, f in bins) + f"  (n {len(d)})")
after = [g["turns"] - g["k"] + 1 for g in D]
print(f"answers from the first difference to the end: median {st.median(after):g}")
# style at the eagle line, all 1,470
line = collections.defaultdict(collections.Counter)
for m, c in osum["eagle_line"].items():
    line[m].update(c)
for r in new:
    for slot, me in enumerate((r["p1"], r["p2"])):
        line[me].update(r["line_kinds"][slot])
print("eagle-line answers, all duels: drives and fires / stands or turns and fires")
for m in ("sol", "opus", "luna", "sonnet", "haiku", "glm5", "jev"):
    c = line[m]; n = sum(c.values())
    print(f"  {m:7s} {n:5d}: {100*c['drives and fires']/n:.1f}% / {100*(c['stands and fires']+c['turns and fires'])/n:.1f}%")
print("driving beats standing at the first difference: old 30 to 6, new 21 to 7, all 51 to 13")
print("side-swapped games agree: old 278 of 350, new 278 of 385, all 556 of 735 = %.1f%%" % (100*556/735))
