# A3b: the team gap and the tie, repeated on fresh variations

**Status (Tue 8 Dec 2026, 8:15 pm ET).**
- All 525 games are played: five arms of 105 games, on maps 1-35 x variations 17, 18 and 19, in two batches on rented
  AWS machines. No model was called. The two batches cost about $1.63 of AWS credit.
- **Validity: every check passes.** Each machine first played 43 saved November games again and got all 43 the same.
  Every counted game replays exactly. Two independent readers found the two batches valid. A third agent recomputed
  every number with its own code and found no difference.
- **Result.** G, the gap: **not found** (+2.86 points; 95% interval -11.43 to +16.19; Holm p 1.000). T, the tie:
  **reading (d), inconclusive** (+8.57 points; -2.86 to +20.00; exact p 0.204). E, equal computation: **not found**
  (+3.81 points; -7.62 to +15.24; Holm p 1.000).
- **The pre-written consequences that apply** (plan section 5): S4 drops the gap as a main claim, and November's 14.3
  stays in the appendix, labelled descriptive, with this repeat beside it. S4 reports both runs of the tie and says a
  gain of the weaker level's size is not ruled out at the stronger level. The equal-computation result stays
  exploratory in the appendix, with both runs.
- Not committed yet. The report files and this README are not yet on Drive (see "Not done here").

**Design:** `plan.md` in this folder (sections 3-5, Amendments 1 and 2). It wins over anything here.

## The question

In November, three results about teams with no model supported S4, the paper's claim about team wins. Two of them were
not planned. The question is whether each one repeats on 105 new games, with the predictions and tests fixed before
any game (plan sections 1 and 4).

| Contrast | Teams (first minus second) | November, wins of 105 | November difference, points (95% interval) | Label in November | Prediction for the repeat |
|---|---|---|---|---|---|
| G, the gap | heeding scripts minus the separate search team, weaker search (HEED - SEP3) | 59 against 44 | +14.3 (+1.9 to +26.7) | descriptive: found in a re-tabulation | above 0 |
| T, the tie | joint minus separate search team, both with the stronger search (JNT5 - SEP5) | 69 against 69 | +0.0 (-10.5 to +10.5) | planned | the interval inside ±10.5 points; read in the fixed order of section 5 |
| E, equal computation | stronger separate search minus weaker joint search (SEP5 - JNT3) | 69 against 57 | +11.4 (+1.0 to +21.9) | exploratory | above 0 |

Words used here (plan section 2):
- **Heeding scripts (HEED):** two scripted tanks that follow the game's hints. Each holds fire when the hint names its
  teammate first in its line of fire.
- **Search teams:** each tank tries the same 50 answers on copies of the game, 6 answers ahead, over k imagined futures.
  - **Separate:** each tank picks its own best answer, assuming its teammate hunts.
  - **Joint:** each tank's 8 best answers are tried together, all 64 pairs. The separate pair is among them and is kept
    on ties.
  - **Weaker search:** 3 futures (SEP3, JNT3). **Stronger search:** 5 futures (SEP5, JNT5).
- **Points:** percentage points of games won. One game in 105 is 0.95 points.
- **The margin** (for T): 13 games of 105 (+12.38 points), the joint team's gain at the weaker level on 15 Nov. A gain
  that large is ruled out only when the interval's upper end is 12 games or fewer.

## What was played

- **Games:** maps 1-35 x variations 17, 18 and 19, the same 105 games in every arm, 525 games in all. Two tanks, turn
  mode, 30 frames an answer, at most 180 s of game time, hints on: November's team settings. Every game ended as won,
  base lost or both tanks out; none reached the 180 s limit.
- **Variations 17-19** had no recorded game before A3b (plan section 3), and `docs/paper_plan.md` reserved them for
  A3b on 8 Dec.
- **The author's yes:** "Yes, all", at about 3:05 pm ET on 8 Dec (Amendment 1). It covered the margin reading of the tie,
  the optional arm JNT3 (so E is tested, with Holm over G and E), and the AWS run.
- **Code:** one pinned commit, `98f0fe1666aff1a708593c2ffaea2457092588cd`, on both machines. Before any game, the job
  checked that commit and the hashes of the engine bundle (`e5e82c08...`) and the search bundle (`b433c413...`). The
  report refuses to run unless both batch folders name that same commit.
- **Machines:** one rented AWS machine per batch (c7i.4xlarge, us-east-1, 16 games at once), one after the other. No
  timer stopped either machine.

| Batch | Variations | Counted games | Machine on (ET) | Counted games played (ET) | Cost, ledger upper bound |
|---|---|---|---|---|---|
| 1 | 17 | 175 | 5:09-5:58 pm | 5:13:57-5:55:02 pm | $0.5870 |
| 2 | 18 and 19 | 350 | 6:13-7:40 pm | 6:17:43-7:36:09 pm | $1.0475 |
| Both | 17-19 | 525 | | | **$1.6345** |

- **Cost:** about $1.63 of AWS credit, by the upper bounds of the shared ledger in `outputs/cost.md`. That is within
  A3b's own stop of about $3.20. All machines under the author's $15 of AWS credit come to $2.16.

## Checks

**The check before each launch** (plan section 3, `tools/variation_check.py`) ran at 5:06 pm ET before batch 1 and at
6:10 pm ET before batch 2. Both times it printed "NO GAME ON 17-19 (outside A3b's own folder)". Its output is in
`outputs/variation_check_batch1.txt` and `_batch2.txt`.

**The identity gate, on each machine before any counted game** (plan section 6). Each machine played 43 saved
November games again: the heeding team on maps 1-35 at variation 6 (35 games), and each search arm on maps 3 and 7 at
variation 6 (8 games). On both machines all 43 came out the same as in November, apart from wall-clock time fields.
Then the comparison was broken on purpose (one fire press flipped in a heeding log, one answer changed in a plan), and
both copies were reported as different.

**Checks on every counted game, on the machine** (plan section 7).
- Every search game was played again through the normal harness and gave the search's own predicted result: 140 of 140
  in batch 1 and 280 of 280 in batch 2, with 0 replay problems and 0 errors.
- The completeness and replay check printed "OK: 175 games in 5 arms, 0 problems" (batch 1) and "OK: 350 games in 5
  arms, 0 problems" (batch 2). Both verdicts were PASS.

**An independent validity read of each batch**, by an agent that did not run it. Both found the batch valid, with no
validity surprise. Each reader:
- checked the archive against the machine's READY line (SHA-256 and size), and the commit and settings against the
  pinned ones;
- re-ran the identity gate's comparison on the laptop against the saved November records: 43 of 43 the same;
- checked with its own code that each arm has every map once on each variation, that every plan's settings equal
  November's for its arm, and that the moves played on every turn equal the plan's answers;
- replayed every counted log on the laptop (175 and 350): 0 problems;
- read whole games, not only counts.

Batch 2's reader also found no game in both batches, and its own checker caught 4 of 4 faults planted in a scratch
copy.

**The registered report** ran once, at 7:55 pm ET, over both batch folders, with the command of Amendment 2, item 3.

**An independent recomputation.** A fresh agent recomputed every number with its own code, without importing the
report tool. It read the 525 rows. For every row, the result, game seconds, map and variation matched the game's log (0
mismatches). On November's games its code gave exactly the numbers that plan section 9 lists. Every number, reading and
count matched the report. The only difference is float rounding in the 14th digit of one arm's mean seconds to clear.

## Results

### The three planned tests

Method (plan section 4): pairs by map and variation; the estimate is the difference in wins; an exact two-sided
sign-flip test by map; a 95% interval from 10,000 resamples of the 35 maps; Holm's correction over G and E. T is read
on its unadjusted p, in the fixed order of section 5.

| | Contrast | Wins of 105 | Estimate | 95% interval | Exact p | Holm p | Reading |
|---|---|---|---|---|---|---|---|
| G | HEED - SEP3 | 53 against 50 | +3 games (+2.86 points) | -12 to +17 games (-11.43 to +16.19 points) | 0.7934 | 1.000 | not found |
| T | JNT5 - SEP5 | 74 against 65 | +9 games (+8.57 points) | -3 to +21 games (-2.86 to +20.00 points) | 0.2041 | not in Holm | (d) inconclusive |
| E | SEP5 - JNT3 | 65 against 61 | +4 games (+3.81 points) | -8 to +16 games (-7.62 to +15.24 points) | 0.6313 | 1.000 | not found |

- **G is not found.** Its Holm-adjusted p is 1.000, so it is not below 0.05. It is not "reversed" either: that needs
  an estimate below 0 and a Holm-adjusted p below 0.05.
- **T is reading (d).** The first reading that fits is the result.
  - Not (a): the p value, 0.204, is not below 0.05.
  - Not (b): the upper end, 21 games, is not within 11 games of 0 (±10.5 points).
  - Not (c): the upper end, 21 games, is above 12 games (+11.43 points).
- **E is not found.** Its Holm-adjusted p is 1.000.
- The exact p values as fractions: G 3327911/4194304, T 53509/262144, E 10343/16384.
- **Also reported, with no test** (plan section 4): JNT3 - SEP3, +11 games (+10.48 points), 95% interval -1 to +23
  games (-0.95 to +21.90 points), exact p 0.1090.

### Each arm (no test)

| Arm | Wins of 105 | November wins of 105 | Base lost | Both tanks out | Time limit reached | Team kills a game | Seconds to clear | Hits on the teammate a game | Turns where the joint pair differs |
|---|---|---|---|---|---|---|---|---|---|
| HEED | 53 | 59 | 16 | 36 | 0 | 15.91 | 122.8 | 0.94 | |
| SEP3 | 50 | 44 | 28 | 27 | 0 | 15.62 | 124.0 | 2.94 | |
| JNT3 | 61 | 57 | 23 | 21 | 0 | 16.68 | 112.4 | 2.50 | 32.1% (3,806 of 11,842) |
| SEP5 | 65 | 69 | 20 | 20 | 0 | 16.62 | 107.3 | 3.82 | |
| JNT5 | 74 | 69 | 18 | 13 | 0 | 17.81 | 95.3 | 2.84 | 31.2% (3,688 of 11,802) |

- "Seconds to clear" is the game's seconds if the team won, and 180 otherwise.
- "Hits on the teammate" counts each time a tank's bullet hit its teammate, over both tanks.
- "Turns where the joint pair differs" is the share of turns on which the joint team's pair of answers differs from the
  pair the separate search would have chosen.
- November's wins are on variations 6, 7 and 8 (the saved rows that the report reads).

### Wins by variation (no test)

| Arm | Variation 17 | Variation 18 | Variation 19 | All, of 105 |
|---|---|---|---|---|
| HEED | 21 | 15 | 17 | 53 |
| SEP3 | 14 | 18 | 18 | 50 |
| JNT3 | 21 | 21 | 19 | 61 |
| SEP5 | 26 | 19 | 20 | 65 |
| JNT5 | 25 | 25 | 24 | 74 |

Counted from the rows files of both batches. Each cell is out of 35 games.

### Pooled over November and December (descriptive, no test)

The plan lists these lines as description only (section 4) and attaches no consequence to them. Each contrast has 210
pairs, each map with its six variations (6-8 and 17-19), and the interval uses the same rule as above.

| Contrast | Wins of 210 | Estimate | 95% interval | Exact p |
|---|---|---|---|---|
| HEED - SEP3 | 112 against 94 | +18 games (+8.57 points) | -3 to +39 games (-1.43 to +18.57 points) | 0.1342 |
| JNT5 - SEP5 | 143 against 134 | +9 games (+4.29 points) | -10 to +28 games (-4.76 to +13.33 points) | 0.4152 |
| SEP5 - JNT3 | 134 against 118 | +16 games (+7.62 points) | +0 to +32 games (+0.00 to +15.24 points) | 0.0761 |
| JNT3 - SEP3 | 118 against 94 | +24 games (+11.43 points) | +9 to +39 games (+4.29 to +18.57 points) | 0.0064 |

The wins of 210 add November's saved rows to December's. The report prints the differences, intervals and p values.

## The pre-written consequences that apply (word for word)

**The plan's summary rule** (the top of `plan.md`, from the A3b row of `docs/paper_plan.md`): "If the gap does not
repeat, S4 drops it as a main claim. If the tie does not repeat, S4 reports both."

**G, not found** (plan section 5): "**Not found** (Holm-adjusted p of 0.05 or more): S4 drops the gap as a main claim,
by the paper plan's rule. November's 14.3 stays in the appendix, labelled descriptive, with the repeat beside it."

**T, reading (d)** (plan section 5): "**(d) Otherwise: inconclusive.** S4 reports both runs and says a gain of the
weaker level's size is not ruled out at the stronger level."
- Section 5 uses the words "the tie does not repeat" for reading (a), not for (d). The result is (d), so the (d)
  sentence is the one that applies. It also has S4 report both runs.

**E, not found** (plan section 5): "**Not found:** it stays exploratory in the appendix, with both runs."

**The plan's closing line** (section 5): "Whatever comes out is reported. No result is dropped."

## Observations (not results; beyond the plan)

These are descriptive. No test was planned for them, and the plan attaches no consequence to them.
- The gap became smaller because both teams changed: the heeding scripts won 6 fewer games than in November (53
  against 59), and the separate search team won 6 more (50 against 44).
- At the stronger level the joint team won 9 more games than the separate team (74 against 65); in November both won
  69. This difference is not detectable (p 0.20).
- Of the four pooled lines, JNT3 - SEP3 has the smallest p (0.0064; +11.43 points, +4.29 to +18.57). No test was
  planned for it. Its p value is description only, with no correction for the four pooled lines. Its November half is
  the 15 Nov gain whose claim was withdrawn on 17 Nov: it did not survive correction for many tests, and a separate
  team given about the same computation won as often (plan section 4).

## Limits

- **Scripted teams with no model, in one game.** The result says what these scripts and searches do in Battle City. It
  says nothing directly about teams of LLM agents.
- **"Not found" does not mean zero.** G's interval (-11.43 to +16.19 points) contains both 0 and November's +14.3.
  E's interval (-7.62 to +15.24 points) contains both 0 and November's +11.4. T's interval contains both 0 and the
  margin (+12.38 points).
- **What the plan expected before any game** (section 4, 4,000 simulated repeats). If November's gap were the truth, G
  would be found 47% of the time with JNT3 run; the plan added that November's gap was picked out after the data, so
  the true gap is more likely smaller and the real chance lower. If the two stronger teams were truly equal, the tie
  would come out as reading (d) 39% of the time.
- **105 pairs on 35 maps.** The plan noted before any game that a 95% interval from 105 pairs is itself about ±10.5
  points wide. So the paper plan's check for the tie is met only about 13% of the time even when the two teams are
  equal (section 4).
- **Other machines than November's.** The games ran on AWS, not on Duke. The identity gate shows that this code gives
  November's games on these machines, and the games are deterministic.
- **The pooled lines mix two kinds of games.** They add a planned repeat to November's games, and the November gap was
  picked out after those games were seen. They are descriptive only.
- **The job's own completeness check is narrower than the readers' checks.** `tools/a3b_check.py` does not replay the
  search logs or check the plans' settings; it trusts the harness's own fields. In a scratch copy, batch 2's reader
  showed that it misses a flipped fire press in a search log and a plan with k changed. For both batches, the readers'
  own checks covered both: every plan's settings, and a full replay of every counted log.

## Not done here (owed by the main session)

- **The commit:** this README; `outputs/team_gap_report.txt` and `.json`; `outputs/variation_check_batch1.txt` and
  `_batch2.txt`; the batch 2 section of `outputs/cost.md`;
  batch 2's files in the same way as batch 1's (`out.tar.gz`, `log.txt`, `console_bcb_lines.txt`, and from `out/job/`
  the files `COMMIT.txt`, `VERDICT`, `failed_steps.txt`, `machine.txt`, `summary.json` and `timings.tsv`); and the
  updated row in `docs/results_catalog.md` and the block VI.114 in `paper/draft.md` (both written, not committed).
- **The Drive copy** of the report files, the two check outputs and this README, checked with `rclone check --one-way`. The checked copy of
  `outputs/` (0 differences, 1,156 matching files, about 7:46 pm ET) was made before the report files existed.
- **S4 in `docs/paper_plan.md`.** Its row still states the 69-69 tie and the equal-computation result as one run each,
  lists the 14.3-point gap as evidence, and says "the 14.3 descriptive (A3b repeats it)" in its labels. Each changes as
  the consequences above say.
- **Tell the author** the result.

## Files

- `plan.md`: the pre-registration, with Amendments 1 and 2.
- `jobs/`: `job_a3b.sh` (the machine's job), `build_inputs_a3b.sh`, and the batch settings `a3b_batch1.env` and
  `a3b_batch2.env`. The split settings `a3b_batch2a.env` and `a3b_batch2b.env` were not needed.
- `tools/`: `power_check.py`, `heed_games.py`, `a3b_gate.py`, `a3b_check.py`, `variation_check.py`, and the analysis tool
  `team_gap_report.py` with its tests `test_team_gap_report.py`.
- `outputs/team_gap_report.txt` and `outputs/team_gap_report.json`: the registered report, run once at 7:55 pm ET.
- `outputs/variation_check_batch1.txt` and `outputs/variation_check_batch2.txt`: the check before each launch (plan
  section 3), copied word for word from the launch agents' records.
- `outputs/cost.md`: each machine's times and cost, its clean-up, and the shared ledger.
- `outputs/batch1/` and `outputs/batch2/`, one folder per machine:
  - `out.tar.gz`: everything the machine uploaded (SHA-256 `58fc7b5b...ad51` for batch 1, `52e93080...0678` for batch 2,
    equal to the machine's READY line);
  - `log.txt`: the machine's progress lines up to the upload; `console_bcb_lines.txt`: what each watch saw;
  - `out/`: the archive unpacked. `out/job/` holds `COMMIT.txt`, `VERDICT`, `summary.json`, `timings.tsv`,
    `machine.txt`, `failed_steps.txt`, `a3b.env`, `expected.env` and `inputs_manifest.sha256`; `gate/` (the identity
    games and their comparisons); `counted/` (`rows_<arm>.jsonl`, `plans_<arm>.jsonl`, `plans/`, the game logs in
    `runs_<arm>/`, `search_jobs.txt`, `arms.txt`); and `logs/` (each step's output).

**Where they are kept.**
- **Git:** everything above except the unpacked `out/` folders. Of those, git holds only the small files of `out/job/`
  named under "The commit" (batch 2's once that commit is made).
- **Laptop and Drive, not git:** the unpacked `out/` folders (223 MB for batch 1, 396 MB for batch 2). Each equals its
  `out.tar.gz` file for file, as the validity reads checked.
- **Drive:** `remote:battle-city-bench-archive-2026-11/results/2026-12-08-team-gap-repeat/outputs/`.
- **Not kept here:** the scripts of the validity reads and of the independent recomputation are in the session's
  scratch folder.

**How to rerun the report** (free; from this folder; it needs the unpacked `out/` folders, or each `out.tar.gz`
unpacked into its batch folder):
`nice -n 10 python3 -I tools/team_gap_report.py report outputs/batch1/out/job/counted outputs/batch2/out/job/counted
--november <repo root> --commit 98f0fe1666aff1a708593c2ffaea2457092588cd --json outputs/team_gap_report.json >
outputs/team_gap_report.txt 2>&1`
