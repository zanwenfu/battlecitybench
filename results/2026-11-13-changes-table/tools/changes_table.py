"""One table for every changed game (free; reads saved per-game results; no replay, no model).
Plan: research_notes/changes_table_plan_2026-11-13.md.

Fixed after the first run stopped (before any output past it was read): 3 of Luna's real-time games have no answer
in their log (the game ended before its first answer arrived), so their per-game line has kills but no answers or
answer time. They count as games (their kills stand) and add no answers to the answer-time and reasoned shares.

    python3 -I results/2026-11-13-changes-table/tools/changes_table.py TABLEDIR > outputs/changes_table.txt     # repo root
"""
import csv
import gzip
import json
import math
import random
import sys
from collections import defaultdict
from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
R = ROOT / "results"
MODELS = ["Opus", "Sol", "Sonnet", "Haiku", "Luna", "GLM", "Jev"]
TOP, FOUR = ["Opus", "Sol"], ["Sonnet", "Haiku", "Luna", "GLM"]
DIRS = ("up", "down", "left", "right")
CORE = (1, 10, 12, 13, 15, 17, 20, 25, 28, 29, 30, 34)
DELAYS = (0.25, 0.5, 1, 2, 4, 8, 16)
CHANGES = [  # name, condition in the reasoning file, compared with, games filter, the turn-table suffix
    ("Help off", "help off", "base", None, None),
    ("Real time", "real time", "base", None, None),
    ("Real time, low effort", "real time, low effort", "real time", None, None),
    ("30 bullets", "limited bullets", "base", None, "am"),
    ("Standing still", "standing still", "base", None, "st"),
    ("Standing still, count only", "standing still (count only)", "base", None, "st2"),
]


def ci(maps, fn, n=10000):
    rnd = random.Random(1)
    xs = []
    for _ in range(n):
        v = fn([maps[rnd.randrange(len(maps))] for _ in maps])
        if v is not None:
            xs.append(v)
    xs.sort()
    return xs[int(0.025 * len(xs))], xs[int(0.975 * len(xs)) - 1]


def fmt(v, lo_hi):
    return f"{v:+.2f} ({lo_hi[0]:+.2f} to {lo_hi[1]:+.2f})"


def mean_over(games, ms):
    """games: map -> list of values. Mean over the drawn maps with multiplicity; None if none drawn."""
    xs = [x for m in ms for x in games.get(m, [])]
    return sum(xs) / len(xs) if xs else None


def turn_shares(tabledir, label, keys):
    """(map, variation) -> (answers, fire, stay) over answers with the tank on the field."""
    out, head = {}, None
    for line in gzip.open(Path(tabledir) / f"turns_{label}.jsonl.gz", "rt"):
        r = json.loads(line)
        if r["type"] == "game":
            head = (r["map"], r["variation"])
            if head in keys:
                out[head] = [0, 0, 0]
            continue
        if head in out and r.get("me") and r.get("a"):
            o = out[head]
            o[0] += 1
            o[1] += bool(r["a"][3])
            o[2] += (r["a"][0] or "stop") not in DIRS
    return out


def main(tabledir):
    G = defaultdict(dict)  # (condition, model) -> (map, variation) -> row
    for r in map(json.loads, open(R / "2026-11-12-effort/outputs/reasoning_by_condition.jsonl")):
        G[(r["condition"], r["model"])][(r["map"], r["variation"])] = r
    pg = list(csv.DictReader(open(R / "paper/per_game.csv")))
    base_script = {name: {(int(r["map"]), int(r["variation"])): float(r["kills"]) for r in pg if r["table"] == "common105" and r["player"] == name}
                   for name in ("Hint follower, careful (baseline)", "Turret (baseline)")}
    delay = defaultdict(dict)
    for r in pg:
        if r["table"] == "delay":
            pol, d, _ = r["player"].split(" ")
            delay[(pol, float(d))][int(r["map"])] = float(r["kills"])
    thrifty = {r["stage"]: r["kills"] for r in map(json.loads, open(R / "2026-11-12-bullets-why/outputs/scripts35_thrifty_30-once.jsonl"))}
    still_scr = {p: {r["stage"]: r["kills"] for r in map(json.loads, open(R / f"2026-11-08-new-rules-2/per-game-v6/{p}-still.jsonl"))} for p in ("hint-safe", "mover")}
    armor = {m: sum(int(b.split("*")[0]) for b in json.load(open(ROOT / f"battle-city/src/stages/stage-{m}.json", encoding="utf-8-sig"))["bots"]
                    if b.split("*")[1] == "armor") for m in range(1, 36)}
    ceil = {m: min(20, (20 - a) + (10 + a) // 4) for m, a in armor.items()}

    base_check = {p: sum(r["kills"] for r in G[("base", p)].values()) / len(G[("base", p)]) for p in MODELS}
    print("Check, classic kills a game (105 games) from the per-game file: " + ", ".join(f"{p} {v:.2f}" for p, v in base_check.items()))
    print("(Table 1: Opus 15.69, Sol 15.45, Sonnet 10.53, Haiku 10.43, Luna 10.24, GLM 8.67, Jev 4.67.)\n")
    summary = []
    for name, cond, against, _, suffix in CHANGES:
        models = [p for p in MODELS if G[(cond, p)]]
        print(f"=== {name}: compared with {'its classic games' if against == 'base' else 'its real-time games at medium effort'} on the same games")
        rows = {}
        for p in models:
            keys = sorted(G[(cond, p)])
            ch = defaultdict(list)
            bs = defaultdict(list)
            for k in keys:
                ch[k[0]].append(G[(cond, p)][k]["kills"])
                bs[k[0]].append(G[(against, p)][k]["kills"])
            rows[p] = (keys, ch, bs)
        maps = sorted({k[0] for p in models for k in rows[p][0]})
        # E. the edge
        top = [p for p in TOP if p in models]
        four = [p for p in FOUR if p in models]

        def edge(ms, which):
            t = [mean_over(rows[p][which], ms) for p in top]
            f = [mean_over(rows[p][which], ms) for p in four]
            t, f = [x for x in t if x is not None], [x for x in f if x is not None]
            return sum(t) / len(t) - sum(f) / len(f) if t and f else None
        e_ch, e_bs = edge(maps, 1), edge(maps, 2)
        e_d = lambda ms: (lambda a, b: None if a is None or b is None else a - b)(edge(ms, 1), edge(ms, 2))
        lo_ch, lo_bs, lo_d = ci(maps, lambda ms: edge(ms, 1)), ci(maps, lambda ms: edge(ms, 2)), ci(maps, e_d)
        print(f"  E. The edge, {'+'.join(top)} minus {'+'.join(four)}, kills a game: under the change {fmt(e_ch, lo_ch)}; "
              f"{'classic' if against == 'base' else 'medium effort'} on the same games {fmt(e_bs, lo_bs)}; change {fmt(e_d(maps), lo_d)}")
        summary.append((name, e_bs, lo_bs, e_ch, lo_ch))
        # P measure
        tables = {}
        if suffix:
            for p in models:
                keys = set(rows[p][0])
                tables[p] = (turn_shares(tabledir, f"{p}-{suffix}", keys), turn_shares(tabledir, p, keys))
        hdr_p = {"help off": "answers reasoned", "real time": "seconds an answer", "real time, low effort": "seconds an answer",
                 "limited bullets": "answers that fire", "standing still": "answers that stay", "standing still (count only)": "answers that stay"}[cond]
        print(f"  {'model':7s} {'kills: ' + ('classic' if against == 'base' else 'medium'):16s} {'under it':9s} {'K. kept (95%)':26s} {'P. ' + hdr_p + ': before -> under it':34s} Y. against a fixed player under the same change (model minus it, 95%)")
        for p in models:
            keys, ch, bs = rows[p]
            ms = sorted(ch)
            k_ch, k_bs = mean_over(ch, ms), mean_over(bs, ms)
            kept = lambda m_, ch=ch, bs=bs: mean_over(ch, m_) - mean_over(bs, m_)
            kci = ci(ms, kept)
            gc, gb = G[(cond, p)], G[(against, p)]
            if cond == "help off":
                sh = lambda g: 100 * sum(g[k].get("reasoned", 0) for k in keys) / sum(g[k].get("answers", 0) for k in keys)
                pm = f"{sh(gb):.0f}% -> {sh(gc):.0f}%"
            elif cond.startswith("real time"):
                sp = lambda g: sum(g[k].get("seconds", 0) for k in keys) / sum(g[k].get("answers", 0) for k in keys)
                pm = f"{sp(gb):.1f} s -> {sp(gc):.1f} s"
            else:
                after, before = tables[p]
                i = 1 if cond == "limited bullets" else 2
                sh2 = lambda t: 100 * sum(t[k][i] for k in keys) / sum(t[k][0] for k in keys)
                pm = f"{sh2(before):.0f}% -> {sh2(after):.0f}%"
            ys = []
            if cond == "help off":
                for lab, s in (("hint follower with the help", base_script["Hint follower, careful (baseline)"]), ("turret", base_script["Turret (baseline)"])):
                    sm = defaultdict(list)
                    for k in keys:
                        sm[k[0]].append(s[k])
                    d = lambda m_, sm=sm, ch=ch: mean_over(ch, m_) - mean_over(sm, m_)
                    ys.append(f"{lab} {mean_over(sm, ms):.2f}: {fmt(d(ms), ci(ms, d))}")
            elif cond.startswith("real time"):
                spa = sum(gc[k].get("seconds", 0) for k in keys) / sum(gc[k].get("answers", 0) for k in keys)
                dl = min(DELAYS, key=lambda x: abs(math.log(x) - math.log(spa)))
                for lab, pol in (("hint follower", "hint-safe"), ("turret", "turret")):
                    s = {m: [delay[(pol, dl)][m]] for m in ms}
                    d = lambda m_, s=s, ch=ch: mean_over(ch, m_) - mean_over(s, m_)
                    ys.append(f"{lab} at {dl:g} s {mean_over(s, ms):.2f}: {fmt(d(ms), ci(ms, d))}")
            elif cond == "limited bullets":
                s = {m: [thrifty[m]] for m in ms}
                d = lambda m_, s=s, ch=ch: mean_over(ch, m_) - mean_over(s, m_)
                share = 100 * sum(x for m in ms for x in ch[m]) / sum(ceil[m] * len(ch[m]) for m in ms)
                ys.append(f"thrifty script {mean_over(s, ms):.2f}: {fmt(d(ms), ci(ms, d))}; {share:.0f}% of the counting ceiling")
            else:
                for lab, pol in (("hint follower", "hint-safe"), ("mover", "mover")):
                    s = {m: [still_scr[pol][m]] for m in ms}
                    d = lambda m_, s=s, ch=ch: mean_over(ch, m_) - mean_over(s, m_)
                    ys.append(f"{lab} {mean_over(s, ms):.2f}: {fmt(d(ms), ci(ms, d))}")
            print(f"  {p:7s} {k_bs:6.2f}           {k_ch:6.2f}    {fmt(kept(ms), kci):26s} {pm:34s} " + "; ".join(ys))
            rows[p] = rows[p] + ((kept(ms), kci),)
        print()
    print("The edge in one place (kills a game, top two minus the four; 95%):")
    for name, eb, lb, ec, lc in summary:
        print(f"  {name:28s} before {fmt(eb, lb):26s} under the change {fmt(ec, lc)}")
    g1 = all(lc[0] > 0 for n, eb, lb, ec, lc in summary if n in ("Help off", "30 bullets", "Standing still", "Standing still, count only"))
    rt = next(lc for n, eb, lb, ec, lc in summary if n == "Real time")
    print(f"\nG1. The edge above zero under help off, 30 bullets and both standing-still wordings, and not clear in real time: "
          f"{'RIGHT' if g1 and rt[0] <= 0 <= rt[1] else 'WRONG'} (holds where predicted: {g1}; real time interval {rt[0]:+.2f} to {rt[1]:+.2f})")


if __name__ == "__main__":
    main(sys.argv[1])
