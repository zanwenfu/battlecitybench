# Which format tells models apart with fewer model answers: one-on-one games or the seven-player free-for-all? The plan, fixed before the run (13 Nov 2026, 8:35 PM ET)

Free: saved results re-read; no replay, no model. For the workshop (the author, 13 Nov: "yes we are still submitting to
the workshop, but we are not ready to start writing yet"), whose call asks how to measure groups of agents
"reproducibly and comparably". My choice of question. The commit that adds this file holds the code
(`results/2026-11-13-format-reliability/tools/format_reliability.py`) and no result.

## What is known already

- The duel order over all 1,470 duels, and how many duels each pairing needs (`results/2026-11-12-how-many-games`).
- The free-for-all kills a game per player over 35 games (Sol 4.03, Opus 3.51, Sonnet 2.86, Luna 2.80, Haiku 2.26, GLM
  1.97, Jev 1.46; `results/2026-11-12-heldout`).
- The answers spent, counted today: 59,358 in the duels, 12,259 in the free-for-all.
- Never: how stable the free-for-all order is, or how the two formats compare for the same number of model answers.

## The measure: split-half agreement at an equal number of answers

For a budget of B model answers: draw games at random without replacement until a first set holds at least B answers,
then a second, disjoint set the same way. In each set, the order of every one of the 21 pairs of players:
- free-for-all: which of the two made more kills a game over the set's games (equal: undecided);
- duels: which won more of their duels against each other in the set (equal or no duel between them: undecided).
Agreement = the share of the 21 pairs ordered the same way in both sets (undecided in either counts as not agreeing);
also the share decided in both. B = 1,000, 2,000, 4,000 and 6,000 answers (the free-for-all has room for two disjoint
sets of about 6,000); 2,000 draws each, seed 1. Also: the two formats' full-data orders, and the pairs on which they
agree.

## My guesses, written now

- H1. At every budget the duels' two halves agree on more pairs than the free-for-all's.
- H2. The free-for-all's full-data order agrees with the duels' on at least 17 of the 21 pairs.

## Limits known now

Answers are the unit of cost; a model's answers cost different amounts of money. The free-for-all has one game a map
and 35 games, so its full-data order is itself uncertain. Kills in a free-for-all depend on who else is near.
