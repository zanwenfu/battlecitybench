# A team built to coordinate: one search planning both tanks against two searches planning apart (plan, 15 Nov 2026, 6:40 PM ET, before any game)

## Why

- **The question:** all three blind reviewers named the same main weakness (`research_notes/blind_review_2026-11-15/`). No
  team whose coordination is known to help has been played. So "the team outcome cannot see coordination" cannot be told
  from "coordination does not pay in this game".
- **There is room:** half the games are lost at this level, and won games run 10-25 s above the earliest possible clear
  (`results/2026-11-15-review-checks`).
- **The author's "yes":** 15 Nov evening, to building this team: free, no model.

## The two teams (no model; each answer is chosen by trying answers on copies of the game)

**Shared by both teams:**
- **The player:** the search "without enemy plans" of `results/2026-11-06-search-players` (its copies forget each
  enemy's current route). It is set at Haiku's level: 3 imagined futures, 6 answers ahead. Alone, on the same 105 games,
  it has 11.1 kills and 19 wins; Haiku has 10.4 kills and the careful script 11.1.
- **The same 50 answers.**
- **The same futures:** one random stream per future, the same for every answer tried.
- **The same team value:** the solo search's weights, summed over the two tanks:
  - +1,000 an enemy destroyed;
  - -400 a life lost;
  - +-20,000 for a win or a loss;
  - +60 a tank level;
  - -6 a cell from each tank to its nearest enemy;
  - a penalty for enemies near the base.
- **The same way of playing on after the first answer:** both tanks hunt. Each takes a shot at any enemy in line, else
  drives at the nearest, firing. A tank out of lives presses fire, which in this game takes a life from a teammate who
  has one.

**What differs:**
- **Separate team (two searches, each planning its own tank).** Each tank tries its 50 answers, assuming its teammate
  hunts, and plays its best one.
- **Joint team (one search planning both tanks).**
  - The same first step gives each tank's 8 best answers.
  - All 64 pairs are then tried together, on the same futures, and the best pair is played.
  - The separate team's pair is always among the 64, so in the planner's own futures the joint pair is never worse.

## Games

- Maps 1-35 x variations 6-8: the solo search's test games.
- Two tanks, turn mode, 30 frames an answer, 180 s.
- 105 games a team, on the Duke cluster.
- Each game's answers are played again through the normal harness, as every other game, and give an ordinary game record.

## Checks before the full run

**The 2-map check** (maps 3 and 7, variation 6, both teams):
- the harness's game gives exactly the search's own result (outcome, kills, lives lost, turns);
- every game replays exactly;
- the joint team's pair differs from the separate rule's pair in some turns;
- seconds of computing a turn, to size the run.

Then the 210 games, every one checked the same way.

## Measures

Paired by map and variation (105 pairs). Maps resampled with their variations, 10,000 draws, seed 1.
- **Primary:**
  - wins;
  - the win ratio (a win beats a loss; two wins, the faster; two losses, more kills, then the later end).
- **Secondary:**
  - team kills;
  - seconds to clear;
  - base lost;
  - both tanks out;
  - lives lost;
  - same target above chance;
  - hits on the teammate;
  - the share of turns where the joint pair differs from the separate rule's pair.
- **The smallest difference 105 pairs can detect.**

## Predictions (mine, before any game)

- PP1. The joint pair differs from the separate rule's pair in at least 20% of turns.
- PP2. The joint team wins at least 8 points more often than the separate team (about even odds, in my view).
- PP3. The win ratio favours the joint team, with an interval excluding 0 (under even odds).
- PP4. The joint team hits its teammate at least 30% less often.
- PP5. Team kills differ by less than 1.5.
- PP6. The separate team plays about like the script teams: 15-18 team kills, 40-60% wins.

## What it changes in the paper (decided now)

- **If the joint team is clearly better on wins or the win ratio:**
  - coordination can pay in this game, and the outcome sees it, by the measured amount;
  - a second Haiku shows no such gain over a script that cannot coordinate (the bound, +3.4 kills).
- **If not:**
  - even a planner that picks both tanks' answers together, with the game as its simulator, gains no detectable
    advantage (at most the interval's upper end);
  - this kind of coordination pays little in this game, so team outcomes mostly measure individual skill, and measures
    of play are needed.

## Limits

- The joint choice covers one answer at a time; its futures assume both tanks hunt.
- One level of play.
- One game a map and variation.
- The joint team computes more (64 pair tries a turn), which is what choosing together costs.

## Changes and outcomes after this point

- **6:42-6:44 pm ET: built.**
  - The two-tank search and the game server were built here from the same source. The server is byte-identical to the
    existing build.
  - Both were copied to a new cluster workspace, and the copies' checksums match.
  - A local trial of 40 turns on map 3: the joint pair differed from the separate rule's pair in 18 turns.
- **6:44-6:48 pm ET: the 2-map check passed** (maps 3 and 7, variation 6, both teams).
  - In all 4 games the normal harness reproduced the search's own result exactly (outcome, kills, lives, turns), and
    every game replays exactly.
  - The joint pair differed in 44% and 31% of turns.
  - Computing: 0.9-1.4 s a turn, 1.5-3 minutes a game.
  - Outcomes, which are not evidence at n = 2:
    - separate won both;
    - joint won map 3 and lost its base on map 7 at 21 s, both tanks hunting near the top of the map.
  - Read and judged not a bug: the separate pair is always tried first and kept on ties.
- **6:50 pm ET: batch 1 started.** Variation 6, all 35 maps, both teams, 70 games. Variations 7-8 follow only after
  batch 1's games are read.
- **6:59 pm ET: batch 1 read** (variation 6, 70 games).
  - Every game was reproduced exactly by the harness and replays exactly.
  - Wins 17 against 17. The win ratio favours the joint team: better on 23 maps, worse on 11. When both won, the joint
    team cleared faster on 8 maps against 4; when both lost, it had more kills on 11 against 3.
  - Base lost 8 against 12; both tanks out 10 against 6.
  - This is batch 1 only. The plan's answer is on all 105 pairs.
- **A planned secondary measure does not apply to these teams.** "Same target above chance" infers each tank's target
  from its text's offers. The search reads the game, not the text, so its answers matched those offers in only 6-7
  turns a team. It is reported as not applicable; the analysis tool shows it only above 100 such turns.
- **7:01 pm ET: batch 2 started** (variations 7-8, 140 games). Nothing was changed in the players or the plan.
- **7:10 pm ET: batch 2 done.** All 210 games were reproduced exactly by the harness and replay exactly.
- **7:14 PM ET: outcomes** (`results/2026-11-15-positive-control/README.md`).
  - **Results:**
    - wins 57 against 44, +12.4 points (+3.8 to +21.0);
    - win ratio +0.30 (+0.11 to +0.49);
    - team kills +1.18;
    - seconds to clear -14.6;
    - base lost 20 against 32.
  - **Predictions:**
    - PP1, PP2, PP3 and PP5 held;
    - PP4 was wrong (hits on the teammate 8% lower, not 30%);
    - PP6 half held.
  - **The plan's first branch applies:** coordination can pay in this game, and the outcomes see it.
  - **Also learned:** on 35 games it shows only about one time in five. On variation 6 alone wins were level.

