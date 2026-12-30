"""Check 2 of research_notes/group_checks_plan_2026-11-14.md: ranking stability against answers and dollars, with a
balanced one-on-one schedule (free; saved results and the logged price of each answer).

    python3 -I results/2026-11-14-group-checks/tools/rank_curves.py        # repo root

Games and orders exactly as results/2026-11-13-format-reliability/tools/format_reliability.py (imported): the 35
free-for-alls and the 1,470 one-on-one games; two disjoint sets of games; agreement = the share of the 21 pairs ordered
the same way in both sets (undecided in either set = not agreeing); 2,000 draws, seed 1.
  balanced one-on-one: each set takes k games from every pair (k = 1, 2, 4, 6, 10).
  dollars: each model's mean logged price per answer in each format (from the free-for-all logs, and from the
  one-on-one logs present in runs/), times the answers it gave in the game.
  For each k: the balanced one-on-one agreement, its mean answers and dollars a set; the free-for-all's agreement at the
  same answers and at the same dollars (sets drawn at random until they reach the budget).
Writes results/2026-11-14-group-checks/outputs/rank_curves.txt.
"""
import csv
import importlib.util
import json
import os
import random
import tarfile
from collections import defaultdict
from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
R = ROOT / "results"
OUT = Path(__file__).resolve().parents[1] / "outputs"
spec = importlib.util.spec_from_file_location("fr", R / "2026-11-13-format-reliability/tools/format_reliability.py")
FR = importlib.util.module_from_spec(spec)
spec.loader.exec_module(FR)
KS = (1, 2, 4, 6, 10)
DRAWS = 2000


def prices():
    """model -> format -> mean logged price per answer."""
    tot = defaultdict(lambda: [0.0, 0])
    names = {}
    for r in map(json.loads, open(R / "2026-11-12-heldout/outputs/arena_trace.jsonl")):
        if r["rule"] == "free-for-all":
            names[r["game"]] = r["names"]

    def take(text, who):
        for line in text.splitlines():
            r = json.loads(line)
            if r.get("type") == "turn":
                c = tot[(who[r["player"]], "ffa")]
                c[0] += r.get("cost_usd") or 0.0
                c[1] += 1
    seen = set()
    for p in sorted((R / "2026-11-06-new-rules/logs-paid-sample").glob("*.jsonl")):
        if p.name in names and p.name not in seen:
            seen.add(p.name)
            take(p.read_text(), names[p.name])
    with tarfile.open(R / "2026-11-09-full-package/logs/full-results.tar.xz") as tar:
        for m in tar.getmembers():
            n = m.name.rsplit("/", 1)[-1]
            if n in names and n not in seen and m.isfile():
                seen.add(n)
                take(tar.extractfile(m).read().decode(), names[n])
    duel_logs = [(r["log"], r["p1"], r["p2"]) for r in csv.DictReader(open(R / "2026-11-04-duel-diagnosis/per_game.csv"))]
    duel_logs += [(r["log"], r["p1"], r["p2"]) for r in map(json.loads, open(R / "2026-11-12-duels-unseen/outputs/diag_new.jsonl"))]
    used = 0
    for log, p1, p2 in duel_logs:
        if not os.path.exists(ROOT / "runs" / log):
            continue
        used += 1
        for line in open(ROOT / "runs" / log):
            r = json.loads(line)
            if r.get("type") == "turn":
                for who, c in ((p1, r.get("cost_usd")), (p2, (r.get("p2") or {}).get("cost_usd"))):
                    t = tot[(who, "duel")]
                    t[0] += c or 0.0
                    t[1] += 1
    out = {k: v[0] / v[1] for k, v in tot.items() if v[1]}
    for p in FR.PLAYERS:  # a model with no one-on-one log on the laptop: its free-for-all price per answer, said in the output
        if (p, "duel") not in out:
            out[(p, "duel")] = out[(p, "ffa")]
            out[(p, "duel-missing")] = True
    return out, len(seen), used


def agree(sets, fn):
    a, b = fn(sets[0]), fn(sets[1])
    return sum(1 for pr in FR.PAIRS if a[pr] != 0 and a[pr] == b[pr]) / len(FR.PAIRS)


def halves_by(pool, key, budget, rnd):
    idx = list(range(len(pool)))
    rnd.shuffle(idx)
    sets, cur, tot = [], [], 0.0
    for i in idx:
        cur.append(pool[i])
        tot += pool[i][key]
        if tot >= budget:
            sets.append(cur)
            cur, tot = [], 0.0
            if len(sets) == 2:
                return sets
    return None


def main():
    ffa, duels = FR.load()
    price, n_ffa_logs, n_duel_logs = prices()
    # per-player answers for the free-for-all, from the trace
    names = [r for r in map(json.loads, open(R / "2026-11-12-heldout/outputs/arena_trace.jsonl")) if r["rule"] == "free-for-all"]
    for g, r in zip(ffa, names):
        g["dollars"] = sum(a["answers"] * price[(n, "ffa")] for n, a in zip(r["names"], r["answers"]))
    for g in duels:
        g["dollars"] = g["answers"] / 2 * (price[(g["p1"], "duel")] + price[(g["p2"], "duel")])
    L = [f"Prices from {n_ffa_logs} free-for-all logs and {n_duel_logs} of the 1,470 one-on-one logs (those in runs/).",
         "Mean logged price per answer (US cents):"]
    for p in FR.PLAYERS:
        L.append(f"  {FR.NAME[p]:7} free-for-all {100 * price.get((p, 'ffa'), float('nan')):.3f}   one-on-one {100 * price.get((p, 'duel'), float('nan')):.3f}"
                 + ("  (no one-on-one log on the laptop: free-for-all price used)" if price.get((p, "duel-missing")) else ""))
    L.append(f"Free-for-all: {sum(g['dollars'] for g in ffa) / len(ffa):.2f} dollars a game; one-on-one {sum(g['dollars'] for g in duels) / len(duels):.3f}.")
    L.append("")
    by_pair = defaultdict(list)
    for g in duels:
        by_pair[tuple(sorted((g["p1"], g["p2"])))].append(g)
    L.append(f"{'k a pair':>9}{'balanced 1-on-1: agree':>24}{'answers a set':>15}{'dollars a set':>15}{'free-for-all at those answers':>31}{'at those dollars':>18}")
    for k in KS:
        rnd = random.Random(1)
        ag, ans, dol = [], [], []
        for _ in range(DRAWS):
            A, B = [], []
            for pr, gs in by_pair.items():
                s = rnd.sample(gs, 2 * k)
                A += s[:k]
                B += s[k:]
            ag.append(agree((A, B), FR.order_duel))
            ans.append((sum(g["answers"] for g in A) + sum(g["answers"] for g in B)) / 2)
            dol.append((sum(g["dollars"] for g in A) + sum(g["dollars"] for g in B)) / 2)
        a_mean, d_mean = sum(ans) / DRAWS, sum(dol) / DRAWS
        out = []
        for key, budget in (("answers", a_mean), ("dollars", d_mean)):
            rnd2 = random.Random(1)
            vals = []
            for _ in range(DRAWS):
                s = halves_by(ffa, key, budget, rnd2)
                if s is not None:
                    vals.append(agree(s, FR.order_ffa))
            out.append(f"{100 * sum(vals) / len(vals):.0f}% ({len(vals)} draws)" if vals else "not enough games")
        L.append(f"{k:>9}{100 * sum(ag) / DRAWS:>23.0f}%{a_mean:>15.0f}{d_mean:>15.2f}{out[0]:>31}{out[1]:>18}")
    OUT.mkdir(exist_ok=True)
    (OUT / "rank_curves.txt").write_text("\n".join(L) + "\n")
    print("\n".join(L))


if __name__ == "__main__":
    main()
