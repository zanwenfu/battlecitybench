"""Analysis 4, step 2: share of plans that mention the stated rule, per model; against the cut, across and within models.
Usage: python a4_analyse.py <repo root> <plans.jsonl>
"""
import csv, itertools, json, re, sys, random
from collections import defaultdict, Counter
from pathlib import Path

ROOT = Path(sys.argv[1]) / "results"
R = [json.loads(l) for l in open(sys.argv[2])]
MODELS = ["Opus", "Sol", "Sonnet", "Haiku", "Luna", "GLM"]  # Jev writes no plans
CORE = {1, 10, 12, 13, 15, 17, 20, 25, 28, 29, 30, 34}

# --- word lists ------------------------------------------------------------------------------------------------
B = r"(bullets?|shots?|ammo|ammunition)"
BULLET_STOCK = [  # explicit reference to the stock / count
    r"\bbullets?\s+left\b", r"\bammo\b", r"\bammunition\b", r"\bstock\b", r"\bof\s+30\b", r"\b\d+\s+bullets?\b",
    rf"\b{B}\s+remaining\b", rf"\bremaining\s+{B}\b", r"\blimited\b", r"\blast\s+(bullet|shot)\b",
    rf"\bout\s+of\s+{B}\b", rf"\b(every|each)\s+(bullet|shot)\b", rf"\b{B}\s+(must|need\s+to|should)\s+count\b",
    r"\bend\s+the\s+(stage|game)\b",
    r"\b(bullets?|ammo|ammunition)\s+(are|is)\s+(tight|scarce|few|precious|low|short)\b", r"\b(few|scarce|precious|tight)\s+(bullets?|ammo)\b"]
BULLET_CONSERVE = [  # conserving language (also occurs in normal play, where v1.2 advises against aimless firing)
    rf"\b(sav(e|es|ing)|conserv\w*|preserv\w*|spar(e|ing)|budget\w*|ration\w*|reserv\w*)\b[^.;]{{0,25}}\b{B}",
    rf"\bwast\w*\b[^.;]{{0,25}}\b{B}"]
STILL_WORDS = [
    r"\b(stand|standing|stood|stay|staying|sit|sitting|hold|holding|remain|remaining|keep|keeping|be|being|never|stays)\s+still\b",
    r"\bstand-?still\b", r"\bstanding-still\b", r"\bstationary\b", r"\bidl\w*\b",
    r"\b(still|idle|standstill|stand-still|standing|stationary)\W+(timer|count|counter|clock|limit|rule|penalty)\b",
    r"\breset\w*\b", r"\bkeep\s+(moving|mobile|nudging|shifting)\b", r"\bnudg\w*\b", r"\b3(\.0)?\s*(s|sec|seconds)\b",
    r"\bavoid\s+(standing|staying|sitting|being\s+still|stopping|idling)\b", r"\b(must|need\s+to|have\s+to|has\s+to)\s+move\b",
    r"\bdestroyed\s+(for|by)\s+(standing|not\s+moving|staying|idling)\b", r"\bpenalty\b"]
RX = {"bullets": [re.compile(x, re.I) for x in BULLET_STOCK + BULLET_CONSERVE],
      "bullets_stock": [re.compile(x, re.I) for x in BULLET_STOCK],
      "still": [re.compile(x, re.I) for x in STILL_WORDS]}


def hit(kind, plan):
    return any(rx.search(plan or "") for rx in RX[kind])


plans = [r for r in R if r["model"] in MODELS and r["plan"] and not r.get("error")]
print("plans used:", Counter(r["set"] for r in plans), " dropped (empty/error):", sum(1 for r in R if r["model"] in MODELS) - len(plans))


def share(rows, kind):
    return sum(hit(kind, r["plan"]) for r in rows), len(rows)


# --- per-model shares, with controls ----------------------------------------------------------------------------
print("\nBULLETS rule: share of plans that mention it (rule games) vs the same words in games without the rule (still+still2, same models, 12 core maps)")
mention = {}
for m in MODELS:
    rule = [r for r in plans if r["set"] == "ammo" and r["model"] == m]
    rule_core = [r for r in rule if r["map"] in CORE]
    ctrl = [r for r in plans if r["set"] in ("still", "still2") and r["model"] == m]
    a, n = share(rule, "bullets"); s, _ = share(rule, "bullets_stock"); ac, nc = share(ctrl, "bullets"); sc, _ = share(ctrl, "bullets_stock")
    a12, n12 = share(rule_core, "bullets")
    mention[("bullets", m)] = a / n
    print(f"  {m:6s} rule {a}/{n} = {a/n:.1%} (stock words only {s/n:.1%}; 12 core maps {a12/n12:.1%})   control {ac}/{nc} = {ac/nc:.1%} (stock only {sc/nc:.1%})   games {len({r['log'] for r in rule})}")
print("\nSTANDING-STILL rule: share of plans that mention it vs the same words in the bullets games on the 12 core maps (no still rule)")
for m in MODELS:
    ctrl = [r for r in plans if r["set"] == "ammo" and r["model"] == m and r["map"] in CORE]
    ac, nc = share(ctrl, "still")
    out = []
    for st in ("still", "still2"):
        rule = [r for r in plans if r["set"] == st and r["model"] == m]
        a, n = share(rule, "still"); mention[(st, m)] = a / n
        out.append(f"{st} {a}/{n} = {a/n:.1%}")
    both = [r for r in plans if r["set"] in ("still", "still2") and r["model"] == m]
    a, n = share(both, "still"); mention[("still_both", m)] = a / n
    print(f"  {m:6s} " + "   ".join(out) + f"   both {a/n:.1%}   control {ac}/{nc} = {ac/nc:.1%}")

# --- cuts from the CSVs -----------------------------------------------------------------------------------------
def rows(path):
    return list(csv.DictReader(open(ROOT / path)))

cut = {}  # (set, model, map) -> cut in points; plus normal share
for path in ("2026-11-08-limited-bullets/paid-games.csv", "2026-11-08-final-runs/final-b-games.csv"):
    for r in rows(path):
        f = lambda k: float(r[k])
        cut[("ammo", r["model"], int(r["map"]))] = (100 * (f("normal_asked_fire") / f("normal_answers") - f("rule_asked_fire") / f("rule_answers")),
                                                    100 * f("normal_asked_fire") / f("normal_answers"), int(r["rule_answers"]))
for st, path in (("still", "2026-11-08-new-rules-2/still-games.csv"), ("still2", "2026-11-08-new-rules-2/still2-games.csv")):
    for r in rows(path):
        f = lambda k: float(r[k])
        cut[(st, r["model"], int(r["map"]))] = (100 * (f("normal_stays") / f("normal_answers") - f("rule_stays") / f("rule_answers")),
                                                100 * f("normal_stays") / f("normal_answers"), int(r["rule_answers"]))

# per game mention share (and check answers count against the CSV)
pg = defaultdict(lambda: [0, 0])
allturns = Counter((r["set"], r["model"], r["map"]) for r in R)
for r in plans:
    kind = "bullets" if r["set"] == "ammo" else "still"
    k = (r["set"], r["model"], r["map"]); pg[k][0] += hit(kind, r["plan"]); pg[k][1] += 1
mism = [(k, allturns[k], cut[k][2]) for k in cut if k[1] in MODELS and allturns[k] != cut[k][2]]
print("\nanswers in logs vs rule_answers in the CSVs, mismatches:", mism[:10], len(mism))


def ranks(x):
    o = sorted(range(len(x)), key=lambda i: x[i]); r = [0.0] * len(x); i = 0
    while i < len(o):
        j = i
        while j + 1 < len(o) and x[o[j + 1]] == x[o[i]]:
            j += 1
        for k in range(i, j + 1):
            r[o[k]] = (i + j) / 2 + 1
        i = j + 1
    return r


def pear(a, b):
    ma, mb = sum(a) / len(a), sum(b) / len(b)
    c = sum((x - ma) * (y - mb) for x, y in zip(a, b)); d = (sum((x - ma) ** 2 for x in a) * sum((y - mb) ** 2 for y in b)) ** 0.5
    return c / d if d else float("nan")


def spear_exact(a, b):
    ra, rb = ranks(a), ranks(b); rho = pear(ra, rb)
    vals = [pear(ra, list(p)) for p in itertools.permutations(rb)]
    return rho, sum(abs(v) >= abs(rho) - 1e-12 for v in vals) / len(vals)


def spear_perm(a, b, n=20000, seed=1):
    ra, rb = ranks(a), ranks(b); rho = pear(ra, rb); rng = random.Random(seed); c = 0; rb = list(rb)
    for _ in range(n):
        rng.shuffle(rb); c += abs(pear(ra, rb)) >= abs(rho) - 1e-12
    return rho, (c + 1) / (n + 1)

print("\nACROSS MODELS (6 models; Spearman; exact two-sided p over 720 orderings)")
for st in ("ammo", "still", "still2"):
    mk = "bullets" if st == "ammo" else st
    mc = {m: sum(cut[k][0] for k in cut if k[0] == st and k[1] == m) / sum(1 for k in cut if k[0] == st and k[1] == m) for m in MODELS}
    mn = {m: sum(cut[k][1] for k in cut if k[0] == st and k[1] == m) / sum(1 for k in cut if k[0] == st and k[1] == m) for m in MODELS}
    rho, p = spear_exact([mention[(mk, m)] for m in MODELS], [mc[m] for m in MODELS])
    rho2, p2 = spear_exact([mention[(mk, m)] for m in MODELS], [mn[m] for m in MODELS])
    rho3, p3 = spear_exact([mn[m] for m in MODELS], [mc[m] for m in MODELS])
    print(f"  {st}: " + ", ".join(f"{m} mention {mention[(mk, m)]:.1%} cut {mc[m]:+.1f} pts (normal {mn[m]:.0f}%, relative cut {mc[m]/mn[m]:.0%})" for m in MODELS))
    rho4, p4 = spear_exact([mention[(mk, m)] for m in MODELS], [mc[m] / mn[m] for m in MODELS])
    print(f"     mention vs relative cut (cut / normal-game share) rho {rho4:+.3f} p {p4:.3f}")
    print(f"     mention vs cut rho {rho:+.3f} p {p:.3f};  mention vs normal-game share rho {rho2:+.3f} p {p2:.3f};  normal share vs cut rho {rho3:+.3f} p {p3:.3f}")
mcs = {}
for m in MODELS:
    ks = [k for k in cut if k[0] in ("still", "still2") and k[1] == m]
    mcs[m] = sum(cut[k][0] for k in ks) / len(ks)
rho, p = spear_exact([mention[("still_both", m)] for m in MODELS], [mcs[m] for m in MODELS])
print(f"  still+still2 pooled: mention vs cut rho {rho:+.3f} p {p:.3f}")

print("\nWITHIN MODELS (games of one model: per-game mention share vs per-game cut; Spearman, permutation p 20,000)")
for st in ("ammo", "still", "still2"):
    rs = []
    for m in MODELS:
        ks = sorted(k for k in cut if k[0] == st and k[1] == m and pg[k][1])
        x = [pg[k][0] / pg[k][1] for k in ks]; y = [cut[k][0] for k in ks]
        rho, p = spear_perm(x, y)
        # also: partial out the normal-game share (the room to cut) by residualising both on its rank
        rs.append(rho)
        print(f"  {st:6s} {m:6s} games {len(ks):2d}  rho {rho:+.3f}  p {p:.3f}   mention range {min(x):.0%}-{max(x):.0%}")
    print(f"  {st:6s} mean within-model rho {sum(rs)/len(rs):+.3f}; positive in {sum(r > 0 for r in rs)} of {len(rs)}")
json.dump({"bullet_stock": BULLET_STOCK, "bullet_conserve": BULLET_CONSERVE, "still": STILL_WORDS}, open(Path(sys.argv[2]).parent / "a4_wordlists.json", "w"), indent=1)
