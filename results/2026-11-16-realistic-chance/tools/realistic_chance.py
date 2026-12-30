"""Same target against a chance level that accounts for distance (Part A), and noise at a few games an arm (Part B).
Plan, fixed before any number: research_notes/realistic_chance_plan_2026-11-16.md. Free: saved game records only; no
model, no replay.

    python3 -I results/2026-11-16-realistic-chance/tools/realistic_chance.py [OUT]      # repo root

Part A. Turns counted: both teammates go for an enemy (group_text.target); same: the same enemy. Offered: the enemies
with a clear shot in LINES OF FIRE or a spot in WHERE TO SHOOT FROM (talk_report.offered, as in the published values).
Nearness: a clear shot now comes first, by the shot's distance; then spots, by the time to get there the text states;
ties keep the text's order (as in results/2026-11-13-ffa-targets). Chance levels:
  old      each tank at random among its offered enemies (the published level);
  habits   each team's share of picks at each nearness rank (1, 2, 3, 4+) given the number offered (1, 2, 3, 4+), pooled
           over both tanks, fitted on the counted turns and refitted in every resample. A turn's chance is the sum, over
           enemies offered to both, of the product of the two tanks' probabilities; the 4+ share is split evenly;
  nearest  1 if the two tanks' nearest offered enemies are the same, else 0.
Intervals: 95%, maps resampled with their variations, the same 10,000 draws as the published values (random.Random(1),
35 map indices a draw).
Part B. The Haiku pair's 35 games played twice (API, 2 Nov; command line, the talk test's no-talk arm, variation 6):
100,000 draws of k maps (k = 3, 5, 9, 15), the same maps in both arms or different maps (numpy, seed 1).
"""
import importlib.util
import json
import random
import re
import sys
import tarfile
from pathlib import Path

import numpy as np

ROOT = Path(__file__).resolve().parents[3]
R = ROOT / "results"
OUT = Path(__file__).resolve().parents[1] / "outputs"
SEED = re.compile(r"_stage(\d+)_seed(\d+)\.jsonl$")
LOF_D = re.compile(r"^enemy ([A-Z]+|\d+) \(.*?\) at ([0-9.]+) cells, clear shot")
SPOT_T = re.compile(r"^\s+Enemy ([A-Z]+|\d+) \(.*?\): drive (up|down|left|right) ([0-9.]+) cells to [^,]+, then face "
                    r"(up|down|left|right): clear shot at [0-9.]+ cells; about ([0-9.]+) (turns?|frames?)")
FRAMES_A_TURN = 30
MAPS = list(range(1, 36))
N_BOOT = 10_000
OFFSET = {1: 0, 2: 1, 3: 3, 4: 6}  # 10 cells: (offered 1: rank 1), (2: 1, 2), (3: 1-3), (4+: 1, 2, 3, 4+)
SAME_CLASS = np.array([[1.0 if c1 == c2 else 0.0 for c2 in [1, 2, 2, 3, 3, 3, 4, 4, 4, 4]] for c1 in [1, 2, 2, 3, 3, 3, 4, 4, 4, 4]])


def module(name, path):
    spec = importlib.util.spec_from_file_location(name, path)
    m = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(m)
    return m


TO = module("team_outcomes", R / "2026-11-15-team-control/tools/team_outcomes.py")
TR, GT = TO.TR, TO.TR.GT


def cls(r, n):
    return OFFSET[min(n, 4)] + min(r, 4) - 1


def weight(r, n):
    return 1.0 / (n - 3) if n >= 4 and r >= 4 else 1.0


def nearness(text):
    """The offered enemies, nearest first."""
    offer = {}
    for _, rest in GT.lof(text).items():
        if m := LOF_D.match(rest):
            offer.setdefault(m.group(1), []).append((0, float(m.group(2))))
    for line in GT.section(text, "WHERE TO SHOOT FROM"):
        if m := SPOT_T.match(line):
            frames = float(m.group(5)) * (FRAMES_A_TURN if m.group(6).startswith("turn") else 1)
            offer.setdefault(m.group(1), []).append((1, frames))
    order = sorted(offer, key=lambda e: min(offer[e]))
    assert set(order) == TR.offered(text), ("nearness misses an offered enemy", set(order), TR.offered(text))
    return order


def game(lines):
    """Per-game sums and the counted turns, checked against the published code's per-game values."""
    stage, pub = TO.measure(lines)
    recs = [json.loads(x) for x in lines if x.strip()]
    turns = []
    g = {"both": 0, "same": 0, "old": 0.0, "nearest": 0, "near_picks": 0, "counts": np.zeros(10), "M": np.zeros((10, 10))}
    for t in (r for r in recs if r["type"] == "turn"):
        p1, d1, p2, d2 = t.get("prompt"), t.get("decision"), t["p2"].get("prompt"), t["p2"].get("decision")
        t1, t2 = GT.target(p1, d1), GT.target(p2, d2)
        if not (t1 and t2):
            continue
        o1, o2 = nearness(p1), nearness(p2)
        n1, n2, r1, r2 = len(o1), len(o2), o1.index(t1) + 1, o2.index(t2) + 1
        g["both"] += 1
        g["same"] += t1 == t2
        g["old"] += len(set(o1) & set(o2)) / (n1 * n2)
        g["nearest"] += o1[0] == o2[0]
        g["near_picks"] += (r1 == 1) + (r2 == 1)
        g["counts"][cls(r1, n1)] += 1
        g["counts"][cls(r2, n2)] += 1
        for e in set(o1) & set(o2):
            a, b = o1.index(e) + 1, o2.index(e) + 1
            g["M"][cls(a, n1), cls(b, n2)] += weight(a, n1) * weight(b, n2)
        turns.append((o1, o2, t1, t2))
    assert (g["both"], g["same"]) == (pub["both"], pub["same"]) and abs(g["old"] - pub["chance"]) < 1e-9, "differs from the published code"
    return stage, {**g, "kills": pub["kills"], "won": pub["won"], "turns": turns}


def load(archives, keep):
    games = {}
    for archive in archives:
        with tarfile.open(archive) as tar:
            for m in tar.getmembers():
                hit = SEED.search(m.name)
                if m.isfile() and hit and keep(m.name):
                    key = (int(hit.group(1)), int(hit.group(2)))
                    assert key not in games, ("two games for", key, m.name)
                    stage, g = game(tar.extractfile(m).read().decode().splitlines())
                    assert stage == key[0]
                    games[key] = g
    return games


def teams():
    talk = [R / "2026-11-14-talk-test/outputs" / f for f in ("sample_runs.tar.xz", "b1_runs.tar.xz", "b2_runs.tar.xz")]
    new = R / "2026-11-14-team-fixes/outputs/team_runs_new.tar.xz"
    ctl = R / "2026-11-15-team-control/outputs/team_runs_ctl.tar.xz"
    hp = R / "2026-11-15-haiku-team-power/outputs"
    haiku = load(talk, lambda n: "-notalk_" in n and "_seed6." in n)
    haiku.update(load([hp / "haiku78_runs.tar.xz"], lambda n: "_seed7." in n or "_seed8." in n))
    heed = load([new], lambda n: n.startswith("team_runs_heed/"))
    heed.update(load([hp / "heed78_runs.tar.xz"], lambda n: True))
    six = lambda g: {k: v for k, v in g.items() if k[1] == 6}  # noqa: E731
    T = {
        "Haiku pair (105)": haiku,
        "heeding scripts (105)": heed,
        "Haiku pair, API (35)": load([R / "2026-11-02-team/logs/team-haiku.tar.xz"], lambda n: True),
        "Haiku pair, no talk (35)": six(haiku),
        "Haiku pair, talk (35)": load(talk, lambda n: "-talk_" in n),
        "careful scripts (35)": load([R / "2026-11-14-group-additions/outputs/team_script_runs.tar.xz"], lambda n: True),
        "heeding scripts (35)": six(heed),
        "splitting scripts (35)": load([new], lambda n: n.startswith("team_runs_split/")),
        "guard and hunt (35)": load([ctl], lambda n: n.startswith("team_runs_guard/")),
        "focus fire (35)": load([ctl], lambda n: n.startswith("team_runs_focus/")),
    }
    for name, g in T.items():
        want = 105 if "(105)" in name else 35
        assert len(g) == want and sorted({m for m, _ in g}) == MAPS, (name, len(g))
        if want == 35:
            assert len({v for _, v in g}) == 1, name
    return T


def by_map(g):
    """Per-map sums (a map's variations together), as arrays over maps 1-35."""
    a = {f: np.zeros(35) for f in ("both", "same", "old", "nearest", "near_picks")}
    a["counts"], a["M"] = np.zeros((35, 10)), np.zeros((35, 10, 10))
    for (m, _), x in g.items():
        for f in ("both", "same", "old", "nearest", "near_picks", "counts", "M"):
            a[f][m - 1] += x[f]
    return a


def draws():
    rnd = random.Random(1)
    K = np.zeros((N_BOOT, 35))
    for d in range(N_BOOT):
        for _ in MAPS:
            K[d, rnd.randrange(35)] += 1
    return K


def habits_chance(C, MM):
    denom = C @ SAME_CLASS
    q = np.divide(C, denom, out=np.zeros_like(C), where=denom > 0)
    return np.einsum("di,dij,dj->d", q, MM, q)


def above(a, K):
    """Above chance in points, under each level, for the weights in K (one row a draw)."""
    S, B = K @ a["same"], K @ a["both"]
    MM = (K @ a["M"].reshape(35, 100)).reshape(-1, 10, 10)
    return {"old": 100 * (S - K @ a["old"]) / B, "habits": 100 * (S - habits_chance(K @ a["counts"], MM)) / B,
            "nearest": 100 * (S - K @ a["nearest"]) / B}


def ci(xs):
    xs = np.sort(xs)
    return xs[int(0.025 * len(xs))], xs[int(0.975 * len(xs)) - 1]


def fmt(point, lo, hi):
    return f"{point:+5.1f} ({lo:+.1f} to {hi:+.1f})"


def fitted_q(counts):
    denom = counts @ SAME_CLASS
    return np.divide(counts, denom, out=np.zeros_like(counts), where=denom > 0)


def draw_rank(n, q, rnd):
    p = [q[cls(r, n)] * weight(r, n) for r in range(1, n + 1)]
    return rnd.choices(range(1, n + 1), weights=p)[0]


def planted(g, K):
    """Checks broken on purpose, on one team's texts: independent redraws from the fitted habits, and a copying tank."""
    a = by_map(g)
    q = fitted_q(a["counts"].sum(0))
    M = a["M"].sum(0)
    both = a["both"].sum()
    rnd = random.Random(2)
    sims = []
    for _ in range(20):
        same, counts = 0, np.zeros(10)
        for x in g.values():
            for o1, o2, _, _ in x["turns"]:
                r1, r2 = draw_rank(len(o1), q, rnd), draw_rank(len(o2), q, rnd)
                same += o1[r1 - 1] == o2[r2 - 1]
                counts[cls(r1, len(o1))] += 1
                counts[cls(r2, len(o2))] += 1
        qs = fitted_q(counts)
        sims.append(100 * (same - qs @ M @ qs) / both)
    rnd = random.Random(3)
    b = {f: a[f].copy() for f in ("both", "old", "nearest", "M")}
    b["same"], b["counts"] = np.zeros(35), np.zeros((35, 10))
    for (m, _), x in g.items():
        for o1, o2, t1, t2 in x["turns"]:
            if t1 in o2 and rnd.random() < 0.5:
                t2 = t1
            b["same"][m - 1] += t1 == t2
            b["counts"][m - 1, cls(o1.index(t1) + 1, len(o1))] += 1
            b["counts"][m - 1, cls(o2.index(t2) + 1, len(o2))] += 1
    point = above(b, np.ones((1, 35)))["habits"][0]
    lo, hi = ci(above(b, K)["habits"])
    return sims, point, lo, hi


def part_b(api, cli, L):
    A = np.array([api[(m, 6)]["kills"] for m in MAPS], float)
    C = np.array([cli[(m, 6)]["kills"] for m in MAPS], float)
    WA = np.array([api[(m, 6)]["won"] for m in MAPS], float)
    WC = np.array([cli[(m, 6)]["won"] for m in MAPS], float)
    L += ["", "PART B. Noise at a few games an arm: the Haiku pair's 35 games played twice (API, 2 Nov; command line, "
          "the talk test's no-talk arm, variation 6).",
          f"  All 35: kills {A.mean():.2f} (API) and {C.mean():.2f} (command line); wins {int(WA.sum())} and {int(WC.sum())}.",
          "  100,000 draws of k maps (numpy, seed 1). Kills: the middle 95% of (one arm's mean - the other's), and the share "
          "of draws whose difference is at least 7% or 30% of the two arms' mean in that draw. Wins: the share of draws "
          "whose win counts differ.",
          f"  {'k':>3}  {'maps':10}{'kills difference, middle 95%':>30}{'as % of the mean':>18}{'>= 7%':>8}{'>= 30%':>8}{'wins differ':>13}"]
    rng = np.random.default_rng(1)
    res = {}
    for k in (3, 5, 9, 15):
        idx = np.argsort(rng.random((100_000, 35)), axis=1)
        for design in ("same", "different"):
            ia, ib = (idx[:, :k], idx[:, :k]) if design == "same" else (idx[:, :k], idx[:, k:2 * k])
            ma, mc = A[ia].mean(1), C[ib].mean(1)
            d = ma - mc
            rel = np.abs(d) / ((ma + mc) / 2)
            wins = (WA[ia].sum(1) != WC[ib].sum(1)).mean()
            lo, hi = np.percentile(d, [2.5, 97.5])
            plo, phi = np.percentile(100 * d / ((ma + mc) / 2), [2.5, 97.5])
            res[(k, design)] = {"7": (rel >= 0.07).mean(), "30": (rel >= 0.30).mean(), "wins": wins}
            L.append(f"  {k:>3}  {design:10}{f'{lo:+.2f} to {hi:+.2f} kills':>30}{f'{plo:+.0f}% to {phi:+.0f}%':>18}"
                     f"{100 * (rel >= 0.07).mean():>7.0f}%{100 * (rel >= 0.30).mean():>7.1f}%{100 * wins:>12.0f}%")
    return res


def main(out=None):
    T = teams()
    K = draws()
    ones = np.ones((1, 35))
    A = {name: by_map(g) for name, g in T.items()}
    P = {name: {lv: v[0] for lv, v in above(a, ones).items()} for name, a in A.items()}
    D = {name: above(a, K) for name, a in A.items()}
    L = ["Same target against a chance level that accounts for distance (plan: research_notes/realistic_chance_plan_2026-11-16.md).",
         "Every counted turn and the old level match the published code's per-game values (checked game by game); every "
         "offered enemy has a nearness.", ""]

    published = {"Haiku pair (105)": 3.7, "heeding scripts (105)": 2.5, "Haiku pair, API (35)": 6.5,
                 "Haiku pair, no talk (35)": 2.6, "Haiku pair, talk (35)": 0.3, "careful scripts (35)": 1.5,
                 "heeding scripts (35)": 2.5, "splitting scripts (35)": -7.8, "guard and hunt (35)": 3.9, "focus fire (35)": 9.1}
    ok = all(round(P[n]["old"], 1) == v for n, v in published.items())
    L.append("CHECK 1. The old level reproduces the published values: " + ("yes" if ok else "NO") + " ("
             + ", ".join(f"{n.split(' (')[0]} {P[n]['old']:+.1f}" for n in published) + ").")
    hk = D["Haiku pair (105)"]["old"] - D["heeding scripts (105)"]["old"]
    L.append(f"  Haiku pair minus heeding (105), old level: {fmt(P['Haiku pair (105)']['old'] - P['heeding scripts (105)']['old'], *ci(hk))}"
             " (published +1.17, -1.96 to +4.27).")
    tk = D["Haiku pair, talk (35)"]["old"] - D["Haiku pair, no talk (35)"]["old"]
    L.append(f"  Talk minus no talk, old level: {fmt(P['Haiku pair, talk (35)']['old'] - P['Haiku pair, no talk (35)']['old'], *ci(tk))}"
             " (published -2.3, -7.7 to +2.8, from the talk report's own resampling).")
    sims, cp, clo, chi = planted(T["heeding scripts (105)"], K)
    L.append(f"CHECK 2. Broken on purpose, on the heeding team's 105 games: (a) both tanks' picks redrawn independently from the "
             f"fitted habits, 20 times: above the habits level {np.mean(sims):+.2f} on average ({min(sims):+.1f} to "
             f"{max(sims):+.1f}); {'passes' if abs(np.mean(sims)) <= 1.5 else 'FAILS'} (within 1.5 points). (b) the second "
             f"tank copies the first's pick on a random half of the turns where it is offered it: {fmt(cp, clo, chi)}; "
             f"{'passes' if clo > 0 else 'FAILS'} (clearly positive).")

    L += ["", "PART A. Same target above chance, in points (95% interval, maps resampled):",
          f"  {'team':26}{'turns':>6}{'same':>7}{'nearest picked':>15}   {'old level (random)':>22}   {'habits level (primary)':>24}"
          f"   {'nearest-first level':>22}   chance: old, habits, nearest"]
    for name, a in A.items():
        both = a["both"].sum()
        row = f"  {name:26}{int(both):>6}{100 * a['same'].sum() / both:>6.1f}%{100 * a['near_picks'].sum() / (2 * both):>14.1f}%"
        for lv in ("old", "habits", "nearest"):
            row += f"   {fmt(P[name][lv], *ci(D[name][lv])):>22}"
        ch = {lv: 100 * a["same"].sum() / both - P[name][lv] for lv in ("old", "habits", "nearest")}
        L.append(row + f"   {ch['old']:.1f}%, {ch['habits']:.1f}%, {ch['nearest']:.1f}%")

    L += ["", "Paired differences (same draws for both teams):"]
    pairs = [("Haiku pair (105)", "heeding scripts (105)"), ("Haiku pair, talk (35)", "Haiku pair, no talk (35)"),
             ("Haiku pair, API (35)", "Haiku pair, no talk (35)")]
    PD = {}
    for x, y in pairs:
        row = f"  {x} minus {y}:"
        for lv in ("old", "habits", "nearest"):
            PD[(x, lv)] = (P[x][lv] - P[y][lv], *ci(D[x][lv] - D[y][lv]))
            row += f"  {lv} {fmt(*PD[(x, lv)])}"
        L.append(row)

    def held(c):
        return "HELD" if c else "NOT HELD"

    sp, fo = D["splitting scripts (35)"]["habits"], D["focus fire (35)"]["habits"]
    hd, ca = "heeding scripts (105)", "careful scripts (35)"
    within = lambda n, w: abs(P[n]["habits"]) <= w and ci(D[n]["habits"])[0] <= 0 <= ci(D[n]["habits"])[1]  # noqa: E731
    hh = PD[("Haiku pair (105)", "habits")]
    tt = PD[("Haiku pair, talk (35)", "habits")]
    L += ["", "Predictions (plan):",
          f"  PA1 splitting below and focus above the habits level, each interval excluding 0: "
          f"{held(ci(sp)[1] < 0 and ci(fo)[0] > 0)}",
          f"  PA2 heeding (105) and careful (35) within 3 points of the habits level, 0 inside: {held(within(hd, 3) and within(ca, 3))}",
          f"  PA3 Haiku pair (105) within 4 points, and Haiku minus heeding with 0 inside: "
          f"{held(abs(P['Haiku pair (105)']['habits']) <= 4 and hh[1] <= 0 <= hh[2])}",
          f"  PA4 talk minus no talk with 0 inside (habits): {held(tt[1] <= 0 <= tt[2])}",
          f"  PA5 the nearest-first level gives splitting below and focus above (points): "
          f"{held(P['splitting scripts (35)']['nearest'] < 0 and P['focus fire (35)']['nearest'] > 0)}"]

    L += ["", "EXPLORATORY, added after the results (PA2 failed, so the plan's branch keeps team-against-script comparisons):",
          "  Each team minus the heeding scripts on the same 35 games (variation 6), same draws, points:"]
    ref = "heeding scripts (35)"
    for x in ("careful scripts (35)", "splitting scripts (35)", "focus fire (35)", "guard and hunt (35)",
              "Haiku pair, no talk (35)", "Haiku pair, talk (35)", "Haiku pair, API (35)"):
        L.append(f"    {x:26}" + "".join(f"  {lv} {fmt(P[x][lv] - P[ref][lv], *ci(D[x][lv] - D[ref][lv]))}"
                                          for lv in ("old", "habits", "nearest")))
    L.append("  Why the levels barely differ: counted turns where each tank is offered only one enemy, or at most two:")
    for name, g in T.items():
        ns = [(len(o1), len(o2)) for x in g.values() for o1, o2, _, _ in x["turns"]]
        L.append(f"    {name:26}{100 * sum(a == b == 1 for a, b in ns) / len(ns):5.1f}% one each; "
                 f"{100 * sum(a <= 2 and b <= 2 for a, b in ns) / len(ns):5.1f}% at most two each")

    res = part_b(T["Haiku pair, API (35)"], T["Haiku pair, no talk (35)"], L)
    L += ["", "Predictions (plan):",
          f"  PB1 at 3 games an arm, same maps, kills differ by 7% or more in at least 40% of draws: "
          f"{held(res[(3, 'same')]['7'] >= 0.40)} ({100 * res[(3, 'same')]['7']:.0f}%)",
          f"  PB2 at 9 games an arm, same maps, 30% or more in under 5% of draws: {held(res[(9, 'same')]['30'] < 0.05)} "
          f"({100 * res[(9, 'same')]['30']:.2f}%)",
          f"  PB3 at 3 games an arm, same maps, the win counts differ in at least 40% of draws: "
          f"{held(res[(3, 'same')]['wins'] >= 0.40)} ({100 * res[(3, 'same')]['wins']:.0f}%)"]
    text = "\n".join(L) + "\n"
    path = Path(out) if out else OUT / "realistic_chance.txt"
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(text)
    print(text)


if __name__ == "__main__":
    main(*sys.argv[1:2])
