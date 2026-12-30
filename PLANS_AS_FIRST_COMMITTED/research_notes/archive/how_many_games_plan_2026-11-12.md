# How many games does it take to tell two models apart? The plan, fixed before the run (12 Nov 2026, about 6:45 pm ET)

Free: a re-analysis of the 1,470 saved duels; no model, no replay. Item 3 of the fixed list agreed with the author on
12 Nov (the author's yes). The commit that adds this file holds the code
(`results/2026-11-12-how-many-games/tools/subsample.py`) and no result.

## Why

The duels were played on all 35 maps, each pairing twice a map with the sides swapped: 70 duels a pairing. A fresh
reader of the workshop draft pointed out that the draft asks "how many games does it take to tell?" and never
answers. A benchmark user will also ask whether fewer maps would do.

## What is done

A tournament on n maps is simulated by drawing n of the 35 maps at random without replacement (the same maps for
every pairing, as a smaller benchmark would be) and keeping all duels on those maps: 2n duels a pairing. n = 1, 2,
3, 5, 8, 12, 20, 35; 2,000 draws for each n (seed 1). Data: the 700 duels of
`results/2026-11-04-duel-diagnosis/per_game.csv` and the 770 of `results/2026-11-12-duels-unseen`.

Reported for each n:
- **Each pairing:** how often the player that is ahead over all 70 duels is ahead in the draw (more duels won), how
  often the two are level, how often the other is ahead. Shown for Sol and Opus, the three pairings among Luna,
  Sonnet and Haiku, and the worst and the median of the other 17.
- **No cycle:** how often no three players beat each other in a circle (each ahead of the next).
- **The order:** how often the order by Bradley-Terry rating equals the order on all 1,470 duels; how often the top
  two are Sol then Opus; how often the bottom two are GLM then Jev.
- **For each pairing, the smallest n** at which the full-data winner is ahead in at least 95% of draws.

## Stated now

- This is a subsampling of the games we have, so it says how stable our result is under fewer maps. Near n = 35 it
  understates the variation a fresh set of maps would bring, and n = 35 is the full data by construction.
- My expectation, not a test: Sol is ahead of Opus in fewer than 90% of draws at 5 maps (10 duels), and the three
  middle pairings need more than 12 maps or never reach 95%.
- Whatever comes out is reported.
