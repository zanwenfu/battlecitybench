# Hint following: tables

Built by `tools/hint_follow.py` from the archived logs of Table 1's turn-mode games (prompt v1.2, maps 1-35 x variations 6-8, 105 games a model). An answer counts when the model's own tank is on the field (not destroyed or reappearing) and the answer is the model's own (not a harness fallback). Strict and loose: README.md.

## 1. Each model: how often the hints offer something, and how often its answer takes it

| Model | Kills / game | Answers counted | Any action hint shown | Takes a hinted option, strict | loose | Same, with the answers shuffled within each game (chance), strict | loose | Leaving out power-up routes: shown | takes one, strict | loose |
|---|---|---|---|---|---|---|---|---|---|---|
| Opus | 15.7 | 12,739 | 67% | 74% | 78% | 21% | 32% | 57% | 76% | 80% |
| Sol | 15.4 | 11,458 | 62% | 80% | 87% | 20% | 35% | 52% | 77% | 85% |
| Sonnet | 10.5 | 10,072 | 66% | 73% | 78% | 19% | 34% | 58% | 76% | 81% |
| Haiku | 10.4 | 11,357 | 61% | 76% | 78% | 20% | 35% | 54% | 79% | 82% |
| Luna | 10.2 | 9,942 | 62% | 90% | 92% | 22% | 39% | 55% | 92% | 94% |
| GLM 5 | 8.7 | 9,475 | 63% | 65% | 75% | 20% | 37% | 56% | 65% | 76% |
| Jev | 4.7 | 7,524 | 52% | 53% | 79% | 16% | 37% | 47% | 54% | 83% |
| Careful hint follower (script) | 11.1 | its answer on the models' 45,235 hinted turn texts | - | 86% | 87% | - | - | - | 81% | 82% |

## 2. By hint type: share of answers where it is shown, and share of those where the answer follows it (strict / loose)

| Model | Clear shot (LINES OF FIRE) | Firing spot (WHERE TO SHOOT FROM) | Threat to your tank (DANGER, RIGHT NOW) | Threat to the eagle (RIGHT NOW) | Power-up route (POWER-UPS) |
|---|---|---|---|---|---|
| Opus | shown 22%; follows 77% / 77% | shown 49%; follows 48% / 54% | shown 10%; follows 67% / 71% | shown 3%; follows 84% / 89% | shown 25%; follows 36% / 42% |
| Sol | shown 21%; follows 58% / 59% | shown 45%; follows 54% / 65% | shown 8%; follows 86% / 90% | shown 2%; follows 85% / 88% | shown 21%; follows 57% / 62% |
| Sonnet | shown 20%; follows 68% / 71% | shown 52%; follows 47% / 55% | shown 10%; follows 89% / 91% | shown 4%; follows 85% / 88% | shown 26%; follows 26% / 36% |
| Haiku | shown 19%; follows 59% / 60% | shown 48%; follows 53% / 59% | shown 9%; follows 94% / 95% | shown 3%; follows 93% / 94% | shown 25%; follows 26% / 35% |
| Luna | shown 21%; follows 59% / 59% | shown 49%; follows 66% / 71% | shown 11%; follows 95% / 97% | shown 3%; follows 93% / 95% | shown 22%; follows 38% / 48% |
| GLM 5 | shown 20%; follows 58% / 61% | shown 52%; follows 38% / 53% | shown 10%; follows 92% / 94% | shown 4%; follows 78% / 87% | shown 24%; follows 28% / 37% |
| Jev | shown 19%; follows 52% / 73% | shown 42%; follows 28% / 54% | shown 8%; follows 86% / 98% | shown 4%; follows 54% / 91% | shown 18%; follows 20% / 31% |

## 3. Caution hints

| Model | DRIVING warns of a line of fire (share of answers) | Answer drives a warned way | ... and stops short of the line as told | An eagle lane is shown | Answer fires down an eagle lane |
|---|---|---|---|---|---|
| Opus | 28% | 25% | 77% | 33% | 0% |
| Sol | 25% | 44% | 84% | 24% | 0% |
| Sonnet | 28% | 30% | 73% | 41% | 0% |
| Haiku | 27% | 29% | 69% | 42% | 0% |
| Luna | 26% | 43% | 74% | 32% | 0% |
| GLM 5 | 27% | 41% | 68% | 34% | 1% |
| Jev | 24% | 42% | 71% | 36% | 0% |

## 4. Across the 7 models: rank correlation with kills a game

Spearman's rho over 7 models, with the exact two-sided permutation p (all 5,040 orders).

| Follow measure | rho with kills / game | p |
|---|---|---|
| Takes a hinted option, strict | +0.46 | 0.30 |
| Takes a hinted option, loose | -0.11 | 0.84 |
| Takes a hinted option, leaving out power-up routes, strict | +0.39 | 0.40 |
| Takes a hinted option, strict, clear shots left out while the gun can't fire | +0.39 | 0.40 |
| Strict, minus the shuffled (chance) rate | +0.39 | 0.40 |
| Clear shot (LINES OF FIRE), strict | +0.79 | 0.05 |
| Firing spot (WHERE TO SHOOT FROM), strict | +0.46 | 0.30 |
| Threat to your tank (DANGER, RIGHT NOW), strict | -0.36 | 0.44 |
| Threat to the eagle (RIGHT NOW), strict | +0.29 | 0.56 |
| Power-up route (POWER-UPS), strict | +0.50 | 0.27 |
| Any action hint shown (share of answers) | +0.68 | 0.11 |
| DRIVING: stops short when driving a warned way | +0.71 | 0.09 |

## 5. Within models, game by game

Each game's strict follow rate (share of its hinted answers that take a hinted option) against its kills. Games with fewer than 5 hinted answers are left out (9 of 735). Ranges: 95%, resampling maps (2,000 draws).

| Model | Games | Spearman rho, strict rate vs kills (95% by map) | loose rate vs kills | strict rate vs kills per answer |
|---|---|---|---|---|
| Opus | 105 | -0.16 (-0.34 to +0.03) | -0.13 | -0.16 |
| Sol | 105 | -0.01 (-0.19 to +0.16) | -0.02 | -0.02 |
| Sonnet | 104 | +0.05 (-0.16 to +0.27) | -0.05 | +0.23 |
| Haiku | 103 | -0.12 (-0.34 to +0.11) | -0.14 | +0.05 |
| Luna | 104 | -0.17 (-0.38 to +0.05) | -0.25 | -0.12 |
| GLM 5 | 103 | -0.06 (-0.22 to +0.12) | -0.07 | +0.05 |
| Jev | 102 | +0.08 (-0.11 to +0.27) | -0.39 | +0.20 |

Pooled over the 7 models (each game's values minus its model's mean, or minus the mean of the same model's games on the same map, which also takes out how hard the map is):

| Pooled | Games | Spearman rho, strict rate vs kills (95% by map) | loose rate vs kills | strict rate vs kills per answer |
|---|---|---|---|---|
| within model | 726 | -0.05 (-0.13 to +0.03) | -0.12 | +0.04 |
| within model and map | 726 | -0.02 (-0.11 to +0.07) | -0.08 | +0.05 |

## 6. Checks

- Kills a game from the logs' summaries: Opus 15.7, Sol 15.4, Sonnet 10.5, Haiku 10.4, Luna 10.2, GLM 5 8.7, Jev 4.7 (Table 1: Opus 15.7, Sol 15.4, Sonnet 10.5, Haiku 10.4, Luna 10.2, GLM 5 8.7, Jev 4.7).
- Answers left out: Opus 468 with the tank destroyed, 0 fallback, Sol 478 with the tank destroyed, 0 fallback, Sonnet 567 with the tank destroyed, 0 fallback, Haiku 562 with the tank destroyed, 0 fallback, Luna 562 with the tank destroyed, 0 fallback, GLM 5 566 with the tank destroyed, 0 fallback, Jev 615 with the tank destroyed, 0 fallback.
- Clear shots shown while the model's own bullet was still in flight, so it couldn't fire that answer (the option is then only to face that way; share of counted answers): Opus 12%, Sol 9%, Sonnet 8%, Haiku 8%, Luna 10%, GLM 5 7%, Jev 4%. Leaving those clear shots out altogether instead, the strict rate of taking a hinted option would be: Opus 65%, Sol 77%, Sonnet 67%, Haiku 70%, Luna 85%, GLM 5 61%, Jev 50%.
- Instruction-like phrases in DANGER or RIGHT NOW that gave no option (a parser check; should be 0): Opus 0, Sol 0, Sonnet 0, Haiku 0, Luna 0, GLM 5 0, Jev 0.
- The careful hint follower's own answer, worked out on every counted turn text above and put through the same tests: when it acts on a hint, the strict test says it takes a hinted option in Clear shot: 100% of 10,209; Dodge: 100% of 606; Firing spot: 98% of 15,033; Power-up: 100% of 6,966; Right now: 99% of 6,321. When it has nothing it will follow it falls back to facing up and firing (Turret: 0% strict of 33,432). Over every turn with an action hint it takes one in 86% (strict); it skips firing spots the enemy faces and drives into a line of fire, and holds fire when the way it will face is an eagle lane from where it stands now.
- The careful hint follower's kills on its own 105 Table 1 games, from their summaries: 11.1 (Table 1: 11.1).
