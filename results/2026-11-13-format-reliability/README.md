# Which format tells models apart with fewer model answers: one-on-one games or the seven-player free-for-all? (13 Nov 2026, 8:36 PM ET)

Free: saved results re-read on the laptop (seconds); no model. For the workshop's question of measuring groups of
agents "reproducibly and comparably"; my choice of question. Plan, measure and two guesses fixed and pushed first
(`research_notes/format_reliability_plan_2026-11-13.md`). Output: `outputs/format_reliability.txt`; tool:
`tools/format_reliability.py`.

**What was done.** For a budget of B model answers, two disjoint random sets of games, each spending at least B
answers; in each set, the order of every pair of players (free-for-all: more kills a game; duels: more wins against
each other). Reliability = the share of the 21 pairs ordered the same way in both sets. 2,000 draws per budget.

## The answer: the free-for-all is at least as reliable per answer, and much more so on small budgets

| Model answers a set | Free-for-all: pairs agreeing (games a set) | Duels: pairs agreeing (games a set) |
|---|---|---|
| 1,000 | **62%** (3.4) | 35% (26) |
| 2,000 | **72%** (6.2) | 61% (51) |
| 4,000 | 82% (11.9) | 80% (100) |
| 6,000 | 88% (17.5) | 87% (150) |

- One free-for-all game (about 350 answers) compares all 21 pairs at once; a duel (about 40 answers) compares one. On
  a small budget most pairs have not met in the duels yet (decided in both halves: 41% of pairs at 1,000 answers,
  against 87% in the free-for-all).
- From about 4,000 answers the two formats are level.
- **The two formats agree on the order:** the free-for-all's 35 games order 20 of the 21 pairs as the 1,470 duels do;
  the one exception is Luna against Sonnet, a pair the duels themselves need about 40 games to separate.

**In one line: for ranking several models, one free-for-all with all of them gives the same order as a full round
robin of one-on-one games, for the same number of model answers or fewer.**

## My two guesses

| Guess | Outcome |
|---|---|
| H1. At every budget the duels are more reliable per answer | Wrong: the free-for-all is more reliable at 1,000 and 2,000 answers, level at 4,000 and 6,000 |
| H2. The two formats agree on at least 17 of 21 pairs | Right: 20 of 21 |

## How far to trust it

- The unit is the model answer. **In dollars it comes out the same or slightly better for the free-for-all:** as
  logged, $4.95 per 1,000 answers in the free-for-all ($63.62 for its 35 games) and $5.72 in the duels ($339.33 for
  1,470), counted from the game logs (free-for-all here, duels on the cluster). Logged prices, not the bill.
- Reliability is agreement between halves, not correctness; the agreement with the duel order (20 of 21) is the check
  on what the free-for-all measures.
- The free-for-all has 35 games, one a map; its sets of 6,000 answers use half of all its games.
- Duels are drawn at random, not scheduled evenly across pairs; an even schedule would help the duels on small budgets.
- Seven players, one game.

## Correction (14 Nov 2026, evening): the free-for-all's lead is withdrawn

The one-on-one sets above were drawn at random, so at small budgets many pairs had not met. With every pair played
equally (one game a pair in each half, about 850 answers), one-on-one games agree on 72% of pairs against 60% for
free-for-alls with the same answers; from about 3,400 answers both reach about 80%, and per dollar they are about the
same (`results/2026-11-14-group-checks`, check 2). "The free-for-all ranks more reliably per answer at small budgets"
is withdrawn; the two formats are about level.
