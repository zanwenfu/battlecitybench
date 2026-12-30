# A fairer scripted positive control for team wins: with no blind spot, a priority split gains at most about 2 to 11 points, and a link to the reference's weakness is not confirmed (practice Mon 14 Dec 2026, about 11:30 pm ET; counted runs Tue 15 Dec, 9:50 am and 8:52 pm ET)

Free: scripted players only, no model, on the laptop (`nice -n 10`, one game at a time). Fix 4 of the blind review
(`research_notes/blind_review_2026-12-14.md`; the author's yes to the five free fixes, about 10:52 pm ET).

**Status: done.** The plan was committed and pushed before any practice game; practice was played; by the plan's own
rule no candidate qualified. The author then chose (Tue 15 Dec, about 9:35 am ET, "yes to all") to play a counted bound
for one candidate, `pr`. Amendment 2 (the games, the test, the readings and a prediction) was committed and pushed
before any counted game; the 1,050 counted games were played on fresh variations 43-48. **Result: no gain. Matched
minus doubled is -1.2 points (exact-test 95% interval -4.1 to +1.9; p 0.55), so among teams that win about half their
games, this priority split gains at most about 2 points.** Section "The counted bound" below.

**Amendment 3 (Tue 15 Dec, 8:52 pm ET): the room for coordination.** After the second blind review, `pf` and `pfs`
were counted the same way, and a planned test asked whether the gain grows with how weak the doubled reference is
(3,570 games on fresh variations 49-54; plan committed before any of them). **The bounds are wider than `pr`'s: at most
10.7 points for `pf` (+4.8) and 10.1 for `pfs` (+5.2); neither gain is found after Holm's adjustment. The trend is not
found: +1.09 points of gain per 10 points of shortfall (-0.69 to +2.88; p 0.23).** So the "at most about 2 points"
holds for `pr` on variations 43-48 only. Section "Amendment 3" below.

## The question

A10 (`results/2026-12-13-team-positive-control`) found that team wins catch a role split built so that coordination
should pay (+10.2 points, 420 games an arm). Both blind reviewers objected: its teams win rarely (4.5% and 14.8%), its
split was the best of five, and its reference team is weakened by design (half the enemies are nobody's job). They asked
for a control where coordination should pay, both teams win about half their games, and the reference is not weakened.

## What was built (`plan.md`, `tools/fc_teams.py`)

Three ways to give each tank a **priority** for one set of enemies without ever giving it a blind spot. Each tank is
November's heeding script; it never holds fire for an enemy, and turns to the other set when its own set gives it
nothing to do. As in A10, matched pairings (the tanks prefer different sets) are compared with doubled pairings (both
prefer the same set), so both arms use the same players.
- `pr`: where it drives prefers its own set when a firing spot for its own set is listed (changes 8-9% of answers).
- `pf`: the same, whenever its own set is on the field (about 23%).
- `pfs`: `pf`, and it also does not see the other set's clear shots while its own set is on the field (about 30%).

**The rule, fixed before practice:** a candidate goes to the counted run only if, in practice, both arms win 30-70% of
their games, the doubled arm wins no fewer than the heeding team minus 10 points, and the built-in gain is above 0 with
exact p below 0.05. Practice used variations 40-42; 43-48 were kept for the counted run. A10's variation check found no
earlier game on 40-48.

## Practice results (exploratory; 105 games a pairing; `practice/report.json`)

The heeding team won 56 of 105 (53.3%).

| Candidate | Matched arm | Doubled arm | Built-in gain, points (exact-test 95% interval) | Exact p | Qualifies |
|---|---|---|---|---|---|
| pr | 55.7% | 51.9% | +3.8 (-3.5 to +11.1) | 0.37 | no: no clear gain |
| pf | 50.0% | 53.3% | -3.3 (-11.9 to +5.2) | 0.51 | no: no clear gain |
| pfs | 41.4% | 36.7% | +4.8 (-2.2 to +11.7) | 0.22 | no: no clear gain, and the reference is 16.6 points below the heeding team |

All 1,365 practice games replayed exactly, and the heeding team on variation 6 matched A10's identity-gate games in
all 35.

**What this means.** When neither tank has a blind spot, the teams do win about half their games and the reference is
not weakened, but splitting the work gains nothing clear: the three gains range from -3.3 to +4.8 points, with intervals
that run from about -12 to +12. Set beside A10's practice splits (same kind of design, `../2026-12-13-team-positive-control/plan.md`
section 3.2), the gain grows with how much the doubled reference is weakened:

| Split (practice) | Doubled arm, points below the heeding team | Built-in gain, points |
|---|---|---|
| pf (here) | 0.0 | -3.3 |
| pr (here) | 1.4 | +3.8 |
| pfs (here) | 16.6 | +4.8 |
| soft halves (A10) | 26.7 | +3.3 |
| soft letters (A10) | 38.1 | +9.5 |
| strict halves (A10) | 42.4 | +7.6 |
| strict letters, firing on dodges (A10) | 44.8 | +8.1 |
| strict letters (A10, chosen) | 53.8 | +11.4 |

This is a description across eight designs chosen at different times (exploratory, no test): clear gains of about 8 to
11 points appear only where the reference loses 38 or more points against the intact team. So in this game, with these
scripted players, a role split pays clearly only against a reference with a blind spot. That supports the reviewers'
reading of A10 (the gain comes from the reference's blind spot) and suggests a plain explanation for S4's nulls: among
teams that already cover every enemy, there may be little gain left for coordination to show.

## The counted bound for `pr` (Amendment 2; 1,050 games on variations 43-48; `counted/report.json`)

**Why it was played.** No candidate qualified in practice, so the plan's own rule played no counted game. The author
chose (Tue 15 Dec, about 9:35 am ET) to play one candidate anyway, to say how large a priority split's gain can be among
teams that win about half their games. The candidate is `pr`, the priority that changes the fewest of the heeding
script's answers. Amendment 2 fixed the games, the test, the readings and a prediction, and was committed and pushed
before any counted game. A fresh variation check (Tue 15 Dec, 9:37 am ET) found no earlier game on variations 43-48.

**The games.** The heeding team and pr's four pairings, each on maps 1-35 x variations 43-48 (210 games a team),
played Tue 15 Dec 9:39-9:49 am ET in three batches of two variations, one game at a time. All 1,050 games replayed
exactly. They used about 16 minutes of one core (946 s). In pr's games the priority changed what a tank read on 10.9%
of its answers.

| Team | Wins of 210 | Win rate |
|---|---|---|
| heed (intact team) | 108 | 51.4% |
| pr-AB (matched) | 92 | 43.8% |
| pr-BA (matched) | 104 | 49.5% |
| pr-AA (doubled) | 101 | 48.1% |
| pr-BB (doubled) | 100 | 47.6% |

So the matched arm won 46.7% of its 420 games and the doubled arm 47.9%: both near half, as the design intended.

| Measure | Points (exact-test 95% interval) | Exact p | Map-resampling interval | Reading |
|---|---|---|---|---|
| F1, the test: matched minus doubled, 420 games against 420 | -1.2 (-4.1 to +1.9) | 0.55 | -4.0 to +1.9 | (b) small: at most +1.9 points |
| F2 (secondary): matched minus heed | -4.8 (-10.7 to +1.1) | 0.13 | -10.5 to +0.7 | no clear difference |
| F3 (secondary): doubled minus heed | -3.6 (-9.3 to +2.0) | 0.24 | -9.0 to +1.7 | not weakened (inside -10 to +10) |

A realistic run of 105 paired games would find a gain in 0.4% of resampled runs (a resampling estimate).

**Against the prediction.** Amendment 2 predicted no clear gain, an estimate between -2 and +5 points, and an
interval top below +12.4 points: all three held. It guessed the top at about +5 to +9; it came out at +1.9, a tighter
bound than expected. The predictions for F2 (within 5 points of the heeding team: -4.8) and F3 (not weakened) held.

**A check that was not planned (`counted/check.json`).** The test treats each map as one unit. Treating each game as
its own unit instead gives -1.2 points (-5.1 to +2.7; p 0.64). The by-map interval is narrower partly because on these
maps the games' gains happened to cancel within maps; random signs give so little spread about 6% of the time. Either
way, the gain is at most about 2 to 3 points.

**What this means.** In the plan's words (reading b): among teams that win about half their games, a priority split's
gain is small, at most 1.9 points. A10's split, whose reference team leaves half the enemies unhunted, gained +10.2
points (exact-test interval +5.0 to +15.4). The two intervals do not overlap; this is a description, not a test, since
the designs and variations differ. So in this game, with these scripted players, team wins show a clear gain from
splitting the work only when the reference team has a blind spot. Among teams that already hunt every enemy, a
priority split adds at most about 2 to 3 points, too little for a few hundred games to find. That fits S4's nulls: there
may be little room left for coordination to show in team wins.

**Updated by Amendment 3 (below).** The 2-point bound holds for `pr` on variations 43-48 only. On fresh variations `pf`
and `pfs` reach about 11 points, and `pr` itself gained +8.6 points on variations 49-50.

## Amendment 3: the room for coordination (Tue 15 Dec 2026; 3,570 games on fresh variations 49-54; `room/`)

**Why it was played.** The second blind review (`research_notes/blind_review_2026-12-15.md`, points 1 and 2) said the
team nulls may describe the game rather than the score: if a split with no blind spot gains nothing, Battle City may
leave little room for coordination to pay. It also said the counted bound covered only the mildest split, `pr`. The
author approved two fixes (Tue 15 Dec, between 7:39 and 7:56 pm ET, "yes to all"): count `pf` and `pfs` the way `pr` was
counted, and test on fresh games whether the built-in gain grows with how weak the doubled reference is. Amendment 3 in
`plan.md` fixed the games, the tests, the readings and a prediction. It was committed and pushed at 8:18 pm ET, before
any counted game.

**The games.** Played Tue 15 Dec, 8:19-8:51 pm ET, in seven batches, one game at a time at `nice -n 10` on the laptop
(about 32 minutes; 55 core-minutes). For the bounds: the heeding team and the four pairings of `pf` and of `pfs` on
maps 1-35 x variations 49-54, 210 games a team. For the trend: the four pairings of `pr` and of A10's five practice
splits on variations 49-50, 70 games a team (cut to two variations to keep the run near 30 minutes). All 3,570 games
replayed exactly, none is missing or doubled, and each batch's rows were read before the next. One game (a doubled
strict-halves pairing) reached the 180 s limit with 19 of 20 enemies destroyed; it counts as not won.

**How the run was checked.** Before any counted game, the players were shown to be unchanged (61 rows and 40 logs equal
to earlier games) and no earlier game used variations 49-54. The play gate, the replay check, the report and the
recheck were each broken on purpose, and each caught the break (`room/*broken_on_purpose*.txt`). After the run, a
recheck that imports none of the report's code agreed on all 63 numbers it recomputes (`room/recheck.txt`). Every row
equals its log's own summary, and 72 logs drawn at random replay exactly again from the archive
(`room/archive_check.txt`).

### The bounds for `pf` and `pfs` (computed as `pr`'s; `room/report.json`)

| Split | Matched arm | Doubled arm | Heeding team | F1: matched minus doubled, points (exact-test 95% interval) | p (Holm) | Reading |
|---|---|---|---|---|---|---|
| `pr` (Amendment 2, variations 43-48) | 46.7% | 47.9% | 51.4% | -1.2 (-4.1 to +1.9) | 0.55 | (b) at most 1.9 |
| `pf` (49-54) | 53.1% | 48.3% | 51.0% | +4.8 (-1.1 to +10.7) | 0.13 (0.13) | (b) at most 10.7 |
| `pfs` (49-54) | 37.9% | 32.6% | 51.0% | +5.2 (+0.5 to +10.1) | 0.049 (0.097) | (b) at most 10.1 |

Each arm is 420 games and the heeding team 210. Before Holm's adjustment, `pfs`'s interval lies just above 0; after
it, p is 0.097, so by the plan's rule its gain is not found. Secondary, unadjusted: for `pf`, matched minus heed is
+2.1 (-4.6 to +8.9) and doubled minus heed -2.6 (-11.5 to +6.3); for `pfs`, -13.1 (-20.3 to -5.8) and -18.3 (-26.8 to
-9.9), so `pfs`'s reference is weakened. A realistic run of 105 paired games would find F1 in 5.6% (`pf`) and 8.3%
(`pfs`) of resampled runs.

### The trend test (the planned primary test)

Each design's x is how many points fewer its doubled pairings won than the heeding team in practice; it was fixed
before the counted games. The test asks whether the counted gains rise with x.

| Design | x (practice) | Counted games a pairing | Doubled arm below heed on the same games, points | Built-in gain, points (exact-test 95% interval) |
|---|---|---|---|---|
| `pf` | 0 | 210 | 2.6 | +4.8 (-1.1 to +10.7) |
| `pr` | 1 | 70 | 6.4 | +8.6 (0.0 to +17.3) |
| `pfs` | 17 | 210 | 18.3 | +5.2 (+0.5 to +10.1) |
| `half` (soft halves) | 27 | 70 | 16.4 | +2.1 (-7.5 to +11.7) |
| `par` (soft letters) | 38 | 70 | 21.4 | 0.0 (-9.6 to +9.7) |
| `sh` (strict halves) | 42 | 70 | 35.7 | +14.3 (+7.4 to +21.4) |
| `sdp` (strict letters, firing on dodges) | 45 | 70 | 44.3 | +14.3 (+4.8 to +23.6) |
| `sp` (strict letters) | 54 | 70 | 48.6 | +11.4 (+3.9 to +19.1) |

The slope of the gain on x is **+1.09 points per 10 points of shortfall (exact-test interval -0.69 to +2.88; p 0.23;
map-resampling interval -0.55 to +2.80)**. On the practice games it was +1.97 (p 0.015). **Reading (c), not found:**
fresh games do not confirm, at this size, that the gain grows with the reference's weakness, so the README's
eight-design table stays exploratory. The planned chance of finding the practice slope at this size was about 57%.

**The room, in the plan's sentence.** The trend is not found, so only the first half is said: in this game a split with
no blind spot gains at most about 11 points (the largest top of the three bounds, `pf`'s +10.7). `pr`'s 1.9 is the
tightest of the three bounds, not the bound for priority splits in general.

### Against the prediction

- **Held:** neither `pf` nor `pfs` found, both tops below +12.4; `pfs`'s estimate (+5.2) inside -2 to +7; `pfs`'s
  reference weakened (doubled minus heed -18.3, predicted 10 to 20 below) and its matched arm 13.1 points below heed
  (predicted 5 to 15); `pf`'s matched arm within 5 points of heed (+2.1); the doubled arms of `par`, `sh`, `sdp` and
  `sp` at least 20 points below heed.
- **Failed:** the trend was predicted found; its estimate (+1.09) fell inside the predicted +1.0 to +3.0, but p is
  0.23. `pf`'s estimate (+4.8, predicted -4 to +4) and its top (+10.7, guessed +3 to +7). `pf`'s reference "not
  weakened": the estimate is -2.6, but the interval reaches -11.5, past the -10 the reading allows. `pfs`'s top (+10.1,
  guessed +6 to +10). `half`'s doubled arm (16.4 points below heed, predicted at least 20).

### Not planned: a description (`room/pooled_not_planned.json`, `tools/fc_room_pooled.py`)

Three things appear in the numbers that the plan did not ask about. None is a test.
- **The gain moves with the variation.** `pr` gained between -2.9 and +1.4 points on each of variations 43-48, but
  +5.7 and +11.4 on 49 and 50. `pf` and `pfs` gained between -1.4 and +10.0 on each of 49-54. So a bound from six
  variations depends on which six were drawn, and the by-map interval does not include that spread.
- **Pooled, the three priority splits gain about 4 points.** Over all their counted games (`pr` 280 games a pairing
  on 43-50, `pf` and `pfs` 210 on 49-54; each split weighted equally) the gain is +3.8 points (+0.7 to +6.8; p 0.021).
  This pooling was chosen after the data.
- **The strict splits stand apart.** The three strict splits, whose tanks hold fire when an enemy of the other set is
  first in line, gained 11 to 14 points. The five designs without that rule gained 0 to 9, whatever their reference's
  shortfall. A10's counted run showed the same contrast (strict letters +10.2; soft halves -0.5).

### What this means

The reviewers asked whether Battle City leaves room for coordination to pay. The planned answer: a priority split with
no blind spot gains at most about 11 points here, and fresh games do not confirm that the gain tracks the reference's
weakness. Described after the data, the three priority splits together gain about 4 points (+0.7 to +6.8). So the
room is small but probably not zero: a few points, which a run of 105 paired games would almost never detect (5.6% and
8.3% of resampled runs). The earlier "at most about 2 points" holds only for `pr` on variations 43-48 and should not be
quoted as the bound for priority splits in general. Clear gains of 11 to 14 points appeared only for the strict splits,
whose tanks refuse to shoot half the enemies.

## Limits

- `pr` was counted on variations 43-48 and `pf` and `pfs` on 49-54; the gains move with the variation, so the three
  bounds are not directly comparable.
- The trend test had 70 games a pairing for six of its eight designs (cut to keep the run near 30 minutes); its
  planned chance of finding the practice slope was about 57%.
- Three priority designs; other kinds of coordination (crossfire, covering a teammate, timing) were not built.
- Scripted players only; LLM teams may coordinate in other ways.
- The comparison across the eight splits mixes practice games from two dates and variations; it is a description.

## The author's decision (recorded)

The README offered two options after practice: report as is, or play a counted bound for `pr`. The author chose the
counted bound (Tue 15 Dec, about 9:35 am ET, "yes to all"); it is reported above.

## Files

- `plan.md`: the plan (committed before practice), Amendment 1 (the practice result and the rule's verdict) and
  Amendment 2 (the counted bound, committed before any counted game).
- `tools/fc_teams.py` (the players), `tools/fc_report.py` (the report: `practice`, `counted`, and the unplanned
  `check` added after the counted report).
- `practice/rows.jsonl`, `practice/report.json`, `practice/runs_practice.tar.xz` (1,365 logs),
  `practice/archives_sha256.txt`.
- `counted/rows.jsonl`, `counted/report.json`, `counted/check.json`, `counted/runs_counted.tar.xz` (1,050 logs),
  `counted/archives_sha256.txt`, `counted/variation_check.txt`, `counted/play_log.txt` (the three batches' output).
- `dry_run/`: the code check on variation 6 (rows and `runs_dry_run.tar.xz`).
- `room/` (Amendment 3): `rows.jsonl`, `report.json` (`tools/fc_room.py report`), `report_stdout.txt`,
  `recheck.txt` (`tools/fc_room_recheck.py`), `archive_check.txt`, `runs_room.tar.xz` (3,570 logs) and
  `archives_sha256.txt`, `play_log.txt` (the seven batches), `variation_check.txt`, the four
  `*broken_on_purpose*.txt` checks, `practice_trend.json`, `pooled_not_planned.json` (`tools/fc_room_pooled.py`), and
  `dry_run/` (the identity games). `tools/fc_teams.py` now also plays A10's five splits with A10's player code;
  `tools/fc_report.py counted` now takes the variations (pr's report is unchanged).
- Draft: `paper/draft.md` VI.124 (practice), VI.125 (the counted bound) and VI.127 (Amendment 3).
