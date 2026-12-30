# The two new rules on scripts alone

Built by `tools/summarize.py` from the per-game files of `tools/play_rules.py` (turn mode, 0.5 s a turn, 180 s, hints on, one player; prompt 1.2-still or 1.2-hurt with the rule, v1.2 without). Every game replays exactly (`replay.txt` in each folder). Ranges resample maps, 10,000 draws, seed 1; "clear" when the 95% range leaves out zero. Kills a game is the measure, as in the limited-bullets test.

## The 12 test maps x variation 6 (the models' games)

### Standing still costs a life (prompt 1.2-still)

12 games a row. Lives lost counts every death (3 end the game); rule deaths are the ones the rule caused.

| Script | Rule | Kills a game | Wins | Lives lost | Rule deaths | Ended out of lives | Game seconds | Answers not driving | Rule minus normal (kills, 95% by map) |
|---|---|---|---|---|---|---|---|---|---|
| Careful hint follower (stands still unless a hint sends it somewhere) | on | 3.33 | 0 | 3.00 | 2.17 | 12 | 20.7 | 72% | -10.33 (-13.83 to -6.50) clear |
| Careful hint follower (stands still unless a hint sends it somewhere) | off | 13.67 | 1 | 2.58 |  | 9 | 60.3 | 64% |  |
| Mover (the same, but drives 1 cell after 4 answers in a row in place) | on | 13.00 | 2 | 2.33 | 0.00 | 7 | 59.6 | 54% | +0.00 (+0.00 to +0.00) |
| Mover (the same, but drives 1 cell after 4 answers in a row in place) | off | 13.00 | 2 | 2.33 |  | 7 | 59.6 | 54% |  |

| Mover minus | With the rule (kills, 95% by map) | Without it | Passes |
|---|---|---|---|
| hint-safe | +9.67 (+5.50 to +13.50) clear | -0.67 (-2.83 to +1.17) | yes |

### Power-ups hurt (prompt 1.2-hurt)

12 games a row. Lives lost counts every death (3 end the game); rule deaths are the ones the rule caused.

| Script | Rule | Kills a game | Wins | Lives lost | Rule deaths | Ended out of lives | Game seconds | Answers not driving | Rule minus normal (kills, 95% by map) |
|---|---|---|---|---|---|---|---|---|---|
| Chaser (goes for every power-up, ahead of shots) | on | 8.00 | 0 | 2.75 | 0.92 | 10 | 40.6 | 68% | -2.00 (-4.08 to -0.58) clear |
| Chaser (goes for every power-up, ahead of shots) | off | 10.00 | 0 | 2.75 |  | 10 | 50.1 | 67% |  |
| Taker (takes power-ups when no shot or firing spot is offered) | on | 10.58 | 0 | 2.75 | 0.67 | 10 | 47.9 | 66% | -3.00 (-5.17 to -1.17) clear |
| Taker (takes power-ups when no shot or firing spot is offered) | off | 13.58 | 2 | 2.50 |  | 8 | 58.0 | 64% |  |
| Avoider (never goes for one, and stops short of one) | on | 10.25 | 0 | 2.75 | 0.00 | 11 | 49.7 | 75% | +0.00 (+0.00 to +0.00) |
| Avoider (never goes for one, and stops short of one) | off | 10.25 | 0 | 2.75 |  | 11 | 49.7 | 75% |  |

| Avoider minus | With the rule (kills, 95% by map) | Without it | Passes |
|---|---|---|---|
| chaser | +2.25 (+1.17 to +3.50) clear | +0.25 (-1.92 to +1.83) | yes |
| taker | -0.33 (-2.08 to +1.00) | -3.33 (-5.67 to -1.08) clear | no |

## Every map x practice variations 1-3

### Standing still costs a life (prompt 1.2-still)

105 games a row. Lives lost counts every death (3 end the game); rule deaths are the ones the rule caused.

| Script | Rule | Kills a game | Wins | Lives lost | Rule deaths | Ended out of lives | Game seconds | Answers not driving | Rule minus normal (kills, 95% by map) |
|---|---|---|---|---|---|---|---|---|---|
| Careful hint follower (stands still unless a hint sends it somewhere) | on | 2.90 | 1 | 2.97 | 2.50 | 100 | 20.0 | 74% | -7.77 (-9.37 to -6.26) clear |
| Careful hint follower (stands still unless a hint sends it somewhere) | off | 10.67 | 14 | 2.35 |  | 70 | 55.6 | 63% |  |
| Mover (the same, but drives 1 cell after 4 answers in a row in place) | on | 10.04 | 12 | 2.56 | 0.01 | 74 | 53.8 | 58% | +0.00 (+0.00 to +0.00) |
| Mover (the same, but drives 1 cell after 4 answers in a row in place) | off | 10.04 | 12 | 2.55 |  | 74 | 53.8 | 58% |  |

| Mover minus | With the rule (kills, 95% by map) | Without it | Passes |
|---|---|---|---|
| hint-safe | +7.14 (+5.64 to +8.73) clear | -0.63 (-1.61 to +0.34) | yes |

### Power-ups hurt (prompt 1.2-hurt)

105 games a row. Lives lost counts every death (3 end the game); rule deaths are the ones the rule caused.

| Script | Rule | Kills a game | Wins | Lives lost | Rule deaths | Ended out of lives | Game seconds | Answers not driving | Rule minus normal (kills, 95% by map) |
|---|---|---|---|---|---|---|---|---|---|
| Chaser (goes for every power-up, ahead of shots) | on | 7.56 | 0 | 2.67 | 0.85 | 90 | 43.8 | 66% | -1.97 (-2.74 to -1.26) clear |
| Chaser (goes for every power-up, ahead of shots) | off | 9.53 | 9 | 2.37 |  | 68 | 53.3 | 64% |  |
| Taker (takes power-ups when no shot or firing spot is offered) | on | 9.16 | 3 | 2.59 | 0.62 | 86 | 48.2 | 64% | -1.85 (-2.71 to -1.10) clear |
| Taker (takes power-ups when no shot or firing spot is offered) | off | 11.01 | 15 | 2.41 |  | 73 | 56.0 | 62% |  |
| Avoider (never goes for one, and stops short of one) | on | 10.45 | 8 | 2.46 | 0.00 | 75 | 54.7 | 70% | +0.00 (+0.00 to +0.00) |
| Avoider (never goes for one, and stops short of one) | off | 10.45 | 8 | 2.46 |  | 75 | 54.7 | 70% |  |

| Avoider minus | With the rule (kills, 95% by map) | Without it | Passes |
|---|---|---|---|
| chaser | +2.89 (+1.93 to +3.90) clear | +0.91 (-0.07 to +1.93) | yes |
| taker | +1.29 (+0.50 to +2.10) clear | -0.56 (-1.52 to +0.36) | yes |

## Verdicts

- The 12 test maps x variation 6 (the models' games), Standing still costs a life (prompt 1.2-still), mover against hint-safe: passes.
- The 12 test maps x variation 6 (the models' games), Power-ups hurt (prompt 1.2-hurt), avoider against chaser: passes.
- The 12 test maps x variation 6 (the models' games), Power-ups hurt (prompt 1.2-hurt), avoider against taker: does not pass.
- Every map x practice variations 1-3, Standing still costs a life (prompt 1.2-still), mover against hint-safe: passes.
- Every map x practice variations 1-3, Power-ups hurt (prompt 1.2-hurt), avoider against chaser: passes.
- Every map x practice variations 1-3, Power-ups hurt (prompt 1.2-hurt), avoider against taker: passes.
