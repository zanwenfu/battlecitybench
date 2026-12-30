# A10: a positive control for team wins

**Status (Sun 13 Dec 2026, 5:59 pm ET).**
- **Done, valid, independently recomputed.** 2,100 counted games with no model (ten teams x 210 games: maps 1-35 x
  variations 29-34), played on the laptop for free between 5:21:38 and 5:43:06 pm ET from a clone pinned at the
  registered commit (8620454, made at 5:19:42 pm before any counted game). The report ran once, at 5:43:09-5:43:18 pm.
  (The run's commit message says "5:19-5:55 pm"; that end time was written before the clock was read and is wrong.)
- **Validity.** The check passed (27 tests; no game on 29-34 before the run; the draw table's hash as in the plan). The
  identity gate played 70 November games again and got all 70 the same, and a deliberately broken copy was caught.
  Every counted game replayed with 0 problems.
- **Result.** C1, the positive control: **found**, +10.2 points (95% interval +5.5 to +15.5; Holm p 0.00013). C2, the
  harmful teammate: **found**, -25.7 points (-34.3 to -17.1; Holm p 0.000004). H, the soft half split: **small, as
  predicted**, -0.5 points (-5.5 to +4.5). C1 minus H: **found**, +10.7 points (+4.0 to +17.9; unadjusted p 0.005).
  R1 and R2, one realistic run of 105 paired games each: **not found** (R1 +8.6 points, exact p 0.094; R2 +2.9, p
  0.69).
- **A departure from the plan, recorded here.** Plan section 9, step 3 says that after each batch Claude reads every
  row, a few turn texts of each team and the map coverage before starting the next. The main session read only each
  batch's per-team counts and its replay-check line, then started the next batch (3-10 s between batches). An
  independent reader then did the full read on all 2,100 games after the run (below) and found nothing that would have
  stopped it. The games are deterministic, so no number depends on this, but the per-batch read the plan promised did
  not happen.

**Design:** `plan.md` in this folder (registered at 8620454). It wins over anything here.

## The question

S4, the paper's claim about team wins, rests on nulls: teams that plan together gained nothing detectable over teams
that do not. A reader cannot tell "team wins cannot see coordination" from "these teams coordinated too little to
show". Both WMAC reviewers asked for a positive control first. A10 builds a team in which coordination should pay by
construction, and asks whether team wins detect it against a reference made of the same players.

## The teams (plan section 2)

All teams are built on November's heeding script (it holds fire when its teammate is first in its line of fire).

| Team | What it is |
|---|---|
| Strict letter specialists, matched (sp-AB, sp-BA) | Each tank hunts only one set of enemies: set A (the enemies lettered A, C, E, ...) or set B (B, D, F, ...), and never fires when an enemy of the other set is first in its line. The two tanks hunt different sets. |
| Strict letter specialists, doubled (sp-AA, sp-BB) | The same players, but both tanks hunt the same set, so the other set is nobody's job. |
| Soft half split, matched (half-LR, half-RL) and doubled (half-LL, half-RR) | November's splitting players: each hides the other half of the board's shots, but has no rule against firing at them. |
| Heeding team (heed) | November's two heeding scripts. |
| Harmful teammate (ff) | The heeding team, except that each tank fires at its teammate whenever the teammate is first in its line. |
| Realized teams (COORD, DOUBLED, INDEP), for R1 and R2 | What a benchmark would field: one strict pairing per game, chosen by coins fixed in the plan (tank 2 takes the other set, the same set, or its own coin). |

## Results (`outputs/attempt1/a10_report.txt` and `.json`)

**Wins of 210:** sp-AB 37, sp-BA 25, sp-AA 9, sp-BB 10; half-LR 95, half-RL 59, half-LL 74, half-RR 82; heed 108;
ff 54.

| Test | Contrast | Difference, points (95% interval) | p | Reading (plan section 4) |
|---|---|---|---|---|
| C1 (family) | strict matched minus doubled, 420 games against 420 | +10.2 (+5.5 to +15.5) | Holm 0.00013 | (a) found |
| C2 (family) | ff minus heed, 210 against 210 | -25.7 (-34.3 to -17.1) | Holm 0.0000043 | (a) found |
| H (secondary) | soft matched minus doubled, 420 against 420 | -0.5 (-5.5 to +4.5) | 0.93 | (a) small: a gain of +12.4 points is ruled out |
| C1 read with H | | | | shown |
| C1 minus H (secondary) | C1's gain minus H's, same 210 games | +10.7 (+4.0 to +17.9) | 0.0052 | (a) found |
| R1 (secondary) | COORD minus DOUBLED, one run of 105 paired games | +8.6 (+1.0 to +17.1) | 0.094 | not found |
| R2 (secondary) | COORD minus INDEP, one run of 105 | +2.9 (-2.9 to +10.5) | 0.69 | not found |

The p-values are exact sign-flip tests by map. The intervals resample maps (A3b's rule). R1's interval excludes 0 while
its test does not find it: 26 of the 35 maps contribute nothing to R1, which makes the map-resampling interval narrow.
The registered test decides, so R1's interval is never quoted without its p.

**The mechanism, described (no test).** In the doubled strict pairings, the set nobody hunts loses 4.43 enemies a game,
against 6.15 of the hunted set. In the matched pairings the two sets lose about the same (6.41 and 6.04). An enemy of
the unhunted set stays on the field 29.9 turns, against 18.0 for the hunted set and 21.1 in the matched pairings.

**Before the run, the plan gave R1 a 64-65% chance of being found and R2 23-35%** (section 5), at the practice gain.
R1 was missed in this one run, so a gain that 420 games an arm detect clearly was missed at the usual size of 105
paired games.

## What the results mean (plan section 6, fixed before the data)

- **C1 (a) with C2 (a):** S4 gains its positive control. The reading fixed in the plan: "With a reference team of the
  same players, team wins catch the gain of a split built so that coordination should pay: X points (Y games an arm).
  The S4 nulls bound how much those teams' coordination added to wins; they do not show that there was none." Here X
  is 10.2 points (+5.5 to +15.5) and Y is 420.
- **C2 (a):** one sentence in S4 and an appendix line: wins catch a large change in how teammates treat each other, so
  the score is not blind to teammates.
- **H (a), and C1 read with H "shown":** the soft half split gains -0.5 points (-5.5 to +4.5), and a gain of +12.4
  points is ruled out for it. The two splits differ in two ways (letters or halves; a hold-fire rule or none), so this
  does not say which difference matters.
- **C1 minus H (a):** half a sentence that the strict letter split gained more than the soft half split (+10.7 points),
  naming both differences and crediting neither.
- **R1 and R2:** T2 rows whatever they show: the plan's power at the practice gain, with this single run beside it.
- **The main claim's conditional clause** may now be proposed to the author (plan section 6): "and that when the tanks'
  roles must fit together, the same checks detect the gain of a split built so that coordination should pay". The
  claim keeps "in one tank game". This is the author's decision; it is not changed here.

## Limits

- **One built-in split, in one game, with scripted players.** The control shows that team wins detect this split's
  gain at 420 games an arm; it does not measure how much coordination LLM teams have.
- **The reference is handicapped by design.** A doubled team leaves half the enemies unhunted, so a critic can read C1
  as "a team that ignores half the enemies loses". That is the point of a positive control (the gain exists by
  construction), but the paper should say it plainly.
- **A floor.** The strict teams are weak: 4.5% wins doubled and 14.8% matched, against 51.4% for the heeding team. The
  gain is measured among weak teams.
- **Best of five in practice.** The strict letter split was picked as the best of five splits on practice games
  (variations 26-28). The counted gain (+10.2) is close to practice's (+11.4).
- **C1 minus H came out found though its planned chance was 5-27%,** because H came out at -0.5 points instead of
  practice's +3.3.
- **Seat order matters** (sp-AB 37 against sp-BA 25; half-LR 95 against half-RL 59). Both orders are in every matched
  and doubled arm, so the design balances it.

## The independent read (Sun 13 Dec, 5:48-5:58 pm ET)

A fresh agent that wrote none of the code checked the run and recomputed every number with its own code, written from
the plan's words (it did not import the run's tools). Verdict: **valid; 0 differences**, the p-values and interval ends
equal as floating-point numbers. What it checked:
- the commit, the clone (unchanged but for the Python link), the engine bundle's hash, the draw table (regenerated from
  the plan's words), the gate (70 of 70 equal to November's saved games, by its own comparison);
- all 2,100 logs: each team has exactly 210 games, maps 1-35 x variations 29-34, each once; every row equals its log;
  no invalid reply or fallback; the one game that reached the 180 s limit (half-RR, map 26, variation 34) is counted
  as not won;
- 101 games replayed from the archives (10 a team, all six variations), with its own end-of-game check: 0 problems;
- the half teams' seats (their logs do not record which half each tank covers): by each tank's average column, and by
  re-playing 20 games with the registered players, all 20 equal line for line (a copy with one flipped fire press was
  caught);
- the rules on variations 29 and 34: all 5,320 "Held: not mine." answers have an enemy of the other set first in a
  line of fire and do not fire; all 2,783 "Teammate." answers of the harmful team have the teammate first in line;
- all 19 archives, every member: SHA-256 and size equal to the loose file (`outputs/attempt1/archives_sha256_independent_read.jsonl`).

One detail the plan's words leave open: the exact random call used to draw maps for the intervals. The report draws
one map at a time; drawing all at once moves a few interval ends by half a game to one game. No reading changes.

## Files

- `plan.md`: the registered plan. `practice/`: the practice games (exploratory), dry runs and the rehearsal.
- `tools/`, `jobs/job_a10.sh`: the code the run used (at 8620454).
- `outputs/attempt1/`: COMMIT.txt, SIZE.txt, tests.txt, variation_check.txt, draws.tsv, gate/ (rows, comparison,
  broken-copy check, PASSED), counted/ (rows.jsonl, each batch's play log and done mark), a10_report.txt and .json,
  the 19 log archives (`runs_*.tar.xz`), and the archive hashes from the independent read.
- The loose logs (`counted/runs/`, `gate/runs/`) are git-ignored; they are packed in the archives, which are in git
  and on Drive.

**Drive:** `remote:battle-city-bench-archive-2026-11/results/2026-12-13-team-positive-control/` (copied and checked
with `rclone check --one-way`, 0 differences, at 5:47 pm ET; recopied with this README).

## Added Mon 14 Dec 2026, about 11:05 pm ET (blind review; `results/2026-12-14-review-fixes`)

- **How often 105 paired games find the gain.** Re-drawing realistic runs from the 210 counted games (all four strict
  pairings were played on each), a run of 105 paired games finds C1's gain in 74% of runs (the plan's model), 66% with
  the maps redrawn too and 59% with fresh coins; 86-96% at 210. A resampling estimate. So "a gain that 420 games an arm
  detect clearly was missed at the usual size of 105 paired games" reads: at 105 paired games a run finds it about two
  times in three; the one run played missed it.
- **R1's interval from its own exact test** is +0.0 to +17.6 (it contains 0, as p 0.094 says), not +1.0 to +17.1. The
  other A10 intervals move by under 1 point and no reading changes (VI.121).
