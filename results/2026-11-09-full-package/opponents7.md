# The opponent games with all seven models (written by tools/opponents7.py; exploratory)

## 1. Duels: the pairs that play alone ties, map by map

Pairs within 0.5 kills a game alone (Table 1). A map counts for the side with more wins over its two games (one from each side).

| Pair (kills alone) | Decided games won | Maps ahead / behind / even | Sign test p |
|---|---|---|---|
| sol over opus (15.4, 15.7) | 47-21 | 20 / 8 / 7 | 0.0357 |
| luna over haiku (10.2, 10.4) | 41-24 | 17 / 6 / 12 | 0.0347 |
| sonnet over haiku (10.5, 10.4) | 35-26 | 14 / 9 / 12 | 0.4049 |
| luna over sonnet (10.2, 10.5) | 40-25 | 14 / 5 / 16 | 0.0636 |

## 2. The free-for-all, 35 games: every pair, Holm over 21

Paired by game (kills of the row minus the column); two-sided sign-flip by game, 200,000 random patterns, seed 1.

| Pair | Kills a game, difference | p | Holm | Clear after Holm |
|---|---|---|---|---|
| sol over opus | +0.51 | 0.3266 | 0.9798 | no |
| sol over sonnet | +1.17 | 0.0153 | 0.1838 | no |
| sol over luna | +1.23 | 0.0232 | 0.2315 | no |
| sol over haiku | +1.77 | 0.0001 | 0.0012 | **yes** |
| sol over glm5 | +2.06 | 0.0000 | 0.0009 | **yes** |
| sol over jev | +2.57 | 0.0000 | 0.0001 | **yes** |
| opus over sonnet | +0.66 | 0.0737 | 0.5898 | no |
| opus over luna | +0.71 | 0.1337 | 0.9034 | no |
| opus over haiku | +1.26 | 0.0068 | 0.0946 | no |
| opus over glm5 | +1.54 | 0.0001 | 0.0021 | **yes** |
| opus over jev | +2.06 | 0.0000 | 0.0001 | **yes** |
| sonnet over luna | +0.06 | 0.9541 | 1.0000 | no |
| sonnet over haiku | +0.60 | 0.1513 | 0.9034 | no |
| sonnet over glm5 | +0.89 | 0.0182 | 0.2002 | no |
| sonnet over jev | +1.40 | 0.0000 | 0.0009 | **yes** |
| luna over haiku | +0.54 | 0.2433 | 0.9732 | no |
| luna over glm5 | +0.83 | 0.0379 | 0.3413 | no |
| luna over jev | +1.34 | 0.0015 | 0.0230 | **yes** |
| haiku over glm5 | +0.29 | 0.5225 | 1.0000 | no |
| haiku over jev | +0.80 | 0.0111 | 0.1449 | no |
| glm5 over jev | +0.51 | 0.1291 | 0.9034 | no |

Clear after Holm: 7 of 21 pairs.

## 3. One against two on the same 12 maps

Sol won 14 of 24 against GLM and Jev (58%) and 8 of 30 against Haiku and Luna (27%); Fisher's exact p 0.0266. By map (each map's win share, then the mean over the 12 maps): +31% (95% range +6% to +58%, resampling maps).
