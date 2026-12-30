"""Score answers to the 30-kill check against the hidden key, by the rule fixed on 12 Nov (sample section of README):
yes agrees with shown/offered, no with own line/led/at a spawn; agreement overall and by label, Cohen's kappa, can't-tell
counts. Under 80% agreement or kappa under 0.6, the sorting is not good enough to carry the claim as worded.

    python3 -I results/2026-11-12-sorting-check/tools/score.py ANSWERS.json      # {"1": {"answer": "yes"|"no"|"unsure"}, ...}
"""
import json
import sys
from collections import Counter
from pathlib import Path

KEY = Path(__file__).resolve().parents[1] / "sample" / "key.json"
YES = {"shown", "offered"}


def main(path):
    key = json.loads(KEY.read_text())
    ans = json.loads(Path(path).read_text())
    rows = []
    for n in sorted(key, key=int):
        a = (ans.get(n) or {}).get("answer")
        rows.append((n, key[n]["label"], "yes" if key[n]["label"] in YES else "no", a, (ans.get(n) or {}).get("reason", "")))
    judged = [r for r in rows if r[3] in ("yes", "no")]
    agree = sum(r[2] == r[3] for r in judged)
    po = agree / len(judged)
    pk = Counter(r[2] for r in judged)
    pa = Counter(r[3] for r in judged)
    pe = sum(pk[x] * pa[x] for x in ("yes", "no")) / len(judged) ** 2
    kappa = (po - pe) / (1 - pe) if pe < 1 else float("nan")
    print(f"Answered yes or no: {len(judged)} of 30; can't tell {sum(r[3] == 'unsure' for r in rows)}; blank {sum(r[3] is None for r in rows)}.")
    print(f"Agreement with the program: {agree} of {len(judged)} = {100 * po:.0f}%; Cohen's kappa {kappa:.2f}. "
          f"Pass mark 80% and 0.6: {'PASS' if po >= 0.8 and kappa >= 0.6 else 'FAIL'}.")
    print("By the program's label:")
    for lab in ("shown", "offered", "own line", "led", "at a spawn"):
        rs = [r for r in judged if r[1] == lab]
        print(f"  {lab:10s} {sum(r[2] == r[3] for r in rs)} of {len(rs)} agree")
    print("Disagreements:")
    for n, lab, want, a, why in rows:
        if a in ("yes", "no") and a != want:
            print(f"  kill {n}: program '{lab}' ({want}), answer {a}. {why}")


if __name__ == "__main__":
    main(sys.argv[1])
