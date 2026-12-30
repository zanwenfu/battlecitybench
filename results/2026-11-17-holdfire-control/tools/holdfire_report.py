"""The search teams with the heeding scripts' hold-fire rule, against the originals and the heeding scripts (plan:
research_notes/holdfire_control_plan_2026-11-17.md). Saved games only; the measures are the paper's team measures
(results/2026-11-15-haiku-team-power/tools/haiku_power.py: wins, base lost, both out, team kills, hits on the teammate from
the shooter's outcome line), paired by map and variation; 95% intervals from 10,000 resamples of the maps with their
variations (seed 1); exact two-sided sign-flip p by map for wins.

    python3 -I results/2026-11-17-holdfire-control/tools/holdfire_report.py SCRATCH_DIR HOLD_RUNS.tar.xz [OUT]
HOLD_RUNS holds three folders of logs: sep/ (separate, k=3), joint/ (joint, k=3), strong/ (separate, k=5).
"""
import collections
import importlib.util
import random
import statistics
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
R = ROOT / "results"


def module(name, path):
    spec = importlib.util.spec_from_file_location(name, path)
    m = importlib.util.module_from_spec(spec)
    sys.modules[name] = m
    spec.loader.exec_module(m)
    return m


HP = module("haiku_power", R / "2026-11-15-haiku-team-power/tools/haiku_power.py")


def sign_flip_exact(values):
    d = [abs(v) for v in values if v]
    dist = {0: 1}
    for x in d:
        nxt = collections.defaultdict(int)
        for s, c in dist.items():
            nxt[s + x] += c
            nxt[s - x] += c
        dist = nxt
    obs = abs(sum(values))
    return sum(c for s, c in dist.items() if abs(s) >= obs) / 2 ** len(d)


def main(scratch, hold_runs, out=None):
    scratch = Path(scratch)
    assert not scratch.exists() or not any(scratch.iterdir()), "SCRATCH_DIR must be empty"
    pc = R / "2026-11-15-positive-control/outputs/runs.tar.xz"
    sc = R / "2026-11-16-strong-control/outputs/runs.tar.xz"
    teams = {
        "separate, hold": HP.load([hold_runs], lambda n: n.lstrip("./").startswith("sep/"), scratch / "hs"),
        "joint, hold": HP.load([hold_runs], lambda n: n.lstrip("./").startswith("joint/"), scratch / "hj"),
        "stronger separate, hold": HP.load([hold_runs], lambda n: n.lstrip("./").startswith("strong/"), scratch / "hk"),
        "separate (original)": HP.load([pc], lambda n: "search-team-separate" in n, scratch / "os"),
        "joint (original)": HP.load([pc], lambda n: "search-team-joint" in n, scratch / "oj"),
        "stronger separate (original)": HP.load([sc], lambda n: "search-team-separate" in n, scratch / "ok"),
        "heeding scripts": {**HP.load([R / "2026-11-14-team-fixes/outputs/team_runs_new.tar.xz"], lambda n: n.startswith("team_runs_heed/"), scratch / "h6"),
                            **HP.load([R / "2026-11-15-haiku-team-power/outputs/heed78_runs.tar.xz"], lambda n: True, scratch / "h78")},
    }
    keys = sorted(teams["heeding scripts"])
    complete = all(sorted(g) == keys for g in teams.values())
    for name, g in teams.items():
        assert all(x["match"] for x in g.values()), (name, "kills from outcomes differ from the summary")
    common = sorted(set.intersection(*(set(g) for g in teams.values())))
    maps = sorted({m for m, _ in common})
    by_map = {m: [k for k in common if k[0] == m] for m in maps}
    mean = statistics.mean
    L = [f"Hold-fire search teams: {len(common)} games common to every team (maps {maps[0]}-{maps[-1]}, variations "
         f"{sorted({v for _, v in common})}){'' if complete else ' -- PARTIAL: not every team has all 105 games'}.",
         "Kills counted from the turn outcomes match every game's summary: yes.", ""]
    L.append(f"  {'team':30}{'won':>5}{'kills':>7}{'base lost':>10}{'both out':>9}{'lives lost':>11}{'hits on mate':>13}")
    for name, g in teams.items():
        gs = [g[k] for k in common]
        L.append(f"  {name:30}{sum(x['won'] for x in gs):>5}{mean([x['kills'] for x in gs]):>7.2f}{sum(x['eagle'] for x in gs):>10}"
                 f"{sum(x['dead'] for x in gs):>9}{mean([x['lives'] for x in gs]):>11.2f}{mean([x['ff'] for x in gs]):>13.2f}")
    L += ["", "Differences, paired by map and variation (95% interval, maps resampled; exact sign-flip p by map for wins):"]

    def boot(f):
        rnd = random.Random(1)
        xs = sorted(f([maps[rnd.randrange(len(maps))] for _ in maps]) for _ in range(10_000))
        return xs[249], xs[9749]

    def line(label, x, y, field, scale, test):
        a, b = teams[x], teams[y]
        f = lambda ms: scale * mean([float(a[k][field]) - float(b[k][field]) for m in ms for k in by_map[m]])  # noqa: E731
        est, (lo, hi) = f(maps), boot(f)
        p = ""
        if test:
            per_map = [sum(int(a[k][field]) - int(b[k][field]) for k in by_map[m]) for m in maps]
            p = f"; p = {sign_flip_exact(per_map):.3g}"
        L.append(f"  {label:58}{est:+7.2f}  ({lo:+.2f} to {hi:+.2f}){p}{'  CLEAR' if lo > 0 or hi < 0 else ''}")

    line("PH1 wins: joint, hold - separate, hold (points)", "joint, hold", "separate, hold", "won", 100, True)
    line("PH2 wins: separate, hold - separate (points)", "separate, hold", "separate (original)", "won", 100, True)
    line("PH3 hits on the teammate: separate, hold - separate", "separate, hold", "separate (original)", "ff", 1, False)
    line("PH3 hits on the teammate: joint, hold - joint", "joint, hold", "joint (original)", "ff", 1, False)
    L.append("  Exploratory:")
    line("wins: stronger separate, hold - joint, hold (equal computation)", "stronger separate, hold", "joint, hold", "won", 100, True)
    line("wins: joint, hold - joint (points)", "joint, hold", "joint (original)", "won", 100, True)
    line("wins: stronger separate, hold - stronger separate", "stronger separate, hold", "stronger separate (original)", "won", 100, True)
    line("wins: separate, hold - heeding scripts (points)", "separate, hold", "heeding scripts", "won", 100, True)
    line("wins: joint, hold - heeding scripts (points)", "joint, hold", "heeding scripts", "won", 100, True)
    line("base lost: joint, hold - separate, hold (points)", "joint, hold", "separate, hold", "eagle", 100, False)
    line("both out: joint, hold - separate, hold (points)", "joint, hold", "separate, hold", "dead", 100, False)
    line("team kills: joint, hold - separate, hold", "joint, hold", "separate, hold", "kills", 1, False)
    for v in sorted({v for _, v in common}):
        ks = [k for k in common if k[1] == v]
        L.append(f"  variation {v}: wins " + ", ".join(f"{n} {sum(teams[n][k]['won'] for k in ks)}" for n in teams))
    text = "\n".join(L)
    print(text)
    if out:
        Path(out).write_text(text + "\n")


if __name__ == "__main__":
    main(*sys.argv[1:])
