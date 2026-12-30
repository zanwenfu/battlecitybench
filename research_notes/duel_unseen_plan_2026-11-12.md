# The one-on-one games no diagnosis has seen: the plan, fixed before the replays (12 Nov 2026, about 4:25 pm ET)

Free: no model is called. This is a re-analysis of saved games by exact replay. The commit that adds this file holds
the code (`results/2026-11-12-duels-unseen/tools/unseen_run.py`, `unseen_report.py`) and no result. The 770 games are
replayed only after that commit is pushed.

## Why

The author chose a workshop first (WMAC 2027, on measuring groups of AI agents; competition is in its call) with the
main-conference paper still the goal. Both need the model-against-model games as a main part. I had told the author
these games were "never traced kill by kill". Reading the earlier write-ups again showed that kill tracing is the
wrong tool: a duel is a race to the opponent's eagle, about 7 seconds long, with almost no kills. The right tool
exists already, `results/2026-11-04-duel-diagnosis` (4 Nov): replay each game, find the first answer after which the
two sides stop being mirror images, and replay it with the loser giving the winner's answers. It was run on the first
700 duels (five models) and its findings were found after looking. The 770 later duels (the 11 pairs with Sonnet or
GLM, 70 games each, played 9 Nov) have never been put through it. So the 700-game findings can be tested on them.

## What had been seen of the 770 games before this file

- Their results: wins for each pair, the strict order of the seven models, ratings (`results/paper/versus_tables.md`,
  Table V1c; `results/2026-11-09-full-package`).
- That each replays exactly, with and without the fair-pickups rule (`results/2026-11-10-duel-replay`): no content.
- Standoff turns, where both tanks' bullets cancel: how often each model stays in the lane, and words in the plans
  on those turns, over all 1,470 duels (`results/2026-11-10-moments`, section 3).
- Today: the names of the sweeps and the count of games in each pair (to select the games).
- Never: the first difference between the two sides, any replay with a swapped answer, what a model does when its
  line of fire reaches the opponent's eagle, or whether the two side-swapped games of a map agree.

## The findings under test (the 700 duels of 4 Nov; `results/2026-11-04-duel-diagnosis/README.md`)

- G1. A duel is a short race: 630 of 674 decided games end with an eagle hit (93%); median length 7.2 s.
- G2. It is not usually decided by one answer: with the loser giving the winner's answer at the first difference
  and everything else as logged, the winner still wins 561 of 674 (83%). The loser has to copy a median of 6 answers
  before the loss goes away; one answer is enough in 17%.
- G3. Style: when the turn text says its line of fire reaches the opponent's eagle, Sol drives while firing on 53%
  of those answers, Opus on 13% (Opus stands or turns and fires on 85%).
- G4. Among decided games whose first difference came with that line in view, the side that drove while firing beat
  a side that stood or turned and fired 30 times; the reverse 6 times.
- G5. The two side-swapped games of a map and pair usually agree: the same winner in 278 of 350 (79%).

## The five predictions (the 770 unseen duels)

Unit for intervals: the map (35 maps resampled, 10,000 draws, seed 1). The measures are those of
`results/2026-11-04-duel-diagnosis/tools/analyse.py`, re-used unchanged where the report says so.

- **Q1 (G1).** At least 85% of decided games end with an eagle hit, and the median game is shorter than 12 s.
- **Q2 (G2).** With the loser giving the winner's answer at the first difference, the winner still wins at least
  70% of decided games; one copied answer is enough in at most 30%; the median number of answers the loser must copy
  is at least 3.
- **Q3 (G3).** On answers given with the line of fire on the opponent's eagle, Sol's share of driving while firing
  is at least 20 percentage points above Opus's, in these games against Sonnet and GLM.
- **Q4 (G4).** Among decided games whose first difference came with that line in view, driving while firing beats
  standing or turning and firing at least twice as often as the reverse. Not testable under 12 such games.
- **Q5 (G5).** The two side-swapped games of a map and pair have the same winner in at least 70% of map-pairs.

## What the outcomes will mean

- Q1 and Q2 hold: "a duel is a short race, but sustained play decides it, not one move" stands as tested on pairs the
  finding never saw, and can be stated for all 1,470 games.
- Q2 fails: the duel between these pairs is closer to a one-move game; the paper says for which pairs, and the duel
  order is then read with that caution.
- Q3 holds: a model's style is its own and not a response to one opponent. Q3 fails: the style depends on the
  opponent, and G3 is reported for the first five models only.
- Q4 holds: the habit is on the winning side again. Whatever Q4 shows, the script test of 5 Nov
  (`results/2026-11-05-duel-habit`) stays the causal estimate: the habit is worth about 5 frames.
- All five outcomes are reported, whatever they are. The measures are not changed after this commit. A bug found in
  the code is fixed and both results are reported.

## Shown without a prediction

- What Sonnet and GLM do when the line reaches the eagle, and every pair's own numbers.
- The other swap (the winner giving the loser's answer).

## Check before the run

The new runner is first run on 6 of the 700 old games and must give the first difference, the swapped-answer result
and the number of answers to copy that `results/2026-11-04-duel-diagnosis/per_game.csv` records for them.
