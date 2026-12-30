# In the free-for-all, whom do the players go for: the nearest tank, the leader, or the one closest to elimination? The plan, fixed before the run (13 Nov 2026, 8:38 PM ET)

Free: the 35 saved free-for-all games re-read; no replay, no model. For the workshop, whose call asks what to measure
in groups of agents beyond end-task success. My choice of question. The commit that adds this file holds the code
(`results/2026-11-13-ffa-targets/tools/ffa_targets.py`) and no result.

## Why

Each player's text shows THE SCORE (every tank's kills and deaths) and every tank's spare lives, but not which model is
which tank. So a player could single out the leader, or finish off a tank about to be eliminated, or simply shoot the
nearest. Which it does is a measure of strategic play among several agents that no score shows.

## What had been seen

Kills and lost lives of these games sorted by what the text showed (`results/2026-11-12-heldout`); plan words were
counted once on 9 Nov (`results/2026-11-09-opponents-plans`, not read for this). Never: which target a player picks
when it is offered more than one.

## The moments and the choice

A moment: an answer whose text offers two or more different enemy tanks as targets, either as a clear shot in LINES OF
FIRE or as a spot in WHERE TO SHOOT FROM. The player chose tank t if the answer fires in place the way LINES OF FIRE
shows t, or drives to the spot listed for t (same way, within half a cell, same facing). Answers that choose none of
the offered tanks are left out (counted).
- Nearest: a clear shot in a line counts as nearer than any spot; among lines, fewer cells; among spots, fewer frames
  to get there.
- Leader: the offered tank with the most kills on THE SCORE (a tie at the top: no leader).
- Closest to elimination: the offered tank with the fewest spare lives (a tie: none).

## Measures (95% intervals, the 35 games resampled, 10,000 draws, seed 1)

- **C1.** The share of moments in which the nearest offered tank is chosen, against chance (the mean of 1/number
  offered).
- **C2 (the test for the leader).** Among moments where the leader is not the nearest, the share in which the leader is
  chosen, against chance.
- **C3.** The same for the tank closest to elimination.
- By player, and the share of plans that mention the score or the leader (words: lead, leader, leading, score, most
  kills, ahead).

## My guesses, written now

- N1. The nearest is chosen at least 20 points above chance.
- N2. The leader is not chosen above chance once proximity is set aside (C2's interval includes chance).
- N3. The same for the tank closest to elimination.

## Limits known now

35 games; moments with two or more targets may be few; the rule for "chose" is mine; the score is one line of a long
text; the players cannot tell which model a tank is.
