"""EXPLORATORY: the registered practice rules applied to the full-use reader's practice games (pv_fulluse.py), with the
registered tools' own functions (pv_window.py: rules (a) and (b), the tie rule, the scramble checks, the power statement;
pv_gate.py: the gate's thresholds). Free: reads and replays logs; no model, no API call.

Window sizes 4, 6 and 8 only. R = 10 is not eligible for the full-use reader either: rule (a) reads only the
share-nothing games, which are the registered share-nothing games (checked here action for action at 4, 6 and 8, and true
by construction at 10), and at R = 10 those fail rule (a) (2,949 of 14,741 turns, 20.005%, above 20%).

usage (repo root): python3 -I -B results/2026-12-08-partial-view-practice/tools/pv_fulluse_report.py [--scramble-all]
"""
from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path

REPO = Path(__file__).resolve().parents[3]
sys.dont_write_bytecode = True
sys.path.insert(0, str(REPO / "results/2026-12-07-partial-view/tools"))
import pv_common as C  # noqa: E402
import pv_gate as G  # noqa: E402
import pv_window as W  # noqa: E402

OUT = REPO / "results/2026-12-08-partial-view-practice"
RUNS = OUT / "runs_fulluse"
REGISTERED = OUT / "runs"
SIZES = (4, 6, 8)


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--scramble-all", action="store_true", help="the scramble checks at every size, not only the chosen")
    a = ap.parse_args()
    out = {"sizes": {}, "problems": []}
    haiku = G.haiku_talk_pairs()
    for R in SIZES:
        ps, p1 = C.load_arm(RUNS, "share", R, C.PRACTICE_VARIATIONS)
        pn, p2 = C.load_arm(RUNS, "none", R, C.PRACTICE_VARIATIONS)
        px, p3 = C.load_arm(RUNS, "scrambled", R, C.PRACTICE_VARIATIONS)
        out["problems"] += p1 + p2 + p3
        same = {f"{m}/{v}": C.PV.same_actions(g.path, C.game_path(REGISTERED, "none", R, m, v))[:2]
                for (m, v), g in sorted(pn.items())}
        differ = {k: v for k, v in same.items() if v}
        a_turns = sum(g.view_counts()["rule_a_turns"] for g in pn.values())
        a_all = sum(g.view_counts()["rule_a_sees_all"] for g in pn.values())
        sw, nw = sum(g.won for g in ps.values()), sum(g.won for g in pn.values())
        diff = C.contrast(C.win_pairs(ps, pn))
        rows = [json.loads(l) for f in sorted((OUT / "rows_fulluse").glob(f"*_share_r{R}_*.jsonl")) for l in open(f)]
        out["sizes"][R] = {
            "none_equals_registered_none": not differ, "none_pairs_compared": len(same), "differing": differ,
            "rule_a_sees_all": a_all, "rule_a_turns": a_turns, "rule_a_share": a_all / a_turns,
            "rule_a_holds": W.rule_a_holds(a_all, a_turns), "share_wins": sw, "none_wins": nw,
            "scrambled_wins": sum(g.won for g in px.values()), "rule_b_holds": W.rule_b_holds(sw, nw),
            "share_minus_none": diff,
            "share_reader_steps": {k: sum(r[k] for r in rows) for k in ("reported_shot", "avoid", "sighting", "exploring")},
            "share_team_kills_minus_none": C.contrast(C.win_pairs(ps, pn, lambda g: g.team_kills())),
            "scrambled_minus_none": C.contrast(C.win_pairs(px, pn)),
            "share_minus_scrambled": C.contrast(C.win_pairs(ps, px)),
        }
        s = out["sizes"][R]
        s["eligible"] = s["rule_a_holds"] and s["rule_b_holds"]
        th = G.thresholds(RUNS, R, haiku=haiku)
        s["thresholds"] = {k: th[k] for k in ("SE_S", "SE_H", "k", "MDE_105", "MDE_210", "doubling_ratio_used")}
        pw = W.power(RUNS, R, th)
        s["power"] = {k: pw[k] for k in ("practice", "se", "expected_test", "detectable_single",
                                         "detectable_holm_strictest", "chance")}
    eligible = {R: s["share_minus_none"]["estimate"] for R, s in out["sizes"].items() if s["eligible"]}
    out["choice"] = W.pick_size(eligible)
    out["best_difference"] = max(eligible.values()) if eligible else None
    for R in (SIZES if a.scramble_all else ([out["choice"]] if out["choice"] else [])):
        sc = W.scramble(RUNS, R, (10, 1))
        out["sizes"][R]["scramble"] = {k: sc.get(k) for k in ("problems", "scrambled", "share", "acting_ratio", "checks",
                                                              "px_minus_pn", "verdict")}
    (OUT / "outputs" / "fulluse_report.json").write_text(json.dumps(out, indent=1, default=str) + "\n")
    for R, s in out["sizes"].items():
        d, p = s["share_minus_none"], s["power"]
        print(f"R = {R}: none = registered none on {s['none_pairs_compared']} pairs: {s['none_equals_registered_none']}; "
              f"(a) {s['rule_a_sees_all']}/{s['rule_a_turns']} ({100 * s['rule_a_share']:.1f}%); (b) share "
              f"{s['share_wins']}, none {s['none_wins']}, scrambled {s['scrambled_wins']}; eligible {s['eligible']}; "
              f"P1 {C.fmt(d['estimate'])} ({C.fmt(d['ci'][0])} to {C.fmt(d['ci'][1])}; p {d['p']:.3g}; SE {d['se']:.2f}); "
              f"steps {s['share_reader_steps']}")
        x = s["scrambled_minus_none"]
        print(f"        scrambled minus none {C.fmt(x['estimate'])} ({C.fmt(x['ci'][0])} to {C.fmt(x['ci'][1])}; p {x['p']:.3g})")
        print(f"        power: expected test P1 {C.fmt(p['expected_test']['P1'])}; P2a practice {C.fmt(p['practice']['P2a'])}; "
              f"chance P1 {100 * p['chance']['P1']:.1f}%, P1 and P2a {100 * p['chance']['P1_and_P2a']:.1f}%, gate at 105 "
              f"{100 * p['chance']['gate_105']:.1f}%, only at 210 {100 * p['chance']['gate_210_only']:.1f}%; MDE_105 "
              f"{s['thresholds']['MDE_105']:.1f}, MDE_210 {s['thresholds']['MDE_210']:.1f}")
        if "scramble" in s:
            sc = s["scramble"]
            print(f"        scramble: {sc['verdict']}; (i) {sc['scrambled'] and sc['scrambled']['i']}; (ii) "
                  f"{sc['scrambled'] and sc['scrambled']['ii']}; ratio {sc['acting_ratio']}")
    print("problems:", out["problems"][:5])
    print("choice:", out["choice"], "best difference", out["best_difference"])
    return 0 if not out["problems"] else 1


if __name__ == "__main__":
    sys.exit(main())
