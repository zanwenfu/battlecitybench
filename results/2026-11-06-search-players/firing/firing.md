# The gun in real time: how much of a game the order had it firing

Exploratory. Fire share is frames under an order with fire on, over the game's frames; the frames before the first answer count as not firing, so a long game raises it for any player, even the tank that always fires. So the second share and the correlations that matter count only from the first answer on. Rank correlations across a player's 35 games (one game a map).

| Player | Kills / game | Fire share, whole game | Fire share, after first answer | Drive order share | Answers / game | First answer, s | Whole-game share with kills | After-first share with kills | ...with kills, map mean removed | ...with kills a minute |
|---|---|---|---|---|---|---|---|---|---|---|
| Opus, medium | 6.17 | 0.60 | 0.70 | 0.60 | 6.4 | 7.3 | +0.76 | +0.73 | +0.67 | +0.67 |
| Sol, medium | 3.74 | 0.77 | 0.84 | 0.81 | 9.1 | 2.8 | +0.62 | +0.28 | -0.01 | +0.34 |
| Luna, medium | 4.43 | 0.47 | 0.67 | 0.49 | 2.5 | 16.0 | +0.80 | +0.68 | +0.51 | +0.73 |
| Haiku, medium | 3.17 | 0.34 | 0.36 | 0.45 | 12.5 | 2.2 | +0.76 | +0.74 | +0.47 | +0.80 |
| Sonnet, medium | 5.06 | 0.54 | 0.57 | 0.33 | 26.0 | 2.6 | +0.65 | +0.61 | +0.60 | +0.61 |
| GLM 5, none set | 2.26 | 0.44 | 0.52 | 0.63 | 19.2 | 3.1 | +0.13 | -0.11 | -0.17 | -0.01 |
| Jev, none | 5.43 | 0.18 | 0.18 | 0.58 | 234.0 | 0.8 | +0.46 | +0.45 | +0.38 | +0.55 |
| Opus, low | 4.23 | 0.61 | 0.66 | 0.52 | 17.1 | 2.9 | +0.66 | +0.62 | +0.48 | +0.54 |
| Sol, low | 4.74 | 0.76 | 0.84 | 0.77 | 12.3 | 3.6 | +0.28 | +0.07 | -0.17 | +0.05 |
| Luna, low | 2.74 | 0.52 | 0.60 | 0.71 | 9.4 | 4.1 | +0.69 | +0.59 | +0.31 | +0.63 |
| Haiku, low | 3.54 | 0.31 | 0.33 | 0.40 | 39.8 | 1.7 | +0.62 | +0.58 | +0.56 | +0.62 |
| Search, free thinking, 0.25 s | 12.54 | 0.72 | 0.73 | 0.67 | 214.5 | 0.9 | -0.20 | -0.27 | -0.37 | -0.02 |
| Search, free thinking, 0.5 s | 15.11 | 0.79 | 0.81 | 0.75 | 126.0 | 1.1 | -0.11 | -0.18 | -0.10 | -0.31 |
| Search, free thinking, 1 s | 12.86 | 0.87 | 0.91 | 0.82 | 55.7 | 1.6 | -0.09 | -0.37 | -0.40 | -0.21 |
| Search, free thinking, 2 s | 9.83 | 0.90 | 0.95 | 0.79 | 27.4 | 2.6 | +0.40 | +0.08 | -0.07 | +0.08 |
| Search, free thinking, 4 s | 8.06 | 0.85 | 0.95 | 0.75 | 13.0 | 4.6 | +0.83 | +0.32 | +0.30 | +0.48 |
| Search, free thinking, 8 s | 7.66 | 0.79 | 0.96 | 0.72 | 6.5 | 8.6 | +0.74 | +0.28 | +0.11 | +0.34 |
| Search, free thinking, 16 s | 8.63 | 0.70 | 0.95 | 0.62 | 3.9 | 16.5 | +0.67 | +0.19 | +0.08 | +0.34 |
| Search, limited thinking, 0.25 s | 6.31 | 0.64 | 0.66 | 0.62 | 146.5 | 0.9 | +0.49 | +0.44 | +0.19 | +0.54 |
| Search, limited thinking, 0.5 s | 9.51 | 0.77 | 0.79 | 0.77 | 86.8 | 1.1 | +0.03 | -0.10 | -0.17 | +0.04 |
| Search, limited thinking, 1 s | 11.91 | 0.85 | 0.88 | 0.81 | 53.8 | 1.6 | +0.08 | -0.05 | +0.04 | +0.09 |
| Search, limited thinking, 2 s | 8.54 | 0.88 | 0.94 | 0.82 | 24.2 | 2.6 | +0.57 | +0.28 | +0.05 | +0.38 |
| Search, limited thinking, 4 s | 7.23 | 0.87 | 0.97 | 0.77 | 11.9 | 4.6 | +0.59 | -0.05 | -0.08 | +0.02 |
| Search, limited thinking, 8 s | 8.94 | 0.81 | 0.97 | 0.68 | 7.3 | 8.6 | +0.73 | +0.02 | +0.02 | +0.10 |
| Search, limited thinking, 16 s | 7.40 | 0.67 | 0.95 | 0.58 | 3.4 | 16.5 | +0.68 | +0.12 | +0.06 | +0.13 |
| Search, rules only, limited, 0.25 s | 5.40 | 0.63 | 0.65 | 0.61 | 133.5 | 0.9 | +0.41 | +0.34 | +0.16 | +0.35 |
| Search, rules only, limited, 0.5 s | 5.97 | 0.79 | 0.82 | 0.80 | 67.3 | 1.1 | +0.41 | +0.28 | +0.04 | +0.33 |
| Search, rules only, limited, 1 s | 7.09 | 0.86 | 0.91 | 0.86 | 36.7 | 1.6 | +0.27 | +0.00 | -0.11 | +0.01 |
| Search, rules only, limited, 2 s | 4.26 | 0.83 | 0.91 | 0.78 | 17.5 | 2.6 | +0.60 | +0.24 | -0.07 | +0.38 |
| Search, rules only, limited, 4 s | 5.80 | 0.80 | 0.93 | 0.75 | 10.4 | 4.6 | +0.45 | -0.14 | -0.04 | -0.04 |
| Search, rules only, limited, 8 s | 5.49 | 0.73 | 0.94 | 0.69 | 5.3 | 8.6 | +0.63 | +0.17 | +0.20 | +0.25 |
| Search, rules only, limited, 16 s | 6.17 | 0.58 | 0.85 | 0.53 | 3.3 | 16.5 | +0.83 | +0.54 | +0.51 | +0.67 |
| Search on opus's delays | 6.29 | 0.80 | 0.95 | 0.74 | 6.9 | 7.3 | +0.67 | +0.14 | +0.15 | +0.29 |
| Search on sol's delays | 4.97 | 0.86 | 0.94 | 0.81 | 11.2 | 2.8 | +0.49 | +0.18 | +0.02 | +0.21 |
| Search on luna's delays | 3.34 | 0.50 | 0.78 | 0.53 | 2.6 | 16.0 | +0.72 | +0.44 | +0.29 | +0.44 |
| Search on haiku's delays | 6.66 | 0.89 | 0.95 | 0.84 | 14.2 | 2.2 | +0.57 | +0.12 | +0.09 | +0.29 |
| Search on sonnet's delays | 8.77 | 0.89 | 0.95 | 0.83 | 28.3 | 2.6 | +0.46 | +0.09 | -0.04 | +0.17 |
| Search on glm5's delays | 7.11 | 0.84 | 0.91 | 0.83 | 28.1 | 3.1 | +0.50 | -0.04 | -0.01 | +0.08 |
| Search on jev's delays | 6.49 | 0.56 | 0.58 | 0.54 | 207.0 | 0.8 | +0.47 | +0.41 | +0.20 | +0.54 |
| Search on opus-low's delays | 7.97 | 0.85 | 0.91 | 0.79 | 21.9 | 2.9 | +0.25 | -0.05 | -0.09 | +0.11 |
| Search on sol-low's delays | 6.94 | 0.88 | 0.95 | 0.83 | 16.0 | 3.6 | +0.24 | -0.10 | -0.16 | +0.08 |
| Search on luna-low's delays | 6.46 | 0.84 | 0.94 | 0.76 | 12.5 | 4.1 | +0.44 | -0.05 | -0.06 | +0.11 |
| Search on haiku-low's delays | 7.51 | 0.86 | 0.90 | 0.84 | 36.6 | 1.7 | +0.44 | +0.09 | -0.02 | +0.15 |
| Careful script, 0.25s | 7.31 | 0.87 | 0.89 | 0.32 | 165.3 | 0.9 | -0.09 | -0.17 | -0.17 | -0.28 |
| Never-moving tank, 0.25s | 9.86 | 0.98 | 1.00 | 0.00 | 248.3 | 0.9 | +0.83 | - | - | - |
| Careful script, 0.5s | 6.54 | 0.88 | 0.90 | 0.31 | 81.2 | 1.1 | +0.13 | +0.04 | +0.08 | -0.01 |
| Never-moving tank, 0.5s | 9.49 | 0.98 | 1.00 | 0.00 | 124.6 | 1.1 | +0.67 | - | - | - |
| Careful script, 1s | 4.89 | 0.83 | 0.87 | 0.34 | 37.8 | 1.6 | -0.07 | -0.21 | -0.25 | -0.22 |
| Never-moving tank, 1s | 10.14 | 0.97 | 1.00 | 0.00 | 64.8 | 1.6 | +0.67 | - | - | - |
| Careful script, 2s | 4.06 | 0.79 | 0.85 | 0.28 | 19.3 | 2.6 | +0.19 | +0.07 | +0.04 | +0.01 |
| Never-moving tank, 2s | 10.80 | 0.95 | 1.00 | 0.00 | 34.3 | 2.6 | +0.82 | - | - | - |
| Careful script, 4s | 5.66 | 0.75 | 0.84 | 0.28 | 10.9 | 4.6 | +0.10 | -0.01 | -0.11 | -0.15 |
| Never-moving tank, 4s | 10.40 | 0.92 | 1.00 | 0.00 | 16.1 | 4.6 | +0.81 | - | - | - |
| Careful script, 8s | 5.63 | 0.67 | 0.82 | 0.24 | 5.9 | 8.6 | +0.17 | -0.06 | +0.08 | +0.01 |
| Never-moving tank, 8s | 10.20 | 0.86 | 1.00 | 0.00 | 8.6 | 8.6 | +0.68 | - | - | - |
| Careful script, 16s | 5.97 | 0.56 | 0.84 | 0.14 | 3.1 | 16.5 | +0.53 | -0.02 | -0.01 | +0.08 |
| Never-moving tank, 16s | 8.37 | 0.69 | 0.97 | 0.00 | 3.7 | 16.5 | +0.77 | +0.27 | +0.22 | +0.27 |

Across the 11 model settings, rank correlation of mean after-first fire share with mean kills: +0.22.
