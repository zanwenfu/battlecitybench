# Plan: the talk test on two more seeds, a replication on new games (17 Nov 2026)

**Why:** the experiments plan (`research_notes/experiments_plan_2026-11-17.md`, X1). The talk finding rests on 35 games of
one seed (held out on maps 13-35). The author's yes: 17 Nov about 1:30 AM ET ("yes we can run luna", choosing the plan with
the one-Haiku test and this replication). Paid by the author's Claude subscription (nothing billed); runs after the
subscription's 3:40 AM ET reset.

## Design

- **Games:** two Claude Haiku 5.5 teammates with the channel (prompt 1.2-talk, unchanged), maps 1-35 x variations 7 and 8:
  70 new games. Exactly the talk test's settings: provider claude-cli, Claude Code 2.1.325, medium effort, 30 frames an
  answer, 180 s, the talk test's frozen code copy on the Duke cluster (`talk-2026-11-14`).
- **Comparison:** the games without the channel on the same maps and variations already exist: the Haiku pair's games of
  the paper's teams section (`results/2026-11-15-haiku-team-power`, prompt v1.2 team rules, the same route, model and
  Claude Code version). With seed 6 the talk test grows to 105 paired games.
- **Stages:** a free dry run (stand-ins, no token); a sample (map 1, both variations: 2 games) read in full; batch 1 (maps
  2-18, 34 games) and batch 2 (maps 19-35, 34 games), each read before the next. 8 games at once. Each game checked with the
  talk test's checker (rules word for word, Haiku only, no errors, exact replay, no token text in the records).

## Measures and predictions (fixed before any game)

Talk minus no talk, paired by map and variation; 95% intervals from 10,000 resamples of the maps with their variations;
exact sign-flip tests by map.

- **PR1 (primary): standing still** (the share of answers on the field that leave the tank where it is): on the 70 new
  games, positive with the interval above zero. Guess +10 to +18 points (seed 6: +15.4).
- **PR2: the nearer tank's distance from the eagle:** smaller with the channel, interval below zero. Guess -1 to -2.5 cells.
- **PR3: standing still at the first turn:** positive (seed 6: +8.6 points; not clear after correction there).
- **Wins, team kills, same target above independence, friendly hits:** reported two-sided, no direction predicted.
- **Over all 105 games:** wins with about 12 points of resolution; whether talk costs wins is read from the interval.

**What would change the paper:** PR1 holding makes the talk finding replicated on new games, not only held out; the
105-game wins interval replaces the 35-game one. PR1 failing would be reported as such and the talk claims narrowed to
seed 6.

**Limits stated in advance:** one model; the no-talk games were played a day earlier than these; variations 7 and 8 share
maps with seed 6, so this is new games on the same maps, not new maps.
