# One table for every changed game: does each model change how it plays, does it pay, and where does the top two's edge hold? The plan, fixed before the run (13 Nov 2026)

Free: a re-analysis of saved games and saved script games; no model, no new game. The author's yes (12-13 Nov) to my
proposal: put the same two questions to every changed game we already have (does each model change how it plays,
and does the change pay?), so that the section "when the game changes" is one consistent table. It also answers the
headline's second half: where the top two's edge holds and where it fails. The commit that adds this file holds the
code (`results/2026-11-13-changes-table/tools/changes_table.py`) and no result.

## What is known already (so not a finding of this table)

- Kills a game kept under each change, and how much firing or standing moved, as rank correlations over seven models
  (`results/2026-11-09-skill-and-change`; such correlations are dropped from the main text, `results/2026-11-12-numbers`).
- Whether a setting changes the gaps between models, as tests (`results/2026-11-09-adaptation`, section 2).
- The share of answers reasoned in each condition (`results/2026-11-12-effort`, part 5): with help off the top two
  reason more.
- 30 bullets: the whole account (`results/2026-11-12-bullets-why`): thrifty script 9.23, Sol above it, Opus not clear.
- Real time: no model clearly beats the careful hint follower at about its own delay (`results/2026-11-05-realtime-delay`).
- Standing still: every model stands much less; no life is lost to the rule; a script that moves keeps its kills,
  the hint follower does not (`results/2026-11-08-new-rules-2`).
- Never computed: the top two's edge in kills a game under each change on the same games, with an interval; each
  model against a fixed player under the same change, side by side in one convention.

## The changes, the games, and the comparison

Per game; the map as the unit of every interval (maps resampled with all their games, 10,000 draws, seed 1); kills are
credited kills. Source of kills, answers and answer time for every model and condition:
`results/2026-11-12-effort/outputs/reasoning_by_condition.jsonl` (one line a game).

| Change | Games | Compared with |
|---|---|---|
| Help off (no hints) | maps 1-35 x variations 6-8, 105 a model (GLM 36: 12 maps x 3) | the same model's classic games on the same maps and variations |
| Real time (medium effort) | 35 maps, variation 6 | its classic games on the same 35 |
| Real time, low effort (Opus, Sol, Haiku, Luna) | 35 maps, variation 6 | its real-time games at medium effort |
| 30 bullets | 35 maps, variation 6 | its classic games on the same 35 |
| Standing still costs a life (both wordings) | 12 maps, variation 6 | its classic games on the same 12 |

## Measures

- **E. The edge:** kills a game, the mean of Opus and Sol minus the mean of Sonnet, Haiku, Luna and GLM, under the
  change and on the same classic games, and the difference. Low effort: Opus and Sol against Haiku and Luna. A model
  with no game among the drawn maps (GLM, help off) is left out of that draw.
- **K. Score kept:** each model's kills a game under the change minus its classic games (paired).
- **P. Play moved, one measure a change, the one the change asks for:**
  - help off: the share of answers reasoned (at least 100 output tokens);
  - real time and low effort: seconds an answer;
  - 30 bullets: the share of answers that ask to fire (turn tables);
  - standing still: the share of answers that stay in place (turn tables).
- **Y. Against a fixed player under the same change** (model minus it, paired by map):
  - help off: the careful hint follower WITH the help, on the same games (can the model without help match a script
    that has it?), and the turret (which never reads the help);
  - real time and low effort: the careful hint follower and the turret held back by the delay nearest the model's
    mean seconds an answer (0.25, 0.5, 1, 2, 4, 8 or 16 s; nearest on a log scale), same 35 maps;
  - 30 bullets: the thrifty script, and the share of the counting ceiling (18.3 a game);
  - standing still: the careful hint follower under the rule (it does not adapt) and the mover (it moves after 4
    answers in place), same 12 maps.
- Jev is shown as a reference row and is not in E.

## My guesses, written now

- G1. The top two's edge stays above zero (interval) under help off, 30 bullets and both standing-still wordings; in
  real time at medium effort its interval includes zero.
- G2. Under help off and under standing still (both wordings), Opus and Sol are each above the fixed players of Y
  (interval above zero).

## How it will be read

- G1 right: "where the edge holds and where it fails" has its answer in one line: it holds when rules change or help
  is removed and fails when the game stops waiting.
- Any model below its fixed player under a change is reported as not having adapted to it, whatever its classic rank.
- Whatever comes out is reported; the measures are not changed after this commit; a bug is fixed and both results
  are reported.

## Limits known now

Each change was played once a game; standing still has 12 games a model; help off for GLM 36; low effort four models.
The fixed players were written by us, one way each. The answer-time match in real time uses the model's mean.
