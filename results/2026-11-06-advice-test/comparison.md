# The real-time advice test

Read as the plan fixes in advance. No advice minus current, paired by map; 95% ranges resample maps; exact sign-flip tests on per-map sums; Holm over the models. What the tank did comes from replaying each log frame by frame.

Games with no result, left out and listed: 0.

| Model | Maps | Kills, current | Kills, no advice | Difference (95% by map) | p | Holm | Wins | Eagle lost | Lives lost | Game s | s an answer | Answers a game | $ a game |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| Claude Haiku 5.5 | 35 | 3.54 | 3.31 | -0.23 (-1.80 to +1.31) | 0.808 | 0.927 | 0, 0 | 15, 17 | 2.23, 2.14 | 47.6, 48.9 | 3.0, 2.8 | 14.8, 17.7 | 0.007, 0.008 |
| gpt-6-luna | 35 | 4.43 | 4.97 | +0.54 (-0.83 to +1.86) | 0.464 | 0.927 | 0, 0 | 15, 15 | 2.23, 2.34 | 44.8, 48.4 | 9.8, 9.0 | 4.1, 4.7 | 0.003, 0.004 |

## Did the edit change behaviour?

Share of frames from the first answer on, while alive, from the replay. No fire order: the gun is off. Cells from start: how far the tank is from where it starts.

| Model | Version | Moving | Still, gun on | Still, gun off | No fire order | Shots a minute | Cells from start |
|---|---|---|---|---|---|---|---|
| Claude Haiku 5.5 | current | 8% | 33% | 59% | 63% | 36 | 3.2 |
| Claude Haiku 5.5 | no advice | 5% | 34% | 61% | 64% | 35 | 2.4 |
| gpt-6-luna | current | 12% | 75% | 14% | 15% | 87 | 4.3 |
| gpt-6-luna | no advice | 12% | 76% | 13% | 15% | 87 | 3.6 |

Pooled, no advice minus current: no fire order +0.2 points (95% by map -6.1 to +6.8); cells from start -0.81 (-1.38 to -0.23). Behaviour moved, as the plan defines it: yes (gun no, position yes).

**Main measure, pooled over 2 models with equal weight, 35 maps: +0.16 kills (95% by map -0.83 to +1.10), p 0.776.**

## Reading, as the plan fixes it

**The advice isn't a main cause of the gap to the tank** (the pooled range includes 0 and ends below +2 kills, and behaviour moved).

## A first repeat of model games: the current version against Table 6

Same maps and variation, a different day; Sol and Luna have their rules cached here and didn't in Table 6, and Haiku runs on a different account's key. So this is a partial repeat.

| Model | Maps | Table 6 kills | Current, now | Difference (95% by map) | Rank correlation of kills over maps | Same kills on a map |
|---|---|---|---|---|---|---|
| Claude Haiku 5.5 | 35 | 3.17 | 3.54 | +0.37 (-1.20 to +1.86) | +0.24 | 5 |
| gpt-6-luna | 35 | 4.43 | 4.43 | +0.00 (-1.97 to +1.74) | +0.40 | 5 |

Replays matching the log: 140 of 140.
