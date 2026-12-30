"""Misreading the board: plan claims about enemies checked against the text the model read (free; reads turn tables).
Plan: research_notes/misreads_plan_2026-11-14.md.

Fixed after the first run stopped on its first model (no result read): the number pattern took a sentence's full stop
("col 17.6.") as part of the number. The second run stopped in R3's resampling: a draw could hold no wrong claim for a
model; such a model now sits out that draw (at least three models needed), and the resampling sums per map. The first full print
averaged R3's point estimate over all six models, counting a model with no wrong claim as 0% (outputs/
misreads_first_print.txt); it now averages the models that have both kinds of answer, as the interval does.

    python3 -I results/2026-11-14-misreads/tools/misreads.py TABLEDIR OUTDIR      # repo root; writes OUTDIR/misreads.txt, claims.jsonl
"""
import gzip
import json
import random
import re
import sys
from collections import Counter, defaultdict
from pathlib import Path

MODELS = ["Opus", "Sol", "Sonnet", "Haiku", "Luna", "GLM"]
TYPES = ("basic", "fast", "power", "armor")
LETTER = re.compile(r"\b(enemy|tank|basic|fast|power|armor)(?:\s+tank)?\s+([A-Z])\b", re.I)
FACING = re.compile(r"\b([A-Z])\b(?:\s*\([^)]*\))?,?\s+(?:is\s+|which is\s+|now\s+|still\s+)?(?:faces|facing|heading)\s+(up|down|left|right)\b")
POS = re.compile(r"\b([A-Z])\b(?: is)? at \(?row ([0-9]+(?:\.[0-9]+)?),? col(?:umn)? ([0-9]+(?:\.[0-9]+)?)")


def claims(plan, en):
    out = []
    for word, L in LETTER.findall(plan):
        if not L.isupper() or (L == "I" and "I" not in en):
            continue
        if L not in en:
            out.append(("letter", L, False))
            continue
        out.append(("letter", L, True))
        if word.lower() in TYPES:
            out.append(("type", L, en[L][0] == word.lower()))
    for L, way in FACING.findall(plan):
        if L in en and (L != "I" or re.search(r"\b(?:enemy|tank|basic|fast|power|armor)\s+I\b", plan)):
            out.append(("facing", L, en[L][4] == way))
    for L, r, c in POS.findall(plan):
        if L in en:
            out.append(("position", L, abs(float(r) - en[L][2]) <= 1.5 and abs(float(c) - en[L][3]) <= 1.5))
    return out


def load(tabledir, p):
    games = defaultdict(list)
    head = None
    for line in gzip.open(Path(tabledir) / f"turns_{p}.jsonl.gz", "rt"):
        r = json.loads(line)
        if r["type"] == "game":
            head = (r["map"], r["variation"])
            continue
        games[head].append(r)
    return games


def boot(units, fn, n=10000):
    maps = sorted({u["map"] for u in units})
    by = defaultdict(list)
    for u in units:
        by[u["map"]].append(u)
    rnd = random.Random(1)
    xs = []
    for _ in range(n):
        v = fn([x for _ in maps for x in by[maps[rnd.randrange(len(maps))]]])
        if v is not None:
            xs.append(v)
    xs.sort()
    return xs[int(0.025 * len(xs))], xs[int(0.975 * len(xs)) - 1]


def main(tabledir, outdir):
    out = Path(outdir)
    L = []
    say = L.append
    say("Plan claims about enemies, checked against ENEMIES ON THE FIELD at the start of the same answer. Base games, 105 a model.\n")
    rows, per = [], {}
    with open(out / "claims.jsonl", "w") as fc:
        for p in MODELS:
            G = load(tabledir, p)
            units = []
            for (m, v), turns in G.items():
                for i, r in enumerate(turns):
                    if not r.get("me") or not r.get("plan"):
                        continue
                    cs = claims(r["plan"], r.get("en") or {})
                    died_next = r.get("died") or (i + 1 < len(turns) and turns[i + 1].get("died"))
                    u = {"map": m, "n": len(cs), "wrong": sum(not c[2] for c in cs), "died": bool(died_next),
                         "kinds": Counter((c[0], c[2]) for c in cs)}
                    units.append(u)
                    for c in cs:
                        fc.write(json.dumps({"player": p, "map": m, "variation": v, "turn": r["t"], "kind": c[0], "letter": c[1],
                                             "right": c[2], "plan": r["plan"], "en": r.get("en")}) + "\n")
            per[p] = units
    say(f"{'model':7s} {'answers':>8s} {'claims /1,000 answers':>22s} {'wrong share (95%)':>24s} {'wrong /1,000 answers':>21s}   by kind: wrong of checked")
    for p in MODELS:
        U = per[p]
        share = lambda us: 100 * sum(u["wrong"] for u in us) / max(sum(u["n"] for u in us), 1)
        lo, hi = boot(U, share)
        kinds = Counter()
        for u in U:
            kinds.update(u["kinds"])
        kd = ", ".join(f"{k} {kinds[(k, False)]}/{kinds[(k, False)] + kinds[(k, True)]}" for k in ("letter", "type", "facing", "position"))
        say(f"{p:7s} {len(U):8d} {1000 * sum(u['n'] for u in U) / len(U):22.0f} {share(U):10.1f}% ({lo:4.1f} to {hi:4.1f}) "
            f"{1000 * sum(u['wrong'] for u in U) / len(U):21.1f}   {kd}")
    top = [u for p in ("Opus", "Sol") for u in per[p]]
    four = [u for p in ("Sonnet", "Haiku", "Luna", "GLM") for u in per[p]]
    sh = lambda us: 100 * sum(u["wrong"] for u in us) / max(sum(u["n"] for u in us), 1)
    say(f"\nTop two pooled {sh(top):.1f}% of claims wrong; the four pooled {sh(four):.1f}%; ratio {sh(four) / max(sh(top), 1e-9):.1f}")
    say("\nR3. Tank destroyed in that answer or the next, after an answer with a wrong claim / with checkable claims all right:")
    diffs = []
    for p in MODELS:
        U = per[p]
        w = [u for u in U if u["wrong"] > 0]
        ok = [u for u in U if u["n"] > 0 and u["wrong"] == 0]
        a, b = 100 * sum(u["died"] for u in w) / max(len(w), 1), 100 * sum(u["died"] for u in ok) / max(len(ok), 1)
        if w and ok:
            diffs.append(a - b)
        say(f"  {p:7s} {a:5.1f}% of {len(w):5d}   against {b:5.1f}% of {len(ok):5d}   ({a - b:+.1f})")
    # per map and model: [answers with a wrong claim, of them died, answers with claims all right, of them died]
    agg = defaultdict(lambda: [0, 0, 0, 0])
    for p in MODELS:
        for u in per[p]:
            a_ = agg[(u["map"], p)]
            if u["wrong"] > 0:
                a_[0] += 1
                a_[1] += u["died"]
            elif u["n"] > 0:
                a_[2] += 1
                a_[3] += u["died"]
    mapsall = sorted({m for m, _ in agg})

    def avgdiff_maps(ms):
        ds = []
        for p in MODELS:
            t = [sum(agg[(m, p)][i] for m in ms) for i in range(4)]
            if t[0] and t[2]:
                ds.append(100 * t[1] / t[0] - 100 * t[3] / t[2])
        return sum(ds) / len(ds) if len(ds) >= 3 else None
    rnd = random.Random(1)
    xs = sorted(v for v in (avgdiff_maps([mapsall[rnd.randrange(len(mapsall))] for _ in mapsall]) for _ in range(10000)) if v is not None)
    lo, hi = xs[int(0.025 * len(xs))], xs[int(0.975 * len(xs)) - 1]
    say(f"  averaged over the {len(diffs)} models with both kinds of answer: {sum(diffs) / len(diffs):+.1f} points ({lo:+.1f} to {hi:+.1f})")
    shares = {p: sh(per[p]) for p in MODELS}
    q1 = max(shares, key=shares.get) == "GLM" and set(sorted(shares, key=shares.get)[:2]) == {"Opus", "Sol"}
    say(f"\nQ1. GLM highest share wrong, Opus and Sol the two lowest: order {', '.join(f'{p} {shares[p]:.1f}%' for p in sorted(shares, key=shares.get))}. {'RIGHT' if q1 else 'WRONG'}")
    say(f"Q2. The four's share at least twice the top two's: {sh(four):.1f}% against {sh(top):.1f}%. {'RIGHT' if sh(four) >= 2 * sh(top) else 'WRONG'}")
    say(f"Q3. Wrong claims go with more lost tanks within models (interval above zero): {lo:+.1f} to {hi:+.1f}. {'RIGHT' if lo > 0 else 'WRONG'}")
    (out / "misreads.txt").write_text("\n".join(L) + "\n")
    print("\n".join(L))


if __name__ == "__main__":
    main(sys.argv[1], sys.argv[2])
