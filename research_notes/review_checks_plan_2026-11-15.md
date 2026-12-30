# Checks of the blind reviewers' points on saved data (plan, 15 Nov 2026, 6:21 PM ET, before any number)

The three blind reviews of 15 Nov (`research_notes/blind_review_2026-11-15/`) ask factual questions that saved games can
answer, at no cost and with no model. The author's request, 15 Nov evening: "review, think, evaluate and finalize things
based on the facts".

## Facts looked up before this plan (engine and notes, not results)

- **Two-player games are a harder game.**
  - Up to 6 enemies can be on the field at once instead of 4 (`MAX_BOT_ON_FIELD`).
  - Enemies arrive every 170 - 4 x map frames instead of 190 - 4 x map (`botSpawnInterval`).
  - So the 20th enemy cannot appear before 19 intervals, plus 56 frames of flicker. On map 1 with two players that is
    53.5 s.
- **A duel has no enemy tanks.** A side wins by hitting the other's base or using up its lives, and a decided duel lasts
  7.8 s at the median (`results/2026-11-14-duel-length`).
- **The text (v1.2) was tuned on maps 1-4** (`docs/handoff.md`).

## Checks and predictions (mine, before computing)

- **C1. The model route, on measures of play.** The API Haiku pair (2 Nov) against the talk test's no-talk arm, paired
  by map. Measures: staying put, the nearer tank's distance from the base, same target above chance, unusable answers.
  - P1: each difference is within 5 points or 1 cell, with intervals including 0. Unusable answers are under 1% in
    both.
- **C2. The zero point of "same target".** The Haiku pair minus the heeding script team, above chance, paired by map.
  - P2: about +4 points, interval including 0.
- **C3. Room captured.** (team - alone) / (20 - alone) by map, the Haiku pair minus each script team.
  - P3: within 0.1 of 0, intervals including 0.
- **C4. Clearing time against the arrival floor.** For each won game: its time minus the floor.
  - P4: on maps 1-10, the won games of every team end within 8 s of the floor on average.
- **C5. One outcome the cap cannot flatten** (a win ratio, paired by map). Each map's two games are compared in order:
  - a win beats a loss;
  - two wins: the faster clear;
  - two losses: more kills, then the later end.

  The net share of maps won in these comparisons is reported with its interval.
  - P5: against the heeding team, none of the Haiku pair, guard and hunt, focus or splitting is clear, nor is talk
    against no talk.
- **C6. Round-robin agreement without the pairs with Jev, and among the five agents above the turret.**
  - P6: about 78% and 72%.
- **C7. The talk test on the 23 held-out maps alone:** staying put and the nearer tank's distance from the base.
  - P7: staying put about +14, with the lower end above +9; the distance interval excludes 0.
- **C8. Guard and hunt against heeding, losing the base (4 against 9 games):** exact paired test (McNemar).
  - P8: p above 0.1.

Intervals: maps resampled, 10,000 draws, seed 1. Tool: `results/2026-11-15-review-checks/tools/review_checks.py`.

## Outcomes (6:25 PM ET; `results/2026-11-15-review-checks/README.md`)

- P1, P2, P3, P5, P6, P7 and P8 held.
- P4 was wrong: won games on maps 1-10 end 10 to 25 s after the arrival floor, not within 8 s.
- Not predicted: the win ratio separates the game AI pair from the heeding team clearly (+0.60, +0.31 to +0.83).
