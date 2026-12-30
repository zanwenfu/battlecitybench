# The Haiku team test with enough games: 105 paired games against the script team (plan, 15 Nov 2026, 7:20 PM ET, before any game)

## Why

- **The team built to coordinate** (`results/2026-11-15-positive-control`) showed that coordination can pay in this
  game, and that team outcomes see it with about 105 paired games: one search planning both tanks won 12.4 points more
  often. On 35 games, the gain shows only about one time in five.
- **The Haiku team test used 35 games,** so it cannot rule out a gain of that size.
- **The author's "yes"** (15 Nov evening) is to:
  - 70 more Haiku-pair games, variations 7-8, on the author's Claude subscription;
  - the script team on the same games (free);
  - small batches, each checked before the next;
  - the token on the cluster only for the runs.

## Games

- **The Haiku pair:**
  - exactly the talk test's no-talk arm (`results/2026-11-14-talk-test`): two Claude Haiku 5.5 teammates, prompt v1.2
    team rules, turn mode, 30 frames an answer, 180 s, medium effort;
  - the provider claude-cli (Claude Code in safe mode, no tools, every API-key variable removed);
  - the same code folder on the cluster.
  - Variation 6 is the talk test's no-talk arm (35 games, played). Variations 7-8 are new: 70 games.
  - **Cost:** about $0.16 a game at list price, about $11 in all. Nothing is billed.
  - **Stop rule:** if a batch's usage at list price passes 1.5 times its estimate, stop and report.
- **The heeding script team** (`results/2026-11-14-team-fixes`): the careful hint follower that holds fire when its
  teammate is named first in its line.
  - Variation 6: the 14 Nov games.
  - Variations 7-8: new, the same tool with the variation passed in, in the same cluster code folder. No model.
- **Order:**
  1. The script team's 70 games, then a check that they replay exactly.
  2. Haiku: a sample of 2 games (maps 1-2, variation 7), read in full, checking:
     - replay;
     - the v1.2 team rules word for word (the same system text as the talk test's no-talk games);
     - every answer from claude-haiku-5-5, with no errors or retries;
     - no token or personal path in the records;
     - usage.
  3. Batch A: maps 3-35, variation 7 (33 games), read.
  4. Batch B: maps 1-35, variation 8 (35 games), read.
- **The token:** copied from the author's laptop file to a private folder on the cluster (folder 700, file 600) just
  before the sample. It is never printed, and it is deleted when the last batch ends, with the deletion checked.

## Measures

The Haiku pair minus the heeding team, paired by map and variation: 105 pairs. The maps are resampled with their
variations (10,000 draws, seed 1).
- **Primary:**
  - wins (points);
  - the win ratio (a win beats a loss; two wins, the faster; two losses, more kills, then the later end).
- **Secondary:**
  - team kills;
  - gain over alone in kills: (Haiku pair - Haiku alone) - (script team - careful script alone), using each map and
    variation's solo game;
  - the same gain in wins;
  - seconds to clear;
  - base lost;
  - both tanks out;
  - lives lost;
  - hits on the teammate;
  - same target above chance;
  - staying put.
- **The yardstick:** the coordinated planner's gain over its own separate version, +12.4 points of wins and +0.30 on the
  win ratio.

## Predictions (mine, before any game)

- PH1. Wins, Haiku pair minus the heeding team: within 10 points either way, with an interval including 0.
- PH2. The upper end of that interval is below +12.4. The data rule out a gain as large as the planner's.
- PH3. The win ratio's interval includes 0, and its upper end is below +0.30.
- PH4. The gain over alone in kills: within 1.5 kills either way, with an interval including 0 and an upper end below
  +2.5.
- PH5. The Haiku pair loses its base less often than the heeding team, with an interval excluding 0, and both its tanks
  run out of lives more often.
- PH6. On variations 7-8, each team wins 40-60% of its games.

## What it changes in the paper (decided now)

- **If the upper end of the wins interval is below +12.4:** a second Haiku shows no coordination gain over a script that
  cannot coordinate, and the data rule out a gain as large as a planner built to coordinate achieves.
- **If the interval reaches +12.4:** even 105 games cannot rule out a gain of that size for Haiku. The paper says so.
- **If the Haiku pair is clearly better on wins:** the paper reports it, and the gain over alone tells skill from
  teamwork.

## Limits

- One model.
- The Haiku pair ran through the subscription route, and Haiku alone through the API. On variation 6 the two routes
  matched on score and on play.
- One game a map and variation.
