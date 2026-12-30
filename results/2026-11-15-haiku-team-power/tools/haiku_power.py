"""The Haiku team test with enough games (plan: research_notes/haiku_team_power_plan_2026-11-15.md). Free: reads saved
game records only; no model, no replay.

    python3 -I results/2026-11-15-haiku-team-power/tools/haiku_power.py SCRATCH_DIR [OUT]      # repo root

The Haiku pair (two Claude Haiku 5.5, prompt v1.2 team rules, through the user's subscription): variation 6 is the talk
test's no-talk arm (results/2026-11-14-talk-test/outputs/*_runs.tar.xz, files with "-notalk_"); variations 7-8 are
outputs/haiku78_runs.tar.xz. The heeding script team: variation 6 from results/2026-11-14-team-fixes (team_runs_heed/),
variations 7-8 from outputs/heed78_runs.tar.xz. Alone: results/paper/per_game.csv (table common105).
Pairs: the two teams' games on the same map and variation. Intervals: 95%, the maps resampled with their variations
(10,000 draws, seed 1). Detectable: 2.8 x the resampled standard error (80% power, two-sided 5%).
"""
import csv
import importlib.util
import random
import re
import statistics
import sys
import tarfile
from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
R = ROOT / "results"
OUT_DIR = Path(__file__).resolve().parents[1] / "outputs"
SEED = re.compile(r"_stage(\d+)_seed(\d+)\.jsonl$")
YARDSTICK = {"wins": 12.38, "win_ratio": 0.30}  # the coordinated planner's gain over its separate version (positive control)


def module(name, path):
    spec = importlib.util.spec_from_file_location(name, path)
    m = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(m)
    return m


TO = module("team_outcomes", R / "2026-11-15-team-control/tools/team_outcomes.py")
TR = TO.TR


def load(archives, keep, dest):
    games = {}
    dest.mkdir(parents=True, exist_ok=True)
    for archive in archives:
        with tarfile.open(archive) as tar:
            for m in tar.getmembers():
                hit = SEED.search(m.name)
                if not (m.isfile() and hit and keep(m.name)):
                    continue
                key = (int(hit.group(1)), int(hit.group(2)))
                assert key not in games, ("two games for", key, m.name)
                path = dest / f"{key[0]}_{key[1]}_{Path(m.name).name}"
                path.write_bytes(tar.extractfile(m).read())
                _, g = TO.measure(path.read_text().splitlines())
                t = TR.game(str(path))
                g.update({"ff": t["ff"], "still": t["still"], "field": t["field"], "unusable": t["unusable"],
                          "answers": t["answers"]})
                games[key] = g
    return games


def boot(maps, fn, n=10_000):
    rnd = random.Random(1)
    xs = sorted(fn([maps[rnd.randrange(len(maps))] for _ in maps]) for _ in range(n))
    return xs[int(0.025 * n)], xs[int(0.975 * n) - 1], statistics.stdev(xs)


def win_ratio_point(a, b):
    if a["won"] != b["won"]:
        return 1 if a["won"] else -1
    if a["won"]:
        return (a["seconds"] < b["seconds"]) - (a["seconds"] > b["seconds"])
    if a["kills"] != b["kills"]:
        return 1 if a["kills"] > b["kills"] else -1
    return (a["seconds"] > b["seconds"]) - (a["seconds"] < b["seconds"])


def main(scratch, out=None):
    scratch = Path(scratch)
    assert not scratch.exists() or not any(scratch.iterdir()), "SCRATCH_DIR must be empty"
    talk = [R / "2026-11-14-talk-test/outputs" / f for f in ("sample_runs.tar.xz", "b1_runs.tar.xz", "b2_runs.tar.xz")]
    haiku = load(talk, lambda n: "-notalk_" in n and "_seed6." in n, scratch / "haiku6")
    haiku.update(load([OUT_DIR / "haiku78_runs.tar.xz"], lambda n: "_seed7." in n or "_seed8." in n, scratch / "haiku78"))
    heed = load([R / "2026-11-14-team-fixes/outputs/team_runs_new.tar.xz"], lambda n: n.startswith("team_runs_heed/"), scratch / "heed6")
    heed.update(load([OUT_DIR / "heed78_runs.tar.xz"], lambda n: True, scratch / "heed78"))
    alone = {}
    for r in csv.DictReader(open(R / "paper/per_game.csv")):
        if r["table"] == "common105":
            alone.setdefault(r["player"], {})[(int(r["map"]), int(r["variation"]))] = {"kills": float(r["kills"]), "won": r["result"] == "won"}
    keys = sorted(set(haiku) & set(heed))
    assert len(keys) == len(haiku) == len(heed), (len(keys), len(haiku), len(heed))
    maps = sorted({m for m, _ in keys})
    by_map = {m: [k for k in keys if k[0] == m] for m in maps}
    H, S = alone["Claude Haiku 5.5"], alone["Hint follower, careful (baseline)"]
    mean = statistics.mean
    L = [f"The Haiku team test with enough games: the Haiku pair (subscription, v1.2) against the heeding script team.",
         f"{len(keys)} pairs: maps {maps[0]}-{maps[-1]} ({len(maps)}), variations {sorted({v for _, v in keys})}.",
         f"Kills counted from turn outcomes match every game's summary: "
         f"{'yes' if all(g['match'] for g in list(haiku.values()) + list(heed.values())) else 'NO'}. "
         f"Unusable Haiku answers: {sum(g['unusable'] for g in haiku.values())} of {sum(g['answers'] for g in haiku.values())}.", ""]
    L.append(f"  {'team':16}{'won':>5}{'kills':>7}{'eagle lost':>11}{'both out':>9}{'lives lost':>11}{'s to clear*':>12}{'at 19-20':>9}"
             f"{'hits on mate':>13}{'same target above chance':>26}{'staying put':>12}")
    for name, g in (("Haiku pair", haiku), ("heeding scripts", heed)):
        gs = [g[k] for k in keys]
        both = sum(x["both"] for x in gs)
        L.append(f"  {name:16}{sum(x['won'] for x in gs):>5}{mean([x['kills'] for x in gs]):>7.2f}{sum(x['eagle'] for x in gs):>11}"
                 f"{sum(x['dead'] for x in gs):>9}{mean([x['lives'] for x in gs]):>11.2f}{mean([x['clear'] for x in gs]):>12.1f}"
                 f"{100 * mean([x['capped'] for x in gs]):>8.0f}%{mean([x['ff'] for x in gs]):>13.2f}"
                 f"{100 * (sum(x['same'] for x in gs) - sum(x['chance'] for x in gs)) / max(1, both):>+25.1f} "
                 f"{100 * sum(x['still'] for x in gs) / sum(x['field'] for x in gs):>11.1f}%")
    for v in sorted({v for _, v in keys}):
        ks = [k for k in keys if k[1] == v]
        L.append(f"  variation {v}: wins Haiku pair {sum(haiku[k]['won'] for k in ks)}, heeding scripts {sum(heed[k]['won'] for k in ks)} of {len(ks)}")
    L.append("  * the game's seconds if won, else 180.")
    L += ["", "Haiku pair minus heeding scripts, paired by map and variation (95%; CLEAR: the interval excludes 0):"]

    def paired(field, scale=1.0):
        return lambda ms: scale * mean([float(haiku[k][field]) - float(heed[k][field]) for m in ms for k in by_map[m]])

    def win_ratio(ms):
        return mean([win_ratio_point(haiku[k], heed[k]) for m in ms for k in by_map[m]])

    def gain_kills(ms):
        ks = [k for m in ms for k in by_map[m]]
        return mean([(haiku[k]["kills"] - H[k]["kills"]) - (heed[k]["kills"] - S[k]["kills"]) for k in ks])

    def gain_wins(ms):
        ks = [k for m in ms for k in by_map[m]]
        return 100 * mean([(haiku[k]["won"] - H[k]["won"]) - (heed[k]["won"] - S[k]["won"]) for k in ks])

    def same_above(ms):
        out = []
        for g in (haiku, heed):
            ks = [k for m in ms for k in by_map[m]]
            out.append(100 * (sum(g[k]["same"] for k in ks) - sum(g[k]["chance"] for k in ks)) / max(1, sum(g[k]["both"] for k in ks)))
        return out[0] - out[1]

    def still(ms):
        out = []
        for g in (haiku, heed):
            ks = [k for m in ms for k in by_map[m]]
            out.append(100 * sum(g[k]["still"] for k in ks) / sum(g[k]["field"] for k in ks))
        return out[0] - out[1]

    rows = [("PRIMARY wins (points)", paired("won", 100), "wins"), ("PRIMARY win ratio (net share of pairs)", win_ratio, "win_ratio"),
            ("team kills", paired("kills"), None), ("gain over alone, kills (diff. in diff.)", gain_kills, None),
            ("gain over alone, wins (points, diff. in diff.)", gain_wins, None), ("seconds to clear", paired("clear"), None),
            ("eagle lost (points)", paired("eagle", 100), None), ("both tanks out (points)", paired("dead", 100), None),
            ("lives lost", paired("lives"), None), ("hits on the teammate a game", paired("ff"), None),
            ("same target above chance (points)", same_above, None), ("staying put (points)", still, None)]
    for label, f, yard in rows:
        lo, hi, se = boot(maps, f)
        est = f(maps)
        clear = "  CLEAR" if lo > 0 or hi < 0 else ""
        extra = ""
        if yard:
            y = YARDSTICK[yard]
            extra = f"; the planner's gain {y:+.2f} is {'ABOVE the upper end: ruled out' if hi < y else 'within the interval: not ruled out'}"
        L.append(f"  {label:48}{est:+8.2f}  ({lo:+.2f} to {hi:+.2f}); detectable {2.8 * se:.2f}{clear}{extra}")
    pts = [win_ratio_point(haiku[k], heed[k]) for k in keys]
    L.append(f"  Win ratio pairs: Haiku better {sum(p > 0 for p in pts)}, worse {sum(p < 0 for p in pts)}, neither {sum(p == 0 for p in pts)}.")
    bw = {(a, b): sum(haiku[k]["won"] == a and heed[k]["won"] == b for k in keys) for a in (True, False) for b in (True, False)}
    L.append(f"  Wins by pair: both {bw[(True, True)]}, only Haiku {bw[(True, False)]}, only scripts {bw[(False, True)]}, neither {bw[(False, False)]}.")
    L.append(f"  Alone on the same games: Haiku {mean([H[k]['kills'] for k in keys]):.2f} kills, {sum(H[k]['won'] for k in keys)} wins; "
             f"careful script {mean([S[k]['kills'] for k in keys]):.2f} kills, {sum(S[k]['won'] for k in keys)} wins.")
    text = "\n".join(L) + "\n"
    if out:
        Path(out).write_text(text)
    print(text)


if __name__ == "__main__":
    main(*sys.argv[1:3])
