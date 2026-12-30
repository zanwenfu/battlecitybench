# A stronger hint-following script: the plan, fixed before the games (14 Nov 2026, about 6:05 pm ET)

Free: no model is called; scripts only. The author's yes (14 Nov, about 5:45 pm ET) to "fixing issues 1 and 4": issue 1
is that the comparison script is too weak; issue 4 is the summary's own mistakes (a correction note, no data). The
commit that adds this file holds the code (`results/2026-11-14-stronger-script/tools/`) and no result.

## Why

All four second-round blind readers (`research_notes/blind_review_2026-11-14b_*.md`) said the help-only script is a
weak floor. When no hint applies, about half of all answers, it stands, faces up and fires. It scores 11.06 kills a game,
only 1.8 above a turret that never moves (9.25). So "Sonnet, Haiku and Luna are within 2 kills of the script" says
less than it sounds. The decision-by-decision replay showed that the middle models gain on the script exactly in those
moments, by hunting instead of standing. The question here: do the middle models still only match a script that
follows the same hints and, when none applies, hunts?

## What had been seen before this file

- The careful script's scores: Table 1 games (maps 1-35 x variations 6-8) 11.06 kills, 12 wins, 2.57 lives lost;
  practice games (variations 1-3, which no model played) 10.67 kills, 14 wins, 2.35 lives lost
  (`results/2026-11-12-script-ladder`).
- Every model's Table 1 scores, and today's decision-by-decision replay
  (`results/2026-11-14-model-vs-script`): where the script has nothing to follow, the middle models' departures gain
  +0.4 to +1.3 kills a game.
- Earlier scripts: the literal and stay-at-home hint followers (9.30, 9.32); a script that moves after 4 answers in
  place (no better than the careful one in the normal game: -0.63); the careful script with the top two's habit of
  shooting ahead (11.23 to 11.35 on Table 1).
- One practice game of the new code, to check that it runs (map 1, variation 1, 'hunt:line,fire'): 19 kills, all
  lives lost; the hunting rule answered 42 of 153 turns. Nothing else.

## The scripts

`tools/play_hunt.py`. The careful script unchanged wherever a hint applies; only its last resort (stand, face up,
fire) is replaced. A hunting variant drives toward the nearest enemy on the field. It reads only the turn text a model
gets: enemy positions, DRIVING's free cells and danger points, and LINES OF FIRE.
- `hunt:line,fire`: line up first. Drive the smaller of the row and column gaps, then the other; fire while driving.
- `hunt:close,fire`: close in first. Drive the larger gap first, as the free-for-all's hunter does.
- `hunt:line,nofire`: as the first, but fire only to break brick.
- `hunt:line,fire,near=12`: as the first, but hunt only an enemy within 12 cells (rows + cols); otherwise stand and
  fire as before.

Each never drives past DRIVING's "DANGER after N cells" and never fires the way LINES OF FIRE marks as the eagle's. A
blocked way with brick right in front is broken by turning and firing.

## Stage 1: practice games, then the choice (before any Table 1 game of the new scripts)

- Played on the 105 practice games (maps 1-35 x variations 1-3), on the Duke cluster: `careful` and the four
  variants.
- **Check:** `careful` through this tool must give the script ladder's practice numbers (10.67 kills, 14 wins, 2.35
  lives lost). If not, stop and find out why.
- **The choice:** the variant with the most kills a game on the practice games. Variants within 0.2 kills of the best
  are compared on lives lost, fewer wins. All four are reported.
- The choice, the practice results and the guesses for stage 2 are committed and pushed before any Table 1 game of
  the new scripts is played.

## Stage 2: the Table 1 games

- The chosen variant, and the other three for the record, on maps 1-35 x variations 6-8, the games every model played.
- **Main comparison:** each model minus the chosen script, per game, maps resampled (10,000 draws, seed 1). Kills,
  lives lost, wins, with 95% and 90% intervals and the smallest equivalence margin, as in
  `results/2026-11-14-model-vs-script/tools/close.py`.
- **The band:** one table, every script against every model. The turret, the literal follower, the careful script and
  the four hunting variants.

## What the outcomes will mean

- The middle three are clearly below the hunting script (95% intervals below zero): "three of six models score below a
  simple script that follows the hints and hunts when none applies". The floor claim gets stronger.
- They are level with it: "no better than either script"; the claim holds with a stronger floor.
- They are clearly above it: their gain over the careful script is the hunting the script lacked, and the paper says
  "they add a hunting default and little else"; the top two's lead over the stronger script is reported in the same way.
- Whatever happens, the top two's lead over the stronger script is reported. All guesses are reported, met or not. A
  bug found in the code is fixed and both results are reported.

## Stage 1 results and the choice (14 Nov, about 6:15 pm ET; fixed before any Table 1 game of the new scripts)

Practice games (maps 1-35 x variations 1-3), 105 each, on the Duke cluster:

| Script | Kills a game | Won | Lost the eagle | All lives lost | Lives lost a game |
|---|---|---|---|---|---|
| careful (check) | 10.67 | 14 | 21 | 70 | 2.35 |
| hunt:close,fire | **11.61** | 19 | 21 | 65 | 2.35 |
| hunt:line,nofire | 10.25 | 11 | 14 | 80 | 2.69 |
| hunt:line,fire | 9.87 | 8 | 13 | 84 | 2.73 |
| hunt:line,fire,near=12 | 9.58 | 8 | 17 | 80 | 2.70 |

- **The check holds:** `careful` through the new tool gives the script ladder's practice numbers exactly (10.67, 14
  wins, 2.35 lives lost).
- **The choice: `hunt:close,fire`** (+0.94 kills a game over careful on practice games, no more lives lost). Lining up
  first costs lives (2.7 a game) and kills.
- No other variant was tried. The comparison tool for stage 2, `tools/band.py`, is in this commit.

**Guesses for the Table 1 games (written before they are played):**
- **H1.** The chosen script scores between 11.5 and 12.8 kills a game (careful: 11.06).
- **H2.** Sonnet, Haiku and Luna each score below it; for at least two of the three the 95% interval lies below zero.
- **H3.** Opus and Sol stay clearly above it (95% intervals above zero), by +2.5 to +4.5 kills a game.
- **H4.** On the Table 1 games the chosen variant again scores the most of the four.
