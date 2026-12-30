"""Duel standoffs, why and with what result (free; no model; reads the logged duels; exploratory, 10 Nov 2026).

    nice -n 10 python3 -I results/2026-11-10-moments/tools/standoff_why.py      # from the repo root

Uses the standoff rule of results/2026-11-10-duel-replay/tools/standoffs.py: an exchange turn for a player is a turn whose
text says the opponent's bullet is coming and the player's own bullet "is in the same lane and should meet it first,
cancelling both". For each exchange turn: the answer (sideways out of the line, fires and stays in line, other), the plan
written with it, and what follows within 3 s (this answer and the next five): whether the player lost a life, whether
the opponent lost one, from the logged tank positions after each answer (a tank missing after an answer it started with).
Writes outputs/standoff_why.txt and outputs/standoff_plans.json (samples of plans per player and answer kind).
"""
import collections
import importlib.util
import json
import random
import re
from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
OUT = Path(__file__).resolve().parents[1] / "outputs"
spec = importlib.util.spec_from_file_location("standoffs_base", ROOT / "results/2026-11-10-duel-replay/tools/duel_fair_check.py")
dfc = importlib.util.module_from_spec(spec)
spec.loader.exec_module(dfc)
spec2 = importlib.util.spec_from_file_location("standoffs", ROOT / "results/2026-11-10-duel-replay/tools/standoffs.py")
MARK = "is in the same lane and should meet it first"
AXIS = {"from above": "vertical", "from below": "vertical", "from the left": "horizontal", "from the right": "horizontal"}
SIDEWAYS = {"vertical": {"left", "right"}, "horizontal": {"up", "down"}}
NAMES = {"opus": "Opus", "sol": "Sol", "sonnet": "Sonnet", "haiku": "Haiku", "luna": "Luna", "glm5": "GLM", "jev": "Jev"}
WINDOW = 6


def axis_of(text):
    i = text.find(MARK)
    head = text[max(0, text.rfind("The opponent's bullet is coming at you", 0, i)):i]
    return next((a for k, a in AXIS.items() if k in head), None)


def kind(decision, axis):
    move = decision.get("move")
    if axis and move in SIDEWAYS[axis]:
        return "sideways"
    if decision.get("fire"):
        return "stays"
    return "other"


games = dfc.select()
first = games[0]["recs"]
turn0 = next(r for r in first if r["type"] == "turn")
keys_after = sorted((turn0.get("after") or {}).keys())
stat = collections.defaultdict(collections.Counter)
plans = collections.defaultdict(lambda: collections.defaultdict(list))
for g in games:
    turns = [r for r in g["recs"] if r["type"] == "turn"]

    def alive(t, slot):
        a = t.get("after") or {}
        return bool(a.get("p1" if slot == 0 else "p2"))

    al = [[alive(t, 0), alive(t, 1)] for t in turns]
    died = [[i > 0 and al[i - 1][k] and not al[i][k] for k in (0, 1)] for i in range(len(turns))]
    for i, t in enumerate(turns):
        for slot, (rec, model) in enumerate(((t, g["p1"]), (t.get("p2") or {}, g["p2"]))):
            text = rec.get("prompt") or ""
            if MARK not in text:
                continue
            dec = rec.get("decision") or {}
            k = kind(dec, axis_of(text))
            name = NAMES.get(model, model)
            me_died = any(died[j][slot] for j in range(i, min(len(turns), i + WINDOW)))
            opp_died = any(died[j][1 - slot] for j in range(i, min(len(turns), i + WINDOW)))
            s = stat[name]
            s[k] += 1; s[k + "_me"] += me_died; s[k + "_opp"] += opp_died
            if len(plans[name][k]) < 300:
                plans[name][k].append({"plan": dec.get("plan") or "", "thinking": (dec.get("thinking") or "")[:700],
                                       "map": g["recs"][0].get("stage"), "me_died": me_died, "opp_died": opp_died})
lines = [f"Duel exchange turns (both bullets would cancel), {len(games)} duels; after-state keys {keys_after}",
         "within 3 s: share of turns after which the player lost a life (me) or the opponent did (opp)", ""]
for name in ["Opus", "Sol", "Sonnet", "Haiku", "Luna", "GLM", "Jev"]:
    s = stat[name]
    n = s["sideways"] + s["stays"] + s["other"]
    if not n:
        continue
    part = lambda k: f"{s[k] / n:4.0%} (me {s[k + '_me'] / s[k] if s[k] else 0:4.0%}, opp {s[k + '_opp'] / s[k] if s[k] else 0:4.0%})"
    lines.append(f"  {name:7} {n:5} turns: stays and fires {part('stays')}; sideways {part('sideways')}; other {part('other')}")
pooled = collections.Counter()
for s in stat.values():
    pooled.update(s)
lines.append("")
lines.append("Pooled over players: " + "; ".join(f"{k}: me {pooled[k + '_me'] / pooled[k]:.0%}, opp {pooled[k + '_opp'] / pooled[k]:.0%} (n {pooled[k]})"
                                              for k in ("stays", "sideways", "other") if pooled[k]))
words = {"cancel": r"cancel|meet", "advice/step out": r"step out|out of (?:the|its|this) line|sidestep|dodge", "eagle": r"eagle",
         "block/defend": r"block|defend|protect|guard|hold"}
lines.append("")
lines.append("Plan words on exchange turns (share of plans):")
for name in ["Opus", "Sol", "Sonnet", "Haiku", "Luna", "GLM"]:
    for k in ("stays", "sideways"):
        ps = [p["plan"] for p in plans[name][k]]
        if not ps:
            continue
        lines.append(f"  {name:7} {k:9} n={len(ps):3}: " + ", ".join(f"{w} {sum(bool(re.search(rx, p, re.I)) for p in ps) / len(ps):.0%}" for w, rx in words.items()))
OUT.mkdir(exist_ok=True)
(OUT / "standoff_why.txt").write_text("\n".join(lines) + "\n")
with open(OUT / "standoff_plans.json", "w") as f:
    json.dump(plans, f, indent=1)
print("\n".join(lines))
