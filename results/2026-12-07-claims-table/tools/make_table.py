"""Write claims_table.csv and claims_table.md from rows.py. Usage, from the folder: python3 -I tools/make_table.py ."""
import csv
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from rows import ROWS  # noqa: E402

out = sys.argv[1]
FIELDS = ["id", "part", "claim", "test", "label", "effect", "p", "holm_own", "holm42", "source", "draft", "place",
          "flag", "note"]
HEAD = ["id", "part", "claim", "test", "label", "effect_and_95pct_interval", "p", "holm_within_own_family",
        "holm_within_42_tests", "source_folder", "draft_block", "place", "flag", "note"]

ids = [r["id"] for r in ROWS]
assert len(ids) == len(set(ids)), "duplicate ids"
for r in ROWS:
    for f in FIELDS:
        assert isinstance(r[f], str), (r["id"], f)

with open(os.path.join(out, "claims_table.csv"), "w", newline="", encoding="utf-8") as fh:
    w = csv.writer(fh)
    w.writerow(HEAD)
    for r in ROWS:
        w.writerow([r[f] for f in FIELDS])


def cell(x):
    return (x or "").replace("|", "/").replace("\n", " ")


def flag_kind(r):
    f = r["flag"]
    kinds = []
    for k in ["VERDICT LACKS TEST", "MISSING", "CHECK", "LABEL IN TEXT"]:
        if k in f:
            kinds.append(k)
    return kinds


parts = []
for r in ROWS:
    if r["part"].split(" (")[0] not in parts:
        parts.append(r["part"].split(" (")[0])

n_main = sum(1 for r in ROWS if r["place"].startswith("main"))
lack = [r for r in ROWS if "VERDICT LACKS TEST" in r["flag"]]
miss = [r for r in ROWS if "MISSING" in r["flag"]]
check = [r for r in ROWS if "CHECK" in r["flag"]]
label = [r for r in ROWS if "LABEL IN TEXT" in r["flag"]]

L = []
L.append("# Claims table (Mon 7 Dec 2026)")
L.append("")
L.append("**What this is.** One row for each claim of the paper plan (`docs/paper_plan.md`, section 3: S1-S5, T1, T2) "
         "and for every number the main text would state, with its test, label, effect, 95% interval, p value, Holm "
         "correction and source. It is part of addition A1 of the plan. The same rows are in `claims_table.csv`.")
L.append("")
L.append("**The question** (approved 7 Dec evening): When can a game score show an LLM agent's skill, teamwork or use "
         "of a teammate's messages, and how many games does each comparison need? It is studied in Battle City.")
L.append("")
L.append("**How it was made.** Every number was copied from a results folder's README or output file, checked against "
         "its block in `paper/draft.md` Part VI and the submitted text (`paper/bench2evidence/main.tex`). Two things "
         "were computed here. Holm's correction over the 42 planned tests was recomputed from the 42 p values listed in "
         "`results/2026-11-16-review2-checks/outputs/review2_checks.txt` (`tools/holm_check.py`); it gives the same "
         "values (to 0.02) and the same 13 tests below 0.05. The real-time order correlations of row S2.6 come from "
         "`tools/s2_order_corr.py`. The rows are built by `tools/rows.py` and `tools/make_table.py`. No model was "
         "called and nothing was spent.")
L.append("")
L.append("**Labels.** *Planned*: the measure and its direction were committed to git before the data were read. *Held "
         "out*: chosen on some data and predicted for data not yet read. *Replicated*: predicted for games played "
         "later. *Exploratory*: chosen after the data were seen. *Descriptive*: a count or estimate with no test fixed "
         "in advance. By the plan's rule, a main-text verdict rests only on planned, held-out or replicated tests.")
L.append("")
L.append("**Columns.** Effect: the difference with its 95% interval (35 maps resampled, 10,000 draws), in kills a game "
         "or in percentage points (*points*). p: two-sided, usually an exact sign-flip test by map. Holm (own): the "
         "correction inside the family the folder declared (named in the cell). Holm (42): the correction across the "
         "42 planned and held-out tests of the submitted paper; empty when the test was not one of the 42. Place: main "
         "text or appendix, following the plan's section 5. Empty cells mean the source gives no such number. In the source cell, folder names after the first drop the 'results/2026-' prefix.")
L.append("")
L.append("**Flags.** *VERDICT LACKS TEST*: a main-text verdict without a planned, held-out or replicated test behind "
         "it. *LABEL IN TEXT*: an exploratory or descriptive number the main text may state only with its label. "
         "*MISSING*: a number the plan needs that no results folder holds. *CHECK*: two sources disagree, or a "
         "planned wording does not match the data.")
L.append("")
L.append("## Summary")
L.append("")
L.append("- **Rows:** %d (%d marked for the main text)." % (len(ROWS), n_main))
L.append("- **Verdicts that lack a planned, held-out or replicated test (%d rows):** %s." % (
    len(lack), ", ".join(r["id"] for r in lack)))
L.append("- **Numbers that are missing (%d row%s):** %s." % (len(miss), "" if len(miss) == 1 else "s",
                                                             ", ".join(r["id"] for r in miss)))
L.append("- **Disagreements and wording to fix (%d rows):** %s." % (len(check), ", ".join(r["id"] for r in check)))
L.append("- **Numbers that must carry their label in the text (%d rows):** %s." % (
    len(label), ", ".join(r["id"] for r in label)))
L.append("")
L.append("The flagged rows, in a few plain words each:")
L.append("")
for r in lack + [x for x in miss if x not in lack] + [x for x in check if x not in lack and x not in miss]:
    L.append("- **%s** (%s). %s" % (r["id"], r["part"], r["flag"]))
L.append("")

for part in parts:
    L.append("## " + part)
    L.append("")
    L.append("| ID | Claim | Test | Label | Effect (95% interval) | p | Holm (own) | Holm (42) | Source; draft block "
             "| Place | Flag | Note |")
    L.append("|---|---|---|---|---|---|---|---|---|---|---|---|")
    for r in ROWS:
        if r["part"].split(" (")[0] != part:
            continue
        L.append("| " + " | ".join(cell(x) for x in [
            "**%s**" % r["id"], r["claim"], r["test"], r["label"], r["effect"], r["p"], r["holm_own"], r["holm42"],
            r["source"] + ("; " + r["draft"] if r["draft"] else ""), r["place"], r["flag"], r["note"]]) + " |")
    L.append("")

L.append("## What this table does not do")
L.append("")
L.append("- It computes no new statistics beyond the two named above. The hints-off tier verdict (S1.17), the "
         "real-time comparison at each model's own delays and the lost-bases test (S5.6) are computed by a separate "
         "re-analysis in this folder (`reanalyses.md`); this table does not yet quote them. The other files here "
         "(`reanalyses.md`, `t1_t2_and_nulls.md`) come from other parts of the same work.")
L.append("- It does not check the prior-work table, the release, or the outside rows of T2 (A5, A6); none is built.")
L.append("- The plan's success test for A1 is that a fresh reader checks every number here against its folder and "
         "its draft block. A fresh reader did this on 7 Dec (finished 8:50 pm ET): about 120 of the 128 rows, number "
         "by number. The rows it found wrong (M.1, S2.6, S3.5, S4.4, S5.1, S5.9, S5.20) are fixed, and T2.6 with them; "
         "see the folder README, 'Fresh-reader check'.")
L.append("")

with open(os.path.join(out, "claims_table.md"), "w", encoding="utf-8") as fh:
    fh.write("\n".join(L))
print("rows", len(ROWS), "main", n_main, "lack", len(lack), "missing", len(miss), "check", len(check), "label",
      len(label))
