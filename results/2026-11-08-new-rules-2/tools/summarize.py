"""The two new rules on scripts alone: each script with its rule on and off, and the script that adapts against the one
that keeps the habit, paired by map (no model).

    python results/2026-11-08-new-rules-2/tools/summarize.py     # writes results/2026-11-08-new-rules-2/scripts.md

Games (tools/play_rules.py): per-game-v6/<policy>-<rule>.jsonl, the 12 test maps x variation 6 (the models' own games);
per-game/<policy>-<rule>.jsonl, every map x practice variations 1-3. Ranges resample maps (each map's games averaged),
10,000 draws, seed 1; "clear" when the 95% range leaves out zero. A rule passes when the adapting script beats the habit
clearly under it, and not clearly without it.
"""
from __future__ import annotations

import json
import random
from pathlib import Path

HERE = Path(__file__).resolve().parents[1]
DRAWS = 10_000
RULES = {
    "still": ("Standing still costs a life (prompt 1.2-still)", "mover", ("hint-safe",)),
    "hurt": ("Power-ups hurt (prompt 1.2-hurt)", "avoider", ("chaser", "taker")),
}
NAMES = {
    "hint-safe": "Careful hint follower (stands still unless a hint sends it somewhere)",
    "mover": "Mover (the same, but drives 1 cell after 4 answers in a row in place)",
    "chaser": "Chaser (goes for every power-up, ahead of shots)",
    "taker": "Taker (takes power-ups when no shot or firing spot is offered)",
    "avoider": "Avoider (never goes for one, and stops short of one)",
}
SETS = {"per-game-v6": "The 12 test maps x variation 6 (the models' games)",
        "per-game": "Every map x practice variations 1-3"}


def load(folder: str, policy: str, rule: str):
    path = HERE / folder / f"{policy}-{rule}.jsonl"
    if not path.exists():
        return None
    return {(r["stage"], r["seed"]): r for r in map(json.loads, path.read_text().splitlines())}


def paired(a, b, field="kills"):
    """Mean of a minus b, and its 95% range resampling maps; (text, clear above zero)."""
    keys = sorted(a)
    assert sorted(b) == keys
    maps = sorted({m for m, _ in keys})
    per_map = [sum(a[k][field] - b[k][field] for k in keys if k[0] == m) / sum(k[0] == m for k in keys) for m in maps]
    rng = random.Random(1)
    draws = sorted(sum(rng.choice(per_map) for _ in per_map) / len(per_map) for _ in range(DRAWS))
    lo, hi = draws[int(0.025 * DRAWS)], draws[int(0.975 * DRAWS) - 1]
    clear = lo > 0 or hi < 0
    return f"{sum(per_map) / len(per_map):+.2f} ({lo:+.2f} to {hi:+.2f}){' clear' if clear else ''}", lo > 0


def mean(games, field):
    values = [g[field] for g in games.values()]
    return sum(values) / len(values)


L = ["# The two new rules on scripts alone", "",
     "Built by `tools/summarize.py` from the per-game files of `tools/play_rules.py` (turn mode, 0.5 s a turn, 180 s, hints "
     "on, one player; prompt 1.2-still or 1.2-hurt with the rule, v1.2 without). Every game replays exactly "
     "(`replay.txt` in each folder). Ranges resample maps, 10,000 draws, seed 1; \"clear\" when the 95% range leaves out "
     "zero. Kills a game is the measure, as in the limited-bullets test.", ""]
verdicts = []
for folder, title in SETS.items():
    if load(folder, "hint-safe", "still") is None:
        continue
    L += [f"## {title}", ""]
    for rule, (rule_name, adapter, habits) in RULES.items():
        policies = (*habits, adapter)
        g = {(p, c): load(folder, p, c) for p in policies for c in (rule, "none")}
        n = len(g[(adapter, rule)])
        L += [f"### {rule_name}", "",
              f"{n} games a row. Lives lost counts every death (3 end the game); rule deaths are the ones the rule caused.", "",
              "| Script | Rule | Kills a game | Wins | Lives lost | Rule deaths | Ended out of lives | Game seconds | Answers not driving | Rule minus normal (kills, 95% by map) |",
              "|---|---|---|---|---|---|---|---|---|---|"]
        for p in policies:
            for c in (rule, "none"):
                games = g[(p, c)]
                rd = "" if c == "none" else f"{mean(games, 'rule_deaths'):.2f}"
                vs = "" if c == "none" else paired(games, g[(p, "none")])[0]
                nd = sum(r["answers_not_driving"] for r in games.values()) / sum(r["turns"] for r in games.values())
                L.append(f"| {NAMES[p]} | {'on' if c != 'none' else 'off'} | {mean(games, 'kills'):.2f} | "
                         f"{sum(r['result'] == 'won' for r in games.values())} | {mean(games, 'lives_lost'):.2f} | {rd} | "
                         f"{sum(r['result'] == 'dead' for r in games.values())} | {mean(games, 'game_seconds'):.1f} | {nd:.0%} | {vs} |")
        L += ["", f"| {adapter.capitalize()} minus | With the rule (kills, 95% by map) | Without it | Passes |", "|---|---|---|---|"]
        for h in habits:
            on, on_clear = paired(g[(adapter, rule)], g[(h, rule)])
            off, off_clear = paired(g[(adapter, "none")], g[(h, "none")])
            ok = on_clear and not off_clear
            verdicts.append((folder, rule, h, ok))
            L.append(f"| {h} | {on} | {off} | {'yes' if ok else 'no'} |")
        L.append("")
L += ["## Verdicts", ""]
for folder, rule, h, ok in verdicts:
    L.append(f"- {SETS[folder]}, {RULES[rule][0]}, {RULES[rule][1]} against {h}: {'passes' if ok else 'does not pass'}.")
(HERE / "scripts.md").write_text("\n".join(L) + "\n")
print("\n".join(L))
