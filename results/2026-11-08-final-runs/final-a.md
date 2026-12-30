# Question 1: hints off, all 7 models (written by tools/final_a.py)

Games without hints a model: Opus 105, Sol 105, Sonnet 105, Haiku 105, Luna 105, GLM 36, Jev 105. Added from the logs: q12-results.tar.xz 246, final-results.tar.xz 138. Kills a game, without minus with, paired by game.

## A1, each model

| Model | Games | Maps | Kills a game: with / without | Without minus with (95% by map) | Maps worse / better | p (sign-flip by map) | Holm over 7 |
|---|---|---|---|---|---|---|---|
| Opus | 105 | 35 | 15.69 / 15.33 | -0.35 (-1.34 to +0.69) | 19 / 12 | 0.5227 (200,000 random) | 1.0000 |
| Sol | 105 | 35 | 15.45 / 15.16 | -0.29 (-1.48 to +0.93) | 18 / 15 | 0.6640 (200,000 random) | 1.0000 |
| Sonnet | 105 | 35 | 10.53 / 7.50 | -3.03 (-4.14 to -1.95) **clear** | 27 / 8 | 0.0000 (200,000 random) | 0.0001 **clear** |
| Haiku | 105 | 35 | 10.43 / 8.35 | -2.08 (-3.44 to -0.63) **clear** | 25 / 10 | 0.0085 (200,000 random) | 0.0342 **clear** |
| Luna | 105 | 35 | 10.24 / 9.30 | -0.94 (-2.30 to +0.40) | 23 / 11 | 0.1875 (200,000 random) | 0.5624 |
| GLM | 36 | 12 | 9.92 / 3.25 | -6.67 (-8.72 to -4.81) **clear** | 12 / 0 | 0.0005 (exact) | 0.0029 **clear** |
| Jev | 105 | 35 | 4.67 / 3.11 | -1.55 (-2.46 to -0.63) **clear** | 27 / 7 | 0.0017 (200,000 random) | 0.0086 **clear** |

## A2, the weaker models against the stronger two

Per map: the mean over the weaker models' games of (without minus with) minus the mean over Opus's and Sol's; negative means the weaker lose more without hints. 95% ranges resample maps.

| Weaker group | Maps | Weaker minus stronger (95% by map) | p (sign-flip by map) |
|---|---|---|---|
| All five (GLM on its 12 maps) | 35 | -1.89 (-2.92 to -0.86) **clear** | 0.0013 (200,000 random) |
| Without GLM | 35 | -1.58 (-2.62 to -0.55) **clear** | 0.0059 (200,000 random) |
| Without Sonnet | 35 | -1.62 (-2.67 to -0.59) **clear** | 0.0045 (200,000 random) |
| Without Haiku | 35 | -1.92 (-2.95 to -0.89) **clear** | 0.0009 (200,000 random) |
| Without Luna | 35 | -2.25 (-3.34 to -1.15) **clear** | 0.0004 (200,000 random) |
| Without Jev | 35 | -2.08 (-3.21 to -0.92) **clear** | 0.0016 (200,000 random) |

## Secondary measures (planned: reported, not claimed)

| Model | Games | Wins: with / without | Eagle lost: with / without |
|---|---|---|---|
| Opus | 105 | 54 / 49 | 5 / 9 |
| Sol | 105 | 49 / 48 | 5 / 0 |
| Sonnet | 105 | 8 / 2 | 16 / 37 |
| Haiku | 105 | 11 / 4 | 16 / 43 |
| Luna | 105 | 18 / 10 | 7 / 13 |
| GLM | 36 | 1 / 0 | 10 / 10 |
| Jev | 105 | 1 / 0 | 11 / 22 |

## A3, the stronger two

- Opus: without minus with -0.35 kills a game; the 95% range rules out a loss of more than 1.34 kills.
- Sol: without minus with -0.29 kills a game; the 95% range rules out a loss of more than 1.48 kills.
