# A10: a positive control for team wins (pre-registration, DRAFT)

Written Sun 13 Dec 2026, about 2:20 am ET, after the practice games and before any counted game. **Draft, not
committed.** The main session commits it, with `tools/` and `jobs/`, after an independent check and the author's answer to
section 12. After that commit this file is not edited; changes go into dated amendments at the end.

**What it serves.** S4 (team wins) in `docs/paper_plan.md`, and addition A10 there: "a scripted or search team built so
that coordination must pay, against the same players without it, to show that team wins can catch coordination when it
exists". Both WMAC reviewers raised it first: one asked for a planner that assigns roles over several steps, as a check that
the benchmark detects coordination when it exists; the other could not tell whether team wins miss coordination in
general or whether this planner has little coordination to offer. (Reviewer quotes reworded for the public release.)

**What it changes nothing in.** The game is the base game: no rule is changed, so this is not one of the
"coordination-reward variants" the paper plan's "What not to do" rules out. The need for coordination is built into the
players, not into the game. No prompt changes (the scripts read prompt v1.2's turn text), `battle-city/` is untouched,
and every game is deterministic and replays exactly.

**Cost.** No model is called and no key is used. Every game runs on the laptop at `nice -n 10`, one game at a time,
in steps under 2 minutes: $0 (section 10).

## 1. What a positive control must show here

S4 says that a gap in team wins cannot be credited to coordination without a reference team that does not coordinate.
Its evidence is null: the joint search gains nothing at equal computation, the Haiku pair ties two scripts that never
plan together, and the armor variant built to reward coordination was inconclusive. A reader cannot tell "team wins
cannot see coordination" from "these teams had little coordination to offer".

A positive control answers that. It needs a team whose coordination gain is **built in**, so that the gain exists by
construction; a reference made of **the same players** (the same individual skill and the same computation) that lacks
only the coordination; and enough games that wins can show the gain if they can. If wins catch it, the S4 nulls read
as "little to coordinate" in this game. If they do not, the paper says so.

## 2. Words used here

- **Map, variation, pair:** as in A3b. A map is one of the 35 stages; a variation is the game's seed; the map is the
  unit of analysis. **Points:** percentage points of games won.
- **Heeding team (heed):** November's two heeding scripts (`results/2026-11-14-team-fixes/tools/team_pairs.py`,
  `Script("heed")`): the careful hint follower, holding fire when LINES OF FIRE names its teammate first in a way its
  bullet could leave. Both tanks cover the whole board. Every team below is built on this script.
- **The two sets of enemies:** the turn text letters the enemies A, B, C ... in the order they appear on the field, and
  a letter always means the same tank (`python/battle_city_bench/llm/prompt.py`, `Labels`; both teammates read the same
  letters, `run.py` line 386). **Set A** is the 1st, 3rd, 5th ... enemy (A, C, E, ...), **set B** the 2nd, 4th, 6th ...
  (B, D, F, ...). Each stage has 20 enemies, 10 in each set.
- **Strict letter specialist** (`tools/pc_teams.py`, team code `sp`): the heeding script with two changes. Its reader
  hides the other set's clear shots and firing spots (November's splitting reader, keyed on the letter instead of the
  half of the board), and it never fires when LINES OF FIRE names an enemy of the other set first in a way its bullet
  could leave (November's heeding rule, applied to those enemies as well as to the teammate; the log's plan says
  "Held: not mine."). Dodges and RIGHT NOW orders are read as before, but the fire rule still applies to them. So a
  specialist can destroy the other set's enemies only by accident (an enemy that drives into a bullet already in
  flight) or with a grenade.
- **Pairings** (P1's set first): **matched** pairings AB and BA (the tanks cover different sets); **doubled**
  pairings AA and BB (both cover the same set, and the other set is nobody's job).
- **Harmful-teammate team (ff):** the heeding team, except that a tank whose answer is not a dodge or a RIGHT NOW order
  turns to its teammate and fires whenever LINES OF FIRE names the teammate first. A hit freezes the teammate for 1 s.
- **Realized teams** (section 4): the teams a benchmark would field, each playing one pairing per game, chosen by fair
  coins fixed now: **COORD** (tank 2 takes the set tank 1 did not), **DOUBLED** (tank 2 takes the same set) and
  **INDEP** (tank 2 picks by its own coin).

## 3. The candidates: what the repo already has, and what practice showed

### 3.1 Already in the repo (not proposed again)

| Candidate | Where | What it showed |
|---|---|---|
| Role assignment: one tank guards the eagle, one hunts, against two hunters | `2026-11-15-team-control` (35 games); base-game rows in `2026-11-18-coordination-control/outputs/counted/games` (105) | Guard and hunt 51 wins of 105, the heeding team (two hunters) 59, two guards 48. On variation 6: 15 against 18; base lost 4 against 9, both tanks out 16 against 8. No gain: guarding changes how the team loses, not how often. |
| Dividing the board by halves (soft) | `2026-11-14-team-fixes` | 15 against 18 of 35 for the heeding team. |
| Focus fire (both go for the same enemy) | `2026-11-15-team-control`, `2026-11-18-coordination-control` | 15 against 18 of 35; 56 against 59 of 105. Same target 9.1 points above chance; 1.83 fewer kills. |
| Teammates that ignore the warning about each other | `2026-11-14-team-fixes`, VI.58, VI.78 | 6.0 freezes of the teammate a game against 1.1; 17 against 18 wins of 35. |
| One-step joint search against the same search planning each tank alone | `2026-11-15-positive-control`, `2026-11-16-strong-control`, `2026-12-08-team-gap-repeat` | Weaker search +12.4 (Nov) and +10.5 (Dec); stronger search +0.0 and +8.6 (-2.9 to +20.0, inconclusive); at about equal computation the separate search wins more (+11.4 Nov, +3.8 Dec). With both holding fire, +6.7 (-1.9 to +15.2). |
| A rule that rewards coordination (armor tanks need both tanks' hits) | `2026-11-18-coordination-control` | +12.4 points relative to the base game (-1.9 to +26.7), inconclusive; paired hits 2.77 against 2.66 a game. |
| Partial view with shared sightings | `2026-12-08-partial-view-test` | Share 35, share nothing 43 of 105: "Ruled out". |
| A multi-step joint planner | none | Not built (section 3.3). |
| A team that harms itself on purpose | none | New (practice below). |

### 3.2 Practice games (variations 26-28; never counted)

Played on the laptop on Sun 13 Dec, 1:13-1:47 am ET, one game at a time at `nice -n 10`, in 18 calls of under 2
minutes each: 2,310 practice games plus 70 identity games (section 8), all replayed exactly (0 problems). Two timing
games before them (map 1, variation 6, 1:10 am) are not used. Each candidate
family was played under all four pairings on maps 1-35 x variations 26-28 (105 games a pairing). Rows:
`practice/rows.jsonl`; summary: `practice/summary.txt`; logs (no turn texts): `practice/runs_practice.tar.xz`.

**Built-in gain** = matched minus doubled pairings, per game (W_XY + W_YX - W_XX - W_YY) / 2, so each tank covers each
set (or half) equally often on both sides. Interval and exact sign-flip p by map, as in A3b.

| Family | Wins of 105: XY, YX, XX, YY | Built-in gain, points (95% interval) | Exact p | Chance a counted run finds it (C1 alone, 105 games a pairing, fixed maps; `practice/power.txt`) |
|---|---|---|---|---|
| Soft halves (`half`, November's splitting script in each seat) | 44, 29, 35, 31 | +3.3 (-2.9 to +10.0) | 0.41 | 2% |
| Soft letters (`par`) | 26, 36, 19, 23 | +9.5 (+4.8 to +14.3) | 0.0006 | 56% |
| Strict halves (`sh`) | 38, 11, 21, 12 | +7.6 (+2.4 to +12.9) | 0.014 | 45% |
| **Strict letters (`sp`)** | **21, 12, 5, 4** | **+11.4 (+4.8 to +18.6)** | **0.003** | **92%** |
| Strict letters that still fire on dodges and RIGHT NOW (`sdp`) | 24, 21, 13, 15 | +8.1 (+2.4 to +14.3) | 0.019 | 40% |

**Harmful teammate:** heed 61 wins of 105, ff 32: **-27.6 points (-38.1 to -17.1), p 0.00002**. The ff tanks freeze
their teammate about 10 times a game (the heeding team 1.1).

**What practice says about the game.** Even with roles built in, coordination is worth little in wins unless the roles
are strict. Two tanks that each hunt only half of the board gain 3 points from covering different halves; most enemies
come to the tanks anyway, and a tank that faces up and fires kills whatever drives down its column. Only when a tank
cannot destroy the other set does agreeing on the split pay about 11 points. Every specialist team is far weaker than
the heeding team (the strict matched pairings win 16% against the heeding team's 58%); the control measures a
difference between two kinds of team, not a level of play.

### 3.3 Judged and not chosen

- **Guard and hunt against two hunters:** no gain exists (51 and 48 against 59 of 105); not a positive control.
- **Soft halves and soft letters:** gains of 3 and 9.5 points; at 105 games a counted run finds them 2% and 56% of the
  time.
- **A deeper joint planner against the same planner apart, at matched computation:** the one-step version gained 0 to
  9 points at the stronger level and lost to more futures at equal computation (+11.4 and +3.8 for the separate
  search), so no built-in gain is expected. It needs new search code, AWS machines and about 6 machine-hours an arm,
  and its practice spread cannot be measured on the laptop in steps under 2 minutes. Not chosen.
- **A rule that makes splitting pay:** the paper plan rules out new coordination-reward variants, and the armor variant
  was inconclusive.
- **The harmful teammate alone:** a large, certain effect, but a team that shoots its teammate is sabotage, not a lack
  of coordination. It is kept as the negative-direction control beside the chosen design (C2), not as the positive
  control.

### 3.4 The choice, and its known bias

**Chosen: strict letter specialists, matched against doubled pairings, with the harmful-teammate control beside it.**
It has the largest built-in gain, the most consistent one (+15.7, +5.7 and +12.9 points on the three practice
variations) and the highest chance of a clear answer. It is fair by construction: in the matched and the doubled
pairings every tank runs the same code, covers set A half the time and set B half the time, and computes nothing extra.
Only how the two tanks' sets fit together differs. It is also what the reviewers asked for in its simplest form: a
team that assigns roles, against the same players without the assignment.

It was picked as the best of five families on the same practice games, so its practice gain probably overstates the
true one. Section 5 gives the chances under smaller gains too.

## 4. Predictions and tests (fixed now)

**The family** (Holm over the two):
- **C1, the positive control:** matched minus doubled strict-letter pairings, on the counted games. Per game
  (W_AB + W_BA - W_AA - W_BB) / 2, a whole number of half games. **Prediction: above 0.** (Guess, not part of the
  test: +5 to +15 points.)
- **C2, the negative-direction control:** ff minus heed. Per game W_ff - W_heed. **Prediction: below 0.** (Guess:
  -15 to -35 points.)

**Planned, outside the family** (unadjusted p; each read on its own): the realized teams at **105 paired games**, as a
benchmark would field them. The coins are fixed now (`tools/pc_draws.py`, `random.Random(20261213)`, maps 1-35 within
variations 29, 30, 31; table SHA-256 `5320f14ca1c3f23552f77c946a4a36e055246fc2c181cf32f0db8d7dd89d1e33`; tank 1 plays
set A in 66 of the 105 games; the independent team doubles up in 47). The draws only pick which already-played pairing
each team uses; they cannot change a game.
- **R1:** COORD minus DOUBLED. Prediction: above 0.
- **R2:** COORD minus INDEP. Prediction: above 0. (By construction its expected size is half of R1's.)

**Descriptive, no test:** each team's wins, base lost, both tanks out, team kills, teammate freezes, answers held for
the teammate and held as "not mine"; and how long each set's enemies stay on the field (from the turn texts), which
checks the mechanism: in the doubled pairings, the unhunted set's enemies should stay longer than the hunted set's.

**The test:** the exact two-sided sign-flip test by map of A3b (`tools/pc_stats.py`, `exact_p`): each map's statistic
is the sum over its variations, times 2 for C1 so that every statistic is a whole number; the p value is the share of
all 2^35 sign flips whose total is at least as far from 0 as the observed total, by convolution.

**The interval:** A3b's rule, unchanged (`pc_stats.interval`, checked against A3b's own `interval_games` by a test):
10,000 resamples of the 35 maps with replacement, each map with its variations; a fresh `random.Random(20261213)` per
contrast; the totals sorted and numbered from 0; the ends are the totals at positions 250 and 9,749.

**When a prediction holds:** the Holm-adjusted p (C1, C2) or the unadjusted p (R1, R2) is below 0.05 and the estimate
has the predicted sign. Every rule compares whole (or half) games, never rounded points.

**C1's margin.** The margin is the joint search's 15 Nov gain at the weaker level: 13 games of 105, +12.38 points (the
same margin A3b used for the tie). A gain that large is ruled out only when C1's interval's upper end is strictly below
+12.38 points (12.5 games of 105 counts; 13 does not).

**C1 is read in this order; the first reading that applies is the result:**
- (a) **found:** Holm p below 0.05 and the estimate above 0;
- (b) **reversed:** Holm p below 0.05 and the estimate below 0;
- (c) **not found, and a gain of the margin's size ruled out:** the interval's upper end below +12.38 points;
- (d) **inconclusive.**

**C2:** (a) found (Holm p below 0.05, below 0); (b) reversed; (c) not found. **R1, R2:** found, reversed, or not found
at 105 paired games.

## 5. How often these come out (computed now, from practice)

`tools/pc_power.py`, 2,000 simulated counted runs each (`practice/power.txt`). The main model keeps maps 1-35, as the
counted run does, and draws each map's new games from its three practice games with replacement; A3b's model also
redraws the maps. "Gain" is the true C1 gain as a share of the practice estimate (+11.4 points); a smaller gain is
simulated by letting matched and doubled trade places on some games, which keeps the noise.

| Games a pairing | True C1 gain | C1 found, fixed maps | C1 found, A3b's model | C2 found |
|---|---|---|---|---|
| 105 (variations 29-31) | as in practice | 91% | 79% | 97-100% |
| 105 | three quarters | 61% | 59% | 97-100% |
| 105 | half | 29% | 31% | 97-100% |
| 210 (variations 29-34) | as in practice | 99% | 88% | 99-100% |
| 210 | three quarters | 89% | 79% | 99-100% |
| 210 | half | 52% | 55% | 99-100% |

At 105 paired games, if the practice gain holds: R1 found 64-65%, R2 23-35%.

So at 105 games a pairing, a gain about the size practice showed is found most of the time, and a gain half that size
mostly is not. Because the family was the best of five, a smaller true gain is likely (section 3.4).

## 6. What each result means for S4 and the paper (written before the data)

**C1 (a), found, with C2 (a):** S4 gains its positive control. Proposed wording for the draft: "Team wins can catch
coordination when the game makes it pay: two tanks that may each destroy only half of the enemies win X points more
when their halves differ than when they overlap (planned, 105 games under all four pairings), and a team whose tanks
shoot each other loses Y points. Tanks that can each handle every enemy have far less to coordinate: practice put
the gain from dividing the board at 3 points." This answers both reviewers: wins are not blind to coordination, so the
joint search's and the Haiku pair's nulls read as "little coordination to offer in this game". The main claim's
conditional clause (paper plan section 3, "Only if P works, add ...") could then read, as a proposal for the author,
"and that when the tanks' roles must fit together, the same checks detect a known gain". The claim keeps "in one tank
game".

**C1 (c), not found and the margin ruled out:** even coordination built in by construction is worth less than the
joint search's +12.4 points in wins here. S4 keeps its limitation and states it more strongly: in this game, wins
reward coordination little even when it is required, so a null team result says little about whether agents
coordinate. This supports R2's request to scope the claims to this game.

**C1 (d), inconclusive:** S4 keeps its limitation. The paper reports the control as inconclusive and uses it as a T2
row: a coordination gain known to exist was not detected at 105 games (with the chance section 5 gave it).

**C1 (b), reversed:** the design failed (doubled pairings cannot destroy half the enemies, so this would be a validity
surprise). The run stops for a check of the players before anything is reported as a result; the result is reported
either way.

**C2 (a):** one sentence in S4 and an appendix line: wins catch a large change in how teammates treat each other, so
the score is not blind to teammates. **C2 (b) or (c):** a validity surprise (practice gave -27.6 points with p
0.00002); stop and check the ff player before reading anything else.

**R1 and R2** become T2 rows whatever they show: how often a coordination gain known to exist is caught at the usual
105 paired games, against a team that doubles up (R1) and against a team that picks its set by its own coin (R2).

Whatever comes out is reported; no result is dropped. A null goes in as half a sentence plus an appendix line.

## 7. The games and the variations

- **Teams:** sp-AB, sp-BA, sp-AA, sp-BB, heed and ff. Two tanks, turn mode, 30 frames an answer, at most 180 s, hints
  on: November's team settings, through the same `run_episode` call. Turn texts are logged.
- **Games:** maps 1-35 x variations **29, 30, 31** (105 games a team; 630 games). If the author chooses 210 games a
  pairing (section 12), variations **29-34** (1,260 games); R1 and R2 still use variations 29-31 only.
- **Variations.** The paper plan sends every later design in our engine to variations 26 and above, except 91. This
  plan used **26-28 for practice** (2,310 games, archived here) and reserves **29-34 for its counted games**. The
  variation check (`tools/variation_check.py`: A3b's check, unchanged, with the reserved set replaced, plus every
  December results folder in the working copy) found no recorded game on 26-40 on Sun 13 Dec, about 1:14 am ET, before
  any practice game, and none on 29-34 at about 2:10 am ET. Its positive control (variations 17-19) found A3b's games (401 records). The
  main session should add the reservation to `docs/paper_plan.md` (one line beside A3b's).
- **Checked again at the start of the counted run** (the job's `check` step); if a game on 29-34 is found, nothing
  is played.

## 8. Code, the commit and the identity gate

**The commit.** The counted run plays at one commit holding this plan, `tools/` and `jobs/`. The job's `check` step
refuses to start unless the plan is in that commit and every code path the games use has no uncommitted change
(python/, env/src, battle-city/, the November team tools, A3b's tools, this folder's tools and jobs). It writes the
commit and the engine bundle's SHA-256 into `COMMIT.txt`; every later step refuses if either changed, and the report
refuses rows from any other commit.

**Identity gate, before any counted game.** The heeding team and November's splitting team (half-LR, which is
`Script("split", 0)` and `Script("split", 1)`, the readers the strict specialists build on) play maps 1-35 on variation
6 again. Each log must equal November's saved log line for line after removing the wall-clock fields (A3b's
comparison, `results/2026-12-08-team-gap-repeat/tools/a3b_gate.py`, unchanged), against
`results/2026-11-14-team-fixes/outputs/team_runs_new.tar.xz`. Then a copy of one heeding log with one fire press
flipped must be reported as different. This gate passed on Sun 13 Dec, about 1:13 am ET: 70 of 70 games the same
(`practice/identity_check_1-35.txt`), and the broken copy was caught.

**The new players are checked by tests** (`tools/test_pc.py`, 24 tests): the set of each letter; the reader hiding
exactly the other set's shots and firing spots and never the enemy list; each team code's players; the strict rule
holding fire on every way a bullet could leave; the ff player turning on its teammate but still dodging. The practice
games were played again by the dry run with the final code (section 11): 18 of 18 games the same, answer for answer.

**Checks on every game** (`pc_teams.py` and the report): each game replays exactly (`replay.verify_log`, 0 problems);
each has an ended result; each log's settings are the plan's, with each tank's own set in its player name
(`script-strict-parity-A` or `-B`); every team has every game exactly once. **A game that fails a check stops the run.**
A fix replays every affected game from the start, and the report gives the results from before the fix beside those
after it, with equal weight. Runs are never picked between. Any other change is a new design on new variations.

**The report** (`tools/pc_report.py`) was written and tested before any counted game. 34 faults planted on purpose in
the tools (a swapped pairing, a dropped Holm, an off-by-one interval end, a margin of the wrong size, a missing or
doubled game, a replay problem, a wrong variation, a wrong setting, a wrong commit, swapped draws, and others) are all
caught by the tests, and an unchanged copy passes (`tools/planted_faults.py`, `practice/planted_faults.txt`).

## 9. Batches and reading

All steps go through `jobs/job_a10.sh`, one call a step, each under 2 minutes, one game at a time at `nice -n 10`:

1. `check OUT [105|210]`: the commit, the variation check on 29-34, the draw table's hash, the tests.
2. `gate OUT`: the identity gate (70 games, about 40 s).
3. For each counted variation V in order: `batch OUT V sp` (140 games, about 80-90 s), then `batch OUT V ref` (70
   games, about 45 s). **After each batch, Claude reads the results themselves, not only the counts:** every row, the
   replay checks, a few turn texts of each team (that held "not mine" answers name an enemy of the other set; that ff
   answers turn on the teammate), and that every map appears once. **Stop at the first validity surprise:** a crash, a
   replay problem, a missing or doubled game, a variation outside the plan, a player not doing what its rule says.
   Who wins is never a surprise, and no test is run until every batch is in.
4. `report OUT`: the tests of section 4, run once.
5. `pack OUT gate`, then `pack OUT V` for each variation: the logs into archives, each checked against the folder.

## 10. Where it runs, time, cost and data

- **The laptop.** Each game takes about 0.6 s with its replay check, so 630 counted games take about 6-7 minutes of
  one core plus the engine (about 2 cores), in 6 batches plus the gate; about 15 minutes in all with the reading
  between batches. At 210 games a pairing: 12 batches, about 25 minutes. Duke and AWS are not needed: setup there
  would take longer than the games.
- **Cost:** $0. No model, no key, no machine.
- **Disk:** the loose logs with turn texts take about 1 MB a game (about 0.7 GB at 105 games a pairing, 1.4 GB at
  210), in the folder's git-ignored `runs/`; packed, about 25 KB a game (about 16 MB, or 32 MB). The loose logs are
  deleted only after the Drive copy is checked.
- **Saved** (as A3b): this plan, `tools/`, `jobs/`, `practice/`; per counted run `COMMIT.txt`, `SIZE.txt`, the
  variation check, the test output, the gate's comparisons, each batch's play output and rows, `a10_report.txt` and
  `.json`, the archives with their SHA-256. Then the README with the results, the row in `docs/results_catalog.md`,
  the block in `paper/draft.md` Part VI, and a Drive copy checked with `rclone check --one-way` (0 differences).

## 11. The free dry run (done, Sun 13 Dec; the final run about 2:19-2:20 am ET)

`jobs/job_a10.sh dry` on the laptop with the final code (uncommitted, which the dry mode records): output in a scratch
folder; copies of the final run in `practice/dry_run/` (`job_output.txt` is its whole output). Earlier runs from
about 2:00 am found the two faults listed at the end of this section. The repo's `runs/` held 3,282 files before and
after every run.
- **Refused on purpose first:** asked to play sp-AB on counted variation 29 with only 26 allowed, the player stopped
  before any game.
- **Gate, small:** heed and half-LR on maps 3 and 7, variation 6: 4 of 4 the same as November; the broken copy caught.
- **Counted part on practice variation 26, maps 3, 7 and 33:** all six teams, 18 games, 0 replay problems; every game
  the same, answer for answer, as the practice game of the same team, map and variation.
- **Report, dry mode:** ran through every part (C1, C2, Holm, readings, every descriptive count); its numbers are
  practice games and mean nothing. The mechanism count already showed the expected order: in the doubled pairings the
  unhunted set's enemies stayed 26.6 turns on the field, the hunted set's 13.9.
- **Pack:** the gate's 4 logs and variation 26's 18 logs packed and checked.
- **Counted steps on a dry folder:** `gate`, `batch` and `report` each refused ("made by a dry run"); `check` refused
  the uncommitted code; `batch` without a `check` refused. **Verdict: PASS.**
- **Not covered:** the counted `check` step end to end (it needs the commit), the full 70-game gate inside the job
  (run by hand at 1:13 am, PASS), and the report on the counted variations' draws (covered by the tests).
- **Found and fixed by the dry runs:** the report refused the first dry run because the job did not hand the commit to
  the counted folder (fixed); a dry folder could have fed counted steps (now refused).

## 12. Decisions waiting for the author

1. **How many games a pairing.** Both are free.
   - **105** (variations 29-31): the paper's usual unit, and the same games R1 and R2 use. C1 is found 91% of the time
     if the practice gain holds, 61% if it is three quarters of it, 29% if half.
   - **210** (variations 29-34): about 10 more minutes of laptop time. 99%, 89% and 52%. R1 and R2 stay on the first
     105 games.
   - **Claude's view:** 210. The design was the best of five on practice, so its true gain is likely smaller than
     +11.4 points, and at three quarters of it 105 games give little better than even odds. The T2 reading at 105
     games is kept by R1 and R2.
2. **The yes to run it** (free, laptop), after the main session's independent check of this plan and the tools.

## Practice record

| Time (ET, Sun 13 Dec) | Games | What |
|---|---|---|
| 1:13-1:14 am | 70 | Identity: heed and half-LR, maps 1-35, variation 6, against November: 70 the same |
| 1:15-1:19 am | 350 | half (4 pairings), par (4), heed, ff on variation 26 |
| 1:21-1:27 am | 420 | sp, sh, sdp (4 pairings each) on variation 26 |
| 1:27-1:31 am | 280 | sp on variations 27 and 28 |
| 1:31-1:37 am | 420 | heed and ff on 27-28; half on 27 and 28 |
| 1:39-1:47 am | 840 | par, sh, sdp on 27 and 28 |
| about 2:00-2:20 am | 22 a run | dry runs of the job (practice variation 26 and the gate's variation 6); the final one in `practice/dry_run/` |

Every practice game replayed exactly. The batches after the first were added to compare the families on the same 105
games before choosing; the choice rule was "the family with the best chance of finding its own gain at 105 games",
applied once, after all five families had 105 games. The practice logs carry the players' earlier names (`script-parity` and `script-strict-parity`,
without the set; the set is in each log's file name). Naming the set in the player name changed no answer: the final dry
run's 18 games equal the practice games of the same team, map and variation, answer for answer.
