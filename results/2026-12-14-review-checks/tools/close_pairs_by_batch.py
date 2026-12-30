"""A reviewer's question: are the close-pair reversals also found in games played after the close pairs were defined?
Splits each close pair's decided duels by the batch they were played in: the first 700 games (analysed 4 Nov,
results/2026-11-04-duel-diagnosis/per_game.csv) and the 770 later ones (analysed 12 Nov,
results/2026-11-12-duels-unseen/outputs/diag_new.jsonl), the same two files and names as
results/2026-11-15-review-checks/tools/review_checks.py. Run from results/: python3 -I 2026-12-14-review-checks/tools/close_pairs_by_batch.py
"""
import csv, json, math
keys = [("opus", "opus"), ("sol", "sol"), ("sonnet", "sonnet"), ("haiku", "haiku"), ("luna", "luna"), ("glm", "glm5"), ("jev", "jev")]
norm = lambda x: next(v for k, v in keys if k in x.strip().lower())  # noqa: E731
A = [(norm(r["p1"]), norm(r["p2"]), r["result"]) for r in csv.DictReader(open("2026-11-04-duel-diagnosis/per_game.csv"))]
B = [(norm(r["p1"]), norm(r["p2"]), r["result"]) for r in map(json.loads, open("2026-11-12-duels-unseen/outputs/diag_new.jsonl"))]
assert (len(A), len(B)) == (700, 770)
for a, b in [("sol", "opus"), ("luna", "sonnet"), ("luna", "haiku"), ("sonnet", "haiku")]:
    for name, G in (("first 700 games", A), ("later 770 games", B)):
        w = {x: sum(1 for p1, p2, r in G if {p1, p2} == {a, b} and ((r == "p1" and p1 == x) or (r == "p2" and p2 == x))) for x in (a, b)}
        n = w[a] + w[b]
        pk = [math.comb(n, i) / 2 ** n for i in range(n + 1)]
        p = min(1.0, sum(x for x in pk if x <= pk[w[a]] + 1e-12)) if n else float("nan")
        print(f"{a} vs {b} | {name}: {a} {w[a]} - {w[b]} {b} | exact two-sided p {p:.3f}")
