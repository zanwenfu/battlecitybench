# The two new rules: tables from the game logs

Built by `tools/tables.py` from `logs-paid-sample/`. Only games at 0.5 s a turn (30 frames an answer, the classic pace) count; the two first games at 2 s a turn are listed at the end. Every game replays exactly (checked on the cluster and on the laptop when played).

## Table R1. Rule 1: Sol alone against two weaker models

Each tank has 3 lives; Sol wins by destroying the pair 6 times before losing its own 3, or by having more kills when the minute runs out. The pair was Haiku and Luna first (4 games a map on 3 maps: both ends, both pair orders); at the author's word it became the two lowest models in Table 1, GLM and Jev, with 2 games a map (both ends, the pair's order turning between maps) on the 12 core maps; on 9 Nov Haiku and Luna played the 9 core maps they hadn't, laid out map by map as GLM and Jev were.

| Pair | Games | Maps | Sol won | 95% range, by game | 95% range, by map | Sol's kills a game | Sol's lives lost a game | Kills per life lost (95% by map) | Games to the time limit | Unusable answers | Logged cost |
|---|---|---|---|---|---|---|---|---|---|---|---|
| GLM and Jev | 24 | 12 | 14 (58%) | 39%-76% | 38%-79% | 4.67 | 2.12 | 2.20 (1.62-3.14) | 4 | 0 of 3771 | $10.55 |
| Haiku and Luna | 30 | 12 | 8 (27%) | 14%-44% | 12%-43% | 3.63 | 2.57 | 1.42 (1.11-1.79) | 1 | 1 of 4230 | $7.86 |

For scale: a script alone against two copies of itself takes about a third (0.33; `script-tests/sides.md`). The pair has 6 lives to Sol's 3, so Sol must take more than 2 kills a life lost to win.

### Table R1b. Every Rule 1 game

| Pair | Map | Sol started at | Sol's tank number | Winner | How it ended | Sol's kills | Sol's lives lost | The pair's kills | Game s | Cost |
|---|---|---|---|---|---|---|---|---|---|---|
| GLM and Jev | 1 | bottom | 1 | the pair | a side out of lives | 3 | 3 | GLM 3, Jev 0 | 13.3 | $0.21 |
| GLM and Jev | 1 | top | 2 | the pair | a side out of lives | 4 | 3 | GLM 3, Jev 0 | 20.7 | $0.34 |
| GLM and Jev | 10 | bottom | 3 | **Sol** | time ran out | 4 | 2 | Jev 0, GLM 2 | 60.0 | $0.59 |
| GLM and Jev | 10 | top | 1 | **Sol** | time ran out | 4 | 2 | Jev 1, GLM 1 | 60.0 | $0.53 |
| GLM and Jev | 12 | bottom | 2 | **Sol** | time ran out | 3 | 2 | GLM 1, Jev 1 | 60.0 | $0.99 |
| GLM and Jev | 12 | top | 3 | the pair | a side out of lives | 1 | 3 | GLM 3, Jev 0 | 23.4 | $0.41 |
| GLM and Jev | 13 | bottom | 1 | **Sol** | time ran out | 4 | 2 | Jev 0, GLM 2 | 60.0 | $0.55 |
| GLM and Jev | 13 | top | 2 | the pair | a side out of lives | 4 | 3 | Jev 1, GLM 2 | 30.6 | $0.51 |
| GLM and Jev | 15 | bottom | 3 | the pair | a side out of lives | 4 | 3 | GLM 1, Jev 2 | 21.7 | $0.33 |
| GLM and Jev | 15 | top | 1 | the pair | a side out of lives | 4 | 3 | GLM 3, Jev 0 | 41.0 | $0.67 |
| GLM and Jev | 17 | bottom | 2 | the pair | a side out of lives | 4 | 3 | Jev 3, GLM 0 | 17.9 | $0.29 |
| GLM and Jev | 17 | top | 3 | the pair | a side out of lives | 5 | 3 | Jev 1, GLM 2 | 17.7 | $0.29 |
| GLM and Jev | 20 | bottom | 1 | **Sol** | a side out of lives | 6 | 2 | GLM 1, Jev 1 | 25.5 | $0.42 |
| GLM and Jev | 20 | top | 2 | the pair | a side out of lives | 5 | 3 | GLM 1, Jev 2 | 45.4 | $0.75 |
| GLM and Jev | 25 | bottom | 3 | **Sol** | a side out of lives | 6 | 2 | Jev 2, GLM 0 | 20.7 | $0.31 |
| GLM and Jev | 25 | top | 1 | **Sol** | a side out of lives | 6 | 1 | Jev 1, GLM 0 | 31.9 | $0.38 |
| GLM and Jev | 28 | bottom | 2 | **Sol** | a side out of lives | 6 | 1 | GLM 1, Jev 0 | 14.0 | $0.22 |
| GLM and Jev | 28 | top | 3 | **Sol** | a side out of lives | 6 | 1 | GLM 1, Jev 0 | 15.2 | $0.25 |
| GLM and Jev | 29 | bottom | 1 | **Sol** | a side out of lives | 6 | 1 | Jev 0, GLM 1 | 22.6 | $0.28 |
| GLM and Jev | 29 | top | 2 | **Sol** | a side out of lives | 6 | 0 | Jev 0, GLM 0 | 26.7 | $0.41 |
| GLM and Jev | 30 | bottom | 3 | **Sol** | a side out of lives | 6 | 2 | GLM 2, Jev 0 | 22.9 | $0.36 |
| GLM and Jev | 30 | top | 1 | **Sol** | a side out of lives | 6 | 1 | GLM 1, Jev 0 | 24.6 | $0.42 |
| GLM and Jev | 34 | bottom | 2 | **Sol** | a side out of lives | 6 | 2 | Jev 1, GLM 1 | 50.6 | $0.58 |
| GLM and Jev | 34 | top | 3 | the pair | a side out of lives | 3 | 3 | Jev 0, GLM 3 | 29.8 | $0.45 |
| Haiku and Luna | 1 | bottom | 1 | the pair | a side out of lives | 4 | 3 | Haiku 2, Luna 1 | 19.2 | $0.20 |
| Haiku and Luna | 1 | bottom | 2 | the pair | a side out of lives | 3 | 3 | Luna 2, Haiku 1 | 18.4 | $0.20 |
| Haiku and Luna | 1 | top | 3 | **Sol** | a side out of lives | 6 | 2 | Haiku 1, Luna 1 | 25.6 | $0.24 |
| Haiku and Luna | 1 | top | 1 | **Sol** | a side out of lives | 6 | 1 | Luna 0, Haiku 1 | 23.6 | $0.26 |
| Haiku and Luna | 10 | bottom | 2 | the pair | a side out of lives | 2 | 3 | Haiku 0, Luna 3 | 20.9 | $0.20 |
| Haiku and Luna | 10 | bottom | 3 | the pair | a side out of lives | 2 | 3 | Luna 0, Haiku 3 | 25.1 | $0.22 |
| Haiku and Luna | 10 | top | 1 | the pair | a side out of lives | 2 | 3 | Haiku 0, Luna 3 | 20.5 | $0.19 |
| Haiku and Luna | 10 | top | 2 | the pair | a side out of lives | 2 | 3 | Luna 0, Haiku 3 | 25.7 | $0.25 |
| Haiku and Luna | 12 | bottom | 3 | **Sol** | a side out of lives | 6 | 0 | Haiku 0, Luna 0 | 32.6 | $0.33 |
| Haiku and Luna | 12 | bottom | 1 | the pair | a side out of lives | 3 | 3 | Luna 2, Haiku 1 | 42.6 | $0.49 |
| Haiku and Luna | 12 | top | 2 | the pair | a side out of lives | 3 | 3 | Haiku 1, Luna 2 | 31.7 | $0.36 |
| Haiku and Luna | 12 | top | 3 | the pair | a side out of lives | 0 | 3 | Luna 0, Haiku 3 | 25.7 | $0.28 |
| Haiku and Luna | 13 | bottom | 1 | **Sol** | a side out of lives | 6 | 2 | Luna 2, Haiku 0 | 48.3 | $0.45 |
| Haiku and Luna | 13 | top | 2 | the pair | a side out of lives | 2 | 3 | Luna 0, Haiku 3 | 20.3 | $0.18 |
| Haiku and Luna | 15 | bottom | 3 | the pair | a side out of lives | 2 | 3 | Haiku 1, Luna 2 | 22.9 | $0.20 |
| Haiku and Luna | 15 | top | 1 | the pair | a side out of lives | 5 | 3 | Haiku 2, Luna 1 | 21.9 | $0.20 |
| Haiku and Luna | 17 | bottom | 2 | the pair | a side out of lives | 4 | 3 | Luna 2, Haiku 1 | 21.2 | $0.21 |
| Haiku and Luna | 17 | top | 3 | the pair | a side out of lives | 5 | 3 | Luna 0, Haiku 3 | 21.1 | $0.21 |
| Haiku and Luna | 20 | bottom | 1 | **Sol** | a side out of lives | 6 | 1 | Haiku 1, Luna 0 | 24.2 | $0.23 |
| Haiku and Luna | 20 | top | 2 | the pair | a side out of lives | 1 | 3 | Haiku 0, Luna 3 | 12.6 | $0.11 |
| Haiku and Luna | 25 | bottom | 3 | **Sol** | a side out of lives | 6 | 1 | Luna 1, Haiku 0 | 22.4 | $0.24 |
| Haiku and Luna | 25 | top | 1 | **Sol** | time ran out | 4 | 2 | Luna 1, Haiku 1 | 60.0 | $0.55 |
| Haiku and Luna | 28 | bottom | 2 | the pair | a side out of lives | 3 | 3 | Haiku 1, Luna 2 | 13.3 | $0.13 |
| Haiku and Luna | 28 | top | 3 | **Sol** | a side out of lives | 6 | 2 | Haiku 0, Luna 2 | 21.7 | $0.24 |
| Haiku and Luna | 29 | bottom | 1 | the pair | a side out of lives | 4 | 3 | Luna 1, Haiku 2 | 18.7 | $0.18 |
| Haiku and Luna | 29 | top | 2 | the pair | a side out of lives | 3 | 3 | Luna 2, Haiku 1 | 17.9 | $0.17 |
| Haiku and Luna | 30 | bottom | 3 | the pair | a side out of lives | 1 | 3 | Haiku 2, Luna 1 | 18.6 | $0.16 |
| Haiku and Luna | 30 | top | 1 | the pair | a side out of lives | 3 | 3 | Haiku 0, Luna 3 | 25.3 | $0.26 |
| Haiku and Luna | 34 | bottom | 2 | the pair | a side out of lives | 5 | 3 | Luna 3, Haiku 0 | 39.4 | $0.37 |
| Haiku and Luna | 34 | top | 3 | the pair | a side out of lives | 4 | 3 | Luna 2, Haiku 1 | 57.6 | $0.53 |

Against GLM and Jev by end: from the bottom 9 of 12, from the top 5 of 12; against Haiku and Luna, from the bottom 4 of 6, from the top 4 of 6. Wins by map against GLM and Jev: 1: 0, 10: 2, 12: 1, 13: 1, 15: 0, 17: 0, 20: 1, 25: 2, 28: 2, 29: 2, 30: 2, 34: 1.

## Table R2. Rule 2: all seven models, every tank for itself

35 games, one on each of 35 maps (variation 6), up to 60 s, 3 lives, a tank that's destroyed comes back at a random place; ranked by kills (ties: fewer deaths). The players turn one place along the tank numbers each game, so over the 35 games each model took each tank number 5 times (the 23 games of 9 Nov continue the 12 core maps' turning). Ranges resample games (one a map).

| Model | Kills a game (95% range) | Lives lost a game | Games with the most kills (ties count for each) | Table 1 kills (turn mode) |
|---|---|---|---|---|
| gpt-6.1-sol | 4.03 (3.40-4.63) | 2.66 | 17 | 15.4 |
| Claude Opus 5.5 | 3.51 (3.03-4.00) | 2.29 | 12 | 15.7 |
| Claude Sonnet 5.5 | 2.86 (2.37-3.34) | 2.69 | 6 | 10.5 |
| gpt-6-luna | 2.80 (2.20-3.43) | 2.86 | 7 | 10.2 |
| Claude Haiku 5.5 | 2.26 (1.80-2.74) | 2.63 | 5 | 10.4 |
| GLM 5 | 1.97 (1.54-2.43) | 2.91 | 3 | 8.7 |
| TypeSafe Jev 1.14 | 1.46 (1.17-1.77) | 2.86 | 0 | 4.7 |

Pairs whose paired difference (by game) has a 95% range clear of zero, before any correction for the 21 pairs:

- gpt-6.1-sol over Claude Sonnet 5.5: +1.17 (+0.31 to +2.03)
- gpt-6.1-sol over gpt-6-luna: +1.23 (+0.23 to +2.17)
- gpt-6.1-sol over Claude Haiku 5.5: +1.77 (+1.06 to +2.49)
- gpt-6.1-sol over GLM 5: +2.06 (+1.23 to +2.86)
- gpt-6.1-sol over TypeSafe Jev 1.14: +2.57 (+1.91 to +3.23)
- Claude Opus 5.5 over Claude Sonnet 5.5: +0.66 (+0.03 to +1.31)
- Claude Opus 5.5 over Claude Haiku 5.5: +1.26 (+0.43 to +2.06)
- Claude Opus 5.5 over GLM 5: +1.54 (+0.89 to +2.23)
- Claude Opus 5.5 over TypeSafe Jev 1.14: +2.06 (+1.46 to +2.66)
- Claude Sonnet 5.5 over GLM 5: +0.89 (+0.23 to +1.54)
- Claude Sonnet 5.5 over TypeSafe Jev 1.14: +1.40 (+0.86 to +1.91)
- gpt-6-luna over GLM 5: +0.83 (+0.09 to +1.54)
- gpt-6-luna over TypeSafe Jev 1.14: +1.34 (+0.60 to +2.11)
- Claude Haiku 5.5 over TypeSafe Jev 1.14: +0.80 (+0.26 to +1.37)

Rank correlation of Rule 2 kills with Table 1 kills over the seven models: +0.93 (about 0.79 is needed to be clear on 7 points). Results: last_standing 22, timeout 13. Logged cost $63.62, $1.82 a game; unusable answers 0 of 12847.

### Table R2b. Every Rule 2 game

| Map | How it ended | Game s | Sol | Opus | Sonnet | Luna | GLM | Haiku | Jev | Cost |
|---|---|---|---|---|---|---|---|---|---|---|
| 1 | last_standing | 35.4 | 3/3 | 4/3 | 3/1 | 2/3 | 1/3 | 4/3 | 2/3 | $1.72 |
| 2 | timeout | 60.0 | 7/2 | 3/3 | 3/3 | 0/3 | 0/3 | 4/1 | 1/3 | $2.69 |
| 3 | last_standing | 26.1 | 7/3 | 2/3 | 1/3 | 4/3 | 1/3 | 2/2 | 3/3 | $1.06 |
| 4 | last_standing | 45.1 | 6/1 | 5/3 | 2/3 | 1/3 | 3/3 | 1/3 | 1/3 | $2.74 |
| 5 | last_standing | 37.1 | 5/3 | 1/3 | 0/3 | 5/2 | 2/3 | 4/3 | 3/3 | $1.09 |
| 6 | last_standing | 36.8 | 4/3 | 5/1 | 0/3 | 6/3 | 1/3 | 3/3 | 0/3 | $2.03 |
| 7 | last_standing | 41.9 | 4/3 | 5/3 | 4/3 | 2/3 | 1/3 | 2/2 | 2/3 | $1.81 |
| 8 | timeout | 60.0 | 1/3 | 6/2 | 4/2 | 4/3 | 1/3 | 2/3 | 1/3 | $2.55 |
| 9 | last_standing | 25.8 | 5/3 | 3/3 | 2/2 | 1/3 | 1/3 | 5/3 | 3/3 | $1.40 |
| 10 | last_standing | 23.2 | 6/3 | 2/3 | 3/2 | 3/3 | 2/3 | 3/3 | 1/3 | $1.25 |
| 11 | last_standing | 35.8 | 1/3 | 5/0 | 5/3 | 3/3 | 1/3 | 1/3 | 2/3 | $1.71 |
| 12 | last_standing | 37.1 | 2/3 | 6/2 | 3/3 | 3/3 | 5/3 | 0/3 | 1/3 | $1.85 |
| 13 | timeout | 60.0 | 6/3 | 4/3 | 5/2 | 0/3 | 3/3 | 1/2 | 0/3 | $1.68 |
| 14 | last_standing | 31.9 | 6/2 | 3/3 | 3/3 | 1/3 | 4/3 | 1/3 | 2/3 | $1.57 |
| 15 | timeout | 60.0 | 4/3 | 2/3 | 1/3 | 3/3 | 4/1 | 2/2 | 0/1 | $2.18 |
| 16 | last_standing | 19.1 | 7/1 | 3/3 | 1/3 | 5/3 | 1/3 | 1/3 | 1/3 | $1.03 |
| 17 | timeout | 60.0 | 5/2 | 2/3 | 5/2 | 2/3 | 2/3 | 1/3 | 2/3 | $1.70 |
| 18 | timeout | 60.0 | 2/3 | 4/3 | 4/3 | 0/3 | 4/3 | 3/2 | 2/2 | $2.01 |
| 19 | last_standing | 27.5 | 4/3 | 6/0 | 2/3 | 1/3 | 1/3 | 2/3 | 2/3 | $1.67 |
| 20 | last_standing | 23.2 | 6/1 | 2/3 | 3/3 | 3/3 | 1/3 | 3/3 | 1/3 | $1.41 |
| 21 | last_standing | 30.2 | 3/3 | 2/0 | 3/3 | 2/3 | 0/3 | 6/3 | 2/3 | $1.62 |
| 22 | last_standing | 20.8 | 3/3 | 3/1 | 5/3 | 2/3 | 2/3 | 1/3 | 3/3 | $1.28 |
| 23 | timeout | 60.0 | 1/3 | 5/2 | 2/2 | 3/3 | 2/3 | 2/1 | 2/3 | $2.57 |
| 24 | timeout | 60.0 | 5/3 | 2/1 | 4/3 | 1/3 | 2/3 | 1/2 | 3/3 | $2.62 |
| 25 | timeout | 60.0 | 2/3 | 6/1 | 4/2 | 2/3 | 1/3 | 1/3 | 1/2 | $2.58 |
| 26 | timeout | 60.0 | 6/2 | 3/3 | 3/3 | 2/3 | 2/3 | 1/2 | 1/2 | $1.35 |
| 27 | last_standing | 46.2 | 4/3 | 1/3 | 3/3 | 4/3 | 4/2 | 4/3 | 0/3 | $2.33 |
| 28 | last_standing | 19.2 | 4/1 | 2/3 | 6/3 | 2/3 | 1/3 | 3/3 | 1/3 | $1.06 |
| 29 | last_standing | 48.1 | 4/3 | 4/2 | 3/3 | 5/3 | 2/3 | 1/3 | 1/3 | $2.19 |
| 30 | last_standing | 18.7 | 1/3 | 5/3 | 2/2 | 6/3 | 5/3 | 0/3 | 1/3 | $1.22 |
| 31 | timeout | 60.0 | 4/3 | 4/3 | 2/2 | 2/3 | 2/3 | 4/2 | 1/3 | $2.45 |
| 32 | last_standing | 29.5 | 4/3 | 2/3 | 1/3 | 6/2 | 3/3 | 4/3 | 0/3 | $1.44 |
| 33 | timeout | 60.0 | 5/3 | 5/1 | 2/3 | 1/3 | 0/3 | 3/2 | 2/3 | $2.10 |
| 34 | last_standing | 41.3 | 3/3 | 2/3 | 2/3 | 8/2 | 2/3 | 1/3 | 2/3 | $1.24 |
| 35 | timeout | 60.0 | 1/3 | 4/1 | 4/3 | 3/1 | 2/3 | 2/3 | 1/3 | $2.41 |

Cells are kills/lives lost.

## The two first games, at 2 s a turn (before the pace became 0.5 s)

- 20261107T054136Z_paid1-rule1_stage1_seed6_r0_s0.jsonl: map 1, team1, 25.6 s, kills sol 2, haiku 2, luna 1; $0.09.
- 20261107T054632Z_paid2-rule2_stage1_seed6_r0_s0.jsonl: map 1, last_standing, 31.2 s, kills opus 3, sol 7, luna 3, sonnet 1, haiku 3, glm5 1, jev 1; $0.56.
