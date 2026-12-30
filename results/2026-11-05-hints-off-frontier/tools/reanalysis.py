"""The hint study's claims re-tested, as the blind review of 2026-11-05 asked: can a small loss be ruled out, does the effect differ between models,
and does the 20-kill cap hide anything? Free: only results/paper/per_game.csv. The same 36 games for all four models; the map is the unit.
Run from the repo root: python results/2026-11-05-hints-off-frontier/tools/reanalysis.py [OUT.md]"""
import collections
import csv
import importlib.util
import random
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
spec = importlib.util.spec_from_file_location("cmp", ROOT / "results/2026-11-04-hints-off/tools/compare.py")
cmp = importlib.util.module_from_spec(spec)
spec.loader.exec_module(cmp)
rows = list(csv.DictReader(open(ROOT / "results/paper/per_game.csv")))
get = lambda t, p: {(int(r["map"]), int(r["variation"])): r for r in rows if r["table"] == t and r["player"] == p}
P = {"Opus": "Claude Opus 5.5", "Sol": "gpt-6.1-sol", "Luna": "gpt-6-luna", "Haiku": "Claude Haiku 5.5"}
W = {k: get("common105", v) for k, v in P.items()}  # with hints
N = {k: get("nohints", v) for k, v in P.items()}  # without
KEYS = sorted(N["Opus"])
assert len(KEYS) == 36 and all(set(KEYS) <= set(W[k]) and set(KEYS) <= set(N[k]) for k in P)
kills = lambda r: float(r["kills"])
won = lambda r: float(r["result"] == "won")
eagle = lambda r: float(r["result"] == "eagle")


def boot(groups, level=0.95, n=10_000):
    rng, maps = random.Random(0), sorted(groups)
    means = []
    for _ in range(n):
        vals = [v for m in (rng.choice(maps) for _ in maps) for v in groups[m]]
        means.append(sum(vals) / len(vals))
    means.sort()
    a = (1 - level) / 2
    return means[int(a * n)], means[int((1 - a) * n) - 1]


def diff(k, f):
    g = collections.defaultdict(list)
    for key in KEYS:
        g[key[0]].append(f(N[k][key]) - f(W[k][key]))
    return g


def contrast(a, b, f, scale=1):
    """Mean effect of group a minus mean effect of group b, game by game."""
    g = collections.defaultdict(list)
    for key in KEYS:
        ea = sum(f(N[k][key]) - f(W[k][key]) for k in a) / len(a)
        eb = sum(f(N[k][key]) - f(W[k][key]) for k in b) / len(b)
        g[key[0]].append(ea - eb)
    lo, hi = boot(g)
    # Whole numbers for the exact test: multiply by the common denominator of the two group sizes.
    p = cmp.sign_flip([sum(v) * len(a) * len(b) for v in g.values()])
    return sum(map(sum, g.values())) / len(KEYS), lo, hi, p


L = ["# The hint study re-tested (the same 36 games for all four models)", "",
     "Without hints minus with hints. Intervals resample the 12 maps. No model was called.", "",
     "## 1. Can a small loss be ruled out?", "",
     "A loss is ruled out at a margin when the whole 90% interval stays above minus that margin (the usual equivalence test). The margins are stated here, "
     "not chosen in advance, so read them as a description.", "",
     "| Model | Kills, difference | 90% interval | Within 1 kill? | Within 2 kills? | Within 3 kills? |", "|---|---|---|---|---|---|"]
for k in P:
    g = diff(k, kills)
    d = sum(map(sum, g.values())) / len(KEYS)
    lo, hi = boot(g, 0.90)
    L.append(f"| {k} | {d:+.2f} | {lo:+.2f} to {hi:+.2f} | " + " | ".join("yes" if lo > -m and hi < m else "no" for m in (1, 2, 3)) + " |")
L += ["", "## 2. Does the effect differ between models?", "", "| Comparison | Measure | Difference | 95% interval | Exact p |", "|---|---|---|---|---|"]
for name, a, b in (("Weak (Haiku, Luna) minus strong (Opus, Sol)", ["Haiku", "Luna"], ["Opus", "Sol"]),
                   ("Haiku minus the other three", ["Haiku"], ["Opus", "Sol", "Luna"]),
                   ("Luna minus Sol", ["Luna"], ["Sol"])):
    for label, f in (("kills", kills), ("wins", won), ("eagle lost", eagle)):
        d, lo, hi, p = contrast(a, b, f)
        L.append(f"| {name} | {label} | {d:+.2f} | {lo:+.2f} to {hi:+.2f} | {p:.3f} |")
L += ["", "## 3. Does the 20-kill cap hide anything?", "",
      "| Model | Games at 20 kills, with | without | Won under both prompts | Seconds to win, with | without |", "|---|---|---|---|---|---|"]
for k in P:
    both = [key for key in KEYS if won(W[k][key]) and won(N[k][key])]
    t = lambda d: sum(float(d[key]["game_seconds"]) for key in both) / len(both) if both else float("nan")
    L.append(f"| {k} | {sum(kills(W[k][key]) >= 20 for key in KEYS)} | {sum(kills(N[k][key]) >= 20 for key in KEYS)} | {len(both)} | {t(W[k]):.1f} | {t(N[k]):.1f} |".replace("nan", "-"))
L += ["", "## 4. All four together", ""]
for label, f in (("kills", kills), ("wins", won), ("eagle lost", eagle)):
    g = collections.defaultdict(list)
    for key in KEYS:
        g[key[0]].append(sum(f(N[k][key]) - f(W[k][key]) for k in P) / 4)
    lo, hi = boot(g)
    p = cmp.sign_flip([sum(v) * 4 for v in g.values()])
    L.append(f"- **{label}:** {sum(map(sum, g.values())) / 36:+.3f} a game (95% interval {lo:+.3f} to {hi:+.3f}), exact p {p:.3f}.")
text = "\n".join(L) + "\n"
if len(sys.argv) > 1:
    Path(sys.argv[1]).write_text(text)
print(text)
