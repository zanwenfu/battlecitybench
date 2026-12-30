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

### Amendment 1 (Mon 14 Dec 2026, about 11:30 pm ET): practice played; no candidate is eligible, so no counted game

Practice was played as section 4 says, after this plan's commit: 1,365 games on maps 1-35 x variations 40-42, Mon 14 Dec
about 11:13-11:27 pm ET, one game at a time at `nice -n 10`; every game replayed exactly. Rows `practice/rows.jsonl`,
logs `practice/runs_practice.tar.xz`, report `practice/report.json` (`tools/fc_report.py practice`).

| Candidate | Wins of 105: AB, BA, AA, BB | Matched / doubled | Built-in gain, points (exact-test interval) | Exact p | 1 near half | 2 not weakened | 3 gain |
|---|---|---|---|---|---|---|---|
| pr | 55, 62, 59, 50 | 55.7% / 51.9% | +3.8 (-3.5 to +11.1) | 0.37 | yes | yes | no |
| pf | 56, 49, 55, 57 | 50.0% / 53.3% | -3.3 (-11.9 to +5.2) | 0.51 | yes | yes | no |
| pfs | 41, 46, 42, 35 | 41.4% / 36.7% | +4.8 (-2.2 to +11.7) | 0.22 | yes | no (16.6 points below heed) | no |

The heeding team won 56 of 105 (53.3%). **By section 4's rule no candidate is eligible, so no counted game is
played**, and variations 43-48 stay unused. What happens next is the author's decision.

### Amendment 2 (Tue 15 Dec 2026, written 9:39 am ET, before any counted game): a counted bound for `pr`, by the author's decision

**Why there is a counted run after all.** Amendment 1 found no eligible candidate, so section 4's rule plays no counted
game. The author then chose (Tue 15 Dec, about 9:35 am ET, "yes to all") the README's option 2: play the counted games for
one candidate anyway, to say how large a priority split's gain can be among teams that win about half their games. So
this run is played by the author's decision, not by section 4's rule, and its result is a bound or a finding about `pr`,
not a positive control chosen by the rule.

**The candidate: `pr`**, the priority that changes the fewest answers of the heeding script (8-9%), so it is the one
closest to the intact team. It was named after practice (practice gain +3.8 points, interval -3.5 to +11.1, p 0.37).
Practice games are not pooled with the counted games; only the fresh variations below are quoted.

**The games (exactly section 5's list, nothing added):** the teams heed, pr-AB, pr-BA (matched), pr-AA and pr-BB
(doubled), each on maps 1-35 x variations 43-48: 5 teams x 210 = 1,050 games, played once each, one at a time, at
`nice -n 10` on the laptop, with `tools/fc_teams.py` and `tools/fc_report.py` exactly as committed (no code change).
Three batches of two variations (43-44, 45-46, 47-48); after each batch the per-team counts, the replay line and a few
rows are read before the next, and any replay problem stops the run before the report. Rows `counted/rows.jsonl`, logs
packed into `counted/runs_counted.tar.xz`, report `counted/report.json`.

**Checks already done today (before this amendment).** The variation check (A10's `variation_check.py`, run 9:37 am ET)
found no recorded game on variations 43-48 anywhere (`counted/variation_check.txt`). Nine dry-run games (heed, pr-AB and
pr-AA on variation 6, maps 1-3) were played again at 9:38 am ET and matched last night's rows in every field, so the
code and the engine are unchanged. They used 0.75 s of one core a game, so the 1,050 games need about 13 core-minutes;
if batch 1 projects more than about 20, the run stops and is reported instead.

**The measure and the test (section 5, unchanged).** F1, the built-in gain: (W_AB + W_BA - W_AA - W_BB) / 2 per game,
that is matched minus doubled, 420 games against 420. Each map's statistic is its sum over its six variations; the
test is the exact two-sided sign-flip test by map (all 2^35 flips), as in A10 and sections 4-5. The 95% interval comes
from inverting that same exact test (VI.121), with A3b's map-resampling interval beside it. Secondary, two-sided,
unadjusted: F2 (matched minus heed) and F3 (doubled minus heed; "not weakened" if its interval lies within -10 to +10
points); and the share of realistic 105-paired-game runs that would find F1 (a resampling estimate, fix 3's method).

**What the result will be called (section 5's readings, unchanged).** (a) **A detected gain** if p is below 0.05 and
the estimate is above 0. (b) **An upper bound** if not found and the interval's top is below +12.4 points (A10's margin,
13 games of 105): "Among teams that win about half their games, a priority split's gain is small: at most U points",
U being the interval's top. (c) Otherwise inconclusive. If the interval lies wholly below 0, it is also reported as a
detected loss.

**Prediction (written now).** F1 is not found: the estimate lies between -2 and +5 points and the interval's top is
below +12.4 points, about +5 to +9 (reading b). F3: the doubled arm is not weakened (its interval inside -10 to +10).
F2: the matched arm wins within 5 points of the heeding team.

### Amendment 3 (Tue 15 Dec 2026, written 8:18 pm ET, before any counted game): the room for coordination

**Why.** The second blind review (`research_notes/blind_review_2026-12-15.md`, points 1 and 2) says two things. First,
the team nulls may describe the game rather than the score: with no blind spot a priority split gains nothing
detectable, so Battle City may leave little room for coordination to pay. Second, the counted bound covers only the
mildest split, `pr`. The author approved the fix (Tue 15 Dec, between 7:39 and 7:56 pm ET, "yes to all"): (a) count `pf`
and `pfs` the way `pr` was counted, so the bound covers all three priority splits; (b) a planned test, fixed here before
any counted game, of whether the built-in gain grows with how weak the doubled reference team is. Together they measure
the room for a coordination gain in this game.

**The games.** Maps 1-35 on fresh variations 49-54, each game played once, one at a time, at `nice -n 10` on the
laptop, with `tools/fc_teams.py`. That tool now also plays A10's five practice splits through A10's own player code,
unchanged (the dry run below shows the players are the same).
- **Part A, the bounds:** heed and the four pairings of `pf` and of `pfs` on variations 49-54: 9 teams x 210 = 1,890
  games, as `pr`'s on 43-48.
- **Part B, the trend:** the four pairings of `pr` and of A10's five splits (`half` soft halves, `par` soft letters,
  `sh` strict halves, `sdp` strict letters that still fire on dodges and RIGHT NOW, `sp` strict letters) on variations
  49-50: 24 teams x 70 = 1,680 games. `pf` and `pfs` come from part A.
- **3,570 games in all, about 31 minutes** (pr's counted run took 0.0044 s a turn; practice games last 108-122 turns).
- **Cut for time, and what it costs.** The author asked for about 30 minutes of play. With every design on all six
  variations the run would take about 60 minutes, so part B's six designs get two variations (70 games a pairing) and
  `pf` and `pfs` six. A resampling of practice games gives the trend test about a 57% chance of finding the practice
  slope at these sizes (63% with three variations, 73% with six). The practice slope is itself probably too high, since
  A10's chosen split was the best of five. So a miss reads "not confirmed at this size", not "no trend".
- **Seven batches:** B1 heed and `pf` on 49-50; B2 `pfs` and `pr` on 49-50; B3 `half` and `par` on 49-50; B4 `sh` and
  `sdp` on 49-50; B5 `sp` on 49-50; B6 heed, `pf` and `pfs` on 51-52; B7 the same on 53-54. After each batch, before
  the next: the per-team counts, the replay line, and the rows themselves (results, kills, lives lost, game lengths).
  The run stops at the first surprise: a replay problem, a missing or doubled game, or a team whose win rate is more
  than 25 points from its own practice rate.
- Rows `room/rows.jsonl`, logs packed into `room/runs_room.tar.xz` with their sha256, report `room/report.json`
  (`tools/fc_room.py report`), independent recheck `room/recheck.txt` (`tools/fc_room_recheck.py`).

**Part A's measures (as Amendment 2, for `pf` and for `pfs` separately).** F1, the built-in gain, matched minus
doubled, 420 games against 420; F2, matched minus heed; F3, doubled minus heed; the share of realistic runs of 105
paired games that would find F1 (a resampling estimate). These are computed by `fc_report.counted`, the code that made
`pr`'s numbers; it now takes the variations as an argument and still gives `pr`'s report unchanged. Each test is the
exact two-sided sign-flip test by map. Each interval comes from inverting the same test, with A3b's map-resampling
interval beside it. **Holm's adjustment over the two F1 tests** (`pf` and `pfs`) decides reading (a). F2 and F3 are
secondary, two-sided and unadjusted.

**Part B's test, T (the one planned primary test of this amendment).**
- Each of the eight designs gets a fixed number x: how many points fewer its doubled pairings won than the heeding team
  in practice, rounded to whole points (the README's table): `pf` 0, `pr` 1, `pfs` 17, `half` 27, `par` 38, `sh` 42,
  `sdp` 45, `sp` 54. These come from practice games only. The shortfall measured on the counted games is not used,
  because it shares the doubled arm's games with the gain: their noise would push the slope up even with no real link.
- Each design's built-in gain on a map is the mean, over its counted variations (`pf` and `pfs` 49-54, the others
  49-50), of (W_XY + W_YX - W_XX - W_YY) / 2 per game, with XY = AB, or LR for the two half splits.
- The map's statistic is T_m = the sum over designs of (x - 28) x the design's gain on that map (28 is the mean of x).
  The estimate is the least-squares slope of the eight gains on x, given as **b10, points of built-in gain per 10
  points of the reference's shortfall**: b10 = 10 x sum of (x - 28) x gain / 2896.
- The test is the exact two-sided sign-flip test by map on T_m, counted over all 2^35 flips (`tools/fc_room.py`). The
  95% interval is the set of slopes the same test does not reject, searched every 0.01; the map-resampling interval
  (seed 20261215) is beside it.
- On the practice games (exploratory; the games the README's table came from), the same statistic is b10 = +1.97
  (exact-test interval +0.41 to +3.54; p 0.015; `room/practice_trend.json`).

**Readings, fixed now.**
- **T:** (a) found if p is below 0.05 and b10 above 0: "On fresh games, the built-in gain grows with how much the
  doubled reference is weakened: about b10 points of gain for each 10 points the reference loses against the intact
  team." (b) If p is below 0.05 and b10 below 0: the gain shrinks as the reference is weakened, against the README's
  pattern. (c) Otherwise not found: "fresh games do not confirm, at this size, that the gain grows with the reference's
  weakness"; the README's table stays exploratory.
- **Each bound (`pf`, `pfs`), as Amendment 2:** (a) a detected gain if the Holm p is below 0.05 and the estimate above
  0; (b) small if not found and the interval's top is below +12.4 points (A10's margin): "at most U points", U the top;
  (c) otherwise inconclusive. An interval wholly below 0 is also reported as a detected loss. F3 reads "not weakened"
  if its interval lies within -10 to +10.
- **The room, in one sentence** (filled in with the numbers): if T is (a) and each of `pr`, `pf` and `pfs` is (b): "In
  this game a split with no blind spot gains at most U points (the largest top of the three), and a clear gain appears
  only as the reference team is weakened, about b10 points for each 10 points it loses." If T is (c), only the first
  half is said. A split whose bound is (c) is named.

**Prediction (written now).**
- T: found (reading a), with b10 between +1.0 and +3.0.
- `pf`: F1 not found, estimate between -4 and +4, interval top below +12.4 (reading b), about +3 to +7. F3 not
  weakened. F2 within 5 points of the heeding team.
- `pfs`: F1 not found, estimate between -2 and +7, top below +12.4 (reading b), about +6 to +10. F3: its doubled arm
  wins 10 to 20 points fewer than the heeding team, so F3's interval is not inside -10 to +10 (practice: -16.7). F2
  5 to 15 points below the heeding team.
- In part B, the five A10 splits' doubled arms win at least 20 points fewer than the heeding team on the same games.

**Checks done before this amendment (the dry run, Tue 15 Dec, 8:03-8:16 pm ET; files in `room/`).**
- **The players are unchanged.** 21 games of heed, `pr`, `pf` and `pfs` on variation 6 (maps 1-3) equal last night's
  dry-run rows in every field. 40 games of A10's twenty split pairings, played through `fc_teams.py` on A10's practice
  variation 26 (maps 1-2), equal A10's practice rows in every field, and their logs equal A10's practice logs answer
  for answer (A10's `practice_replay.py same`). Rows and logs: `room/dry_run/`.
- **The variations are fresh.** A10's `variation_check.py` (8:09 pm) found no recorded game on 49-54 anywhere
  (`room/variation_check.txt`). Broken on purpose: asked about 43 (`pr`'s counted games), it found 401 records and said
  "do not launch" (`room/variation_check_broken_on_purpose_43.txt`).
- **The play gate** refused variation 43 when 49-54 were allowed, and an unknown team, before any game
  (`room/gate_broken_on_purpose.txt`).
- **The replay check** caught a changed move in both logs tried (100 and 64 problems). It caught a removed shot in 5 of
  8 tries; in the other 3 the shot changed nothing the log records at a turn's end (the next turn's press fired a few
  frames later), so the replay stays exact. That each press is the one the player chose is what the identity games
  show (`room/replay_broken_on_purpose.txt`).
- **The report and its recheck.** `tools/fc_room.py` and an independent recheck, `tools/fc_room_recheck.py` (it
  imports none of the report's code), were run on stand-in rows: practice games relabelled to 49-54, kept outside the
  repository so the variation check cannot mistake them for games. Every number agreed. The report refused a doubled
  game, a game with a replay problem and a missing game; the recheck caught two numbers changed in the report
  (`room/report_broken_on_purpose.txt`). The exact count over all 2^35 flips equals the repository's convolution test
  on the practice statistic (p 0.0151 both ways).
- **Time:** the 61 dry-run games took 0.43-0.52 s each. Nothing paid.
