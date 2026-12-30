"""All four two-tank teams on the same 105 games (maps 1-35 x variations 6-8), one table (16 Nov 2026; free). Asked for by
the second-round blind review: the positive control compares one player with itself, the Haiku test compares two
different players. A re-tabulation of saved, already-checked games; the pairwise contrasts beyond the two planned ones
are descriptive. No model, no replay.

    python3 -I results/2026-11-16-four-teams/tools/four_teams.py SCRATCH_DIR [OUT]      # repo root
"""
import csv
import importlib.util
import json
import random
import statistics
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
R = ROOT / "results"


def module(name, path):
    spec = importlib.util.spec_from_file_location(name, path)
    m = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(m)
    return m


HP = module("haiku_power", R / "2026-11-15-haiku-team-power/tools/haiku_power.py")


def main(scratch, out=None):
    scratch = Path(scratch)
    assert not scratch.exists() or not any(scratch.iterdir()), "SCRATCH_DIR must be empty"
    pc = R / "2026-11-15-positive-control/outputs/runs.tar.xz"
    talk = [R / "2026-11-14-talk-test/outputs" / f for f in ("sample_runs.tar.xz", "b1_runs.tar.xz", "b2_runs.tar.xz")]
    teams = {
        "search, separate": HP.load([pc], lambda n: "search-team-separate" in n, scratch / "sep"),
        "search, joint": HP.load([pc], lambda n: "search-team-joint" in n, scratch / "joint"),
        "heeding scripts": {**HP.load([R / "2026-11-14-team-fixes/outputs/team_runs_new.tar.xz"], lambda n: n.startswith("team_runs_heed/"), scratch / "h6"),
                            **HP.load([R / "2026-11-15-haiku-team-power/outputs/heed78_runs.tar.xz"], lambda n: True, scratch / "h78")},
        "Haiku pair": {**HP.load(talk, lambda n: "-notalk_" in n and "_seed6." in n, scratch / "k6"),
                       **HP.load([R / "2026-11-15-haiku-team-power/outputs/haiku78_runs.tar.xz"], lambda n: "_seed7." in n or "_seed8." in n, scratch / "k78")},
    }
    keys = sorted(teams["Haiku pair"])
    for name, g in teams.items():
        assert sorted(g) == keys and len(keys) == 105, (name, len(g))
        assert all(x["match"] for x in g.values()), name
    alone = {}
    for r in csv.DictReader(open(R / "paper/per_game.csv")):
        if r["table"] == "common105":
            alone.setdefault(r["player"], {})[(int(r["map"]), int(r["variation"]))] = (float(r["kills"]), r["result"] == "won")
    search = {(x["stage"], x["seed"]): (float(x["kills"]), x["result"] == "won")
              for x in map(json.loads, open(R / "2026-11-06-search-players/per-game/curve-k3.jsonl"))}
    solo = {"search, separate": search, "search, joint": search, "heeding scripts": alone["Hint follower, careful (baseline)"],
            "Haiku pair": alone["Claude Haiku 5.5"]}
    maps = sorted({m for m, _ in keys})
    by_map = {m: [k for k in keys if k[0] == m] for m in maps}
    mean = statistics.mean
    L = ["All four two-tank teams on the same 105 games (maps 1-35 x variations 6-8). Every game replays exactly; the search",
         "teams' games were also reproduced by the harness. Solo: the same player alone on the same 105 games.", "",
         f"  {'team':18}{'solo kills':>11}{'solo wins':>10}{'team wins':>10}{'team kills':>11}{'base lost':>10}{'both out':>9}"
         f"{'hits on mate':>13}{'staying put':>12}"]
    for name, g in teams.items():
        gs = [g[k] for k in keys]
        L.append(f"  {name:18}{mean([solo[name][k][0] for k in keys]):>11.2f}{sum(solo[name][k][1] for k in keys):>10}"
                 f"{sum(x['won'] for x in gs):>10}{mean([x['kills'] for x in gs]):>11.2f}{sum(x['eagle'] for x in gs):>10}"
                 f"{sum(x['dead'] for x in gs):>9}{mean([x['ff'] for x in gs]):>13.2f}"
                 f"{100 * sum(x['still'] for x in gs) / sum(x['field'] for x in gs):>11.1f}%")
    L += ["  Hits on mate: from the shooter's outcome line (at most one a turn).", "",
          "Paired contrasts (first minus second), 95% intervals with the maps resampled with their variations:"]
    pairs = [("search, joint", "search, separate", "PLANNED: coordination, same player"),
             ("Haiku pair", "heeding scripts", "PLANNED: Haiku against the script reference"),
             ("heeding scripts", "search, separate", "two teams that cannot coordinate, equal solo kills"),
             ("search, joint", "heeding scripts", "the coordinating planner against the script reference"),
             ("Haiku pair", "search, joint", "Haiku against the coordinating planner"),
             ("Haiku pair", "search, separate", "Haiku against the separate planner")]
    for a, b, why in pairs:
        wins = lambda ms, a=a, b=b: 100 * mean([teams[a][k]["won"] - teams[b][k]["won"] for m in ms for k in by_map[m]])  # noqa: E731
        wr = lambda ms, a=a, b=b: mean([HP.win_ratio_point(teams[a][k], teams[b][k]) for m in ms for k in by_map[m]])  # noqa: E731
        gain = lambda ms, a=a, b=b: 100 * mean([(teams[a][k]["won"] - solo[a][k][1]) - (teams[b][k]["won"] - solo[b][k][1]) for m in ms for k in by_map[m]])  # noqa: E731
        (lo1, hi1, _), (lo2, hi2, _), (lo3, hi3, _) = HP.boot(maps, wins), HP.boot(maps, wr), HP.boot(maps, gain)
        L.append(f"  {a} minus {b} ({why}):")
        L.append(f"     wins {wins(maps):+6.1f} points ({lo1:+.1f} to {hi1:+.1f}) | win ratio {wr(maps):+.2f} ({lo2:+.2f} to {hi2:+.2f}) | "
                 f"gain in wins over alone {gain(maps):+6.1f} ({lo3:+.1f} to {hi3:+.1f})")
    text = "\n".join(L) + "\n"
    if out:
        Path(out).write_text(text)
    print(text)


if __name__ == "__main__":
    main(*sys.argv[1:3])
