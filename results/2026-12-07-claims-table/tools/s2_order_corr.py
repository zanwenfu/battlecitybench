"""Real-time order correlations for claims-table row S2.6 (Mon 7 Dec 2026, after the fresh-reader check).

Free: reads two saved text files, plays no game and calls no model. Exploratory: the data were seen long ago.

    nice -n 10 python3 -I tools/s2_order_corr.py ${BCB_REPO}

Inputs (the 35 real-time games, every map, variation 6, and the same models' turn-mode games on those 35 games):
- results/2026-11-13-changes-table/outputs/changes_table.txt, section "=== Real time": each model's turn-mode kills
  ("classic") and real-time kills ("under it") on the same 35 games.
- results/2026-11-06-search-players/comparison.md, the table "Each model against the search without enemy plans at the
  delay nearest its own answer time": each model's mean seconds an answer in real time.

Output: Spearman's rank correlation (ties get their mean rank) and an exact two-sided permutation p over every order
of the second list (7! = 5,040 or 6! = 720 orders), for
  (1) turn-mode kills against real-time kills, the seven agents at their main setting (comparison.md states +0.27);
  (2) the same, the six LLMs (Jev left out);
  (3) seconds an answer against real-time kills, the six LLMs;
  (4) the same, the seven agents (comparison.md states +0.14).
The script stops if (1) or (4) differs from the value comparison.md states.
"""
import itertools
import re
import sys
from pathlib import Path

ROOT = Path(sys.argv[1])
AGENTS = ["Opus", "Sol", "Sonnet", "Haiku", "Luna", "GLM", "Jev"]
LLMS = AGENTS[:6]
NAMES = {"Claude Opus 5.5, medium": "Opus", "gpt-6.1-sol, medium": "Sol", "Claude Sonnet 5.5, medium": "Sonnet",
         "Claude Haiku 5.5, medium": "Haiku", "gpt-6-luna, medium": "Luna", "GLM 5 (open weights), none set": "GLM",
         "TypeSafe Jev 1.14, none": "Jev"}

# Kills: the real-time section of changes_table.txt
text = (ROOT / "results/2026-11-13-changes-table/outputs/changes_table.txt").read_text(encoding="utf-8")
section = text.split("=== Real time: compared with its classic games on the same games")[1].split("===")[0]
turn, rt = {}, {}
for line in section.splitlines():
    m = re.match(r"\s+(Opus|Sol|Sonnet|Haiku|Luna|GLM|Jev)\s+([0-9.]+)\s+([0-9.]+)\s", line)
    if m:
        turn[m.group(1)], rt[m.group(1)] = float(m.group(2)), float(m.group(3))
assert sorted(turn) == sorted(AGENTS), turn

# Seconds an answer: comparison.md, the table against the search without enemy plans
comp = (ROOT / "results/2026-11-06-search-players/comparison.md").read_text(encoding="utf-8")
block = comp.split("Each model against the search without enemy plans at the delay nearest its own answer time")[1]
sec = {}
for line in block.splitlines()[:20]:
    cells = [c.strip() for c in line.strip().strip("|").split("|")]
    if cells and cells[0] in NAMES:
        sec[NAMES[cells[0]]] = float(cells[1])
        assert abs(float(cells[3]) - rt[NAMES[cells[0]]]) < 1e-9, ("kills differ between the two files", cells)
assert sorted(sec) == sorted(AGENTS), sec


def ranks(xs):
    order = sorted(range(len(xs)), key=lambda i: xs[i])
    r, i = [0.0] * len(xs), 0
    while i < len(order):
        j = i
        while j + 1 < len(order) and xs[order[j + 1]] == xs[order[i]]:
            j += 1
        for k in range(i, j + 1):
            r[order[k]] = (i + j) / 2 + 1
        i = j + 1
    return r


def pearson(a, b):
    ma, mb = sum(a) / len(a), sum(b) / len(b)
    num = sum((x - ma) * (y - mb) for x, y in zip(a, b))
    return num / (sum((x - ma) ** 2 for x in a) * sum((y - mb) ** 2 for y in b)) ** 0.5


def spearman(a, b):
    return pearson(ranks(a), ranks(b))


def exact_p(a, b):
    obs = spearman(a, b)
    n = hits = 0
    for perm in itertools.permutations(b):
        n += 1
        hits += abs(spearman(a, list(perm))) >= abs(obs) - 1e-12
    return obs, hits / n, n


rows = [("(1) turn-mode kills against real-time kills, seven agents", AGENTS, turn, rt),
        ("(2) turn-mode kills against real-time kills, six LLMs (no Jev)", LLMS, turn, rt),
        ("(3) seconds an answer against real-time kills, six LLMs", LLMS, sec, rt),
        ("(4) seconds an answer against real-time kills, seven agents", AGENTS, sec, rt)]
out = []
res = {}
for name, who, x, y in rows:
    rho, p, n = exact_p([x[m] for m in who], [y[m] for m in who])
    res[name[:3]] = rho
    out.append(f"| {name} | {rho:+.2f} | {p:.3f} | {n:,} |")
assert f"{res['(1)']:+.2f}" == "+0.27", res
assert f"{res['(4)']:+.2f}" == "+0.14", res

def clear_at(n):
    """Smallest |rho| whose exact two-sided p is below 0.05, for n points without ties."""
    vals = sorted(abs(spearman(list(range(n)), list(perm))) for perm in itertools.permutations(range(n)))
    for t in sorted(set(round(v, 9) for v in vals)):
        if sum(v >= t - 1e-9 for v in vals) / len(vals) < 0.05:
            return t


lines = ["# Real-time order correlations (claims-table row S2.6; 7 Dec 2026; exploratory)", "",
         "Made by `tools/s2_order_corr.py` from saved files only. Spearman's rank correlation (ties share their mean "
         "rank) and an exact two-sided permutation p over every order of the second list. With so few points, only a "
         f"correlation of {clear_at(6):.2f} or more (six points) or {clear_at(7):.2f} or more (seven) would be clear "
         "at 5%.", "",
         "| Agent | Turn-mode kills (35 games) | Real-time kills (35 games) | Seconds an answer (real time) |",
         "|---|---|---|---|"]
lines += [f"| {m} | {turn[m]:.2f} | {rt[m]:.2f} | {sec[m]:.1f} |" for m in AGENTS]
lines += ["", "| Correlation | Spearman | Exact p | Orders |", "|---|---|---|---|"] + out
lines += ["", "Checks passed: (1) equals the +0.27 and (4) the +0.14 that `comparison.md` states; the real-time kills "
          "in the two input files agree.", ""]
text_out = "\n".join(lines)
outdir = Path(sys.argv[2]) if len(sys.argv) > 2 else Path(__file__).resolve().parent.parent / "outputs"
(outdir / "s2_order_corr.md").write_text(text_out, encoding="utf-8")
print(text_out)
