# Bullets fired a game in the normal game

Built by `tools/shots.py` on the cluster (`shots.py REPO_ROOT AMMO_RUNS_DIR`) from the archived logs of Table 1 (every map x variations 6-8, prompt v1.2, turn mode) and from the free script games of `per-game/` without the limit (variations 1-3). A shot is counted from each answer's outcome line ("fired", "fired N times"). The last column counts the games that fired at most 20, 30, 45 or 60 bullets: the games a bullet count would not have cut short.

The count is a little low: the outcome line leaves out shots fired in a turn in which the tank reappears after being destroyed. In the 1,260 script games with the limit it missed 0.44 bullets a game (at most 4), every miss in such a turn (checked against the engine's own bullet count).

| Player | Games | Bullets fired a game (median; 10th-90th) | Kills a game | Kills per bullet | Games firing <= 20 / 30 / 45 / 60 |
|---|---|---|---|---|---|
| turret (variations 1-3) | 105 | 91.1 (76; 34-166) | 10.24 | 0.112 | 0 / 10 / 18 / 39 |
| turret (Table 1) | 105 | 85.0 (72; 37-146) | 9.25 | 0.109 | 0 / 2 / 22 / 41 |
| hint-safe (Table 1) | 105 | 81.1 (73; 33-139) | 11.06 | 0.136 | 1 / 6 / 19 / 39 |
| hint-safe (variations 1-3) | 105 | 77.6 (72; 29-133) | 10.67 | 0.137 | 3 / 11 / 25 / 43 |
| Opus | 105 | 64.9 (62; 34-98) | 15.69 | 0.242 | 2 / 7 / 22 / 48 |
| Sol | 105 | 62.4 (64; 33-91) | 15.45 | 0.248 | 4 / 7 / 31 / 49 |
| Luna | 105 | 47.0 (43; 18-82) | 10.24 | 0.218 | 14 / 33 / 54 / 73 |
| Sonnet | 105 | 46.5 (41; 19-81) | 10.53 | 0.227 | 12 / 30 / 56 / 76 |
| GLM | 105 | 42.2 (38; 19-71) | 8.67 | 0.205 | 14 / 38 / 63 / 86 |
| Haiku | 105 | 33.4 (30; 15-56) | 10.43 | 0.312 | 27 / 54 / 79 / 97 |
| thrifty (variations 1-3) | 105 | 31.3 (30; 8-55) | 10.54 | 0.336 | 34 / 54 / 80 / 100 |
| Jev | 105 | 13.0 (12; 5-25) | 4.67 | 0.358 | 92 / 99 / 104 / 105 |
