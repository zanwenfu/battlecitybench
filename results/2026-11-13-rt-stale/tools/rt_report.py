"""The report of rt_stale.py, with the turn-mode comparison (free; reads saved rows, turn tables and traced kills).
Plan: research_notes/rt_stale_plan_2026-11-13.md.

    python3 -I results/2026-11-13-rt-stale/tools/rt_report.py ROWS.jsonl TABLEDIR > outputs/rt_report.txt      # repo root
"""
import json
import random
import sys
from collections import defaultdict
from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(ROOT / "results/2026-11-10-moments/tools"))
import kill_report as KR  # noqa: E402

LAB = {"rt35-opus": "Opus", "rt35-sol": "Sol", "rt35-sonnet": "Sonnet", "rt35-haiku": "Haiku", "rt35-luna": "Luna", "rt35-glm5": "GLM", "rt35-jev": "Jev"}
ORDER = ["Opus", "Sol", "Sonnet", "Haiku", "Luna", "GLM", "Jev"]
TOP, FOUR = ("Opus", "Sol"), ("Sonnet", "Haiku", "Luna", "GLM")
DIRS = ("up", "down", "left", "right")


def boot(rows, fn, n=4000):
    games = sorted({r["g"] for r in rows})
    by = defaultdict(list)
    for r in rows:
        by[r["g"]].append(r)
    rnd = random.Random(1)
    xs = []
    for _ in range(n):
        v = fn([x for _ in games for x in by[games[rnd.randrange(len(games))]]])
        if v is not None:
            xs.append(v)
    xs.sort()
    return xs[int(0.025 * len(xs))], xs[int(0.975 * len(xs)) - 1]


def pct(rows, key):
    return 100 * sum(bool(r[key]) for r in rows) / len(rows) if rows else None


def turn_mode(tabledir):
    """In-place shots of the classic games on the 35 maps, variation 6: shown (killed its target with its own bullet) and
    empty (its own bullet killed something that way)."""
    out = {}
    for p in ORDER:
        rows, _ = KR.table(tabledir, p)
        kills = defaultdict(list)
        for k in map(json.loads, open(ROOT / f"results/2026-11-10-moments/outputs/kill_frames_{p}.jsonl")):
            if k["variation"] == 6 and k.get("fired") == "found":
                kills[(k["map"], k["fired_turn"])].append(k)
        shots = []
        for (m, v, t), r in rows.items():
            if v != 6 or not r.get("me") or not r.get("a"):
                continue
            mv, fire = r["a"][0] or "stop", r["a"][3]
            if not fire or mv in DIRS:
                continue
            way = mv[5:] if mv.startswith("face_") else r["me"][2]
            lof = (r.get("lof") or {}).get(way)
            if not lof:
                continue
            kind = "shown" if lof[0] == "enemy" else "empty" if lof[0] in ("map edge", "steel") else "other"
            ks = kills.get((m, t), [])
            if kind == "shown":
                hit = any(KR.letter_at(r, k.get("target_at_start")) == lof[2] and k["dir"] == way for k in ks)
            else:
                hit = any(k["dir"] == way for k in ks)
            shots.append({"g": m, "kind": kind, "hit": hit})
        out[p] = shots
    return out


def main(path, tabledir):
    rows = [json.loads(l) for l in open(path)]
    games = [r for r in rows if r["type"] == "game"]
    print(f"Real-time games replayed: {len(games)}; with any checkpoint differing: {sum(r['n_problems'] > 0 for r in games)}; "
          f"traced kills equal to the logged count in {sum(r['kills'] == r['logged_kills'] for r in games)} of {len(games)}.\n")
    S = defaultdict(list)
    for r in rows:
        if r["type"] == "shot":
            S[LAB[r["label"]]].append(dict(r, g=r["map"]))
    T = turn_mode(tabledir)
    print("S1-S3, per model. Real time: answers that fire in place; delay = seconds from the frame the model was asked about to")
    print("the frame its answer took effect. Turn mode: the classic games on the same 35 maps (an answer takes effect at once).\n")
    print(f"{'model':7s} {'median delay':>12s} | {'shown shots':>11s} {'target still in line':>21s} {'target destroyed':>17s} {'turn mode':>10s} | "
          f"{'empty-line shots':>17s} {'a kill that way':>16s} {'turn mode':>10s}")
    for p in ORDER:
        sh = [r for r in S[p] if r["kind"] == "shown"]
        em = [r for r in S[p] if r["kind"] == "empty"]
        ds = sorted(r["delay"] for r in S[p])
        ts = [r for r in T[p] if r["kind"] == "shown"]
        te = [r for r in T[p] if r["kind"] == "empty"]
        print(f"{p:7s} {ds[len(ds) // 2] / 60 if ds else 0:11.1f}s | {len(sh):11d} {pct(sh, 'in_line'):20.0f}% {pct(sh, 'target_killed'):16.0f}% "
              f"{pct(ts, 'hit'):9.0f}% | {len(em):17d} {pct(em, 'kill_this_way'):15.0f}% {pct(te, 'hit'):9.0f}%")
    print()
    def group(src, names, kind, key):
        return [r for p in names for r in src[p] if r["kind"] == kind]
    res = {}
    for label, src, key in (("real time", S, "kill_this_way"), ("turn mode", T, "hit")):
        top, four = group(src, TOP, "empty", key), group(src, FOUR, "empty", key)
        both = [dict(r, grp="top") for r in top] + [dict(r, grp="four") for r in four]
        d = lambda xs: (lambda a, b: None if not a or not b else pct(a, key) - pct(b, key))([x for x in xs if x["grp"] == "top"], [x for x in xs if x["grp"] == "four"])
        lo, hi = boot(both, d)
        res[label] = (d(both), lo, hi)
        print(f"Empty-line shots, top two minus the four, {label}: {pct(top, key):.0f}% against {pct(four, key):.0f}%, "
              f"{d(both):+.1f} points ({lo:+.1f} to {hi:+.1f})")
    print("\nS4. All models' shown shots in real time, by delay:")
    allsh = [r for p in ORDER for r in S[p] if r["kind"] == "shown"]
    bins = [("under 1 s", 0, 60), ("1-3 s", 60, 180), ("3-6 s", 180, 360), ("over 6 s", 360, 10 ** 9)]
    share_bins = {}
    for name, lo_, hi_ in bins:
        rs = [r for r in allsh if lo_ <= r["delay"] < hi_]
        share_bins[name] = pct(rs, "in_line")
        print(f"  {name:10s} {len(rs):4d} shots: target still in line {pct(rs, 'in_line') if rs else float('nan'):.0f}%, "
              f"destroyed {pct(rs, 'target_killed') if rs else float('nan'):.0f}%")
    t1 = share_bins["under 1 s"] is not None and share_bins["over 6 s"] is not None and share_bins["under 1 s"] - share_bins["over 6 s"] >= 20
    print(f"\nT1. Target still in line at least 20 points lower over 6 s than under 1 s: "
          f"{share_bins['under 1 s']:.0f}% against {share_bins['over 6 s']:.0f}%. {'RIGHT' if t1 else 'WRONG'}")
    rt = res["real time"]
    print(f"T2. In real time the top two's empty-line shots within 10 points of the four's: {rt[0]:+.1f} ({rt[1]:+.1f} to {rt[2]:+.1f}). "
          f"{'RIGHT' if abs(rt[0]) <= 10 else 'WRONG'}")
    lower = [p for p in ORDER[:6] if pct([r for r in S[p] if r['kind'] == 'shown'], 'target_killed') < pct([r for r in T[p] if r['kind'] == 'shown'], 'hit')]
    print(f"T3. Every model's shown shots destroy their target less often in real time: lower for {', '.join(lower)} "
          f"({len(lower)} of 6). {'RIGHT' if len(lower) == 6 else 'WRONG'}")


if __name__ == "__main__":
    main(sys.argv[1], sys.argv[2])
