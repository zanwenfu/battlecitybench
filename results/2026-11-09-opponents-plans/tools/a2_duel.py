"""Analysis 2: duel round robin pairwise matrix and transitivity, recomputed from the logs' summaries.
Same game set as make_versus_tables.py Table V1 (its sweep labels, finished games only, different players).
Streams tar members; keeps only each needed log's last record. Usage: python a2_duel.py <repo root>
"""
import collections, itertools, json, sys, tarfile
from math import comb
from pathlib import Path

ROOT = Path(sys.argv[1]) / "results"
LABELS = ["v4m-hl", "v4m-lj", "v4m-hj", "d35-hl", "d35-lj", "d35-hj", "top-oh-t", "top-ol-t", "top-oj-t",
          "top-sh-t", "top-sl-t", "top-sj-t", "top-os-t", "top-oh", "top-ol", "top-oj", "top-sh", "top-sl", "top-sj",
          "top-os", "top-sl-r", "jev-r1", "jev-r2", "cut8-r1", "cut8-r2"]
man = {}
for lab in LABELS:
    hits = sorted(ROOT.glob(f"*/sweeps/{lab}.json"))  # duplicates (top-o*-t) are byte-identical; builder takes the last
    assert hits and len({h.read_bytes() for h in hits}) == 1, (lab, hits)
    man[lab] = json.loads(hits[-1].read_text())
need = {g["log"] for lab in LABELS for g in man[lab]["games"]}
print("logs named in manifests:", len(need))
summ, where = {}, collections.defaultdict(list)
for folder in ["2026-11-03-versus", "2026-11-04-duel-35-maps", "2026-11-04-duel-cut8"]:
    for arc in sorted((ROOT / folder / "logs").glob("*.tar.xz")):
        with tarfile.open(arc, "r|xz") as tar:
            for mem in tar:
                name = Path(mem.name).name
                if not mem.isfile() or name.startswith("._") or name not in need:
                    continue
                data = tar.extractfile(mem).read()
                last = data.rstrip().rsplit(b"\n", 1)[-1]
                summ[name] = json.loads(last)
                where[name].append(arc.name)
print("found:", len(summ), "missing:", len(need - set(summ)), "in >1 archive:", sum(len(v) > 1 for v in where.values()))
FIN = {"p1", "p2", "draw", "timeout"}
duel, skipped = [], collections.Counter()
for lab in LABELS:
    for g in man[lab]["games"]:
        s = summ.get(g["log"])
        if s is None:
            skipped["missing"] += 1; continue
        if s.get("type") != "summary" or s.get("api_error") or s["result"] not in FIN:
            skipped["unfinished"] += 1; continue
        p1, p2 = g["p1"]["name"], g["p2"]["name"]
        if p1 == p2:
            continue
        duel.append((g["stage"], p1, p2, s["result"]))
print("games:", len(duel), "skipped:", dict(skipped))
h2h = collections.defaultdict(collections.Counter)
for st, p1, p2, res in duel:
    w = p1 if res == "p1" else p2 if res == "p2" else None
    for me, th in ((p1, p2), (p2, p1)):
        h2h[(me, th)]["won" if w == me else "lost" if w else "und"] += 1
M = ["sol", "opus", "luna", "haiku", "jev"]
print("\nRow vs column: won-lost-undecided; share of decided games won by row")
for a in M:
    print(f"{a:6s} " + "  ".join(f"{h2h[(a,b)]['won']:>2}-{h2h[(a,b)]['lost']:>2}-{h2h[(a,b)]['und']:>2} ({h2h[(a,b)]['won']/(h2h[(a,b)]['won']+h2h[(a,b)]['lost']):.1%})" if a != b else " " * 19 for b in M))
# exact two-sided binomial p on decided games per pair
def binom2(k, n):
    pk = comb(n, k)
    return min(1.0, sum(comb(n, i) for i in range(n + 1) if comb(n, i) <= pk) / 2 ** n)
beats = {}
print("\nPairs (decided games): winner share, exact two-sided binomial p")
for a, b in itertools.combinations(M, 2):
    w, l = h2h[(a, b)]["won"], h2h[(a, b)]["lost"]
    beats[(a, b)] = w > l; beats[(b, a)] = l > w
    print(f"  {a} vs {b}: {w}-{l} of {w+l}, {a} {w/(w+l):.1%}, p {binom2(w, w+l):.2g}")
cyc = [t for t in itertools.permutations(M, 3) if beats[(t[0], t[1])] and beats[(t[1], t[2])] and beats[(t[2], t[0])]]
print("\n3-cycles in pairwise majorities:", cyc or "none")
# per-map consistency: on each map, does the pairwise majority order also hold? count maps with a cycle among decided results
by_map = collections.defaultdict(lambda: collections.defaultdict(collections.Counter))
for st, p1, p2, res in duel:
    w = p1 if res == "p1" else p2 if res == "p2" else None
    if w:
        l = p2 if w == p1 else p1
        by_map[st][(w, l)]["w"] += 1
maps_with_cycle = 0; triads = 0; cyc_triads = 0
for st, d in by_map.items():
    def net(a, b):
        return d[(a, b)]["w"] - d[(b, a)]["w"]
    found = False
    for a, b, c in itertools.combinations(M, 3):
        x, y, z = net(a, b), net(b, c), net(c, a)
        if 0 in (x, y, z):
            continue
        triads += 1
        if (x > 0 and y > 0 and z > 0) or (x < 0 and y < 0 and z < 0):
            cyc_triads += 1; found = True
    maps_with_cycle += found
print(f"per map (2 games a pair, both sides): fully decided triads {triads}, cyclic {cyc_triads}; maps with any cycle {maps_with_cycle} of {len(by_map)}")
json.dump([list(x) for x in duel], open(Path(__file__).parent / "a2_duel_games.json", "w"))
