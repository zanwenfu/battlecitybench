"""The coordination control's counted run (plan: research_notes/coordination_control_plan_2026-11-18.md, step 2): the
search teams under the rule the screen chose, against each other and against the same teams in the base game. Saved games
only; the measures are the paper's team measures (results/2026-11-15-haiku-team-power/tools/haiku_power.py: wins, base
lost, both out, team kills, hits on the teammate from the shooter's outcome line), paired by map and variation; 95%
intervals from 10,000 resamples of the maps with their variations (seed 1); exact two-sided sign-flip p by map for wins.
As results/2026-11-17-holdfire-control/tools/holdfire_report.py, whose base-game games this reads.

    python3 -I results/2026-11-18-coordination-control/tools/cc_report.py SCRATCH_DIR RULE_RUNS.tar.xz RULE [OUT]
RULE_RUNS holds three folders of logs, joint/, strong/ and sep/ (as the base game's archive): the search teams under RULE.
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


def main(scratch, rule_runs, rule, out=None):
    scratch = Path(scratch)
    assert not scratch.exists() or not any(scratch.iterdir()), "SCRATCH_DIR must be empty"
    base = R / "2026-11-17-holdfire-control/outputs/holdfire_runs.tar.xz"
    under = lambda folder: (lambda n: n.lstrip("./").startswith(folder))  # noqa: E731
    teams = {
        f"joint, {rule}": HP.load([rule_runs], under("joint/"), scratch / "rj"),
        f"stronger separate, {rule}": HP.load([rule_runs], under("strong/"), scratch / "rk"),
        f"separate, {rule}": HP.load([rule_runs], under("sep/"), scratch / "rs"),
        "joint, base game": HP.load([base], under("joint/"), scratch / "bj"),
        "stronger separate, base game": HP.load([base], under("strong/"), scratch / "bk"),
        "separate, base game": HP.load([base], under("sep/"), scratch / "bs"),
    }
    for name, g in teams.items():
        assert all(x["match"] for x in g.values()), (name, "kills from outcomes differ from the summary")
    common = sorted(set.intersection(*(set(g) for g in teams.values())))
    complete = all(len(g) == len(common) for g in teams.values()) and len(common) == 105
    maps = sorted({m for m, _ in common})
    by_map = {m: [k for k in common if k[0] == m] for m in maps}
    mean = statistics.mean
    L = [f"Coordination control, rule {rule}: {len(common)} games common to every team (maps {maps[0]}-{maps[-1]}, variations "
         f"{sorted({v for _, v in common})}){'' if complete else ' -- PARTIAL: not every team has all 105 games'}.",
         "Kills counted from the turn outcomes match every game's summary: yes.", ""]
    L.append(f"  {'team':32}{'won':>5}{'kills':>7}{'base lost':>10}{'both out':>9}{'lives lost':>11}{'hits on mate':>13}")
    for name, g in teams.items():
        gs = [g[k] for k in common]
        L.append(f"  {name:32}{sum(x['won'] for x in gs):>5}{mean([x['kills'] for x in gs]):>7.2f}{sum(x['eagle'] for x in gs):>10}"
                 f"{sum(x['dead'] for x in gs):>9}{mean([x['lives'] for x in gs]):>11.2f}{mean([x['ff'] for x in gs]):>13.2f}")
    L += ["", "Differences, paired by map and variation (95% interval, maps resampled; exact sign-flip p by map for wins):"]

    def boot(f):
        rnd = random.Random(1)
        xs = sorted(f([maps[rnd.randrange(len(maps))] for _ in maps]) for _ in range(10_000))
        return xs[249], xs[9749]

    def line(label, per_game, scale, test):
        """per_game(k): the paired difference for game k."""
        f = lambda ms: scale * mean([per_game(k) for m in ms for k in by_map[m]])  # noqa: E731
        est, (lo, hi) = f(maps), boot(f)
        p = f"; p = {sign_flip_exact([sum(per_game(k) for k in by_map[m]) for m in maps]):.3g}" if test else ""
        L.append(f"  {label:66}{est:+7.2f}  ({lo:+.2f} to {hi:+.2f}){p}{'  CLEAR' if lo > 0 or hi < 0 else ''}")

    def d(x, y, field):
        return lambda k: float(teams[x][k][field]) - float(teams[y][k][field])

    def dd(x, y, bx, by, field):
        return lambda k: d(x, y, field)(k) - d(bx, by, field)(k)

    J, K, S = f"joint, {rule}", f"stronger separate, {rule}", f"separate, {rule}"
    BJ, BK, BS = "joint, base game", "stronger separate, base game", "separate, base game"
    line(f"CC1 wins: joint - stronger separate, {rule} (points)", d(J, K, "won"), 100, True)
    line("CC2 wins: that difference minus the base game's (points)", dd(J, K, BJ, BK, "won"), 100, True)
    L.append("  Secondary:")
    line(f"wins: joint - separate, {rule} (points)", d(J, S, "won"), 100, True)
    line("wins: that difference minus the base game's (points)", dd(J, S, BJ, BS, "won"), 100, True)
    line(f"team kills: joint - stronger separate, {rule}", d(J, K, "kills"), 1, False)
    line(f"base lost: joint - stronger separate, {rule} (points)", d(J, K, "eagle"), 100, False)
    line(f"both out: joint - stronger separate, {rule} (points)", d(J, K, "dead"), 100, False)
    line(f"wins: joint, {rule} - joint, base game (points)", d(J, BJ, "won"), 100, True)
    line(f"wins: stronger separate, {rule} - stronger separate, base game (points)", d(K, BK, "won"), 100, True)
    for v in sorted({v for _, v in common}):
        ks = [k for k in common if k[1] == v]
        L.append(f"  variation {v}: wins " + ", ".join(f"{n} {sum(teams[n][k]['won'] for k in ks)}" for n in teams))
    text = "\n".join(L)
    print(text)
    if out:
        Path(out).write_text(text + "\n")


if __name__ == "__main__":
    main(*sys.argv[1:])
