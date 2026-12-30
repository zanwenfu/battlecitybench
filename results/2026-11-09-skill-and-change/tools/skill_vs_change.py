"""Does skill in the classic game predict how a model does when the game changes? (free: no model, no key; exploratory)

    nice -n 10 python3 results/2026-11-09-skill-and-change/tools/skill_vs_change.py      # from the repo root

The user's question (4 Nov for solo against head-to-head play; 9 Nov for every change): "is there a positive correlation
between if a model can play the baseline game well, do they also adapt to the new rules well". Asked after the data, so
exploratory. Classic skill = each model's kills a game in Table 1 (105 games). For each change, across the models that
played it:
  (a) score under the change against classic skill: rank correlation, exact p over every ordering (5,040 for 7 models);
  (b) share of its own classic score a model keeps under the change (its classic games on the same maps and variation),
      and whether that share follows skill;
  (c) the change's own behaviour measure (how much play moved, against its own classic games), and whether it follows
      skill.
Sources: limited bullets, the 245 paired games (84 + 138 + 23); standing still, the count-only version's 84 paired games;
hints off and real time, results/paper/per_game.csv; the duel, Table V1c's ratings and opponent_behaviour.py's firing
shift; the free-for-all, its 35 games; the power-up race, Table V4 (3 models: too few for a correlation).
Writes results/2026-11-09-skill-and-change/skill-vs-change.md.
"""
import collections
import contextlib
import csv
import glob
import io
import itertools
import json
import runpy
import tarfile
from pathlib import Path

HERE = Path(__file__).resolve().parents[1]
ROOT = HERE.parents[1]
R = ROOT / "results"
FULL = {"Opus": "Claude Opus 5.5", "Sol": "gpt-6.1-sol", "Sonnet": "Claude Sonnet 5.5", "Haiku": "Claude Haiku 5.5",
        "Luna": "gpt-6-luna", "GLM": "GLM 5 (open weights)", "Jev": "TypeSafe Jev 1.14"}
SHORT = {"opus": "Opus", "sol": "Sol", "sonnet": "Sonnet", "haiku": "Haiku", "luna": "Luna", "glm5": "GLM", "jev": "Jev"}
MODELS = list(FULL)

# --- classic skill and the per-game file ------------------------------------------------------------------------------
pg = collections.defaultdict(dict)  # table -> (model, map, variation) -> kills
with open(R / "paper/per_game.csv", newline="") as f:
    for r in csv.DictReader(f):
        for m, full in FULL.items():
            if r["player"] == full:
                pg[r["table"]][(m, int(r["map"]), int(r["variation"]))] = int(r["kills"])
skill = {m: sum(v for k, v in pg["common105"].items() if k[0] == m) / 105 for m in MODELS}
assert all(sum(k[0] == m for k in pg["common105"]) == 105 for m in MODELS)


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
    p = sum(abs(spearman(x, list(q))) >= abs(rho) - 1e-12 for q in perms) / len(perms)
    return rho, p


rows = {}  # change -> {model: (score, kept share or None, behaviour or None)}

# --- limited bullets: 245 paired games, 35 maps a model -----------------------------------------------------------------
bul = collections.defaultdict(lambda: collections.Counter())
for path in (R / "2026-11-08-limited-bullets/paid-games.csv", R / "2026-11-08-final-runs/final-b-games.csv",
             R / "2026-11-09-full-package/opus-bullets-games.csv"):
    for r in csv.DictReader(open(path)):
        c = bul[r["model"]]
        c["n"] += 1
        for k in ("rule_kills", "normal_kills", "rule_asked_fire", "rule_answers", "normal_asked_fire", "normal_answers"):
            c[k] += float(r[k])
assert all(bul[m]["n"] == 35 for m in MODELS), {m: bul[m]["n"] for m in MODELS}
rows["Limited bullets (35 maps)"] = {m: (bul[m]["rule_kills"] / 35, bul[m]["rule_kills"] / bul[m]["normal_kills"],
                                         100 * (bul[m]["normal_asked_fire"] / bul[m]["normal_answers"] - bul[m]["rule_asked_fire"] / bul[m]["rule_answers"]))
                                     for m in MODELS}

# --- standing still costs a life: the count-only version, 12 core maps --------------------------------------------------
st = collections.defaultdict(lambda: collections.Counter())
for r in csv.DictReader(open(R / "2026-11-08-new-rules-2/still2-games.csv")):
    c = st[r["model"]]
    c["n"] += 1
    for k in ("rule_kills", "normal_kills", "rule_stays", "rule_answers", "normal_stays", "normal_answers"):
        c[k] += float(r[k])
assert all(st[m]["n"] == 12 for m in MODELS)
rows["Standing still costs a life (12 maps)"] = {m: (st[m]["rule_kills"] / 12, st[m]["rule_kills"] / st[m]["normal_kills"],
                                                     100 * (st[m]["normal_stays"] / st[m]["normal_answers"] - st[m]["rule_stays"] / st[m]["rule_answers"]))
                                                 for m in MODELS}

# --- hints off and real time: per_game.csv, paired with the same model's Table 1 game ----------------------------------
for name, table in (("Hints off (105 games; GLM 36)", "nohints"), ("Real time (35 maps)", "realtime35")):
    out = {}
    for m in MODELS:
        keys = [k for k in pg[table] if k[0] == m and k in pg["common105"]]
        out[m] = (sum(pg[table][k] for k in keys) / len(keys), sum(pg[table][k] for k in keys) / sum(pg["common105"][k] for k in keys), None)
    rows[name] = out
# Real time's behaviour measure: the rise in answers asking to fire (realtime_behaviour.py's definition, games with no
# answer left out), real time minus turn mode, mean over maps.
with contextlib.redirect_stdout(io.StringIO()):
    rt = runpy.run_path(str(R / "2026-11-09-blind-review-2/tools/realtime_behaviour.py"))
for m in MODELS:
    d = [rt["games"][(m, "real time", s)]["fire"] - rt["games"][(m, "turn", s)]["fire"] for s in range(1, 36)
         if rt["games"][(m, "real time", s)]["fire"] is not None]
    sc, kept, _ = rows["Real time (35 maps)"][m]
    rows["Real time (35 maps)"][m] = (sc, kept, 100 * sum(d) / len(d))

# --- the duel: Table V1c ratings; firing shift against the solo game's first answers ----------------------------------
V1C = {"Sol": 2.49, "Opus": 1.51, "Luna": 0.30, "Sonnet": -0.08, "Haiku": -0.22, "GLM": -1.51, "Jev": -2.49}  # versus_tables.md
with contextlib.redirect_stdout(io.StringIO()):
    ob = runpy.run_path(str(R / "2026-11-09-blind-review-2/tools/opponent_behaviour.py"))
fire = ob["MEASURES"][0][1]
rows["Eagle duel (1,470 games; score = rating)"] = {m: (V1C[m], None, 100 * ob["compare"]("duel", k, fire)[2])
                                                    for k, m in SHORT.items()}

# --- the free-for-all: kills a game over its 35 games ---------------------------------------------------------------------
ffa = collections.defaultdict(list)
texts = [Path(p).read_text() for p in sorted(glob.glob(str(R / "2026-11-06-new-rules/logs-paid-sample/*.jsonl")))]
with tarfile.open(R / "2026-11-09-full-package/logs/full-results.tar.xz") as tar:
    texts += [tar.extractfile(x).read().decode() for x in tar.getmembers() if x.name.endswith(".jsonl") and "-ffa_" in x.name]
for text in texts:
    rws = [json.loads(x) for x in text.splitlines() if x.strip()]
    c = rws[0]
    if c.get("arena_game") != "free-for-all" or c.get("decision_ticks") != 30:
        continue
    end = [r for r in rws if r["type"] == "summary"][-1]
    for i, s in enumerate(end["seats"]):
        ffa[SHORT[c["names"][i]]].append(sum(s["kills"].values()) if isinstance(s["kills"], dict) else s["kills"])
assert all(len(ffa[m]) == 35 for m in MODELS)
rows["Free-for-all (35 games; score = kills)"] = {m: (sum(ffa[m]) / 35, None, None) for m in MODELS}

# --- the table -------------------------------------------------------------------------------------------------------------
BEH = {"Limited bullets (35 maps)": "cut in answers asking to fire, points",
       "Standing still costs a life (12 maps)": "cut in answers staying put, points",
       "Real time (35 maps)": "rise in answers asking to fire, points",
       "Eagle duel (1,470 games; score = rating)": "rise in answers asking to fire, points (first answers)"}
L = ["# Does skill in the classic game predict how a model does when the game changes? (written by tools/skill_vs_change.py; exploratory)", "",
     "Classic skill = kills a game in Table 1 (105 games): " + ", ".join(f"{m} {skill[m]:.2f}" for m in sorted(MODELS, key=lambda m: -skill[m])) + ". "
     "Rank correlations across the seven models, two-sided exact p over all 5,040 orderings; with seven models only a "
     "correlation of about 0.79 or more reaches p 0.05, so each row alone is weak; asked after the data.", "",
     "| Change | (a) Score under it, rank correlation with classic skill | (b) Share of classic score kept: range; correlation with skill | (c) How much play moved: range; correlation with skill |",
     "|---|---|---|---|"]
detail = []
for name, d in rows.items():
    x = [skill[m] for m in MODELS]
    a = exact(x, [d[m][0] for m in MODELS])
    cell_a = f"{a[0]:+.2f} (p {a[1]:.3f})"
    if d[MODELS[0]][1] is not None:
        b = exact(x, [d[m][1] for m in MODELS])
        lo, hi = min(d[m][1] for m in MODELS), max(d[m][1] for m in MODELS)
        cell_b = f"{100 * lo:.0f}-{100 * hi:.0f}%; {b[0]:+.2f} (p {b[1]:.3f})"
    else:
        cell_b = "-"
    if d[MODELS[0]][2] is not None:
        c = exact(x, [d[m][2] for m in MODELS])
        lo, hi = min(d[m][2] for m in MODELS), max(d[m][2] for m in MODELS)
        cell_c = f"{BEH[name]}: {lo:+.1f} to {hi:+.1f}; {c[0]:+.2f} (p {c[1]:.3f})"
    else:
        cell_c = "-"
    L.append(f"| {name} | {cell_a} | {cell_b} | {cell_c} |")
    detail += [f"**{name}.** " + "; ".join(
        f"{m} {d[m][0]:.2f}" + (f", kept {100 * d[m][1]:.0f}%" if d[m][1] is not None else "")
        + (f", play {d[m][2]:+.1f}" if d[m][2] is not None else "") for m in sorted(MODELS, key=lambda m: -skill[m])) + "."]
L += ["| Power-up race (96 games, 3 models) | Luna 13.6, Haiku 13.4, Jev 6.8 points a game: the classic order (Haiku 10.43, Luna 10.24, Jev 4.67) apart from the two near-tied | - | power-ups named in 87-95% of plans against 8% alone; all three fire less |",
      "| One against two (Sol alone) | one strong model only: no correlation possible | - | - |", "",
      "## Each model (ordered by classic skill)", ""] + detail + [""]
(HERE / "skill-vs-change.md").write_text("\n".join(L) + "\n")
print("\n".join(L))
