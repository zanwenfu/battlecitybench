# The hint study: prompt 1.2-nohints against v1.2, the same games

Paired by map and variation; differences are no-hints minus v1.2; 95% CI by resampling maps; exact sign-flip test on per-map sums; Holm over the 8 tests of the 12 maps.

## Claude Opus 5.5: 36 games on 12 maps

| Measure | v1.2 (hints) | 1.2-nohints | Difference a game (95% CI) | Maps worse / better / same | Sign-flip p | Holm |
|---|---|---|---|---|---|---|
| Kills | 17.22 a game | 16.83 a game | -0.39 (-2.25 to +1.64) | 7 / 3 / 2 | 0.697 | 1.000 |
| Wins | 23 | 17 | -0.17 (-0.36 to +0.00) | 6 / 2 / 4 | 0.188 | 1.000 |
| Eagle lost | 2 | 2 | +0.00 (-0.08 to +0.08) | 1 / 1 / 10 | 1.000 | 1.000 |
| Lives lost | 1.89 a game | 2.14 a game | +0.25 (-0.11 to +0.64) | 6 / 4 / 2 | 0.289 | 1.000 |

## gpt-6.1-sol: 36 games on 12 maps

| Measure | v1.2 (hints) | 1.2-nohints | Difference a game (95% CI) | Maps worse / better / same | Sign-flip p | Holm |
|---|---|---|---|---|---|---|
| Kills | 16.86 a game | 15.81 a game | -1.06 (-2.72 to +0.50) | 8 / 4 / 0 | 0.259 | 1.000 |
| Wins | 18 | 16 | -0.06 (-0.25 to +0.14) | 5 / 3 / 4 | 0.797 | 1.000 |
| Eagle lost | 0 | 0 | +0.00 (+0.00 to +0.00) | 0 / 0 / 12 | 1.000 | 1.000 |
| Lives lost | 2.11 a game | 2.25 a game | +0.14 (-0.39 to +0.61) | 7 / 2 / 3 | 0.676 | 1.000 |


## Without hints, against the scripts with no model (the same games)

| Player | Script | Player's kills a game | Script's | Difference (95% CI) | Sign-flip p | Player's wins | Script's |
|---|---|---|---|---|---|---|---|
| Claude Opus 5.5 | Turret (never moves) | 16.83 | 11.33 | +5.50 (+3.44 to +7.69) | 0.001 | 17 | 5 |
| Claude Opus 5.5 | Careful hint follower | 16.83 | 13.14 | +3.69 (+2.28 to +5.25) | <0.001 | 17 | 4 |
| gpt-6.1-sol | Turret (never moves) | 15.81 | 11.33 | +4.47 (+1.69 to +7.08) | 0.015 | 16 | 5 |
| gpt-6.1-sol | Careful hint follower | 15.81 | 13.14 | +2.67 (+1.08 to +4.47) | 0.010 | 16 | 4 |

