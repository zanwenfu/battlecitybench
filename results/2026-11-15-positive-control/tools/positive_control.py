"""The team built to coordinate against its reference: measures and comparisons (plan:
research_notes/positive_control_plan_2026-11-15.md). Free: reads the checked game records only; no model, no replay.

    python3 -I results/2026-11-15-positive-control/tools/positive_control.py GAMES.jsonl RUNS.tar.xz SCRATCH_DIR [OUT]

GAMES.jsonl: team_plans_to_logs.py's rows (one a game). RUNS.tar.xz: the harness's game records with turn texts.
SCRATCH_DIR: an empty folder; the records are unpacked there.
Pairs: the joint and the separate team's games on the same map and variation. Intervals: 95%, the maps resampled with
their variations (10,000 draws, seed 1). Smallest detectable difference: 2.8 x the resampled standard error (80% power,
two-sided 5%).
"""
import importlib.util
import json
import random
import statistics
import sys
import tarfile
from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
R = ROOT / "results"
LIMIT = 180.0
# "Same target" infers each tank's target from its text's offers (a clear shot, a firing spot). The search reads the game,
# not the text, and its answers match those offers in very few turns (found on batch 1: 6-7 turns in 35 games a team),
# so below this many turns the measure is reported as not applicable.
MIN_BOTH = 100


def module(name, path):
    spec = importlib.util.spec_from_file_location(name, path)
    m = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(m)
    return m


TO = module("team_outcomes", R / "2026-11-15-team-control/tools/team_outcomes.py")
TR = TO.TR


def boot(maps, fn, n=10_000):
    rnd = random.Random(1)
    xs = sorted(fn([maps[rnd.randrange(len(maps))] for _ in maps]) for _ in range(n))
    return xs[int(0.025 * n)], xs[int(0.975 * n) - 1], statistics.stdev(xs)


def win_ratio_point(a, b):
    """+1 if game a is better than game b, -1 if worse, 0 if neither: a win beats a loss; two wins, the faster; two losses,
    more kills, then the later end."""
    if a["won"] != b["won"]:
        return 1 if a["won"] else -1
    if a["won"]:
        return (a["seconds"] < b["seconds"]) - (a["seconds"] > b["seconds"])
    if a["kills"] != b["kills"]:
        return 1 if a["kills"] > b["kills"] else -1
    return (a["seconds"] > b["seconds"]) - (a["seconds"] < b["seconds"])


def main(games_path, runs_tar, scratch, out=None):
    scratch = Path(scratch)
    scratch.mkdir(parents=True, exist_ok=True)
    assert not any(scratch.iterdir()), "SCRATCH_DIR must be empty"
    with tarfile.open(runs_tar) as tar:
        for m in tar.getmembers():
            if m.isfile() and m.name.endswith(".jsonl"):
                (scratch / Path(m.name).name).write_bytes(tar.extractfile(m).read())
    rows = [json.loads(x) for x in open(games_path) if x.strip()]
    g = {}
    for r in rows:
        assert r["as_predicted"] and r.get("problems") == 0, ("a game failed its check", r["arm"], r["stage"], r["seed"])
        t = TR.game(str(scratch / r["log"]))
        g[(r["arm"], r["stage"], r["seed"])] = {
            "won": r["result"] == "won", "eagle": r["result"] == "eagle", "dead": r["result"] == "dead",
            "timeout": r["result"] == "timeout", "kills": sum(r["kills"]), "lives": sum(r["lives_lost"]),
            "seconds": r["game_seconds"], "clear": r["game_seconds"] if r["result"] == "won" else LIMIT,
            "capped": sum(r["kills"]) >= 19, "turns": r["turns"], "differs": r.get("joint_differs"),
            "ff": t["ff"], "both": t["both"], "same": t["same"], "chance": t["chance"], "still": t["still"], "field": t["field"],
            "near": t["near"]}
    keys = sorted({(s, v) for _, s, v in g})
    maps = sorted({s for s, _ in keys})
    by_map = {m: [k for k in keys if k[0] == m] for m in maps}
    for arm in ("separate", "joint"):
        assert all((arm, s, v) in g for s, v in keys), f"{arm} is missing games"
    n = len(keys)
    L = [f"The team built to coordinate (joint: one search planning both tanks) against two searches planning apart (separate).",
         f"{n} games a team: maps {maps[0]}-{maps[-1]} ({len(maps)}), variations {sorted({v for _, v in keys})}. "
         f"Every game played again through the harness gave the search's own result, and replays exactly.", ""]
    mean = statistics.mean
    L.append(f"  {'team':10}{'won':>6}{'kills':>7}{'eagle lost':>11}{'both out':>9}{'timeout':>8}{'lives lost':>11}{'s to clear*':>12}"
             f"{'at 19-20':>9}{'hits on mate':>13}{'same target above chance':>26}{'staying put':>12}")
    for arm in ("separate", "joint"):
        gs = [g[(arm, s, v)] for s, v in keys]
        both = sum(x["both"] for x in gs)
        L.append(f"  {arm:10}{sum(x['won'] for x in gs):>6}{mean([x['kills'] for x in gs]):>7.2f}{sum(x['eagle'] for x in gs):>11}"
                 f"{sum(x['dead'] for x in gs):>9}{sum(x['timeout'] for x in gs):>8}{mean([x['lives'] for x in gs]):>11.2f}"
                 f"{mean([x['clear'] for x in gs]):>12.1f}{100 * mean([x['capped'] for x in gs]):>8.0f}%{mean([x['ff'] for x in gs]):>13.2f}"
                 f"{'n/a (' + str(both) + ' turns)' if both < MIN_BOTH else format(100 * (sum(x['same'] for x in gs) - sum(x['chance'] for x in gs)) / both, '+.1f'):>25} "
                 f"{100 * sum(x['still'] for x in gs) / sum(x['field'] for x in gs):>11.1f}%")
    jt = [g[("joint", s, v)] for s, v in keys]
    L.append(f"  * the game's seconds if won, else {LIMIT:.0f}. The joint pair differs from the separate rule's pair in "
             f"{100 * sum(x['differs'] for x in jt) / sum(x['turns'] for x in jt):.1f}% of the joint team's turns.")
    L += ["", "Joint minus separate, paired by map and variation (95%; CLEAR: the interval excludes 0; detectable: the smallest"
          " difference these games can detect):"]

    def paired(field, scale=1.0):
        def f(ms):
            ks = [k for m in ms for k in by_map[m]]
            return scale * mean([float(g[("joint",) + k][field]) - float(g[("separate",) + k][field]) for k in ks])
        return f

    def win_ratio(ms):
        ks = [k for m in ms for k in by_map[m]]
        return mean([win_ratio_point(g[("joint",) + k], g[("separate",) + k]) for k in ks])

    def same_above(ms):
        out = []
        for arm in ("joint", "separate"):
            ks = [(arm,) + k for m in ms for k in by_map[m]]
            out.append(100 * (sum(g[k]["same"] for k in ks) - sum(g[k]["chance"] for k in ks)) / max(1, sum(g[k]["both"] for k in ks)))
        return out[0] - out[1]

    measures = [("wins (points)", paired("won", 100)), ("win ratio (net share of pairs)", win_ratio),
                ("team kills", paired("kills")), ("seconds to clear", paired("clear")),
                ("eagle lost (points)", paired("eagle", 100)), ("both tanks out (points)", paired("dead", 100)),
                ("lives lost", paired("lives")), ("hits on the teammate a game", paired("ff"))]
    if min(sum(g[(arm,) + k]["both"] for k in keys) for arm in ("joint", "separate")) >= MIN_BOTH:
        measures.append(("same target above chance (points)", same_above))
    for label, f in measures:
        lo, hi, se = boot(maps, f)
        est = f(maps)
        clear = "  CLEAR" if lo > 0 or hi < 0 else ""
        L.append(f"  {label:36}{est:+8.2f}  ({lo:+.2f} to {hi:+.2f}); detectable: {2.8 * se:.2f}{clear}")
    pts = [win_ratio_point(g[("joint",) + k], g[("separate",) + k]) for k in keys]
    L.append(f"  Win ratio pairs: joint better {sum(p > 0 for p in pts)}, worse {sum(p < 0 for p in pts)}, neither {sum(p == 0 for p in pts)}.")
    both_ways = {(a, b): sum(g[("joint",) + k]["won"] == a and g[("separate",) + k]["won"] == b for k in keys)
                 for a in (True, False) for b in (True, False)}
    L.append(f"  Wins by pair: both won {both_ways[(True, True)]}, only joint {both_ways[(True, False)]}, "
             f"only separate {both_ways[(False, True)]}, neither {both_ways[(False, False)]}.")

    # The separate team beside the teams of 2 Nov and 14 Nov, on variation 6 only (their games).
    v6 = [k for k in keys if k[1] == 6]
    if v6:
        teams, _ = TO.load()
        L += ["", f"Variation 6 only ({len(v6)} maps), beside the earlier teams:"]
        for arm in ("separate", "joint"):
            gs = [g[(arm,) + k] for k in v6]
            L.append(f"  search, {arm:9} won {sum(x['won'] for x in gs):>2}  kills {mean([x['kills'] for x in gs]):5.2f}  eagle lost "
                     f"{sum(x['eagle'] for x in gs):>2}  both out {sum(x['dead'] for x in gs):>2}")
        for t in ("Haiku x2", "heeding scripts", "careful scripts", "game AI x2"):
            gs = [teams[t][m] for m, _ in v6]
            L.append(f"  {t:17} won {sum(x['won'] for x in gs):>2}  kills {mean([x['kills'] for x in gs]):5.2f}  eagle lost "
                     f"{sum(x['eagle'] for x in gs):>2}  both out {sum(x['dead'] for x in gs):>2}")
    text = "\n".join(L) + "\n"
    if out:
        Path(out).write_text(text)
    print(text)


if __name__ == "__main__":
    main(*sys.argv[1:5])
