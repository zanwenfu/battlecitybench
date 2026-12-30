"""Follow-up, chosen after D2 was seen (exploratory): is "the departing side wins" just "the stronger player wins"?
For each player: its win share in decided duels where, at the first difference, it departed from the hints and its
opponent followed, against its win share where it followed and the opponent departed. Same opponents mix only
roughly; a paired version by opponent is also given (pairings with both kinds of duel).

    python3 -I results/2026-11-13-duel-hints/tools/within_pair.py outputs/duel_hints_rows.jsonl > outputs/within_pair.txt
"""
import json
import sys
from collections import Counter, defaultdict

NAMES = {"sol": "Sol", "opus": "Opus", "luna": "Luna", "sonnet": "Sonnet", "haiku": "Haiku", "glm5": "GLM", "jev": "Jev"}
ORDER = ["Sol", "Opus", "Luna", "Sonnet", "Haiku", "GLM", "Jev"]


def main(path):
    c = defaultdict(Counter)
    pair = defaultdict(lambda: defaultdict(Counter))
    overall = defaultdict(Counter)
    for g in map(json.loads, open(path)):
        if g["result"] not in ("p1", "p2"):
            continue
        names = [NAMES[g["p1"]], NAMES[g["p2"]]]
        win = 0 if g["result"] == "p1" else 1
        for s in (0, 1):
            overall[names[s]]["games"] += 1
            overall[names[s]]["won"] += s == win
        a = g.get("at_k")
        if not a or not all(a) or a[0]["follow"] == a[1]["follow"]:
            continue
        for s in (0, 1):
            kind = "departed" if not a[s]["follow"] else "followed"
            c[names[s]][kind] += 1
            c[names[s]][kind + " won"] += s == win
            pair[names[s]][names[1 - s]][kind] += 1
            pair[names[s]][names[1 - s]][kind + " won"] += s == win
    print("Win share at first differences where exactly one side follows the hints (decided duels).")
    print(f"{'player':8s} {'all decided duels':>18s} {'it departed, opponent followed':>32s} {'it followed, opponent departed':>32s}  paired by opponent (departed minus followed)")
    for p in ORDER:
        o, x = overall[p], c[p]
        d = x["departed won"] / x["departed"] if x["departed"] else float("nan")
        f = x["followed won"] / x["followed"] if x["followed"] else float("nan")
        diffs, w = [], []
        for opp, y in pair[p].items():
            if y["departed"] and y["followed"]:
                diffs.append(y["departed won"] / y["departed"] - y["followed won"] / y["followed"])
                w.append(min(y["departed"], y["followed"]))
        pd = sum(a * b for a, b in zip(diffs, w)) / sum(w) if w else float("nan")
        print(f"{p:8s} {100 * o['won'] / o['games']:17.0f}% {100 * d:22.0f}% of {x['departed']:3d}     {100 * f:22.0f}% of {x['followed']:3d}     "
              f"{100 * pd:+.0f} points over {len(diffs)} opponents")


if __name__ == "__main__":
    main(sys.argv[1])
