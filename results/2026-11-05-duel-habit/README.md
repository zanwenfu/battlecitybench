# Does firing while driving win the duel by itself? (2026-11-05)

The author's yes, 2026-11-05: free items 1-5. The blind review asked for this test (`research_notes/blind_review_2026-11-05.md`, free item 7), because the duel diagnosis (`results/2026-11-04-duel-diagnosis`) could only say the habit looks important: Opus stands and fires at the eagle 85% of the time where Sol drives while firing 53%, and the driving side won 30 to 6 among 73 selected games. No model was called and no credit was spent; it ran on the Duke cluster.

**Short answer: the habit is real but small.** It is worth about 5 frames (0.08 s). That decides the game when two players are otherwise perfectly level, and shifts it only slightly when they aren't.

## What was done

Two scripts, the same in everything but one habit, on all 35 maps, variations 6-8, both sides, mirrored rules, the duel prompt. *Stand* follows the hints: when its line of fire reaches the enemy eagle, it stands (or turns) and fires, as the hint words it. *Drive* does the same, but drives on along that line while firing. Each test also plays each script against itself as a control. Tools in `tools/`, job in `jobs/`.

## Results

| Test | Games | Drive wins | Stand wins | Same frame | Time limit | Drive minus stand, per game (95% by map) | p |
|---|---|---|---|---|---|---|---|
| Exact copies, perfectly in step | 210 | 120 | 0 | 12 | 78 | +0.571 (+0.400 to +0.743) | under 0.0001 |
| 30% of answers random, same draws for both, still in step | 210 | 118 | 4 | 62 | 26 | +0.543 (+0.400 to +0.676) | under 0.0001 |
| 10% random, each side its own draws, out of step | 210 | 119 | 91 | 0 | 0 | +0.133 (+0.019 to +0.257) | 0.058 |
| 30% random, each side its own draws, out of step | 210 | 111 | 98 | 1 | 0 | +0.062 (+0.005 to +0.124) | 0.094 |

- **In step, the habit always wins:** 120 to 0. The median edge is 5 frames. A tank that keeps driving while it waits for its gun is a little closer when the shot goes, so the shot lands a little sooner: in all 120 wins the gun wasn't ready when that last answer began (a bullet still in flight in 108, reloading in 12).
- **Out of step, it's a small edge:** 57% and 53% of decided games, and neither is firm on its own (p 0.058 and 0.094).
- **What this does to the 30-6:** that count comes from games still level up to the moment the habit showed, so it is what a tie-breaker would produce. It doesn't show the habit is worth 83% in general.
- **What this means for Sol over Opus:** Sol takes 69% of the points between them, and the diagnosis found their positions stop mirroring each other at a median of turn 6, with games running a median of about 13 more answers. A 53-57% edge out of step isn't enough to explain 69% alone, so the habit is probably part of it, not all of it. How much can't be said from scripts.

## Checks

- Every one of the 2,100 games replays with 0 problems.
- A script against itself in step: 0 wins for either side in all 420 games, so the rules favour neither side.
- A script against itself out of step: the sides split evenly (48-48, 46-51, 52-53, 50-55).
- Mirror check: the same two random streams the other way round gave the exact mirror-image result in all 420 pairs.
- The first small trial caught a bug in my script (it never actually drove on, because a pattern didn't match the duel's text). It was fixed before the full run, and the fixed version now raises an error rather than falling back quietly. Its streams were also made to differ by map after the trial showed one seed's stream winning on every map.

## What this doesn't show

- Scripts aren't models. *Drive* drives one cell at a time along the line; Sol's drives differ, and Sol may gain in other ways.
- It tests the habit against one opponent, the hint-following script.
- It says nothing about what a line in the hint would do to Opus, which would need a paid run. This result gives no reason to spend on that.
- The 78 time-limit games of the exact copies are 13 maps where the script's longer route gets stuck (every answer in them is "Follow the route"), so they carry no information about the habit.
