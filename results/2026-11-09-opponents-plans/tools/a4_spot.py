"""Spot-check: random plans, matched and unmatched, for each rule. Usage: python a4_spot.py <plans.jsonl> <seed>"""
import json, random, re, sys
sys.argv_ = sys.argv
exec(open(__file__.replace("a4_spot.py", "a4_rx.py")).read())
R = [json.loads(l) for l in open(sys.argv[1])]
rng = random.Random(int(sys.argv[2]))
M = ["Opus", "Sol", "Sonnet", "Haiku", "Luna", "GLM"]
for kind, sets in (("bullets", ("ammo",)), ("still", ("still", "still2"))):
    xs = [r for r in R if r["set"] in sets and r["model"] in M and r["plan"]]
    hits = [r for r in xs if hit(kind, r["plan"])]; miss = [r for r in xs if not hit(kind, r["plan"])]
    print(f"##### {kind}: random 5 matched, 5 unmatched")
    for tag, pool in (("HIT", hits), ("MISS", miss)):
        for r in rng.sample(pool, 5):
            print(f"[{tag}] {r['model']} map{r['map']} t{r['turn']}: {r['plan']}")
