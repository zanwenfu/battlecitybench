# The seven fixes owed before the paper quotes its numbers (Mon 14 Dec 2026, from about 10:25 pm ET)

**Question.** `docs/paper_plan.md` section 3 lists seven fixes ("Fixes owed before the paper quotes these numbers"),
found while the claims were mapped to their folders on 7 Dec. Which are already done, and can the rest be done now,
for free, from saved files?

**How.** Each fix was looked up in the claims table of 7 Dec (`results/2026-12-07-claims-table/`), the running draft
(`paper/draft.md` Part VI) and `docs/results_catalog.md`. The two that needed a count were done with one script,
`tools/owed_fixes.py` (saved files only; no model, no network; about 4 s on the laptop at low priority). Its output is
`outputs/owed_fixes.md` and `outputs/owed_fixes.json`. Nothing was spent.

## Each fix

| Fix | What the plan asked | State | Where |
|---|---|---|---|
| 1. Ties | State each tie by its own interval; no equivalence margin for ties whose data were seen | **Already done** in the claims table: rows S4.2 (-10.5 to +10.5, the origin folder's interval), S4.8 (-11.4 to +10.5), S4.9 (-9.5 to +12.4), S4.10 (-11.4 to +9.5). Applies when the paper is written. The "new tests fix their margins first" part now concerns only A10, whose soft split had its reading fixed in its plan (a gain of +12.4 points ruled out); A4 and A7 were dropped | `results/2026-12-07-claims-table/claims_table.md` |
| 2. Labels | The 14.3-point gap, the 61%, the resampled order, the delay-only control and the equal-computation result carry their labels | **Already done** in the claims table: 20 rows marked "must carry their label in the text". Applies when the paper is written | same file, Summary |
| 3. Real-time order numbers | Put +0.70 and +0.54 in a folder with a script | **Already done** on 7 Dec: +0.70 (six LLMs, exact p 0.13) and +0.54 (seconds an answer, p 0.30), both exploratory, neither clear | `results/2026-12-07-claims-table/outputs/s2_order_corr.md` |
| 4. Free-for-all | The planned pair test covers only the first 12 games: run it on all 35, or keep 7 of 21 as exploratory | **Done here** (below) | `outputs/owed_fixes.md`, fix 4 |
| 5. Sonnet without hints | Quote -3.03 (105 games), not the catalog's -3.17 (36 games) | **Done here:** the catalog row of `2026-11-08-q1q2` now says that -3.17 is Sonnet's first 36 games and that -3.03 (-4.14 to -1.95) on all 105 is the number to quote; it also notes that GLM's -6.67 is on 36 games. The claims table already had -3.03 | `docs/results_catalog.md` |
| 6. Counts across folders | Say where the 1,470 duels, the free-for-all games and Opus's 30-bullet games come from | **Done here** (below) | `outputs/owed_fixes.md`, fix 6 |
| 7. Overclaims | Remove "the same as", real time as a claim about the order of models, "the rules-text search ties Opus", "+9.1" for focus fire; never call Jev an LLM | **Already done** as checks in the claims table (rows S1.18, S2.6, S4.15). A search of the accepted workshop paper's source (`paper/wmac/*.tex`) finds none of these phrases. It still has two sentences the claims table flags: "They still win 11.4 points more ..." (row S4.7: the interval, -23.8 to +1.0, includes zero) and "the agents fall into tiers" (A1 finding 1: the solo score does not split into clean tiers). Changing the workshop paper is the author's decision; nothing was edited | `paper/wmac/main.tex` lines 287 and 323 |

## Fix 4: the free-for-all pair test on games played after it was fixed

The pair test (exact sign-flip by game on the kills difference, Holm's correction over the 21 pairs) was fixed and run
on the first 12 games on 8 Nov at 5:28 pm ET (`results/2026-11-08-review-followups/rule2_holm.md`). The other 23 games,
on the 23 maps not yet played, were played on 9 Nov as part of the package run between 2:38 and 4:59 am ET (its
commit message). So the 23 later games test the same
rule on games that did not exist when the test was fixed. No prediction of which pairs would be clear was written.

| Games | Pairs clear after Holm | Which | Rank correlation with solo kills (exact p) |
|---|---|---|---|
| First 12 (the 8 Nov test) | 4 of 21 | Sol > Haiku; Sol, Opus, Sonnet > Jev | +0.857 (0.024) |
| 23 later games alone | 4 of 21 | Sol > GLM; Opus > GLM; Sol, Opus > Jev | +0.955 (0.003) |
| All 35 | 7 of 21 | Sol > Haiku; Sol, Opus > GLM; Sol, Opus, Sonnet, Luna > Jev | +0.929 (0.007) |

- **The rank correlation repeats on fresh games.** The planned secondary measure (does the free-for-all order follow
  the solo order?) was +0.86 on the first 12 games and is +0.96 on the 23 later games. So row S3.11 ("the kills order
  follows the solo order") can be labelled replicated for the correlation.
- **The clear pairs do not repeat one for one.** Only Sol > Jev and Opus > Jev are clear in both sets. Every clear pair
  in either set has the agent with more solo kills ahead, and none of the 21 pairs is clear in the wrong direction.
- **The 35-game count stays exploratory,** as the plan says (7 of 21). The exact test gives the same 7 pairs as the
  200,000-draw test of 9 Nov.
- The script checks itself against the earlier files: it reproduces 4 of 21, Sol > Haiku p 0.0024 and rho +0.857, p
  0.0238 on the first 12 games, and 7 of 21 on all 35.

## Fix 6: counts across folders

- **One-on-one games: 1,470 games, 1,413 decided.** By the folder whose log archive holds each game:
  `2026-11-03-versus` 54 (53 decided), `2026-11-04-duel-35-maps` 638 (615), `2026-11-04-duel-cut8` 8 (6),
  `2026-11-09-full-package` 770 (739). Every game's log was found. This confirms the plan's 54 and 8. The first three
  folders together give the 674 decided games on which the claim was first stated; the 739 are the later games.
  Six of the 54 have their run records in both `2026-11-03-versus` and `2026-11-04-duel-35-maps`.
- **Free-for-all: 35 games:** 12 in `2026-11-06-new-rules` (maps 1, 10, 12, 13, 15, 17, 20, 25, 28, 29, 30, 34), 23 in
  `2026-11-09-full-package` (the other 23 maps).
- **Opus's limited-bullets games: 35 maps:** 12 in `2026-11-08-q1q2` (the same 12 maps) and 23 in
  `2026-11-09-full-package`.

## Limits

- The 23 later free-for-all games are fresh maps for this test, but the same seven agents and the same rules. They
  test whether the order repeats, not whether it holds for other agents.
- Fixes 1, 2 and 7 are rules for the writing. They are recorded, not applied, because the paper is not being written
  yet.

**Draft block:** `paper/draft.md` VI.120. **Catalog:** `docs/results_catalog.md`, Statistics and game counts.
