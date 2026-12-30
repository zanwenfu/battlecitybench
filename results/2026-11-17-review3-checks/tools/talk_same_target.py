"""Does a message channel change how teammates divide their targets? Same target above the habits-based independence
level (results/2026-11-16-realistic-chance), talk against no talk, for Claude Haiku 5.5 (the first seed's 35 games and
the 70 replication games) and GPT-6 Luna (the first seed's 35 games). The senior reviewer's M3
(research_notes/blind_review_2026-11-17-paper3/review_senior.md). Exploratory: chosen after the results; saved games only.

    python3 -I results/2026-11-17-review3-checks/tools/talk_same_target.py [OUT]      # repo root
"""
import importlib.util
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
R = ROOT / "results"
sys.path.insert(0, str(ROOT / "python"))


def module(name, path):
    spec = importlib.util.spec_from_file_location(name, path)
    m = importlib.util.module_from_spec(spec)
    sys.modules[name] = m
    spec.loader.exec_module(m)
    return m


RC = module("realistic_chance", R / "2026-11-16-realistic-chance/tools/realistic_chance.py")


def main(out=None):
    talk6 = [R / "2026-11-14-talk-test/outputs" / f for f in ("sample_runs.tar.xz", "b1_runs.tar.xz", "b2_runs.tar.xz")]
    teams = {
        "Haiku, talk, seed 1": RC.load(talk6, lambda n: "-talk_" in n),
        "Haiku, no talk, seed 1": RC.load(talk6, lambda n: "-notalk_" in n and "_seed6." in n),
        "Haiku, talk, new games": RC.load([R / "2026-11-17-talk-replication/outputs/rep_runs.tar.xz"], lambda n: True),
        "Haiku, no talk, new games": RC.load([R / "2026-11-15-haiku-team-power/outputs/haiku78_runs.tar.xz"],
                                             lambda n: "_seed7." in n or "_seed8." in n),
        "Luna, talk, seed 1": RC.load([R / "2026-11-17-luna-teams-talk/outputs/luna_k_runs.tar.xz"], lambda n: True),
        "Luna, no talk, seed 1": RC.load([R / "2026-11-17-luna-teams-talk/outputs/luna_t_runs.tar.xz"], lambda n: "_seed6." in n),
    }
    for name, g in teams.items():
        want = 70 if "new games" in name else 35
        assert len(g) == want, (name, len(g))
    pairs = [("Haiku, talk, seed 1", "Haiku, no talk, seed 1"), ("Haiku, talk, new games", "Haiku, no talk, new games"),
             ("Luna, talk, seed 1", "Luna, no talk, seed 1")]
    for x, y in pairs:
        assert set(teams[x]) == set(teams[y]), (x, y)
    K = RC.draws()
    ones = RC.np.ones((1, 35))
    A = {n: RC.by_map(g) for n, g in teams.items()}
    P = {n: {lv: v[0] for lv, v in RC.above(a, ones).items()} for n, a in A.items()}
    D = {n: RC.above(a, K) for n, a in A.items()}
    L = ["Same target above each chance level, in points (95% intervals, maps resampled; the realistic-chance study's draws):"]
    for n, a in A.items():
        both = a["both"].sum()
        L.append(f"  {n:27} turns {int(both):5}  same {100 * a['same'].sum() / both:5.1f}%   habits {RC.fmt(P[n]['habits'], *RC.ci(D[n]['habits']))}"
                 f"   old {RC.fmt(P[n]['old'], *RC.ci(D[n]['old']))}")
    L.append("Talk minus no talk (paired by map and seed):")
    for x, y in pairs:
        for lv in ("habits", "old"):
            L.append(f"  {x.split(',')[0]}, {x.split(', ')[-1]:9} {lv:6}: {RC.fmt(P[x][lv] - P[y][lv], *RC.ci(D[x][lv] - D[y][lv]))}")
    published = {("Haiku, talk, seed 1", "old"): 0.3, ("Haiku, no talk, seed 1", "old"): 2.6}
    ok = all(round(P[n][lv], 1) == v for (n, lv), v in published.items())
    L.append(f"CHECK: the first seed's Haiku values reproduce the realistic-chance study's (old level +0.3 and +2.6): {'yes' if ok else 'NO'}.")
    text = "\n".join(L)
    print(text)
    if out:
        Path(out).write_text(text + "\n")


if __name__ == "__main__":
    main(*sys.argv[1:])
