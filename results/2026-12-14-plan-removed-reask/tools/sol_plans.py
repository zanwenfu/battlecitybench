"""Exploratory, added after the planned tests (the user's yes, Mon 14 Dec 2026, about 10:43 pm ET): does Sol use the
teammate's messages in ways other than staying put? From the saved answers only (no model call):
  1. the share of plans that mention the teammate or its messages, by version (A0 real messages, N0 content-free, D0 none);
  2. how often the chosen action (move and fire) differs from the no-channel answer at the same moment: A0 against D0,
     and N0 against D0. Both include the model's own randomness equally, so their difference is what the real words add.
Haiku's answers at the same moments are shown beside. Run from the folder: python3 -I tools/sol_plans.py
"""
import json, math, re
from pathlib import Path
O = Path("outputs")
TEAM = re.compile(r"\b(teammate|partner|ally|team ?mate|your (message|request|call)|you (said|asked|told)|message|asked me|requested|as (requested|asked))\b", re.I)


def load(prefix):
    a = {}
    for f in sorted(O.glob(prefix + "*.jsonl")):
        for r in map(json.loads, filter(str.strip, f.read_text().splitlines())):
            if not r.get("error"):
                a[(r["id"], r["version"])] = r
    return a


def mcnemar(b, c):
    n = b + c
    if n == 0:
        return 1.0
    k = min(b, c)
    return min(1.0, 2 * sum(math.comb(n, i) for i in range(k + 1)) / 2 ** n)


for name, prefix in (("Sol", "answers_sol_"), ("Haiku", "answers_b")):
    a = load(prefix) if name == "Sol" else {**load("answers_sample"), **load("answers_b")}
    ids = sorted({i for i, v in a if v == "A0"})
    print(f"{name}: {len(ids)} moments")
    for v in ("A0", "N0", "D0"):
        sel = [a[(i, v)] for i in ids if (i, v) in a]
        m = sum(bool(TEAM.search(r.get("plan") or "")) for r in sel)
        print(f"  plans mentioning the teammate or its messages, {v}: {m} of {len(sel)} ({100 * m / len(sel):.1f}%)")
    act = lambda r: (r["move"], bool(r.get("fire")))  # noqa: E731
    both = [i for i in ids if all((i, v) in a for v in ("A0", "N0", "D0"))]
    dA = [act(a[(i, "A0")]) != act(a[(i, "D0")]) for i in both]
    dN = [act(a[(i, "N0")]) != act(a[(i, "D0")]) for i in both]
    b = sum(x and not y for x, y in zip(dA, dN))
    c = sum(y and not x for x, y in zip(dA, dN))
    print(f"  action differs from no channel: real messages {sum(dA)} of {len(both)} ({100 * sum(dA) / len(both):.1f}%), "
          f"content-free text {sum(dN)} ({100 * sum(dN) / len(both):.1f}%); difference {100 * (sum(dA) - sum(dN)) / len(both):+.1f} "
          f"points, exact McNemar p {mcnemar(b, c):.3f}")
