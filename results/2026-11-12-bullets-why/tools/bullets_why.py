"""Part 1 of research_notes/bullets_why_plan_2026-11-12.md: where the bullets go under the 30-bullet rule and what
changes against the same model's classic games (free; reads the turn tables and traced kills; no replay, no model).

    python3 -I results/2026-11-12-bullets-why/tools/bullets_why.py TABLEDIR > outputs/bullets_why.txt     # repo root

Corrected after the first run (outputs/bullets_why_first_run.txt keeps it). The plan took a driving answer's bullet
to leave at the start, in the drive direction, and sorted it by LINES OF FIRE. The run's own check showed that wrong
for a third to a half of the bullets that killed: a driving answer fires AFTER the drive, facing "then face" if it
gave one (that rule matches 100% of the traced killing bullets). So a bullet fired after a drive is not described by
LINES OF FIRE at all (that block is for where the tank stands when the answer begins); the hint for it is WHERE TO
SHOOT FROM. Bullets are now sorted as: fired in place (stay or turn) at a named enemy, at brick, at nothing (steel or
the map edge), other; fired after a drive to a listed spot (the drive matches a spot of WHERE TO SHOOT FROM within half
a cell and the listed facing), or after a drive to no listed spot. G1 is read on bullets fired in place at brick or at
nothing, as a share of all bullets. B5 counts a shown shot as taken when the answer fires in place toward a named enemy.
"""
import gzip
import json
import random
import re
import sys
from collections import Counter, defaultdict
from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
KF = ROOT / "results/2026-11-10-moments/outputs"
MODELS = ["Opus", "Sol", "Sonnet", "Haiku", "Luna", "GLM"]
DIRS = ("up", "down", "left", "right")
GROUPS = ["named enemy", "listed spot", "brick", "nothing", "drive, not listed", "other"]
FIRED = re.compile(r"\bfired\b")


def load(tabledir, label):
    """(map, variation) -> {'head': game row, 'rows': [turn rows in order]}"""
    out, cur = {}, None
    for line in gzip.open(Path(tabledir) / f"turns_{label}.jsonl.gz", "rt"):
        r = json.loads(line)
        if r["type"] == "game":
            cur = {"head": r, "rows": []}
            out[(r["map"], r["variation"])] = cur
        else:
            cur["rows"].append(r)
    return out


def direction(r):
    """The way the bullet leaves: after a drive, 'then face' if given, else the drive way; in place, the facing."""
    a = r.get("a")
    if not a or not r.get("me"):
        return None
    mv = a[0] or "stop"
    if mv in DIRS:
        return a[2] or mv
    if mv.startswith("face_"):
        return mv[5:]
    return r["me"][2]


def in_place(r):
    mv = (r.get("a") or ["stop"])[0] or "stop"
    return mv not in DIRS


def group(r, d):
    if not d or not r.get("a"):
        return "other"
    if not in_place(r):
        mv, cells = r["a"][0], r["a"][1]
        for s in r.get("spots", []):
            if s[2] == mv and cells is not None and s[3] is not None and abs(cells - s[3]) <= 0.5 and s[6] == d:
                return "listed spot"
        return "drive, not listed"
    lof = (r.get("lof") or {}).get(d)
    if not lof:
        return "other"
    if lof[0] == "enemy":
        return "named enemy"
    if lof[0] == "brick":
        return "brick"
    if lof[0] in ("steel", "map edge"):
        return "nothing"
    return "other"


def kills_by_turn(label):
    c, dirs = Counter(), {}
    f = KF / f"kill_frames_{label}.jsonl"
    for k in map(json.loads, open(f)):
        if k.get("fired") == "found":
            c[(k["map"], k["variation"], k["fired_turn"])] += 1
            dirs[(k["map"], k["variation"], k["fired_turn"])] = k["dir"]
    return c, dirs


def bullets(game, key, kills):
    """Every fired bullet of a game in order: (group, kills credited, row)."""
    out = []
    for r in game["rows"]:
        if FIRED.search(r.get("out") or ""):
            d = direction(r)
            out.append((group(r, d), kills.get((key[0], key[1], r["t"]), 0), r, d))
    return out


def main(tabledir):
    rnd_maps = None
    print("Where the bullets go under the 30-bullet rule. The 35 maps, variation 6; each model's games under the rule beside its")
    print("own classic games on the same maps. Per game; 95% intervals, the 35 maps resampled, 10,000 draws.\n")
    summary = {}
    for p in MODELS:
        rule, classic_all = load(tabledir, p + "-am"), load(tabledir, p)
        classic = {k: v for k, v in classic_all.items() if k in rule}
        maps = sorted({k[0] for k in rule})
        kr, dr = kills_by_turn(p + "-am")
        kc, dc = kills_by_turn(p)
        B = {"rule": {k: bullets(g, k, kr) for k, g in rule.items()},
             "classic": {k: bullets(g, k, kc) for k, g in classic.items()}}
        B["classic, first 30"] = {k: v[:30] for k, v in B["classic"].items()}

        def boot(fn):
            rnd = random.Random(1)
            xs = sorted(fn([maps[rnd.randrange(len(maps))] for _ in maps]) for _ in range(10000))
            return xs[250], xs[9749]

        print(f"=== {p} ({len(rule)} games under the rule, {len(classic)} classic on the same maps)")
        # B1
        for name, gs in (("classic", classic), ("rule", rule)):
            c = Counter(g["head"]["result"] for g in gs.values())
            lives = sum(g["head"]["deaths"] or 0 for g in gs.values()) / len(gs)
            kills = sum(sum((g["head"]["kills"] or {}).values()) for g in gs.values()) / len(gs)
            print(f"  B1 {name:8s} ends: " + ", ".join(f"{k} {v}" for k, v in c.most_common()) + f"; lives lost a game {lives:.2f}; kills a game {kills:.2f}")
        short = [30 - g["head"]["bullets_left"] - len(B["rule"][k]) for k, g in rule.items()]
        print(f"     bullets counted from the outcome text against the game's own count: exact in {sum(s == 0 for s in short)} of {len(short)} games; "
              f"missed {sum(short)} of {sum(30 - g['head']['bullets_left'] for g in rule.values())} bullets in all")
        # B2, B3
        for name in ("classic", "classic, first 30", "rule"):
            tot = Counter(); kl = Counter()
            for k, bs in B[name].items():
                for grp, kk, r, d in bs:
                    tot[grp] += 1; kl[grp] += kk
            n, g = sum(tot.values()), len(B[name])
            print(f"  B2 {name:18s} bullets a game {n / g:5.1f}: " + ", ".join(f"{x} {100 * tot[x] / n:.0f}%" for x in GROUPS)
                  + "   B3 kills a bullet: " + ", ".join(f"{x} {kl[x] / tot[x]:.2f}" if tot[x] else f"{x} n/a" for x in GROUPS)
                  + f"; all {sum(kl.values()) / n:.2f}")
        waste = lambda ms: (lambda xs: sum(1 for x in xs if x[0] in ("brick", "nothing")) / len(xs) if xs else 0.0)(
            [b for k, bs in B["rule"].items() if k[0] in ms for b in bs for _ in range(ms.count(k[0]))])
        lo, hi = boot(waste)
        w = waste(maps)
        print(f"     under the rule, bullets fired in place at brick or at nothing: {100 * w:.0f}% of all bullets ({100 * lo:.0f} to {100 * hi:.0f})")
        # B4
        thirds = []
        for a, b in ((0, 10), (10, 20), (20, 30)):
            xs = [x for bs in B["rule"].values() for x in bs[a:b]]
            thirds.append((sum(x[0] in ("named enemy", "listed spot") for x in xs) / len(xs) if xs else None, sum(x[1] for x in xs) / len(xs) if xs else None, len(xs)))
        print("  B4 bullets 1-10, 11-20, 21-30: at a named enemy or from a listed spot " + ", ".join(f"{100 * t[0]:.0f}%" for t in thirds)
              + "; kills a bullet " + ", ".join(f"{t[1]:.2f}" for t in thirds) + "; bullets " + ", ".join(str(t[2]) for t in thirds))
        # B5
        b5 = {}
        for name, gs in (("classic", classic), ("rule", rule)):
            took = n = 0
            for g in gs.values():
                for r in g["rows"]:
                    if not r.get("me") or not r.get("a") or r["me"][4] != "ready":
                        continue
                    named = [d for d in DIRS if (r.get("lof") or {}).get(d) and r["lof"][d][0] == "enemy"]
                    if not named:
                        continue
                    n += 1
                    took += bool(r["a"][3]) and in_place(r) and direction(r) in named
            b5[name] = (took, n)
        print(f"  B5 shown shots taken (gun ready, an enemy named as a first hit): classic {b5['classic'][0]} of {b5['classic'][1]} = "
              f"{100 * b5['classic'][0] / b5['classic'][1]:.0f}%; rule {b5['rule'][0]} of {b5['rule'][1]} = {100 * b5['rule'][0] / b5['rule'][1]:.0f}%")
        # check of the direction rule
        ok = n = 0
        for k, bs in B["rule"].items():
            for grp, kk, r, d in bs:
                t = dr.get((k[0], k[1], r["t"]))
                if kk and t:
                    n += 1
                    ok += t == d
        print(f"     check: for bullets that killed, the direction rule matches the traced bullet in {ok} of {n}\n")
        summary[p] = {"waste": w, "early": thirds[0][0], "late": thirds[2][0], "b5": b5}
    g1 = [p for p in MODELS if summary[p]["waste"] >= 0.20]
    g2 = [p for p in MODELS if summary[p]["late"] is not None and abs(summary[p]["late"] - summary[p]["early"]) <= 0.10]
    g3 = [p for p in MODELS if summary[p]["b5"]["rule"][0] / summary[p]["b5"]["rule"][1] < summary[p]["b5"]["classic"][0] / summary[p]["b5"]["classic"][1]]
    print(f"G1. A fifth or more of the bullets fired in place at brick or nothing under the rule: {', '.join(g1) or 'none'} ({len(g1)} of 6). {'RIGHT' if len(g1) >= 4 else 'WRONG'}")
    print(f"G2. Share at a named enemy or from a listed spot in bullets 21-30 within 10 points of bullets 1-10: {', '.join(g2) or 'none'} ({len(g2)} of 6). {'RIGHT' if len(g2) >= 4 else 'WRONG'}")
    print(f"G3. Shown shots taken less often under the rule than in the classic game: {', '.join(g3) or 'none'} ({len(g3)} of 6). {'RIGHT' if len(g3) >= 4 else 'WRONG'}")


if __name__ == "__main__":
    main(sys.argv[1])
