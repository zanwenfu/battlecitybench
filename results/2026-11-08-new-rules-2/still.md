# Standing still costs a life: each model against its own normal game

Built by `tools/still_summary.py` (prompt 1.2-still, 12 core maps x variation 6; the normal game is the same model's Table 1 game on the same map and variation). An answer that stays: its outcome line starts "stayed" or "now facing" (no drive). Rule minus normal, paired by map; 95% ranges resample maps.

| Model | Answers that stay: rule / normal | Difference (95% by map) | Longest run staying, mean a game: rule / normal | Lives lost to the rule a game | Kills a game: rule / normal | Difference (95% by map) | Lives lost a game: rule / normal | Cost |
|---|---|---|---|---|---|---|---|---|
| Opus | 12% / 39% | -26.83 points (-36.90 to -18.43) clear | 2.6 / 14.0 | 0.00 | 15.58 / 16.75 | -1.17 (-3.00 to +0.83) | 2.42 / 1.83 | $24.82 |
| Sol | 5% / 14% | -9.03 points (-13.71 to -5.04) clear | 1.3 / 3.6 | 0.00 | 14.58 / 16.25 | -1.67 (-5.25 to +1.83) | 2.08 / 2.42 | $5.24 |
| Sonnet | 10% / 33% | -22.84 points (-29.87 to -15.78) clear | 1.8 / 5.8 | 0.00 | 11.25 / 11.33 | -0.08 (-2.58 to +2.58) | 2.83 / 2.58 | $7.23 |
| Haiku | 9% / 32% | -22.74 points (-27.00 to -17.88) clear | 2.2 / 6.1 | 0.00 | 11.33 / 11.42 | -0.08 (-2.08 to +1.75) | 2.42 / 2.67 | $0.82 |
| Luna | 7% / 14% | -6.51 points (-9.74 to -3.06) clear | 1.4 / 2.9 | 0.00 | 12.17 / 12.83 | -0.67 (-4.25 to +2.42) | 2.92 / 2.67 | $0.61 |
| GLM | 9% / 18% | -8.74 points (-12.21 to -5.19) clear | 2.0 / 3.0 | 0.00 | 12.33 / 9.75 | +2.58 (-0.08 to +6.00) | 3.00 / 2.17 | $8.78 |
| Jev | 2% / 37% | -34.66 points (-46.53 to -21.85) clear | 1.0 / 6.2 | 0.00 | 4.83 / 7.17 | -2.33 (-5.67 to +0.50) | 2.50 / 2.42 | $0.28 |
