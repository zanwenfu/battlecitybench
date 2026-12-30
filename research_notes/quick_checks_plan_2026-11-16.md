# Quick checks on saved games that decide the wording (plan, 16 Nov 2026, 1:17 AM ET, before any number)

- **Why:** the second-round blind reviews (`research_notes/blind_review_2026-11-16/synthesis.md`).
- **The author's "yes":** 16 Nov, about 1:14 am ET, to the free package.
- **Cost:** saved games only; no model.
- **Intervals:** 95%, with the maps resampled (10,000 draws, seed 1).

## Checks and predictions

- **QC1. The talk test on the outcomes planned for teams:** wins and the net benefit (talk minus no talk), paired by
  map, on all 35 maps and on the 23 held-out maps.
  - Prediction: both intervals include 0, on both sets of maps.
- **QC2. Is the extra standing still there before any message has been read?** Staying put, talk minus no talk, at
  turn 1 (when no message has yet been read) against later turns (turns 2-10, 11-40, 41 on).
  - Prediction: at turn 1 the difference is already at least +7 points, half the overall +15. Turn 1 has only 70
    tank-answers an arm, so the interval will be wide.
- **QC3. The headline numbers without maps 1-4,** the maps the text was tuned on:
  - the planner's coordination gain;
  - Haiku against the script team;
  - the talk effects on staying put and distance from the base;
  - agreement of head-to-head with solo order, overall and in the four close pairs.
  - Prediction: every estimate stays inside its interval on all 35 maps.
- **QC4. How decided duels end:** a base hit, or one side's three lives used up. All 1,470 games, from their records.
  - Prediction: at least 70% end with a base hit.
- **QC5. Maps or games?** For each pair and map, the two games (one from each side). When both are decided, how often
  does the same agent win both, against what independent games would give (p^2 + (1-p)^2 from the pair's overall win
  share)?
  - Prediction: the same agent wins both on at least 70% of such maps, above independence.

## Already settled while preparing (no new number)

The two Sol-against-Opus results use different tests on the same 70 games.
- **The test fixed first (4 Nov):** a sign-flip test of each map's net result, with the map as the unit, Holm over the
  10 pairs then played. Raw p 0.014, Holm 0.029.
- **The later exploratory test (9 Nov):** a sign test on maps won (20 against 8, 7 even), Holm over the four close
  pairs. Raw p 0.036, Holm 0.14.
- The paper names the first as the planned test.

## Outcomes (1:20 AM ET; `results/2026-11-16-quick-checks/README.md`)

- **Predictions:** all six held. QC5 holds only narrowly over all pairs (80.5% against 78.4%); the close pairs carry it
  (62.8% against 53.8%).
- **A small bug, fixed before the results were read:** the first run stopped on a missing field (the distance from the
  base, which the shared loader does not keep). It now reads the distances from the same files.
