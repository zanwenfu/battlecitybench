# One-on-one games as a second test of the main idea: do the winners depart from the hints? The plan, fixed before the run (13 Nov 2026, 8:28 PM ET)

Free: the 1,470 saved one-on-one games (duels) re-read; no replay, no model. My proposal to the author on 13 Nov, after
the author asked whether the existing data can give more findings ("what about the data and results we already have as
of today, you think we cannot get any more interesting studies or findings from them anymore?"). The commit that adds
this file holds the code (`results/2026-11-13-duel-hints/tools/duel_hints.py`) and no result.

## Why

The main finding is from the classic game: the two strongest models win by shots the hints never pointed to, while
three of six play no better than a script that follows the hints. If that is a property of the models, it should show
in a different game too. In a duel each side gets its own hints (versus-4 prompt: a line of fire to the opponent's
eagle, a longer route, the quickest firing spot), and a script that follows them literally already exists
(`results/2026-11-04-duel-35-maps/tools/scripted_duels.py`, `follow`).

## What is known already (so not a finding of this test)

- The duel order: Sol, Opus, then Luna, Sonnet, Haiku (not separable), GLM, Jev.
- With the line of fire on the opponent's eagle, Sol drives while firing on about half its answers where the hint says
  stand (or turn) and fire; Opus stands; at the first difference of a game the driving side beat the standing side 51
  to 13 over all 1,470 games (`results/2026-11-12-wmac-numbers`).
- The hint script against each model (`results/2026-11-04-duel-35-maps`): Sol 16-0, Opus 15-1, Luna 41-18, Haiku
  37-22, Jev 15-51 (from memory of the audit; to be re-read from the folder for the write-up).
- Never: how often each model's answer is the hint script's answer on the same text; who departed from the hints at
  the first difference, outside the eagle line.

## Measures

For every answer of every player in the 1,470 duels (versus-4 prompt only; any other version is counted and left
out): the hint script's answer on the same turn text, and whether the model's answer is the same.
- **Same move (primary):** the same way to drive and a distance within half a cell and the same "then face", or the
  same turn or stay (turning to face the way the tank already faces counts as staying). Firing is not compared.
- **Same move and fire (secondary).**
- Moments where the hint says the line of fire reaches the opponent's eagle are shown apart ("at the eagle line").

- **D1.** Each player's share of answers that follow the hints (primary), all answers and apart from the eagle line.
- **D2.** Decided duels with a first difference (the first answer after which the two sides stop being mirror images,
  from the duel diagnosis): where exactly one side's answer at that turn follows the hints, the share of those duels
  won by the side that departed. 95% interval with the 35 maps resampled (10,000 draws, seed 1).
- **D3.** D2 leaving out duels whose first difference came with either side at the eagle line.

## My guesses, written now

- G1. Sol and Opus each follow the hints (primary) on a smaller share of answers than each of Sonnet, Haiku, Luna and
  GLM.
- G2. In D2 the departing side wins at least 60% (interval above 50%).
- G3. In D3 the departing side wins more than half (interval above 50%).

## How it will be read

- G1 to G3 right: in one-on-one games too, the stronger models depart from the hints more and departing wins; the
  main idea holds in a second game type.
- G2 right and G3 wrong: the duel edge is the one known habit at the eagle line, not a general skill beyond the hints.
- Whatever comes out is reported; the measures are not changed after this commit; a bug is fixed and both results are
  reported.

## Limits known now

"Follows the hints" means "the same move as one literal script"; the hints allow other readings. Association only:
a departure that loses is not shown to be a worse choice. The first difference is often early (median turn 6).
