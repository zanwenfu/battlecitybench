# Cheap additions for the group-play part: the plan, fixed before the data (14 Nov 2026, about 6:25 pm ET)

Free: no model is called. The author's yes (14 Nov, about 6:05 pm ET) to the workshop reader's cheap additions
(`research_notes/blind_review_2026-11-14b_workshop.md`, section 5). One of them, putting the script into the
one-on-one and free-for-all games, needs new games played by the models, so it costs money. It is not done here; it is
the author's call. The commit that adds this file holds the code (`results/2026-11-14-group-additions/tools/`) and no
result. No paper text is written.

## What had been seen before this file

- Logged price per classic game for each model (today, for the second summary); kills a game.
- Team games of two copies (Haiku x2 and Jev x2, maps 1-35, variation 6): friendly-fire freezes a game (Haiku 1.29,
  Jev 0.40), how far apart the tanks stay (`results/2026-11-02-team/team-analysis.md`).
- One against two (54 games): hits on the teammate a game, models 0.23 and 0.50; scripted pairs 18.7 and 67.0
  (`results/2026-11-12-group-games`). Those scripted pairs act on the game's state, not on the text.
- Today, a look at the wording only: in both kinds of game, LINES OF FIRE names the teammate when it is the first
  thing a bullet would hit ("YOUR TEAMMATE (don't shoot: a hit freezes it for 1 s)" in team games; "YOUR TEAMMATE (a
  hit freezes it for 1 s)" in one against two). No counts were made.
- Free-for-all targets (`results/2026-11-13-ffa-targets`): the nearest offered target is chosen 86.8% of the time
  against 44.9% by chance. Which target is listed first was never looked at.
- Never: the teammates' targets; which answer fired each friendly bullet; a team of two scripts.

## A. Price against kills (`tools/price.py`)

Per model, classic games: logged price per game, kills a game, and kills above the careful script and above the
turret per dollar. One chart: price per game against kills a game, with the scripts and the turret (price zero) drawn
as lines. Descriptive; no guess.

## B. Do teammates split their targets? (`tools/team_targets.py`)

- Games: the team games (Haiku x2, Jev x2; 35 each) and a new reference, a team of two careful scripts on the same 35
  games (`tools/team_script_games.py`; the careful script unchanged, its P2 text read as P1's). Scripts cannot
  coordinate, so their pair is the reference for "two independent players with the same habits".
- A teammate's target in an answer: the enemy LINES OF FIRE names first in the way it fires in place, or the enemy
  whose WHERE TO SHOOT FROM spot it drives to (same way, within half a cell, then facing the listed way).
- Measure: of the turns where both teammates have a target, the share where it is the same enemy. Interval: maps
  resampled.
- **Guess B1:** the model pairs pick the same target no less often than the script pair minus 10 points (no
  splitting of targets).

## C. Friendly fire: does the text's warning explain the models' low rate? (`tools/team_targets.py`, `tools/ff_trace.py`)

- **C(a) Holding fire when warned.** Every answer, sorted by what LINES OF FIRE names first in the way the tank faces
  at the start of the answer: the teammate, an enemy (clear shot), or anything else. The share of answers that fire
  without turning or driving. Team games (both model pairs and the script pair) and the 54 one-against-two games.
- **C(b) Which friendly hits were warned.** Every team game replayed frame by frame (Duke cluster). For each freeze of
  a tank by its teammate's bullet, the answer that fired that bullet, and what the shooter's LINES OF FIRE said that
  way at the start of that answer: the teammate first (warned), the teammate behind brick, or not named (the teammate
  drove into the line, or was elsewhere).
- **Guess C1:** models fire in place along a line whose first hit is their teammate on under 5% of such answers, and
  on at least 30% of answers whose first hit is an enemy.
- **Guess C2:** at least half of the model pairs' friendly freezes come from shots fired when the text did not name the
  teammate first that way.
- **Guess C3:** the script pair freezes its teammate more often per game than the Haiku pair.

## D. The nearest target, or the first one listed? (`tools/first_listed.py`)

- The free-for-all moments of `results/2026-11-13-ffa-targets` (two or more targets offered, one chosen), re-read with
  two more candidate rules: the target listed first in the text (LINES OF FIRE in its order, then WHERE TO SHOOT FROM),
  and the clear shot in the way the tank already faces.
- Measure: where the nearest and the first listed differ, the share choosing each; the same for the nearest against the
  one already faced.
- **Guess D1:** where they differ, the nearest is chosen more often than the first listed (at least 60% against at most
  40%).

## What the outcomes will mean

- B1 holds: "teammates who cannot talk do not split targets; they pick the same enemy about as often as two scripts".
  If B1 fails because the models pick the same target less often, they split targets without talking: a real finding
  of implicit coordination.
- C1 and C3 hold, C2 fails: the low friendly fire is mainly the warning, heeded. C2 holds: most of the remaining
  friendly fire is in moments the text could not warn about. Either way, the paper says the old comparison with the
  scripted pairs was not like for like (they never read the warning).
- D1 fails: "nearest" in the earlier result is partly "first listed", and the paper says so.
- All guesses are reported. The measures are not changed after this commit. A bug found in the code is fixed and both
  results are reported.
