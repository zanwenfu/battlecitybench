# A fairer scripted positive control for team wins: the plan (written Mon 14 Dec 2026, about 11:15 pm ET)

Free: scripted players only, no model, no paid service, on the laptop (`nice -n 10`, one game at a time). The author's
yes to the five free fixes of the blind review (about 10:52 pm ET), of which this is fix 4. **This plan is committed
before any practice or counted game on the variations named below.** Changes after the commit go into dated amendments
at the end; the text above them is not edited.

## 1. Why a second control

A10 (`results/2026-12-13-team-positive-control`) showed that team wins catch a split built so that coordination should
pay (+10.2 points at 420 games an arm). Both blind reviewers (`research_notes/blind_review_2026-12-14.md`) named three
weaknesses: its teams win rarely (4.5% doubled, 14.8% matched, against 51.4% for the heeding team), its split was the
best of five practice splits, and its reference team is weakened by design (in a doubled pairing half the enemies are
nobody's job, so "a team that ignores half the enemies loses" explains the gain). They asked for a control where
coordination should pay, both teams win about half their games, and the reference team is not weakened.

## 2. The teams (`tools/fc_teams.py`)

Every player is November's heeding script (it takes every clear shot, follows DANGER and RIGHT NOW, drives to the
quickest firing spot, and holds fire when its teammate is first in its line). The enemy sets are A10's (set A: the
enemies lettered A, C, E, ...; set B: B, D, F, ...). Each candidate gives each tank a **priority** for one set, and
never a blind spot: no tank ever holds fire for an enemy, and each turns to the other set when its own set gives it
nothing to do.

| Code | The priority (P1's set first in the code, e.g. pr-AB) |
|---|---|
| `heed` | none: November's heeding team, unchanged (the intact team) |
| `pr` | where it drives: when a firing spot is listed for an enemy of its own set, the other set's firing spots are removed from its reader |
| `pf` | the same, but whenever any enemy of its own set is on the field |
| `pfs` | `pf`, and while its own set is on the field it also does not see the other set's clear shots (it still fires at them by DANGER, RIGHT NOW, a bullet in flight, and once its own set is gone) |

Pairings, as in A10: **matched** AB and BA (the tanks prefer different sets) and **doubled** AA and BB (both prefer the
same set). Every tank runs the same code in both, covers set A half the time and set B half the time, and computes
nothing extra; only how the two priorities fit together differs. **Built-in gain** = (W_XY + W_YX - W_XX - W_YY) / 2
per game. In a doubled pairing no enemy is nobody's job: each tank still shoots any enemy in its line (`pr`, `pf`) and
turns to the other set when its own set is gone.

**What is known before this plan (exploratory; reported, not used for any choice):** a code check on variation 6 (never
used for a test here; 35 games a team, AB and AA only) won heed 18, pr-AB 19, pr-AA 18, pf-AB 19, pf-AA 19, pfs-AB 12,
pfs-AA 13 of 35, every game replayed exactly, and heed equal to A10's identity-gate games on all 35. The priority
changes a tank's reader on 8-9% of answers (pr), 23% (pf) and 28-32% (pfs). So these teams win about half their games,
and the gain may be small. That is the risk this plan tests.

## 3. Variations

Practice: variations 40, 41, 42 (105 games a team). Counted: 43 to 48 (210 games a team). A10's check
(`results/2026-12-13-team-positive-control/tools/variation_check.py`, run Mon 14 Dec about 11:07 pm ET) found no game
on 40-48 anywhere in the repository, the archives or the laptop's runs. Practice never uses 43-48, and the check is run
again for 43-48 just before the counted games.

## 4. Practice and the choice (fixed now, before any practice game)

Practice plays heed and all four pairings of pr, pf and pfs on maps 1-35 x variations 40-42: 13 teams, 1,365 games.
Each candidate's practice gain gets the exact two-sided sign-flip p by map. **A candidate is eligible only if all three
hold in practice:**
1. **Near half:** its matched and its doubled pairings each win between 30% and 70% of their games.
2. **Reference not weakened:** its doubled pairings win no fewer than the heeding team's wins minus 10 points.
3. **A gain to find:** its built-in gain is above 0 with exact p below 0.05.

Among eligible candidates, the one with the largest practice gain goes to the counted run. **If no candidate is
eligible, no counted game is played**: the practice numbers are reported (exploratory) and the author decides what next.
The choice is the best of at most three, so a practice gain likely overstates the true one; the counted run on fresh
variations is what is quoted.

## 5. The counted test (only if a candidate is eligible)

- **Games:** the chosen candidate's four pairings and the heeding team on maps 1-35 x variations 43-48: 5 x 210 =
  1,050 games, one at a time.
- **F1 (the test):** the built-in gain, matched minus doubled, 420 games against 420, the exact two-sided sign-flip
  test by map. **Prediction: above 0.** Found if p is below 0.05 and the estimate is above 0.
- **Interval:** the 95% interval from inverting the same exact test (`results/2026-12-14-review-fixes`, VI.121), with
  A3b's map-resampling interval beside it.
- **Beside it (two-sided, unadjusted, labelled secondary):** F2, matched minus heed (does the priority split beat the
  intact team?); F3, doubled minus heed (is the reference weakened?), read as "not weakened" if its interval lies
  within -10 to +10 points.
- **How often one realistic run of 105 paired games would find F1:** the resampling of fix 3 (each game's pairing by
  fresh fair coins), labelled a resampling estimate.
- **Readings, fixed now:** (a) F1 found: "With a reference team that wins about half its games and hunts every enemy,
  team wins catch the gain of a priority split: X points at 420 games an arm." (b) Not found, and the interval's upper
  end below +12.4 points (A10's margin): "Among teams that win about half their games, a priority split's gain is
  small: at most U points." (c) Otherwise inconclusive.

## 6. Checks

- Every game's replay check (`verify_log`) must be empty; any problem stops the run before the report.
- Before the counted run: heed on variation 6, maps 1-35, must equal A10's identity-gate rows (done once in the code
  check: 35 of 35).
- Batches: practice one candidate at a time; counted in three batches of two variations; after each batch, read the
  per-team counts, the replay line and a few rows before the next.
- Each game's log is kept (packed in archives); every number in the report can be recomputed from the rows.

## 7. Time and cost

About 0.47 s a game on the laptop (about 1.7 cores): practice about 11 minutes, the counted run about 8 minutes.
Nothing paid.

## Amendments
