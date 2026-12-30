# A test on games the findings have not seen: the plan, fixed before tracing (12 Nov 2026, about 2:10 am ET)

Free: no model is called. This is a re-analysis of saved games. The commit that adds this file holds the sorting code
(`results/2026-11-12-heldout/tools/arena_trace.py`, `arena_report.py`) and no result. The counted games are traced
only after that commit is pushed.

## Why

Every finding of `results/2026-11-10-moments` was found after looking at the data it describes (the base game, the
help-off games, the two rule games). Two fresh reviewers (results/2026-11-12-top-venue-review) named this as a main
weakness and named the remedy: fix the rules and the predictions, then apply them to games no tracing has touched.
The free-for-all is the cleanest such data: seven models in one game, no computer-driven enemies, no fixed spawn
points (a destroyed tank reappears at a random open spot, shielded for 2 s). If the top two's extra kills come from
knowing where Battle City's own enemies appear and how they drive, they should not show here.

## What had been seen of these games before this file

- Per game and per model: kills, lives lost, the ranking, costs, unusable answers (results/2026-11-06-new-rules,
  results/2026-11-09-full-package); how often each model fires and stays in place (results/2026-11-09-appendix-topics);
  words in the plans (results/2026-11-09-opponents-plans).
- Today, to learn the log's layout: the rules text and one turn of one model in one game (map 10), with its answer
  and that game's summary.
- Never: any sorting of a kill or a lost life by what the turn text showed.
- The code was developed and checked on four practice games played by random stand-ins (no model, seed 91), where
  every traced kill and lost life matched the games' own summaries.

## The findings under test (base game, per game, as corrected on 12 Nov)

- F1. Opus and Sol get more kills from shots the hints did not point to than the other four; these make up about two
  thirds of their lead in kills a game.
- F2. A hinted target appears about equally often for every model, and every model turns about the same share of
  those answers into a kill (25-29%).
- F3. The top two's shots at an empty line hit far more often (31% and 51% against 3-10%).
- F4. Lives lost to a killer the text had not flagged are about equal across models; the other four lose more lives
  in situations the text had flagged.

## Sorting

As written at the top of `arena_trace.py` (the base-game rules of section 15, with tank numbers for enemy letters;
a simpler rule for lost lives: was the killer named in DANGER, or its line named in DRIVING where the answer stood or
drove). Kinds of kill: shown, offered (together: hinted); own line, led, appeared (together: other). Kinds of lost
life: warned, named line (together: flagged); not flagged.

## The five predictions (the 35 free-for-all games; the six LLMs; Jev shown, not tested)

Unit: the game (one a map). Top two = the mean of Opus and Sol; the four = the mean of Sonnet, Haiku, Luna and GLM.
Intervals: 95%, the 35 games resampled, 10,000 draws, seed 1.

- **P1 (F1).** Other kills a game, top two minus the four: above zero, interval excluding zero.
- **P2 (F1).** Other kills are at least half of the top two's lead in kills a game.
- **P3 (F2).** The share of answers with a shown target that end in a shown kill: top two and the four within 10
  percentage points of each other.
- **P4 (F3).** Shots at an empty line that destroy a tank: the top two's share is at least twice the four's, and the
  interval of the difference excludes zero. Not testable if the top two fire fewer than 30 such shots in all.
- **P5 (F4).** Lives lost a game, top two minus the four: not flagged, interval including zero; flagged, below zero
  with the interval excluding zero.

## What the outcomes will mean

- P1 and P2 hold: the extra kills are not only knowledge of this game's scripted enemies; they carry over to tanks
  driven by other models. The finding becomes tested, on other opponents.
- P1 fails: in the free-for-all the top two's lead does not come from such shots. The base-game finding is then
  stated as specific to the game's own enemies, and the paper says so.
- Size the test can see, stated now: from the published totals, the paired difference in kills a game (top two minus
  the four) is 1.30 with a standard error of 0.22. A gap in other kills under about 0.5 a game cannot be told from
  zero with 35 games; such a result is reported as "not detected at this size", not as "no difference".
- All five outcomes are reported, whatever they are, and stay in the paper's list of everything tried.
- The sorting is not changed after this commit. If a rule turns out to be wrong in the code (a bug), the fix and
  both results are reported.

## Not part of this test

- One against two (54 games): only Sol of the top two plays, and the sides are unequal. The same tables are
  printed, with no prediction.
- The duels (1,470) and the real-time games (245): each needs its own plan before tracing; none is traced here.
