# The group games: do two players do more than add up? The plan, fixed before any run (12 Nov 2026, about 6:20 pm ET)

Free: no model is called. Two parts: new games played by scripts only, and a re-analysis of the 54 saved games of one
against two. The commit that adds this file holds the code (`results/2026-11-12-group-games/tools/`) and no result.
The author's yes, 12 Nov: read the saved games "to see whether two players attack together or only add up", and play
scripted one against two "at several levels of strength". No paper text is written.

## Why

The weakest part of the study, and the one the target workshop cares about most, is what happens when one player
faces two. Today's draft said: Sol wins 94% of its duels against Haiku and Luna and 27% of its games against the two
together. Two readers with no context pointed at the hole: the 94% is from another game (duels have eagles and last
180 s; one against two has no eagles and lasts 60 s), so the drop mixes the extra player with the change of rules.
And nothing showed whether the two opponents act together or are simply two. This plan gives both questions a
measurement under one set of rules.

## What had been seen before this file

- The 54 model games: the results table and every game's row (winner, how it ended, each tank's kills, Sol's lives
  lost, length; `results/2026-11-06-new-rules/tables.md`, read today). How often each player fires and stays in
  place (`results/2026-11-09-appendix-topics`). Kills and lost lives sorted by what the turn text showed, printed
  last night without a prediction (`results/2026-11-12-heldout`); I did not study those tables.
- Another agent counted words in the plans of the opponent games on 9 Nov (`results/2026-11-09-opponents-plans`); I
  have not read what it found about teammates.
- Scripted one against two, earlier (`results/2026-11-06-new-rules/script-tests/sides.md`, read today): a script
  against two copies of itself never wins on lives in 144 games and wins or leads at 60 s in 27; a dodging script
  against two randomly moving tanks wins 52 of 72.
- Never: when in a game each life was lost; where the tanks were; any rate facing two against facing one; a script
  ladder; one on one under these rules.

## Part 1. Scripts: what an extra opponent costs at each gap in strength

- **Rules:** exactly those of the model games of one against two: sides start, a destroyed tank returns at its start,
  no eagles, 3 lives a tank, 60 s, one answer every 30 frames, all tanks answering together.
- **Players:** two script families from `arena_scripts.py`, copied unchanged: the hunter (shoots on a clear line,
  else drives to the nearest shooting spot, else toward the nearest opponent) and the dodger (a hunter that first
  leaves bullets and lines of fire). A weaker version of each gives a random answer (a random way to drive or stop,
  fire or not) with probability e each turn. e = 0, 0.1, ..., 0.8: nine levels.
- **Games:** the lone tank is always the full-strength script (e = 0). It plays (a) one opponent at level e and (b)
  two opponents at level e, for each e and each family: 36 cells. Each cell: the 12 core maps x seeds 6, 7, 8 x the
  lone tank at each end = 72 games. 2,592 games in all.
- **A game is won by the lone tank** as in the model games: the other side runs out of lives first, or the lone tank
  has more kills when the 60 s are up.
- **Check before the run:** the copied dodger against two copies of itself, at 60 s, must reproduce the lone tank's
  and the pair's kills a game of the earlier run of the same match-up (`script-tests/paced.md`, ota-pace30).

Measures, per cell, with 95% intervals that resample the 12 maps (10,000 draws, seed 1):
- W1, W2: the lone tank's share of games won against one and against two.
- E1, E2: its kills for each life lost (all kills over all lives lost in the cell) against one and against two.
- The cost of the second opponent: W1 - W2, and E2 / E1.

Stated before the run:
- **S1.** Wherever the lone script wins between 60% and 99% of its games against one opponent, it wins at least 25
  points fewer against two of them.
- **S2.** There is a level e at which the lone script wins at least 90% against one and at most 60% against two.
- If S1 and S2 hold, "a player far ahead one on one can lose most games against two" needs no model and no
  teamwork: it is what two guns and six lives do. If they fail, an extra scripted opponent costs little, and Sol's
  drop needs another explanation.

## Part 2. The 54 saved games: adding up, or acting together?

Scripts cannot act together: each one follows its own rule and knows nothing of its teammate. So the scripted games
of Part 1 are the reference for "two players that only add up", and each measure below is computed the same way on
the model games and on the scripted games.

- **M1. Facing two against facing one, inside the same games.** A team member that has lost its three lives is out,
  and the game goes on one on one. For each game: the seconds played while both opponents still have lives, and while
  only one has; the lone player's lives lost and kills made in each. Reported: lives lost a minute and kills a minute
  facing two and facing one, and their ratios. For the scripts this is checked against the truth: their real one-on-one
  games of Part 1.
- **M2. Both near.** At each turn with all three tanks on the field: is each opponent within 64 px of the lone tank
  (a third of the map)? Reported: the share of turns with both near, and that share minus the product of the two
  single shares.
- **M3. Lives lost with the other opponent near.** Of the lone player's lost lives, the share where the opponent that
  did not fire the shot was within 64 px at the turn before.
- **M4. From two sides.** On turns with both near, the share where the two opponents are more than 90 degrees apart
  as seen from the lone tank.
- **M5. Hits on the teammate.** Times a game a teammate's bullet stops a tank (the engine's count).
- **M6. What the plans say** (models only). The share of a team member's plans that name the teammate (the words
  teammate, ally, partner, or its tank number), and the share that speak of acting jointly (together, flank, pincer,
  cover, crossfire, distract, draw fire, from the other or both sides, coordinate, support, help the teammate). Five
  such plans drawn at random (seed 1) are shown so the word rule can be judged.

How the outcomes will be read (stated now; all of Part 2 is descriptive, with 54 games and wide intervals):
- **"Only add up":** the model teams' M1 ratio, M2 excess, M3 and M4 are within or below the range of the scripted
  teams at e = 0 (both families), and under 5% of plans speak of acting jointly.
- **"More than add up":** a model team is above the scripted range on M1 and on at least one of M2 to M4.
- Anything between is reported as unclear.
- M1 also gives the missing number under one set of rules: how Sol does against one of these opponents and against
  two, in the same games.

## What this cannot show

- Sol is the only lone player and there are two teams, the second chosen after the first was played.
- Teammates cannot talk to each other in this game, so nothing here tests whether models could cooperate if they
  could.
- A weaker script is a script that sometimes answers at random. A weaker model is weaker in other ways.
- The periods with one opponent left are a selected part of the games (they come late, and in games the lone player
  is winning). The scripts' own one-on-one games show how far that estimate can be trusted.

## Files

`results/2026-11-12-group-games/tools/ladder_play.py` (Part 1's games), `model_games.py` (the 54 saved games set out
the same way), `group_report.py` (every measure above). The measures are not changed after this commit. A bug found in
the code is fixed and both results are reported.
