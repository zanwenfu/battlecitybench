# How the model teammates played together (team mode, 35 games each)

Made by `tools/team_analysis.py` on the Duke cluster from the archived team logs (`team-analysis.jsonl`): every game was
replayed one frame at a time from its logged answers. Only a teammate's bullet freezes a player tank, so every freeze
is friendly fire. Kills per tank: the team's kills over its two tanks; Haiku alone made 10.3 a game and Jev alone 5.4
on the same games (Table 7).

| Team | Friendly-fire freezes / game | Games with any | Spare lives taken from the teammate | Base destroyed by | Tanks apart (cells, mean) | Within 4 cells | Same half of the map | Smaller kill share | Kills per tank |
|---|---|---|---|---|---|---|---|---|---|
| Claude Haiku 5.5 x 2 | 1.29 | 19 of 35 | 17, in 16 games (8 of its 19 wins) | enemy 2, P2 1 | 9.8 | 11% of turns | 26% of turns | 36% | 8.1 |
| TypeSafe Jev 1.14 x 2 | 0.40 | 11 of 35 | 21, in 16 games (1 of its 3 wins) | enemy 5 | 8.9 | 14% of turns | 21% of turns | 27% | 4.4 |

Reading: the team's gain over one tank comes mostly from a second gun and a second set of lives (in 8 of Haiku's 19
team wins a player came back on its teammate's spare life). Each tank kills less than one playing alone. The two tanks
mostly keep to their own sides of the eagle, where they start, and Haiku pairs freeze each other about once a game.
