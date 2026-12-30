# Why Opus and Sol stop winning under the 30-bullet rule: the plan, fixed before the run (12 Nov 2026, about 7:35 pm ET)

Free: a re-analysis of saved games and of the 210 scripted games of today; no model, no new game. The author's yes,
12 Nov ("yes to your next step"), to my proposal: find out why Opus and Sol stop winning under the rule although they
shoot better: whether they hold fire too long, die more while saving bullets, or cannot clear 20 enemies with 30
bullets. The commit that adds this file holds the code (`results/2026-11-12-bullets-why/tools/wins_why.py`) and no
result.

## What is known already (so not a finding of this analysis)

- Wins of 35: Opus 18 in the classic game and 2 under the rule; Sol 17 and 3. Under the rule Opus's games end:
  tank destroyed 18, out of bullets 12, eagle lost 3, won 2; Sol's: destroyed 27, won 3, out of bullets 3, eagle 2.
- Bullets fired a game 23.3 and 23.5; kills a bullet 0.44 and 0.48; about 6.4 bullets unused; lives lost a game 1.94
  to 2.11 (Opus) and 2.09 to 2.77 (Sol). Lost lives traced: 74 and 97 under the rule, 68 and 73 in the classic games.
- Per 1,000 answers Sol loses more lives under the rule (+7.9, +1.2 to +14.6), mostly while standing; Opus +3.7 (-1.0
  to +8.5) (`results/2026-11-10-moments`, section 20).
- Shown shots taken with the gun ready: Opus 77% to 68%, Sol 54% to 49% (`results/2026-11-12-bullets-why`).
- The thrifty script won 6 of 35 classic games and 1 under the rule.
- Never: kills a bullet game by game; what the unused bullets were worth; how long the games last; lives lost a
  minute; whether a lost life follows a shot the model passed up.

## Three explanations to tell apart

- **A. Arithmetic.** A win needs 20 kills from 30 bullets: 0.67 kills a bullet with none spent on brick. If no player
  reaches that, fewer wins is the rule, not a failure of play, and kills (not wins) are the measure under the rule.
- **B. Holding fire.** They save bullets, pass up shots they were shown, and lose the tank to the enemy they did not
  shoot, with bullets unused.
- **C. A longer game.** With no win to end it, the game goes on until the tank is destroyed, the eagle falls, the
  bullets are gone or time is up; more time on the field is more lives lost, at the same rate a minute.

## Measures (six models and the thrifty script where it applies; the 35 maps, variation 6)

Intervals: the 35 maps resampled, 10,000 draws, seed 1.
- **W1.** Each game under the rule: bullets fired (30 minus bullets left), kills by its own bullets, kills without a
  shot (a grenade). The number of games that reach 0.67 kills a bullet fired (10 bullets or more). Each win set out:
  bullets fired, kills by bullets, kills without a shot.
- **W2. The account.** Kills a game = kills by bullets + kills without a shot. Bullets unused a game; "kills not
  collected" = bullets unused x the model's own kills a bullet under the rule; kills with all 30 fired at its own
  rate. Set beside its classic kills and the 20 a win needs.
- **W3.** By the way the game ended: games, bullets left, kills, seconds.
- **W4. Length and exposure.** Seconds a game, and lives lost a minute of game, classic and rule, paired by map.
- **W5. Each lost life** (classic and rule; the traced records of `results/2026-11-10-moments`):
  - what the fatal answer did: asked to fire or not; stayed in place or drove; the three kinds of that analysis
    (moved in, put there, stood);
  - **could have shot its killer:** at the start of the fatal answer or of the one before, the gun was ready and
    LINES OF FIRE named the killer as the first hit in some direction;
  - **held fire on its killer:** such an answer did not fire in place in that direction;
  - bullets left when the life was lost (rule).

## My guesses, written now (each reported as right or wrong)

- H1 (A). At most 5 of the 70 games of Opus and Sol under the rule reach 0.67 kills a bullet.
- H2 (C). Games last longer under the rule for both (seconds a game, paired; interval above zero).
- H3 (C against B). Lives lost a minute: higher under the rule for Sol (interval above zero), not clear for Opus.
- H4 (B). The share of lost lives where the model had held fire on its killer is at least 5 points higher under the
  rule than in the classic game, for both Opus and Sol.

## How the outcomes will be read

- H1 right: "they stop winning" is not a failure; the paper must say that a win is out of reach under the rule and
  compare kills. H1 wrong: wins were within reach and were lost in play.
- H4 right: saving bullets costs lives; part of the unused stock is over-saving. H4 wrong: they do not die for
  holding fire.
- H2 right and H3 wrong for a model: it dies more a game only because the game is longer.
- Whatever comes out is reported. The measures are not changed after this commit; a bug is fixed and both results
  are reported.
