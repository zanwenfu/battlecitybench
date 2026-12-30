# The one-on-one games no diagnosis had seen: five predictions, all five hold (12 Nov 2026, about 4:20 pm ET)

Free: no model was called. A re-analysis of saved games by exact replay, on the Duke cluster (two minutes, 16 cores).
The plan and the five predictions were fixed and pushed first (`research_notes/duel_unseen_plan_2026-11-12.md`, commit
6daa764); the 770 games were replayed only after that.

**What was tested.** The duel diagnosis of 4 Nov (`results/2026-11-04-duel-diagnosis`) was found on the first 700
duels (five models) after looking at them. Here its findings are applied, unchanged, to the 770 later duels: the 11
pairs with Sonnet or GLM, 70 games each, which no such replay had touched.

## Results (`outputs/unseen_report.txt`)

| # | Prediction, fixed first | The 700 (found) | The 770 (unseen) | Verdict |
|---|---|---|---|---|
| Q1 | At least 85% of decided games end with an eagle hit; median game under 12 s | 93.5%; 7.2 s | 698 of 739 = 94.5% (89.6 to 98.2); 8.05 s | Holds |
| Q2 | The loser gives the winner's answer at the first difference: the winner still wins at least 70%; one copied answer is enough in at most 30%; median answers to copy at least 3 | 83.2%; 16.8%; 6 | 578 of 739 = 78.2% (71.5 to 84.4); 21.8% (15.6 to 28.5); 6 | Holds |
| Q3 | With its line of fire on the opponent's eagle, Sol drives while firing at least 20 points more often than Opus | 53% against 13% | 49.0% against 11.5%: +37.6 points (+26.0 to +51.3) | Holds |
| Q4 | Where the first difference came with that line in view, driving while firing beats standing or turning and firing at least twice as often as the reverse | 30 to 6 | 21 to 7 (60 such games) | Holds |
| Q5 | The two side-swapped games of a map and pair have the same winner in at least 70% of map-pairs | 79.4% | 278 of 385 = 72.2% (67.3 to 77.1) | Holds, narrowly |

Intervals: the 35 maps resampled, 10,000 draws, seed 1.

**In words.** A duel is a short race to the opponent's eagle, but sustained play decides it, not one move: change the
loser's first different answer to the winner's and it still loses four games in five; it has to copy a median of six
answers. A model's style at the eagle is its own (Sol keeps driving while it fires against new opponents, Opus keeps
standing), and the driving side is again the winning side three times in four. These now hold on pairs the finding
never saw, so they can be stated for all 1,470 duels.

## Checks

- Every one of the 770 games replays exactly: 0 problems at any logged checkpoint or in the final result.
- If the loser copies every remaining answer of the winner, neither side ever wins (395 draws, 344 still on when the
  logged answers run out), so the mirrored rules favour neither side in these games either.
- Known answer, before the run: the runner on 6 of the old 700 games gave the first difference, the swapped-answer
  result and the number of answers to copy that `results/2026-11-04-duel-diagnosis/per_game.csv` records (6 of 6).

## Shown without a prediction

- **The pairs differ.** One copied answer is enough in 31 to 34% of Sonnet's games against Haiku, GLM and Jev (median 4
  to 5 answers to copy); 14 to 21% in the pairs with Sol, Opus or Luna (median 6 to 8). Duels between the weaker
  models are closer to a one-move game.
- **Styles of the two new models** (answers with the line on the eagle): Sonnet drives while firing on 16%, stands or
  turns and fires on 56%; GLM 10% and 47%. Luna 27% and 56%; Haiku 7% and 89%.
- The other swap (the winner gives the loser's answer at the first difference): the winner still wins 262 of 739; in
  429 the game is still on when the logged answers run out.
  **Do not use this figure** (added 13 Nov): on scripted duels where the truth is known, this swap understates
  "still wins" by 39 points (`results/2026-11-13-swap-check`).

## What went wrong on the way

The first run stopped after 300 games on a bug in my counting code: one answer in the logs has no move in it, and the
code assumed every answer has one. Such answers now get their own kind ("no move given"), in none of the predicted
kinds (4 of 31,820 answers, all Sonnet's). Nothing had been read from the partial output; the run was repeated
whole. The measures and thresholds were not touched.

## What this doesn't show

- The thresholds were mine and set with room: each prediction asks for less than the 700 showed. Q5 passes with its
  interval reaching below the threshold.
- The swaps are open loop: after the changed answer, both sides' later answers are the logged ones, chosen for the
  game as it really went. "Unresolved" (141 of 739) means the original result did not happen in the logged time, not
  that the loser would have won.
- Q3 compares Sol and Opus against Sonnet and GLM only. Q4 is a count of who won, not a cause: the script test of
  5 Nov (`results/2026-11-05-duel-habit`) stays the causal estimate (the habit is worth about 5 frames).
- One game, one duel prompt, seven models.

## Files

- `tools/unseen_run.py` (the runner; re-uses `results/2026-11-04-duel-diagnosis/tools/diagnose.py` unchanged),
  `tools/unseen_report.py`, `tools/unseen.sbatch` (the cluster job).
- `outputs/diag_new.jsonl` (770 rows), `outputs/prefix_new.jsonl` (739 rows), `outputs/unseen_report.txt`,
  `outputs/unseen_run.log`.
