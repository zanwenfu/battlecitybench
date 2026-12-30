"""Recompute Holm's correction over the 42 planned and held-out tests listed in review2-checks, and compare it with
the Holm values listed there (7 Dec 2026; copied here from a scratch folder after the fresh-reader check).

    nice -n 10 python3 -I tools/holm_check.py \
        ${BCB_REPO}/results/2026-11-16-review2-checks/outputs/review2_checks.txt \
        > outputs/holm_check.txt
"""
import re, sys
lines = open(sys.argv[1]).read().splitlines()
rows = []
for ln in lines:
    m = re.match(r"\s{3}(\S.*?)\s{2,}.*?\s([0-9.]+(?:e-?\d+)?)\s+([0-9.]+)\s+([0-9.]+)\s+(sign-flip|normal|label swap|Fisher)", ln)
    if m:
        rows.append((m.group(1).strip(), float(m.group(2)), float(m.group(3)), float(m.group(4))))
print(len(rows), "rows parsed")
n = len(rows)
order = sorted(range(n), key=lambda i: rows[i][1])
adj = [0]*n; run = 0
for k, i in enumerate(order):
    run = max(run, min(1.0, (n-k)*rows[i][1])); adj[i] = run
bad = 0
for i, r in enumerate(rows):
    if abs(adj[i]-r[2]) > 0.02 and not (adj[i] < 0.001 and r[2] < 0.001):
        bad += 1; print("DIFF", r[0], r[1], "file Holm", r[2], "recomputed", round(adj[i],4))
print("Holm < 0.05:", sum(a < 0.05 for a in adj), "; rows differing by >0.02:", bad)
