# Opus under limited bullets on the 23 fresh maps (written by tools/opus_bullets.py)

Opus on maps 2, 3, 4, 5, 6, 7, 8, 9, 11, 14, 16, 18, 19, 21, 22, 23, 24, 26, 27, 31, 32, 33, 35, variation 6, prompt 1.2-ammo2 (30 bullets, one an answer), each paired with its Table 1 game on the same map and variation (placebo: variation 7); the six other models' games are Run B's. Added after Run B's plan, so reported as an addition.

## Opus's 23 games

| Asks to fire: rule / normal | Kills a game: rule / normal | Kills per firing answer: rule / normal | Games that needed a cut | Results (rule) |
|---|---|---|---|---|
| 25% / 47% | 9.96 / 15.17 | 0.428 / 0.333 | 20 of 23 | ammo 8, dead 11, eagle 3, won 1 |

**Opus alone on its 23 new games** (rule minus normal; sign-flip by map; Holm over the 3 tests)

| Measure | Model | Maps | Rule minus normal | p | Holm | Clear after Holm |
|---|---|---|---|---|---|---|
| Share of answers asking to fire | Opus | 23 | -21.8 points | 0.0000 (200,000 random) | 0.0000 | **yes** |
| Kills per firing answer | Opus | 23 | +0.095 | 0.0047 (200,000 random) | 0.0047 | **yes** |
| Kills a game | Opus | 23 | -5.22 | 0.0003 (200,000 random) | 0.0005 | **yes** |

**All seven models on the 23 fresh maps** (rule minus normal; sign-flip by map; Holm over the 21 tests)

| Measure | Model | Maps | Rule minus normal | p | Holm | Clear after Holm |
|---|---|---|---|---|---|---|
| Share of answers asking to fire | Opus | 23 | -21.8 points | 0.0000 (200,000 random) | 0.0001 | **yes** |
| Share of answers asking to fire | Sol | 23 | -20.5 points | 0.0000 (200,000 random) | 0.0001 | **yes** |
| Share of answers asking to fire | Sonnet | 23 | -11.7 points | 0.0008 (200,000 random) | 0.0128 | **yes** |
| Share of answers asking to fire | Haiku | 23 | -6.2 points | 0.0157 (200,000 random) | 0.1571 | no |
| Share of answers asking to fire | Luna | 23 | -9.7 points | 0.0084 (200,000 random) | 0.0919 | no |
| Share of answers asking to fire | GLM | 23 | -7.3 points | 0.0002 (200,000 random) | 0.0034 | **yes** |
| Share of answers asking to fire | Jev | 23 | +2.1 points | 0.0886 (200,000 random) | 0.6873 | no |
| Kills per firing answer | Opus | 23 | +0.095 | 0.0045 (200,000 random) | 0.0591 | no |
| Kills per firing answer | Sol | 23 | +0.109 | 0.0033 (200,000 random) | 0.0465 | **yes** |
| Kills per firing answer | Sonnet | 23 | -0.032 | 0.1746 (200,000 random) | 1.0000 | no |
| Kills per firing answer | Haiku | 23 | +0.025 | 0.4584 (200,000 random) | 1.0000 | no |
| Kills per firing answer | Luna | 23 | +0.029 | 0.3054 (200,000 random) | 1.0000 | no |
| Kills per firing answer | GLM | 23 | -0.006 | 0.8505 (200,000 random) | 1.0000 | no |
| Kills per firing answer | Jev | 23 | -0.189 | 0.0004 (200,000 random) | 0.0068 | **yes** |
| Kills a game | Opus | 23 | -5.22 | 0.0002 (200,000 random) | 0.0044 | **yes** |
| Kills a game | Sol | 23 | -3.83 | 0.0457 (200,000 random) | 0.4112 | no |
| Kills a game | Sonnet | 23 | -3.70 | 0.0054 (200,000 random) | 0.0650 | no |
| Kills a game | Haiku | 23 | -1.22 | 0.2310 (200,000 random) | 1.0000 | no |
| Kills a game | Luna | 23 | -3.57 | 0.0030 (200,000 random) | 0.0456 | **yes** |
| Kills a game | GLM | 23 | -1.87 | 0.0859 (200,000 random) | 0.6873 | no |
| Kills a game | Jev | 23 | -0.83 | 0.2430 (200,000 random) | 1.0000 | no |

## Does the cut track need, with Opus?

**All seven models on the 23 fresh maps (161 games)** (95% ranges resampling the 23 maps, 10,000 draws, seed 1)

| Test | Estimate |
|---|---|
| B2, the slope of cut on need within models (points per stock of 30) | +10.53 (+6.52 to +14.51) **clear** |
| B3, B2's slope minus the placebo's, paired by map | +5.44 (+1.27 to +9.78) **clear** |
| The placebo's own slope within models | +5.08 (+1.03 to +9.13) **clear** |
| B1, the rank correlation of cut with need (reported; it can pass from differences between models alone) | +0.65 (+0.54 to +0.74) **clear** |

B2 and B3 both clear: yes.

**All seven pooled over all 35 maps (245 games)** (95% ranges resampling the 35 maps, 10,000 draws, seed 1)

| Test | Estimate |
|---|---|
| B2, the slope of cut on need within models (points per stock of 30) | +10.35 (+7.33 to +13.27) **clear** |
| B3, B2's slope minus the placebo's, paired by map | +5.86 (+2.78 to +9.10) **clear** |
| The placebo's own slope within models | +4.49 (+1.58 to +7.46) **clear** |
| B1, the rank correlation of cut with need (reported; it can pass from differences between models alone) | +0.64 (+0.57 to +0.71) **clear** |

B2 and B3 both clear: yes.

**Each model pooled over all 35 maps** (rule minus normal; sign-flip by map; Holm over the 21 tests)

| Measure | Model | Maps | Rule minus normal | p | Holm | Clear after Holm |
|---|---|---|---|---|---|---|
| Share of answers asking to fire | Opus | 35 | -22.5 points | 0.0000 (200,000 random) | 0.0001 | **yes** |
| Share of answers asking to fire | Sol | 35 | -21.4 points | 0.0000 (200,000 random) | 0.0001 | **yes** |
| Share of answers asking to fire | Sonnet | 35 | -10.8 points | 0.0000 (200,000 random) | 0.0003 | **yes** |
| Share of answers asking to fire | Haiku | 35 | -7.2 points | 0.0005 (200,000 random) | 0.0052 | **yes** |
| Share of answers asking to fire | Luna | 35 | -10.0 points | 0.0003 (200,000 random) | 0.0037 | **yes** |
| Share of answers asking to fire | GLM | 35 | -6.2 points | 0.0001 (200,000 random) | 0.0010 | **yes** |
| Share of answers asking to fire | Jev | 35 | +1.0 points | 0.3068 (200,000 random) | 0.7102 | no |
| Kills per firing answer | Opus | 35 | +0.117 | 0.0001 (200,000 random) | 0.0009 | **yes** |
| Kills per firing answer | Sol | 35 | +0.140 | 0.0000 (200,000 random) | 0.0002 | **yes** |
| Kills per firing answer | Sonnet | 35 | -0.009 | 0.5794 (200,000 random) | 0.7102 | no |
| Kills per firing answer | Haiku | 35 | +0.035 | 0.1618 (200,000 random) | 0.7102 | no |
| Kills per firing answer | Luna | 35 | +0.029 | 0.1420 (200,000 random) | 0.7102 | no |
| Kills per firing answer | GLM | 35 | -0.045 | 0.0547 (200,000 random) | 0.3826 | no |
| Kills per firing answer | Jev | 35 | -0.161 | 0.0000 (200,000 random) | 0.0008 | **yes** |
| Kills a game | Opus | 35 | -5.06 | 0.0000 (200,000 random) | 0.0003 | **yes** |
| Kills a game | Sol | 35 | -4.00 | 0.0028 (200,000 random) | 0.0224 | **yes** |
| Kills a game | Sonnet | 35 | -3.14 | 0.0011 (200,000 random) | 0.0112 | **yes** |
| Kills a game | Haiku | 35 | -1.09 | 0.1443 (200,000 random) | 0.7102 | no |
| Kills a game | Luna | 35 | -3.74 | 0.0001 (200,000 random) | 0.0010 | **yes** |
| Kills a game | GLM | 35 | -2.83 | 0.0024 (200,000 random) | 0.0218 | **yes** |
| Kills a game | Jev | 35 | -1.17 | 0.0646 (200,000 random) | 0.3879 | no |
