"""Score the blind reader's judgements of 60 sampled claims against the rules' verdicts (free).

    python3 -I results/2026-11-14-misreads/tools/score_blind.py ANSWERS.json > outputs/blind_score.txt
"""
import json
import sys
from collections import Counter
from pathlib import Path

key = json.loads((Path(__file__).resolve().parents[1] / "outputs" / "blind_key.json").read_text())
ans = json.loads(Path(sys.argv[1]).read_text())
for verdict, label in ((False, "flagged wrong by the rules"), (True, "judged right by the rules")):
    items = [n for n, k in key.items() if k["rule_says_right"] is verdict]
    c = Counter((ans.get(n) or {}).get("answer") for n in items)
    agree = c["consistent"] if verdict else c["inconsistent"]
    print(f"{label}: {len(items)} items; the reader says consistent {c['consistent']}, inconsistent {c['inconsistent']}, unclear {c['unclear']}; "
          f"agrees with the rules on {agree} ({100 * agree / len(items):.0f}%)")
    if not verdict:
        by = Counter(key[n]["kind"] for n in items if (ans.get(n) or {}).get("answer") == "inconsistent")
        tot = Counter(key[n]["kind"] for n in items)
        print("   confirmed wrong, by kind: " + ", ".join(f"{k} {by[k]}/{tot[k]}" for k in tot))
        byp = Counter(key[n]["player"] for n in items if (ans.get(n) or {}).get("answer") == "inconsistent")
        totp = Counter(key[n]["player"] for n in items)
        print("   confirmed wrong, by model: " + ", ".join(f"{k} {byp[k]}/{totp[k]}" for k in totp))
