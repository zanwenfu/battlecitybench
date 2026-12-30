"""The fair team control's report (plan sections 4 and 5). Free, no model; reads the rows only.

    fc_report.py practice ROWS.jsonl          # the choice of plan section 4
    fc_report.py counted ROWS.jsonl CODE [VARIATIONS]   # F1-F3 and the 105-game detection rate of plan section 5
                                              # (CODE: pr, pf or pfs; VARIATIONS 43-48 unless given, e.g. 49-54 for
                                              # Amendment 3; the six are used in order, as for pr)
    fc_report.py check ROWS.jsonl CODE        # not planned: F1 by game instead of by map, and how often the reader changed

Refuses (exit 2) if any row has replay problems, any team lacks a game, or a game appears twice.
"""
import collections
import json
import random
import sys
from fractions import Fraction
from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(ROOT / "results/2026-12-13-team-positive-control/tools"))
sys.path.insert(0, str(ROOT / "results/2026-12-14-review-fixes/tools"))
import pc_stats as S  # noqa: E402
import review_stats as RS  # noqa: E402

MAPS = list(range(1, 36))
SEED = 20261214


def _numbers(text):
    """'49-54' or '49,50' -> a list of ints (Amendment 3)."""
    out = []
    for part in text.split(","):
        a, _, b = part.partition("-")
        out += list(range(int(a), int(b) + 1)) if b else [int(a)]
    return out


def load(path, teams, variations):
    w = collections.defaultdict(dict)
    for line in open(path, encoding="utf-8"):
        r = json.loads(line)
        if r["replay_problems"]:
            sys.exit(f"replay problems in {r['log']}")
        key = (r["stage"], r["seed"])
        if key in w[r["team"]]:
            sys.exit(f"{r['team']} {key} twice")
        w[r["team"]][key] = int(r["result"] == "won")
    want = {(m, v) for m in MAPS for v in variations}
    for t in teams:
        if set(w[t]) != want:
            sys.exit(f"{t}: {len(want - set(w[t]))} games missing")
    return w


def contrast(f, variations, scale):
    stats = [sum(f(m, v) for v in variations) for m in MAPS]
    counts = [len(variations)] * 35
    n = sum(counts)
    est = 100 * float(sum(Fraction(s) for s in stats)) / n
    lo, hi = S.interval(stats, SEED, scale=scale)
    ilo, ihi, _ = RS.invert(stats, counts, scale, est)
    return {"points": round(est, 1), "p": RS.p_at(stats, counts, scale, 0), "inverted_95": [ilo, ihi],
            "resampled_95": [round(100 * float(lo) / n, 1), round(100 * float(hi) / n, 1)], "stats": [str(s) for s in stats]}


def gain_fn(w, code):
    return lambda m, v: Fraction(w[f"{code}-AB"][m, v] + w[f"{code}-BA"][m, v] - w[f"{code}-AA"][m, v] - w[f"{code}-BB"][m, v], 2)


def pct(w, team):
    return 100 * sum(w[team].values()) / len(w[team])


def practice(path):
    codes = [c for c in ("pr", "pf", "pfs") if any(json.loads(l)["team"].startswith(c + "-") for l in open(path))]
    teams = ["heed"] + [f"{c}-{p}" for c in codes for p in ("AB", "BA", "AA", "BB")]
    vs = (40, 41, 42)
    w = load(path, teams, vs)
    out = {"heed_pct": round(pct(w, "heed"), 1), "candidates": {}}
    for c in codes:
        matched = (pct(w, f"{c}-AB") + pct(w, f"{c}-BA")) / 2
        doubled = (pct(w, f"{c}-AA") + pct(w, f"{c}-BB")) / 2
        g = contrast(gain_fn(w, c), vs, 2)
        rule1 = all(30 <= x <= 70 for x in (matched, doubled))
        rule2 = doubled >= out["heed_pct"] - 10
        rule3 = g["points"] > 0 and g["p"] < 0.05
        out["candidates"][c] = {"wins": {p: sum(w[f"{c}-{p}"].values()) for p in ("AB", "BA", "AA", "BB")},
                                "matched_pct": round(matched, 1), "doubled_pct": round(doubled, 1),
                                "gain": {k: v for k, v in g.items() if k != "stats"},
                                "near_half": rule1, "not_weakened": rule2, "gain_found": rule3,
                                "eligible": rule1 and rule2 and rule3}
    elig = [c for c in codes if out["candidates"][c]["eligible"]]
    out["chosen"] = max(elig, key=lambda c: out["candidates"][c]["gain"]["points"]) if elig else None
    print(json.dumps(out, indent=1))
    return out


def counted(path, code, vs=tuple(range(43, 49))):
    vs = tuple(vs)
    teams = ["heed"] + [f"{code}-{p}" for p in ("AB", "BA", "AA", "BB")]
    w = load(path, teams, vs)
    out = {"wins": {t: sum(w[t].values()) for t in teams}, "pct": {t: round(pct(w, t), 1) for t in teams}}
    f1 = contrast(gain_fn(w, code), vs, 2)
    f2 = contrast(lambda m, v: Fraction(w[f"{code}-AB"][m, v] + w[f"{code}-BA"][m, v], 2) - w["heed"][m, v], vs, 2)
    f3 = contrast(lambda m, v: Fraction(w[f"{code}-AA"][m, v] + w[f"{code}-BB"][m, v], 2) - w["heed"][m, v], vs, 2)
    for k, c in (("F1", f1), ("F2", f2), ("F3", f3)):
        c.pop("stats")
        out[k] = c
    out["F1_reading"] = ("(a) found" if f1["p"] < 0.05 and f1["points"] > 0 else
                         "(b) small" if f1["inverted_95"][1] < S.points(13) else "(c) inconclusive")
    out["F3_not_weakened"] = -10 <= f3["inverted_95"][0] and f3["inverted_95"][1] <= 10
    # One realistic run of 105 paired games: each map's 3 games drawn with replacement from its 6, each game's pairing by
    # fresh fair coins (tank 1's set; tank 2 the other set for the matched team, the same for the doubled team).
    rnd, found, reps = random.Random(SEED), 0, 10000
    for _ in range(reps):
        stats = []
        for m in MAPS:
            tot = 0
            for _ in range(3):
                v, s = rnd.choice(vs), rnd.choice("AB")
                o = "B" if s == "A" else "A"
                tot += w[f"{code}-{s}{o}"][m, v] - w[f"{code}-{s}{s}"][m, v]
            stats.append(tot)
        if sum(stats) > 0 and RS.exact_p_int(stats) < 0.05:
            found += 1
    out["found_at_105_paired_resampling"] = found / reps
    print(json.dumps(out, indent=1))
    return out


def check(path, code):
    """Not planned (added after the counted report, Tue 15 Dec): F1 with each game as its own unit instead of each map,
    and how unusual it is that the games' gains cancel within maps; plus how often the priority changed a reader."""
    vs = tuple(range(43, 49))
    teams = ["heed"] + [f"{code}-{p}" for p in ("AB", "BA", "AA", "BB")]
    w = load(path, teams, vs)
    g = gain_fn(w, code)
    d = [g(m, v) for m in MAPS for v in vs]
    est = 100 * float(sum(d)) / len(d)
    lo, hi, _ = RS.invert(d, [1] * len(d), 2, est)
    dd = [int(2 * x) for x in d]
    k = len(vs)
    obs = sum(sum(dd[i * k:(i + 1) * k]) ** 2 for i in range(len(MAPS)))
    rnd, reps = random.Random(1), 10000
    low = sum(sum(sum(rnd.choice((1, -1)) * x for x in dd[i * k:(i + 1) * k]) ** 2 for i in range(len(MAPS))) <= obs
              for _ in range(reps))
    rows = [json.loads(l) for l in open(path, encoding="utf-8")]
    rows = [r for r in rows if r["team"].startswith(code + "-")]
    out = {"F1_by_game": {"points": round(est, 1), "p": RS.p_at(d, [1] * len(d), 2, 0), "inverted_95": [lo, hi]},
           "games_with_a_nonzero_gain": sum(x != 0 for x in dd), "games": len(dd),
           "sum_sq_map_totals": obs, "sum_sq_game_values": sum(x * x for x in dd),
           "share_of_random_game_signs_at_or_below": low / reps,
           "answers_changed_pct": round(100 * sum(sum(r["hidden_turns"]) for r in rows)
                                        / sum(sum(r["turns_read"]) for r in rows), 1)}
    print(json.dumps(out, indent=1))
    return out


if __name__ == "__main__":
    a = sys.argv[1:]
    if a and a[0] == "practice":
        practice(a[1])
    elif a and a[0] == "counted":
        counted(a[1], a[2], *([_numbers(a[3])] if len(a) > 3 else []))
    elif a and a[0] == "check":
        check(a[1], a[2])
    else:
        print(__doc__)
