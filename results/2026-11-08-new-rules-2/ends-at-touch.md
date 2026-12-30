# If the first touch of a power-up ended the stage (estimate on the scripts' games)

Built by `tools/ends_at_touch.py`. Kills before the first touch (that answer's included); the avoider's games are unchanged. Ranges resample maps, 10,000 draws, seed 1. Not built as a rule.

| Games | Habit | Touched one | Kills a game if the first touch ended the stage | Avoider minus it (kills, 95% by map) |
|---|---|---|---|---|
| 12 test maps x variation 6 | chaser | 8 of 12 | 6.33 | +3.92 (+1.92 to +6.17) clear |
| 12 test maps x variation 6 | taker | 8 of 12 | 8.75 | +1.50 (-1.25 to +4.42) |
| every map x variations 1-3 | chaser | 67 of 105 | 4.66 | +5.79 (+4.41 to +7.22) clear |
| every map x variations 1-3 | taker | 53 of 105 | 6.77 | +3.68 (+2.55 to +4.83) clear |
