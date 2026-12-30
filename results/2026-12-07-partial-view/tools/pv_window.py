"""The practice report of the partial view (A3a): the choice of the window size R, the scramble checks, the identity
check on practice seeds, and the power statement (research_notes/partial_view_plan_2026-12-07.md, section 2, steps 3-7;
section 5, the scramble checks and the fallback; section 8, power). Free: reads the practice logs of pv_teams.py and
replays them; no model, no API call, no game.

  choose     Window rules (a) and (b) for R = 4, 6, 8, 10 on the practice games (maps 1-35 x variations 1-3; the share
             and share-nothing teams), then the choice:
             (a) private information exists: over turns where a tank is on the field and at least two enemies are on
                 the field, a tank sees all of them on at most 20% of turns (share-nothing arm, both tanks pooled; from
                 the logged "seen" and "on_field");
             (b) no floor and no ceiling: share nothing wins at least 10 of the 105 games, share at most 95;
             among eligible sizes, the largest R whose share minus share-nothing win difference is within 2 points of
             the best one. No eligible size: stop and report to the user. The full-view share games (R = 26, the
             full-view donors) are checked for validity and their wins reported.
  scramble   The three scramble checks at the chosen R, on the scrambled team's practice games (replayed for the true
             enemy positions; the reference turn of a delivered message is the turn it was written):
             (i)   at most 10% of the scrambled sightings the reader acts on have any real enemy within 1.0 cell (in
                   both row and col) of the reported cell at the reference turn;
             (ii)  at most 10% of all scrambled sightings are within 1.0 cell of where the enemy with that letter
                   really is at the reference turn;
             (iii) the scrambled team acts on a sighting on between half and twice the share of answers the share team
                   does.
             The share team's own rates for (i) and (ii), and PX - PN in wins, are reported beside them. Every
             scrambled game is also checked against its donor (test 23). If any bound fails, the fallback rule fixed
             in advance (20 turns, two places) is played and checked the same way (--rule 20,2, its own runs folder);
             if that fails too, stop and report to the user.
  identity   Test 28 on the practice seeds: the full-view share games equal the heeding scripts with the switch off,
             action for action, on every pair.
  power      The power statement: the practice gain at the chosen R overstates the test gain (the best of four sizes
             was picked), so the expected test gain is the practice gain minus one standard error. With that, and the
             practice spread of P1, P2a and P2b (their joint bootstrap over maps), the chance that P1, P2a and the gate
             pass is simulated under a normal approximation (Claude's method, written in the build notes before any
             practice game; the design fixes only what the statement gives).

Usage (repo root; --code is the python/ folder of the code that played the games, a frozen copy for counted games):
  python3 -I -B results/2026-12-07-partial-view/tools/pv_window.py choose --runs PRACTICE_RUNS [--json OUT]
  python3 -I -B results/2026-12-07-partial-view/tools/pv_window.py scramble --runs PRACTICE_RUNS --view R [--rule 10,1]
          [--scrambled-runs DIR] [--workers N] [--json OUT]
  python3 -I -B results/2026-12-07-partial-view/tools/pv_window.py identity --runs PRACTICE_RUNS
  python3 -I -B results/2026-12-07-partial-view/tools/pv_window.py power --runs PRACTICE_RUNS --view R
          --thresholds THRESHOLDS.json [--scrambled-runs DIR] [--json OUT]
--variations and --maps change the games read: other values than the plan's are for dry runs only.
"""
from __future__ import annotations

import argparse
import json
import math
import random
import sys
from pathlib import Path
from typing import Any

sys.dont_write_bytecode = True  # no compiled copies in the results folder
sys.path.insert(0, str(Path(__file__).resolve().parent))
import pv_common as C  # noqa: E402

RULE_A_MAX = 0.20
RULE_B_NONE_MIN, RULE_B_SHARE_MAX = 10, 95  # of the 105 practice games
TIE_POINTS = 2.0
SCRAMBLE_NEAR_MAX = 0.10
ACT_RATIO = (0.5, 2.0)
SIMULATIONS = 20_000


def pct(v: float | None) -> str:
    return "n/a" if v is None else f"{100 * v:.1f}%"


def pick_size(eligible: dict[int, float]) -> int | None:
    """Section 2, step 4: among eligible sizes (R -> share minus share-nothing win difference in points), the largest R
    whose difference is within TIE_POINTS of the best one; None when no size is eligible."""
    if not eligible:
        return None
    best = max(eligible.values())
    return max(c for c, d in eligible.items() if d >= best - TIE_POINTS - 1e-9)


def rule_a_holds(sees_all: int, turns: int) -> bool:
    """Section 2, rule (a): a tank sees all the enemies on the field on at most 20% of the eligible turns."""
    return turns > 0 and sees_all <= RULE_A_MAX * turns + 1e-9


def rule_b_holds(share_wins: int, none_wins: int) -> bool:
    """Section 2, rule (b): share nothing wins at least 10 of the 105 practice games, share at most 95."""
    return none_wins >= RULE_B_NONE_MIN and share_wins <= RULE_B_SHARE_MAX


def choose(runs: Path, variations=C.PRACTICE_VARIATIONS, maps=C.MAPS) -> dict[str, Any]:
    """Window rules (a) and (b), the differences, and the choice of R (section 2, steps 3-5)."""
    out: dict[str, Any] = {"sizes": {}, "problems": [], "games_per_arm": len(variations) * len(maps)}
    n = len(variations) * len(maps)
    for cells in C.CANDIDATES:
        share, p1 = C.load_arm(runs, "share", cells, variations, maps)
        none, p2 = C.load_arm(runs, "none", cells, variations, maps)
        out["problems"] += p1 + p2
        if p1 or p2:
            continue
        a_turns = sum(g.view_counts()["rule_a_turns"] for g in none.values())
        a_all = sum(g.view_counts()["rule_a_sees_all"] for g in none.values())
        share_wins, none_wins = sum(g.won for g in share.values()), sum(g.won for g in none.values())
        rule_a = a_all / a_turns if a_turns else None
        diff = C.contrast(C.win_pairs(share, none))
        out["sizes"][cells] = {
            "rule_a_turns": a_turns, "rule_a_sees_all": a_all, "rule_a_share": rule_a,
            "rule_a_holds": rule_a_holds(a_all, a_turns),
            "share_wins": share_wins, "none_wins": none_wins,
            "rule_b_holds": rule_b_holds(share_wins, none_wins),
            "share_minus_none": diff,
            "sighting_answers_share": sum(g.row()["sighting_answers"] for g in share.values()),
            "exploring_answers_none": sum(g.row()["exploring_answers"] for g in none.values()),
            "lost_bases": [sum(g.result == "eagle" for g in share.values()), sum(g.result == "eagle" for g in none.values())],
        }
        out["sizes"][cells]["eligible"] = out["sizes"][cells]["rule_a_holds"] and out["sizes"][cells]["rule_b_holds"]
    full, p3 = C.load_arm(runs, "share", C.FULL, variations, maps)
    out["problems"] += p3
    out["full_view_share_wins"] = sum(g.won for g in full.values()) if not p3 else None
    if out["problems"]:
        out["choice"] = None
        out["verdict"] = "validity failures: no choice is made (section 6: a crash or a parse failure stops the work)"
        return out
    eligible = {c: s["share_minus_none"]["estimate"] for c, s in out["sizes"].items() if s["eligible"]}
    chosen = pick_size(eligible)
    if chosen is None:
        out["choice"] = None
        out["verdict"] = "no size is eligible: stop and report to the user; no test game until a changed design is committed"
        return out
    out["best_difference"] = max(eligible.values())
    out["choice"] = chosen
    out["verdict"] = f"R = {chosen}"
    if n != 105:
        out["verdict"] += f" (dry run: {n} games an arm, not the plan's 105)"
    return out


def _scramble_job(job: tuple[str, str]) -> dict[str, Any]:
    """Replay one game and count its scramble checks (a worker process)."""
    code, path = job
    C.use_code(code)
    game = C.Game(path)
    counts = C.scramble_counts(game, C.replay_states(game))
    return {"log": game.path.name, "map": game.map, "variation": game.variation, **counts}


def _sum(rows: list[dict[str, Any]], key: str) -> int:
    return sum(r[key] for r in rows)


def scramble(runs: Path, view: int, rule: tuple[int, int], scrambled_runs: Path | None = None, code: str | None = None,
             workers: int = 1, variations=C.PRACTICE_VARIATIONS, maps=C.MAPS) -> dict[str, Any]:
    """The three scramble checks (section 5) at R = view, with the share team's own rates beside them."""
    scrambled_runs = scrambled_runs or runs
    px, p1 = C.load_arm(scrambled_runs, "scrambled", view, variations, maps)
    ps, p2 = C.load_arm(runs, "share", view, variations, maps)
    pn, p3 = C.load_arm(runs, "none", view, variations, maps)
    problems = p1 + p2 + p3
    for key, g in sorted(px.items()):
        got = g.config.get("scramble") or {}
        if (got.get("offset"), got.get("shift")) != tuple(rule):
            problems.append(f"{g.path.name}: played with the rule {got}, not {rule}")
            continue
        donor = Path(runs) / g.config.get("donor", "")
        if not donor.is_file():
            problems.append(f"{g.path.name}: its donor {donor.name} is not among the share games")
            continue
        problems += [f"{g.path.name}: {p}" for p in C.PV.check_scrambled(g.path, donor)]
    out: dict[str, Any] = {"view": view, "rule": list(rule), "problems": problems}
    if problems:
        out["verdict"] = "validity failures: the checks are not computed"
        return out
    x_rows = C.pool_map(_scramble_job, [(code or "", str(g.path)) for _, g in sorted(px.items())], workers)
    s_rows = C.pool_map(_scramble_job, [(code or "", str(g.path)) for _, g in sorted(ps.items())], workers)

    def rates(rows):
        acted, sightings, answers = _sum(rows, "acted"), _sum(rows, "sightings"), _sum(rows, "answers")
        return {"acted": acted, "acted_near_any": _sum(rows, "acted_near_any"),
                "i": _sum(rows, "acted_near_any") / acted if acted else None,
                "sightings": sightings, "sightings_near_letter": _sum(rows, "sightings_near_letter"),
                "ii": _sum(rows, "sightings_near_letter") / sightings if sightings else None,
                "answers": answers, "sighting_answers": _sum(rows, "sighting_answers"),
                "acting_share": _sum(rows, "sighting_answers") / answers if answers else None}

    x, s = rates(x_rows), rates(s_rows)
    ratio = x["acting_share"] / s["acting_share"] if s["acting_share"] else None
    # A rate with nothing to count (no sighting acted on) holds by default; (iii) then decides. A share team that never
    # acts leaves (iii) undefined, which fails: the control would test nothing.
    checks = {
        "i": x["i"] is None or x["i"] <= SCRAMBLE_NEAR_MAX + 1e-12,
        "ii": x["ii"] is None or x["ii"] <= SCRAMBLE_NEAR_MAX + 1e-12,
        "iii": ratio is not None and ACT_RATIO[0] - 1e-12 <= ratio <= ACT_RATIO[1] + 1e-12,
    }
    out.update({"scrambled": x, "share": s, "acting_ratio": ratio, "checks": checks,
                "px_minus_pn": C.contrast(C.win_pairs(px, pn)), "games": len(x_rows)})
    if all(checks.values()):
        out["verdict"] = f"the rule {tuple(rule)} passes all three checks"
    elif tuple(rule) == C.PV.SCRAMBLES[0]:
        out["verdict"] = (f"the rule {tuple(rule)} fails {[k for k, v in checks.items() if not v]}: play the fallback "
                          f"{C.PV.SCRAMBLES[1]} on the same practice games and check it the same way")
    else:
        out["verdict"] = (f"the fallback {tuple(rule)} fails {[k for k, v in checks.items() if not v]} too: stop and "
                          "report to the user; no test game until a changed rule is committed")
    return out


def identity(runs: Path, variations=C.PRACTICE_VARIATIONS, maps=C.MAPS) -> dict[str, Any]:
    """Test 28 on the practice seeds: the full-view share games against the heeding scripts with the switch off."""
    fs, p1 = C.load_arm(runs, "share", C.FULL, variations, maps)
    heed, p2 = C.load_arm(runs, C.PV.HEED, None, variations, maps)
    problems = p1 + p2
    differ = {}
    for key in sorted(set(fs) & set(heed)):
        diff = C.PV.same_actions(fs[key].path, heed[key].path)
        if diff:
            differ[f"{key[0]}/{key[1]}"] = diff[:3]
    return {"problems": problems, "pairs": len(set(fs) & set(heed)), "differing": differ,
            "holds": not problems and not differ}


def _cholesky(m: list[list[float]]) -> list[list[float]]:
    n = len(m)
    low = [[0.0] * n for _ in range(n)]
    for i in range(n):
        for j in range(i + 1):
            s = m[i][j] - sum(low[i][k] * low[j][k] for k in range(j))
            low[i][j] = math.sqrt(max(s, 0.0)) if i == j else (s / low[j][j] if low[j][j] > 0 else 0.0)
    return low


def power(runs: Path, view: int, th: dict[str, Any], scrambled_runs: Path | None = None,
          variations=C.PRACTICE_VARIATIONS, maps=C.MAPS) -> dict[str, Any]:
    """The power statement (section 2, step 6): the expected test gain and the chance that P1, P2a and the gate pass."""
    ps, p1 = C.load_arm(runs, "share", view, variations, maps)
    pn, p2 = C.load_arm(runs, "none", view, variations, maps)
    px, p3 = C.load_arm(scrambled_runs or runs, "scrambled", view, variations, maps)
    if p1 or p2 or p3:
        return {"problems": p1 + p2 + p3}
    keys = sorted(set(ps) & set(pn) & set(px))
    w = {k: (100.0 * ps[k].won, 100.0 * pn[k].won, 100.0 * px[k].won) for k in keys}
    values = {  # per pair, in points
        "P1": {k: s - n for k, (s, n, x) in w.items()},
        "P2a": {k: s - x for k, (s, n, x) in w.items()},
        "P2b": {k: (x - n) - 0.5 * (s - n) for k, (s, n, x) in w.items()},
    }
    names = list(values)
    groups = {name: C.by_map(values[name]) for name in names}
    est = {name: C.mean(groups[name]) for name in names}
    # The joint bootstrap over maps (the same draws for the three), for their standard errors and correlations.
    maps_sorted = sorted(groups["P1"])
    rnd = random.Random(C.BOOT_SEED)
    draws = []
    for _ in range(C.BOOT_DRAWS):
        pick = [maps_sorted[rnd.randrange(len(maps_sorted))] for _ in maps_sorted]
        draws.append([sum(sum(groups[n][m]) for m in pick) / sum(len(groups[n][m]) for m in pick) for n in names])
    mu = [sum(d[i] for d in draws) / len(draws) for i in range(3)]
    cov = [[sum((d[i] - mu[i]) * (d[j] - mu[j]) for d in draws) / (len(draws) - 1) for j in range(3)] for i in range(3)]
    se = [math.sqrt(cov[i][i]) for i in range(3)]
    se_s = se[0]
    # The selection correction: the share team's practice wins overstate the test by about one standard error of P1.
    expected = {"P1": est["P1"] - se_s, "P2a": est["P2a"] - se_s, "P2b": est["P2b"] + 0.5 * se_s}
    low = _cholesky(cov)
    rnd = random.Random(C.BOOT_SEED)
    z_alpha = C.normal_quantile(1 - 0.05 / 2)
    counts = {"P1": 0, "P1_and_P2a": 0, "gate_105": 0, "gate_210_only": 0}
    for _ in range(SIMULATIONS):
        z = [rnd.gauss(0.0, 1.0) for _ in range(3)]
        sim = [expected[names[i]] + sum(low[i][j] * z[j] for j in range(3)) for i in range(3)]
        ps_two = [2 * (1 - C.normal_cdf(abs(sim[i]) / se[i])) if se[i] > 0 else 1.0 for i in range(3)]
        adj = C.holm(ps_two)
        holds_p1 = adj[0] < 0.05 and sim[0] > 0
        holds_p2a = adj[1] < 0.05 and sim[1] > 0
        counts["P1"] += holds_p1
        both = holds_p1 and holds_p2a
        counts["P1_and_P2a"] += both
        counts["gate_105"] += both and sim[0] >= th["MDE_105"]
        counts["gate_210_only"] += both and th["MDE_210"] <= sim[0] < th["MDE_105"]
    k_single = z_alpha + C.normal_quantile(0.80)
    k_strict = C.normal_quantile(1 - 0.05 / 6) + C.normal_quantile(0.80)
    return {
        "view": view, "pairs": len(keys), "practice": est, "se": dict(zip(names, se)),
        "correlation": [[cov[i][j] / (se[i] * se[j]) if se[i] * se[j] > 0 else 0.0 for j in range(3)] for i in range(3)],
        "expected_test": expected, "SE_S": se_s,
        "detectable_single": k_single * se_s, "detectable_holm_strictest": k_strict * se_s,
        "MDE_105": th["MDE_105"], "MDE_210": th["MDE_210"], "simulations": SIMULATIONS,
        "chance": {k: v / SIMULATIONS for k, v in counts.items()},
        "method": ("normal approximation: the three estimates drawn jointly around the expected test values with the "
                   "practice bootstrap covariance; two-sided normal p from each estimate over its standard error; Holm "
                   "over the three; M1-M3 assumed to hold"),
    }


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser(description=__doc__.split("\n\n")[0], formatter_class=argparse.RawDescriptionHelpFormatter)
    sub = ap.add_subparsers(dest="command", required=True)
    for name in ("choose", "scramble", "identity", "power"):
        p = sub.add_parser(name)
        p.add_argument("--runs", required=True, help="the practice games' logs (pv_teams.py)")
        p.add_argument("--variations", default="1-3", help="practice variations (other values: dry runs only)")
        p.add_argument("--maps", default="1-35")
        p.add_argument("--json", help="write the result here")
        if name in ("scramble", "power"):
            p.add_argument("--view", required=True, type=int, help="the chosen R")
            p.add_argument("--scrambled-runs", help="the scrambled games' logs, if apart from --runs (the fallback rule)")
        if name == "scramble":
            p.add_argument("--rule", default="10,1", help="the scramble rule played: 10,1 or the fallback 20,2")
            p.add_argument("--code", help="the python/ folder of the code that played the games")
            p.add_argument("--workers", type=int, default=1)
        if name == "power":
            p.add_argument("--thresholds", required=True, help="pv_gate.py thresholds --json")
    args = ap.parse_args(argv)
    variations, maps = C.PV.numbers(args.variations), C.PV.numbers(args.maps)
    runs = Path(args.runs)
    if args.command == "choose":
        out = choose(runs, variations, maps)
        for cells, s in out["sizes"].items():
            d = s["share_minus_none"]
            a = "holds" if s["rule_a_holds"] else "FAILS"
            b = "holds" if s["rule_b_holds"] else "FAILS"
            tail = "" if s["eligible"] else "; not eligible"
            print(f"R = {cells:>2}: (a) sees all on {s['rule_a_sees_all']} of {s['rule_a_turns']} turns "
                  f"({pct(s['rule_a_share'])}; {a}); (b) share {s['share_wins']}, share nothing {s['none_wins']} wins "
                  f"({b}); share minus share nothing {C.fmt(d['estimate'])} points ({C.fmt(d['ci'][0])} to "
                  f"{C.fmt(d['ci'][1])}; p {d['p']:.3g}){tail}")
        print(f"Full view, share team: {out['full_view_share_wins']} wins")
        for p in out["problems"]:
            print(f"PROBLEM: {p}")
        print(f"Choice: {out['verdict']}")
    elif args.command == "scramble":
        out = scramble(runs, args.view, tuple(int(x) for x in args.rule.split(",")),
                       Path(args.scrambled_runs) if args.scrambled_runs else None, args.code, args.workers, variations, maps)
        for p in out["problems"]:
            print(f"PROBLEM: {p}")
        if "checks" in out:
            x, s = out["scrambled"], out["share"]
            verdicts = {k: "holds" if v else "FAILS" for k, v in out["checks"].items()}
            ratio = "n/a" if out["acting_ratio"] is None else f"{out['acting_ratio']:.2f}"
            print(f"(i)   acted-on sightings near any enemy: scrambled {x['acted_near_any']} of {x['acted']} ({pct(x['i'])}); "
                  f"share {pct(s['i'])}; {verdicts['i']} (at most 10%)")
            print(f"(ii)  sightings near the enemy with that letter: scrambled {x['sightings_near_letter']} of "
                  f"{x['sightings']} ({pct(x['ii'])}); share {pct(s['ii'])}; {verdicts['ii']} (at most 10%)")
            print(f"(iii) answers acting on a sighting: scrambled {pct(x['acting_share'])}, share {pct(s['acting_share'])}; "
                  f"ratio {ratio}; {verdicts['iii']} (0.5 to 2)")
            d = out["px_minus_pn"]
            print(f"PX - PN on practice: {C.fmt(d['estimate'])} points ({C.fmt(d['ci'][0])} to {C.fmt(d['ci'][1])}; p {d['p']:.3g})")
        print(out["verdict"])
    elif args.command == "identity":
        out = identity(runs, variations, maps)
        print(f"Test 28 on {out['pairs']} practice pairs: {'holds' if out['holds'] else 'FAILS'}")
        for p in out["problems"]:
            print(f"PROBLEM: {p}")
        for pair, diff in out["differing"].items():
            print(f"DIFFER {pair}: {diff}")
    else:
        th = json.loads(Path(args.thresholds).read_text())
        out = power(runs, args.view, th, Path(args.scrambled_runs) if args.scrambled_runs else None, variations, maps)
        if "problems" in out:
            print("PROBLEMS:\n  " + "\n  ".join(out["problems"]))
        else:
            ch = out["chance"]
            print(f"Practice at R = {args.view} ({out['pairs']} pairs): P1 {C.fmt(out['practice']['P1'])}, P2a "
                  f"{C.fmt(out['practice']['P2a'])}, P2b {C.fmt(out['practice']['P2b'])} points; SE of P1 {out['SE_S']:.2f}")
            print(f"Expected test gain (practice minus one SE): {C.fmt(out['expected_test']['P1'])} points; detectable at "
                  f"105 pairs {out['detectable_single']:.1f} (single test), {out['detectable_holm_strictest']:.1f} (Holm's "
                  f"strictest step); MDE_105 {out['MDE_105']:.1f}, MDE_210 {out['MDE_210']:.1f}")
            print(f"Chance: P1 holds {100 * ch['P1']:.0f}%; P1 and P2a {100 * ch['P1_and_P2a']:.0f}%; the gate at 105 "
                  f"{100 * ch['gate_105']:.0f}%; only at 210 {100 * ch['gate_210_only']:.0f}%")
            if ch["P1_and_P2a"] < 0.5:
                print("The chance that P1 and P2a pass is low: say so to the user before any test game.")
    if args.json:
        Path(args.json).write_text(json.dumps(out, indent=1, default=str) + "\n")
    return 0 if not out.get("problems") else 1


if __name__ == "__main__":
    sys.exit(main())
