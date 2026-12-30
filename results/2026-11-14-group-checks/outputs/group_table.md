# Every group measure in one table (14 Nov 2026)

Models are LLM players (Jev is a commercial decision model). References cannot coordinate: scripts that read the same
text, or the game's own AI. Intervals are 95% over maps (or games) resampled. Sources: results/2026-11-12-group-games,
2026-11-13-ffa-targets, 2026-11-14-group-additions, 2026-11-14-team-fixes, 2026-11-14-group-checks.

| Question | Measure | Models | Reference that cannot coordinate | Reading |
|---|---|---|---|---|
| Does a second tank add kills? | Team kills minus one player alone (35 team games) | Haiku +5.83 (+3.77 to +7.94); Jev +3.40 | Script teams +4.63 to +5.31; game AI x2 +3.74 (capped near 20) | Yes, as much as for scripts |
| ... per tank? | Kills per tank minus alone | Haiku -2.26; Jev -1.00 | Scripts -3.1 to -3.4; game AI -5.69 | Each tank kills less |
| More than independent hunters? | Team kills minus 20(1-(1-a/20)^2) | Haiku +2.15 (+0.07 to +4.32); Jev +0.54 | Scripts +1.52 to +2.21 | The excess is the game's, not teamwork |
| Do teammates split targets? | Same target, minus chance | Haiku +6.5 (+2.8 to +10.3); Jev +15.5 | Scripts +1.5, +2.5; a splitting script team -7.8 | No: they converge a little |
| Would splitting pay? | Splitting script team minus same team without the rule | | -0.69 (-2.06 to +0.63) kills | No, not in this game |
| Is converging wasted? | Enemy destroyed within 1 s, both go for it minus one | Haiku +15.4 (+4.9 to +27.7); Jev +12.9 | Scripts +10.0, +8.7 | No: two on one kills faster |
| Double shots at one enemy | Turns both fire in place at it, a game | Haiku 0.20; Jev 0.00 | Scripts about 1.0 | Models rarely double up |
| Friendly fire | Freezes of the teammate a game | Haiku 1.29; Jev 0.40 | Careful scripts 6.03; scripts that heed the warning 1.14 | Low because the warning is heeded |
| ... does the warning work? | Firing in place with the teammate named first in the line | Haiku 0 of 376; Jev 0.5%; GLM, Luna 5-9% (few answers) | Careful scripts 39% | Models heed it |
| ... the rest | Friendly hits the text could not warn about | 75-79% | Heeding scripts: all | What remains is unforeseeable |
| One against two | Lone player's lives lost a minute, facing two over facing one | 2.2 (0.9 to 9.8); 2.0 (0.9 to 4.8) | Scripted pairs 0.4 to 1.3 | About additive; wide |
| Whom do they shoot (free-for-all)? | Nearest offered target chosen | 87% (chance 45%); nearest = first listed in 97% | | Nearest or first listed; never the leader |
| Ranking: free-for-all or one-on-one? | Pairs ordered the same in two halves | Free-for-all 60% at 849 answers | Balanced one-on-one 72% at 849 answers | About level per answer and per dollar; both about 80% from 3,400 answers |
| Price | Logged price a game | Free-for-all $1.75; one-on-one $0.23; classic Opus $2.08, Sol $1.26, Haiku $0.06 | Scripts free | |
