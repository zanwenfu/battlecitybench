# Checks of the blind reviewers' points on saved data (15 Nov 2026, free)

> **Correction, 7 Dec 2026:** Two lines are out of date: "Only Sol over Opus holds on a map-level test after correction" holds only within the ten pairs played first (p 0.029), not over all 42 planned tests (0.385), and "the main objection stands" was then tested with a team built to coordinate, whose +12.4 points did not survive correction for many tests and was matched by a separate team given about the same computing; the other numbers here stand; see paper/draft.md VI.45, VI.58, VI.60 and VI.90.

- **Plan:** fixed and pushed before any number (`research_notes/review_checks_plan_2026-11-15.md`, 6:21 pm ET).
- **What it is:** three blind senior reviewers read an account of the workshop paper
  (`research_notes/blind_review_2026-11-15/`). Their scores were 4, 4 and 3. These checks answer the factual questions
  they raised that saved games can answer.
- **Cost:** no model was called, no game was played, and nothing was spent.
- **Tool and output:** `tools/review_checks.py`, which reads the saved records only;
  `outputs/review_checks.txt`.

## Facts looked up first (engine and notes)

- **Two-player games are a harder game.** Up to 6 enemies can be on the field at once instead of 4, and enemies arrive
  20 frames sooner (`battle-city/src/engine/constants.ts`).
  - So the gain from one tank to two compares two different games.
  - The difference between two teams' gains still compares like with like.
- **A duel has no enemy tanks.** A side wins by hitting the other's base or using up its lives. A decided duel lasts
  7.8 s at the median.
- **The text (v1.2) was tuned on maps 1-4.**

## Results

Paired by map, 95% intervals.

1. **The model route on measures of play.** The talk test ran through the Claude Code command line; the earlier team
   games through the API. Its no-talk arm matches the API Haiku pair on how the team plays, not only on the score:
   - staying put +2.8 points (-0.3 to +5.9);
   - the nearer tank's distance from the base +0.25 cells (-0.76 to +1.27);
   - same target above chance -3.9 points (-9.0 to +1.8);
   - no unusable answers in either.

   The talk arm differs from the API pair as it does from its own no-talk arm: staying put +18.2 (+15.2 to +21.0).
2. **The zero point of "same target".**
   - The script teams pick the same target 1.5 to 2.5 points above chance, and the Haiku pair 6.5.
   - Haiku minus the heeding team: +4.0 (-1.3 to +9.3). The Haiku pair's overlap cannot be told from a script team's.
   - "Chance" already uses the enemies each tank's own text offers.
3. **The talk test on the 23 held-out maps alone** (the measures were chosen on maps 1-12):
   - staying put +14.3 points (+9.5 to +19.0);
   - the nearer tank 1.64 cells nearer the base (-2.76 to -0.55).
4. **Room captured by the second teammate:** (team kills - alone) / (20 - alone).
   - Haiku 0.60; the script teams 0.54 to 0.62 (focus fire 0.41); the game AI pair 0.77; the Jev pair 0.23.
   - Haiku minus the heeding team: -0.02 (-0.22 to +0.18).
5. **One outcome the cap cannot flatten: a win ratio.** Each map's two games are compared:
   - a win beats a loss;
   - two wins: the faster;
   - two losses: more kills, then the later end.

   What it shows:
   - **It separates the game AI pair from the heeding team clearly:** +0.60 (+0.31 to +0.83; better on 28 maps, worse
     on 7). So it can see a real difference between teams.
   - **For everything else it finds nothing clear:**
     - Haiku pair -0.09 (-0.43 to +0.26);
     - guard and hunt -0.23 (-0.54 to +0.09);
     - focus fire -0.14;
     - splitting -0.09;
     - talk against no talk -0.26 (-0.54 to +0.09).
6. **Room left for a team: there is room.**
   - Haiku-level teams lose about half their games.
   - On maps 1-10, won games end 10 to 25 s after the earliest moment the last enemy can be on the field (19 arrival
     intervals and its flicker; 53.5 s on map 1).
   - The fastest won game of any team comes within 2-9 s of that only on maps 1-6. On later maps the 6-at-once limit and
     armoured enemies bind instead.
   - No team won on maps 15 and 33.
7. **Round robin.** Share of decided games won by the agent with more solo kills:

   | Pairs | Share won | Decided games |
   |---|---|---|
   | All 21 pairs | 81.2% | 1,413 |
   | Without the 6 pairs with Jev | 77.0% (74.4 to 79.8) | 993 |
   | The 10 pairs among the five agents above the turret | 70.7% (66.9 to 74.7) | 649 |
   | The 17 pairs the solo screen calls clear | 90.4% (87.9 to 92.6) | 1,154 |
   | The 4 close pairs | 40.5% (32.3 to 49.2) | 259 |

   In the close pairs head-to-head departs from solo order:
   - Sol over Opus 47-21;
   - Luna over Sonnet 40-25 and over Haiku 41-24;
   - Sonnet over Haiku 35-26.

   Only Sol over Opus holds on a map-level test after correction.
8. **Guard and hunt against the heeding team, exact paired tests:**
   - base lost on 2 maps where only the guard team lost it, against 7 where only the heeding team did: p 0.18;
   - both tanks out: 11 against 3, p 0.057.

## The predictions

- **Held:**
  - P1: the route matches on play;
  - P2: Haiku +4 over the scripts on same target, not clear;
  - P3: room captured level;
  - P5: no win ratio clear except the reference check, which was not predicted;
  - P6: 77.0% and 70.7%, against about 78% and 72% predicted;
  - P7: the held-out maps alone;
  - P8: p above 0.1.
- **Wrong:** P4. I expected won games on maps 1-10 to end within 8 s of the arrival floor. They end 10 to 25 s after it,
  so time to clear has room.

## What it means for the paper

- **The smaller objections are answered with numbers:**
  - the route;
  - the zero point of same target;
  - the held-out estimate;
  - gains from different starting points;
  - an uncapped outcome;
  - the roster's effect on the 81%.
- **The main objection stands, and the room check makes it testable.** All three reviewers' main point is that no team
  whose coordination is known to help has been played. There is room for coordination to pay: about half the games are
  lost, and won games run well above the earliest possible clear. A team that coordinates by construction would show
  whether the outcomes can see it.
