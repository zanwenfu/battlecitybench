# Can the team score see coordination? (15 Nov 2026, free)

> **Correction, 7 Dec 2026:** The conclusion "in this game, the team score does not reward simple coordination" was withdrawn on 15 Nov: 35 games are too few to see a gain the size of the coordinating planner's (+12.4 points of wins), so these results are inconclusive, not evidence that coordination is absent; "a second Haiku adds what a second script that cannot coordinate adds" was also withdrawn (16 Nov), since the heeding scripts follow a teammate warning; the measured numbers here stand; see paper/draft.md VI.45 and VI.48.

- **Plan:** fixed and pushed before any game or number (`research_notes/team_control_plan_2026-11-15.md`, 5:34 pm ET).
  The author's "yes" (about 5:30 pm ET) follows the review of the workshop paper's findings, whose shared weakness was
  that the team score had not been shown able to see coordination.
- **What ran:**
  - two new script teams, 35 games each, on the Duke cluster (no model, 6 minutes, after a 2-map check);
  - the statistics from saved games on the laptop (10 s).
- **Checks:**
  - all 70 new games replay exactly;
  - the kills counted from the turn outcomes match every game's summary;
  - the same-target measure reproduces the earlier tool's published numbers for all five earlier teams.

## The two new teams (`tools/team_control_pairs.py`)

Both start from the heeding script team (the careful hint follower that holds fire when its teammate is named first in
the line).
- **Guard and hunt:** P1 never leaves for a firing spot or a power-up, so it stays by the eagle (about 4 cells away, its
  starting square). P2 hunts.
- **Focus fire by convention:** both go for the same enemy, the one with the earliest letter on the field, whenever that
  enemy is offered to them.

## Each team's outcomes (35 games each; `outputs/team_outcomes.txt`)

| Team | Kills | Won | Eagle lost | Both out | Seconds to clear* | Kills by 45 s | At 19-20 kills | Same target above chance |
|---|---|---|---|---|---|---|---|---|
| Haiku x2 | 16.17 | 19 | 3 | 13 | 118.8 | 11.66 | 57% | +6.5 (+2.8 to +10.3) |
| heeding scripts | 16.80 | 18 | 9 | 8 | 120.9 | 11.94 | 51% | +2.5 (-1.7 to +7.1) |
| splitting scripts | 16.11 | 15 | 7 | 13 | 132.3 | 11.74 | 49% | -7.8 (-12.2 to -2.4) |
| **guard and hunt** | 16.60 | 15 | **4** | **16** | 131.4 | 11.80 | 49% | +3.9 (-0.9 to +8.7) |
| **focus fire** | **14.97** | 15 | 8 | 12 | 132.3 | 11.49 | 46% | **+9.1 (+5.2 to +13.2)** |

\* The game's seconds if won, else 180 (the limit); lower is better.

Also in the file: the Jev pair, the game AI pair, the careful script team and both talk-test arms.
- 162 of the 165 won games across all teams end at 19 or 20 kills. The other three end at 18.
- **Friendly fire** (`outputs/ff_trace_*.jsonl`): guard and hunt 1.57 freezes a game, focus 1.51, against 1.14 for the
  heeding team. None were warned.

## What the coordination rules change (paired by map against the heeding team; 95%)

- **Guard and hunt** changes how the team loses, not how often:
  - the eagle is lost in 4 games, against 9 (-0.14 as a share, -0.31 to +0.03);
  - both tanks are out in 16, against 8;
  - wins are -0.09 (-0.29 to +0.11).
- **Focus fire** makes the teammates go for the same enemy more often (+9.1 points above chance), and costs kills:
  -1.83 a game (-3.43 to -0.31).
- **Splitting** (14 Nov) puts the teammates on different enemies (-7.8 points below chance), at no clear cost (-0.69).
- **None of the three raises wins, speed of clearing or kills by 45 s.** The play measures show each rule's
  effect; the score does not, or shows only a cost.

## The second teammate's gain, with intervals

The Haiku pair's gain minus each reference's, paired by map:
- **Against the heeding script team: +0.51 kills a game (-2.34 to +3.40).** The data rule out an advantage over a team
  that cannot coordinate larger than about 3.4 kills a game, and no less.
- Against the careful scripts: +0.60 (-2.23 to +3.46).
- Against the splitting scripts: +1.20 (-1.49 to +3.91).
- Against the game AI pair: +2.09 (-0.51 to +4.54).

## How much 35 maps can see

The smallest differences 35 maps can detect (paired by map; 80% power, two-sided 5%):
- **Comparing team gains:** about 4 kills a game.
- **Comparing two teams directly:**
  - team kills: 2 to 2.4;
  - wins: 27 to 29 points;
  - seconds to clear: 29 to 35;
  - kills by 45 s: 1.2 to 1.6.
- More than half of the team games end at 19 or 20 kills, against the 20-enemy cap. So team kills mostly record whether
  the stage was cleared.

## The predictions

- PA1 holds. The Haiku pair's gain minus the heeding team's has an interval including 0, and its upper end is +3.40,
  below +4.
- PA2 holds. 57% and 51% of the games end at 19-20 kills; 100% and 94% of the won games do.
- PB1 is half confirmed. Guard and hunt lost the eagle in 4 games (at most 5 predicted), but won 15, not at least 18.
- PB2 is wrong. Focus fire is +9.1 points above chance, not at least +20, and costs 1.83 kills, more than the 1.5
  allowed.
- PB3 holds as its second branch. Neither rule is clearly better on wins, seconds to clear or kills by 45 s. The paper
  therefore says the team score did not see coordination here, and rests the team claims on measures of play.

## What it means for the paper

- **The team result, stated with its limits:**
  - a second Haiku adds what a second script that cannot coordinate adds;
  - the data rule out an advantage above about 3.4 kills a game, and 35 maps cannot see less than about 4.
- **Three coordination rules each change how a team plays in measurable ways:**
  - splitting puts the teammates on different targets;
  - focus fire puts them on the same target;
  - a guard protects the eagle.
- **None of them raises the score.** Two cost something: focus fire loses kills, and the guard team runs out of lives
  more often.
- **In this game, the team score does not reward simple coordination, and measures of play are needed to see it.**
  This matches the talk test, where talking changed play and not the score.
- **Limits:**
  - scripts only, and three rules among many;
  - one variation and 35 maps;
  - a rule that pays may exist; we did not find one.

## Files

- **`tools/`:**
  - `team_control_pairs.py` (the two teams);
  - `check_pairs.py` (the 2-map check and the 70-game check);
  - `team_outcomes.py` (every measure above).
- **`outputs/`:**
  - `team_outcomes.txt`;
  - `team_pairs_guard.jsonl` and `team_pairs_focus.jsonl`;
  - `check_guard.jsonl`, `check_focus.jsonl` and `check_all.txt` (replay and positions);
  - `ff_trace_guard.jsonl` and `ff_trace_focus.jsonl`;
  - `team_runs_ctl.tar.xz`: the 70 game records with turn texts, 1.98 MB, sha256 2efb49e59f31b0f6...;
  - `cluster_logs/`.
- **`jobs/teamctl.sbatch`.**
