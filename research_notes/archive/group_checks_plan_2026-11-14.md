# Four more free checks for the group part: the plan, fixed before the data (14 Nov 2026, about 7:00 pm ET)

Free: no model is called; saved games only. The author's yes (14 Nov, about 6:50 pm ET) to the four free checks of the
fifth workshop reading (`research_notes/blind_review_2026-11-14d_workshop.md`). The commit that adds this file holds the
code (`results/2026-11-14-group-checks/tools/`) and no result. No paper text is written.

## What had been seen before this file

- Team kills and alone kills on maps 1-35, variation 6, for Haiku, Jev, the game's AI and three script teams
  (`results/2026-11-14-team-fixes`); the AI alone kills 15.1 of 20, its pair 18.9.
- Split-half agreement of the ranking against model answers (`results/2026-11-13-format-reliability`): free-for-all 62%,
  72%, 82%, 88% at 1,000, 2,000, 4,000, 6,000 answers; one-on-one 35%, 61%, 80%, 87%, with games drawn at random.
- Same-target turns in the team games (`results/2026-11-14-group-additions`, `results/2026-11-14-team-fixes`).
- Never: an independence prediction under the 20-enemy cap; a balanced one-on-one schedule; reliability per dollar;
  what happens to an enemy both teammates go for.

## 1. A team baseline that respects the 20-enemy cap (`tools/cap_baseline.py`)

Two players that hunt independently, each killing a share a/20 of the enemies when alone (a = kills alone on that map),
together kill 20 x (1 - (1 - a/20)^2) if each enemy escapes both independently. Per map, observed team kills minus this
prediction; and the share of the enemies left by one player that the second one adds: (team - alone) / (20 - alone).
For Haiku x2, Jev x2, the game's AI x2 and the three script teams. Intervals: maps resampled (10,000 draws, seed 1).
- **Guess G1:** every team's kills are within 1.5 a game of the independent-hunters prediction.

## 2. Ranking stability against answers and dollars, with a balanced one-on-one schedule (`tools/rank_curves.py`)

- As before: two disjoint sets of games; the share of the 21 pairs of players ordered the same way in both (a pair not
  decided in a set counts as not agreeing); 2,000 draws.
- **Balanced one-on-one:** each set takes k games from every one of the 21 pairs (k = 1, 2, 4, 6, 10), so every pair is
  played equally in both sets.
- **Dollars:** each model's logged price per answer, from the saved logs of each format, times the answers it gave.
- **Guess G2:** at k = 1 (about 840 answers), the balanced one-on-one schedule agrees on at least 50% of pairs, still
  below the free-for-all's 62% at 1,000 answers.
- **Guess G3:** per dollar, the free-for-all is at least as reliable as the balanced one-on-one schedule at every budget
  where both can be measured.

## 3. Two tanks on one enemy (`tools/two_on_one.py`)

Team games (Haiku x2, Jev x2, careful and heeding script teams). For every turn and every enemy that at least one
teammate goes for (`group_text.target`): is that enemy gone from ENEMIES ON THE FIELD within the next two answers (1 s;
enemy letters are never reused, so gone means destroyed)? Compared between enemies both teammates go for and enemies only
one goes for. Interval: maps resampled.
- **Guess G4:** for every team, an enemy both go for is destroyed within 1 s at least 5 points more often than one only
  one goes for.

## 4. One table of the group measures (`outputs/group_table.md`)

Assembled from this folder and the earlier ones: per team or format, the measure, the reference, the result.

## What the outcomes will mean

- G1 holds: "two players add up as independent hunters, once the 20-enemy cap is taken into account". If a team is
  clearly above the prediction, that is a sign of play together; clearly below, of getting in each other's way.
- G2 and G3 hold: the free-for-all's advantage at small budgets survives a fair one-on-one schedule and holds per dollar.
  If G2 fails upward, the earlier gap was mostly the unbalanced draw.
- G4 holds: two tanks on one enemy kill it faster, so converging on the same target is not pure waste.
- All guesses are reported. The measures are not changed after this commit. A bug found in the code is fixed and both
  results are reported.
