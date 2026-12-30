"""The limited-bullets rule on scripts alone: kills, wins, bullets used and game length per script and bullet count,
each against the same script's normal game and the thrifty script against the careful one, paired by map (no model).

    python results/2026-11-08-limited-bullets/tools/summarize.py     # writes results/2026-11-08-limited-bullets/scripts.md

Games: every map x variations 1-3, from per-game/<policy>-<ammo>.jsonl (tools/play_ammo.py); version 2 of the rule (one
bullet an answer, prompt 1.2-ammo2) from per-game/<policy>-<ammo>-once.jsonl, when they exist. Ranges resample maps
(each map's 3 games averaged), 10,000 draws, seed 1; "clear" when the 95% range leaves out zero. The gates are those of
research_notes/analysis_plan_new_rules_2026-11-06.md, section 2.
"""
from __future__ import annotations

import json
import random
from pathlib import Path

HERE = Path(__file__).resolve().parents[1]
POLICIES = ("turret", "hint-safe", "thrifty")
AMMOS = ("none", "20", "30", "45", "60")
NAMES = {"turret": "Turret (fires every answer, never moves)", "hint-safe": "Careful hint follower (fires when idle)",
         "thrifty": "Thrifty (careful, fires only at targets)"}
DRAWS = 10_000

ONCE = all((HERE / f"per-game/{p}-{a}-once.jsonl").exists() for p in POLICIES for a in AMMOS[1:])
CELLS = AMMOS + (tuple(f"{a}-once" for a in AMMOS[1:]) if ONCE else ())
games = {(p, a): {(r["stage"], r["seed"]): r for r in map(json.loads, (HERE / f"per-game/{p}-{a}.jsonl").read_text().splitlines())}
         for p in POLICIES for a in CELLS}
keys = sorted(games[("turret", "none")])
assert len(keys) == 105 and all(sorted(g) == keys for g in games.values())
maps = sorted({m for m, _ in keys})


def label(a):
    return "no limit" if a == "none" else a.replace("-once", ", one an answer")


def used(r):
    return None if r["ammo"] is None else r["ammo"] - r["bullets_left"]


def paired(a, b, field="kills"):
    """Mean of a minus b over the games, and its 95% range resampling maps."""
    per_map = [sum(a[k][field] - b[k][field] for k in keys if k[0] == m) / sum(k[0] == m for k in keys) for m in maps]
    rng = random.Random(1)
    draws = sorted(sum(rng.choice(per_map) for _ in per_map) / len(per_map) for _ in range(DRAWS))
    lo, hi = draws[int(0.025 * DRAWS)], draws[int(0.975 * DRAWS) - 1]
    return f"{sum(per_map) / len(per_map):+.2f} ({lo:+.2f} to {hi:+.2f}){' clear' if lo > 0 or hi < 0 else ''}"


L = ["# The limited-bullets rule on scripts alone", "",
     "Built by `tools/summarize.py` from `per-game/` (1,575 games: 3 scripts x the normal game and 4 bullet counts x every map x "
     "practice variations 1-3; turn mode, 0.5 s a turn, 180 s, hints on; prompt 1.2-ammo with the rule, v1.2 without). "
     "Every game replays exactly (`cluster/replay.txt`). Ranges resample maps, 10,000 draws, seed 1.", "",
     "## Each script at each bullet count", "",
     "| Script | Bullets | Kills a game | Wins | Ran out | Bullets used a game | Kills per bullet | Game seconds | Against its normal game (kills, 95% by map) |",
     "|---|---|---|---|---|---|---|---|---|"]
for p in POLICIES:
    for a in CELLS:
        g = list(games[(p, a)].values())
        kills = sum(r["kills"] for r in g)
        u = [used(r) for r in g]
        shots = "" if a == "none" else f"{sum(u) / len(g):.1f}"
        kpb = "" if a == "none" else f"{kills / sum(u):.3f}"
        vs = "" if a == "none" else paired(games[(p, a)], games[(p, "none")])
        L.append(f"| {NAMES[p]} | {label(a)} | {kills / len(g):.2f} | {sum(r['result'] == 'won' for r in g)} | "
                 f"{sum(r['result'] == 'ammo' for r in g)} | {shots} | {kpb} | {sum(r['game_seconds'] for r in g) / len(g):.1f} | {vs} |")
L += ["", "## Thrifty minus the careful hint follower (kills, 95% by map)", "",
      "The pass mark (gate 5): under the rule, the script that uses it beats the one that ignores it, clear of zero. Gate 6 "
      "(the habit is right in the normal game, wrong under the rule): no clear gap without the limit. Gate 7 (the hints can't "
      "do the adapting): the careful hint follower, which follows every hint, gains nothing from them under the rule; it falls "
      "as far as the turret.", "",
      "| Bullets | Thrifty minus careful | Careful minus turret |", "|---|---|---|"]
for a in CELLS:
    L.append(f"| {label(a)} | {paired(games[('thrifty', a)], games[('hint-safe', a)])} | "
             f"{paired(games[('hint-safe', a)], games[('turret', a)])} |")
L += ["", "Bullets fired in the normal game, models and scripts: `shots.md` (`tools/shots.py`)."]
(HERE / "scripts.md").write_text("\n".join(L) + "\n")
print("\n".join(L))
