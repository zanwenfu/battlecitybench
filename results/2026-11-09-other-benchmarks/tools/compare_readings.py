"""Is every number in scores.csv the number a second, independent reading of the same pages found?

    nice -n 10 python3 -I results/2026-11-09-other-benchmarks/tools/compare_readings.py     # from the repo root

scores.csv holds the first reading (first_reading.md). second_reading/rows.csv was written by a reader that did not
see the first reading. Both sides are compared as sets of (leaderboard, view, model, value); any value on one side
only is printed. The second reading's extra view (Vending-Bench 2's geometric mean) is listed and left out.
"""
import csv
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parents[1]
SOURCE = {"1": "gbench", "2": "runebench", "3": "llmchess", "4": "dubesor", "5": "kaggle", "6": "vending2",
          "7": "epochchess", "8": "epochmystery"}
VIEW = {("gbench", "Combined"): "combined", ("gbench", "Agentic Coding"): "agentic coding",
        ("gbench", "One-shot Coding"): "one-shot coding", ("gbench", "Social Intelligence"): "social intelligence",
        ("runebench", "⟨ln⟩"): "composite", ("llmchess", "Elo"): "elo",
        ("dubesor", "Mixed Modes"): "mixed modes", ("dubesor", "Reasoning"): "reasoning",
        ("dubesor", "Continuation"): "continuation", ("dubesor", "Puzzle Rating"): "puzzle rating",
        ("kaggle", "Score"): "all games",
        ("vending2", "Money Balance (Arithmetic mean; the page's default)"): "average balance",
        ("epochchess", "Leaderboard Accuracy"): "accuracy", ("epochmystery", "Leaderboard Accuracy"): "accuracy"}
EXTRA = {("vending2", "Money Balance (Geometric mean; a switch under the table; not the default)")}


def number(text):
    return float(text.replace("$", "").replace(",", "").replace("%", ""))


first = set()
with open(HERE / "scores.csv", newline="") as f:
    for r in csv.DictReader(f):
        first.add((r["source"], r["view"], r["model"], float(r["score"])))

second, absent, extra, doubtful = set(), set(), [], []
with open(HERE / "second_reading" / "rows.csv", newline="") as f:
    for r in csv.DictReader(f):
        src = SOURCE[r["source"]]
        if (src, r["view"]) in EXTRA:
            extra.append((src, r["view"], r["which_of_six"], r["value_as_printed"]))
            continue
        view = VIEW[(src, r["view"])]
        if r["value_as_printed"] == "ABSENT":
            absent.add((src, view, r["which_of_six"]))
            continue
        second.add((src, view, r["which_of_six"], number(r["value_as_printed"])))
        if "DOUBTFUL" in r["how_read"]:
            doubtful.append((src, view, r["model_as_printed"], r["value_as_printed"]))

print(f"first reading: {len(first)} values; second reading: {len(second)} values, {len(absent)} models marked absent")
print(f"in both: {len(first & second)}")
for label, rows in (("only in the first reading", first - second), ("only in the second reading", second - first)):
    print(f"{label}: {len(rows)}")
    for row in sorted(rows):
        print("   ", row)
listed = {(s, v, m) for s, v, m, _ in first}
clash = sorted(a for a in absent if a in listed)
print(f"marked absent by the second reading but present in the first: {len(clash)}", *clash)
views = {(s, v) for s, v, _ in listed}
six = ["Opus", "Sol", "Sonnet", "Haiku", "Luna", "GLM"]
missing_first = {(s, v, m) for s, v in views for m in six if (s, v, m) not in listed}
print("models the first reading lacks:", sorted(missing_first))
print("models the second reading marks absent:", sorted(absent))
print("same sets of missing models:", missing_first == absent)
print("names the second reading could not settle:", doubtful)
print(f"extra rows in the second reading, not compared: {len(extra)}")
for row in extra:
    print("   ", row)
ok = first == second and not clash and missing_first == absent
print("RESULT:", "the two readings agree on every value" if ok else "THE TWO READINGS DIFFER")
sys.exit(0 if ok else 1)
