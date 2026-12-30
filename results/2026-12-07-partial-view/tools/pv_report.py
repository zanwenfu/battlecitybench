"""The test report of the partial view (A3a): validity checks, measures and tests on the test games
(research_notes/partial_view_plan_2026-12-07.md, sections 6-8). Free: reads the test logs of pv_teams.py and replays
them; no model, no API call, no game.

Validity first (section 6: a validity failure stops the work; an outcome is never a surprise). Every arm must hold its
games (maps 1-35 x variations 14-16), each ending won, eagle, dead or timeout; and
  test 22: the three full-view arms with the main reader (FS, FN, FX) play identical games on every pair (P3);
  test 28: the full-view share team plays the same games as the heeding scripts with the switch off, on every pair;
  test 23: every scrambled game's messages follow the scramble rule from its donor (PX and FX; donors: --donors);
  with --verify, every log also replays exactly (verify_log, which recomputes "seen", "killed" and "on_field").
With any failure the report lists them and stops before any outcome (--anyway shows the outcomes too, labelled).

Measures (section 7), per arm: wins (main); team kills (the engine's count, grenade kills included), kills credited to
nobody, grenade kills; lost bases; both tanks out; the share of credited bullet kills on enemies first learned of from a
message (replayed for the true positions); and, labelled descriptive, answers acting on a sighting, exploring answers,
turns a tank sees no enemy, turns it sees all enemies on the field, scrambled turns with an empty donor message, and the
scramble checks (i)-(iii) on the test games.

Tests (section 8). Per-pair differences in points (a win is 100); the exact two-sided sign-flip test with the map as
the unit; intervals: the maps resampled with their variations, 10,000 draws, random.Random(1), 95% percentile.
  The family (Holm over three; a prediction holds when its Holm-adjusted p < 0.05 and its estimate is on the predicted
  side): P1 = PS - PN (> 0); P2a = PS - PX (> 0); P2b = (PX - PN) - 0.5 x (PS - PN) (< 0), tested doubled per pair so its
  values are whole numbers. For comparison only, the three as if they joined the paper's 42 planned tests (Holm over 45;
  the 42 raw p values from results/2026-11-16-review2-checks/outputs/review2_checks.txt).
  P3: test 22 (a pipeline check, not a result). P4 = (PS - PN) - (FS - FN): equal to P1 pair by pair when FS - FN is 0
  everywhere (never a second confirmation).
  Beside the family, two-sided: PX - PN with its interval and p, and whether its upper end is below +10 points.
  M1: the share team acts on a sighting in at least half of its games. M2: the scrambled team acts on a sighting on
  between half and twice the share of answers the share team does. M3: the message-first share is higher in PS than in
  PX (point estimate; bootstrap interval of the difference).
  Secondary, two-sided, labelled: team kills and lost bases for P1 and P2a; FT - FN; the interaction
  (PT - PN) - (FT - FN) (predicted above 0, outside the family).

Usage (repo root; --code is the python/ folder of the code that played the games, a frozen copy for counted games):
  python3 -I -B results/2026-12-07-partial-view/tools/pv_report.py --runs TEST_RUNS --donors PRACTICE_RUNS --view R
          [--variations 14-16] [--maps 1-35] [--verify] [--workers N] [--json OUT] [--anyway]
"""
from __future__ import annotations

import argparse
import json
import re
import sys
from pathlib import Path
from typing import Any

sys.dont_write_bytecode = True  # no compiled copies in the results folder
sys.path.insert(0, str(Path(__file__).resolve().parent))
import pv_common as C  # noqa: E402

FAMILY_42 = C.RESULTS / "2026-11-16-review2-checks" / "outputs" / "review2_checks.txt"
# The parse of results/2026-12-07-claims-table/tools/holm_check.py: a test's name, its raw p, its Holm p.
ROW_42 = re.compile(r"\s{3}(\S.*?)\s{2,}.*?\s([0-9.]+(?:e-?\d+)?)\s+([0-9.]+)\s+([0-9.]+)\s+(sign-flip|normal|label swap|Fisher)")
UPPER_BOUND = 10.0  # the first draft's bound for PX - PN, reported beside the family


def arms(view: int) -> dict[str, tuple[str, int | None]]:
    return {"PS": ("share", view), "PN": ("none", view), "PX": ("scrambled", view), "FS": ("share", C.FULL),
            "FN": ("none", C.FULL), "FX": ("scrambled", C.FULL), "PT": ("share-trusting", view),
            "FT": ("share-trusting", C.FULL), "HEED": (C.PV.HEED, None)}


def family_42(path: Path = FAMILY_42) -> list[float]:
    ps = [float(m[2]) for line in path.read_text().splitlines() if (m := ROW_42.match(line))]
    if len(ps) != 42:
        raise ValueError(f"{path.name}: {len(ps)} planned tests parsed, not 42")
    return ps


def _verify_job(job: tuple[str, str]) -> list[str]:
    code, path = job
    C.use_code(code)
    from battle_city_bench.llm.replay import verify_log
    return [f"{Path(path).name}: {p}" for p in verify_log(path)]


def _replay_job(job: tuple[str, str]) -> dict[str, Any]:
    code, path = job
    C.use_code(code)
    game = C.Game(path)
    states = C.replay_states(game)
    return {"log": game.path.name, **C.message_first_counts(game, states), "scramble": C.scramble_counts(game, states)}


def validity(games: dict[str, dict], problems: list[str], donors: Path, code: str | None, verify: bool,
             workers: int) -> dict[str, Any]:
    out = {"load": list(problems), "test22": {}, "test28": {}, "test23": [], "verify": []}
    fs, fn, fx, heed = games["FS"], games["FN"], games["FX"], games["HEED"]
    for name, other in (("FS-FN", fn), ("FS-FX", fx)):
        for key in sorted(set(fs) & set(other)):
            if diff := C.PV.same_actions(fs[key].path, other[key].path):
                out["test22"][f"{name} {key[0]}/{key[1]}"] = diff[:3]
    for key in sorted(set(fs) & set(heed)):
        if diff := C.PV.same_actions(fs[key].path, heed[key].path):
            out["test28"][f"{key[0]}/{key[1]}"] = diff[:3]
    for arm in ("PX", "FX"):
        for key, g in sorted(games[arm].items()):
            donor = donors / g.config.get("donor", "")
            if not donor.is_file():
                out["test23"].append(f"{g.path.name}: its donor {donor.name} is not among the donor games")
                continue
            out["test23"] += [f"{g.path.name}: {p}" for p in C.PV.check_scrambled(g.path, donor)]
    if verify:
        paths = [str(g.path) for arm in games.values() for g in arm.values()]
        out["verify"] = [p for found in C.pool_map(_verify_job, [(code or "", p) for p in paths], workers) for p in found]
    out["ok"] = not (out["load"] or out["test22"] or out["test28"] or out["test23"] or out["verify"])
    return out


def holds(c: dict[str, Any], side: int) -> bool:
    return c["p_holm"] < 0.05 and c["estimate"] * side > 0


def report(runs: Path, donors: Path, view: int, variations=C.TEST_VARIATIONS, maps=C.MAPS, code: str | None = None,
           verify: bool = False, workers: int = 1, anyway: bool = False) -> dict[str, Any]:
    games, problems = {}, []
    for arm, (team, cells) in arms(view).items():
        games[arm], found = C.load_arm(runs, team, cells, variations, maps)
        problems += found
    out: dict[str, Any] = {"view": view, "variations": list(variations), "maps": len(maps)}
    out["validity"] = validity(games, problems, donors, code, verify, workers)
    if not out["validity"]["ok"] and not anyway:
        out["verdict"] = "STOP: validity failures (section 6); no outcome is computed"
        return out

    # Per-game measures, the replayed ones included.
    replay = {}
    paths = [str(g.path) for arm in ("PS", "PX", "PT", "FS", "FX", "FT") for g in games[arm].values()]
    for row in C.pool_map(_replay_job, [(code or "", p) for p in paths], workers):
        replay[row["log"]] = row
    measures = {}
    for arm in ("PS", "PN", "PX", "FS", "FN", "FX", "PT", "FT"):
        rows = [g.row() for g in games[arm].values()]
        n = len(rows)
        m = {"games": n, "wins": sum(r["won"] for r in rows), "team_kills": sum(r["team_kills"] for r in rows) / n,
             "uncredited_kills": sum(r["uncredited_kills"] for r in rows),
             "grenade_kills": sum(r["grenade_kills"] for r in rows),
             "lost_bases": sum(r["lost_base"] for r in rows), "both_out": sum(r["both_out"] for r in rows),
             "answers": sum(r["answers"] for r in rows), "sighting_answers": sum(r["sighting_answers"] for r in rows),
             "exploring_answers": sum(r["exploring_answers"] for r in rows),
             "games_with_a_sighting": sum(r["sighting_answers"] > 0 for r in rows),
             "tank_turns": sum(r["tank_turns"] for r in rows),
             "turns_seeing_none": sum(r["turns_seeing_none"] for r in rows),
             "turns_seeing_all": sum(r["turns_seeing_all"] for r in rows)}
        if arm in ("PS", "PX", "PT", "FS", "FX", "FT"):
            rr = [replay[r["log"]] for r in rows]
            m["message_first"] = sum(r["message_first"] for r in rr)
            m["bullet_kills_credited"] = sum(r["bullet_kills_credited"] for r in rr)
            m["message_first_share"] = m["message_first"] / m["bullet_kills_credited"] if m["bullet_kills_credited"] else None
        if arm in ("PX", "FX"):
            sc = [replay[r["log"]]["scramble"] for r in rows]
            m["scramble"] = {k: sum(s[k] for s in sc) for k in sc[0]}
            m["empty_donor_turns"] = sum(_donor_ended(g, donors) for g in games[arm].values())
        measures[arm] = m
    out["measures"] = measures

    g = games
    p1 = C.contrast(C.win_pairs(g["PS"], g["PN"]))
    p2a = C.contrast(C.win_pairs(g["PS"], g["PX"]))
    keys = sorted(set(g["PS"]) & set(g["PN"]) & set(g["PX"]))
    p2b_pairs = {k: (100.0 * g["PX"][k].won - 100.0 * g["PN"][k].won) - 0.5 * (100.0 * g["PS"][k].won - 100.0 * g["PN"][k].won)
                 for k in keys}
    p2b = C.contrast(p2b_pairs, scale=2.0)
    fam = {"P1": p1, "P2a": p2a, "P2b": p2b}
    for c, adj in zip(fam.values(), C.holm([c["p"] for c in fam.values()])):
        c["p_holm"] = adj
    for name, side in (("P1", 1), ("P2a", 1), ("P2b", -1)):
        fam[name]["holds"] = holds(fam[name], side)
    try:
        adj45 = C.holm(family_42() + [c["p"] for c in fam.values()])[-3:]
        for c, adj in zip(fam.values(), adj45):
            c["p_holm_45_for_comparison"] = adj
    except (OSError, ValueError) as e:
        out["family_45_note"] = f"not computed: {e}"
    out["family"] = fam

    fs_fn = C.win_pairs(g["FS"], g["FN"])
    p4 = {k: (100.0 * g["PS"][k].won - 100.0 * g["PN"][k].won) - fs_fn[k] for k in sorted(set(g["PS"]) & set(fs_fn))}
    out["P3"] = {"identical_full_view_arms": not out["validity"]["test22"]}
    out["P4"] = {"estimate": C.mean(C.by_map(p4)), "equals_P1_pair_by_pair": all(v == 0 for v in fs_fn.values())}
    px_pn = C.contrast(C.win_pairs(g["PX"], g["PN"]))
    px_pn["upper_below_10"] = px_pn["ci"][1] < UPPER_BOUND
    out["beside"] = {"PX_minus_PN": px_pn}

    ps_m, px_m = measures["PS"], measures["PX"]
    share_act = ps_m["sighting_answers"] / ps_m["answers"] if ps_m["answers"] else None
    scr_act = px_m["sighting_answers"] / px_m["answers"] if px_m["answers"] else None
    ratio = scr_act / share_act if share_act else None
    out["M1"] = {"games_with_a_sighting": ps_m["games_with_a_sighting"], "games": ps_m["games"],
                 "holds": 2 * ps_m["games_with_a_sighting"] >= ps_m["games"]}
    out["M2"] = {"share_acting": share_act, "scrambled_acting": scr_act, "ratio": ratio,
                 "holds": ratio is not None and 0.5 <= ratio <= 2.0}
    per = {}
    for arm in ("PS", "PX"):
        for key, game in g[arm].items():
            r = replay[game.path.name]
            per.setdefault(key, {})[arm] = (r["message_first"], r["bullet_kills_credited"])
    groups = C.by_map({k: v for k, v in per.items() if len(v) == 2})

    def share_gap(ms):
        num = {a: sum(x[a][0] for m in ms for x in m) for a in ("PS", "PX")}
        den = {a: sum(x[a][1] for m in ms for x in m) for a in ("PS", "PX")}
        return (num["PS"] / den["PS"] if den["PS"] else 0.0) - (num["PX"] / den["PX"] if den["PX"] else 0.0)

    gap = share_gap(list(groups.values()))
    lo, hi, _ = C.boot(groups, fn=share_gap)
    out["M3"] = {"PS": ps_m["message_first_share"], "PX": px_m["message_first_share"], "difference": gap, "ci": [lo, hi],
                 "holds": gap > 0}

    kills = lambda a: a.team_kills()  # noqa: E731
    base = lambda a: 100.0 * (a.result == "eagle")  # noqa: E731
    inter = {k: (100.0 * g["PT"][k].won - 100.0 * g["PN"][k].won) - (100.0 * g["FT"][k].won - 100.0 * g["FN"][k].won)
             for k in sorted(set(g["PT"]) & set(g["PN"]) & set(g["FT"]) & set(g["FN"]))}
    out["secondary"] = {
        "team_kills_P1": C.contrast(C.win_pairs(g["PS"], g["PN"], kills)),
        "team_kills_P2a": C.contrast(C.win_pairs(g["PS"], g["PX"], kills)),
        "lost_bases_P1": C.contrast(C.win_pairs(g["PS"], g["PN"], base)),
        "lost_bases_P2a": C.contrast(C.win_pairs(g["PS"], g["PX"], base)),
        "FT_minus_FN": C.contrast(C.win_pairs(g["FT"], g["FN"])),
        "interaction_T": C.contrast(inter),
    }
    out["verdict"] = ("validity checks pass" if out["validity"]["ok"] else
                      "VALIDITY FAILURES (outcomes shown with --anyway; not to be read as results)")
    return out


def _donor_ended(game: C.Game, donors: Path) -> int:
    """Scrambled turns with an empty donor message because the donor game had ended (both tanks)."""
    rule = game.config["scramble"]
    donor_turns = {r["turn"] for r in C.records_of(donors / game.config["donor"]) if r["type"] == "turn"}
    return 2 * sum(r["turn"] + rule["offset"] not in donor_turns for r in game.turns)


def show(out: dict[str, Any]) -> None:
    v = out["validity"]
    print(f"Validity: {'all checks pass' if v['ok'] else 'FAILURES'}")
    for key in ("load", "test23", "verify"):
        for p in v[key][:20]:
            print(f"  {key}: {p}")
    for key in ("test22", "test28"):
        for pair, diff in list(v[key].items())[:20]:
            print(f"  {key} {pair}: {diff}")
    if "family" not in out:
        print(out["verdict"])
        return
    print(out["verdict"])
    for arm, m in out["measures"].items():
        share = m.get("message_first_share")
        print(f"  {arm}: {m['wins']} of {m['games']} won; team kills {m['team_kills']:.2f} a game; lost bases "
              f"{m['lost_bases']}; both out {m['both_out']}; sighting answers {m['sighting_answers']} of {m['answers']}"
              + ("" if share is None else f"; message-first kills {m['message_first']} of {m['bullet_kills_credited']}"))
    for name, c in out["family"].items():
        print(f"  {name}: {C.fmt(c['estimate'])} points ({C.fmt(c['ci'][0])} to {C.fmt(c['ci'][1])}); exact p "
              f"{c['p']:.3g}, Holm {c['p_holm']:.3g}; {'holds' if c['holds'] else 'does not hold'}")
    b = out["beside"]["PX_minus_PN"]
    print(f"  PX - PN: {C.fmt(b['estimate'])} ({C.fmt(b['ci'][0])} to {C.fmt(b['ci'][1])}); p {b['p']:.3g}; upper end "
          f"{'below' if b['upper_below_10'] else 'not below'} +10")
    for name in ("M1", "M2", "M3"):
        print(f"  {name}: {'holds' if out[name]['holds'] else 'FAILS'} {json.dumps(out[name])}")
    s = out["secondary"]["interaction_T"]
    print(f"  Secondary interaction (PT - PN) - (FT - FN): {C.fmt(s['estimate'])} ({C.fmt(s['ci'][0])} to "
          f"{C.fmt(s['ci'][1])}); p {s['p']:.3g}")


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser(description=__doc__.split("\n\n")[0], formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--runs", required=True, help="the test games' logs (pv_teams.py), all eight arms and the heeding scripts")
    ap.add_argument("--donors", required=True, help="the donor games of the scrambled arms (the practice share games)")
    ap.add_argument("--view", required=True, type=int, help="the frozen R")
    ap.add_argument("--variations", default="14-16", help="test variations (other values: dry runs only)")
    ap.add_argument("--maps", default="1-35")
    ap.add_argument("--code", help="the python/ folder of the code that played the games")
    ap.add_argument("--verify", action="store_true", help="also replay-verify every log (slow: on the cluster)")
    ap.add_argument("--workers", type=int, default=1)
    ap.add_argument("--anyway", action="store_true", help="compute the outcomes even after a validity failure (labelled)")
    ap.add_argument("--json", help="write the whole report here (pv_gate.py compare reads it)")
    args = ap.parse_args(argv)
    out = report(Path(args.runs), Path(args.donors), args.view, C.PV.numbers(args.variations), C.PV.numbers(args.maps),
                 args.code, args.verify, args.workers, args.anyway)
    show(out)
    if args.json:
        Path(args.json).write_text(json.dumps(out, indent=1, default=str) + "\n")
    return 0 if out["validity"]["ok"] else 1


if __name__ == "__main__":
    sys.exit(main())
