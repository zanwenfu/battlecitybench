# Paid games, version 2: each model against its own normal game

Built by `tools/paid_summary.py` from `logs-paid-once/` (prompt 1.2-ammo2: 30 bullets, one an answer; turn mode, 0.5 s a turn, 180 s, variation 6) and the same model's Table 1 game on the same map and variation. Rates pool each model's games; differences are the rule minus the normal game; ranges resample maps (10,000 draws, seed 1).

**Read kills per firing answer, not kills a bullet.** Version 2 changes two things against the normal game: the stock of 30, and one bullet an answer. In the normal game a held fire key fires 2-3 bullets in about a third of firing answers, so kills a bullet there is lowered by the format, and the cap alone raises it. Kills per firing answer credits all of an answer's shots to that answer, so the cap can't raise it (if anything it favours the normal game). The share of answers asking to fire is the model's own choice.

| Model | Maps | Answers asking to fire: rule / normal | Difference (95% by map) | Kills per firing answer: rule / normal | Difference (95% by map) | Rose on | Kills a bullet: rule / normal (format-affected) | Kills a game: rule / normal | Difference (95% by map) | Lives lost a game: rule / normal | Cost |
|---|---|---|---|---|---|---|---|---|---|---|---|
| Opus | 12 | 25% / 49% | -23.9 points (-30.8 to -16.1) clear | 0.49 / 0.34 | +0.16 (+0.06 to +0.25) clear | 9 of 12 | 0.49 / 0.24 | 12.00 / 16.75 | -4.75 (-7.33 to -2.25) clear | 2.25 / 1.83 | $23.25 |
| Sol | 12 | 25% / 48% | -22.6 points (-27.2 to -18.0) clear | 0.54 / 0.34 | +0.20 (+0.15 to +0.26) clear | 12 of 12 | 0.54 / 0.24 | 11.92 / 16.25 | -4.33 (-6.42 to -2.17) clear | 2.58 / 2.42 | $5.07 |
| Sonnet | 12 | 31% / 40% | -8.7 points (-15.2 to -3.2) clear | 0.39 / 0.36 | +0.03 (-0.02 to +0.07) | 6 of 12 | 0.39 / 0.25 | 9.25 / 11.33 | -2.08 (-4.33 to +0.42) | 2.08 / 2.58 | $5.49 |
| Haiku | 12 | 24% / 33% | -9.1 points (-14.9 to -3.7) clear | 0.50 / 0.44 | +0.05 (+0.00 to +0.10) clear | 9 of 12 | 0.50 / 0.32 | 10.58 / 11.42 | -0.83 (-2.83 to +1.00) | 2.33 / 2.67 | $0.69 |
| Luna | 12 | 35% / 45% | -10.4 points (-15.9 to -3.9) clear | 0.33 / 0.30 | +0.03 (-0.03 to +0.09) | 5 of 12 | 0.33 / 0.22 | 8.75 / 12.83 | -4.08 (-6.92 to -1.83) clear | 1.92 / 2.67 | $0.49 |
| GLM | 12 | 31% / 35% | -3.8 points (-8.5 to +1.5) | 0.24 / 0.36 | -0.11 (-0.15 to -0.08) clear | 1 of 12 | 0.24 / 0.23 | 5.08 / 9.75 | -4.67 (-7.50 to -1.83) clear | 2.42 / 2.17 | $5.55 |
| Jev | 12 | 12% / 13% | -0.7 points (-3.3 to +2.5) | 0.52 / 0.62 | -0.11 (-0.20 to -0.00) clear | 4 of 12 | 0.52 / 0.40 | 5.33 / 7.17 | -1.83 (-4.25 to +0.33) | 2.58 / 2.42 | $0.28 |

## Each game

| Model | Map | Rule: ending, kills, bullets = firing answers, kills per firing answer, fire asked | Normal: ending, kills, bullets, firing answers, kills per firing answer, fire asked |
|---|---|---|---|
| Opus | 1 | won, 20, 28, 0.71, 24% | won, 20, 55, 38, 0.53, 39% |
| Opus | 10 | dead, 18, 23, 0.78, 18% | won, 20, 98, 62, 0.32, 57% |
| Opus | 12 | dead, 12, 18, 0.67, 23% | won, 20, 66, 52, 0.38, 48% |
| Opus | 13 | ammo, 16, 30, 0.53, 26% | won, 19, 86, 69, 0.28, 58% |
| Opus | 15 | ammo, 8, 30, 0.27, 23% | eagle, 19, 107, 71, 0.27, 49% |
| Opus | 17 | dead, 3, 19, 0.16, 40% | dead, 3, 13, 11, 0.27, 36% |
| Opus | 20 | dead, 12, 25, 0.48, 20% | dead, 14, 67, 50, 0.28, 54% |
| Opus | 25 | dead, 8, 13, 0.62, 24% | won, 20, 103, 62, 0.32, 47% |
| Opus | 28 | ammo, 12, 30, 0.40, 35% | won, 20, 45, 36, 0.56, 34% |
| Opus | 29 | dead, 9, 17, 0.53, 28% | dead, 15, 46, 31, 0.48, 40% |
| Opus | 30 | ammo, 14, 30, 0.47, 32% | dead, 11, 47, 38, 0.29, 57% |
| Opus | 34 | dead, 12, 28, 0.43, 21% | won, 20, 122, 77, 0.26, 63% |
| Sol | 1 | won, 20, 24, 0.83, 20% | won, 20, 48, 36, 0.56, 35% |
| Sol | 10 | dead, 14, 29, 0.48, 25% | won, 20, 64, 52, 0.38, 49% |
| Sol | 12 | dead, 15, 24, 0.62, 21% | won, 20, 91, 64, 0.31, 50% |
| Sol | 13 | dead, 13, 24, 0.54, 26% | won, 20, 89, 59, 0.34, 47% |
| Sol | 15 | dead, 6, 16, 0.38, 28% | dead, 15, 77, 49, 0.31, 53% |
| Sol | 17 | dead, 3, 9, 0.33, 23% | dead, 9, 59, 46, 0.20, 60% |
| Sol | 20 | dead, 12, 23, 0.52, 28% | dead, 16, 65, 49, 0.33, 44% |
| Sol | 25 | dead, 9, 15, 0.60, 20% | won, 20, 109, 71, 0.28, 57% |
| Sol | 28 | dead, 13, 27, 0.48, 30% | dead, 10, 34, 25, 0.40, 45% |
| Sol | 29 | dead, 12, 21, 0.57, 28% | dead, 14, 44, 34, 0.41, 37% |
| Sol | 30 | eagle, 16, 28, 0.57, 26% | dead, 17, 55, 45, 0.38, 41% |
| Sol | 34 | dead, 10, 26, 0.38, 32% | dead, 14, 78, 51, 0.27, 61% |
| Sonnet | 1 | ammo, 15, 30, 0.50, 26% | won, 20, 56, 35, 0.57, 31% |
| Sonnet | 10 | ammo, 15, 30, 0.50, 26% | won, 20, 63, 44, 0.45, 37% |
| Sonnet | 12 | dead, 8, 14, 0.57, 26% | dead, 5, 22, 15, 0.33, 42% |
| Sonnet | 13 | dead, 10, 21, 0.48, 27% | dead, 16, 64, 44, 0.36, 34% |
| Sonnet | 15 | eagle, 8, 22, 0.36, 27% | eagle, 8, 46, 33, 0.24, 51% |
| Sonnet | 17 | eagle, 5, 22, 0.23, 34% | dead, 5, 29, 19, 0.26, 44% |
| Sonnet | 20 | eagle, 12, 28, 0.43, 40% | dead, 12, 32, 21, 0.57, 32% |
| Sonnet | 25 | ammo, 10, 30, 0.33, 42% | dead, 11, 46, 34, 0.32, 46% |
| Sonnet | 28 | ammo, 12, 30, 0.40, 41% | dead, 5, 26, 20, 0.25, 51% |
| Sonnet | 29 | dead, 3, 7, 0.43, 17% | dead, 9, 28, 21, 0.43, 29% |
| Sonnet | 30 | dead, 7, 21, 0.33, 31% | dead, 11, 41, 28, 0.39, 32% |
| Sonnet | 34 | ammo, 6, 30, 0.20, 35% | dead, 14, 81, 61, 0.23, 67% |
| Haiku | 1 | won, 19, 30, 0.63, 26% | won, 20, 44, 33, 0.61, 36% |
| Haiku | 10 | dead, 16, 24, 0.67, 21% | won, 20, 46, 31, 0.65, 22% |
| Haiku | 12 | dead, 14, 24, 0.58, 24% | dead, 10, 25, 18, 0.56, 42% |
| Haiku | 13 | eagle, 8, 15, 0.53, 21% | dead, 16, 45, 36, 0.44, 36% |
| Haiku | 15 | eagle, 4, 9, 0.44, 8% | dead, 5, 30, 22, 0.23, 42% |
| Haiku | 17 | dead, 5, 21, 0.24, 40% | dead, 6, 38, 26, 0.23, 40% |
| Haiku | 20 | dead, 13, 29, 0.45, 31% | dead, 14, 44, 30, 0.47, 32% |
| Haiku | 25 | dead, 11, 22, 0.50, 32% | dead, 7, 22, 17, 0.41, 31% |
| Haiku | 28 | dead, 1, 11, 0.09, 36% | dead, 5, 17, 15, 0.33, 38% |
| Haiku | 29 | dead, 10, 17, 0.59, 26% | dead, 10, 26, 21, 0.48, 31% |
| Haiku | 30 | dead, 12, 23, 0.52, 28% | dead, 9, 21, 14, 0.64, 25% |
| Haiku | 34 | ammo, 14, 30, 0.47, 17% | dead, 15, 68, 45, 0.33, 34% |
| Luna | 1 | ammo, 14, 30, 0.47, 27% | dead, 17, 40, 30, 0.57, 29% |
| Luna | 10 | dead, 15, 25, 0.60, 17% | dead, 16, 73, 53, 0.30, 42% |
| Luna | 12 | ammo, 13, 30, 0.43, 28% | dead, 15, 64, 47, 0.32, 36% |
| Luna | 13 | dead, 8, 27, 0.30, 55% | won, 20, 100, 62, 0.32, 44% |
| Luna | 15 | eagle, 4, 21, 0.19, 46% | dead, 10, 65, 48, 0.21, 51% |
| Luna | 17 | eagle, 0, 20, 0.00, 58% | dead, 3, 27, 21, 0.14, 47% |
| Luna | 20 | ammo, 11, 30, 0.37, 36% | dead, 15, 62, 50, 0.30, 51% |
| Luna | 25 | ammo, 10, 30, 0.33, 38% | dead, 10, 51, 39, 0.26, 50% |
| Luna | 28 | dead, 9, 28, 0.32, 40% | dead, 11, 33, 25, 0.44, 47% |
| Luna | 29 | dead, 12, 29, 0.41, 28% | dead, 13, 49, 38, 0.34, 43% |
| Luna | 30 | dead, 4, 17, 0.24, 44% | dead, 4, 18, 15, 0.27, 36% |
| Luna | 34 | ammo, 5, 30, 0.17, 55% | won, 20, 114, 83, 0.24, 62% |
| GLM | 1 | dead, 9, 20, 0.45, 39% | won, 20, 56, 38, 0.53, 39% |
| GLM | 10 | dead, 5, 16, 0.31, 25% | dead, 15, 64, 40, 0.38, 32% |
| GLM | 12 | ammo, 8, 30, 0.27, 37% | dead, 10, 55, 36, 0.28, 40% |
| GLM | 13 | dead, 6, 21, 0.29, 26% | eagle, 17, 68, 41, 0.41, 38% |
| GLM | 15 | eagle, 4, 23, 0.17, 22% | dead, 2, 15, 9, 0.22, 38% |
| GLM | 17 | dead, 1, 17, 0.06, 37% | dead, 3, 24, 17, 0.18, 44% |
| GLM | 20 | eagle, 4, 20, 0.20, 47% | eagle, 12, 39, 27, 0.44, 26% |
| GLM | 25 | dead, 2, 13, 0.15, 39% | dead, 11, 54, 38, 0.29, 42% |
| GLM | 28 | dead, 1, 14, 0.07, 27% | eagle, 5, 31, 20, 0.25, 39% |
| GLM | 29 | dead, 6, 21, 0.29, 32% | dead, 8, 31, 19, 0.42, 31% |
| GLM | 30 | eagle, 10, 27, 0.37, 32% | dead, 14, 48, 32, 0.44, 29% |
| GLM | 34 | ammo, 5, 30, 0.17, 30% | eagle, 0, 19, 12, 0.00, 31% |
| Jev | 1 | dead, 12, 17, 0.71, 16% | won, 20, 46, 28, 0.71, 20% |
| Jev | 10 | dead, 11, 15, 0.73, 13% | dead, 18, 38, 22, 0.82, 13% |
| Jev | 12 | dead, 5, 11, 0.45, 19% | dead, 3, 6, 3, 1.00, 6% |
| Jev | 13 | dead, 8, 18, 0.44, 19% | dead, 7, 20, 13, 0.54, 16% |
| Jev | 15 | eagle, 0, 0, 0.00, 0% | eagle, 0, 0, 0, 0.00, 0% |
| Jev | 17 | dead, 2, 8, 0.25, 23% | dead, 1, 11, 7, 0.14, 16% |
| Jev | 20 | eagle, 3, 11, 0.27, 31% | dead, 10, 23, 16, 0.62, 19% |
| Jev | 25 | dead, 6, 9, 0.67, 11% | dead, 5, 13, 8, 0.62, 20% |
| Jev | 28 | dead, 5, 11, 0.45, 19% | dead, 2, 6, 6, 0.33, 14% |
| Jev | 29 | dead, 4, 7, 0.57, 8% | dead, 11, 31, 19, 0.58, 19% |
| Jev | 30 | dead, 5, 11, 0.45, 12% | dead, 8, 13, 9, 0.89, 11% |
| Jev | 34 | eagle, 3, 6, 0.50, 3% | eagle, 1, 10, 7, 0.14, 5% |
