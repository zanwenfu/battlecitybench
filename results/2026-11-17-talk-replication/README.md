# The talk test on new games: a replication on variations 7-8 (17 Nov 2026)

**Plan, fixed and pushed before any game:** `research_notes/talk_replication_plan_2026-11-17.md` (predictions PR1-PR3).
**The author's yes:** X1 of `research_notes/experiments_plan_2026-11-17.md` (17 Nov, about 1:30 AM ET). **Paid by:** the
author's Claude subscription; nothing billed (list-price equivalent $13.72). **Why:** the talk finding rested on 35 games of
one seed (held out on maps 13-35 only), and its wins comparison had about 20 points of resolution.

## What was played

- **Talk games (new):** two Claude Haiku 5.5 teammates with the channel (prompt 1.2-talk, unchanged), maps 1-35 x
  variations 7-8: 70 games. Exactly the talk test's settings: the Claude Code command line 2.1.325 in safe mode, no
  tools, every API-key variable removed, medium effort, 30 frames an answer, 180 s; the talk test's frozen code copy on
  the Duke cluster (its 32 game-code files equal the laptop's, checked).
- **Games without the channel:** the Haiku pair's games on the same maps and variations
  (`results/2026-11-15-haiku-team-power`, prompt v1.2 team rules, the same route, model and Claude Code version).
- **Order:** a free dry run (4 games with stand-ins, no token); a sample (map 1, both variations; 4:01-4:13 AM ET) read
  in full; batch 1 (maps 2-18, 34 games, 4:14-4:54 AM ET) and batch 2 (maps 19-35, 34 games, 4:56-5:40 AM ET), 12 games at
  once (the plan said 8; the earlier Haiku runs had held 11, and turn mode makes the speed irrelevant to results), each
  read before the next.

## Checks

- Every game with the talk test's own checker (`results/2026-11-14-talk-test/tools/batch_check.py`): the 1.2-talk
  rules word for word for both tanks; claude-haiku-5-5 only; no errors, no retries, 0 unusable answers of 17,238; every
  game replays exactly; a message with every answer but one (an empty message, which the rules allow) and TEAM TALK in
  every turn.
- Answers read in full in the sample and in four games of the batches: plans and messages as in the talk test (the
  tanks split the map, report positions, warn about lines of fire; now and then a tank signs with its teammate's name,
  as seen before).
- No copy of the subscription token and no personal or local path in any record. The token was on the cluster
  (private folder) only for these runs and was deleted after batch 2, with the deletion checked.
- The planned analysis (`tools/replication_report.py`, written and pushed before the results) recounted with a
  separate script that shares no code with it: the same shares, first-turn counts and wins.
- The analysis tool was first run on the first 36 games, as a test of the tool; nothing was decided from that look.

## Results (`outputs/replication_report.txt`)

Talk minus no talk on the 70 new games, paired by map and variation; 95% intervals from 10,000 resamples of the maps with
their variations.

| Measure | Talk | No talk | Difference | p |
|---|---|---|---|---|
| **PR1 standing still** (answers on the field) | 63.9% | 45.0% | **+18.9 points (+16.6 to +21.1)** | <0.0001 (label swap by map) |
| **PR2 nearer tank from the eagle** | 6.05 cells | 7.68 cells | **-1.63 cells (-2.32 to -0.96)** | <0.0001 (label swap by map) |
| PR3 standing still at the first turn | 24 of 140 | 21 of 140 | +2.1 points (-4.3 to +9.3) | 0.70 (sign-flip, exact) |
| Wins | 37 of 70 | 40 of 70 | -4.3 points (-12.9 to +4.3) | 0.55 (sign-flip, exact) |
| Team kills | 16.31 | 16.27 | +0.04 (-0.81 to +0.89) | |
| Hits on the teammate a game | 0.54 | 0.93 | -0.39 (-0.76 to -0.01) | |
| Same target above chance | +4.6 | +4.4 | +0.25 points (-3.5 to +4.3) | |

- Holm over PR1-PR3: PR1 <0.0001, PR2 0.0001, PR3 0.70.
- By variation: standing still 62.8% against 45.2% (variation 7), 65.0% against 44.8% (variation 8); wins 18 against 19,
  19 against 21.
- **All 105 games** (with the talk test's variation 6): wins 53 against 59, **-5.7 points (-14.3 to +2.9)**, p = 0.29;
  standing still +17.7 points (+15.7 to +19.7); team kills -0.10 (-0.71 to +0.50); hits on the teammate 0.56 against
  0.88 a game, -0.31 (-0.62 to -0.01); standing still at the first turn 35 against 26 of 210, +4.3 points (-1.0 to
  +9.5), p = 0.18.

## Predictions

- **PR1 held:** standing still rises with the channel on the new games, the interval well above zero; +18.9 is just above
  the guessed +10 to +18 (seed 6: +15.4 on all 35 maps, +14.3 on the held-out maps 13-35).
- **PR2 held:** the nearer tank keeps 1.6 cells closer to the eagle, inside the guessed 1 to 2.5 (seed 6, held out: 1.6).
- **PR3 failed:** the first-turn gap, +8.6 points on seed 6 (not clear after correction there), is +2.1 on the new games
  (-4.3 to +9.3); +4.3 over all 105 games, not clear.
- **Wins (two-sided, no direction predicted):** no detectable difference over 105 games; a loss of more than 15 points is
  ruled out (the 35-game interval reached -29).

## Plain conclusion

- The talk finding replicates on 70 new games: with the channel, each Haiku tank stands still on about 19 points more of
  its answers, and the nearer tank stays closer to the eagle.
- The channel's effect on wins is not detectable over 105 games, and any loss is at most about 15 points.
- The first-turn gap does not replicate, so the extra standing still cannot be said to start before any message is
  read; this weakens one of two supports for the rules text alone moving play (the other, the re-asked empty channel
  against no channel, +4.7, is planned but not clear after Holm).
- Not predicted, reported two-sided: talking tanks hit each other less (0.56 against 0.88 a game over 105 games), an
  interval that only just excludes zero.

## The planned family

The replication adds three planned tests and widens the talk wins test to all 105 games: 25 tests
(`results/2026-11-16-review2-checks`, updated 17 Nov). Holm keeps 8 (the two replicated tests join the six), and
Benjamini-Hochberg 13.

## Limits

- One model. These are new games on the same 35 maps (new variations), not new maps.
- The games without the channel were played a day or two earlier (14-15 Nov) through the same route, model and Claude
  Code version.

## Files

- `outputs/rep_runs.tar.xz`: the 70 games (sample, batch 1, batch 2), every turn; `outputs/rep_dry_runs.tar.xz`: the
  dry run's 4 stand-in games.
- `outputs/replication_report.txt`; `outputs/cluster_logs/`: the job logs, the sweeps' summaries and the checker's
  output for each batch.
- `tools/replication_report.py`; `jobs/`: the job scripts as run.
