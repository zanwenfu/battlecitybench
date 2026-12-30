# Owed fixes 4 and 6 (written by tools/owed_fixes.py; saved files only)

## Fix 4. The free-for-all: the 8 Nov pair test on the 23 later games and on all 35

Test: exact two-sided sign-flip by game on the kills difference (every sign pattern counted), Holm over the 21 pairs, as fixed on 8 Nov (`results/2026-11-08-review-followups/rule2_holm.md`) before the 23 later games were played on 9 Nov. Rank correlation: Spearman between free-for-all kills and solo kills (Table 1, 105 games a model), exact p over the 5,040 orders.

Checks passed: the first 12 games give 4 of 21 clear pairs and Sol > Haiku p 0.0024, as on 8 Nov; rho +0.857, p 0.0238, as on 8 Nov; all 35 give the same 7 of 21 clear pairs as the 200,000-draw test of 9 Nov.

| Games | Maps | Clear pairs after Holm | Which | Rank correlation with solo kills (exact p) |
|---|---|---|---|---|
| first 12 (8 Nov test) | 1, 10, 12, 13, 15, 17, 20, 25, 28, 29, 30, 34 | 4 of 21 | sol > haiku; sol > jev; opus > jev; sonnet > jev | +0.857 (0.0238) |
| 23 later (played after the test was fixed) | 2, 3, 4, 5, 6, 7, 8, 9, 11, 14, 16, 18, 19, 21, 22, 23, 24, 26, 27, 31, 32, 33, 35 | 4 of 21 | sol > glm5; sol > jev; opus > glm5; opus > jev | +0.955 (0.0032) |
| all 35 | 1, 2, 3, 4, 5, 6, 7, 8, 9, 10, 11, 12, 13, 14, 15, 16, 17, 18, 19, 20, 21, 22, 23, 24, 25, 26, 27, 28, 29, 30, 31, 32, 33, 34, 35 | 7 of 21 | sol > haiku; sol > glm5; sol > jev; opus > glm5; opus > jev; sonnet > jev; luna > jev | +0.929 (0.0067) |

Kills a game:

| Agent | Solo (Table 1) | First 12 | Later 23 | All 35 |
|---|---|---|---|---|
| opus | 15.69 | 3.42 | 3.57 | 3.51 |
| sol | 15.45 | 3.83 | 4.13 | 4.03 |
| sonnet | 10.53 | 3.33 | 2.61 | 2.86 |
| haiku | 10.43 | 1.67 | 2.57 | 2.26 |
| luna | 10.24 | 3.25 | 2.57 | 2.80 |
| glm5 | 8.67 | 2.42 | 1.74 | 1.97 |
| jev | 4.67 | 1.08 | 1.65 | 1.46 |

Every pair, the 23 later games:

| Pair | Kills a game, difference | Games a better / b better | Exact p | Holm |
|---|---|---|---|---|
| sol > opus | +0.57 | 12 / 8 | 0.3971 | 1.0000 |
| sol > sonnet | +1.52 | 15 / 6 | 0.0268 | 0.3758 |
| sol > luna | +1.57 | 15 / 6 | 0.0175 | 0.2623 |
| sol > haiku | +1.57 | 13 / 5 | 0.0083 | 0.1411 |
| sol > glm5 | +2.39 | 17 / 3 | 0.0002 | 0.0034 |
| sol > jev | +2.48 | 17 / 2 | 0.0000 | 0.0010 |
| opus > sonnet | +0.96 | 13 / 4 | 0.0299 | 0.3888 |
| opus > luna | +1.00 | 16 / 6 | 0.0906 | 0.7799 |
| opus > haiku | +1.00 | 15 / 6 | 0.0767 | 0.7666 |
| opus > glm5 | +1.83 | 17 / 4 | 0.0011 | 0.0192 |
| opus > jev | +1.91 | 17 / 3 | 0.0002 | 0.0047 |
| sonnet > luna | +0.04 | 14 / 7 | 1.0000 | 1.0000 |
| sonnet > haiku | +0.04 | 10 / 10 | 1.0000 | 1.0000 |
| sonnet > glm5 | +0.87 | 12 / 6 | 0.0403 | 0.4444 |
| sonnet > jev | +0.96 | 15 / 3 | 0.0133 | 0.2131 |
| luna > haiku | +0.00 | 11 / 7 | 1.0000 | 1.0000 |
| luna > glm5 | +0.83 | 12 / 4 | 0.0994 | 0.7799 |
| luna > jev | +0.91 | 12 / 8 | 0.0950 | 0.7799 |
| haiku > glm5 | +0.83 | 12 / 6 | 0.0867 | 0.7799 |
| haiku > jev | +0.91 | 12 / 5 | 0.0370 | 0.4444 |
| glm5 > jev | +0.09 | 9 / 11 | 0.9034 | 1.0000 |

Every pair, all 35 games:

| Pair | Kills a game, difference | Games a better / b better | Exact p | Holm |
|---|---|---|---|---|
| sol > opus | +0.51 | 19 / 12 | 0.3286 | 0.9859 |
| sol > sonnet | +1.17 | 21 / 10 | 0.0156 | 0.1871 |
| sol > luna | +1.23 | 22 / 10 | 0.0227 | 0.2274 |
| sol > haiku | +1.77 | 24 / 6 | 0.0001 | 0.0010 |
| sol > glm5 | +2.06 | 26 / 5 | 0.0001 | 0.0009 |
| sol > jev | +2.57 | 28 / 2 | 0.0000 | 0.0000 |
| opus > sonnet | +0.66 | 19 / 9 | 0.0726 | 0.5807 |
| opus > luna | +0.71 | 20 / 12 | 0.1342 | 0.8981 |
| opus > haiku | +1.26 | 22 / 9 | 0.0066 | 0.0927 |
| opus > glm5 | +1.54 | 24 / 5 | 0.0001 | 0.0021 |
| opus > jev | +2.06 | 27 / 3 | 0.0000 | 0.0000 |
| sonnet > luna | +0.06 | 19 / 11 | 0.9540 | 1.0000 |
| sonnet > haiku | +0.60 | 18 / 12 | 0.1515 | 0.8981 |
| sonnet > glm5 | +0.89 | 20 / 9 | 0.0184 | 0.2023 |
| sonnet > jev | +1.40 | 26 / 3 | 0.0000 | 0.0007 |
| luna > haiku | +0.54 | 18 / 10 | 0.2428 | 0.9713 |
| luna > glm5 | +0.83 | 20 / 7 | 0.0383 | 0.3447 |
| luna > jev | +1.34 | 21 / 8 | 0.0017 | 0.0255 |
| haiku > glm5 | +0.29 | 16 / 13 | 0.5226 | 1.0000 |
| haiku > jev | +0.80 | 18 / 9 | 0.0114 | 0.1483 |
| glm5 > jev | +0.51 | 15 / 12 | 0.1283 | 0.8981 |

## Fix 6. Counts across folders

**One-on-one games:** 1470 games, 1413 decided (700 from `2026-11-04-duel-diagnosis/per_game.csv`, 770 from `2026-11-12-duels-unseen/outputs/diag_new.jsonl`, as in `2026-11-12-wmac-numbers/duel_all.py`). The folder whose log archive holds each game:

| Folder | Games | Decided |
|---|---|---|
| 2026-11-03-versus | 54 | 53 |
| 2026-11-04-duel-35-maps | 638 | 615 |
| 2026-11-04-duel-cut8 | 8 | 6 |
| 2026-11-09-full-package | 770 | 739 |

Games whose log is in no archive: 0.

By the folder of the sweep's manifest (where the run was recorded):

| Folder | Games |
|---|---|
| 2026-11-03-versus | 48 |
| 2026-11-03-versus+2026-11-04-duel-35-maps | 6 |
| 2026-11-04-duel-35-maps | 638 |
| 2026-11-04-duel-cut8 | 8 |
| 2026-11-09-full-package | 770 |

**Free-for-all:** 35 games: 12 in `2026-11-06-new-rules` (maps 1, 10, 12, 13, 15, 17, 20, 25, 28, 29, 30, 34), 23 in `2026-11-09-full-package`.

**Opus's limited-bullets games** (sweep labels ending in 'opus-am'): 35 maps in all; `2026-11-08-q1q2` 12 maps (1, 10, 12, 13, 15, 17, 20, 25, 28, 29, 30, 34); `2026-11-09-full-package` 23 maps (2, 3, 4, 5, 6, 7, 8, 9, 11, 14, 16, 18, 19, 21, 22, 23, 24, 26, 27, 31, 32, 33, 35).
