# Does coordination pay above good independent play? The planner control at the script team's level (16 Nov 2026, free)

- **Plan:** fixed and pushed before any game (`research_notes/strong_control_plan_2026-11-16.md`, 1:16 am ET), after the
  author's "yes".
- **Why:** the second-round reviewers found that the planner's coordination gain (+12.4 points) mostly repaired the
  separate planner's weak base defence. Good independent teams (the script team, the Haiku pair) defend the base already.
  The question was whether coordination pays where they play.
- **Cost:** no model was called; nothing was spent.

## What was played

- **Calibration on practice games** (variation 1, never used in any result; separate team only, 35 games a setting).
  The target was the script team's test-game level, 56% wins and 16% base lost.

  | Setting | Wins | Base lost | Distance to the target |
  |---|---|---|---|
  | A: 5 imagined futures | 66% | 17% | 0.105 |
  | B: 3 futures, guard weight 40 | 34% | 29% | 0.343 |
  | C: 5 futures, guard weight 40 | 71% | 17% | 0.162 |

  By the fixed rule, setting A was chosen.
- **The run:** setting A, both teams (separate; joint over the 64 pairs of each tank's 8 best answers), on the test games:
  maps 1-35 x variations 6-8, 105 games a team. Two batches: variation 6 was read before variations 7-8 started.
- **Checks:** all 210 test games and all 105 calibration games, played again through the normal harness, gave the
  search's own result, and replay exactly. The joint pair differed in 33% of turns.

## Results (`outputs/strong_control.txt`)

105 paired games; 95% intervals, the maps resampled with their variations.

| | Separate | Joint | Joint minus separate |
|---|---|---|---|
| **Wins** | **69** | **69** | **+0.0 points (-10.5 to +10.5)**; detectable 15.5 |
| Net benefit (better / worse) | | | +0.16 (-0.04 to +0.35), 60 / 43 |
| Team kills | 17.10 | 17.21 | +0.10 (-0.82 to +1.10) |
| Seconds to clear* | 102.5 | 101.0 | -1.5 (-14.0 to +11.5) |
| Base lost | 26 | 20 | -5.7 points (-15.2 to +1.9) |
| Both tanks out | 10 | 16 | +5.7 points (-1.9 to +14.3) |
| Hits on the teammate a game | 3.54 | 2.84 | -0.70 (-1.45 to +0.10) |

\* The game's seconds if won, else 180.

- **Wins by pair:** both won 53, only the joint team 16, only the separate team 16, neither 20.
- **The six teams on the same 105 games** (descriptive):
  - stronger planner, separate 69, joint 69;
  - script team 59;
  - Haiku pair 59;
  - weaker planner, joint 57, separate 44.

## The predictions

- **Held:**
  - PS2: a gain between 0 and +10 points, interval including 0 (observed +0.0);
  - PS3: base losses differ by less than 8 points (5.7);
  - PS4: the net benefit's interval includes 0.
- **Narrowly wrong:** PS1. The separate team won 65.7%, just above the predicted 50-65%.

## What it means for the paper

The plan's second branch applies.
- **Where good independent teams play, coordination of this kind shows no detectable gain.** A gain above about 10
  points of wins is ruled out on 105 games.
- **The joint planner only moves how games are lost:** fewer base losses, more games with both tanks out. This is the
  trade the scripted "guard" rule showed.
- **Together with the weaker level,** choosing both tanks' answers together paid +12.4 points when independent play was
  weak (it repaired base defence) and nothing above good independent play.
- **In this game, good independent play, helped by the interface's warnings and hints, leaves little room for
  coordination.** That explains why the Haiku pair, the script team and the coordinating planner tie.
- **For anyone building team benchmarks:** before reading a team score as coordination, check how much the environment
  rewards coordination, with a positive control at the level where the agents play.

## Limits

- One planner type.
- The joint choice covers one answer at a time; a planner that coordinates over longer horizons might find room.
- The setting was chosen on practice games.
- One game a map and variation.

## Files

- **`outputs/`:**
  - `strong_control.txt`;
  - `games.jsonl` and `plans.jsonl`: 210 test games;
  - `runs.tar.xz`: the test games' records, 5.8 MB;
  - `calibration_games.jsonl` and `calibration_runs.tar.xz`: 105 practice games;
  - `cluster_logs/`.
- **`jobs/pc2.sbatch`.** The code is the positive control's (`results/2026-11-15-positive-control/tools`), with
  settings passed in.

## Correction (17 Nov 2026, after the second blind review of the PDF)

- "Good independent play leaves little room for coordination" is withdrawn as a statement about the game: it is shown
  only for a planner that coordinates one answer at a time. The joint gain at the weaker level minus at this level is
  +12.4 points (+0.0 to +23.8), p = 0.079, so "coordination pays less above good independent play" is not shown either
  (`results/2026-11-16-review2-checks`).
