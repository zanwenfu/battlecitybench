# The hint study, frontier models: Opus 5.5 and gpt-6.1-sol without the engine hints (2026-11-05)

Author's yes, 2026-11-05 ~1:50 am ET, to the cache test and to batches A and B "as long as it would minimize our cost", with
"make sure all claude models go to the anthropic api key i provided with you instead of aws". This continues
`results/2026-11-04-hints-off` (Haiku and gpt-6-luna) for the paper's discussion point: the models know Battle City
(`results/2026-11-04-knowledge-quiz`); how much do the hints help them play it?

## What was played

- **Prompt 1.2-nohints**, exactly as in the cheap models' study (every game's rules checked against
  `results/2026-11-04-hints-off/prompts/rules-without-hints.txt`; no hint header in any of the 8,743 turns).
- **Players, with their v1.2 games' settings:** Claude Opus 5.5 (medium effort, no output cap) on the Anthropic API,
  Taste's Anthropic organization, workspace battle-city (never AWS: the author's rule); gpt-6.1-sol (medium effort, 2,048-token
  output cap) on Amazon Bedrock, AWS credits, with the rules cached (below). 30 frames an answer, 180 s.
- **Games:** the 12 core maps (1, 10, 12, 13, 15, 17, 20, 25, 28, 29, 30, 34) x variations 6-8, 36 games each, paired
  with each model's own v1.2 games (Table 1). Code b52a08c (the cluster's code24).

| Batch | Games | Projected | Spent | Emergency stop | Notes |
|---|---|---|---|---|---|
| Cache test | 2 x 17 calls on real turns | under $0.10 | $0.08 | $0.095 | gpt-6-luna first, then gpt-6.1-sol |
| 0, free | 2 stand-in games per model on the cluster, no key; 2 against a local stand-in for Bedrock | $0 | $0 | - | right version and settings logged, cache marks sent, replays exact |
| A, sample | maps 1 and 15, variation 6: 2 Opus + 2 gpt-6.1-sol | $6-8 | $5.29 | $12 + $4 | read game by game before B |
| B | the other 34 + 34 | about $96 | $91.13 | $160 (Opus) + $32 (Sol) | all at once (34 seats each), 24 minutes, 9.8 GB of memory |

**$96.50 in all:** the games $96.42, Opus $81.40 (Anthropic) and gpt-6.1-sol $15.03 (AWS credits), and the test $0.08
(AWS credits). One
sweep passed its share of the projection by $0.12 (reported, not stopped; Opus's whole projection was about $80). Every
game played to its end and every log replays exactly (on the cluster). 0 unusable answers, 0 retried requests, 0 answers
cut by an output cap in 8,743. Taste was told before and after.

## Caching on Bedrock (tested 2026-11-05; `cache-test/`)

Bedrock's default for GPT-5.6 and later bills every request's whole input as a 30-minute cache write (1.25 x input) that
no later turn can read, because each turn differs. With one explicit mark at the end of the rules
(`prompt_cache_breakpoint`, `prompt_cache_options: {mode: explicit}`, a steady `prompt_cache_key`), the first request
writes the 3,107 rules tokens once and every later one reads them: 13 of 13 on each model, also four at once; the input
count is unchanged (the same turn sent both ways: 3,887 tokens). In the games: cache reads on every gpt-6.1-sol answer but each sweep's first, and
$0.0036 an answer against $0.011 with hints (a third: the rules read at 95% off, and no write charge on the rest).
`--cache-rules` (openai provider) turns it on; the player now logs Bedrock's cache writes, so costs match the bill. A
sweep now starts its first game alone until its first answer, so the others read the cache instead of each writing it.

## Results (`comparison.md`, `behaviour.md`; from `tools/` and `results/2026-11-04-hints-off/tools/compare.py`)

Paired on the same 36 games each; difference = without minus with hints; 95% CI resamples the 12 maps; exact sign-flip on
per-map sums; Holm over these 8 tests (all 1.000).

| | Opus with hints | Opus without | Difference (95% CI); p | gpt-6.1-sol with hints | without | Difference (95% CI); p |
|---|---|---|---|---|---|---|
| Kills a game | 17.22 | 16.83 | -0.39 (-2.25 to +1.64); 0.697 | 16.86 | 15.81 | -1.06 (-2.72 to +0.50); 0.259 |
| Wins (of 36) | 23 | 17 | -0.17 a game (-0.36 to +0.00); 0.188 | 18 | 16 | -0.06 (-0.25 to +0.14); 0.797 |
| Eagle lost (of 36) | 2 | 2 | 0 | 0 | 0 | 0 |
| Lives lost a game | 1.89 | 2.14 | +0.25 (-0.11 to +0.64); 0.289 | 2.11 | 2.25 | +0.14 (-0.39 to +0.61); 0.676 |

All four models on the same 36 games (`results/paper/tables.md`, Table 8):

| | Kills, with -> without | Wins | Eagle lost | Output tokens an answer | Seconds an answer |
|---|---|---|---|---|---|
| Claude Haiku 5.5 | 12.06 -> 9.53 | 6 -> 0 | 3 -> 15 | 561 -> 639 | 3.9 -> 4.1 |
| gpt-6-luna | 11.92 -> 10.97 | 7 -> 3 | 1 -> 4 | 585 -> 947 | 7.4 -> 13.8 |
| gpt-6.1-sol | 16.86 -> 15.81 | 18 -> 16 | 0 -> 0 | 124 -> 167 | 3.4 -> 6.0 |
| Claude Opus 5.5 | 17.22 -> 16.83 | 23 -> 17 | 2 -> 2 | 405 -> 598 | 5.8 -> 7.7 |

Without hints, against the scripts with no model on the same 36 games: Opus 16.83 kills against the turret's 11.33
(+5.50, +3.44 to +7.69, p 0.001) and the careful hint follower's 13.14 (+3.69, p <0.001); gpt-6.1-sol 15.81 (+4.47 and
+2.67, p 0.015 and 0.010).

What it shows:
- **On these 36 games the fall in kills can't be told from chance.** (An earlier wording here, "play nearly as well", was withdrawn on 5 Nov: nothing here tests equality, and kills are capped.) Kills fall by 0.4 (Opus) and 1.1 (gpt-6.1-sol) of 20; the eagle is lost no more often; they stand still about as often (Opus 25% -> 29% of answers, Sol 11% ->
  12%). Both still beat both scripts clearly, where Haiku and gpt-6-luna without hints don't beat the turret.
- **What the hints save them is thinking:** Opus writes 48% more per answer and takes 33% longer; gpt-6.1-sol 35% more and
  76% longer (the same pattern as gpt-6-luna).
- **Wins fall for every model** (all four: 54 -> 36 of 144 games), though no single model's fall is clear on 36 games;
  Opus's (23 -> 17) is the largest, CI -0.36 to 0.00 a game.
- **The wording to use (the author's, 2026-11-05 ~9:10 pm ET):** "Haiku's defence collapses without hints. For the other three, the fall in kills can't be told apart from chance or from each other. Wins fall across all four, and all write more per answer." The study can't detect a loss smaller than about 2.3 kills a game for Opus and 2.7 for gpt-6.1-sol. "Hints matter most for weaker models" isn't supported: weak minus strong -1.01 kills (-3.00 to +0.99, p 0.37).

## Caveats

- 12 core maps only (36 games a model), against 35 maps (105 games) for the cheap models. The cross-model table above uses
  the same 36 games for all four.
- The v1.2 games were played on 2 Nov with the code of then; single-player play is unchanged since (every old log replays
  exactly with today's code).
- One play of each game per prompt; run-to-run noise (parked item 4) isn't measured.
- The replay check of these 72 logs ran twice on the cluster (`verify_log`, 0 problems; `validation.json`), not on the laptop.
- **Checked against Amazon's own counters (CloudWatch, 2026-11-05 1:45 pm ET; model global.openai.gpt-6.1-sol, 1:00-4:00 am
  ET):** 4,160 calls (the 4,143 answers and the test's 17), 12,903,371 tokens read, 20,096 written, 3,424,875 plain input,
  690,994 output. At the bill's unit prices that is $15.10, the logged cost to the cent ($15.03 + the test's $0.08). In
  Bedrock's default mode the same calls would have cost about $47.80. The dollar lines for these hours hadn't reached Cost
  Explorer yet (it covered up to about 10 pm ET on 4 Nov: its 5.55M write tokens that day are 1,030 calls by another session,
  in default mode, before these games).

## Files

- `per-game/hints-off-frontier.jsonl`: the 72 games, one line each (same format as the cheap models' file).
- `logs/hints-off-frontier.tar.xz`: the 72 logs with prompts, and the sweeps' text reports. `sweeps/nf-*.json`: manifests.
- `validation.json` (every log replayed from the archive, `tools/validate.py`). `comparison.md`, `behaviour.md`;
  `tools/per_game.py`, `tools/behaviour.py` (the comparison is
  `results/2026-11-04-hints-off/tools/compare.py`, which now takes all four models; its output for the cheap models is
  unchanged byte for byte).
- `jobs/nohints2.sbatch` and the two job logs. `cache-test/`: the test script, its 34 recorded answers, and the local
  stand-in for Bedrock used in the free run.

Re-run on the cluster (code24 = b52a08c):
- `sbatch jobs/nohints2.sbatch a 1,15 6 2 2 5 12 2 4`
- `sbatch jobs/nohints2.sbatch b 10,12,13,17,20,25,28,29,30,34 6-8 30 30 70.6 141 14.1 28 1,15 7-8 4 9.4 19 1.9 4`

Compare: `python results/2026-11-04-hints-off/tools/compare.py results/2026-11-05-hints-off-frontier/per-game/hints-off-frontier.jsonl`.
