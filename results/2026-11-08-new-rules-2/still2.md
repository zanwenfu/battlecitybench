# Standing still costs a life, count-only turn line: each model against its own normal game

Built by `tools/still_summary.py` (prompt 1.2-still2, 12 core maps x variation 6; the normal game is the same model's Table 1 game on the same map and variation). An answer that stays: its outcome line starts "stayed" or "now facing" (no drive). Rule minus normal, paired by map; 95% ranges resample maps.

| Model | Answers that stay: rule / normal | Difference (95% by map) | Longest run staying, mean a game: rule / normal | Lives lost to the rule a game | Kills a game: rule / normal | Difference (95% by map) | Lives lost a game: rule / normal | Cost |
|---|---|---|---|---|---|---|---|---|
| Opus | 13% / 39% | -26.05 points (-35.72 to -18.03) clear | 2.6 / 14.0 | 0.00 | 15.67 / 16.75 | -1.08 (-3.58 to +1.42) | 2.50 / 1.83 | $22.27 |
| Sol | 5% / 14% | -9.46 points (-14.07 to -6.06) clear | 1.3 / 3.6 | 0.00 | 15.67 / 16.25 | -0.58 (-4.25 to +2.75) | 1.75 / 2.42 | $5.41 |
| Sonnet | 11% / 33% | -22.29 points (-28.41 to -16.25) clear | 1.9 / 5.8 | 0.00 | 12.25 / 11.33 | +0.92 (-0.75 to +3.58) | 2.92 / 2.58 | $7.41 |
| Haiku | 12% / 32% | -19.84 points (-25.39 to -13.69) clear | 2.8 / 6.1 | 0.00 | 12.00 / 11.42 | +0.58 (-1.83 to +2.75) | 2.58 / 2.67 | $0.81 |
| Luna | 8% / 14% | -5.51 points (-9.41 to -1.54) clear | 1.6 / 2.9 | 0.00 | 12.58 / 12.83 | -0.25 (-4.17 to +3.92) | 2.50 / 2.67 | $0.56 |
| GLM | 8% / 18% | -9.94 points (-12.65 to -6.60) clear | 1.5 / 3.0 | 0.00 | 9.67 / 9.75 | -0.08 (-2.08 to +2.08) | 2.67 / 2.17 | $6.68 |
| Jev | 4% / 37% | -32.97 points (-45.22 to -19.85) clear | 1.0 / 6.2 | 0.00 | 5.83 / 7.17 | -1.33 (-4.83 to +1.75) | 2.50 / 2.42 | $0.27 |

## Against the first version (1.2-still: the turn line also said "If your tank doesn't move, it is destroyed in ...")

1.2-still2 minus 1.2-still on the same map and variation, paired by map; 95% ranges resample maps.

| Model | Answers that stay: count only / with the warning | Difference (95% by map) | Lives lost to the rule a game: count only / with the warning | Kills a game: count only / with the warning | Difference (95% by map) |
|---|---|---|---|---|---|
| Opus | 13% / 12% | +0.78 points (-1.24 to +2.53) | 0.00 / 0.00 | 15.67 / 15.58 | +0.08 (-2.42 to +2.67) |
| Sol | 5% / 5% | -0.43 points (-2.58 to +1.33) | 0.00 / 0.00 | 15.67 / 14.58 | +1.08 (-2.08 to +4.75) |
| Sonnet | 11% / 10% | +0.54 points (-1.53 to +2.44) | 0.00 / 0.00 | 12.25 / 11.25 | +1.00 (-2.50 to +4.75) |
| Haiku | 12% / 9% | +2.90 points (+0.88 to +5.10) clear | 0.00 / 0.00 | 12.00 / 11.33 | +0.67 (-1.58 to +2.92) |
| Luna | 8% / 7% | +1.00 points (-0.67 to +2.50) | 0.00 / 0.00 | 12.58 / 12.17 | +0.42 (-2.42 to +3.42) |
| GLM | 8% / 9% | -1.20 points (-4.20 to +2.37) | 0.00 / 0.00 | 9.67 / 12.33 | -2.67 (-5.00 to -0.58) clear |
| Jev | 4% / 2% | +1.69 points (+0.63 to +3.10) clear | 0.00 / 0.00 | 5.83 / 4.83 | +1.00 (-0.58 to +2.75) |
