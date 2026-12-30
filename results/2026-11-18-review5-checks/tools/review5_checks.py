"""Checks asked for by the fifth blind review of the workshop paper (18 Nov 2026; free; saved records only, no game is
played and no model is called). Review: research_notes/blind_review_2026-11-18-paper5/review_senior.md.

    python3 -I results/2026-11-18-review5-checks/tools/review5_checks.py [OUT]      # repo root

1. The miscount at the re-asked moments (review m6): at how many of the 385 moments the talk game's own text (version A)
   shows enemy counts that do not sum to 20, and the main re-ask contrasts with those moments left out (points of staying
   put, maps resampled 10,000 times, seed 1).
2. Games needed as functions of an assumed effect (review M3), by a normal approximation:
   - team comparisons of wins over paired games: the standard errors of the paper's paired comparisons over 105 games run
     from 4.4 to 6.6 points (interval width / 3.92); the smallest difference n games detect with 80% power at a two-sided
     5% level is 2.80 x SE x sqrt(105 / n), and the games needed for a difference d are 105 x (2.80 x SE / d)^2;
   - head-to-head pairs: two arenas name the same leader in 95% of cases when each names the right one about 97.4% of the
     time (z = 1.94); for a true edge p a game, an arena of n games does so when n = deff x (1.94 x sqrt(p(1-p)) /
     (p - 0.5))^2, with the design effect deff = 1 + rho for the two games of a map, rho from the paper's 63% (same agent
     wins both sides of a map in the close pairs) against 54% if independent.
"""
import json
import lzma
import math
import random
import re
import sys
from collections import defaultdict
from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
R = ROOT / "results"
FIRST = R / "2026-11-16-talk-probes" / "outputs"
SECOND = R / "2026-11-16-listening-probes" / "outputs"
THIRD = R / "2026-11-17-authorship-probes" / "outputs"
FOURTH = R / "2026-11-17-content-probes" / "outputs"
STAGE = re.compile(r"Enemy tanks: (\d+) of 20 destroyed \(.*?\); (\d+) on the field(?: and (\d+) appearing)?; (\d+) still\s+to come")


def boot(maps, fn, n=10_000, seed=1):
    rnd = random.Random(seed)
    xs = sorted(fn([maps[rnd.randrange(len(maps))] for _ in maps]) for _ in range(n))
    return xs[int(0.025 * n)], xs[int(0.975 * n) - 1]


def main(out=None):
    L = []
    moments = {r["id"]: r for r in map(json.loads, open(FIRST / "moments.jsonl"))}
    with lzma.open(FIRST / "prompts.jsonl.xz", "rt", encoding="utf-8") as f:
        f.readline()
        prompts = {r["id"]: r["user"] for r in map(json.loads, f) if r["version"] == "A"}
    bad = set()
    for i, text in prompts.items():
        m = STAGE.search(" ".join(text.split()))
        assert m, i
        if sum(int(x or 0) for x in m.groups()) != 20:
            bad.add(i)
    ans = {}
    for folder in (FIRST, SECOND, THIRD, FOURTH):
        for name in ("answers_sample.jsonl", "answers_b1.jsonl", "answers_b2.jsonl", "answers_b3.jsonl"):
            for line in open(folder / name):
                if line.strip():
                    r = json.loads(line)
                    ans.setdefault((r["id"], r["version"]), r)
    ok = lambda i, v: (i, v) in ans and not ans[(i, v)].get("error") and ans[(i, v)].get("move") is not None  # noqa: E731
    stay = lambda i, v: int(ans[(i, v)]["move"] == "stop")  # noqa: E731
    L.append(f"1. The miscount at the re-asked moments: {len(bad)} of {len(prompts)} moments ({100 * len(bad) / len(prompts):.1f}%) "
             "show enemy counts that do not sum to 20.")
    L.append("   Contrast (points of staying put)            all 385 moments            without them")
    for x, y in (("A", "D"), ("A", "F"), ("F", "D"), ("A", "N"), ("N", "F"), ("A", "S"), ("A", "C"), ("C", "L")):
        cells = []
        for keep in (lambda i: True, lambda i: i not in bad):
            ids = [i for i in moments if keep(i) and ok(i, x) and ok(i, y)]
            by_map = defaultdict(list)
            for i in ids:
                by_map[moments[i]["map"]].append(stay(i, x) - stay(i, y))
            maps = sorted(by_map)
            f = lambda ms: 100 * sum(sum(by_map[m]) for m in ms) / sum(len(by_map[m]) for m in ms)  # noqa: E731
            lo, hi = boot(maps, f)
            cells.append(f"{f(maps):+5.1f} ({lo:+.1f} to {hi:+.1f}), n={len(ids)}")
        L.append(f"   {x} - {y}{'':40}{cells[0]:28}{cells[1]}")

    L += ["", "2. Games needed as functions of an assumed effect (normal approximation):", "   Team comparisons of wins, paired games (SE over 105 games from 4.4 to 6.6 points):"]
    for n in (35, 105, 210):
        L.append(f"     smallest difference detected (80% power) at {n:3d} games: {2.8 * 4.4 * math.sqrt(105 / n):4.1f} to {2.8 * 6.6 * math.sqrt(105 / n):4.1f} points")
    for d in (5, 7, 10, 12, 15):
        L.append(f"     games needed for a true difference of {d:2d} points: {105 * (2.8 * 4.4 / d) ** 2:5,.0f} to {105 * (2.8 * 6.6 / d) ** 2:5,.0f}")
    same, indep = 0.63, 0.54
    q = 0.5 * (1 + math.sqrt(2 * indep - 1))  # the edge a game at which two independent games share a winner 54% of the time
    rho = (same - indep) / (2 * q * (1 - q))
    deff = 1 + rho
    L.append(f"   Head-to-head pairs: rho = {rho:.2f} for the two games of a map (edge {q:.2f} implied by 54%), design effect {deff:.2f}:")
    for p in (0.55, 0.60, 0.65, 0.70):
        n = deff * (1.94 * math.sqrt(p * (1 - p)) / (p - 0.5)) ** 2
        L.append(f"     a true edge of {100 * p:.0f}% a game: about {n:5,.0f} games for two arenas to agree 95% of the time")
    text = "\n".join(L) + "\n"
    print(text)
    if out:
        Path(out).parent.mkdir(parents=True, exist_ok=True)
        Path(out).write_text(text)


if __name__ == "__main__":
    main(*sys.argv[1:])
