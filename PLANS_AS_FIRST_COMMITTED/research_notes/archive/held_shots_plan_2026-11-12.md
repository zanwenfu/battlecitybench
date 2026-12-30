# Shots the model was shown and did not take, replayed with the shot taken: the plan, fixed before the run (12 Nov 2026, about 7:55 pm ET)

Free: saved games replayed exactly on the Duke cluster; no model, no new game. It completes the step the author said
yes to on 12 Nov (why Opus and Sol stop winning under the 30-bullet rule: "whether they hold fire too long"). The
count of `results/2026-11-12-bullets-why`, Part 2, says that under the rule more of their lost lives follow a shown
shot they did not take at the enemy that then destroyed them (Opus 6% to 19% of lost lives, Sol 7% to 32%). A count
cannot say that taking the shot would have helped. This replay can. The commit that adds this file holds the code
(`results/2026-11-12-bullets-why/tools/held_whatif.py`, `held_report.py`, `held.sbatch`) and no result.

## The moment

An answer, in a game under the rule or in the same model's classic game on the same map (variation 6, 35 maps, six
models), given with the tank on the field and the gun ready, where LINES OF FIRE names an enemy as the first hit in
some direction and the answer does not fire in place in such a direction ("a shown shot not taken"). With several
such directions the nearest enemy is the target. What had been seen: how many there are (Opus 154 under the rule and
68 in the classic games, Sol 326 and 125); nothing about what follows them.

## The replays

Each moment is replayed exactly from its log to the start of the answer (every replayed turn checked against the
logged state), then, each from a fresh replay, over two answers (1 s):
- **as played:** the logged answer and the logged next answer. It must reproduce whether the tank was destroyed (the
  check);
- **logged, then stay:** the logged answer, then stay without firing;
- **shot taken, then stay:** turn in place to face the target and fire, then stay without firing.
The last two differ only in the first answer. Recorded: the target destroyed by the player's bullet; the player's
tank destroyed. The enemies draw from one seeded random stream, so each outcome is one draw and only totals mean
anything. Tools re-used unchanged: `ahead_whatif.outcome`, `duel_whatif.run`, `turn_table.make_row`
(`results/2026-11-10-moments`).

## Measures (each model, classic and rule; 95% intervals, the 35 maps resampled, 10,000 draws, seed 1)

- Moments a game, and what the logged answer did instead (stayed or drove; fired elsewhere or not).
- Target destroyed within 1 s: shot taken against logged, and the difference.
- Tank destroyed within 1 s: shot taken against logged, and the difference.
- Under the rule: the difference in target destroyed, as kills gained for each bullet the shot would spend, beside the
  model's own kills a bullet under the rule (Opus 0.44, Sol 0.48).
- Shown apart, without a guess: by target (armor tanks; an enemy that DANGER says faces the tank), and the four other
  models.

## My guesses, written now

- K1. Under the rule, taking the shot destroys the target at least 20 points more often than the logged answer, for
  Opus and for Sol (interval above zero).
- K2. Under the rule, taking the shot loses the tank less often than the logged answer for Sol (interval below zero).
  For Opus the difference is not clear.
- K3. The shots they pass up are their weaker ones: when taken, they destroy the target less often than the model's
  own kills a bullet under the rule (under 0.44 for Opus, under 0.48 for Sol).

## How the outcomes will be read

- K1 and K2 right: at these moments holding fire costs kills and, for Sol, lives: the top two over-correct under the
  rule. With K3 right as well: the held shots are worse than the ones they take, but a bullet spent on one is still
  worth more than one of the 6 a game they never fire.
- K1 wrong: the shots they pass up would mostly have missed; holding was sound, and the lost lives after holding fire
  are not the price of saving bullets.
- Whatever comes out is reported. Measures are not changed after this commit; a bug is fixed and both results are
  reported.

## Limits known now

One second and a fixed stand-in for the second answer; "stay" after the shot may itself expose the tank. One draw of
the random stream each. The moment's rule is mine. One rule, 35 maps.
