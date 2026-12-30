# Quick checks on saved games that decide the wording (16 Nov 2026, free)

> **Correction, 7 Dec 2026:** Three points are superseded: talk wins over 105 games are 53 against 59 (-5.7 points, -14.3 to +2.9), replacing QC1's 35 games; QC2's first-turn gap did not replicate on 70 new games (+2.1, -4.3 to +9.3), which weakens "the change appears before any message is read"; and "Sol over Opus is clear on the test fixed first" holds only within the ten pairs played first (p 0.029), not over all 42 planned tests (0.385); see paper/draft.md VI.63 and VI.90.

- **Plan:** fixed and pushed before any number (`research_notes/quick_checks_plan_2026-11-16.md`, 1:17 am ET).
- **Why:** the second-round blind reviews' points (`research_notes/blind_review_2026-11-16/synthesis.md`).
- **Cost:** saved games only; no model.
- **Tool and output:** `tools/quick_checks.py` and `outputs/quick_checks.txt`.
- **Intervals:** 95%, with the maps resampled.

## Results

- **QC1. Talk, on the outcomes planned for teams: no detectable change.**
  - All 35 maps: wins 16 against 19, -8.6 points (-28.6 to +11.4); net benefit -0.26 (-0.54 to +0.09).
  - The 23 held-out maps: wins 6 against 11, -21.7 (-43.5 to +4.3); net benefit -0.30 (-0.65 to +0.13).
  - The estimates lean against talk, but the intervals are wide.
- **QC2. Talking tanks stand still more even before any message has been read.**
  - At turn 1, when no message has yet been read: 15.7% against 7.1%, +8.6 points (+2.9 to +15.7).
  - Turns 2-10: +27.0 (+21.8 to +32.1).
  - Turns 11-40: +24.0 (+19.5 to +28.8).
  - From turn 41: +10.6 (+5.4 to +15.6).
  - So at least part of the effect comes from being told about the channel or from writing a message, not from reading
    one. Turn 1 has only 70 tank-answers an arm.
- **QC3. Without maps 1-4 (where the text was tuned), every headline number holds:**

  | Number | All 35 maps | Maps 5-35 |
  |---|---|---|
  | The planner's coordination gain | +12.4 (+3.8 to +21.0) | +14.0 (+4.3 to +23.7) |
  | Haiku minus the script team | +0.0 | -1.1 (-12.9 to +10.8) |
  | Talk, staying put | +15.4 | +14.3 (+10.5 to +17.9) |
  | Talk, nearer tank's distance from the base* | -1.86 | -1.92 (-2.92 to -0.89) |
  | Head-to-head, solo-better wins | 81.2% | 81.0% (78.4 to 83.6) |
  | The same, four close pairs | 40.5% | 41.8% (32.9 to 50.8) |

  \* Averaged over all turns pooled; the talk report averaged differently (-1.7).
- **QC4. A duel is a race to the base.** 1,328 of the 1,413 decided duels (94.0%) end with a base hit; 85 (6.0%) with one
  side's lives used up; 57 games are draws.
- **QC5. Maps, not games, are the unit in close pairs.**
  - Over all 691 pair-maps where both games (one from each side) are decided, the same agent wins both on 80.5%, close
    to the 78.4% that independent games would give.
  - In the four close pairs it is 62.8% of 121, against 53.8% for independent games. So in close pairs the map largely
    decides, and "games needed" should be read as maps needed.

## Settled while preparing: the two Sol-against-Opus tests

Both use the same 70 games.
- **The test fixed first (4 Nov):** a sign-flip test of each map's net result, with the map as the unit, Holm over the
  10 pairs then played. Raw p 0.014, Holm 0.029.
- **The later exploratory test (9 Nov):** a sign test on maps won (20 against 8, 7 even), Holm over the four close
  pairs. Raw p 0.036, Holm 0.14.
- The paper names the first as the planned test.

## The predictions

- **Held:**
  - QC1: the intervals include 0;
  - QC2: turn 1 at least +7, observed +8.6;
  - QC3: all within the intervals;
  - QC4: at least 70% base hits, observed 94%;
  - QC5: at least 70% the same winner and above independence (80.5% against 78.4%, and 62.8% against 53.8% in the
    close pairs).
- **Note on QC5:** across all pairs it sits only 2 points above independence; the close pairs carry it.

## What it changes in the paper

- **Finding 2:**
  - "no detectable change in outcomes", with the intervals, and the lean against talk stated;
  - the change in play appears before any message is read, so it comes at least partly with the channel itself (being
    told about it, or writing).
- **Finding 3:**
  - the duel is a race to the other base (94% end with a base hit), which is one reason it tracks solo skill;
  - in close pairs maps are the unit;
  - Sol over Opus is clear on the test fixed first.
- **All findings:** the tuning maps change nothing.
