"""Apply the meanings written in advance in section 8 of research_notes/partial_view_plan_2026-12-07.md to the registered
tools' outputs (pv_report.py's JSON and pv_gate.py compare's JSON). It computes nothing new: every number is read from
those two files. For each pre-written reading it records the plan's sentence word for word, the condition the plan gives,
the numbers that decide it, and whether the condition holds. Where the plan's words leave a choice, the record says so.

usage: python3 -I -B readings.py REPORT.json GATE.json OUT.json
"""
from __future__ import annotations

import json
import sys
from pathlib import Path

PLAN = {
    "P1 fails": "**P1 fails.** One of three readings, fixed now. In each, A3c and A7b are dropped (paper plan section 6); "
                "A4 still runs.",
    "Inconclusive": "*Inconclusive* (the interval includes 0 and reaches +10 points or more): a T2 row with the games it "
                    "would need.",
    "Ruled out": "*Ruled out* (the upper end is below +10 points): \"in this game, even a script that acts on every "
                 "sighting gains little in wins\".",
    "Wins miss it": "*Wins miss it* (P1 fails, but team kills, message-first kills or sighting turns clearly rise): S4's "
                    "point that measures of how the tanks play see what wins miss.",
    "M1 or M2 fails": "If M1 or M2 fails, a null P1 is reported as \"the scripts rarely used the messages\", not as a "
                      "blind spot of the checks.",
    "P2a holds, scrambled gains": "**P2a holds, and scrambled also gains** (PX - PN above 0): a finding, written now: "
                                  "\"plausible messages alone help; true ones help more\". It is not a design failure.",
    "P2a fails": "**P2a fails:** the checks did not tell true from false content. The content claim is not made, and the "
                 "gate fails.",
    "P2b fails": "**P2b fails** (scrambled recovers half the gain or more): the content claim is weakened to \"much of the "
                 "gain comes from moving toward plausible places\", and reported so.",
    "Gate pass 105": "**Pass at 105 a view:** P1 and P2a hold (Holm), M1-M3 hold, and the P1 estimate (which equals P4 "
                     "for the main reader) is at least `MDE_105`.",
    "Gate pass 210": "**Pass only at 210 a view:** the same, with `MDE_210` <= the P1 estimate < `MDE_105`. 210 games a "
                     "view need the user's decision.",
    "Gate fail": "**Fail:** anything else. A Haiku team test in the partial view is then unlikely to be informative, and "
                 "none is proposed.",
    "Interaction below MDE_105": "The secondary interaction (PT - PN) - (FT - FN) is reported beside the gate. If it is "
                                 "below `MDE_105`, the report says that A3c's interaction test may be weak even if the "
                                 "gate passes.",
}


def main() -> int:
    report = json.loads(Path(sys.argv[1]).read_text())
    gate = json.loads(Path(sys.argv[2]).read_text())
    fam, sec, meas = report["family"], report["secondary"], report["measures"]
    p1, p2a, p2b = fam["P1"], fam["P2a"], fam["P2b"]
    px_pn = report["beside"]["PX_minus_PN"]
    lo, hi = p1["ci"]
    out = {"numbers": {
        "P1": {k: p1[k] for k in ("estimate", "ci", "p", "p_holm", "holds")},
        "P2a": {k: p2a[k] for k in ("estimate", "ci", "p", "p_holm", "holds")},
        "P2b": {k: p2b[k] for k in ("estimate", "ci", "p", "p_holm", "holds")},
        "PX_minus_PN": {k: px_pn[k] for k in ("estimate", "ci", "p", "upper_below_10")},
        "M1": report["M1"], "M2": report["M2"], "M3": report["M3"],
        "team_kills_P1": {k: sec["team_kills_P1"][k] for k in ("estimate", "ci", "p")},
        "sighting_answers": {a: [meas[a]["sighting_answers"], meas[a]["answers"]] for a in ("PS", "PN", "PX")},
        "message_first": {a: [meas[a]["message_first"], meas[a]["bullet_kills_credited"]] for a in ("PS", "PX")},
        "gate": gate}}
    r = {}
    r["P1 fails"] = {"applies": not p1["holds"]}
    r["Inconclusive"] = {"condition": "P1 fails, and its 95% interval includes 0 and its upper end is +10 points or more",
                         "applies": (not p1["holds"]) and lo <= 0 <= hi and hi >= 10}
    r["Ruled out"] = {"condition": "P1 fails, and the upper end of its 95% interval is below +10 points",
                      "applies": (not p1["holds"]) and hi < 10}
    tk = sec["team_kills_P1"]
    r["Wins miss it"] = {
        "condition": "P1 fails, but team kills, message-first kills or sighting turns clearly rise",
        "team_kills_clear_rise": tk["ci"][0] > 0 and tk["p"] < 0.05,
        "team_kills_rule_used": "clearly rise = the PS - PN team-kill difference has its 95% interval above 0 and exact "
                                "p < 0.05 (two-sided)",
        "message_first_and_sighting_turns_note": (
            "share nothing has no message-first kills and no sighting turns by definition (section 7: 'It is 0 for share "
            "nothing by definition'), so both are higher in PS than in PN whatever happens; the plan does not say what "
            "they rise against. Against the scrambled team (M3), the message-first share is "
            f"{report['M3']['PS']:.3f} in PS and {report['M3']['PX']:.3f} in PX, difference "
            f"{report['M3']['difference']:+.3f} (95% interval {report['M3']['ci'][0]:+.3f} to {report['M3']['ci'][1]:+.3f})."),
        "applies_on_team_kills": (not p1["holds"]) and tk["ci"][0] > 0 and tk["p"] < 0.05}
    r["M1 or M2 fails"] = {"applies": (not p1["holds"]) and not (report["M1"]["holds"] and report["M2"]["holds"])}
    r["P2a holds, scrambled gains"] = {"applies": p2a["holds"] and px_pn["estimate"] > 0}
    r["P2a fails"] = {"applies": not p2a["holds"]}
    r["P2b fails"] = {"applies": not p2b["holds"]}
    g = gate["verdict"]
    r["Gate pass 105"] = {"applies": g.startswith("pass at 105")}
    r["Gate pass 210"] = {"applies": g.startswith("pass only at 210")}
    r["Gate fail"] = {"applies": g.startswith("fail")}
    r["Interaction below MDE_105"] = {"applies": gate["interaction_below_MDE_105"],
                                      "interaction": gate["secondary_interaction"], "MDE_105": gate["MDE_105"]}
    for k in r:
        r[k]["plan_sentence"] = PLAN[k]
    out["readings"] = r
    out["apply"] = [k for k, v in r.items() if v.get("applies")]
    Path(sys.argv[3]).write_text(json.dumps(out, indent=1) + "\n")
    print(json.dumps({"apply": out["apply"], "numbers": {k: out["numbers"][k] for k in ("P1", "P2a", "P2b", "PX_minus_PN")}},
                     indent=1))
    return 0


if __name__ == "__main__":
    sys.exit(main())
