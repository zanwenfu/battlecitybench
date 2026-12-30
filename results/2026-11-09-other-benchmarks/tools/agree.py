"""Does the order of the six LLMs in the base game agree with their order on other public game leaderboards?

    nice -n 10 python3 results/2026-11-09-other-benchmarks/tools/agree.py     # from the repo root; no model, no key

Our side: kills a game in the 105 base games (results/paper/per_game.csv, table common105).
Their side: scores.csv beside this folder, copied from each leaderboard's own page on 9 Nov 2026 (README.md).

Everything here is exploratory. The rules below were chosen after the leaderboards had been read and after rough
correlations had been worked out by hand, so they were not fixed in advance:
  - a leaderboard counts if it lists at least five of the six models in their exact versions;
  - where a model has several rows (reasoning effort), the main row is the setting that the most of the six share
    (column `main`); the correlation is also given over every other choice of rows (lowest to highest);
  - the rank correlation is Spearman's, with its exact two-sided p over every ordering (as in
    results/2026-11-09-skill-and-change/tools/skill_vs_change.py), and a 95% range that resamples our 35 maps
    (10,000 draws, seed 0; their scores stay fixed).

Writes agreement.md beside scores.csv and paper/acl/tables/tab_other.tex.
"""
import collections
import csv
import itertools
import random
from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
HERE = Path(__file__).resolve().parents[1]
NAMES = {"Claude Opus 5.5": "Opus", "gpt-6.1-sol": "Sol", "Claude Sonnet 5.5": "Sonnet", "Claude Haiku 5.5": "Haiku",
         "gpt-6-luna": "Luna", "GLM 5 (open weights)": "GLM"}
SIX = ["Opus", "Sol", "Sonnet", "Haiku", "Luna", "GLM"]
# A row whose name the page itself does not settle: "gpt-6-luna-max" on LLM Chess is read as GPT-6 Luna at the max
# effort (ARC Prize and Epoch list a max effort for GPT-6 Luna), but the page does not say so. It is never the main row;
# the range over every choice of rows is given with it and without it.
UNSETTLED = {("llmchess", "elo", "Luna", "max")}
# What each leaderboard is, as its own page describes it (README.md has the addresses).
LABEL = {("gbench", "combined"): "GBENCH, combined",
         ("gbench", "agentic coding"): r"\quad agentic coding",
         ("gbench", "one-shot coding"): r"\quad one-shot coding",
         ("gbench", "social intelligence"): r"\quad model plays each move",
         ("runebench", "composite"): "RuneBench",
         ("llmchess", "elo"): "LLM Chess",
         ("dubesor", "mixed modes"): "AI Chess Leaderboard, both modes",
         ("dubesor", "reasoning"): r"\quad reasoning mode",
         ("dubesor", "continuation"): r"\quad continuation mode",
         ("dubesor", "puzzle rating"): r"\quad chess puzzles$^{\ddagger}$",
         ("kaggle", "all games"): "Kaggle Game Arena, all games",
         ("vending2", "average balance"): "Vending-Bench 2",
         ("epochchess", "accuracy"): r"Epoch chess puzzles$^{\ddagger}$",
         ("epochmystery", "accuracy"): r"Epoch mystery game puzzles$^{\ddagger}$"}

# --- our side ----------------------------------------------------------------------------------------------------------
by_map = collections.defaultdict(lambda: collections.defaultdict(list))
with open(ROOT / "results/paper/per_game.csv", newline="") as f:
    for r in csv.DictReader(f):
        if r["table"] == "common105" and r["player"] in NAMES:
            by_map[NAMES[r["player"]]][int(r["map"])].append(int(r["kills"]))
assert all(sum(len(v) for v in by_map[m].values()) == 105 and len(by_map[m]) == 35 for m in SIX)
MAPS = sorted(by_map["Opus"])
skill = {m: sum(sum(v) for v in by_map[m].values()) / 105 for m in SIX}

# --- their side --------------------------------------------------------------------------------------------------------
rows = collections.defaultdict(lambda: collections.defaultdict(list))  # (source, view) -> model -> [(setting, score, main)]
with open(HERE / "scores.csv", newline="") as f:
    for r in csv.DictReader(f):
        assert r["model"] in SIX, r
        rows[(r["source"], r["view"])][r["model"]].append((r["setting"], float(r["score"]), r["main"] == "1"))
assert set(rows) == set(LABEL), set(rows) ^ set(LABEL)


def rank(v):
    order = sorted(range(len(v)), key=lambda i: v[i])
    r = [0.0] * len(v)
    i = 0
    while i < len(order):
        j = i
        while j + 1 < len(order) and v[order[j + 1]] == v[order[i]]:
            j += 1
        for k in range(i, j + 1):
            r[order[k]] = (i + j) / 2
        i = j + 1
    return r


def spearman(x, y):
    rx, ry = rank(x), rank(y)
    mx, my = sum(rx) / len(rx), sum(ry) / len(ry)
    num = sum((a - mx) * (b - my) for a, b in zip(rx, ry))
    den = (sum((a - mx) ** 2 for a in rx) * sum((b - my) ** 2 for b in ry)) ** 0.5
    return num / den if den else float("nan")


def exact(x, y):
    """Spearman and its two-sided exact p over every ordering of y."""
    rho = spearman(x, y)
    perms = list(itertools.permutations(y))
    return rho, sum(abs(spearman(x, list(q))) >= abs(rho) - 1e-12 for q in perms) / len(perms)


# One set of map draws for every leaderboard (10,000 draws, seed 0).
rng = random.Random(0)
DRAWS = [[rng.choice(MAPS) for _ in MAPS] for _ in range(10_000)]
BOOT = [{m: sum(sum(by_map[m][k]) for k in d) for m in SIX} for d in DRAWS]

out = []
for key in LABEL:
    models = [m for m in SIX if m in rows[key]]
    assert len(models) >= 5, (key, models)
    main = {}
    for m in models:
        picked = [s for s in rows[key][m] if s[2]]
        assert len(picked) == 1, (key, m, rows[key][m])
        main[m] = picked[0][1]
    ours = [skill[m] for m in models]
    rho, p = exact(ours, [main[m] for m in models])
    draws = sorted(spearman([b[m] for m in models], [main[m] for m in models]) for b in BOOT)
    # every other choice of rows
    alts = [spearman(ours, [s[1] for s in combo]) for combo in itertools.product(*(rows[key][m] for m in models))]
    settled = [[s for s in rows[key][m] if key + (m, s[0]) not in UNSETTLED] for m in models]
    alts2 = [spearman(ours, [s[1] for s in combo]) for combo in itertools.product(*settled)]
    # the three groups of the base game: {Opus, Sol} first, GLM last, in every choice of rows
    top = min(s[1] for m in ("Opus", "Sol") if m in models for s in rows[key][m])
    mid = [s[1] for m in ("Sonnet", "Haiku", "Luna") if m in models for s in rows[key][m]]
    low = [s[1] for s in rows[key].get("GLM", [])]
    groups = top > max(mid) and (not low or min(mid) > max(low))
    setting = sorted({s[0] for m in models for s in rows[key][m] if s[2]} - {""})
    assert len(set(main.values())) == len(main), (key, main)  # no ties, so each model has one place
    out.append(dict(key=key, n=len(models), missing=[m for m in SIX if m not in models], rho=rho, p=p,
                    place={m: 1 + sum(main[o] > main[m] for o in models) for m in models},
                    lo=draws[250], hi=draws[9749], alt=(min(alts), max(alts), len(alts)), groups=groups,
                    alt2=(min(alts2), max(alts2), len(alts2)),
                    setting=", ".join(setting), order=sorted(models, key=lambda m: -main[m])))

sign = lambda v: f"{v:+.2f}"  # noqa: E731
L = ["# The six LLMs on other public game leaderboards against the base game", "",
     "Base game, kills a game: " + ", ".join(f"{m} {skill[m]:.2f}" for m in sorted(SIX, key=lambda m: -skill[m])) + ".", "",
     "| Leaderboard, view | Models | Main rows | rho | exact p | 95% range (our maps) | rho, every choice of rows | "
     "Top two and GLM keep their places | Their order |", "|---|---|---|---|---|---|---|---|---|"]
for o in out:
    alt = f"{sign(o['alt'][0])} to {sign(o['alt'][1])} ({o['alt'][2]})" if o["alt"][2] > 1 else "one row a model"
    if o["alt2"][2] != o["alt"][2]:
        alt += f"; without the row whose name the page does not settle, {sign(o['alt2'][0])} to {sign(o['alt2'][1])} ({o['alt2'][2]})"
    L.append(f"| {o['key'][0]}, {o['key'][1]} | {o['n']}" + (f" (no {', '.join(o['missing'])})" if o["missing"] else "")
             + f" | {o['setting'] or 'as listed'} | {sign(o['rho'])} | {o['p']:.3f} | {sign(o['lo'])} to {sign(o['hi'])} | {alt} | "
             + ("yes" if o["groups"] else "no") + f" | {' > '.join(o['order'])} |")
(HERE / "agreement.md").write_text("\n".join(L) + "\n")
print("\n".join(L))

# --- the paper's table -------------------------------------------------------------------------------------------------
# Each row: the place of each model among the listed ones of the six, then rho and p. The 95% range is the same in
# every row with the same models, so it goes in the caption (checked here, not typed in).
tex = lambda v: f"${v:+.2f}$".replace("-", "{-}")  # noqa: E731
assert sorted(SIX, key=lambda m: -skill[m]) == SIX  # the columns are in base-game order
T = [r"% Written by results/2026-11-09-other-benchmarks/tools/agree.py; do not edit by hand.",
     r"\begin{table*}[t]", r"\centering", r"\small", r"\setlength{\tabcolsep}{5pt}",
     r"\begin{tabular}{@{}lccccccrr@{}}", r"\toprule",
     r" & \multicolumn{6}{c}{Place among the listed LLMs} & & \\", r"\cmidrule(lr){2-7}",
     "Leaderboard & " + " & ".join(SIX) + r" & $\rho$ & $p$ \\", r"\midrule",
     r"\bench{}, base game & " + " & ".join(str(i + 1) for i in range(6)) + r" & & \\", r"\midrule"]
for o in out:
    places = " & ".join(str(o["place"][m]) if m in o["place"] else "--" for m in SIX)
    T.append(f"{LABEL[o['key']]} & {places} & {tex(o['rho'])} & {o['p']:.3f} \\\\")
ranges = collections.defaultdict(set)
for o in out:
    ranges[tuple(o["missing"])].add((round(o["lo"], 2), round(o["hi"], 2)))
assert set(ranges) == {(), ("GLM",), ("Luna",)} and all(len(v) == 1 for v in ranges.values()), ranges
span = {k: " to ".join(tex(x) for x in next(iter(v))) for k, v in ranges.items()}
assert [o["key"][0] for o in out if o["missing"] == ["Luna"]] == ["vending2"]
T += [r"\bottomrule", r"\end{tabular}",
      r"\caption{The place of each LLM on public game leaderboards that list at least five of the six in the same "
      r"versions, as read on 9 November 2026, with the base game in the first row. $\rho$: rank correlation between "
      r"kills a game in the base game and the leaderboard's score over the listed LLMs, with its exact two-sided $p$. "
      r"--: not listed. Indented rows are further views of the leaderboard above them and are not independent of it. "
      r"$^{\ddagger}$Single positions to solve; the model plays no game. Where a leaderboard lists a model at several "
      r"reasoning efforts, the row uses the effort that the most of the six share. Resampling our maps gives a 95\% "
      rf"CI for $\rho$ of {span[()]} in every row with six LLMs, {span[('GLM',)]} in every row without GLM, and "
      rf"{span[('Luna',)]} for Vending-Bench 2. Exploratory.}}",
      r"\label{tab:app-other}", r"\end{table*}"]
(ROOT / "paper/acl/tables/tab_other.tex").write_text("\n".join(T) + "\n")
