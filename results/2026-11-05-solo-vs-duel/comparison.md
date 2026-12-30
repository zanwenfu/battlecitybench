# Does a model's single-player result predict its head-to-head result?

All from archived games, no model called. Single player: 105 games a model (every map x variations 6-8, prompt v1.2). Duel: 700 games (every map x variation 6, each pair from both sides). Only these 5 models played both.

## 1. Across the five models

| Model | Kills a game, alone | Wins of 105, alone | Duel rating | Duel points share |
|---|---|---|---|---|
| gpt-6.1-sol | 15.45 | 49 | +2.14 | 0.889 |
| Claude Opus 5.5 | 15.69 | 54 | +1.20 | 0.727 |
| gpt-6-luna | 10.24 | 18 | -0.09 | 0.468 |
| Claude Haiku 5.5 | 10.43 | 11 | -0.65 | 0.359 |
| TypeSafe Jev 1.14 | 4.67 | 1 | -2.60 | 0.057 |

| Alone, measured by | Rank correlation with the duel rating | Exact p (5 models) | 95% range, resampling the 35 maps | Straight-line correlation |
|---|---|---|---|---|
| Kills a game (the recommended main measure) | +0.80 | 0.133 | +0.80 to +1.00 | +0.97 |
| Wins | +0.90 | 0.083 | +0.87 to +1.00 | +0.92 |

## 2. Within one model: does it win duels on the maps where it does well alone?

Each model's 35 maps: kills a game alone on the map against its points share in that map's 8 duels. Permutation p (10,000), not corrected.

| Model | Rank correlation | p |
|---|---|---|
| gpt-6.1-sol | +0.03 | 0.884 |
| Claude Opus 5.5 | -0.24 | 0.166 |
| gpt-6-luna | +0.12 | 0.487 |
| Claude Haiku 5.5 | +0.31 | 0.060 |
| TypeSafe Jev 1.14 | -0.24 | 0.160 |

## 3. On one map: does the stronger model alone beat the weaker one on that same map?

Of the 674 decided duels (draws left out):

- The model with more kills alone **overall** won 80.7% (95% range 77.7-83.7).
- The model with more kills alone **on that map** won 82.5% of the 651 with no tie (95% range 79.0-85.9).
- Where the two disagree (73 duels: the overall weaker model did better alone on that map), the model better on that map won 53.4%.

## 4. Each pair: does the gap alone match the gap in the duel?

| Pair | Kills a game alone, first - second | First's share of points in their 70 duels |
|---|---|---|
| gpt-6.1-sol / Claude Opus 5.5 | -0.24 | 0.686 |
| gpt-6.1-sol / gpt-6-luna | +5.21 | 0.929 |
| gpt-6.1-sol / Claude Haiku 5.5 | +5.02 | 0.943 |
| gpt-6.1-sol / TypeSafe Jev 1.14 | +10.78 | 1.000 |
| Claude Opus 5.5 / gpt-6-luna | +5.45 | 0.750 |
| Claude Opus 5.5 / Claude Haiku 5.5 | +5.26 | 0.871 |
| Claude Opus 5.5 / TypeSafe Jev 1.14 | +11.02 | 0.971 |
| gpt-6-luna / Claude Haiku 5.5 | -0.19 | 0.621 |
| gpt-6-luna / TypeSafe Jev 1.14 | +5.57 | 0.929 |
| Claude Haiku 5.5 / TypeSafe Jev 1.14 | +5.76 | 0.871 |

Across these 10 pairs: rank correlation +0.65, straight-line +0.85 (the pairs share models, so this is descriptive).

## 5. The power-up race (three models only, so descriptive)

| Model | Kills a game, alone | Race points a game | Race games |
|---|---|---|---|
| gpt-6-luna | 10.24 | 13.6 | 64 |
| Claude Haiku 5.5 | 10.43 | 13.4 | 64 |
| TypeSafe Jev 1.14 | 4.67 | 6.8 | 64 |

Opus and gpt-6.1-sol have not played the race.

