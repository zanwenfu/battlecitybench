# How big a change 12 games a model can show

Built by `tools/power.py` on the cluster from Table 1's games on the 12 core maps x variations 6-8 (per game: `normal-shots-per-game.csv`). The noise of a paired difference is the spread between two variations of the same map; the smallest change found 80% of the time at the 5% level, with the map as the unit, is (1.96 + 0.84) x SD / sqrt(12). A game under the rule stops at its 30th bullet, so its rate rests on fewer bullets: read these as a floor. Bullets are counted from the outcome lines (a little low; see `shots.md`).

| Model | Bullets a game, variation 6 | Kills a bullet, variation 6 | Smallest change 12 maps can show: kills a bullet | the same, kills a game |
|---|---|---|---|---|
| Opus | 71.2 | 0.235 | 0.049 | 2.64 |
| Sol | 67.8 | 0.240 | 0.045 | 4.78 |
| Sonnet | 44.5 | 0.255 | 0.056 | 3.12 |
| Luna | 58.0 | 0.221 | 0.066 | 4.89 |
| Haiku | 35.5 | 0.322 | 0.088 | 3.84 |
| GLM | 42.0 | 0.232 | 0.059 | 4.26 |
| Jev | 18.1 | 0.396 | 0.140 | 4.61 |

For scale: the scripts that keep their habit hit 0.12-0.14 kills a bullet and the thrifty one 0.34-0.36, a gap of about 0.2. So kills a bullet can show a change several times smaller than that, where kills a game (2.6-4.9) cannot show much.
