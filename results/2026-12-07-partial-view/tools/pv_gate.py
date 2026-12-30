"""The gate for any LLM game in the partial view (A3a; research_notes/partial_view_plan_2026-12-07.md, section 8, "The
gate for any LLM game in the partial view"). Free: reads saved logs and archives; no model, no API call, no game.

Question: is the scripted gain at least as large as what 105 Haiku games a view could detect?

  thresholds   Before any test game, from practice data (section 2, step 6), for the window-size amendment:
               SE_S   the bootstrap standard error of the share minus share-nothing win difference over the 105
                      practice pairs at the chosen R (pv_teams.py logs);
               SE_H   the same for Haiku talk minus silent in the full view, v1.2, on the 105 pairs of S5 (53 against 59
                      wins; the archives of results/2026-11-14-talk-test, 2026-11-17-talk-replication and
                      2026-11-15-haiku-team-power, read in memory, never unpacked);
               k      3.34 (two-sided p < 0.05/4 at Holm's strictest step of A3c's family of four, with 80% power);
               MDE_105 = k x sqrt(max(SE_S, SE_H)^2 + SE_H^2);
               MDE_210 = MDE_105 / sqrt(2), or MDE_105 / r when the Haiku pairs show that doubling the games a map cuts
                      the spread by less: r = (SE with one variation a map) / (SE with two), each the mean over the
                      three choices of variations. The SE with one, two and three variations a map are all reported.
  compare      After the test, one comparison (pv_report.py's JSON against the thresholds' JSON):
               pass at 105 a view: P1 and P2a hold (Holm), M1-M3 hold, and the P1 estimate >= MDE_105;
               pass only at 210 a view: the same, with MDE_210 <= the P1 estimate < MDE_105 (the user decides);
               fail: anything else (a Haiku team test in the partial view is then unlikely to be informative).
               P2b is not a condition. The secondary interaction (PT - PN) - (FT - FN) is reported beside the gate;
               if it is below MDE_105, the report says A3c's interaction test may be weak even if the gate passes.
Passing the gate is not permission: any LLM game still needs the user's OK on the wording and its own yes as a run.

Usage (repo root):
  python3 -I -B results/2026-12-07-partial-view/tools/pv_gate.py thresholds --runs PRACTICE_RUNS --view R [--json OUT]
  python3 -I -B results/2026-12-07-partial-view/tools/pv_gate.py compare --thresholds THRESHOLDS.json --report REPORT.json
"""
from __future__ import annotations

import argparse
import json
import math
import re
import sys
import tarfile
from itertools import combinations
from pathlib import Path
from typing import Any

sys.dont_write_bytecode = True  # no compiled copies in the results folder
sys.path.insert(0, str(Path(__file__).resolve().parent))
import pv_common as C  # noqa: E402

K = 3.34  # z(1 - 0.05/8) + z(0.80) = 2.50 + 0.84
HAIKU_VARIATIONS = (6, 7, 8)
TALK6 = [C.RESULTS / "2026-11-14-talk-test" / "outputs" / f for f in ("sample_runs.tar.xz", "b1_runs.tar.xz", "b2_runs.tar.xz")]
TALK78 = [C.RESULTS / "2026-11-17-talk-replication" / "outputs" / "rep_runs.tar.xz"]
NOTALK78 = [C.RESULTS / "2026-11-15-haiku-team-power" / "outputs" / "haiku78_runs.tar.xz"]
PUBLISHED = {"talk_wins": 53, "notalk_wins": 59, "estimate": -5.7, "ci": (-14.3, 2.9)}  # results/2026-11-17-talk-replication
NAME = re.compile(r"_stage(\d+)_seed(\d+)\.jsonl$")


def read_wins(archives: list[Path], keep) -> dict[tuple[int, int], bool]:
    """(map, variation) -> won, from the config and summary lines of each game log in the archives (read in memory)."""
    out: dict[tuple[int, int], bool] = {}
    for archive in archives:
        with tarfile.open(archive) as tar:
            for member in tar:
                hit = NAME.search(member.name)
                if not (member.isfile() and hit and keep(member.name)):
                    continue
                lines = tar.extractfile(member).read().decode("utf-8").splitlines()
                config, summary = json.loads(lines[0]), json.loads(lines[-1])
                if config.get("type") != "config" or summary.get("type") != "summary":
                    raise ValueError(f"{member.name}: not a whole game log")
                if "haiku" not in str(config.get("model", "")).lower():
                    raise ValueError(f"{member.name}: not a Haiku game")
                key = (int(hit[1]), int(hit[2]))
                if key != (int(config["stage"]), int(config["seed"])):
                    raise ValueError(f"{member.name}: its name and its config disagree")
                if key in out:
                    raise ValueError(f"two games for map {key[0]}, variation {key[1]} ({member.name})")
                out[key] = summary["result"] == "won"
    return out


def haiku_talk_pairs() -> dict[tuple[int, int], float]:
    """S5's 105 Haiku pairs: talk minus no talk in wins (points), maps 1-35 x variations 6-8, prompt v1.2 (1.2-talk).
    Raises unless they give the published 53 against 59 wins."""
    talk = read_wins(TALK6, lambda n: "-talk_" in n and "_seed6." in n)
    talk.update(read_wins(TALK78, lambda n: "_seed7." in n or "_seed8." in n))
    notalk = read_wins(TALK6, lambda n: "-notalk_" in n and "_seed6." in n)
    notalk.update(read_wins(NOTALK78, lambda n: "_seed7." in n or "_seed8." in n))
    want = {(m, v) for m in C.MAPS for v in HAIKU_VARIATIONS}
    if set(talk) != want or set(notalk) != want:
        raise ValueError("the Haiku talk pairs are not maps 1-35 x variations 6-8 in both arms")
    wins = (sum(talk.values()), sum(notalk.values()))
    if wins != (PUBLISHED["talk_wins"], PUBLISHED["notalk_wins"]):
        raise ValueError(f"the Haiku talk pairs give {wins[0]} against {wins[1]} wins, not the published 53 against 59")
    return {k: 100.0 * talk[k] - 100.0 * notalk[k] for k in sorted(want)}


def spread_by_variations(pairs: dict[tuple[int, int], float]) -> dict[str, Any]:
    """The bootstrap standard error with one, two and three variations a map (each the mean over the choices of
    variations), and the ratio of one to two: how much doubling the games a map cuts the spread."""
    se = {}
    for k in (1, 2, 3):
        values = []
        for chosen in combinations(HAIKU_VARIATIONS, k):
            values.append(C.boot(C.by_map({key: d for key, d in pairs.items() if key[1] in chosen}))[2])
        se[k] = sum(values) / len(values)
    return {"se_one": se[1], "se_two": se[2], "se_three": se[3], "ratio_one_to_two": se[1] / se[2],
            "ratio_two_to_three": se[2] / se[3]}


def thresholds(runs: Path, view: int, variations=C.PRACTICE_VARIATIONS, maps=C.MAPS,
               haiku: dict[tuple[int, int], float] | None = None) -> dict[str, Any]:
    share, p1 = C.load_arm(runs, "share", view, variations, maps)
    none, p2 = C.load_arm(runs, "none", view, variations, maps)
    if p1 or p2:
        raise SystemExit("validity failures in the practice games:\n  " + "\n  ".join(p1 + p2))
    practice = C.contrast(C.win_pairs(share, none))
    haiku = haiku if haiku is not None else haiku_talk_pairs()
    talk = C.contrast(haiku)
    se_s, se_h = practice["se"], talk["se"]
    mde_105 = K * math.sqrt(max(se_s, se_h) ** 2 + se_h ** 2)
    spread = spread_by_variations(haiku)
    ratio = min(math.sqrt(2), spread["ratio_one_to_two"])
    return {
        "view": view, "practice_variations": list(variations), "practice_pairs": practice["pairs"],
        "practice_share_minus_none": practice, "SE_S": se_s,
        "haiku_talk_minus_silent": talk, "SE_H": se_h,
        "k": K, "MDE_105": mde_105, "doubling": spread, "doubling_ratio_used": ratio, "MDE_210": mde_105 / ratio,
    }


def compare(th: dict[str, Any], report: dict[str, Any]) -> dict[str, Any]:
    """The single comparison after the test."""
    fam = report["family"]
    checks = {"P1 holds": fam["P1"]["holds"], "P2a holds": fam["P2a"]["holds"], "M1": report["M1"]["holds"],
              "M2": report["M2"]["holds"], "M3": report["M3"]["holds"]}
    p1 = fam["P1"]["estimate"]
    base = all(checks.values())
    if base and p1 >= th["MDE_105"]:
        verdict = "pass at 105 games a view"
    elif base and th["MDE_210"] <= p1 < th["MDE_105"]:
        verdict = "pass only at 210 games a view (the user decides)"
    else:
        verdict = "fail: a Haiku team test in the partial view is unlikely to be informative, and none is proposed"
    inter = report["secondary"]["interaction_T"]["estimate"]
    return {"verdict": verdict, "checks": checks, "P1_estimate": p1, "MDE_105": th["MDE_105"], "MDE_210": th["MDE_210"],
            "P2b_holds_not_a_condition": fam["P2b"]["holds"], "secondary_interaction": inter,
            "interaction_below_MDE_105": inter < th["MDE_105"]}


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser(description=__doc__.split("\n\n")[0], formatter_class=argparse.RawDescriptionHelpFormatter)
    sub = ap.add_subparsers(dest="command", required=True)
    t = sub.add_parser("thresholds", help="before any test game: SE_S, SE_H, MDE_105, MDE_210")
    t.add_argument("--runs", required=True, help="the practice games' logs (pv_teams.py)")
    t.add_argument("--view", required=True, type=int, help="the chosen R")
    t.add_argument("--variations", default="1-3", help="practice variations (other values: dry runs only)")
    t.add_argument("--maps", default="1-35")
    t.add_argument("--json", help="write the thresholds here (committed with the amendment)")
    c = sub.add_parser("compare", help="after the test: the one comparison")
    c.add_argument("--thresholds", required=True)
    c.add_argument("--report", required=True, help="pv_report.py --json")
    args = ap.parse_args(argv)
    if args.command == "thresholds":
        th = thresholds(Path(args.runs), args.view, C.PV.numbers(args.variations), C.PV.numbers(args.maps))
        h = th["haiku_talk_minus_silent"]
        print(f"Practice, R = {args.view}: share minus share nothing {C.fmt(th['practice_share_minus_none']['estimate'])} "
              f"points over {th['practice_pairs']} pairs; SE_S {th['SE_S']:.2f}")
        print(f"Haiku talk minus silent (S5, 105 pairs): {C.fmt(h['estimate'])} points "
              f"({C.fmt(h['ci'][0])} to {C.fmt(h['ci'][1])}; published -5.7, -14.3 to +2.9); SE_H {th['SE_H']:.2f}")
        d = th["doubling"]
        print(f"Spread with one, two, three variations a map: {d['se_one']:.2f}, {d['se_two']:.2f}, {d['se_three']:.2f};"
              f" doubling cuts it by {d['ratio_one_to_two']:.2f} (ratio used {th['doubling_ratio_used']:.3f})")
        print(f"k {K}; MDE_105 {th['MDE_105']:.1f} points; MDE_210 {th['MDE_210']:.1f} points")
        if args.json:
            Path(args.json).write_text(json.dumps(th, indent=1) + "\n")
        return 0
    th = json.loads(Path(args.thresholds).read_text())
    report = json.loads(Path(args.report).read_text())
    out = compare(th, report)
    print(json.dumps(out, indent=1))
    return 0


if __name__ == "__main__":
    sys.exit(main())
