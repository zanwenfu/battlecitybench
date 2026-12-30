"""Do duel winners depart from the hints? (free; reads the saved duel logs; no replay, no model)
Plan: research_notes/duel_hints_plan_2026-11-13.md.

    python3 -I results/2026-11-13-duel-hints/tools/duel_hints.py LOGS700 LOGS770 OUT.txt ROWS.jsonl     # repo root
"""
import csv
import json
import random
import re
import sys
from collections import Counter, defaultdict
from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(ROOT / "python"))
sys.path.insert(0, str(ROOT / "results/2026-11-04-duel-35-maps/tools"))
from scripted_duels import LINE, follow  # noqa: E402

DIRS = ("up", "down", "left", "right")
FACING = re.compile(r"^YOU: .*?facing (up|down|left|right)", re.M)
NAMES = {"sol": "Sol", "opus": "Opus", "luna": "Luna", "sonnet": "Sonnet", "haiku": "Haiku", "glm5": "GLM", "jev": "Jev"}


def norm(move, facing):
    m = move or "stop"
    return "stop" if facing and m == f"face_{facing}" else m


def same(d, h, facing):
    dm, hm = norm(d.get("move"), facing), norm(h.move, facing)
    if dm != hm:
        return False
    if hm in DIRS:
        dc, hc = d.get("cells"), h.cells
        if (dc is None) != (hc is None) or (dc is not None and abs(dc - hc) > 0.5):
            return False
        if (d.get("then_face") or None) != (h.then_face or None):
            return False
    return True


def games():
    rows = []
    for r in csv.DictReader(open(ROOT / "results/2026-11-04-duel-diagnosis/per_game.csv")):
        k = r["first_state_difference"]
        rows.append({"set": "700", "log": r["log"], "map": int(r["map"]), "p1": r["p1"], "p2": r["p2"], "result": r["result"],
                     "k": int(k) if k not in ("", "None") else None})
    for r in map(json.loads, open(ROOT / "results/2026-11-12-duels-unseen/outputs/diag_new.jsonl")):
        rows.append({"set": "770", "log": r["log"], "map": r["stage"], "p1": r["p1"], "p2": r["p2"], "result": r["result"], "k": r["k"]})
    return rows


def boot(items, fn, n=10000):
    maps = sorted({x["map"] for x in items})
    by = {m: [x for x in items if x["map"] == m] for m in maps}
    rnd = random.Random(1)
    xs = sorted(fn([x for _ in maps for x in by[maps[rnd.randrange(len(maps))]]]) for _ in range(n))
    return xs[int(0.025 * n)], xs[int(0.975 * n) - 1]


def main(d700, d770, out, rowsout):
    G = games()
    ans = defaultdict(Counter)   # player -> counts
    firsts, skipped = [], Counter()
    with open(rowsout, "w") as fo:
        for g in G:
            path = Path(d700 if g["set"] == "700" else d770) / g["log"]
            recs = [json.loads(l) for l in open(path)]
            cfg = recs[0]
            if cfg.get("prompt_version") != "versus-4":
                skipped[cfg.get("prompt_version")] += 1
                continue
            turns = [r for r in recs if r["type"] == "turn"]
            at_k = None
            for t in turns:
                sides = []
                for side, (prompt, dec) in enumerate(((t.get("prompt"), t.get("decision")), (t["p2"].get("prompt"), t["p2"].get("decision")))):
                    if not prompt or dec is None:
                        sides.append(None)
                        continue
                    h = follow(prompt)
                    f = FACING.search(prompt)
                    facing = f.group(1) if f else None
                    s_move = same(dec, h, facing)
                    s_fire = s_move and bool(dec.get("fire")) == bool(h.fire)
                    line = LINE.search(prompt) is not None
                    who = NAMES[g["p1"] if side == 0 else g["p2"]]
                    c = ans[who]
                    c["answers"] += 1
                    c["follow"] += s_move
                    c["follow+fire"] += s_fire
                    c["line answers"] += line
                    c["line follow"] += s_move and line
                    sides.append({"follow": s_move, "line": line})
                if g["k"] is not None and t["turn"] == g["k"]:
                    at_k = sides
            row = dict(g, at_k=at_k)
            fo.write(json.dumps(row) + "\n")
            if g["result"] in ("p1", "p2") and at_k and all(at_k) and at_k[0]["follow"] != at_k[1]["follow"]:
                dep = 0 if not at_k[0]["follow"] else 1
                win = 0 if g["result"] == "p1" else 1
                firsts.append({"map": g["map"], "dep_won": dep == win, "line": at_k[0]["line"] or at_k[1]["line"],
                               "dep": NAMES[g["p1"] if dep == 0 else g["p2"]], "fol": NAMES[g["p2"] if dep == 0 else g["p1"]]})
    L = []
    say = L.append
    say("Duels: does the winner depart from the hints? 1,470 games; versus-4 only. 'Follows' = the same move as the literal hint")
    say("script on the same turn text (direction, distance within half a cell, then-face; turning the way the tank faces = staying).")
    say(f"Left out (other prompt versions): {dict(skipped) or 'none'}\n")
    say("D1. Share of answers that follow the hints")
    say(f"{'player':8s} {'answers':>8s} {'follows':>8s} {'follows, fire too':>18s} {'at the eagle line':>18s} {'elsewhere':>10s}")
    for p in ("Sol", "Opus", "Luna", "Sonnet", "Haiku", "GLM", "Jev"):
        c = ans[p]
        el = (c["follow"] - c["line follow"]) / max(c["answers"] - c["line answers"], 1)
        say(f"{p:8s} {c['answers']:8d} {100 * c['follow'] / c['answers']:7.1f}% {100 * c['follow+fire'] / c['answers']:17.1f}% "
            f"{100 * c['line follow'] / max(c['line answers'], 1):17.1f}% {100 * el:9.1f}%")
    say("")
    for title, xs in (("D2. All first differences where exactly one side follows the hints", firsts),
                      ("D3. The same, leaving out first differences at the eagle line", [x for x in firsts if not x["line"]])):
        share = lambda ys: 100 * sum(y["dep_won"] for y in ys) / len(ys)
        lo, hi = boot(xs, share)
        say(f"{title}: {len(xs)} duels; the departing side won {sum(x['dep_won'] for x in xs)} = {share(xs):.1f}% ({lo:.1f} to {hi:.1f})")
        by = Counter(x["dep"] for x in xs)
        wins = Counter(x["dep"] for x in xs if x["dep_won"])
        say("   departing side, by player (won / times it was the one departing): " +
            ", ".join(f"{p} {wins[p]}/{by[p]}" for p in ("Sol", "Opus", "Luna", "Sonnet", "Haiku", "GLM", "Jev") if by[p]))
    c = {p: ans[p]["follow"] / ans[p]["answers"] for p in ans}
    g1 = all(c[t] < c[f] for t in ("Sol", "Opus") for f in ("Sonnet", "Haiku", "Luna", "GLM"))
    say(f"\nG1. Sol and Opus each follow the hints less often than each of Sonnet, Haiku, Luna and GLM: {'RIGHT' if g1 else 'WRONG'}")
    for name, xs, thr in (("G2", firsts, 60), ("G3", [x for x in firsts if not x["line"]], 50)):
        share = lambda ys: 100 * sum(y["dep_won"] for y in ys) / len(ys)
        lo, hi = boot(xs, share)
        ok = share(xs) >= thr and lo > 50 if name == "G2" else lo > 50
        say(f"{name}. departing side wins {'at least 60% with interval above 50%' if name == 'G2' else 'more than half, interval above 50%'}: "
            f"{share(xs):.1f}% ({lo:.1f} to {hi:.1f}). {'RIGHT' if ok else 'WRONG'}")
    Path(out).write_text("\n".join(L) + "\n")
    print("\n".join(L))


if __name__ == "__main__":
    main(*sys.argv[1:])
