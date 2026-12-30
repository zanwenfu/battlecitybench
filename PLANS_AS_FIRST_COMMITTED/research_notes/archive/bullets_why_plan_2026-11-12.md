# Why do models play the 30-bullet game no better than a simple script? The plan, fixed before the run (12 Nov 2026, about 7:10 pm ET)

Free: Part 1 re-analyses saved games; Part 2 is new games by scripts only. No model is called. Asked by the author on
12 Nov: for the section on a known game that is changed, "we can claim that models are not good adapting to new
rules from their old assumptions, and we can analyze why, right?" The commit that adds this file holds the code
(`results/2026-11-12-bullets-why/tools/`) and no result.

## What is already known (so not a finding of this analysis)

- Under the rule (30 bullets a stage, one an answer, the stage ends when the last is gone; 35 maps, variation 6)
  every model asks to fire less from the first turn, and scores less than in the classic game: Opus 15.7 to 10.7
  kills a game, Sol 15.6 to 11.6, Sonnet 10.3 to 7.2, Haiku 10.3 to 9.3, Luna 11.7 to 8.0, GLM 8.3 to 5.5
  (`results/2026-11-09-adaptation`).
- On 12 of the maps a script that fires only at targets the hints point to ("thrifty") scores 11.2, level with Opus
  (12.0) and Sol (11.9) and above the other four (`results/2026-11-08-limited-bullets/scripts-v6.md`).
- Seen today while checking how to count bullets: how each model's 35 games ended (most end with the tank destroyed,
  not with the bullets gone), and that the outcome text gives the bullets fired exactly in 21 to 32 of a model's 35
  games.
- Never: where each bullet went, whether play changes as the bullets run down, how often a shown shot is passed up,
  the scripts on all 35 maps.

## Part 1. The saved games: where the bullets go, and what changes

For each of the six LLMs: its 35 games under the rule beside its own classic games on the same maps and variation.
Intervals: the 35 maps resampled, 10,000 draws, seed 1.

- **B1. How games end:** won, tank destroyed, eagle lost, out of bullets, time; classic and rule. Lives lost a game.
- **B2. Where each bullet goes.** A bullet is an answer whose outcome text says it fired. Its direction is the way
  the answer drives, or the way it turns to face, or the tank's facing if it stays. Sorted by what LINES OF FIRE said
  a bullet would hit first that way when the answer began: **a named enemy**, **brick**, **nothing** (steel or the
  map edge), other. Under the rule: all bullets. Classic: all bullets, and the first 30 of each game (what the same
  play would have spent of a stock of 30).
- **B3. Kills for each bullet,** in each of those groups (a kill is credited to the answer that fired its bullet).
- **B4. As the bullets run down:** bullets 1 to 10, 11 to 20 and 21 to 30 in the order fired: the share at a named
  enemy, and kills for each bullet.
- **B5. Shown shots passed up.** Answers given with the gun ready and an enemy named as a first hit in some
  direction: the share in which the model fires that way. Classic and rule.
- **Check of the direction rule:** for bullets that killed, the direction above against the traced bullet's
  direction.

My guesses, written now (each is reported as right or wrong):
- G1. Under the rule at least four of the six models still spend a fifth or more of their bullets on brick or on
  nothing.
- G2. At least four of six are no more careful late than early: the share of bullets at a named enemy in bullets 21
  to 30 is within 10 points of the share in bullets 1 to 10.
- G3. Under the rule models pass up shown shots more often than in the classic game (they over-save), at least four
  of six.

## Part 2. Scripts on the same 35 games

The three scripts of `results/2026-11-08-limited-bullets/tools/play_ammo.py`, unchanged (the turret, the careful hint
follower, and thrifty, which fires only when a hint points at an enemy or an incoming bullet), on all 35 maps,
variation 6, under the rule and in the classic game: 210 games. Reported: kills a game for each script beside each
model on the same 35 maps, paired by map.

- G4. Thrifty scores at least as many kills a game under the rule as four of the six models.

A ceiling (the best play a program can find under the rule) is not part of this plan: the search players were not
built to take the rule. If G4 holds, the floor already says what matters: a one-rule script does as well as most
models.

## How the outcomes will be read

- G1 right: old habits survive the rule (bullets still go where they cannot kill). G1 wrong: the models do aim their
  bullets; the shortfall is elsewhere.
- G3 right: part of the shortfall is over-saving. B1 shows whether they die more while holding fire.
- Whatever comes out is reported. The measures are not changed after this commit; a bug is fixed and both results
  are reported.
