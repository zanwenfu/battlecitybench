# In the free-for-all, whom do the players go for? The nearest tank, almost always (13 Nov 2026, 8:39 PM ET)

> **Correction, 7 Dec 2026:** "The nearest" should read "the nearest, which is almost always also the first listed": the nearest offered target is listed first in 96.8% of the 1,215 moments, and where the two differ (39 moments) the nearest is chosen 74% to 26%; the numbers here stand; see paper/draft.md VI.33.

Free: the 35 saved free-for-all games re-read on the laptop (6 seconds); no model. For the workshop; my choice of
question. Plan, measures and three guesses fixed and pushed first (`research_notes/ffa_targets_plan_2026-11-13.md`).
Outputs: `outputs/ffa_targets.txt`, `outputs/among_far.txt`; tools: `tools/ffa_targets.py`, `tools/among_far.py`.

**The question.** Every turn, each player's text shows the score (every tank's kills and deaths) and every tank's
spare lives, though not which model drives which tank. When two or more enemy tanks are offered as targets (a clear
shot in a line of fire, or a listed firing spot), does a player go for the nearest, single out the leader, or finish
off the tank closest to elimination?

## The answer: the nearest, about nine times in ten. No sign of strategy beyond that.

- **1,215 moments** where two or more targets were offered and the player went for one of them (in 1,324 more it went
  for none of them).
- **The nearest is chosen 86.8% of the time** against 44.9% by chance (+41.9 points, +39.1 to +44.5). Every player does
  it: Sol 81%, Opus 84%, Haiku 84%, Jev 87%, Luna 88%, Sonnet 93%, GLM 93%.
- **The leader and the tank closest to elimination are not singled out.** Where the leader was not the nearest, it was
  chosen in 10% of 397 moments; the tank closest to elimination in 8.5% of 282. Those are below the planned chance
  level only because the players pick the nearest; a follow-up chosen after looking (`among_far.py`) takes only the
  58 moments where a player passed over the nearest with two or more others left, and finds no preference either way
  (the leader 38% against 46% by chance, -26.6 to +16.3; few moments).
- **Some plans talk about the score, but play does not follow it:** plans mention the score or the leader in Opus 23%,
  Sonnet 13%, Sol 13%, Luna 4%, Haiku 4%, GLM 2%, Jev 0%.

**In one line: in a seven-player free-for-all every model, strong or weak, simply shoots the nearest target; none
singles out the leader or finishes off a tank about to be eliminated, though the score is in front of it every turn.**

## My three guesses

| Guess | Outcome |
|---|---|
| N1. The nearest is chosen at least 20 points above chance | Right: +41.9 |
| N2. The leader is not chosen above chance once proximity is set aside | Wrong by the letter: far below the planned chance (-34.3), an effect of proximity; no preference either way in the follow-up |
| N3. The same for the tank closest to elimination | Wrong by the letter in the same way (-39.1); no preference in the follow-up |

## How far to trust it

- The rule for "went for" is mine (a shot in the line, or the listed spot taken); a player may go for a tank another
  way. The planned chance level (1/number offered) ignores proximity; that is why N2 and N3 come out below it.
- 35 games; the follow-up rests on 58 moments.
- The players cannot tell which model a tank is, so this measures response to the score and to lives, not to identity.
