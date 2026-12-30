"""Head-on standoffs in the eagle duels: how often both tanks keep firing at each other along one line, where their
bullets cancel (free: reads the logged turn text and answers, no replay, no model; exploratory; asked by the user on
10 Nov 2026 after watching a duel in the viewer).

    nice -n 10 python3 results/2026-11-10-duel-replay/tools/standoffs.py      # from the repo root; under a minute

A turn is an exchange for a player when its turn text says that an opponent's bullet is coming at it and its own
bullet "is in the same lane and should meet it first, cancelling both" (the engine's own prediction). A standoff turn
is a turn that is an exchange for both players at once. The duel rules advise (point 3 of HOW TO PLAY WELL): "Don't
wait in such a standoff: step out of its line". For each exchange turn of a player, its answer is sorted as: a drive
sideways (out of the line), firing without leaving the line (staying, turning in place, or driving along the line),
or another answer. The same 1,470 duels as the paper's Table V1c (duel_fair_check.py's selection). Writes
outputs/standoffs.txt.
"""
import collections
import importlib.util
from pathlib import Path

HERE = Path(__file__).resolve().parent
OUT = HERE.parent / "outputs"
spec = importlib.util.spec_from_file_location("duel_fair_check", HERE / "duel_fair_check.py")
dfc = importlib.util.module_from_spec(spec)
spec.loader.exec_module(dfc)

MARK = "is in the same lane and should meet it first"
AXIS = {"from above": "vertical", "from below": "vertical", "from the left": "horizontal", "from the right": "horizontal"}
SIDEWAYS = {"vertical": {"left", "right"}, "horizontal": {"up", "down"}}
NAMES = {"opus": "Opus", "sol": "Sol", "sonnet": "Sonnet", "haiku": "Haiku", "luna": "Luna", "glm5": "GLM", "jev": "Jev"}


def axis_of(text):
    i = text.find(MARK)
    head = text[max(0, text.rfind("The opponent's bullet is coming at you", 0, i)):i]
    return next((a for k, a in AXIS.items() if k in head), None)


def kind(decision, axis):
    move = decision.get("move")
    if axis and move in SIDEWAYS[axis]:
        return "sideways"
    if decision.get("fire"):
        return "fires, stays in line"
    return "other"


games = dfc.select()
per_model = collections.defaultdict(collections.Counter)
longest = []
with_standoff = collections.Counter()
for g in games:
    turns = [r for r in g["recs"] if r["type"] == "turn"]
    run, best = 0, 0
    for t in turns:
        mine, theirs = t.get("prompt") or "", (t.get("p2") or {}).get("prompt") or ""
        ex1, ex2 = MARK in mine, MARK in theirs
        if ex1:
            per_model[g["p1"]][kind(t["decision"], axis_of(mine))] += 1
        if ex2:
            per_model[g["p2"]][kind(t["p2"]["decision"], axis_of(theirs))] += 1
        run = run + 1 if ex1 and ex2 else 0
        best = max(best, run)
    longest.append((best, g))
    for m in (g["p1"], g["p2"]):
        with_standoff[m] += best >= 1

lines = [f"Head-on standoffs in the {len(games)} eagle duels (both players' turn text says their bullets will cancel)."]
for k in (1, 4, 10):
    lines.append(f"  Duels with a standoff of at least {k} turn(s) in a row ({k / 2:g} s of game time): "
                 f"{sum(b >= k for b, _ in longest)}")
b, g = max(longest, key=lambda x: x[0])
lines.append(f"  Longest: {b} turns in a row ({b / 2:g} s), {NAMES.get(g['p1'], g['p1'])} against {NAMES.get(g['p2'], g['p2'])}, "
             f"map {g['recs'][0]['stage']}, result {g['result']}.")
lines.append("  Every duel with a standoff of at least 4 turns in a row:")
for b_, g_ in sorted(longest, key=lambda x: -x[0]):
    if b_ >= 4:
        lines.append(f"    {b_:3} turns: {NAMES.get(g_['p1'], g_['p1'])} (first player) against {NAMES.get(g_['p2'], g_['p2'])}, "
                     f"map {g_['recs'][0]['stage']}, result {g_['result']}")
pairs = collections.Counter(" and ".join(sorted((NAMES.get(g_['p1']), NAMES.get(g_['p2'])))) for b_, g_ in longest if b_ >= 1)
lines.append("  Duels with any standoff turn, by pair: " + "; ".join(f"{k} {v}" for k, v in pairs.most_common()))
lines.append("")
lines.append("Each player's answers on its exchange turns (its bullet and the opponent's will cancel):")
for m, c in sorted(per_model.items(), key=lambda x: -sum(x[1].values())):
    n = sum(c.values())
    lines.append(f"  {NAMES.get(m, m):7} {n:5} turns: sideways out of the line {c['sideways'] / n:5.0%}, fires and stays in line "
                 f"{c['fires, stays in line'] / n:5.0%}, other {c['other'] / n:5.0%}")
OUT.mkdir(exist_ok=True)
(OUT / "standoffs.txt").write_text("\n".join(lines) + "\n")
print("\n".join(lines))
