# Does firing while driving win the duel by itself?

2100 games, no model. Replay problems: 0.

| Test | Games | Drive wins | Stand wins | Same frame | Time limit | Drive's wins minus stand's, per game (95% by map) | Sign-flip p | Maps for drive / stand / level | Median length |
|---|---|---|---|---|---|---|---|---|---|
| Exact copies, in lock step | 210 | 120 | 0 | 12 | 78 | +0.571 (+0.400 to +0.743) | 0.0000 | 20 / 0 / 15 | 6.9 s |
| 30% of answers random, the same draws for both, still in step | 210 | 118 | 4 | 62 | 26 | +0.543 (+0.400 to +0.676) | 0.0000 | 25 / 1 / 9 | 10.7 s |
| 10% of answers random, each side its own draws, out of step | 210 | 119 | 91 | 0 | 0 | +0.133 (+0.019 to +0.257) | 0.0576 | 10 / 3 / 22 | 6.8 s |
| 30% of answers random, each side its own draws, out of step | 210 | 111 | 98 | 1 | 0 | +0.062 (+0.005 to +0.124) | 0.0938 | 6 / 1 / 28 | 8.1 s |

## Checks and details

- Exact copies, in lock step: the driving answer differed from standing in 126 of 210 games; of the games it decided, median length 5.5 s.
- Control, Exact copies, stand against itself: 105 games; first side wins 0, second side wins 0, no winner 105.
- Control, Exact copies, drive against itself: 105 games; first side wins 0, second side wins 0, no winner 105.
- 30% of answers random, the same draws for both, still in step: the driving answer differed from standing in 140 of 210 games; of the games it decided, median length 9.2 s.
- Control, 30% of answers random, stand against itself: 105 games; first side wins 0, second side wins 0, no winner 105.
- Control, 30% of answers random, drive against itself: 105 games; first side wins 0, second side wins 0, no winner 105.
- 10% of answers random, each side its own draws, out of step: the driving answer differed from standing in 129 of 210 games; of the games it decided, median length 6.8 s.
- Control, 10% of answers random, stand against itself: 105 games; first side wins 48, second side wins 48, no winner 9; mirror-image games that disagree: 0 of 105.
- Control, 10% of answers random, drive against itself: 105 games; first side wins 46, second side wins 51, no winner 8; mirror-image games that disagree: 0 of 105.
- 30% of answers random, each side its own draws, out of step: the driving answer differed from standing in 110 of 210 games; of the games it decided, median length 8.1 s.
- Control, 30% of answers random, stand against itself: 105 games; first side wins 52, second side wins 53, no winner 0; mirror-image games that disagree: 0 of 105.
- Control, 30% of answers random, drive against itself: 105 games; first side wins 50, second side wins 55, no winner 0; mirror-image games that disagree: 0 of 105.
- How far ahead the winner was in the exact copies: drive's win came a median 5 frames before the same map's stand-against-stand game ended (range 4 to 83; 60 frames are 1 s).
