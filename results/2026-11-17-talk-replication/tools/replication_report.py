"""The talk replication's measures, as fixed in research_notes/talk_replication_plan_2026-11-17.md (free; saved game
records only; no game is played and no model is called).

    python3 -I results/2026-11-17-talk-replication/tools/replication_report.py SCRATCH_DIR [OUT]      # repo root

The talk games: outputs/rep_runs.tar.xz (maps 1-35 x variations 7-8, prompt 1.2-talk; the sample and both batches).
The games without the channel on the same maps and variations: the Haiku pair's (results/2026-11-15-haiku-team-power,
outputs/haiku78_runs.tar.xz). Variation 6's two arms: the talk test (results/2026-11-14-talk-test).

Talk minus no talk, paired by map and variation, as the paper computes each measure:
  PR1 standing still   pooled over every answer given on the field (the share whose move is "stop"), the label swap by
                       map for p (both variations of a map swap together), the maps resampled for the interval;
  PR2 nearer the eagle pooled over the turns with both tanks on the field (the nearer tank's distance from the eagle,
                       the larger of the row and column gaps, in cells), the same p and interval;
  PR3 first turn       each map's count of tanks that stay put at turn 1, talk minus no talk, over 2 tanks x 2
                       variations; exact sign-flip p by map;
  wins                 each map's wins, talk minus no talk; exact sign-flip p by map; also over all 105 games;
  team kills, same target above chance, hits on the teammate: two-sided, the maps resampled.
"""
import random
import re
import statistics
import sys
import tarfile
from pathlib import Path
import importlib.util
import json

ROOT = Path(__file__).resolve().parents[3]
R = ROOT / "results"
OUT_DIR = Path(__file__).resolve().parents[1] / "outputs"
YOU = re.compile(r"^YOU \(P[12]\): (.*)$", re.M)


def module(name, path):
    spec = importlib.util.spec_from_file_location(name, path)
    m = importlib.util.module_from_spec(spec)
    sys.modules[name] = m
    spec.loader.exec_module(m)
    return m


RV = module("review2_checks", R / "2026-11-16-review2-checks/tools/review2_checks.py")
HP = RV.HP
TALK6 = RV.TALK  # the talk test's archives (variation 6, both arms)


def load(archives, keep, dest):
    """(map, variation) -> the Haiku team test's per-game measures, plus the nearer tank's distances and turn 1."""
    games = HP.load(archives, keep, dest)
    for (m, v), g in games.items():
        path = next(dest.glob(f"{m}_{v}_*.jsonl"))
        t = HP.TR.game(str(path))
        g["near"] = t["near"]
        first = []
        for line in path.read_text().splitlines():
            r = json.loads(line)
            if r.get("type") == "turn" and r["turn"] == 1:
                for part in (r, r["p2"]):
                    y = YOU.search(part.get("prompt") or "")
                    assert y and not y.group(1).startswith("DESTROYED"), "both tanks are on the field at turn 1"
                    first.append((part.get("decision") or {}).get("move") == "stop")
        assert len(first) == 2
        g["first"] = sum(first)
        g["talk"] = bool(json.loads(path.read_text().splitlines()[0]).get("talk"))
    return games


def boot(maps, fn, n=10_000, seed=1):
    rnd = random.Random(seed)
    xs = sorted(fn([maps[rnd.randrange(len(maps))] for _ in maps]) for _ in range(n))
    return xs[int(0.025 * n)], xs[int(0.975 * n) - 1]


def main(scratch, out=None):
    scratch = Path(scratch)
    assert not scratch.exists() or not any(scratch.iterdir()), "SCRATCH_DIR must be empty"
    talk = load([OUT_DIR / "rep_runs.tar.xz"], lambda n: "_seed7." in n or "_seed8." in n, scratch / "talk78")
    notalk = load([R / "2026-11-15-haiku-team-power/outputs/haiku78_runs.tar.xz"], lambda n: "_seed7." in n or "_seed8." in n,
                  scratch / "notalk78")
    keys = sorted(talk)
    assert keys == sorted(notalk) and len(keys) == 70, (len(talk), len(notalk))
    assert all(talk[k]["talk"] for k in keys) and not any(notalk[k]["talk"] for k in keys)
    maps = sorted({m for m, _ in keys})
    by_map = {m: [k for k in keys if k[0] == m] for m in maps}
    mean = statistics.mean
    L = ["The talk replication: two Claude Haiku 5.5 teammates with the channel (1.2-talk) against the Haiku pair without it",
         f"(v1.2), {len(keys)} pairs: maps {maps[0]}-{maps[-1]} x variations 7-8. Unusable answers: talk "
         f"{sum(talk[k]['unusable'] for k in keys)} of {sum(talk[k]['answers'] for k in keys)}, no talk "
         f"{sum(notalk[k]['unusable'] for k in keys)} of {sum(notalk[k]['answers'] for k in keys)}. Kills from the turn "
         f"outcomes match every summary: {'yes' if all(g['match'] for g in list(talk.values()) + list(notalk.values())) else 'NO'}.", ""]

    def pooled(arm, ks, num, den):
        return sum(arm[k][num] for k in ks) / sum(arm[k][den] for k in ks)

    rows = []
    # PR1: standing still, pooled over the answers on the field
    per = {m: ((sum(talk[k]["still"] for k in by_map[m]), sum(talk[k]["field"] for k in by_map[m])),
               (sum(notalk[k]["still"] for k in by_map[m]), sum(notalk[k]["field"] for k in by_map[m]))) for m in maps}
    est, p = RV.swap_pooled(per)
    lo, hi = boot(maps, lambda ms: 100 * (sum(per[m][0][0] for m in ms) / sum(per[m][0][1] for m in ms)
                                          - sum(per[m][1][0] for m in ms) / sum(per[m][1][1] for m in ms)))
    rows.append(("PR1 standing still (points)", 100 * est, lo, hi, p, "label swap by map",
                 f"talk {100 * pooled(talk, keys, 'still', 'field'):.1f}%, no talk {100 * pooled(notalk, keys, 'still', 'field'):.1f}%"))
    # PR2: the nearer tank's distance from the eagle, pooled over turns
    per = {m: ((sum(sum(talk[k]["near"]) for k in by_map[m]), sum(len(talk[k]["near"]) for k in by_map[m])),
               (sum(sum(notalk[k]["near"]) for k in by_map[m]), sum(len(notalk[k]["near"]) for k in by_map[m]))) for m in maps}
    est, p = RV.swap_pooled(per)
    lo, hi = boot(maps, lambda ms: sum(per[m][0][0] for m in ms) / sum(per[m][0][1] for m in ms)
                  - sum(per[m][1][0] for m in ms) / sum(per[m][1][1] for m in ms))
    rows.append(("PR2 nearer tank from the eagle (cells)", est, lo, hi, p, "label swap by map",
                 f"talk {sum(per[m][0][0] for m in maps) / sum(per[m][0][1] for m in maps):.2f}, no talk "
                 f"{sum(per[m][1][0] for m in maps) / sum(per[m][1][1] for m in maps):.2f}"))
    # PR3: staying put at the first turn
    d = {m: sum(talk[k]["first"] - notalk[k]["first"] for k in by_map[m]) for m in maps}
    lo, hi = boot(maps, lambda ms: 100 * sum(d[m] for m in ms) / (4 * len(ms)))
    rows.append(("PR3 standing still at the first turn (points)", 100 * sum(d.values()) / (4 * len(maps)), lo, hi,
                 RV.sign_flip_exact(list(d.values())), "sign-flip, exact",
                 f"talk {sum(talk[k]['first'] for k in keys)} of {2 * len(keys)}, no talk {sum(notalk[k]['first'] for k in keys)} of {2 * len(keys)}"))
    # wins and the others, two-sided
    d = {m: sum(talk[k]["won"] - notalk[k]["won"] for k in by_map[m]) for m in maps}
    lo, hi = boot(maps, lambda ms: 100 * sum(d[m] for m in ms) / (2 * len(ms)))
    rows.append(("wins (points)", 100 * sum(d.values()) / len(keys), lo, hi, RV.sign_flip_exact(list(d.values())),
                 "sign-flip, exact", f"talk {sum(talk[k]['won'] for k in keys)}, no talk {sum(notalk[k]['won'] for k in keys)} of {len(keys)}"))
    for label, field in (("team kills", "kills"), ("hits on the teammate a game", "ff")):
        f = lambda ms, field=field: mean([talk[k][field] - notalk[k][field] for m in ms for k in by_map[m]])  # noqa: E731
        lo, hi = boot(maps, f)
        rows.append((label, f(maps), lo, hi, None, "", f"talk {mean([talk[k][field] for k in keys]):.2f}, no talk {mean([notalk[k][field] for k in keys]):.2f}"))

    def above(arm, ms):
        ks = [k for m in ms for k in by_map[m]]
        return 100 * (sum(arm[k]["same"] for k in ks) - sum(arm[k]["chance"] for k in ks)) / max(1, sum(arm[k]["both"] for k in ks))
    lo, hi = boot(maps, lambda ms: above(talk, ms) - above(notalk, ms))
    rows.append(("same target above chance (points)", above(talk, maps) - above(notalk, maps), lo, hi, None, "",
                 f"talk {above(talk, maps):+.1f}, no talk {above(notalk, maps):+.1f}"))
    L.append("Talk minus no talk on the 70 new games (95% intervals: the maps resampled with their variations):")
    for label, est, lo, hi, p, how, arms in rows:
        clear = "  CLEAR" if lo > 0 or hi < 0 else ""
        ptxt = f"; p = {p:.4f} ({how})" if p is not None else ""
        L.append(f"  {label:46}{est:+8.2f}  ({lo:+.2f} to {hi:+.2f}){ptxt}{clear}   [{arms}]")
    planned = [r for r in rows if r[0].startswith("PR")]
    adj = RV.holm([r[4] for r in planned])
    L.append("  Holm over PR1-PR3: " + ", ".join(f"{r[0].split()[0]} {a:.4f}" for r, a in zip(planned, adj)))
    for v in (7, 8):
        ks = [k for k in keys if k[1] == v]
        L.append(f"  variation {v}: wins talk {sum(talk[k]['won'] for k in ks)}, no talk {sum(notalk[k]['won'] for k in ks)} of {len(ks)}; "
                 f"standing still talk {100 * pooled(talk, ks, 'still', 'field'):.1f}%, no talk {100 * pooled(notalk, ks, 'still', 'field'):.1f}%")

    # all 105 games: add variation 6 (the talk test's two arms)
    talk6 = load(TALK6, lambda n: "-talk_" in n and "_seed6." in n, scratch / "talk6")
    notalk6 = load(TALK6, lambda n: "-notalk_" in n and "_seed6." in n, scratch / "notalk6")
    allt, alln = {**talk, **talk6}, {**notalk, **notalk6}
    k105 = sorted(allt)
    assert k105 == sorted(alln) and len(k105) == 105
    bm = {m: [k for k in k105 if k[0] == m] for m in maps}
    d = {m: sum(allt[k]["won"] - alln[k]["won"] for k in bm[m]) for m in maps}
    lo, hi = boot(maps, lambda ms: 100 * sum(d[m] for m in ms) / (3 * len(ms)))
    L += ["", "All 105 games (maps 1-35 x variations 6-8):",
          f"  wins talk {sum(allt[k]['won'] for k in k105)}, no talk {sum(alln[k]['won'] for k in k105)}: "
          f"{100 * sum(d.values()) / 105:+.1f} points ({lo:+.1f} to {hi:+.1f}); p = {RV.sign_flip_exact(list(d.values())):.4f} (sign-flip, exact); "
          f"detectable about {2.8 * (hi - lo) / 3.92:.1f} points"]
    per = {m: ((sum(allt[k]["still"] for k in bm[m]), sum(allt[k]["field"] for k in bm[m])),
               (sum(alln[k]["still"] for k in bm[m]), sum(alln[k]["field"] for k in bm[m]))) for m in maps}
    est, p = RV.swap_pooled(per)
    lo, hi = boot(maps, lambda ms: 100 * (sum(per[m][0][0] for m in ms) / sum(per[m][0][1] for m in ms)
                                          - sum(per[m][1][0] for m in ms) / sum(per[m][1][1] for m in ms)))
    L.append(f"  standing still {100 * est:+.1f} points ({lo:+.1f} to {hi:+.1f}); p = {p:.4f} (label swap by map)")
    f = lambda ms: mean([allt[k]["kills"] - alln[k]["kills"] for m in ms for k in bm[m]])  # noqa: E731
    lo, hi = boot(maps, f)
    L.append(f"  team kills {f(maps):+.2f} ({lo:+.2f} to {hi:+.2f})")
    text = "\n".join(L) + "\n"
    if out:
        Path(out).write_text(text)
    print(text)


if __name__ == "__main__":
    main(*sys.argv[1:3])
