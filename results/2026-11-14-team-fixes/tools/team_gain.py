"""Part 2 of research_notes/team_fixes_plan_2026-11-14.md: the team gain with intervals (free; no model; no replay).

    python3 -I results/2026-11-14-team-fixes/tools/team_gain.py CAREFUL_DIR HEED_OUT SPLIT_OUT     # repo root

Maps 1-35, variation 6. Alone: results/paper/per_game.csv (table common105). Teams: Haiku x2 and Jev x2
(results/2026-11-02-team/team-analysis.jsonl, kills of both tanks); the game's own AI as a pair
(results/2026-11-02-team/autopilot-team-35.jsonl, team kills); the careful script team (its logs' summaries, both
tanks); the heeding and splitting script teams (team_pairs.py outputs). Per map: team kills, kills per tank, team minus
alone; T4: the Haiku team's gain minus the AI pair's gain, paired by map. Intervals: maps resampled (10,000 draws,
seed 1). Writes results/2026-11-14-team-fixes/outputs/team_gain.txt.
"""
import csv
import glob
import json
import random
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
OUT = Path(__file__).resolve().parents[1] / "outputs"
ALONE = {"Claude Haiku 5.5": "Haiku", "TypeSafe Jev 1.14": "Jev", "Built-in game AI": "game AI",
         "Hint follower, careful (baseline)": "script"}


def boot(maps, fn, n=10_000):
    rnd = random.Random(1)
    xs = sorted(fn([maps[rnd.randrange(len(maps))] for _ in maps]) for _ in range(n))
    return xs[int(0.025 * n)], xs[int(0.975 * n) - 1]


def main(careful_dir, heed_out, split_out):
    alone = {}
    for r in csv.DictReader(open(ROOT / "results/paper/per_game.csv")):
        if r["table"] == "common105" and r["player"] in ALONE and r["variation"] == "6":
            alone.setdefault(ALONE[r["player"]], {})[int(r["map"])] = float(r["kills"])
    team, won = {}, {}
    for r in map(json.loads, open(ROOT / "results/2026-11-02-team/team-analysis.jsonl")):
        lab = {"team-haiku": "Haiku", "team-jev": "Jev"}[r["label"]]
        team.setdefault(lab, {})[int(r["stage"])] = sum(r["kills"])
        won.setdefault(lab, {})[int(r["stage"])] = r["result"] == "won"
    for r in map(json.loads, open(ROOT / "results/2026-11-02-team/autopilot-team-35.jsonl")):
        team.setdefault("game AI", {})[int(r["stage"])] = r["kills"]
        won.setdefault("game AI", {})[int(r["stage"])] = r["result"] == "won"
    for f in sorted(glob.glob(str(Path(careful_dir) / "team-script_none_turn_stage*_seed6.jsonl"))):
        s = json.loads(open(f).read().strip().split("\n")[-1])
        m = int(s["stage"])
        team.setdefault("script", {})[m] = sum(s["kills"].values()) + sum(s["p2"]["kills"].values())
        won.setdefault("script", {})[m] = s["result"] == "won"
    for lab, path in (("script (heeding)", heed_out), ("script (splitting)", split_out)):
        for r in map(json.loads, open(path)):
            team.setdefault(lab, {})[int(r["stage"])] = r["kills_p1"] + r["kills_p2"]
            won.setdefault(lab, {})[int(r["stage"])] = r["result"] == "won"
    maps = list(range(1, 36))
    for k, v in list(team.items()) + list(alone.items()):
        assert sorted(v) == maps, (k, len(v))
    mean = lambda d, ms: sum(d[m] for m in ms) / len(ms)  # noqa: E731
    L = ["Team gain, maps 1-35, variation 6 (35 games each). Intervals: maps resampled.", "",
         f"{'team':20}{'team kills':>11}{'won':>6}{'per tank':>10}{'alone':>8}{'team minus alone (95%)':>28}{'per tank minus alone (95%)':>30}"]
    for lab in ("Haiku", "Jev", "game AI", "script", "script (heeding)", "script (splitting)"):
        base = alone[lab.split(" (")[0]]
        g = lambda ms, lab=lab, base=base: mean(team[lab], ms) - mean(base, ms)  # noqa: E731
        t = lambda ms, lab=lab, base=base: mean(team[lab], ms) / 2 - mean(base, ms)  # noqa: E731
        gi, ti = boot(maps, g), boot(maps, t)
        L.append(f"{lab:20}{mean(team[lab], maps):>11.2f}{100 * sum(won[lab].values()) / 35:>5.0f}%{mean(team[lab], maps) / 2:>10.2f}"
                 f"{mean(base, maps):>8.2f}{f'{g(maps):+.2f} ({gi[0]:+.2f} to {gi[1]:+.2f})':>28}{f'{t(maps):+.2f} ({ti[0]:+.2f} to {ti[1]:+.2f})':>30}")
    L.append("")
    d = lambda ms: (mean(team["Haiku"], ms) - mean(alone["Haiku"], ms)) - (mean(team["game AI"], ms) - mean(alone["game AI"], ms))  # noqa: E731
    lo, hi = boot(maps, d)
    L.append(f"T4. Haiku team's gain minus the game AI pair's gain: {d(maps):+.2f} ({lo:+.2f} to {hi:+.2f}) kills a game")
    s = lambda ms: mean(team["script (splitting)"], ms) - mean(team["script (heeding)"], ms)  # noqa: E731
    lo, hi = boot(maps, s)
    L.append(f"T2. Splitting team minus heeding team: {s(maps):+.2f} ({lo:+.2f} to {hi:+.2f}) kills a game")
    OUT.mkdir(exist_ok=True)
    (OUT / "team_gain.txt").write_text("\n".join(L) + "\n")
    print("\n".join(L))


if __name__ == "__main__":
    main(*sys.argv[1:4])
