# Can the team score see coordination? Two coordinated script teams, and the team statistics from saved games (plan, 15 Nov 2026, 5:34 PM ET, before any game or number)

## The author's decision

15 Nov, about 5:30 pm ET, "yes" to: "Take these three as the paper's main findings, and start the free fixes for the
team results: the statistics from saved games, plus 35 scripted games with a coordinating rule." The three main
findings are recorded in `research_notes/wmac_paper_plan_2026-11-14.md`. The reason for this work is the review's
shared weakness (`research_notes/wmac_review_2026-11-15/synthesis.md`): the team score has not been shown able to see
coordination.

## Part A: from saved games (no new games)

- **A1. The second teammate's gain against each reference, paired by map.** The Haiku pair's gain (team kills minus
  Haiku alone on the same map) minus the gain of each reference:
  - the careful script team, the heeding script team and the splitting script team (minus the careful script alone);
  - the game AI pair (minus the AI alone).

  95% intervals with the maps resampled (10,000 draws, seed 1). The upper end is the largest advantage over that
  reference the data do not rule out.
- **A2. The cap.** For each team: the share of games ending at 19 or 20 kills, and the share of won games that do.
- **A3. Outcomes without the cap**, for every team with logs:
  - teams: the Haiku pair, the Jev pair, the three script teams, the two arms of the talk test, and Part B's teams;
  - the game AI pair from its summaries, without the kill times;
  - measures:
    - wins;
    - eagle losses;
    - losses with both tanks out;
    - lives lost a game;
    - seconds to clear, counting a lost game as 180 s (the limit);
    - team kills by 30 s and by 45 s of game time (from the turn records).
- **A4. The smallest difference 35 maps can detect** (paired by map; 80% power, two-sided 5%): for team kills, wins,
  seconds to clear and kills by 45 s.
- **A5. The splitting team as the control that already exists.** Its play measure (the same target 7.8 points below
  chance) against its score (-0.69 kills against the heeding team), stated beside A1-A4. No new number.

## Part B: two script teams whose rule should pay (35 games each, maps 1-35, variation 6; no model)

Both start from the heeding script team (the careful hint follower, which holds fire when its teammate is named first
in the line). Settings as in `results/2026-11-14-team-fixes/tools/team_pairs.py`: team mode, turn mode, 30 frames an
answer, 180 s.
- **B1. Guard and hunt.**
  - P1 plays the hint follower's "guard" variant (`results/2026-11-04-baselines/tools/play_baselines.py`: careful,
    and it does not roam), with the heeding rule.
  - P2 is the heeding hunter.
  - The roles are fixed by seat. The heeding team lost its eagle in 9 of 35 games, so a guard has room to pay.
- **B2. Focus fire by convention.**
  - Both teammates go for the same enemy: the one with the earliest letter among the enemies on the field (letters
    follow the order of appearance).
  - When that enemy is offered to a tank (a clear shot in LINES OF FIRE or a firing spot), the tank's reader hides the
    shots and spots for every other enemy.
  - When it is not offered, the tank reads the text as the heeding script does.
- **Order:**
  - a free check on 2 maps each: the games replay exactly, the guard stays near the eagle, and the focus team picks the
    same target far more often than the heeding team;
  - then the 70 games on the Duke cluster.
  - Every game is replay-checked.
- **Measures:**
  - A3's outcomes, paired by map against the heeding team (the same base script);
  - the same-target share against chance (`results/2026-11-14-team-fixes/tools/team_more.py`);
  - the friendly-fire count.

## Predictions (mine, written before any game or number)

- PA1. The Haiku pair's gain minus the heeding team's gain: the interval includes 0, and its upper end is below +4
  kills.
- PA2. At least 45% of the Haiku-pair and heeding-team games end at 19 or 20 kills, and at least 90% of their won games
  do.
- PB1. Guard and hunt loses the eagle in at most 5 of 35 games (the heeding team: 9) and wins at least 18 (the heeding
  team: 18).
- PB2. The focus team picks the same target at least 20 points above chance, and its team kills are within 1.5 of the
  heeding team's.
- PB3. Judged on wins, seconds to clear and kills by 45 s, paired by map against the heeding team:
  - if either rule is clearly better on at least one (interval excluding 0), the score can see coordination of that
    kind in this game;
  - if neither is, the paper says the score did not see it, and rests the team claims on measures of play.

## What it changes in the paper

- **F9's wording:** "the gain equals a script team's" becomes "the data rule out an advantage over a script team larger
  than X kills", with A2's cap stated.
- **Whether the team score can see coordination at all (B),** and which team outcome the paper should report.

## Limits

- Scripts only; two rules of many.
- One variation and 35 maps.
- The roles in B1 are fixed by seat.

## Changes and outcomes after this point

- 15 Nov, 5:35-5:36 pm ET: the 2-map check passed (replay exact; the guard stays about 4 cells from the eagle; the focus
  team converges where the agreed enemy is offered). The 70 games ran 5:36-5:42 pm ET.
- The same-target measure was computed in `team_outcomes.py` with the talk test's helpers. Rerunning the earlier tool
  would overwrite its saved output. It reproduces the earlier published numbers for all five earlier teams.
- **5:45 PM ET: outcomes** (`results/2026-11-15-team-control/README.md`):
  - PA1 holds;
  - PA2 holds;
  - PB1 is half confirmed (eagle: yes; wins: no);
  - PB2 is wrong;
  - PB3 takes its second branch: the score did not see coordination of these kinds.

