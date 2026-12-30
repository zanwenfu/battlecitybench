### The models (Table V4 games and the self-play of variation 6)

| Player | Against | Games | Points a game | Opponent's points | Won-drawn-lost |
|---|---|---|---|---|---|
| Claude Haiku 5.5 | itself | 16 | 11.9 | 11.9 | 5-6-5 |
| Claude Haiku 5.5 | TypeSafe Jev 1.14 | 32 | 14.9 | 6.8 | 25-7-0 |
| Claude Haiku 5.5 | gpt-6-luna | 32 | 11.8 | 11.8 | 7-21-4 |
| TypeSafe Jev 1.14 | Claude Haiku 5.5 | 32 | 6.8 | 14.9 | 0-7-25 |
| TypeSafe Jev 1.14 | itself | 16 | 8.1 | 8.1 | 1-14-1 |
| TypeSafe Jev 1.14 | gpt-6-luna | 32 | 6.8 | 15.5 | 1-4-27 |
| gpt-6-luna | Claude Haiku 5.5 | 32 | 11.8 | 11.8 | 4-21-7 |
| gpt-6-luna | itself | 16 | 11.8 | 11.8 | 6-4-6 |
| gpt-6-luna | TypeSafe Jev 1.14 | 32 | 15.5 | 6.8 | 27-4-1 |

### The scripts, on the same 8 maps and variations 6 and 7, same rules

| Player | Against | Games | Points a game | Opponent's points | Won-drawn-lost |
|---|---|---|---|---|---|
| Random moves | itself | 32 | 2.8 | 2.8 | 14-4-14 |
| Random moves | Text-following script | 32 | 1.5 | 19.1 | 0-0-32 |
| Shooting script | itself | 32 | 9.1 | 9.1 | 0-32-0 |
| Shooting script | Text-following script | 32 | 12.2 | 11.7 | 5-27-0 |
| Text-following script | itself | 32 | 11.9 | 11.9 | 1-30-1 |
| Text-following script | Random moves | 32 | 19.1 | 1.5 | 32-0-0 |
| Text-following script | Shooting script | 32 | 11.7 | 12.2 | 0-27-5 |


| Player | Map-variations | Ahead of the text-following script | Level | Behind | Mean margin a game |
|---|---|---|---|---|---|
| Random moves | 16 | 0 | 0 | 16 | -17.66 |
| Shooting script | 16 | 3 | 13 | 0 | +0.44 |

### The models against the text-following script, both sides, same games and rules

| Player | Against | Games | Points a game | Opponent's points | Won-drawn-lost |
|---|---|---|---|---|---|
| Claude Haiku 5.5 | Text-following script | 32 | 12.1 | 11.6 | 10-20-2 |
| gpt-6-luna | Text-following script | 32 | 12.4 | 11.4 | 14-14-4 |
| Text-following script | Claude Haiku 5.5 | 32 | 11.6 | 12.1 | 2-20-10 |
| Text-following script | gpt-6-luna | 32 | 11.4 | 12.4 | 4-14-14 |

| Player | Map-variations | Ahead of the text-following script | Level | Behind | Mean margin a game |
|---|---|---|---|---|---|
| Claude Haiku 5.5 | 16 | 8 | 7 | 1 | +0.47 |
| gpt-6-luna | 16 | 8 | 6 | 2 | +0.97 |

Claude Haiku 5.5 against itself: P1 won 2, P2 won 3, drawn 3 of 8 games

gpt-6-luna against itself: P1 won 2, P2 won 4, drawn 2 of 8 games

TypeSafe Jev 1.14 against itself: P1 won 0, P2 won 1, drawn 7 of 8 games

Text-following script against itself: P1 won 1, P2 won 0, drawn 15 of 16 games

Random moves against itself: P1 won 8, P2 won 6, drawn 2 of 16 games

Shooting script against itself: P1 won 0, P2 won 0, drawn 16 of 16 games

(In the tables a game against itself counts once from each side.)
