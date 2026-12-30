# The answer judge: does it sort the players?

**Exploratory, and it doesn't work as a measure.** 324 logged games on the 12 core maps, 36 a player, 0 games that left the logged path. At each logged answer, the judge picks a favourite on one set of random futures and scores that favourite against the given answer on a second set, so its choice can't flatter itself. A *big mistake* costs at least 300 points, where a kill is worth 1000. Values clipped to -1000 to +1000, since a single answer can swing 20000 at a game's end.

| Player | Answers | Kills / game | Wins | Mean cost, clipped (95% by map) | Big mistakes, % of answers (95% by map) |
|---|---|---|---|---|---|
| Claude Opus 5.5 | 4694 | 17.2 | 23 | 279 (258-297) | 40.9 (38.8-42.7) |
| gpt-6.1-sol | 4400 | 16.9 | 18 | 292 (268-314) | 42.4 (40.2-44.7) |
| Hint follower, careful (baseline) | 4356 | 13.1 | 4 | 313 (274-354) | 44.9 (40.0-49.6) |
| Turret (baseline) | 4900 | 11.3 | 5 | 316 (264-372) | 43.6 (37.7-49.6) |
| TypeSafe Jev 1.14 | 3076 | 5.9 | 1 | 318 (276-369) | 45.5 (40.5-51.2) |
| gpt-6-luna | 3838 | 11.9 | 7 | 318 (282-352) | 45.2 (41.0-49.5) |
| Claude Haiku 5.5 | 4251 | 12.1 | 6 | 325 (296-353) | 46.8 (41.9-51.6) |
| Claude Sonnet 5.5 | 3833 | 12.2 | 5 | 329 (294-364) | 47.0 (42.4-51.3) |
| GLM 5 (open weights) | 3477 | 9.9 | 1 | 365 (343-381) | 50.6 (48.0-53.3) |

Rank correlation across the 9 players, kills against big mistakes: -0.60. Within a player, game by game, kills against the rate of big mistakes: -0.00.

So the top two make somewhat fewer big mistakes and GLM 5 somewhat more, but the rest overlap, the turret looks no worse than the careful script, 40-50% of everyone's answers count as big mistakes, and within a player the rate says nothing about how a game went. The likely reason: most of the score the judge sees is the noise of the random futures. It isn't quoted as a finding.
