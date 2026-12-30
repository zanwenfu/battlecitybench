"""An independent recount of the re-ask's key numbers (plan sections 5 and 7), written apart from pv_reask.py and
importing nothing from it: the rates, H1, H2, H3 and H3's halves, each map's exact two-sided sign-flip p, Holm over
{H1, H2, H3}, and a 95% interval from 10,000 resamples of the maps (its own random draws, so its ends may differ from the
report's by a few tenths). Written before Sol's first answer; checked on the dry run's answers.

    python3 -I tools/pv_sol_recount.py LISTENER ANSWERS...
"""
import collections
import json
import random
import sys
from pathlib import Path

DIRS = ("up", "down", "left", "right")
OUT = Path(__file__).resolve().parent.parent / "outputs"
MODEL = {"sol": "global.openai.gpt-6.1-sol", "haiku": "claude-haiku-5-5"}


def heads(a, facing, dirs):
    """Drives in, turns to face, or fires facing a toward direction; an answer without a move heads nowhere."""
    move = a.get("move")
    if move is None:
        return False
    face_end = a.get("then_face") if a.get("cells") is not None and a.get("then_face") in DIRS else None
    if move in DIRS:
        last = face_end or move
        return move in dirs or face_end in dirs or (bool(a.get("fire")) and last in dirs)
    if move.startswith("face_"):
        return move[5:] in dirs
    return move == "stop" and bool(a.get("fire")) and facing in dirs


def exact_p(by_map):
    """Exact two-sided sign-flip p: each map's summed value flips sign; values in whole units of 50 points."""
    sums = [round(sum(v) / 50) for v in by_map.values()]
    dist = collections.Counter({0: 1})
    for s in sums:
        nxt = collections.Counter()
        for t, c in dist.items():
            nxt[t + s] += c
            nxt[t - s] += c
        dist = nxt
    obs = abs(sum(sums))
    return sum(c for t, c in dist.items() if abs(t) >= obs) / 2 ** len(sums)


def interval(by_map, draws=10000, seed=12345):
    maps = list(by_map.values())
    rnd = random.Random(seed)
    xs = []
    for _ in range(draws):
        pick = [maps[rnd.randrange(len(maps))] for _ in maps]
        xs.append(sum(map(sum, pick)) / sum(map(len, pick)))
    xs.sort()
    return xs[int(0.025 * draws)], xs[int(0.975 * draws)]


def holm(ps):
    order = sorted(range(len(ps)), key=lambda i: ps[i])
    out, run = [0.0] * len(ps), 0.0
    for rank, i in enumerate(order):
        run = max(run, min(1.0, (len(ps) - rank) * ps[i]))
        out[i] = run
    return out


def main(listener, paths):
    moments = [json.loads(x) for x in (OUT / "moments.jsonl").read_text().splitlines() if x.strip()]
    got = collections.defaultdict(dict)
    for p in paths:
        for x in Path(p).read_text().splitlines():
            if x.strip():
                a = json.loads(x)
                if a["listener"] != listener or a.get("model") != MODEL[listener]:
                    continue  # a request that got no answer from the model (or one from another model) is no outcome
                had = got[a["id"]].get(a["version"])
                if had is None or (had.get("error") and not a.get("error")):
                    got[a["id"]][a["version"]] = a  # an answer the model gave that cannot be used heads nowhere
    assert all(set(got[m["id"]]) == {"T", "N", "F"} for m in moments), "an answer is missing"

    def to(m, v, s):
        return int(heads(got[m["id"]][v], m["listener"]["facing"], set(m[s]["toward"])))

    n = len(moments)
    for s in ("T", "F"):
        print("  " + ", ".join(f"toward {s} in {v} {100 * sum(to(m, v, s) for m in moments) / n:.1f}%"
                               for v in ("T", "N", "F")))
    print("  staying put " + ", ".join(
        f"{v} {100 * sum(got[m['id']][v]['move'] not in DIRS for m in moments if got[m['id']][v]['move']) / max(1, sum(bool(got[m['id']][v]['move']) for m in moments)):.1f}%"
        for v in ("T", "N", "F")) + " (usable answers)")
    apart = [m for m in moments if m["F"]["class"] != "same"]
    tests = {
        "H1": [(m, 100 * (to(m, "T", "T") - to(m, "N", "T"))) for m in moments],
        "H2": [(m, 100 * (to(m, "F", "F") - to(m, "N", "F"))) for m in moments],
        "H3": [(m, 50 * (to(m, "F", "F") - to(m, "T", "F") + to(m, "T", "T") - to(m, "F", "T"))) for m in apart],
        "H3 half F-T toward F": [(m, 100 * (to(m, "F", "F") - to(m, "T", "F"))) for m in apart],
        "H3 half T-F toward T": [(m, 100 * (to(m, "T", "T") - to(m, "F", "T"))) for m in apart]}
    res = {}
    for name, vals in tests.items():
        by_map = collections.defaultdict(list)
        for m, x in vals:
            by_map[m["map"]].append(x)
        est = sum(x for _, x in vals) / len(vals)
        lo, hi = interval(by_map)
        res[name] = (est, lo, hi, exact_p(by_map), len(vals), len(by_map))
    adj = dict(zip(("H1", "H2", "H3"), holm([res[k][3] for k in ("H1", "H2", "H3")])))
    for name, (est, lo, hi, p, k, maps) in res.items():
        extra = f", Holm p {adj[name]:.4g}" if name in adj else ""
        print(f"  {name}: {est:+.1f} points ({lo:+.1f} to {hi:+.1f}), exact p {p:.4g}{extra}; {k} moments, {maps} maps")


if __name__ == "__main__":
    print(f"Independent recount, listener {sys.argv[1]}:")
    main(sys.argv[1], sys.argv[2:])
