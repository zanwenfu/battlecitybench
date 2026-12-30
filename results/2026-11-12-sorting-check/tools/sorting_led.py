"""A seventh way of sorting, added on 13 Nov after the blind AI reader disagreed with the program on one sample kill
(kill 28: the model took the spot listed for the enemy, the enemy moved out of the line before the bullet left and
drove back into it; the program says 'led', the reader 'yes'). Found after looking, so exploratory.

V6: as used (V0), except that a 'led' kill counts as hinted when, at the start of the answer, LINES OF FIRE named that
enemy as the first hit in the bullet's direction or the answer took the spot listed for it (the reader's reading).

    python3 -I results/2026-11-12-sorting-check/tools/sorting_led.py TABLEDIR > outputs/sorting_led.txt
"""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import sorting_variants as SV  # noqa: E402

KR = SV.KR
_old = SV.sort_kill
SV.VARIANTS = [("V0", "as used"), ("V6", "led kills count as hinted when the hint named the enemy or its spot was taken")]
COUNT = {"led": 0, "led, hinted": 0}


def sort_kill(k, row, prev, v):
    if v != "V6":
        return _old(k, row, prev, v)
    base, letter = KR.classify(k, row)
    if base == "no shot":
        return "no shot"
    if base in ("shown", "offered"):
        return "hinted"
    if base == "led" and row:
        who = KR.letter_at(row, k.get("target_at_start"))
        COUNT["led"] += 1
        if who and (SV.shown(row, who, k["dir"]) or SV.offered(row, who, k["dir"], 0.5, True)):
            COUNT["led, hinted"] += 1
            return "hinted"
    return "other"


SV.sort_kill = sort_kill

if __name__ == "__main__":
    SV.main(sys.argv[1])
    print(f"\nLed kills (six models, base games): {COUNT['led']}; of them the hint had named the enemy or its spot was taken: "
          f"{COUNT['led, hinted']} ({100 * COUNT['led, hinted'] / max(COUNT['led'], 1):.0f}%).")
