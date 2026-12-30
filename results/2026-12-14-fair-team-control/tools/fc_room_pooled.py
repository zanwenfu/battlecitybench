"""Amendment 3, NOT PLANNED (added after the report, Tue 15 Dec 2026): a description of the three priority splits.
Free; reads the rows only.

    python3 -I fc_room_pooled.py

1. Each priority split's built-in gain on each counted variation (pr: 43-48 from Amendment 2, 49-50 from part B; pf and
   pfs: 49-54), in points.
2. The three splits pooled: each map's statistic is the mean of the three splits' mean gains on that map (each split
   over all its counted variations), so each split counts equally. The exact two-sided sign-flip test by map, and the
   interval of shifts it does not reject (every 0.1 point), as elsewhere in this folder.
"""
import json
import sys
from fractions import Fraction
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import fc_room as R  # noqa: E402

w = R.load_rows(HERE.parent / "counted/rows.jsonl")
for k, v in R.load_rows(HERE.parent / "room/rows.jsonl").items():
    if set(v) & set(w.get(k, {})):
        sys.exit(f"{k}: a game in both files")
    w.setdefault(k, {}).update(v)
VS = {"pr": tuple(range(43, 51)), "pf": tuple(range(49, 55)), "pfs": tuple(range(49, 55))}
out = {"by_variation": {c: {v: round(100 * float(sum(R.gain(w, c, "AB", m, v) for m in R.MAPS)) / 35, 1) for v in vs}
                        for c, vs in VS.items()}}
s = [sum(sum(R.gain(w, c, "AB", m, v) for v in vs) / len(vs) for c, vs in VS.items()) / 3 for m in R.MAPS]
est = 100 * float(sum(s)) / 35
UNIT = 144  # each map statistic is a whole number of 1/144 games


def p_at(tenths):
    vals = [(x - Fraction(tenths, 1000)) * UNIT * 1000 for x in s]
    assert all(v.denominator == 1 for v in vals)
    return R.exact_p([int(v) for v in vals])


kept = [j for j in range(int(est * 10) - 300, int(est * 10) + 301) if p_at(j) >= 0.05]
assert kept and all(j in kept for j in range(min(kept), max(kept) + 1))
out["pooled_three_splits"] = {"points": round(est, 1), "p": p_at(0), "inverted_95": [min(kept) / 10, max(kept) / 10],
                              "games_a_pairing": {c: 35 * len(vs) for c, vs in VS.items()}}
print(json.dumps(out, indent=1))
