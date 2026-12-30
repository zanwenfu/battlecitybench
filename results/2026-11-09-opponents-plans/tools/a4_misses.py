"""Look for likely misses: candidate extra terms among UNMATCHED plans, with the same terms' rate in control games.
Usage: python a4_misses.py <plans.jsonl>"""
import json, random, re, sys
exec(open(__file__.replace("a4_misses.py", "a4_rx.py")).read())
R = [json.loads(l) for l in open(sys.argv[1])]
M = ["Opus", "Sol", "Sonnet", "Haiku", "Luna", "GLM"]
CORE = {1, 10, 12, 13, 15, 17, 20, 25, 28, 29, 30, 34}
rng = random.Random(2)
extra = {"bullets": [r"\bhold(ing)?\s+(my\s+)?fire\b", r"\b(don't|do not|not|without)\s+(fir(e|ing)|shoot(ing)?)\b", r"\bonly\s+(fire|shoot)\b", r"\b(fire|shoot)\s+only\b", r"\bsure\s+(hit|shot|kill)s?\b", r"\bguaranteed\b", r"\bbullets?\b"],
         "still": [r"\bshuffl\w*\b", r"\bjiggl\w*\b", r"\bwiggl\w*\b", r"\boscillat\w*\b", r"\balternat\w*\b", r"\bkeep\s+(the\s+|my\s+)?tank\s+moving\b", r"\bstill\b", r"\bmov(e|ing)\b[^.;]{0,30}\b(avoid|so)\b", r"\b(step|shift)\w*\b"]}
for kind, sets, ctrl in (("bullets", ("ammo",), lambda r: r["set"] in ("still", "still2")), ("still", ("still", "still2"), lambda r: r["set"] == "ammo" and r["map"] in CORE)):
    xs = [r for r in R if r["set"] in sets and r["model"] in M and r["plan"] and not hit(kind, r["plan"])]
    cs = [r for r in R if ctrl(r) and r["model"] in M and r["plan"]]
    print(f"##### {kind}: unmatched rule-game plans {len(xs)}")
    for rx in extra[kind]:
        c = re.compile(rx, re.I)
        hx = [r for r in xs if c.search(r["plan"])]; hc = sum(1 for r in cs if c.search(r["plan"]))
        print(f"  {rx}: unmatched rule plans {len(hx)} ({len(hx)/len(xs):.1%}); control {hc}/{len(cs)} ({hc/len(cs):.1%})")
        for r in rng.sample(hx, min(2, len(hx))):
            print(f"      e.g. {r['model']}: {r['plan'][:200]}")
