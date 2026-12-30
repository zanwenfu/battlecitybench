# The hint study, cheap models: v1.2 without the engine-computed hints (2026-11-04 to 05)

> **Correction, 7 Dec 2026:** "The frontier models are the next question" is done: Opus and Sol, over 105 games each, show no measurable loss without hints (-0.35 and -0.29 kills a game), while Sonnet, GLM and Jev lose clearly; the Haiku and Luna numbers here stand; see paper/draft.md section 18.

Author's yes, 2026-11-04 ~9:40 pm ET, to the no-hints prompt and batches 0-2 ("let's de-risk a bit by running on the cheap
models first"); after reading the prompts in full, "yes i think the prompts look good. yes to batch 3" (2026-11-05
~12:35 am ET). This serves the paper's discussion point (not its main topic): the models know Battle City
(`results/2026-11-04-knowledge-quiz`) yet may play it badly without the hints; how much do the hints help?
(`research_notes/paper_positioning_2026-11-04.md`).

## What was played

- **Prompt 1.2-nohints** (code c2c56aa; `python/battle_city_bench/llm/prompt.py`, `build_rules_without_hints`):
  - **Left out of every turn:** the six engine-computed hints: RIGHT NOW, LINES OF FIRE, DRIVING, WHERE TO SHOOT FROM,
    DANGER and the power-up routes.
  - **Kept from v1.2, word for word:** everything else, i.e. the full map, every tank's position, facing, type and hp,
    the bullets, the power-ups and what lies under them, the eagle and its wall, the stage so far, and the last turns
    and plan.
  - **Rules:** v1.2's, with the five descriptions of those sections removed and the seven places the advice names them
    reworded. A test rebuilds the text from v1.2 to prove nothing else differs (PromptNoHintsTest; broken on purpose: a
    leaked DANGER description fails it).
  - The locked v1.2 is untouched.
- **Players:** Claude Haiku 5.5 (Taste's Anthropic organization) and gpt-6-luna (AWS credits), with their v1.2 games'
  settings: medium effort, 30 frames an answer, 180 s, gpt-6-luna's 4,096-token output cap.
- **Games:** all 105 Table 1 games (maps 1-35 x variations 6-8) for each model, paired with its own v1.2 games on the same
  map and variation. First the 12 core maps (1, 10, 12, 13, 15, 17, 20, 25, 28, 29, 30, 34), read before going on; then
  the other 23. The cluster's code copy was code23.

| Batch | Games | Projected | Spent | Emergency stop | Notes |
|---|---|---|---|---|---|
| 0, free | stand-in games on the cluster and the laptop, including all 23 later maps x 3 | $0 | $0 | - | right version logged, no hint section in any turn, replays exact |
| 1, sample | maps 1 and 15, variation 6: 2 Haiku + 2 gpt-6-luna | $0.28 | $0.31 | $1 | read game by game: no answer names a removed section |
| 2 | the other 34 + 34 of the core maps | $5.27 | $4.96 | $13.20 | all at once (34 gpt-6-luna seats); job time limit raised to 4 h so no long game could be cut |
| 3 | the other 23 maps: 69 + 69 | $10.08 | $10.02 | $20.16 | all at once (69 seats each), 47 minutes; 18.3 GB of memory |

**$15.29 in all:** Haiku $6.61 (Taste's Anthropic organization), gpt-6-luna $8.69 (AWS credits). Every game played to
its end, and every log replays exactly (on the cluster and on the laptop). 1 unusable answer in about 22,800; 0 retried
requests. Taste was told before and after each.

## Results (`comparison.md` and `behaviour.md`, from `tools/`)

Paired on the same 105 games each. The difference is no-hints minus hints. The 95% CI resamples the 35 maps; the test is
an exact sign-flip on per-map sums; Holm is over these 8 tests.

| | Haiku with hints | Haiku without | Difference (95% CI); p; Holm | gpt-6-luna with hints | gpt-6-luna without | Difference (95% CI); p; Holm |
|---|---|---|---|---|---|---|
| Kills a game | 10.43 | 8.35 | -2.08 (-3.48 to -0.68); worse on 25 of 35 maps; 0.008; 0.059 | 10.24 | 9.30 | -0.94 (-2.26 to +0.37); 0.187; 0.749 |
| Wins (of 105) | 11 | 4 | -0.07 a game (-0.16 to +0.01); 0.250; 0.750 | 18 | 10 | -0.08 (-0.15 to -0.01); 0.076; 0.381 |
| Eagle lost (of 105) | 16 | 43 | +0.26 a game (+0.15 to +0.35); worse on 24 maps, better on 2; <0.001; <0.001 | 7 | 13 | +0.06 (-0.03 to +0.15); 0.316; 0.750 |
| Lives lost a game | 2.62 | 2.30 | -0.31 (-0.52 to -0.10); 0.012; 0.071 | 2.65 | 2.72 | +0.08 (-0.10 to +0.28); 0.511; 0.750 |

Haiku's eagle result repeats on the 23 maps played after the first 12 had been read: +0.22 a game, 13 -> 28, p 0.005.

How the play changed (all answers of the same 105 games):

| | Standing still | Standing still, not firing | Output tokens an answer | Seconds an answer |
|---|---|---|---|---|
| Haiku, with hints | 37% | 28% | 578 | 4.0 |
| Haiku, without | 78% | 62% | 670 | 4.3 |
| gpt-6-luna, with hints | 13% | 2% | 606 | 7.6 |
| gpt-6-luna, without | 18% | 2% | 973 | 13.4 |

Against the scripts with no model, on the same games:

| Without hints | Against | Kills a game | Script's | Difference (95% CI); p | Wins | Script's |
|---|---|---|---|---|---|---|
| Haiku | Turret (never moves, fires up) | 8.35 | 9.25 | -0.90 (-2.25 to +0.52); 0.224 | 4 | 9 |
| gpt-6-luna | Turret | 9.30 | 9.25 | +0.05 (-1.92 to +1.92); 0.970 | 10 | 9 |
| Haiku | Careful hint follower | 8.35 | 11.06 | -2.70 (-3.85 to -1.57); <0.001 | 4 | 12 |
| gpt-6-luna | Careful hint follower | 9.30 | 11.06 | -1.76 (-2.89 to -0.60); 0.006 | 10 | 12 |

What it shows:
- **Without hints, neither model is better than a tank that never moves.** Both know the rules (55-59 of 60 on the quiz).
- **Haiku collapses into waiting:** it stands still in 78% of its answers (37% with hints), mostly without firing, and
  the enemies reach the eagle: lost in 43 of 105 games against 16. This is the one result that stands firmly after
  correction, and it repeats on the later maps. It loses fewer lives because it hides, not because it plays well.
- **gpt-6-luna plays about the same way either way,** with fewer wins (18 -> 10) and kills (-0.9) that the tests can't
  separate from chance. But it writes 61% more per answer and takes 76% longer. For it the hints save thinking more
  than they change the score.
- **The caveat for the paper's story:** the hints' gain here is modest, not huge: about 2 and 1 kills of 20. With hints
  these two are also hard to separate from the turret (`results/2026-11-04-statistics`). So the hints don't lift them
  from bad to good. Whether hints matter a lot where models play well is the frontier models' question: Opus and
  gpt-6.1-sol reach 15.7 and 15.4 kills with hints, and have not played without them.

## Caveats

- The v1.2 games were played on 1-2 Nov with the code of then; single-player play is unchanged since (every old log
  replays exactly with today's code).
- Only the cheap models so far; the frontier models (Opus, gpt-6.1-sol) are the next question (author: cheap first).
- "Without hints" removes the engine's help with seeing the board, not knowledge of the rules: the rules text and the
  play advice stay. Some plain read-outs also stay (each enemy's position relative to you, the eagle's wall report, the
  enemies still to come, what lies under a power-up); the author read the prompts in full and kept them.
- The no-hints games are compared with one play of each hinted game; run-to-run noise (parked item 4) isn't measured.

## Files

- `validation.json`: every log replayed from the archive (0 problems; results/2026-11-05-hints-off-frontier/tools/validate.py).
- `per-game/hints-off.jsonl`: the 210 games, one line per game (model, map, variation, result, kills, lives lost, score, game seconds,
  answers, unusable answers, cost, log).
- `logs/hints-off.tar.xz`: the 210 logs with prompts, and the sweeps' text reports.
- `sweeps/nh-*.json`: the manifests. `comparison.md`, `behaviour.md`; `tools/compare.py`, `tools/behaviour.py`.
- `jobs/nohints.sbatch` and the three job logs.
- `prompts/`: both versions in full, the rules and one real turn (Haiku's hinted game on map 1, variation 6, turn 45; all
  134 of that game's turns re-created from the engine match the logged prompts character for character), and their diffs.

Re-run on the cluster:
- `sbatch jobs/nohints.sbatch s 1,15 6 2 0.12 0.40 0.16 0.60`
- then `sbatch jobs/nohints.sbatch c 10,12,13,17,20,25,28,29,30,34 6-8 30 1.89 5.10 2.76 8.10 1,15 7-8`
- then `sbatch -c 20 --mem=28G jobs/nohints.sbatch d 2-9,11,14,16,18,19,21-24,26,27,31-33,35 6-8 69 4.42 8.84 5.66 11.32`

Compare: `python results/2026-11-04-hints-off/tools/compare.py results/2026-11-04-hints-off/per-game/hints-off.jsonl`.
