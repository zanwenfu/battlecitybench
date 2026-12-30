# Four more free checks for the group part, and one table of every group measure (14 Nov 2026)

Free: no model was called; saved games only. The author's yes (14 Nov, about 6:50 pm ET) to the four free checks of the
fifth workshop reading (`research_notes/blind_review_2026-11-14d_workshop.md`). The plan and four guesses were pushed
before the data (`research_notes/group_checks_plan_2026-11-14.md`, commit ad81a07). Everything ran on the laptop in
seconds. One change after the plan, before any run: in check 2, Sonnet's and GLM's one-on-one logs are not on the
laptop, so their one-on-one price per answer is their free-for-all price.

## In one paragraph

- **A second tank adds more than two independent hunters would.** Under the 20-enemy cap, a team of two Haiku makes
  2.2 kills a game more than that prediction. Script teams, which cannot coordinate, do the same (+2.1 and +2.2). So
  the extra comes from the game (two tanks share six lives and keep the game going), not from teamwork.
- **Two tanks on one enemy kill it faster.** It is destroyed within 1 s on 54% of turns against 38% when only one
  goes for it (Haiku), so converging is not wasted.
- **The free-for-all's lead in ranking is withdrawn.** With every pair played equally (one game a pair in each half,
  849 answers), one-on-one games put the pairs in the same order 72% of the time, against 60% for free-for-alls with the
  same answers. The earlier advantage ("62% against 35%") came mostly from drawing one-on-one games at random, which
  leaves many pairs unplayed. From about 3,400 answers both formats agree about 80% of the time, and per dollar they are
  about the same.

## 1. A team baseline under the 20-enemy cap (`tools/cap_baseline.py`, `outputs/cap_baseline.txt`)

Two players that hunt independently, each killing a share a/20 alone, together kill 20 x (1 - (1 - a/20)^2). Maps
1-35, variation 6:

| Team | Alone | Team | Predicted | Observed minus predicted (95%) | Share of what one leaves that the second adds |
|---|---|---|---|---|---|
| Haiku x2 | 10.34 | 16.17 | 14.03 | +2.15 (+0.07 to +4.32) | 60% (43 to 76) |
| Jev x2 | 5.40 | 8.80 | 8.26 | +0.54 (-1.00 to +2.14) | 23% (15 to 32) |
| Game AI x2 | 15.11 | 18.86 | 17.55 | +1.31 (-0.21 to +2.94) | 77% (52 to 94) |
| Careful scripts | 11.49 | 16.71 | 14.59 | +2.12 (+0.27 to +4.02) | 61% (45 to 75) |
| Heeding scripts | 11.49 | 16.80 | 14.59 | +2.21 (+0.18 to +4.33) | 62% (43 to 78) |
| Splitting scripts | 11.49 | 16.11 | 14.59 | +1.52 (-0.23 to +3.39) | 54% (38 to 69) |

The crude prediction is too low for every team that can play long games. Haiku's excess equals the scripts'.

## 2. Ranking stability against answers and dollars, balanced (`tools/rank_curves.py`, `outputs/rank_curves.txt`)

Each set takes k one-on-one games from every one of the 21 pairs. The free-for-all is compared at the same answers and
at the same dollars (logged prices: a free-for-all game costs $1.75, a one-on-one game $0.23).

| k a pair | Balanced one-on-one: pairs agreeing | Answers a set | Dollars a set | Free-for-all at those answers | At those dollars |
|---|---|---|---|---|---|
| 1 | **72%** | 849 | $4.79 | 60% | 62% |
| 2 | 59% | 1,696 | $9.53 | 70% | 72% |
| 4 | 78% | 3,388 | $19.04 | 80% | 82% |
| 6 | 85% | 5,085 | $28.60 | 86% | 88% |
| 10 | 90% | 8,483 | $47.77 | (35 games are not enough) | |

- **The dip at k = 2 is ties.** With two games a pair, 1-1 leaves a pair undecided, which counts as not agreeing; odd k
  avoids that.
- **This replaces the claim of 13 Nov.** That claim was "the free-for-all ranks as reliably per answer, and more
  reliably at small budgets". The fair statement: with one-on-one games spread evenly over the pairs, the one-on-one
  schedule is at least as reliable per answer and per dollar at small budgets, and the two are level from about 3,400
  answers. The free-for-all gets every pair into each game; it does not rank better for the money.

## 3. Two tanks on one enemy (`tools/two_on_one.py`, `outputs/two_on_one.txt`)

Is an enemy that at least one teammate goes for destroyed within 1 s (two answers)?

| Team | Both go for it | Only one goes for it | Difference (95%) |
|---|---|---|---|
| Haiku x2 | 53.9% of 180 | 38.4% of 1,566 | +15.4 (+4.9 to +27.7) |
| Jev x2 | 45.0% of 40 | 32.1% of 620 | +12.9 (-10.1 to +32.3) |
| Careful scripts | 39.8% of 349 | 29.9% of 2,092 | +10.0 (+3.1 to +17.8) |
| Heeding scripts | 39.6% of 359 | 30.8% of 1,986 | +8.7 (+2.8 to +16.2) |

Observational: both teammates go for an enemy when it is exposed to both, which may also make it easier to kill.

## 4. Every group measure in one table (`outputs/group_table.md`)

See that file. Each row gives the question, the measure, the models' result and the reference that cannot coordinate.

## The guesses

| Guess | Outcome |
|---|---|
| G1. Every team's kills within 1.5 of the independent-hunters prediction | **Wrong** for Haiku (+2.15) and the three script teams (+1.52 to +2.21); holds for Jev and the game AI. The prediction is too low for every team, models and scripts alike |
| G2. Balanced one-on-one at k = 1 agrees on at least 50% of pairs, still below the free-for-all's 62% | **Wrong in the second part**: 72%, above the free-for-all (60% at the same answers) |
| G3. Per dollar, the free-for-all at least as reliable as balanced one-on-one at every budget | **Wrong at the smallest budget** (62% against 72% at $4.79); holds at k = 2, 4, 6 |
| G4. Two on one: destroyed within 1 s at least 5 points more often, every team | **Holds** on every estimate (+8.7 to +15.4); Jev's interval includes zero |

## Files

`tools/`: `cap_baseline.py`, `rank_curves.py`, `two_on_one.py`. `outputs/`: `cap_baseline.txt`, `rank_curves.txt`,
`two_on_one.txt`, `group_table.md`.
