# Run B: limited bullets on the 23 other maps (written by tools/final_b.py)

138 new games: Sol, Sonnet, Haiku, Luna, GLM, Jev on maps 2, 3, 4, 5, 6, 7, 8, 9, 11, 14, 16, 18, 19, 21, 22, 23, 24, 26, 27, 31, 32, 33, 35, variation 6, prompt 1.2-ammo2 (30 bullets, one an answer), each paired with its Table 1 game on the same map and variation; the placebo uses its variation-7 game. Plan: research_notes/analysis_plan_confirm_2026-11-08.md, amendment.

## Each model, the new games

| Model | Asks to fire: rule / normal | Kills a game: rule / normal | Games that needed a cut (normal over 30 firing answers) |
|---|---|---|---|
| Sol | 23% / 44% | 11.39 / 15.22 | 17 of 23 |
| Sonnet | 26% / 37% | 6.13 / 9.83 | 11 of 23 |
| Haiku | 27% / 33% | 8.57 / 9.78 | 7 of 23 |
| Luna | 34% / 43% | 7.61 / 11.17 | 14 of 23 |
| GLM | 25% / 33% | 5.70 / 7.57 | 9 of 23 |
| Jev | 13% / 11% | 3.65 / 4.48 | 0 of 23 |

## Does the cut track need? (confirmation)

**The planned tests on the 138 new games alone** (95% ranges resampling the 23 maps, 10,000 draws, seed 1)

| Test | Estimate |
|---|---|
| B2, the slope of cut on need within models (points per stock of 30) | +9.98 (+6.20 to +13.89) **clear** |
| B3, B2's slope minus the placebo's, paired by map | +4.05 (-0.40 to +8.36) |
| The placebo's own slope within models | +5.93 (+1.85 to +10.56) **clear** |
| B1, the rank correlation of cut with need (reported; it can pass from differences between models alone) | +0.62 (+0.51 to +0.72) **clear** |

**Verdict by the plan:** B2 and B3 do not both pass: see the plan for what the paper says.

**B4, each model on its 23 new games** (rule minus normal; sign-flip by map; Holm over the 18 tests)

| Measure | Model | Maps | Rule minus normal | p | Holm | Clear after Holm |
|---|---|---|---|---|---|---|
| Share of answers asking to fire | Sol | 23 | -20.5 points | 0.0000 (200,000 random) | 0.0001 | **yes** |
| Share of answers asking to fire | Sonnet | 23 | -11.7 points | 0.0007 (200,000 random) | 0.0103 | **yes** |
| Share of answers asking to fire | Haiku | 23 | -6.2 points | 0.0165 (200,000 random) | 0.1647 | no |
| Share of answers asking to fire | Luna | 23 | -9.7 points | 0.0082 (200,000 random) | 0.0907 | no |
| Share of answers asking to fire | GLM | 23 | -7.3 points | 0.0001 (200,000 random) | 0.0023 | **yes** |
| Share of answers asking to fire | Jev | 23 | +2.1 points | 0.0887 (200,000 random) | 0.6772 | no |
| Kills per firing answer | Sol | 23 | +0.109 | 0.0036 (200,000 random) | 0.0477 | **yes** |
| Kills per firing answer | Sonnet | 23 | -0.032 | 0.1740 (200,000 random) | 1.0000 | no |
| Kills per firing answer | Haiku | 23 | +0.025 | 0.4587 (200,000 random) | 1.0000 | no |
| Kills per firing answer | Luna | 23 | +0.029 | 0.3030 (200,000 random) | 1.0000 | no |
| Kills per firing answer | GLM | 23 | -0.006 | 0.8486 (200,000 random) | 1.0000 | no |
| Kills per firing answer | Jev | 23 | -0.189 | 0.0003 (200,000 random) | 0.0054 | **yes** |
| Kills a game | Sol | 23 | -3.83 | 0.0449 (200,000 random) | 0.4038 | no |
| Kills a game | Sonnet | 23 | -3.70 | 0.0050 (200,000 random) | 0.0600 | no |
| Kills a game | Haiku | 23 | -1.22 | 0.2313 (200,000 random) | 1.0000 | no |
| Kills a game | Luna | 23 | -3.57 | 0.0034 (200,000 random) | 0.0477 | **yes** |
| Kills a game | GLM | 23 | -1.87 | 0.0846 (200,000 random) | 0.6772 | no |
| Kills a game | Jev | 23 | -0.83 | 0.2418 (200,000 random) | 1.0000 | no |

## Pooled over all 35 maps

**Pooled over all 35 maps (the first 84 games and the new 138)** (95% ranges resampling the 35 maps, 10,000 draws, seed 1)

| Test | Estimate |
|---|---|
| B2, the slope of cut on need within models (points per stock of 30) | +9.98 (+6.95 to +12.80) **clear** |
| B3, B2's slope minus the placebo's, paired by map | +4.95 (+1.62 to +8.16) **clear** |
| The placebo's own slope within models | +5.03 (+2.14 to +8.16) **clear** |
| B1, the rank correlation of cut with need (reported; it can pass from differences between models alone) | +0.62 (+0.54 to +0.70) **clear** |

**Each model pooled (Opus on its 12 maps, the others on 35)** (rule minus normal; sign-flip by map; Holm over the 21 tests)

| Measure | Model | Maps | Rule minus normal | p | Holm | Clear after Holm |
|---|---|---|---|---|---|---|
| Share of answers asking to fire | Opus | 12 | -23.9 points | 0.0020 (exact) | 0.0234 | **yes** |
| Share of answers asking to fire | Sol | 35 | -21.4 points | 0.0000 (200,000 random) | 0.0001 | **yes** |
| Share of answers asking to fire | Sonnet | 35 | -10.8 points | 0.0000 (200,000 random) | 0.0002 | **yes** |
| Share of answers asking to fire | Haiku | 35 | -7.2 points | 0.0004 (200,000 random) | 0.0060 | **yes** |
| Share of answers asking to fire | Luna | 35 | -10.0 points | 0.0003 (200,000 random) | 0.0043 | **yes** |
| Share of answers asking to fire | GLM | 35 | -6.2 points | 0.0001 (200,000 random) | 0.0015 | **yes** |
| Share of answers asking to fire | Jev | 35 | +1.0 points | 0.3061 (200,000 random) | 0.7125 | no |
| Kills per firing answer | Opus | 12 | +0.158 | 0.0083 (exact) | 0.0747 | no |
| Kills per firing answer | Sol | 35 | +0.140 | 0.0000 (200,000 random) | 0.0001 | **yes** |
| Kills per firing answer | Sonnet | 35 | -0.009 | 0.5796 (200,000 random) | 0.7125 | no |
| Kills per firing answer | Haiku | 35 | +0.035 | 0.1632 (200,000 random) | 0.7125 | no |
| Kills per firing answer | Luna | 35 | +0.029 | 0.1425 (200,000 random) | 0.7125 | no |
| Kills per firing answer | GLM | 35 | -0.045 | 0.0551 (200,000 random) | 0.3855 | no |
| Kills per firing answer | Jev | 35 | -0.161 | 0.0001 (200,000 random) | 0.0012 | **yes** |
| Kills a game | Opus | 12 | -4.75 | 0.0098 (exact) | 0.0781 | no |
| Kills a game | Sol | 35 | -4.00 | 0.0028 (200,000 random) | 0.0284 | **yes** |
| Kills a game | Sonnet | 35 | -3.14 | 0.0012 (200,000 random) | 0.0150 | **yes** |
| Kills a game | Haiku | 35 | -1.09 | 0.1440 (200,000 random) | 0.7125 | no |
| Kills a game | Luna | 35 | -3.74 | 0.0000 (200,000 random) | 0.0007 | **yes** |
| Kills a game | GLM | 35 | -2.83 | 0.0025 (200,000 random) | 0.0276 | **yes** |
| Kills a game | Jev | 35 | -1.17 | 0.0642 (200,000 random) | 0.3855 | no |
