"""Check 3 of research_notes/group_checks_plan_2026-11-14.md: two tanks on one enemy (free; turn texts only).

    python3 -I results/2026-11-14-group-checks/tools/two_on_one.py CAREFUL_DIR HEED_DIR     # repo root

Team games (Haiku x2, Jev x2, careful and heeding script teams; maps 1-35, variation 6). For every turn and every enemy
at least one teammate goes for (group_text.target): is that enemy gone from ENEMIES ON THE FIELD in P1's text within
the next two answers (1 s)? Enemy letters are never reused, so gone means destroyed. Turns within two answers of the
game's end are left out. Both-go-for against only-one-goes-for, per team; interval: maps resampled (10,000 draws, seed 1).
Writes results/2026-11-14-group-checks/outputs/two_on_one.txt.
"""
import importlib.util
import random
import re
import sys
from collections import defaultdict
from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
OUT = Path(__file__).resolve().parents[1] / "outputs"
spec = importlib.util.spec_from_file_location("team_more", ROOT / "results/2026-11-14-team-fixes/tools/team_more.py")
TM = importlib.util.module_from_spec(spec)
spec.loader.exec_module(TM)
GT = TM.GT
FIELD = re.compile(r"^\s+([A-Z]+): \w+, \d+ hp, row", re.M)


def on_field(text):
    lines = GT.section(text or "", "ENEMIES ON THE FIELD")
    return {m.group(1) for line in lines if (m := FIELD.match(line))}


def boot(groups, fn, n=10_000):
    keys = sorted(groups)
    rnd = random.Random(1)
    xs = sorted(v for v in (fn([groups[keys[rnd.randrange(len(keys))]] for _ in keys]) for _ in range(n)) if v is not None)
    return xs[int(0.025 * len(xs))], xs[int(0.975 * len(xs)) - 1]


def main(careful, heed):
    teams = {"Haiku x2": None, "Jev x2": None, "script x2 (careful)": careful, "script x2 (heeding)": heed}
    L = ["Two tanks on one enemy: is the enemy destroyed within 1 s (two answers)? Team games, 35 a team.", "",
         f"{'team':22}{'both go for it':>22}{'only one goes for it':>24}{'difference (95%)':>26}"]
    for label, folder in teams.items():
        G = defaultdict(lambda: defaultdict(float))
        for m, turns in TM.games(label if folder is None else "script", folder):
            fields = [on_field(t.get("prompt")) for t in turns]
            for i, t in enumerate(turns[:-2]):
                t1 = GT.target(t.get("prompt"), t.get("decision"))
                t2 = GT.target(t["p2"].get("prompt"), t["p2"].get("decision"))
                for e in {x for x in (t1, t2) if x}:
                    if e not in fields[i]:
                        continue
                    gone = e not in fields[i + 1] or e not in fields[i + 2]
                    k = "both" if t1 == t2 else "one"
                    G[m][k] += 1
                    G[m][k + " gone"] += gone
        gs = list(G.values())
        rate = lambda gs, k: 100 * sum(g[k + " gone"] for g in gs) / sum(g[k] for g in gs) if sum(g[k] for g in gs) else None  # noqa: E731
        diff = lambda gs: None if rate(gs, "both") is None or rate(gs, "one") is None else rate(gs, "both") - rate(gs, "one")  # noqa: E731
        lo, hi = boot(G, diff)
        nb, no = int(sum(g["both"] for g in gs)), int(sum(g["one"] for g in gs))
        rb, ro = rate(gs, "both"), rate(gs, "one")
        cb, co, cd = f"{rb:.1f}% of {nb}", f"{ro:.1f}% of {no}", f"{diff(gs):+.1f} ({lo:+.1f} to {hi:+.1f})"
        L.append(f"{label:22}{cb:>22}{co:>24}{cd:>26}")
    OUT.mkdir(exist_ok=True)
    (OUT / "two_on_one.txt").write_text("\n".join(L) + "\n")
    print("\n".join(L))


if __name__ == "__main__":
    main(*sys.argv[1:3])
