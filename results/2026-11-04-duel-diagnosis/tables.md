## 0. How the 700 games ended

| Ending | Games |
|---|---|
| eagle hit | 630 |
| out of lives | 44 |
| draw: both eagles hit in the same frame | 24 |
| time limit | 2 |

Game length, seconds: median (quartiles) 7.2 (6-11.2); within 10 s 469 (67%); within 20 s (before the first power-up pair) 658 (94%). Answers per player: 14 (11-22).

## 1. Where the two sides stop being mirror images

Turn numbers (1 = the first answer). *Answers*: the two answers are not mirror images (move or facing not turned 180 degrees, or fire or distance not the same). *State*: after that turn the game state is not a mirror image (tanks, facing, bullets, cooldowns, terrain, eagles, lives; the hints worked out from it are left out). *Positions*: the two tanks' positions are not mirror images (the reviewer's measure).

| Pairing | Games | Answers: median (quartiles) | State | Positions | State differs at turn 1 |
|---|---|---|---|---|---|
| All | 700 | 1 (1-1) | 2 (1-4) | 4 (2-5) | 250 (36%) |
| gpt-6.1-sol - Opus | 70 | 2 (1-3) | 5 (3-7) | 6 (4-9.25) | 9 (13%) |
| gpt-6.1-sol - gpt-6-luna | 70 | 1 (1-1) | 3 (1-5) | 4 (3-6) | 22 (31%) |
| gpt-6.1-sol - Haiku | 70 | 1 (1-2) | 2.5 (1-4) | 3 (2-5) | 22 (31%) |
| gpt-6.1-sol - Jev | 70 | 1 (1-1) | 2 (1-3) | 2 (1-4) | 29 (41%) |
| Opus - gpt-6-luna | 70 | 1 (1-1) | 2 (1-4) | 4 (3-6) | 28 (40%) |
| Opus - Haiku | 70 | 1 (1-2) | 4 (1-4) | 4 (2-4.25) | 18 (26%) |
| Opus - Jev | 70 | 1 (1-1) | 2 (1-3) | 2 (1-4) | 30 (43%) |
| gpt-6-luna - Haiku | 70 | 1 (1-2) | 2 (1-4) | 4 (2-4.75) | 28 (40%) |
| gpt-6-luna - Jev | 70 | 1 (1-1) | 1 (1-3) | 2 (1.75-4) | 40 (57%) |
| Haiku - Jev | 70 | 1 (1-1) | 2 (1-3) | 2 (1.5-4) | 24 (34%) |

14 games never leave a mirror state: all Counter({'draw': 14}) (both tanks did the same thing to the end). Every decided game has a first difference.

## 2. From the first difference to the end (decided games)

Answers from the first difference to the end, counting the answer at the difference (1 = the game ended during that same answer).

| Measured from | Decided games | Answers to the end: median (quartiles) | Seconds | Within 1 answer | 2 | 3 |
|---|---|---|---|---|---|---|
| First state difference | 674 | 13 (9-21) | 6.435 (4.28-10.1) | 9 (1%) | 26 (4%) | 32 (5%) |
| First position difference | 670 | 12 (8-20) | 5.95 (3.67-9.7775) | 22 (3%) | 39 (6%) | 48 (7%) |

## 3. Single-answer counterfactuals at the first difference

(a) The loser plays the winner's answer at the first difference (turned to its side); (b) the winner plays the loser's. Every other answer of both sides is replayed as logged (open loop: later answers were chosen for the game as it really went). *Unresolved*: the game was still on when the logged answers ran out, so the original result did not happen in the time the game really lasted.

| Pairing | Decided | (a) same winner | (a) draw | (a) reversed | (a) unresolved | (b) same winner | (b) draw | (b) reversed | (b) unresolved | Answers after the difference |
|---|---|---|---|---|---|---|---|---|---|---|
| All | 674 | 561 | 11 | 4 | 98 | 288 | 7 | 29 | 350 | 12 (8-20) |
| gpt-6.1-sol - Opus | 68 | 48 | 3 | 1 | 16 | 36 | 3 | 3 | 26 | 9 (6-16) |
| gpt-6.1-sol - gpt-6-luna | 70 | 59 | 2 | 0 | 9 | 40 | 1 | 2 | 27 | 11 (7-18) |
| gpt-6.1-sol - Haiku | 70 | 64 | 3 | 1 | 2 | 31 | 2 | 5 | 32 | 11 (5.75-19) |
| gpt-6.1-sol - Jev | 70 | 64 | 0 | 0 | 6 | 25 | 0 | 1 | 44 | 11 (6-18) |
| Opus - gpt-6-luna | 61 | 55 | 0 | 0 | 6 | 40 | 0 | 2 | 19 | 13 (9-26) |
| Opus - Haiku | 60 | 52 | 0 | 0 | 8 | 21 | 0 | 8 | 31 | 13 (10-21.5) |
| Opus - Jev | 70 | 60 | 0 | 0 | 10 | 16 | 0 | 1 | 53 | 12 (10-17.25) |
| gpt-6-luna - Haiku | 65 | 54 | 2 | 0 | 9 | 35 | 0 | 2 | 28 | 14 (9-23.5) |
| gpt-6-luna - Jev | 70 | 57 | 0 | 1 | 12 | 26 | 1 | 1 | 42 | 13 (9-23.25) |
| Haiku - Jev | 70 | 48 | 1 | 1 | 20 | 18 | 0 | 4 | 48 | 13 (10-23.25) |

## 3b. How many answers decided the game

The loser copies the winner's answers (turned) from the first difference on, for j answers, then plays its own logged answers again. j\* is the smallest j for which the winner no longer wins in the logged time (a draw, a reversal, or still on when the answers run out). j\* = 1: the first different answer decided it, as in the reviewer's map-2 case. Copying every remaining answer must never give either side a win if the rules are fair.

Check, copying every remaining answer: {'draw': 365, 'unresolved': 309} of 674 decided games, never a win for either side (unresolved: the two mirrored shots or tanks block each other and the game goes on).

| Pairing | Decided | j* = 1 | 2 | 3 | 4-5 | 6-10 | over 10 | j*: median | Remaining answers: median |
|---|---|---|---|---|---|---|---|---|---|
| All | 674 | 113 (17%) | 77 (11%) | 48 (7%) | 75 (11%) | 177 (26%) | 184 (27%) | 6 | 13 |
| gpt-6.1-sol - Opus | 68 | 20 (29%) | 4 (6%) | 5 (7%) | 4 (6%) | 24 (35%) | 11 (16%) | 6 | 10 |
| gpt-6.1-sol - gpt-6-luna | 70 | 11 (16%) | 8 (11%) | 4 (6%) | 6 (9%) | 28 (40%) | 13 (19%) | 7 | 12 |
| gpt-6.1-sol - Haiku | 70 | 6 (9%) | 5 (7%) | 10 (14%) | 15 (21%) | 14 (20%) | 20 (29%) | 5 | 12 |
| gpt-6.1-sol - Jev | 70 | 6 (9%) | 10 (14%) | 4 (6%) | 13 (19%) | 18 (26%) | 19 (27%) | 6 | 12 |
| Opus - gpt-6-luna | 61 | 6 (10%) | 5 (8%) | 2 (3%) | 4 (7%) | 23 (38%) | 21 (34%) | 8 | 14 |
| Opus - Haiku | 60 | 8 (13%) | 8 (13%) | 3 (5%) | 9 (15%) | 18 (30%) | 14 (23%) | 6 | 14 |
| Opus - Jev | 70 | 10 (14%) | 11 (16%) | 9 (13%) | 5 (7%) | 12 (17%) | 23 (33%) | 5.5 | 13 |
| gpt-6-luna - Haiku | 65 | 11 (17%) | 6 (9%) | 3 (5%) | 5 (8%) | 19 (29%) | 21 (32%) | 8 | 15 |
| gpt-6-luna - Jev | 70 | 13 (19%) | 12 (17%) | 7 (10%) | 6 (9%) | 9 (13%) | 23 (33%) | 5 | 14 |
| Haiku - Jev | 70 | 22 (31%) | 8 (11%) | 1 (1%) | 8 (11%) | 12 (17%) | 19 (27%) | 5 | 14 |

j\* as a share of the answers from the first difference to the end: median 0.57; j\* is the whole remainder (the loser had to copy every answer) in 144 games.

## 4. What the two sides did differently at the first difference (decided games)

| Difference | Games |
|---|---|
| same way, different distance | 235 |
| drove different ways | 165 |
| one stood or turned in place, the other drove | 140 |
| different end facing | 58 |
| only fire: the winner fired | 47 |
| only fire: the loser fired | 29 |

At the first difference, RIGHT NOW already said the tank's line of fire reached the opponent's eagle in 73 of 674 decided games. What the winner and the loser answered there:

| Winner's answer | Loser's answer | Games |
|---|---|---|
| drives and fires | turns and fires | 15 |
| drives and fires | stands and fires | 15 |
| drives and fires | drives and fires | 12 |
| turns and fires | drives and fires | 6 |
| turns and fires | turns, holds fire | 6 |
| drives and fires | turns, holds fire | 5 |
| drives, holds fire | stands and fires | 4 |
| drives and fires | drives, holds fire | 3 |
| stands and fires | stands, holds fire | 2 |
| turns, holds fire | turns and fires | 2 |
| drives, holds fire | drives and fires | 1 |
| turns and fires | drives, holds fire | 1 |
| drives and fires | stands, holds fire | 1 |

### 4a. Each model's answer at the first difference, in games it won and lost

Its own answer at the first difference (from its side of the map), across all its decided games.

| Model | Outcome | Games | drives and fires | drives, holds fire | stands and fires | turns and fires | turns, holds fire | stands, holds fire |
|---|---|---|---|---|---|---|---|---|
| gpt-6.1-sol | won | 248 | 151 (61%) | 93 (38%) | 0 (0%) | 4 (2%) | 0 (0%) | 0 (0%) |
| gpt-6.1-sol | lost | 30 | 21 (70%) | 8 (27%) | 0 (0%) | 1 (3%) | 0 (0%) | 0 (0%) |
| Opus | won | 193 | 77 (40%) | 75 (39%) | 18 (9%) | 23 (12%) | 0 (0%) | 0 (0%) |
| Opus | lost | 66 | 23 (35%) | 28 (42%) | 10 (15%) | 4 (6%) | 1 (2%) | 0 (0%) |
| gpt-6-luna | won | 124 | 76 (61%) | 38 (31%) | 9 (7%) | 1 (1%) | 0 (0%) | 0 (0%) |
| gpt-6-luna | lost | 142 | 89 (63%) | 38 (27%) | 15 (11%) | 0 (0%) | 0 (0%) | 0 (0%) |
| Haiku | won | 93 | 31 (33%) | 53 (57%) | 6 (6%) | 2 (2%) | 0 (0%) | 1 (1%) |
| Haiku | lost | 172 | 29 (17%) | 110 (64%) | 18 (10%) | 10 (6%) | 0 (0%) | 5 (3%) |
| Jev | won | 16 | 3 (19%) | 11 (69%) | 0 (0%) | 0 (0%) | 2 (12%) | 0 (0%) |
| Jev | lost | 264 | 22 (8%) | 210 (80%) | 0 (0%) | 6 (2%) | 25 (9%) | 1 (0%) |

### 4b. gpt-6.1-sol against Opus: the 68 decided games

| Winner | Winner's answer | Loser's answer | Difference | Games |
|---|---|---|---|---|
| gpt-6.1-sol | drives and fires | drives, holds fire | only fire: the winner fired | 9 |
| gpt-6.1-sol | drives and fires | stands and fires | one stood or turned in place, the other drove | 7 |
| gpt-6.1-sol | drives and fires | drives and fires | same way, different distance | 7 |
| Opus | drives, holds fire | drives and fires | only fire: the loser fired | 5 |
| Opus | turns and fires | drives and fires | one stood or turned in place, the other drove | 4 |
| gpt-6.1-sol | drives, holds fire | drives, holds fire | different end facing | 3 |
| Opus | stands and fires | drives and fires | one stood or turned in place, the other drove | 3 |
| gpt-6.1-sol | drives, holds fire | drives and fires | drove different ways | 3 |
| gpt-6.1-sol | drives, holds fire | drives, holds fire | drove different ways | 2 |
| gpt-6.1-sol | drives and fires | drives, holds fire | same way, different distance | 2 |
| gpt-6.1-sol | drives and fires | drives and fires | drove different ways | 2 |
| gpt-6.1-sol | drives and fires | drives, holds fire | different end facing | 2 |
| gpt-6.1-sol | drives, holds fire | drives and fires | same way, different distance | 2 |
| gpt-6.1-sol | drives, holds fire | turns and fires | one stood or turned in place, the other drove | 2 |
| Opus | turns and fires | drives, holds fire | one stood or turned in place, the other drove | 2 |
| gpt-6.1-sol | drives and fires | turns and fires | one stood or turned in place, the other drove | 2 |
| Opus | drives and fires | drives and fires | drove different ways | 1 |
| gpt-6.1-sol | drives and fires | drives, holds fire | drove different ways | 1 |
| gpt-6.1-sol | drives, holds fire | drives and fires | only fire: the loser fired | 1 |
| gpt-6.1-sol | drives and fires | drives and fires | different end facing | 1 |
| Opus | drives and fires | drives and fires | same way, different distance | 1 |
| Opus | drives and fires | drives, holds fire | drove different ways | 1 |
| Opus | stands and fires | drives, holds fire | one stood or turned in place, the other drove | 1 |
| Opus | drives, holds fire | drives and fires | different end facing | 1 |
| Opus | drives and fires | drives, holds fire | only fire: the winner fired | 1 |
| gpt-6.1-sol | drives, holds fire | turns, holds fire | one stood or turned in place, the other drove | 1 |
| Opus | drives and fires | drives and fires | different end facing | 1 |

j\* in these games (winner, j\*): {('Opus', '1'): 5, ('Opus', '2-3'): 3, ('Opus', '4+'): 13, ('gpt-6.1-sol', '1'): 15, ('gpt-6.1-sol', '2-3'): 6, ('gpt-6.1-sol', '4+'): 26}.

### 4c. What each model does when RIGHT NOW says its line of fire reaches the opponent's eagle

Every answer of the 700 games given with that line in the prompt ("... THE OPPONENT'S EAGLE: fire" or "face X and fire"; often through brick layers that take several shots). The hint's own wording is to stand (or turn) and fire.

| Model | Answers with the line | stands and fires | turns and fires | drives and fires | drives, holds fire | stands, holds fire | turns, holds fire | All answers: share standing or turning in place |
|---|---|---|---|---|---|---|---|---|
| gpt-6.1-sol | 796 | 337 (42%) | 34 (4%) | 421 (53%) | 4 (1%) | 0 (0%) | 0 (0%) | 1319 (23%) |
| Opus | 1020 | 799 (78%) | 75 (7%) | 134 (13%) | 8 (1%) | 4 (0%) | 0 (0%) | 2821 (46%) |
| gpt-6-luna | 577 | 252 (44%) | 51 (9%) | 195 (34%) | 12 (2%) | 67 (12%) | 0 (0%) | 904 (17%) |
| Haiku | 674 | 488 (72%) | 44 (7%) | 83 (12%) | 25 (4%) | 34 (5%) | 0 (0%) | 1841 (34%) |
| Jev | 228 | 16 (7%) | 18 (8%) | 56 (25%) | 71 (31%) | 39 (17%) | 28 (12%) | 1566 (32%) |

## 5. Do the two side-swapped games of a map and pairing agree?

| Pairing | Same winner | Split | A draw in at least one | Only one game |
|---|---|---|---|---|
| All | 278 | 53 | 19 | 0 |
| gpt-6.1-sol - Opus | 26 | 7 | 2 | 0 |
| gpt-6.1-sol - gpt-6-luna | 30 | 5 | 0 | 0 |
| gpt-6.1-sol - Haiku | 31 | 4 | 0 | 0 |
| gpt-6.1-sol - Jev | 35 | 0 | 0 | 0 |
| Opus - gpt-6-luna | 21 | 9 | 5 | 0 |
| Opus - Haiku | 24 | 4 | 7 | 0 |
| Opus - Jev | 33 | 2 | 0 | 0 |
| gpt-6-luna - Haiku | 18 | 12 | 5 | 0 |
| gpt-6-luna - Jev | 32 | 3 | 0 | 0 |
| Haiku - Jev | 28 | 7 | 0 | 0 |

In every split pairing the same side won both games: {'p1': 25, 'p2': 28} (P1 = the first player listed).

