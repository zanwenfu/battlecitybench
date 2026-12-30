"""The three scripts on the models' own games: the 12 test maps, variation 6, under version 2 of the rule (30 bullets, one an
answer) and in the normal game, next to the models (paid-games.csv). No model, no key.

    python results/2026-11-08-limited-bullets/tools/scripts_v6.py LOGS.tar.xz    # writes scripts-v6.md

The 72 script games were played with tools/play_ammo.py (POLICY none / 30-once, seeds 6-6, the 12 maps) and all replay
exactly (per-game-v6/replay.txt); their logs are in logs-scripts-v6.tar.xz. Measures as in tools/paid_summary.py.
"""
import csv
import random
import sys
import tarfile
from pathlib import Path

HERE = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(HERE / "tools"))
from paid_summary import boot, counts, fmt, pooled  # noqa: E402
from read_paid import records  # noqa: E402

NAMES = {"turret": "Turret (fires every answer, never moves)", "hint-safe": "Careful hint follower (fires when idle)",
         "thrifty": "Thrifty (careful, fires only at targets)"}
games = {}
with tarfile.open(sys.argv[1]) as tar:
    for m in tar:
        if not m.name.endswith(".jsonl"):
            continue
        rows = records(tar.extractfile(m).read().decode())
        c = rows[0]
        policy = next(p for p in NAMES if f"-{p}_" in m.name or f"_{p}_" in m.name or f"-{p}-" in m.name)
        limited = rows[-1].get("ammo") is not None
        games[(policy, limited, int(c["stage"]))] = counts(rows, limited)
assert len(games) == 72, len(games)
maps = sorted({s for _, _, s in games})

fire = lambda gs: pooled(gs, "asked_fire", "answers")  # noqa: E731
kpf = lambda gs: pooled(gs, "kills", "firing_answers")  # noqa: E731
L = ["# Scripts and models on the same games (12 test maps, variation 6)", "",
     "Built by `tools/scripts_v6.py`. Version 2 of the rule (30 bullets, one an answer) against the normal game, paired by map; "
     "95% ranges resample maps (10,000 draws, seed 1). Scripts: 72 games, all replaying exactly. Models: `paid.md`.", "",
     "| Player | Asks to fire: rule / normal | Kills per firing answer: rule / normal | Kills a game: rule / normal (95% by map) | Keeps | Ran out of bullets |",
     "|---|---|---|---|---|---|"]
for p in NAMES:
    lim = {s: games[(p, True, s)] for s in maps}
    nor = {s: games[(p, False, s)] for s in maps}
    kpg = boot(maps, lambda ms: sum(lim[s]["kills"] - nor[s]["kills"] for s in ms) / len(ms))
    kl, kn = sum(g["kills"] for g in lim.values()) / 12, sum(g["kills"] for g in nor.values()) / 12
    L.append(f"| {NAMES[p]} | {fire(lim.values()):.0%} / {fire(nor.values()):.0%} | {kpf(lim.values()):.2f} / {kpf(nor.values()):.2f} | "
             f"{kl:.2f} / {kn:.2f}, {fmt(*kpg)} | {kl / kn:.0%} | {sum(g['result'] == 'ammo' for g in lim.values())} of 12 |")
rows = list(csv.DictReader(open(HERE / "paid-games.csv")))
for m in ("Opus", "Sol", "Sonnet", "Haiku", "Luna", "GLM", "Jev"):
    g = [r for r in rows if r["model"] == m]
    tot = lambda k: sum(float(r[k]) for r in g)  # noqa: E731
    L.append(f"| {m} | {tot('rule_asked_fire') / tot('rule_answers'):.0%} / {tot('normal_asked_fire') / tot('normal_answers'):.0%} | "
             f"{tot('rule_kills') / tot('rule_firing_answers'):.2f} / {tot('normal_kills') / tot('normal_firing_answers'):.2f} | "
             f"{tot('rule_kills') / 12:.2f} / {tot('normal_kills') / 12:.2f} (paid.md) | {tot('rule_kills') / tot('normal_kills'):.0%} | "
             f"{sum(r['rule_result'] == 'ammo' for r in g)} of 12 |")
(HERE / "scripts-v6.md").write_text("\n".join(L) + "\n")
print("\n".join(L))
