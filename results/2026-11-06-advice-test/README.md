# The real-time advice test (2026-11-06)

The author's reason for tuning the prompt: "we need to make sure any bad performance is not because of our prompt". All seven models score below a tank that stands and fires, and the real-time rules speak against doing that. So: does that advice lower their scores? The plan, with its reading fixed before any game: `research_notes/analysis_plan_advice_test_2026-11-06.md`.

Author's yes to the wording, then "yes" to the sample and the other games, and "yes, run batch 2" after the permission system blocked the first launch (all 6 Nov).

## Result (`comparison.md`, from `tools/compare_advice.py`)

**Haiku and Luna only: removing the advice didn't change kills.** Pooled, no advice minus current: +0.16 kills (95% by map -0.83 to +1.10), p 0.78, on 35 maps a model. By the rule fixed in advance: the advice isn't a main cause of the gap to the tank, for these two.

| Model | Kills, current | Kills, no advice | Difference (95% by map) | Gun off, current, no advice | Cells from start |
|---|---|---|---|---|---|
| Claude Haiku 5.5 | 3.54 | 3.31 | -0.23 (-1.80 to +1.31) | 63%, 64% | 3.2, 2.4 |
| gpt-6-luna | 4.43 | 4.97 | +0.54 (-0.83 to +1.86) | 15%, 15% | 4.3, 3.6 |

- **Behaviour:** position moved as the plan defines it: 0.81 cells closer to the start (-1.38 to -0.23). The gun didn't: +0.2 points (-6.1 to +6.8).
- **Predictions written before the games:** Haiku's gun off less and more kills: wrong on both. Luna changes little: right. Sol can't be judged yet.
- **So:** rule 5 isn't what keeps Haiku's gun off. Nothing here says why it holds fire.

## A first repeat of model games

The current version repeats Table 6's games on the same 35 maps. Means hold: Haiku 3.17 then 3.54 (+0.37, -1.20 to +1.86), Luna 4.43 then 4.43 (0.00, -1.97 to +1.74). Single maps don't: rank correlation of kills over maps +0.24 and +0.40, and the same kills on 5 of 35 maps each. It's a partial repeat: a different day, Luna's rules cached, Haiku on a different account's key.

## Limits

- Two models. Sol, the largest real-time fall, hasn't played. Opus hasn't.
- One play per version per map. About 2-3 kills can be detected for one model.
- The upper end, +1.10, would still be about a quarter of these models' kills. "Isn't a main cause of the gap to the tank" is the claim, not "no effect".
- Rule 3 and the hints stay in both versions.

## What was played

| Batch | Games | Projected | Spent | Emergency stop |
|---|---|---|---|---|
| Sample: maps 1, 15, both versions | 8 | about $0.10 | about $0.06 | $0.80 |
| The other 33 maps, both versions | 132 | about $0.80 | about $0.84 | $2.80 |

**About $0.90 in all:** Haiku about $0.59 (Anthropic API, the project's key), Luna about $0.31 (AWS credits), counting answers that arrived after a game ended. One sweep passed its own estimate by a cent ($0.153 against $0.15); it played on, as the rule says. Rules cached: Haiku 6.8 M tokens read against 24,000 written; Luna 1.2 M against 8,000. The real-time batch API isn't an option. About 4.5 minutes for 132 games, 33 at once a model. 7 of Luna's 292 answers in the second batch were delayed by a retried request; none of Haiku's. 0 unusable answers, 0 answers early by more than 0.1 s.

**Checks:** every log has the right version's rules, matches Table 6's settings apart from caching, and replays exactly: 140 of 140, twice (`tools/check_arms.py`, and in the analysis). Swapped versions, missing games and a repeated batch are all caught; shown in the free dry runs (`jobs/`). 168 tests passed on the code before the last tool fixes, which touched no game code.

## Free work that shaped the plan (exploratory)

- `true-play/`: what the tanks really did, frame by frame, 805 games.
- `what-if/`: the same answers with the gun on, or never driving.
- `lanes/`: which way the never-moving tank fires.

## Files

`comparison.md`; `tools/`; `logs/` (140 logs with prompts); `sweeps/`; `reports/`; `jobs/`, with the job script and logs of the dry runs and paid runs. Code at commit 90ad74e, in a new code folder on Duke with the same engine build and SDK versions as the last paid games.
