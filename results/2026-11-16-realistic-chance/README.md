# Same target against a chance level that accounts for distance, and noise at a few games an arm (16 Nov 2026, free)

**Plan, fixed before any number:** `research_notes/realistic_chance_plan_2026-11-16.md` (pushed 2:10 pm ET; predictions
PA1-PA5, PB1-PB3). **The author's yes:** 16 Nov, about 2:00 pm ET. **Cost:** none; saved game records only, no model, no
replay; 7 s on the laptop.

**Dropped:** the tiered-contest simulation the reviewers asked for. It was already run on 15 Nov
(`results/2026-11-15-games-planning`, draft VI.41, exploratory): at 177 duels an arena, two arenas on different maps agree
on the order 47% of the time, against about 560 duels for even spreading; about a third fewer model games in all.

## What was done

- **Part A, same target.** Ten team sets: the Haiku pair (105 games, command line), the heeding scripts (105), the Haiku
  pair through the API (35), the talk test's two arms (35 each), and the careful, heeding, splitting, guard-and-hunt and
  focus-fire script teams (35 each).
  - Unchanged definitions: on turns where both teammates go for an enemy, the share where it is the same one.
  - **Nearness** of each offered enemy, as in the free-for-all study: a clear shot now comes first, by distance; then
    firing spots, by the time to get there the text states; ties keep the text's order.
  - **Three chance levels:**
    - old: each tank at random among its offered enemies (the published level);
    - **habits (primary):** each team's share of picks at each nearness rank, given how many enemies are offered,
      applied to the two tanks independently, refitted in every resample;
    - nearest first (the reviewers' wording): each tank picks its nearest.
  - Intervals: 95%, maps resampled with their variations, the same 10,000 draws as the published values.
- **Checks, both passed:**
  - the old level reproduces every published value, intervals included (Haiku pair +3.7, heeding +2.5, their
    difference +1.2, -2.0 to +4.3; splitting -7.8; focus +9.1; talk minus no talk -2.3, -7.7 to +2.8), and every
    counted turn matches the published code game by game;
  - broken on purpose on the heeding team's texts: picks redrawn independently from the fitted habits give +0.00 above
    the habits level (20 redraws, -1.1 to +1.0); a second tank that copies the first on half the turns gives +9.2
    (+7.1 to +11.2);
  - the nearness order was read by eye on four Haiku turns.
- **Part B, noise.** The only games played twice under the same rules: the Haiku pair on maps 1-35, variation 6,
  through the API and through the command line. 100,000 draws of k maps (3, 5, 9, 15), both arms on the same maps or on
  different maps.

## Results, Part A (`outputs/realistic_chance.txt`)

Same target above each chance level, in points (95% interval):

| Team | Turns | Same | Picks its nearest | Old level | Habits level | Nearest first |
|---|---|---|---|---|---|---|
| Haiku pair (105) | 924 | 57.0% | 94.6% | +3.7 (+0.8 to +6.4) | +3.4 (+1.4 to +5.3) | +2.9 (+1.0 to +4.9) |
| Heeding scripts (105) | 2,209 | 53.4% | 93.6% | +2.5 (+0.2 to +4.9) | +2.5 (+1.0 to +4.1) | +2.7 (+1.3 to +4.2) |
| Haiku pair, API (35) | 300 | 63.0% | 96.0% | +6.5 (+2.8 to +10.3) | +5.3 (+2.6 to +8.0) | +4.7 (+2.4 to +7.0) |
| Haiku pair, no talk (35) | 338 | 56.2% | 93.8% | +2.6 (-1.2 to +6.7) | +2.5 (-0.3 to +5.7) | +2.4 (-0.3 to +5.7) |
| Haiku pair, talk (35) | 262 | 49.6% | 93.3% | +0.3 (-4.0 to +4.6) | +0.9 (-2.5 to +4.5) | +1.1 (-3.3 to +5.2) |
| Careful scripts (35) | 670 | 53.9% | 94.0% | +1.5 (-1.7 to +5.2) | +3.6 (+1.4 to +6.1) | +4.6 (+2.1 to +7.5) |
| Heeding scripts (35) | 678 | 55.2% | 92.8% | +2.5 (-1.7 to +7.1) | +2.7 (+0.6 to +5.2) | +3.1 (+1.0 to +5.3) |
| Splitting scripts (35) | 278 | 23.4% | 82.9% | -7.8 (-12.2 to -2.4) | -7.1 (-10.9 to -2.3) | -4.0 (-8.8 to +1.2) |
| Guard and hunt (35) | 308 | 46.1% | 91.4% | +3.9 (-0.9 to +8.7) | +4.8 (+1.4 to +7.8) | +5.2 (+1.4 to +8.5) |
| Focus fire (35) | 600 | 59.2% | 87.8% | +9.1 (+5.2 to +13.2) | +9.0 (+4.9 to +13.0) | +8.7 (+4.2 to +13.2) |

1. **Accounting for distance moves each team's chance level by at most 2.1 points** (habits level; up to 3.8 for nearest
   first). Every team picks its nearest offered enemy 83-96% of the time, as in the free-for-all. But on most counted
   turns each tank is offered only one or two enemies (77-93% of turns; only one each on 31-60%), so there is little
   room for distance to matter.
2. **Scripts that never plan together are above every chance level built from each tank's own text.** Under the habits
   level the heeding scripts are +2.5 (+1.0 to +4.1) and the careful scripts +3.6 (+1.4 to +6.1). Both tanks respond to
   the same board, so their choices agree more than each tank's own habits predict, without planning together. (Wording
   corrected 16 Nov, 3:55 pm ET: "ignore each other" was loose, since the heeding scripts hold fire when the text names
   the teammate first in the line.) So "above chance" alone does not show coordination. (PA2 not held.)
3. **Both designed rules are still detected** under the habits level: splitting -7.1 (-10.9 to -2.3), focus +9.0 (+4.9
   to +13.0). The reviewers' nearest-first level detects focus but not splitting (-4.0, -8.8 to +1.2), because it
   assumes every tank always takes its nearest, while the splitting tanks skip theirs 17% of the time.

**Paired comparisons** (same draws; habits level first):

| Comparison | Habits level | Old level | Nearest first |
|---|---|---|---|
| Haiku pair minus heeding scripts (105) | +0.8 (-1.3 to +2.9) | +1.2 (-2.0 to +4.3) | +0.3 (-1.7 to +2.2) |
| Talk minus no talk (35) | -1.6 (-5.6 to +2.2) | -2.3 (-7.7 to +2.8) | -1.2 (-6.1 to +3.0) |
| API pair minus command-line pair (35) | +2.8 (-1.7 to +6.7) | +3.9 (-1.8 to +9.0) | +2.3 (-1.5 to +5.6) |

**Exploratory, added after the results** (the plan's branch for PA2 failing keeps comparisons with a team that ignores
its teammate; these rows against the heeding scripts on the same 35 games were not listed in the plan):

| Team minus heeding scripts (35) | Habits level | Old level | Nearest first |
|---|---|---|---|
| Careful scripts (also never plan together) | +0.9 (-2.1 to +3.7) | -1.0 (-5.8 to +3.1) | +1.5 (-0.9 to +4.3) |
| Splitting scripts | -9.7 (-14.7 to -4.2) | -10.3 (-16.8 to -3.4) | -7.1 (-12.7 to -1.2) |
| Focus fire | +6.3 (+2.0 to +10.3) | +6.6 (+0.9 to +12.2) | +5.6 (+1.4 to +9.8) |
| Guard and hunt | +2.1 (-1.7 to +5.8) | +1.4 (-5.0 to +7.3) | +2.1 (-1.7 to +5.6) |
| Haiku pair, no talk | -0.2 (-4.2 to +4.2) | +0.1 (-6.1 to +6.5) | -0.7 (-4.3 to +3.4) |
| Haiku pair, talk | -1.8 (-6.5 to +2.9) | -2.2 (-8.6 to +4.6) | -2.0 (-6.8 to +2.5) |

- Against scripts that never plan together on the same games, both designed rules are detected under every level, and
  the other script team that never plans together is at about 0.

## Results, Part B

The Haiku pair's two runs of the same 35 games: kills 16.17 and 16.40 a game; 19 wins each. Differences between the two
arms when each plays k games (100,000 draws):

| Games an arm | Maps | Kills difference, middle 95% | As % of the mean | 7% or more | 30% or more | Win counts differ |
|---|---|---|---|---|---|---|
| 3 | same | -4.67 to +4.67 | -34% to +35% | 65% | 6.8% | 55% |
| 3 | different | -7.67 to +7.67 | -53% to +52% | 76% | 22.4% | 68% |
| 5 | same | -3.60 to +3.40 | -24% to +22% | 53% | 1.4% | 65% |
| 5 | different | -6.00 to +5.60 | -39% to +37% | 70% | 11.4% | 74% |
| 9 | same | -2.67 to +2.22 | -17% to +14% | 38% | 0.01% | 72% |
| 9 | different | -4.44 to +4.00 | -28% to +25% | 61% | 2.7% | 80% |
| 15 | same | -1.87 to +1.47 | -12% to +9% | 20% | 0% | 75% |
| 15 | different | -3.33 to +2.93 | -21% to +18% | 49% | 0.2% | 84% |

- **BattleAgentBench's channel ablation** compares Level 3 averages over 9 games a model (API models) or 15 (open
  models), if it used its stated run counts.
  - At 9 games an arm on the same maps, two arms of our game with no real difference differ in team kills by 7% or more
    in 38% of draws, so a change like GPT-4o-mini's -7% is within noise of this size.
  - A 30% change almost never arises (0.01%; 2.7% on different maps), so Claude 3.5 Sonnet's -32% is not.
  - Their score is not our team kills, so this comparison is loose. Changes on scores near zero (Llama3-8B 1.0 to 0.7;
    GLM-4-flash 1.0 to 3.0) are large in percent but small in points, and say little either way.
- One stage's cell (3 games an arm): identical arms differ by 7% or more in 65% of draws and by 30% or more in 6.8%.

## Predictions (`research_notes/realistic_chance_plan_2026-11-16.md`)

- PA1 held: splitting below and focus above the habits level, both clear.
- **PA2 not held:** the careful scripts are +3.6 (+1.4 to +6.1) and the heeding scripts +2.5 (+1.0 to +4.1); the habits
  level is not a calibrated chance level.
- PA3 held: the Haiku pair +3.4, within 4 points; Haiku minus heeding +0.8 (-1.3 to +2.9).
- PA4 held: talk minus no talk -1.6 (-5.6 to +2.2).
- PA5 held: nearest first gives splitting below (-4.0) and focus above (+8.7), though splitting is not clear.
- PB1 held (65%). PB2 held (0.01%). PB3 held (55%).

## Plain conclusion

- **Same target works as a comparison, not as a count above chance.** Two tanks reading the same board share targets
  beyond what any text-only chance level predicts, even when neither takes the other into account. Measured against
  scripts that never plan together on the same games, the measure detects both designed rules (splitting -9.7 points,
  focus +6.3).
- **Two Haiku teammates go for the same enemy as often as scripts that never plan together** (+0.8, -1.3 to +2.9 over
  105 games, distance-aware). Talking does not change it (-1.6, -5.6 to +2.2).
- **The reviewers' worry about distance is right in principle but small here:** most turns offer each tank one or two
  enemies, so the habits level differs from the old one by at most 2.1 points. The distance-aware level narrows the
  intervals.
- **Noise:** at 3 to 15 games an arm, small changes are common between identical arms; changes of 30% in team kills
  are not.

## What it changes in the paper

- The same-target column and sentences: report each team against the scripts that never plan together on the same games,
  distance-aware (habits level), with the old level in the appendix. Drop "above chance" as evidence of coordination.
- The designed rules: "splitting puts the teammates on the same enemy 9.7 points less often than scripts that ignore
  each other; focus fire 6.3 points more".
- Haiku: "as often as scripts that never plan together (+0.8, -1.3 to +2.9)". Talk: "-1.6 (-5.6 to +2.2)".
- BattleAgentBench: one sentence, as above, with the scale caveat.

## Limits

- The habits level uses only nearness rank and the number offered; anything else on the shared board that sways both
  tanks the same way stays in the excess. Ties in distance follow the text's order.
- The rule-against-script rows were added after the results, along the plan's stated branch.
- The heeding scripts stand still far less than Haiku (9% against 45%), so the comparison is with a different style of
  play on the same games; the habits level adjusts only for nearness.
- Part B: one pair of arms, 35 maps, and the route changed between runs (an upper bound on the noise). Their score is not
  our team kills.

## Files

- `tools/realistic_chance.py`: both parts and the checks.
- `outputs/realistic_chance.txt`: the report.
