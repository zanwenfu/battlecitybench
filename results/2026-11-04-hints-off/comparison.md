# The hint study: prompt 1.2-nohints against v1.2, the same games

Paired by map and variation; differences are no-hints minus v1.2; 95% CI by resampling maps; exact sign-flip test on per-map sums; Holm over the 8 tests of the 35 maps.

## Claude Haiku 5.5: 105 games on 35 maps

| Measure | v1.2 (hints) | 1.2-nohints | Difference a game (95% CI) | Maps worse / better / same | Sign-flip p | Holm |
|---|---|---|---|---|---|---|
| Kills | 10.43 a game | 8.35 a game | -2.08 (-3.48 to -0.68) | 25 / 10 / 0 | 0.008 | 0.059 |
| Wins | 11 | 4 | -0.07 (-0.16 to +0.01) | 4 / 2 / 29 | 0.250 | 0.750 |
| Eagle lost | 16 | 43 | +0.26 (+0.15 to +0.35) | 24 / 2 / 9 | <0.001 | <0.001 |
| Lives lost | 2.62 a game | 2.30 a game | -0.31 (-0.52 to -0.10) | 8 / 23 / 4 | 0.012 | 0.071 |

## gpt-6-luna: 105 games on 35 maps

| Measure | v1.2 (hints) | 1.2-nohints | Difference a game (95% CI) | Maps worse / better / same | Sign-flip p | Holm |
|---|---|---|---|---|---|---|
| Kills | 10.24 a game | 9.30 a game | -0.94 (-2.26 to +0.37) | 23 / 11 / 1 | 0.187 | 0.749 |
| Wins | 18 | 10 | -0.08 (-0.15 to -0.01) | 8 / 2 / 25 | 0.076 | 0.381 |
| Eagle lost | 7 | 13 | +0.06 (-0.03 to +0.15) | 6 / 3 / 26 | 0.316 | 0.750 |
| Lives lost | 2.65 a game | 2.72 a game | +0.08 (-0.10 to +0.28) | 11 / 7 / 17 | 0.511 | 0.750 |

## The two map sets separately (a check that the first look was not a fluke)

### Claude Haiku 5.5: the 12 core maps (read first), 36 games

| Measure | v1.2 (hints) | 1.2-nohints | Difference a game (95% CI) | Maps worse / better / same | Sign-flip p | Holm |
|---|---|---|---|---|---|---|
| Kills | 12.06 a game | 9.53 a game | -2.53 (-5.19 to +0.31) | 9 / 3 / 0 | 0.120 | - |
| Wins | 6 | 0 | -0.17 (-0.42 to +0.00) | 2 / 0 / 10 | 0.500 | - |
| Eagle lost | 3 | 15 | +0.33 (+0.17 to +0.47) | 8 / 0 / 4 | 0.008 | - |
| Lives lost | 2.64 a game | 2.36 a game | -0.28 (-0.72 to +0.19) | 4 / 6 / 2 | 0.336 | - |

### Claude Haiku 5.5: the other 23 maps (played after), 69 games

| Measure | v1.2 (hints) | 1.2-nohints | Difference a game (95% CI) | Maps worse / better / same | Sign-flip p | Holm |
|---|---|---|---|---|---|---|
| Kills | 9.58 a game | 7.74 a game | -1.84 (-3.33 to -0.26) | 16 / 7 / 0 | 0.038 | - |
| Wins | 5 | 4 | -0.01 (-0.10 to +0.06) | 2 / 2 / 19 | 1.000 | - |
| Eagle lost | 13 | 28 | +0.22 (+0.09 to +0.33) | 16 / 2 / 5 | 0.005 | - |
| Lives lost | 2.61 a game | 2.28 a game | -0.33 (-0.55 to -0.09) | 4 / 17 / 2 | 0.017 | - |

### gpt-6-luna: the 12 core maps (read first), 36 games

| Measure | v1.2 (hints) | 1.2-nohints | Difference a game (95% CI) | Maps worse / better / same | Sign-flip p | Holm |
|---|---|---|---|---|---|---|
| Kills | 11.92 a game | 10.97 a game | -0.94 (-3.00 to +1.06) | 7 / 5 / 0 | 0.398 | - |
| Wins | 7 | 3 | -0.11 (-0.25 to +0.03) | 4 / 1 / 7 | 0.312 | - |
| Eagle lost | 1 | 4 | +0.08 (-0.06 to +0.25) | 2 / 1 / 9 | 0.500 | - |
| Lives lost | 2.64 a game | 2.72 a game | +0.08 (-0.28 to +0.44) | 5 / 3 / 4 | 0.781 | - |

### gpt-6-luna: the other 23 maps (played after), 69 games

| Measure | v1.2 (hints) | 1.2-nohints | Difference a game (95% CI) | Maps worse / better / same | Sign-flip p | Holm |
|---|---|---|---|---|---|---|
| Kills | 9.36 a game | 8.42 a game | -0.94 (-2.74 to +0.78) | 16 / 6 / 1 | 0.324 | - |
| Wins | 11 | 7 | -0.06 (-0.14 to +0.01) | 4 / 1 / 18 | 0.312 | - |
| Eagle lost | 6 | 9 | +0.04 (-0.06 to +0.14) | 4 / 2 / 17 | 0.625 | - |
| Lives lost | 2.65 a game | 2.72 a game | +0.07 (-0.13 to +0.30) | 6 / 4 / 13 | 0.666 | - |

## Without hints, against the scripts with no model (the same games)

| Player | Script | Player's kills a game | Script's | Difference (95% CI) | Sign-flip p | Player's wins | Script's |
|---|---|---|---|---|---|---|---|
| Claude Haiku 5.5 | Turret (never moves) | 8.35 | 9.25 | -0.90 (-2.25 to +0.52) | 0.224 | 4 | 9 |
| Claude Haiku 5.5 | Careful hint follower | 8.35 | 11.06 | -2.70 (-3.85 to -1.57) | <0.001 | 4 | 12 |
| gpt-6-luna | Turret (never moves) | 9.30 | 9.25 | +0.05 (-1.92 to +1.92) | 0.970 | 10 | 9 |
| gpt-6-luna | Careful hint follower | 9.30 | 11.06 | -1.76 (-2.89 to -0.60) | 0.006 | 10 | 12 |

