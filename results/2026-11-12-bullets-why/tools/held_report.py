"""The report of held_whatif.py (free; reads its rows). Plan: research_notes/held_shots_plan_2026-11-12.md.

    python3 -I results/2026-11-12-bullets-why/tools/held_report.py OUTDIR > outputs/held_report.txt       # repo root
"""
import json
import random
import sys
from collections import Counter
from pathlib import Path

MODELS = ["Opus", "Sol", "Sonnet", "Haiku", "Luna", "GLM"]
OWN_RATE = {"Opus": 0.44, "Sol": 0.48}   # kills a bullet under the rule (bullets_why.txt)


def boot(rows, fn, n=10000):
    maps = sorted({r["map"] for r in rows})
    by = {m: [r for r in rows if r["map"] == m] for m in maps}
    rnd = random.Random(1)
    xs = []
    for _ in range(n):
        pick = [x for _ in maps for x in by[maps[rnd.randrange(len(maps))]]]
        xs.append(fn(pick))
    xs.sort()
    return xs[int(0.025 * n)], xs[int(0.975 * n) - 1]


def share(rows, variant, key):
    return 100 * sum(bool(r[variant][key]) for r in rows) / len(rows) if rows else 0.0


def line(rows, key):
    d = lambda rs: share(rs, "shot", key) - share(rs, "logged", key)
    lo, hi = boot(rows, d, 4000)
    return f"shot taken {share(rows, 'shot', key):.0f}%, logged {share(rows, 'logged', key):.0f}% (as played with its own next answer {share(rows, 'real', key):.0f}%): {d(rows):+.1f} points ({lo:+.1f} to {hi:+.1f})", d(rows), lo, hi


def main(outdir):
    print("Shown shots not taken, replayed with the shot taken. The 35 maps, variation 6. Over 1 s (two answers); 95% intervals, the")
    print("maps resampled. 'Logged' = the logged answer, then stay; 'shot taken' = turn to the target and fire, then stay.\n")
    S = {}
    for p in MODELS:
        for cond, name in (("classic", p), ("rule", p + "-am")):
            f = Path(outdir) / f"held_whatif_{name}.jsonl"
            if not f.exists():
                continue
            allrows = [json.loads(l) for l in open(f)]
            rows = [r for r in allrows if r["shot"]["target_found"]]
            games = 35
            print(f"=== {p}, {cond}: {len(allrows)} moments ({len(allrows) / games:.1f} a game); {sum(not r['check'] for r in allrows)} failed the check; "
                  f"{len(allrows) - len(rows)} with the target not found, left out")
            kinds = Counter(r["logged_kind"] for r in rows)
            print("  the logged answer: " + ", ".join(f"{k} {100 * v / len(rows):.0f}%" for k, v in kinds.most_common()))
            key = "target_gone" if "target_gone" in rows[0]["shot"] else "target_killed"
            tk, d_k, k_lo, k_hi = line(rows, key)
            if key == "target_gone":
                print(f"  (first run's rule, a kill credited by a seen bullet: {line(rows, 'target_killed')[0]})")
            dd, d_d, d_lo, d_hi = line(rows, "died")
            print(f"  target destroyed: {tk}")
            print(f"  tank destroyed:   {dd}")
            for label, sel in (("armor target", lambda r: r["etype"] == "armor"), ("other targets", lambda r: r["etype"] != "armor"),
                               ("the target faces the tank (in DANGER)", lambda r: r["faces_me"]), ("it does not", lambda r: not r["faces_me"]),
                               ("logged: stayed, no fire", lambda r: r["logged_kind"] == "stayed, no fire"),
                               ("logged: drove, no fire", lambda r: r["logged_kind"] == "drove, no fire"),
                               ("logged: drove, fired", lambda r: r["logged_kind"] == "drove, fired"),
                               ("the logged answer did not fire", lambda r: r["logged_kind"].endswith("no fire")),
                               ("target at point blank (under half a cell)", lambda r: r["cells"] is not None and r["cells"] < 0.5),
                               ("target half a cell away or more", lambda r: r["cells"] is not None and r["cells"] >= 0.5)):
                rs = [r for r in rows if sel(r)]
                if len(rs) >= 10:
                    print(f"     {label} ({len(rs)}): target destroyed {share(rs, 'shot', key):.0f}% against {share(rs, 'logged', key):.0f}%; "
                          f"tank destroyed {share(rs, 'shot', 'died'):.0f}% against {share(rs, 'logged', 'died'):.0f}%")
            print(f"  for each game: {len(rows) / games:.1f} such moments; with every shot taken {d_k / 100 * len(rows) / games:+.2f} targets destroyed and "
                  f"{d_d / 100 * len(rows) / games:+.2f} tanks lost within the second\n")
            S[(p, cond)] = {"kill": (d_k, k_lo, k_hi), "died": (d_d, d_lo, d_hi), "shot_kill": share(rows, "shot", key) / 100}
    if ("Opus", "rule") in S and ("Sol", "rule") in S:
        o, s = S[("Opus", "rule")], S[("Sol", "rule")]
        k1 = all(x["kill"][0] >= 20 and x["kill"][1] > 0 for x in (o, s))
        print(f"K1. Under the rule the shot destroys the target at least 20 points more often, interval above zero, both: Opus {o['kill'][0]:+.1f} "
              f"({o['kill'][1]:+.1f} to {o['kill'][2]:+.1f}), Sol {s['kill'][0]:+.1f} ({s['kill'][1]:+.1f} to {s['kill'][2]:+.1f}). {'RIGHT' if k1 else 'WRONG'}")
        k2 = s["died"][2] < 0 and not (o["died"][2] < 0 or o["died"][1] > 0)
        print(f"K2. Under the rule the shot loses the tank less often for Sol (interval below zero), not clear for Opus: Sol {s['died'][0]:+.1f} "
              f"({s['died'][1]:+.1f} to {s['died'][2]:+.1f}), Opus {o['died'][0]:+.1f} ({o['died'][1]:+.1f} to {o['died'][2]:+.1f}). {'RIGHT' if k2 else 'WRONG'}")
        k3 = o["shot_kill"] < OWN_RATE["Opus"] and s["shot_kill"] < OWN_RATE["Sol"]
        print(f"K3. The passed-up shots, taken, destroy the target less often than the model's own kills a bullet: Opus {o['shot_kill']:.2f} against 0.44, "
              f"Sol {s['shot_kill']:.2f} against 0.48. {'RIGHT' if k3 else 'WRONG'}")


if __name__ == "__main__":
    main(sys.argv[1])
