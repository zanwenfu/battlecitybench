"""Question 1: each model with and without the engine-computed hints, on the same games (no model, no key).

    python results/2026-11-08-q1q2/tools/hints_table.py      # writes results/2026-11-08-q1q2/hints.md and hints-games.csv

With hints: Table 1's games (results/paper/per_game.csv, table common105: prompt v1.2, 35 maps x variations 6-8).
Without hints (prompt 1.2-nohints, the same settings): per_game.csv's table nohints (Opus and Sol on the 12 core maps,
Luna and Haiku on all 105) and the games of 8 Nov in logs/*.tar.xz (paid: Opus and Sol on the other 23 maps, the samples;
paid2: the 32 Opus games stopped at 6:04 pm on the first key, played again on the second; paid3: the rest). A game
whose result is "stopped" (the 32 stopped on purpose) is left out; its replay stands in for it. Differences are without
minus with, paired by game; 95% ranges resample maps (each map's games together), 10,000 draws, seed 1.
"""
import csv
import json
import random
import tarfile
from collections import defaultdict
from pathlib import Path

HERE = Path(__file__).resolve().parents[1]
ROOT = HERE.parents[1]
PLAYERS = {"claude-opus-5-5": "Claude Opus 5.5", "global.openai.gpt-6.1-sol": "gpt-6.1-sol", "claude-sonnet-5-5": "Claude Sonnet 5.5",
           "claude-haiku-5-5": "Claude Haiku 5.5", "global.openai.gpt-6-luna": "gpt-6-luna", "zai.glm-5": "GLM 5 (open weights)",
           "jev-1.14.0": "TypeSafe Jev 1.14"}
SHORT = dict(zip(PLAYERS.values(), ("Opus", "Sol", "Sonnet", "Haiku", "Luna", "GLM", "Jev")))
DRAWS = 10_000

rows = list(csv.DictReader(open(ROOT / "results/paper/per_game.csv")))
game = lambda r: {"result": r["result"], "kills": int(r["kills"]), "lives_lost": int(r["lives_lost"]), "answers": int(r["answers"] or 0)}  # noqa: E731
withh = {(r["player"], int(r["map"]), int(r["variation"])): game(r) for r in rows if r["table"] == "common105" and r["player"] in SHORT}
without = {(r["player"], int(r["map"]), int(r["variation"])): game(r) for r in rows if r["table"] == "nohints" and r["player"] in SHORT}
new, stopped = 0, 0
def logs():
    for archive in sorted((HERE / "logs").glob("*.tar.xz")):
        with tarfile.open(archive) as tar:
            for m in tar:
                if m.isfile() and m.name.endswith(".jsonl"):
                    yield tar.extractfile(m).read().decode()


for text in logs():
    lines = text.splitlines()
    first, last = json.loads(lines[0]), json.loads(lines[-1])
    if first.get("prompt_version") != "1.2-nohints" or "result" not in last:
        continue
    if last["result"] == "stopped":
        stopped += 1
        continue
    key = (PLAYERS[first["model"]], int(first["stage"]), int(first["seed"]))
    assert key not in without, f"twice: {key}"
    without[key] = {"result": last["result"], "kills": sum(last["kills"].values()), "lives_lost": last["deaths"], "answers": last["turns"]}
    new += 1


def boot(keys, stat):
    maps = sorted({k[1] for k in keys})
    by = {m: [k for k in keys if k[1] == m] for m in maps}
    rng = random.Random(1)
    draws = sorted(stat([k for _ in maps for k in by[rng.choice(maps)]]) for _ in range(DRAWS))
    return stat(keys), draws[int(0.025 * DRAWS)], draws[int(0.975 * DRAWS) - 1]


def fmt(t, pct=False):
    v, lo, hi = (x * 100 for x in t) if pct else t
    unit = " points" if pct else ""
    return f"{v:+.2f}{unit} ({lo:+.2f} to {hi:+.2f}){' clear' if lo > 0 or hi < 0 else ''}"


L = ["# Question 1: each model with and without the hints", "",
     f"Built by `tools/hints_table.py`. Without hints: {sum(1 for _ in without)} games ({new} played on 8 Nov; {stopped} stopped on "
     "purpose and replaced by their replays). Differences are without minus with, paired by game; 95% ranges resample maps.", "",
     "| Model | Games | Kills a game: with / without | Difference (95% by map) | Wins: with / without | Eagle lost: with / without | Lives lost a game: with / without |",
     "|---|---|---|---|---|---|---|"]
out = []
for player, short in SHORT.items():
    keys = sorted(k for k in without if k[0] == player and k in withh)
    if not keys:
        continue
    d = boot(keys, lambda ks: sum(without[k]["kills"] - withh[k]["kills"] for k in ks) / len(ks))
    w = lambda src, res: sum(src[k]["result"] == res for k in keys)  # noqa: E731
    L.append(f"| {short} | {len(keys)} | {sum(withh[k]['kills'] for k in keys) / len(keys):.2f} / {sum(without[k]['kills'] for k in keys) / len(keys):.2f} | "
             f"{fmt(d)} | {w(withh, 'won')} / {w(without, 'won')} | {w(withh, 'eagle')} / {w(without, 'eagle')} | "
             f"{sum(withh[k]['lives_lost'] for k in keys) / len(keys):.2f} / {sum(without[k]['lives_lost'] for k in keys) / len(keys):.2f} |")
    out += [{"model": short, "map": k[1], "variation": k[2], **{f"with_{a}": v for a, v in withh[k].items()},
             **{f"without_{a}": v for a, v in without[k].items()}} for k in keys]
(HERE / "hints.md").write_text("\n".join(L) + "\n")
with open(HERE / "hints-games.csv", "w", newline="") as f:
    wr = csv.DictWriter(f, fieldnames=list(out[0]))
    wr.writeheader()
    wr.writerows(out)
print("\n".join(L))
