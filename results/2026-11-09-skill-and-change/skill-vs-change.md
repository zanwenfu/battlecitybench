# Does skill in the classic game predict how a model does when the game changes? (written by tools/skill_vs_change.py; exploratory)

Classic skill = kills a game in Table 1 (105 games): Opus 15.69, Sol 15.45, Sonnet 10.53, Haiku 10.43, Luna 10.24, GLM 8.67, Jev 4.67. Rank correlations across the seven models, two-sided exact p over all 5,040 orderings; with seven models only a correlation of about 0.79 or more reaches p 0.05, so each row alone is weak; asked after the data.

| Change | (a) Score under it, rank correlation with classic skill | (b) Share of classic score kept: range; correlation with skill | (c) How much play moved: range; correlation with skill |
|---|---|---|---|
| Limited bullets (35 maps) | +0.86 (p 0.024) | 66-90%; -0.11 (p 0.840) | cut in answers asking to fire, points: -1.0 to +22.5; +0.96 (p 0.003) |
| Standing still costs a life (12 maps) | +0.88 (p 0.015) | 81-108%; +0.07 (p 0.906) | cut in answers staying put, points: +5.5 to +33.0; -0.04 (p 0.963) |
| Hints off (105 games; GLM 36) | +0.86 (p 0.024) | 33-98%; +0.79 (p 0.048) | - |
| Real time (35 maps) | +0.29 (p 0.556) | 24-101%; -0.21 (p 0.662) | rise in answers asking to fire, points: +0.9 to +42.0; +0.54 (p 0.236) |
| Eagle duel (1,470 games; score = rating) | +0.86 (p 0.024) | - | rise in answers asking to fire, points (first answers): +2.9 to +35.8; +0.43 (p 0.354) |
| Free-for-all (35 games; score = kills) | +0.93 (p 0.007) | - | - |
| Power-up race (96 games, 3 models) | Luna 13.6, Haiku 13.4, Jev 6.8 points a game: the classic order (Haiku 10.43, Luna 10.24, Jev 4.67) apart from the two near-tied | - | power-ups named in 87-95% of plans against 8% alone; all three fire less |
| One against two (Sol alone) | one strong model only: no correlation possible | - | - |

## Each model (ordered by classic skill)

**Limited bullets (35 maps).** Opus 10.66, kept 68%, play +22.5; Sol 11.57, kept 74%, play +21.4; Sonnet 7.20, kept 70%, play +10.8; Haiku 9.26, kept 90%, play +7.2; Luna 8.00, kept 68%, play +10.0; GLM 5.49, kept 66%, play +6.2; Jev 4.23, kept 78%, play -1.0.
**Standing still costs a life (12 maps).** Opus 15.67, kept 94%, play +26.0; Sol 15.67, kept 96%, play +9.5; Sonnet 12.25, kept 108%, play +22.3; Haiku 12.00, kept 105%, play +19.8; Luna 12.58, kept 98%, play +5.5; GLM 9.67, kept 99%, play +9.9; Jev 5.83, kept 81%, play +33.0.
**Hints off (105 games; GLM 36).** Opus 15.33, kept 98%; Sol 15.16, kept 98%; Sonnet 7.50, kept 71%; Haiku 8.35, kept 80%; Luna 9.30, kept 91%; GLM 3.25, kept 33%; Jev 3.11, kept 67%.
**Real time (35 maps).** Opus 6.17, kept 39%, play +27.7; Sol 3.74, kept 24%, play +42.0; Sonnet 5.06, kept 49%, play +19.2; Haiku 3.17, kept 31%, play +0.9; Luna 4.43, kept 38%, play +30.0; GLM 2.26, kept 27%, play +18.6; Jev 5.43, kept 101%, play +5.8.
**Eagle duel (1,470 games; score = rating).** Opus 1.51, play +22.0; Sol 2.49, play +10.9; Sonnet -0.08, play +5.4; Haiku -0.22, play +35.8; Luna 0.30, play +16.3; GLM -1.51, play +2.9; Jev -2.49, play +5.7.
**Free-for-all (35 games; score = kills).** Opus 3.51; Sol 4.03; Sonnet 2.86; Haiku 2.26; Luna 2.80; GLM 1.97; Jev 1.46.

