# Fair references and missing numbers for the team part: the plan, fixed before the data (14 Nov 2026, about 6:35 pm ET)

Free: no model is called. The author's yes (14 Nov, about 6:25 pm ET) to the free fixes the third workshop reading asked
for (`research_notes/blind_review_2026-11-14c_workshop.md`). The commit that adds this file holds the code
(`results/2026-11-14-team-fixes/tools/`) and no result. No paper text is written.

## What had been seen before this file

- The careful-script team (35 team games, maps 1-35, variation 6), Haiku x2 and Jev x2: same-target shares (54%, 63%,
  67%), firing at a named teammate (39%, 0%, 0.5%), friendly freezes a game (6.03, 1.29, 0.40) and their tracing
  (`results/2026-11-14-group-additions`).
- Team analysis of 2 Nov: Haiku x2 and Jev x2 kills, wins, how far apart the tanks stay (Haiku: 9.8 cells, within 4
  cells on 11% of turns, same half on 26%); Haiku alone 10.3 and Jev alone 5.4 kills on these maps.
- One against two (12 Nov): Sol loses lives 2.2 times (0.9 to 9.8) and 2.0 times (0.9 to 4.8) as fast facing two as
  facing one; scripted pairs 0.4 to 1.3 times.
- Never: a script team that heeds the teammate warning; a script team that splits targets; a chance level for picking
  the same target; the team gain with intervals; double shots at one enemy.

## 1. Two new script teams (`tools/team_pairs.py`; 35 games each, the team games' maps and variation)

- **Heeding:** the careful script, but it never fires when LINES OF FIRE names YOUR TEAMMATE first in a way its
  bullet could leave: the way it faces now, the way it turns to, the way it drives, or the way it faces after the
  drive. The fair reference for friendly fire.
- **Splitting:** the heeding script, and each teammate goes only for enemies on its own half of the map (P1 columns
  under 13, P2 columns 13 and over). Shots and firing spots for enemies on the other half are hidden from its text
  reader; dodges and RIGHT NOW threats are not. A fixed rule for dividing targets without talking, to price
  coordination.

## 2. Measures (`tools/team_more.py`, `tools/team_gain.py`, and `ff_trace.py` of the group-additions folder)

For Haiku x2, Jev x2 and the three script teams (careful, heeding, splitting):
- **Same target, against chance:** on turns where both teammates go for an enemy, the share where it is the same one,
  and the chance level: if each picked uniformly at random among the enemies it was offered, the probability they
  coincide.
- **Double shots:** turns where both fire in place at the same named enemy, per game.
- **Where they stand:** cells apart (rows + cols), share of turns within 4 cells, share on the same half, from the turn
  texts.
- **Friendly fire:** freezes a game, traced by replay as before.
- **The team gain:** team kills a game, kills per tank, and team minus the same player alone on the same 35 maps
  (variation 6). Also for the game's own AI as a pair, against the AI alone. Intervals: maps resampled (10,000 draws,
  seed 1).
- The one-against-two rates go into the summary with their numbers (above); no new computation.

## Guesses

- **T1.** The heeding script team freezes its teammate at most 2.0 times a game (the careful one 6.03).
- **T2.** The splitting team picks the same target on under 25% of shared-target turns, and its team kills are within
  1.5 kills a game of the heeding team's: dividing targets is worth little in this game.
- **T3.** Both model teams pick the same target at least 10 points more often than chance.
- **T4.** The Haiku team's gain over Haiku alone is not clearly different from the game AI pair's gain over the AI
  alone (the difference's interval includes zero).

## What the outcomes will mean

- T1 holds: friendly fire is mainly a matter of heeding the warning, for a script as for a model; the fair reference
  replaces the careful pair in the summary.
- T2 holds: in this game, a fixed division of targets buys little, so "no splitting" by the models costs little. If the
  splitting team scores clearly more, the models leave a measurable gain from coordination on the table.
- T3 holds: the models converge on the same enemy beyond chance (likely the nearest), as the scripts do.
- All guesses are reported. The measures are not changed after this commit. A bug found in the code is fixed and both
  results are reported.
