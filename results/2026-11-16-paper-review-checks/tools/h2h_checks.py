"""Head-to-head numbers the blind reviewers of the workshop paper asked for (16 Nov 2026; saved results only).

Reads the round robin's pair records (results/paper/versus_tables.md, Table V1c: won-lost-undecided, row against column)
and the solo scores (results/paper/per_game.csv, the 105 common games), and prints:
  - the share of decided games won by the agent that kills more alone, and by the agent that wins more alone;
  - the ceiling: the share any single order can reach (each pair's own leader), which is the head-to-head order itself;
  - the same shares within the four close pairs (Sol-Opus and the three pairs among Luna, Sonnet and Haiku);
  - which close pairs the solo-kills order reverses.
    python3 -I results/2026-11-16-paper-review-checks/tools/h2h_checks.py      # from the repo root
"""
import csv
import itertools
import re
from collections import defaultdict
from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
NAMES = ["gpt-6.1-sol", "Claude Opus 5.5", "gpt-6-luna", "Claude Sonnet 5.5", "Claude Haiku 5.5", "GLM 5", "TypeSafe Jev 1.14"]
SHORT = dict(zip(NAMES, ["Sol", "Opus", "Luna", "Sonnet", "Haiku", "GLM", "Jev"]))
SOLO = {"gpt-6.1-sol": "gpt-6.1-sol", "Claude Opus 5.5": "Claude Opus 5.5", "gpt-6-luna": "gpt-6-luna",
        "Claude Sonnet 5.5": "Claude Sonnet 5.5", "Claude Haiku 5.5": "Claude Haiku 5.5", "GLM 5": "GLM 5 (open weights)",
        "TypeSafe Jev 1.14": "TypeSafe Jev 1.14"}
CLOSE = {frozenset(p) for p in (("Sol", "Opus"), ("Luna", "Sonnet"), ("Luna", "Haiku"), ("Sonnet", "Haiku"))}


def main():
    text = (ROOT / "results" / "paper" / "versus_tables.md").read_text()
    block = text.split("## Table V1c", 1)[1].split("## Table V2", 1)[0]
    won = {}
    for line in block.splitlines():
        cells = [c.strip() for c in line.strip().strip("|").split("|")]
        if cells and cells[0] in NAMES and len(cells) == 8:
            for col, cell in zip(NAMES, cells[1:]):
                m = re.fullmatch(r"(\d+)-(\d+)-(\d+)", cell)
                if m:
                    won[(cells[0], col)] = int(m.group(1))
    assert len(won) == 42, len(won)
    kills, wins = defaultdict(float), defaultdict(int)
    for r in csv.DictReader(open(ROOT / "results" / "paper" / "per_game.csv")):
        if r["table"] == "common105":
            for n, solo in SOLO.items():
                if r["player"] == solo:
                    kills[n] += int(r["kills"]) / 105
                    wins[n] += int(r["result"] == "won")
    decided = sum(won.values())
    totals = {"kills": 0, "wins": 0, "ceiling": 0}
    close = {"kills": 0, "wins": 0, "ceiling": 0, "decided": 0}
    reversed_pairs = []
    for a, b in itertools.combinations(NAMES, 2):
        wa, wb = won[(a, b)], won[(b, a)]
        by_kills = wa if kills[a] > kills[b] else wb
        by_wins = wa if wins[a] > wins[b] else wb
        totals["kills"] += by_kills
        totals["wins"] += by_wins
        totals["ceiling"] += max(wa, wb)
        if frozenset((SHORT[a], SHORT[b])) in CLOSE:
            close["kills"] += by_kills
            close["wins"] += by_wins
            close["ceiling"] += max(wa, wb)
            close["decided"] += wa + wb
            if by_kills < max(wa, wb):
                reversed_pairs.append(f"{SHORT[a]}-{SHORT[b]} ({wa}-{wb}; solo kills {kills[a]:.2f} and {kills[b]:.2f})")
    print(f"decided games: {decided}")
    for k, label in (("kills", "more solo kills"), ("wins", "more solo wins"), ("ceiling", "best possible order (each pair's own leader)")):
        print(f"  agent with {label}: {totals[k]} of {decided} = {100 * totals[k] / decided:.1f}%")
    print(f"within the four close pairs ({close['decided']} decided games):")
    for k, label in (("kills", "more solo kills"), ("wins", "more solo wins"), ("ceiling", "each pair's own leader")):
        print(f"  {label}: {close[k]} = {100 * close[k] / close['decided']:.1f}%")
    print("close pairs whose head-to-head leader is not the solo-kills leader:", "; ".join(reversed_pairs))
    print("solo wins:", {SHORT[n]: wins[n] for n in NAMES})


if __name__ == "__main__":
    main()
