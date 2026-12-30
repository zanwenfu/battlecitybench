# A stronger hint-following script, and where every model sits against a band of scripts (14 Nov 2026)

Free: scripts only, no model. The author's yes (14 Nov, about 5:45 pm ET) to fixing "the comparison script is too weak",
the main objection of the second blind review (`research_notes/blind_review_2026-11-14b_*.md`). The plan and the four
variants were pushed before any game (commit 785e567). The practice results, the locked choice and four guesses were
pushed before any Table 1 game (commit 9dad65c). Games ran on the Duke cluster in about 5 minutes (1,050 script games).

## In one paragraph

We gave the hint-following script a better last resort: when no hint applies, drive toward the nearest enemy and fire,
instead of standing and firing upward. On the practice games it gained 0.9 kills a game. On the real games it gained
only 0.3 (-0.9 to +1.4), so it is not clearly stronger. Across five hint-following scripts, the real games score from
10.0 to 11.3 kills, and the turret 9.3. Sonnet (10.5), Haiku (10.4) and Luna (10.2) sit inside that range: none is clearly above or below
the careful or hunting scripts. Sonnet and Haiku are clearly above only the weakest, the literal follower; no middle
model is clearly above the turret. Opus (15.7) and Sol (15.5) are 4 to
6 kills above every script, at the level of the search player that simulates the game without knowing the enemies'
plans (15.3). **So the middle models play at the level of simple scripts that follow the hints, whichever script is
used. The obvious way to strengthen the script does not open a gap.** The objection stands in one form: all these
scripts are within about 2 kills of a turret that never moves.

## The scripts (`tools/play_hunt.py`)

The careful hint follower is used unchanged wherever a hint applies: a way out of an incoming bullet, a RIGHT NOW
instruction, a clear shot, the quickest safe firing spot, the first leg of a power-up route. Only its last resort
changes. Four hunting variants drive toward the nearest enemy, reading only the turn text. They never drive past
DRIVING's danger point and never fire toward the eagle, and when a brick blocks the way they turn and fire to break it.
- **close, fire**: drive the larger of the row and column gaps first, firing.
- **line, fire**: drive the smaller gap first, to line up.
- **line, no fire**: as above, firing only to break brick.
- **line, fire, near 12**: as above, but only for an enemy within 12 cells.

## Stage 1: practice games (variations 1-3, which no model played)

| Script | Kills a game | Won | Lives lost a game |
|---|---|---|---|
| careful (check: equals the earlier run exactly) | 10.67 | 14 | 2.35 |
| **close, fire (chosen)** | **11.61** | 19 | 2.35 |
| line, no fire | 10.25 | 11 | 2.69 |
| line, fire | 9.87 | 8 | 2.73 |
| line, fire, near 12 | 9.58 | 8 | 2.70 |

Lining up first costs lives: the tank drives into the lane an enemy can shoot down.

## Stage 2: the Table 1 games, the band (`tools/band.py`, `outputs/table1-6-8/band.txt`)

Check: the careful script replayed through the new tool equals the paper's careful script on all 105 games.

| Player | Kills a game | Won | Lives lost a game |
|---|---|---|---|
| Opus | 15.69 | 51% | 2.04 |
| Sol | 15.45 | 47% | 2.09 |
| *Search player without the enemies' plans (earlier)* | *15.32* | *44%* | |
| **Script: careful, hunting (close, fire)** | **11.34** | 14% | 2.58 |
| Script: careful (the paper's) | 11.06 | 11% | 2.57 |
| Sonnet | 10.53 | 8% | 2.61 |
| Haiku | 10.43 | 10% | 2.62 |
| Script: line, fire, near 12 | 10.29 | 9% | 2.62 |
| Luna | 10.24 | 17% | 2.65 |
| Script: line, no fire | 10.17 | 11% | 2.67 |
| Script: line, fire | 9.98 | 9% | 2.61 |
| Script: literal hint follower (earlier) | 9.30 | 4% | 2.78 |
| Turret | 9.25 | 9% | 1.64 |
| GLM | 8.67 | 4% | 2.58 |

Model minus the chosen hunting script, per game (maps resampled, 10,000 draws):

| Model | Kills (95%) | Smallest margin passed | Lives lost (95%) |
|---|---|---|---|
| Opus | +4.34 (+3.07 to +5.57) | | -0.54 (-0.82 to -0.28) |
| Sol | +4.10 (+2.59 to +5.65) | | -0.50 (-0.75 to -0.24) |
| Sonnet | -0.81 (-2.04 to +0.40) | 1.84 | +0.03 (-0.19 to +0.26) |
| Haiku | -0.91 (-2.10 to +0.25) | 1.90 | +0.04 (-0.14 to +0.22) |
| Luna | -1.10 (-2.40 to +0.17) | 2.20 | +0.07 (-0.12 to +0.27) |
| GLM | -2.68 (-3.84 to -1.58) | 3.65 | +0.00 (-0.24 to +0.26) |

- **The hunting default helps little on the real games.** The chosen script minus the careful one: +0.29 kills a game
  (-0.86 to +1.37), against +0.94 on the practice games. Minus the turret: +2.10 (+0.27 to +3.93).
- **The middle three sit inside the band of scripts.** Against the four hunting variants their differences run from
  -1.10 to +0.55 kills a game, and every 95% interval includes zero. Against the careful script they were -0.52 to
  -0.82 (this morning).
- **The top two are far above every script:** +4.1 to +5.7 kills a game, every interval above zero.
- **GLM is below every script** and the turret, clearly below four of them.
- **Against the weakest references** (compared after the results were seen; not in the plan): Sonnet and Haiku are
  clearly above the literal hint follower (+1.24, +0.25 to +2.24; +1.13, +0.11 to +2.22), Luna is not (+0.94). **No
  middle model is clearly above the turret that never moves**: +1.29, +1.18 and +0.99 kills a game, every 95%
  interval including zero (they also lose a life about one more time a game than the turret does).

## The guesses

| Guess | Outcome |
|---|---|
| H1. The chosen script scores 11.5 to 12.8 kills a game | **Wrong**: 11.34. The practice gain (+0.94) mostly did not carry over |
| H2. Sonnet, Haiku and Luna each score below it, at least two with 95% intervals below zero | **Wrong in part**: all three are below it (-0.81, -0.91, -1.10), but no 95% interval excludes zero (Luna's 90% interval does) |
| H3. Opus and Sol clearly above it, by +2.5 to +4.5 | **Holds** (+4.34, +4.10) |
| H4. The chosen variant again scores the most of the four | **Holds** |

## What this changes in the paper

- Say: "The three middle models score at the level of simple scripts that follow the hints: inside the range of five
  such scripts (10.0 to 11.3 kills a game) and clearly above none of them. The top two score 4 to 6 kills above every
  script, at the level of a search player that simulates the game."
- Say plainly that the hints, followed mechanically, are worth about 2 kills a game over a turret. A stronger script
  would need more than the hints and a hunting rule, for example route planning on the map. That is a search player, not
  a hint follower, and the paper already has three of those.
- Not done: a route-planning script. It would sit between the hint followers and the search players.

## Files

`tools/play_hunt.py` (the scripts; usage in its header), `tools/band.py` (the comparison). `outputs/practice-1-3/` and
`outputs/table1-6-8/`: one JSON line per game for each script (`games_<script>.jsonl`), `band.txt`. `cluster_logs/`:
each job's log and the job script. The game logs stay on the cluster (scratch); every game can be replayed from its map,
variation and script.

(7 Dec 2026: the game logs are no longer on the cluster. They are in the Duke archive on Google Drive, which has a second copy in Amazon S3; the Duke work folder was deleted on 24 Nov, after the archive was made. Every game can still be replayed from its map, variation and script.)
