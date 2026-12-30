"""Check 1 of research_notes/group_checks_plan_2026-11-14.md: a team baseline under the 20-enemy cap (free).

    python3 -I results/2026-11-14-group-checks/tools/cap_baseline.py CAREFUL_DIR HEED_OUT SPLIT_OUT     # repo root

Loads team and alone kills exactly as results/2026-11-14-team-fixes/tools/team_gain.py does (imported). Per map:
prediction for two independent hunters 20 x (1 - (1 - a/20)^2), a = kills alone; observed minus prediction; and the
pooled share of the enemies one player leaves that the second adds, sum(team - alone) / sum(20 - alone).
Writes results/2026-11-14-group-checks/outputs/cap_baseline.txt.
"""
import importlib.util
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
OUT = Path(__file__).resolve().parents[1] / "outputs"
spec = importlib.util.spec_from_file_location("team_gain", ROOT / "results/2026-11-14-team-fixes/tools/team_gain.py")
TG = importlib.util.module_from_spec(spec)
spec.loader.exec_module(TG)


def main(careful_dir, heed_out, split_out):
    orig = TG.boot  # the same interval as team_gain.py (maps resampled, 10,000 draws, seed 1)
    import csv
    import glob
    import json
    alone, team = {}, {}
    for r in csv.DictReader(open(ROOT / "results/paper/per_game.csv")):
        if r["table"] == "common105" and r["player"] in TG.ALONE and r["variation"] == "6":
            alone.setdefault(TG.ALONE[r["player"]], {})[int(r["map"])] = float(r["kills"])
    for r in map(json.loads, open(ROOT / "results/2026-11-02-team/team-analysis.jsonl")):
        team.setdefault({"team-haiku": "Haiku", "team-jev": "Jev"}[r["label"]], {})[int(r["stage"])] = sum(r["kills"])
    for r in map(json.loads, open(ROOT / "results/2026-11-02-team/autopilot-team-35.jsonl")):
        team.setdefault("game AI", {})[int(r["stage"])] = r["kills"]
    for f in sorted(glob.glob(str(Path(careful_dir) / "team-script_none_turn_stage*_seed6.jsonl"))):
        s = json.loads(open(f).read().strip().split("\n")[-1])
        team.setdefault("script", {})[int(s["stage"])] = sum(s["kills"].values()) + sum(s["p2"]["kills"].values())
    for lab, path in (("script (heeding)", heed_out), ("script (splitting)", split_out)):
        for r in map(json.loads, open(path)):
            team.setdefault(lab, {})[int(r["stage"])] = r["kills_p1"] + r["kills_p2"]
    maps = list(range(1, 36))
    L = ["Team kills against two independent hunters under the 20-enemy cap; maps 1-35, variation 6. Intervals: maps resampled.", "",
         f"{'team':20}{'alone':>7}{'team':>7}{'predicted':>11}{'observed minus predicted (95%)':>34}{'share of what one leaves, added':>33}"]
    for lab in ("Haiku", "Jev", "game AI", "script", "script (heeding)", "script (splitting)"):
        a = alone[lab.split(" (")[0]]
        t = team[lab]
        pred = {m: 20 * (1 - (1 - a[m] / 20) ** 2) for m in maps}
        d = lambda ms, t=t, pred=pred: sum(t[m] - pred[m] for m in ms) / len(ms)  # noqa: E731
        sh = lambda ms, t=t, a=a: (sum(t[m] - a[m] for m in ms) / sum(20 - a[m] for m in ms)) if sum(20 - a[m] for m in ms) else 0  # noqa: E731
        lo, hi = orig(maps, d)
        slo, shi = orig(maps, sh)
        L.append(f"{lab:20}{sum(a.values()) / 35:>7.2f}{sum(t.values()) / 35:>7.2f}{sum(pred.values()) / 35:>11.2f}"
                 f"{f'{d(maps):+.2f} ({lo:+.2f} to {hi:+.2f})':>34}{f'{100 * sh(maps):.0f}% ({100 * slo:.0f} to {100 * shi:.0f})':>33}")
    OUT.mkdir(exist_ok=True)
    (OUT / "cap_baseline.txt").write_text("\n".join(L) + "\n")
    print("\n".join(L))


if __name__ == "__main__":
    main(*sys.argv[1:4])
