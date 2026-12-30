# How many games it takes to tell two models apart (12 Nov 2026, 6:39 pm ET)

> **Correction, 7 Dec 2026:** Superseded by two later checks: two arenas on different maps agree on the full order of seven only 59.4% of the time at 34 duels a pair, counting ties as wrong turns this README's 43% at 10 duels into 39%, and on new maps drawn with replacement the close pairs need 50 to 300 games (Sol over Opus about 50, not 24); see paper/draft.md VI.41 and VI.60.

Free: a re-analysis of the 1,470 saved duels; no model, no replay; 40 seconds on the laptop. Plan and code fixed and
pushed first (`research_notes/how_many_games_plan_2026-11-12.md`, commit bdb0990). Item 3 of the fixed list agreed
with the author on 12 Nov. Full output: `outputs/subsample.txt`.

**What was done.** A smaller tournament is simulated by drawing n of the 35 maps at random (the same maps for every
pairing) and keeping the duels on those maps: 2n duels a pairing, 2,000 draws for each n.

| Maps | Duels a pairing | Sol ahead of Opus | Top two in the right order (by rating) | The whole order as on all duels | Every pairing's winner right | No cycle |
|---|---|---|---|---|---|---|
| 1 | 2 | 58% | 44% | 6% | 0% | 93% |
| 3 | 6 | 73% | 82% | 28% | 8% | 95% |
| 5 | 10 | 82% | 93% | 43% | 21% | 96% |
| 8 | 16 | 91% | 98% | 54% | 40% | 97% |
| 12 | 24 | 97% | 100% | 66% | 58% | 97% |
| 20 | 40 | 100% | 100% | 86% | 85% | 100% |

**How many maps each pairing needs** for the player that is ahead over all 70 duels to be ahead in at least 95% of
draws:
- 14 of the 21 pairings: 1 to 3 maps (2 to 6 duels). These are the lopsided ones.
- Sonnet over GLM: 5 maps. GLM over Jev and Opus over Luna: 8 maps.
- **Sol over Opus: 12 maps (24 duels).**
- **Luna over Haiku, and Luna over Sonnet: 20 maps (40 duels).**
- **Sonnet over Haiku: not reached before all 35 maps.** With 20 maps Sonnet is ahead in 86% of draws and behind in 9%.

**In words.** Strong and weak players are told apart in a handful of duels. The two strongest need about 24 duels.
The three in the middle need 40 or more, and Sonnet and Haiku are not told apart by 70. With 10 duels a pairing, the
whole order comes out as on the full data in 43% of draws.

My two expectations, written before the run, were met: Sol is ahead of Opus in 82% of draws at 5 maps (I expected
under 90%), and the three middle pairings need 20 maps or are not reached (I expected more than 12).

## How far to trust it

- This draws from the games we have, so it tells how stable our result is under fewer maps. It understates the
  variation a fresh set of maps would bring, more so as n nears 35, and n = 35 is the full data by construction.
- "The player ahead over all 70 duels" is taken as the truth. For Sonnet and Haiku (35 to 26) that itself is unsure.
- Only the values of n in the table were tried.
