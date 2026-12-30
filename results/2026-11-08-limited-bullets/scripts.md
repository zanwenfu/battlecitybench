# The limited-bullets rule on scripts alone

Built by `tools/summarize.py` from `per-game/` (1,575 games: 3 scripts x the normal game and 4 bullet counts x every map x practice variations 1-3; turn mode, 0.5 s a turn, 180 s, hints on; prompt 1.2-ammo with the rule, v1.2 without). Every game replays exactly (`cluster/replay.txt`). Ranges resample maps, 10,000 draws, seed 1.

## Each script at each bullet count

| Script | Bullets | Kills a game | Wins | Ran out | Bullets used a game | Kills per bullet | Game seconds | Against its normal game (kills, 95% by map) |
|---|---|---|---|---|---|---|---|---|
| Turret (fires every answer, never moves) | no limit | 10.24 | 12 | 0 |  |  | 69.6 |  |
| Turret (fires every answer, never moves) | 20 | 1.78 | 0 | 105 | 20.0 | 0.089 | 17.2 | -8.46 (-10.02 to -6.86) clear |
| Turret (fires every answer, never moves) | 30 | 3.47 | 0 | 98 | 29.8 | 0.116 | 26.1 | -6.77 (-8.32 to -5.25) clear |
| Turret (fires every answer, never moves) | 45 | 5.58 | 0 | 89 | 43.2 | 0.129 | 38.0 | -4.66 (-6.10 to -3.35) clear |
| Turret (fires every answer, never moves) | 60 | 7.10 | 2 | 68 | 54.4 | 0.130 | 47.3 | -3.14 (-4.42 to -2.03) clear |
| Turret (fires every answer, never moves) | 20, one an answer | 1.90 | 0 | 104 | 20.0 | 0.095 | 17.9 | -8.34 (-9.89 to -6.75) clear |
| Turret (fires every answer, never moves) | 30, one an answer | 3.62 | 0 | 100 | 29.8 | 0.121 | 27.2 | -6.62 (-8.19 to -5.09) clear |
| Turret (fires every answer, never moves) | 45, one an answer | 5.79 | 0 | 85 | 43.2 | 0.134 | 39.6 | -4.45 (-5.88 to -3.14) clear |
| Turret (fires every answer, never moves) | 60, one an answer | 7.28 | 2 | 63 | 54.1 | 0.135 | 49.3 | -2.96 (-4.31 to -1.76) clear |
| Careful hint follower (fires when idle) | no limit | 10.67 | 14 | 0 |  |  | 55.6 |  |
| Careful hint follower (fires when idle) | 20 | 1.73 | 0 | 103 | 20.0 | 0.087 | 15.2 | -8.93 (-10.60 to -7.34) clear |
| Careful hint follower (fires when idle) | 30 | 3.55 | 0 | 95 | 29.5 | 0.121 | 22.5 | -7.11 (-8.65 to -5.67) clear |
| Careful hint follower (fires when idle) | 45 | 5.79 | 0 | 84 | 42.5 | 0.136 | 32.3 | -4.88 (-6.15 to -3.70) clear |
| Careful hint follower (fires when idle) | 60 | 7.65 | 1 | 66 | 53.1 | 0.144 | 40.1 | -3.02 (-4.14 to -2.04) clear |
| Careful hint follower (fires when idle) | 20, one an answer | 2.13 | 0 | 104 | 20.0 | 0.107 | 16.9 | -8.53 (-10.21 to -6.94) clear |
| Careful hint follower (fires when idle) | 30, one an answer | 4.19 | 0 | 91 | 29.4 | 0.143 | 25.3 | -6.48 (-8.05 to -4.99) clear |
| Careful hint follower (fires when idle) | 45, one an answer | 6.49 | 0 | 71 | 41.1 | 0.158 | 35.8 | -4.18 (-5.50 to -2.97) clear |
| Careful hint follower (fires when idle) | 60, one an answer | 8.13 | 1 | 51 | 49.5 | 0.164 | 43.2 | -2.53 (-3.77 to -1.45) clear |
| Thrifty (careful, fires only at targets) | no limit | 10.54 | 14 | 0 |  |  | 60.4 |  |
| Thrifty (careful, fires only at targets) | 20 | 6.54 | 0 | 73 | 17.2 | 0.381 | 43.0 | -4.00 (-5.09 to -2.97) clear |
| Thrifty (careful, fires only at targets) | 30 | 8.24 | 0 | 52 | 22.9 | 0.359 | 50.5 | -2.30 (-3.12 to -1.54) clear |
| Thrifty (careful, fires only at targets) | 45 | 9.85 | 1 | 26 | 28.6 | 0.344 | 57.1 | -0.70 (-1.08 to -0.37) clear |
| Thrifty (careful, fires only at targets) | 60 | 10.44 | 11 | 5 | 30.7 | 0.340 | 59.5 | -0.10 (-0.23 to -0.02) clear |
| Thrifty (careful, fires only at targets) | 20, one an answer | 6.98 | 0 | 59 | 15.7 | 0.444 | 46.0 | -3.56 (-4.56 to -2.59) clear |
| Thrifty (careful, fires only at targets) | 30, one an answer | 8.43 | 2 | 33 | 20.1 | 0.420 | 53.1 | -2.11 (-2.95 to -1.32) clear |
| Thrifty (careful, fires only at targets) | 45, one an answer | 9.38 | 8 | 11 | 23.1 | 0.406 | 58.4 | -1.16 (-2.08 to -0.32) clear |
| Thrifty (careful, fires only at targets) | 60, one an answer | 9.54 | 13 | 1 | 23.7 | 0.403 | 59.4 | -1.00 (-1.96 to -0.13) clear |

## Thrifty minus the careful hint follower (kills, 95% by map)

The pass mark (gate 5): under the rule, the script that uses it beats the one that ignores it, clear of zero. Gate 6 (the habit is right in the normal game, wrong under the rule): no clear gap without the limit. Gate 7 (the hints can't do the adapting): the careful hint follower, which follows every hint, gains nothing from them under the rule; it falls as far as the turret.

| Bullets | Thrifty minus careful | Careful minus turret |
|---|---|---|
| no limit | -0.12 (-1.19 to +0.90) | +0.43 (-1.41 to +2.31) |
| 20 | +4.81 (+3.80 to +5.88) clear | -0.05 (-0.39 to +0.30) |
| 30 | +4.69 (+3.50 to +5.93) clear | +0.09 (-0.54 to +0.70) |
| 45 | +4.06 (+2.69 to +5.47) clear | +0.21 (-0.70 to +1.14) |
| 60 | +2.79 (+1.34 to +4.30) clear | +0.55 (-0.59 to +1.71) |
| 20, one an answer | +4.85 (+3.49 to +6.31) clear | +0.24 (-0.11 to +0.60) |
| 30, one an answer | +4.24 (+2.76 to +5.83) clear | +0.57 (+0.02 to +1.16) clear |
| 45, one an answer | +2.90 (+1.54 to +4.35) clear | +0.70 (-0.11 to +1.52) |
| 60, one an answer | +1.41 (+0.14 to +2.79) clear | +0.86 (-0.22 to +1.94) |

Bullets fired in the normal game, models and scripts: `shots.md` (`tools/shots.py`).
