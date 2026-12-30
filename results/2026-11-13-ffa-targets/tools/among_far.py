"""Follow-up chosen after the first output was seen (exploratory). C2 and C3 compare with 1/number offered, which ignores
that players pick the nearest 87% of the time. Here only the moments where the player did NOT pick the nearest, with
at least two other targets: is the leader (or the tank closest to elimination) picked more often than the other
non-nearest targets, i.e. more than 1/(number offered - 1)?

    python3 -I results/2026-11-13-ffa-targets/tools/among_far.py > outputs/among_far.txt
"""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import ffa_targets as F  # noqa: E402


def main():
    names = F.counted()
    M, found = [], set()
    for gname, text in F.sources(set(names)):
        if gname in found:
            continue
        found.add(gname)
        for l in text.splitlines():
            r = F.json.loads(l)
            if r.get("type") != "turn" or not r.get("prompt"):
                continue
            m = F.moment(r["prompt"], r.get("decision") or {})
            if m and m["chosen"] is not None and m["chosen"] != m["nearest"] and m["n"] >= 3:
                M.append(dict(m, game=gname))
    print(f"Moments where the player picked a target other than the nearest, with three or more offered: {len(M)}")
    for label, k in (("the leader", "leader"), ("the tank closest to elimination", "weakest")):
        rs = [r for r in M if r[k] is not None and r[k] != r["nearest"]]
        if not rs:
            print(f"  {label}: no moments")
            continue
        share = lambda xs: 100 * sum(x["chosen"] == x[k] for x in xs) / len(xs) - 100 * sum(1 / (x["n"] - 1) for x in xs) / len(xs)
        lo, hi = F.boot(rs, share)
        print(f"  {label} (not the nearest): picked in {100 * sum(r['chosen'] == r[k] for r in rs) / len(rs):.1f}% of {len(rs)}; "
              f"chance among the non-nearest {100 * sum(1 / (r['n'] - 1) for r in rs) / len(rs):.1f}%; difference {share(rs):+.1f} ({lo:+.1f} to {hi:+.1f})")


if __name__ == "__main__":
    main()
