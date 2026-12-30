"""The board-reading test, analysed as planned (free: no model, no key).

    nice -n 10 python3 results/2026-11-08-final-runs/tools/final_reading.py ITEMS ANSWERS_DIR LOGS
        # ITEMS: items.jsonl; ANSWERS_DIR: the folder of answers-<Model>.jsonl (sample and rest together);
        # LOGS: the final run's logs (for Question 1's kills lost without hints, through final_a.py)
Plan: research_notes/analysis_plan_reading_2026-11-08.md. R1: each model's accuracy on each question type, 95% range
resampling questions (10,000 draws, seed 1), against chance. R2 (exploratory): the models in order of reading accuracy
beside their kills lost without hints. R3 (exploratory): first-hit accuracy by the answer's kind and by whether the way
needs a turn. Writes results/2026-11-08-final-runs/final-reading.md.
"""
from __future__ import annotations

import json
import random
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(Path(__file__).resolve().parent))
import final_a  # noqa: E402

MODELS = ("Opus", "Sol", "Sonnet", "Haiku", "Luna", "GLM", "Jev")
DRAWS = 10_000


def boot(hits):
    rng = random.Random(1)
    means = sorted(sum(rng.choice(hits) for _ in hits) / len(hits) for _ in range(DRAWS))
    return sum(hits) / len(hits), means[int(0.025 * DRAWS)], means[int(0.975 * DRAWS) - 1]


def pct(t):
    return f"{t[0]:.0%} ({t[1]:.0%} to {t[2]:.0%})"


def main():
    items = {i["id"]: i for i in (json.loads(line) for line in Path(sys.argv[1]).read_text().splitlines())}
    answers = {}
    for m in MODELS:
        rows = [json.loads(line) for line in (Path(sys.argv[2]) / f"answers-{m}.jsonl").read_text().splitlines()]
        assert sorted(a["id"] for a in rows) == sorted(items), (m, len(rows))
        answers[m] = {a["id"]: a for a in rows}
    chance = {t: sum(1 / len(i["options"]) for i in items.values() if i["type"] == t) / sum(i["type"] == t for i in items.values())
              for t in ("first", "drive")}
    acc = {}
    L = ["# Board reading (written by tools/final_reading.py)", "",
         f"{len(items)} questions, the same for every model (plan: research_notes/analysis_plan_reading_2026-11-08.md). An "
         "unusable answer counts as wrong. 95% ranges resample questions.", "",
         "## R1, each model", "", f"| Model | First hit (chance {chance['first']:.0%}) | Drive (chance {chance['drive']:.0%}) | "
         "Unusable | Cost |", "|---|---|---|---|---|"]
    for m in MODELS:
        a = answers[m]
        for t in ("first", "drive"):
            acc[(m, t)] = boot([float(a[i]["answer"] == items[i]["truth"]) for i in sorted(items) if items[i]["type"] == t])
        reads = {t: acc[(m, t)][1] > chance[t] for t in ("first", "drive")}
        L.append(f"| {m} | {pct(acc[(m, 'first')])}{' reads' if reads['first'] else ''} | {pct(acc[(m, 'drive')])}"
                 f"{' reads' if reads['drive'] else ''} | {sum(x['answer'] is None for x in a.values())} | "
                 f"${sum(x.get('cost_usd') or 0 for x in a.values()):.3f} |")
    withh, without, _, _ = final_a.load(Path(sys.argv[3]))
    lost = {m: sum(without[k] - withh[k] for k in without if k[0] == m) / sum(k[0] == m for k in without) for m in MODELS}
    L += ["", "## R2, reading beside the loss without hints (exploratory: 7 models, no test)", "",
          "| Model | First hit | Drive | Kills a game lost without hints |", "|---|---|---|---|"]
    for m in sorted(MODELS, key=lambda m: -acc[(m, "first")][0]):
        L.append(f"| {m} | {acc[(m, 'first')][0]:.0%} | {acc[(m, 'drive')][0]:.0%} | {-lost[m]:+.2f} |")
    L += ["", "## R3, first-hit questions split (exploratory)", "",
          "| Model | An enemy | Brick | Steel or edge | Facing that way already | Needs a turn |", "|---|---|---|---|---|---|"]
    kind = lambda i: "enemy" if i["truth"].startswith("enemy") else "brick" if i["truth"] == "brick" else "other"  # noqa: E731
    firsts = [i for i in items.values() if i["type"] == "first"]
    for m in MODELS:
        a = answers[m]
        cell = lambda sel: (lambda xs: f"{sum(xs) / len(xs):.0%} of {len(xs)}" if xs else "-")(  # noqa: E731
            [float(a[i["id"]]["answer"] == i["truth"]) for i in firsts if sel(i)])
        L.append(f"| {m} | {cell(lambda i: kind(i) == 'enemy')} | {cell(lambda i: kind(i) == 'brick')} | "
                 f"{cell(lambda i: kind(i) == 'other')} | {cell(lambda i: i['direction'] == i['facing'])} | "
                 f"{cell(lambda i: i['direction'] != i['facing'])} |")
    (HERE / "final-reading.md").write_text("\n".join(L) + "\n")
    print("\n".join(L))


if __name__ == "__main__":
    main()
