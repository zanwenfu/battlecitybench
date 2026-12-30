"""Checks asked for by the fourth blind review of the workshop paper (18 Nov 2026; free; saved records only, no game is
played and no model is called). Review: research_notes/blind_review_2026-11-18-paper4/review_senior.md.

    python3 -I results/2026-11-18-review4-checks/tools/review4_checks.py SCRATCH_DIR [OUT]      # repo root

1. Hits on the teammate a game for the two search teams holding fire (levels, not differences), with 95% intervals from
   10,000 resamples of the maps (seed 1), to judge the predictions "below 1 a game" on the interval (review m3).
2. Talk and outcomes (review M3, point d): over the 105 paired games, talking against silent Haiku teams: wins, games lost
   by the base and games lost with both tanks out; and, across games, whether standing still goes with winning or losing:
   the slope of each outcome on the share of answers standing still, within map and arm (each game's share and outcome
   minus its map-and-arm mean), in points of the outcome per 10 points of standing still, maps resampled.
3. Games each team and talk comparison of wins needs (review M4): from each comparison's 95% interval over 105 paired
   games, its standard error (interval width / 3.92), the smallest difference 105 games detect with 80% power at a
   two-sided 5% level (2.80 standard errors), and the games needed to detect the observed difference with that power
   (105 x (2.80 x SE / |difference|)^2). A normal approximation; percentile intervals over 35 maps run a little narrow,
   so the counts are if anything low.
"""
import random
import statistics
import sys
import importlib.util
from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
R = ROOT / "results"


def module(name, path):
    spec = importlib.util.spec_from_file_location(name, path)
    m = importlib.util.module_from_spec(spec)
    sys.modules[name] = m
    spec.loader.exec_module(m)
    return m


RR = module("replication_report", R / "2026-11-17-talk-replication/tools/replication_report.py")
HP = RR.HP


def boot(maps, fn, n=10_000, seed=1):
    rnd = random.Random(seed)
    xs = sorted(fn([maps[rnd.randrange(len(maps))] for _ in maps]) for _ in range(n))
    return xs[int(0.025 * n)], xs[int(0.975 * n) - 1]


def main(scratch, out=None):
    scratch = Path(scratch)
    assert not scratch.exists() or not any(scratch.iterdir()), "SCRATCH_DIR must be empty"
    L = []

    # 1. hits on the teammate a game, holding fire
    hold = R / "2026-11-17-holdfire-control/outputs/holdfire_runs.tar.xz"
    L.append("1. Hits on the teammate a game, search teams holding fire (105 games each; maps resampled):")
    for name, prefix in (("separate, hold", "sep/"), ("joint, hold", "joint/"), ("stronger separate, hold", "strong/")):
        g = HP.load([hold], lambda n, p=prefix: n.lstrip("./").startswith(p), scratch / prefix.strip("/"))
        assert len(g) == 105 and all(x["match"] for x in g.values()), name
        maps = sorted({m for m, _ in g})
        per = {m: [g[k]["ff"] for k in g if k[0] == m] for m in maps}
        f = lambda ms: statistics.mean([x for m in ms for x in per[m]])  # noqa: E731
        lo, hi = boot(maps, f)
        L.append(f"   {name:26} {f(maps):.2f} a game ({lo:.2f} to {hi:.2f})")

    # 2. talk and outcomes, all 105 paired games (variation 6: the talk test's two arms; 7-8: the replication and the
    # Haiku pair's games), loaded exactly as the talk replication's report loads them
    talk = RR.load([RR.OUT_DIR / "rep_runs.tar.xz"], lambda n: "_seed7." in n or "_seed8." in n, scratch / "talk78")
    notalk = RR.load([R / "2026-11-15-haiku-team-power/outputs/haiku78_runs.tar.xz"],
                     lambda n: "_seed7." in n or "_seed8." in n, scratch / "notalk78")
    talk.update(RR.load(RR.TALK6, lambda n: "-talk_" in n and "_seed6." in n, scratch / "talk6"))
    notalk.update(RR.load(RR.TALK6, lambda n: "-notalk_" in n and "_seed6." in n, scratch / "notalk6"))
    keys = sorted(talk)
    assert keys == sorted(notalk) and len(keys) == 105
    assert all(talk[k]["talk"] for k in keys) and not any(notalk[k]["talk"] for k in keys)
    maps = sorted({m for m, _ in keys})
    by_map = {m: [k for k in keys if k[0] == m] for m in maps}
    L += ["", "2. Talk and outcomes over the 105 paired games (talk minus no talk; maps resampled):"]
    for field, label in (("won", "wins"), ("eagle", "base lost"), ("dead", "both tanks out")):
        d = {m: sum(int(talk[k][field]) - int(notalk[k][field]) for k in by_map[m]) for m in maps}
        lo, hi = boot(maps, lambda ms: 100 * sum(d[m] for m in ms) / (3 * len(ms)))
        L.append(f"   {label:16} talk {sum(int(talk[k][field]) for k in keys):3d}, no talk {sum(int(notalk[k][field]) for k in keys):3d}: "
                 f"{100 * sum(d.values()) / 105:+.1f} points ({lo:+.1f} to {hi:+.1f})")
    games = [(m, "talk", talk[k]) for m in maps for k in by_map[m]] + [(m, "notalk", notalk[k]) for m in maps for k in by_map[m]]
    share = lambda g: 100 * g["still"] / g["field"]  # noqa: E731
    L.append(f"   standing still: talk {statistics.mean(share(g) for _, a, g in games if a == 'talk'):.1f}% of answers, "
             f"no talk {statistics.mean(share(g) for _, a, g in games if a == 'notalk'):.1f}% (mean of games)")
    L += ["", "   Across games, within map and arm: each outcome against the share of answers standing still (slope in points",
          "   of the outcome per 10 points of standing still; 210 games; maps resampled):"]
    groups = {}
    for m, a, g in games:
        groups.setdefault((m, a), []).append(g)

    def slope(ms, field):
        xs, ys = [], []
        for m in ms:
            for a in ("talk", "notalk"):
                gs = groups[(m, a)]
                mx = statistics.mean(share(g) for g in gs)
                my = statistics.mean(int(g[field]) for g in gs)
                xs += [share(g) - mx for g in gs]
                ys += [100 * (int(g[field]) - my) for g in gs]
        sxx = sum(x * x for x in xs)
        return 10 * sum(x * y for x, y in zip(xs, ys)) / sxx if sxx else 0.0

    for field, label in (("won", "won"), ("eagle", "base lost"), ("dead", "both tanks out")):
        lo, hi = boot(maps, lambda ms, f=field: slope(ms, f))
        L.append(f"   {label:16} {slope(maps, field):+.1f} points per 10 points of standing still ({lo:+.1f} to {hi:+.1f})")

    # 3. games needed for the team and talk comparisons of wins
    comps = [
        ("Joint - separate search", 12.4, 3.8, 21.0),
        ("Stronger separate - joint (equal computation)", 11.4, 1.0, 21.9),
        ("Joint - separate, both holding fire", 6.7, -1.9, 15.2),
        ("Stronger separate - joint, both holding fire", 17.1, 4.8, 30.5),
        ("Heeding scripts - separate search", 14.3, 1.9, 26.7),
        ("Haiku pair - heeding scripts", 0.0, -11.4, 10.5),
        ("One Haiku, both tanks - Haiku pair", -1.0, -11.4, 9.5),
        ("Luna pair - heeding scripts", 1.9, -9.5, 12.4),
        ("Talk - no talk, wins", -5.7, -14.3, 2.9),
    ]
    L += ["", "3. Games each comparison of wins needs (80% power, two-sided 5%, normal approximation from the interval):",
          f"   {'comparison':48}{'difference':>11}{'SE':>7}{'detects at 105':>16}{'games to detect it':>20}"]
    for name, est, lo, hi in comps:
        se = (hi - lo) / 3.92
        mde = 2.80 * se
        need = f"{105 * (mde / abs(est)) ** 2:,.0f}" if est else "--"
        L.append(f"   {name:48}{est:+11.1f}{se:7.2f}{mde:16.1f}{need:>20}")
    text = "\n".join(L) + "\n"
    print(text)
    if out:
        Path(out).write_text(text)


if __name__ == "__main__":
    main(*sys.argv[1:])
