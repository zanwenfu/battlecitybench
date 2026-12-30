"""The one Haiku's same target against the habits-based independence level (exploratory, added 17 Nov 2026 evening,
after the results, so the paper's wording matches its measure).

PJ3 was planned and tested against the old chance level (each tank picking at random among the enemies offered to it):
the one Haiku -6.5 points, the Haiku pair +3.7, difference -10.2 (-14.7 to -5.3). The paper's main text defines the
"independence level" as the habits level of results/2026-11-16-realistic-chance (each team's share of picks at each
nearness rank, given how many enemies are offered, applied to the two tanks independently and refitted in every
resample). This script computes the one Haiku and the Haiku pair against both levels with that study's own code and
the same 10,000 map resamples, so the old-level values must reproduce PJ3's.

    python3 -I results/2026-11-17-joint-control/tools/joint_habits.py SCRATCH_DIR [OUT]      # repo root; SCRATCH_DIR empty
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


JR = module("joint_report", R / "2026-11-17-joint-control/tools/joint_report.py")
RC = module("realistic_chance", R / "2026-11-16-realistic-chance/tools/realistic_chance.py")


def main(scratch, out=None):
    scratch = Path(scratch)
    assert not scratch.exists() or not any(scratch.iterdir()), "SCRATCH_DIR must be empty"
    split, _ = JR.split_archive(R / "2026-11-17-joint-control/outputs/joint_runs.tar.xz", scratch / "split")
    one = RC.load([split], lambda n: True)
    talk = [R / "2026-11-14-talk-test/outputs" / f for f in ("sample_runs.tar.xz", "b1_runs.tar.xz", "b2_runs.tar.xz")]
    pair = RC.load(talk, lambda n: "-notalk_" in n and "_seed6." in n)
    pair.update(RC.load([R / "2026-11-15-haiku-team-power/outputs/haiku78_runs.tar.xz"],
                        lambda n: "_seed7." in n or "_seed8." in n))
    assert len(one) == 105 and len(pair) == 105 and set(one) == set(pair), (len(one), len(pair))
    K = RC.draws()
    ones = RC.np.ones((1, 35))
    A = {"one Haiku": RC.by_map(one), "Haiku pair": RC.by_map(pair)}
    P = {n: {lv: v[0] for lv, v in RC.above(a, ones).items()} for n, a in A.items()}
    D = {n: RC.above(a, K) for n, a in A.items()}
    L = ["The one Haiku's same target against each chance level (points above it; 95% intervals, maps resampled, the "
         "realistic-chance study's 10,000 draws):"]
    for n, a in A.items():
        both = a["both"].sum()
        row = f"  {n:11} turns {int(both):5}  same {100 * a['same'].sum() / both:5.1f}%"
        for lv in ("old", "habits"):
            row += f"   {lv}: {RC.fmt(P[n][lv], *RC.ci(D[n][lv]))}"
        L.append(row)
    for lv in ("old", "habits"):
        d = D["one Haiku"][lv] - D["Haiku pair"][lv]
        L.append(f"  one Haiku minus the pair, {lv} level: {RC.fmt(P['one Haiku'][lv] - P['Haiku pair'][lv], *RC.ci(d))}")
    ok = round(P["one Haiku"]["old"] - P["Haiku pair"]["old"], 1) == -10.2 and round(P["Haiku pair"]["old"], 1) == 3.7
    L.append(f"CHECK: the old level reproduces PJ3 (-10.2; pair +3.7): {'yes' if ok else 'NO'}.")
    text = "\n".join(L)
    print(text)
    if out:
        Path(out).write_text(text + "\n")


if __name__ == "__main__":
    main(*sys.argv[1:])
