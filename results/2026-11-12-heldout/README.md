# The findings tested on games they had not seen: the free-for-all (12 Nov 2026; free, no model)

A re-analysis of saved games. The sorting rules and five predictions were fixed and pushed first
(`research_notes/heldout_plan_2026-11-12.md`, commit a95b735, 2:02 am ET), with the code and no result; the counted
games were traced after that. The findings under test come from `results/2026-11-10-moments` (base game). The
free-for-all has seven models in one game, no computer-driven enemies and no fixed spawn points.

    nice -n 10 python3 -I results/2026-11-12-heldout/tools/arena_trace.py results/2026-11-12-heldout/outputs/arena_trace.jsonl    # about 20 s
    python3 -I results/2026-11-12-heldout/tools/arena_report.py results/2026-11-12-heldout/outputs/arena_trace.jsonl results/2026-11-12-heldout/outputs/arena_report.txt

All 89 games (35 free-for-all, 54 one against two) replay exactly, every step checked. Every lost life is traced.

**Two runs, both kept.** The first run, with the code exactly as committed with the plan, left 17 of the 1,010 kills
without a killer: each was two tanks destroying each other at point blank in the same frame
(`outputs/arena_trace_first_run.jsonl`, `arena_report_first_run.txt`). The killer of such a kill is now found; the
sorting rules did not change. In the final run every kill has a killer; one kill of 1,010 goes to a different tank
than the game's own count gives (two kills in one frame). The outcome of each prediction is given for both runs.

## The 35 free-for-all games, per game (final run)

| Model | Kills | Hinted | Other | Lives lost | Flagged | Not flagged | Answers with a shown target that end in a shown kill | Shots at an empty line (hit) |
|---|---|---|---|---|---|---|---|---|
| Opus | 3.51 | 2.51 | 1.03 | 2.29 | 0.86 | 1.43 | 8% | 107 (13%) |
| Sol | 4.03 | 2.97 | 1.06 | 2.66 | 1.20 | 1.46 | 9% | 16 (19%) |
| Sonnet | 2.86 | 2.40 | 0.43 | 2.69 | 1.46 | 1.23 | 10% | 23 (9%) |
| Haiku | 2.26 | 2.06 | 0.20 | 2.63 | 1.37 | 1.26 | 8% | 7 (0%) |
| Luna | 2.80 | 2.17 | 0.63 | 2.86 | 1.69 | 1.17 | 9% | 0 |
| GLM | 1.97 | 1.63 | 0.34 | 2.91 | 1.71 | 1.20 | 13% | 10 (0%) |
| Jev (not tested) | 1.46 | 1.20 | 0.26 | 2.86 | 1.43 | 1.43 | 14% | 1 |

Hinted = the hints pointed to the target (shown or offered); other = own line or led (no tank was destroyed as it
reappeared: it comes back shielded). Flagged = the text had named the killer or its line.

## The five predictions

Top two = the mean of Opus and Sol; the four = the mean of Sonnet, Haiku, Luna, GLM; 95% intervals, the 35 games
resampled.

| | Predicted | Final run | First run | Outcome |
|---|---|---|---|---|
| P1 | Other kills a game, top two minus the four: above zero | +0.64 (+0.42 to +0.88) | +0.69 (+0.47 to +0.91) | **Holds** |
| P2 | Other kills are at least half of the top two's lead in kills | 49% (33 to 71) | 53% (36 to 76) | **Not met, by a point** (met in the first run): about half |
| P3 | Shown targets turned into a kill: within 10 points | 8.2% and 9.9%: -1.7 (-3.5 to +0.3) | -1.5 (-3.3 to +0.4) | **Holds** |
| P4 | Shots at an empty line: the top two hit at least twice as often, interval excluding zero | 13.8% of 123 against 5.0% of 40: +8.8 (-1.0 to +21.1) | the same | **Not met**: twice as often, but the interval includes zero |
| P5 | Lives lost a game: not flagged, no difference; flagged, the four lose more | +0.23 (-0.09 to +0.54); -0.53 (-0.85 to -0.21) | +0.21 (-0.10 to +0.52); -0.51 (-0.83 to -0.19) | **Holds**, both parts |

## What it says (my reading)

- **Carries over to opponents driven by other models:** the top two get about one kill a game from shots the hints
  did not point to, the four 0.2 to 0.6 (P1). Every model turns a shown target into a kill equally often (P3). Lives
  lost with no flag are level; the four lose more where the text had flagged the killer (P5).
- **Does not carry over at its base-game size:** the accuracy of shots at an empty line. Against model-driven tanks
  Opus hits 13% and Sol 19% (16 shots), where the base game gave 31% and 51%; in one against two Sol hits 4% of 291.
  The four fire too few such shots (40) to settle the comparison (P4). So the base-game accuracy leans on the game's
  own enemies, which appear at fixed places and drive steadily.
- **The make-up of the lead differs:** here the top two's lead is half other kills and half hinted kills (P2), where
  the base game gave two thirds. Their extra hinted kills come from having a target in line more often (329 and 378
  of every 1,000 answers against 216 to 284), not from using it better (P3).

## One against two (54 games; descriptive, no prediction)

Sol alone against GLM and Jev (24 games): Sol 4.67 kills a game, 2.71 of them other; GLM 1.46 and 0.12; Jev 0.67
and 0.08. Against Haiku and Luna (30 games): Sol 3.63 and 1.87; Haiku 1.17 and 0.17; Luna 1.40 and 0.13. More than
half of Sol's kills here come from shots the hints did not point to; its opponents make almost none.

## What this doesn't show

- One test on 35 games; a gap in other kills under about 0.5 a game could not have been seen.
- The sorting says what the text showed when the shot was fired. It does not say the text caused the kill.
- The rule for lost lives is simpler than the base game's (section 13 there used a what-if replay as well).
- These games were not wholly unseen: their kills, lives lost, firing rates and plan words had been tabled before
  (listed in the plan). No kill or lost life had been sorted.
- The duels and the real-time games are not traced here; each needs its own plan first.
