# Plan: the search teams with the heeding scripts' hold-fire rule (17 Nov 2026, about 8:55 PM ET; free, no model)

**Why:** the third blind review (`research_notes/blind_review_2026-11-17-paper3/review_senior.md`, M1) says the teams result
leaves three explanations apart: wins too blunt at 105 games, a game with little room for coordination, or a weak
coordinator. The joint search team hits its own teammate 2.90 times a game (the separate team 3.16, the heeding scripts
0.85), so part of what it could gain is lost to friendly fire, and the heeding scripts' 14-point lead over the separate
search team may be the hold-fire rule. **The author's yes:** 17 Nov, about 8:45 PM ET ("yes to all", to step 3 of the plan
in that report: "Rerun both search teams with a hold-fire rule on the cluster: no model calls").

## Design

- **Player:** `results/2026-11-17-holdfire-control/tools/team_search_hold.ts`, a copy of the positive control's
  `team_search.ts` with one setting, `hold`. With hold=0 it plays the original's answers exactly (checked on map 1,
  seed 6, 6 turns, both arms). With hold=1, every answer of both tanks, in the real game and in every simulated future,
  keeps the heeding scripts' rule: no shot when the first thing the bullet would hit is the teammate, in any way it
  could leave (the way the tank faces, turns to or drives), read from the same lane view as the text's LINES OF FIRE.
  The answers recorded are the ones played. Checked on map 11, seed 6: both held shots fall on turns where the text
  names YOUR TEAMMATE first in the facing direction; the normal harness replays the game exactly.
- **Arms (105 games each: maps 1-35 x variations 6-8, the paper's team games):**
  - `separate-hold`: separate search team, k=3 futures, h=6, hold=1;
  - `joint-hold`: joint search team, k=3, h=6, m=8, hold=1;
  - `stronger-separate-hold`: separate, k=5, hold=1 (about the joint team's computation, as in the paper's
    equal-computation comparison).
- **Run:** Duke cluster, a fresh workspace from this commit, the same job shape as the positive control (search, then
  every game played again through the normal harness and checked: as predicted and replay exact). A 2-game sample
  first (one map, separate and joint, full games), read in full; then the batches.
- **Comparisons (paired by map and variation; 95% intervals, maps resampled with their variations, 10,000 draws; exact
  sign-flip p by map for wins):**
  - **PH1 (planned):** joint-hold minus separate-hold, wins. Two-sided.
  - **PH2 (planned):** separate-hold minus the original separate team, wins (what the rule is worth in wins).
  - **PH3 (mechanism check):** hits on the teammate a game, each hold team against its original.
  - Exploratory: stronger-separate-hold minus joint-hold (equal computation); separate-hold minus the heeding scripts;
    base lost and both tanks out for each arm.

## Predictions (fixed before any game)

- **PH1:** the joint team still wins more than the separate team with both holding fire; point estimate between 0 and
  +15 points (guess +8). Its gain came mostly from losing its base less (32 against 20 games), and the two teams hit
  their teammates about equally (3.16 and 2.90), so the rule should help both about equally.
- **PH2:** holding fire raises the separate team's wins; point estimate above 0 (guess +3 to +10), interval may include 0.
- **PH3:** both hold teams hit their teammate less than once a game (the heeding scripts: 0.85; the rule cannot stop
  hits from a teammate driving into the line after the shot).
- Exploratory guesses: stronger-separate-hold within 10 points of joint-hold; separate-hold still below the heeding
  scripts (59 wins).

## What it changes in the paper

- **PH1 holds with a clear gain:** the planner's gain is not an artefact of friendly fire; the paper's equal-computation
  comparison is then rechecked with the rule (stronger-separate-hold against joint-hold).
- **PH1 near 0:** with friendly fire handled, joint planning adds little even at the base level: more support for "this
  game leaves little room for coordination", stated with this check.
- **PH2 large (separate-hold near the heeding scripts):** the scripts' 14-point lead over the search was mostly the
  hold-fire rule, so "teams of different players differ by as much" must be rewritten.
- Either way, the paper reports the result in Section 4 and Appendix C; nothing already reported is withdrawn unless
  these games contradict it.

## Amendment before the counted batches (17 Nov, about 9:15 PM ET)

Batch 1 (the first seed's 105 games, run 9:00-9:09 PM ET) passed every replay check, but the held-shot check found that
about 16% of held shots fell where bricks stand between the tank and its teammate ("brick ...; behind it YOUR TEAMMATE"),
which the text's warning and the heeding scripts do not treat as the teammate first. The player now holds fire only
when the teammate is the first thing hit (no brick before it), exactly the heeding scripts' rule. Batch 1 is run again
with the corrected player; the first run is kept as a record (`outputs/batch1_first_run_*`), not a result. Its numbers
before the fix, for the record: wins on the first seed 17 (joint), 14 (separate), 21 (stronger separate); teammate hits
0.97, 0.94 and 1.23 a game (the originals: 2.90 and 3.16 over 105 games).

## Checks before results count

- Every game: replayed through the normal harness as predicted, replay exact (the positive control's checker).
- Held shots: on a sample of held turns, the logged text names YOUR TEAMMATE first in a way the bullet could leave.
- Holm: PH1 and PH2 join the paper's planned family (then 36 tests).
