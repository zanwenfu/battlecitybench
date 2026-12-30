# Board reading (written by tools/final_reading.py)

100 questions, the same for every model (plan: research_notes/analysis_plan_reading_2026-11-08.md). An unusable answer counts as wrong. 95% ranges resample questions.

## R1, each model

| Model | First hit (chance 16%) | Drive (chance 50%) | Unusable | Cost |
|---|---|---|---|---|
| Opus | 98% (94% to 100%) reads | 100% (100% to 100%) reads | 0 | $1.391 |
| Sol | 92% (84% to 98%) reads | 100% (100% to 100%) reads | 0 | $0.374 |
| Sonnet | 78% (66% to 88%) reads | 78% (66% to 88%) reads | 8 | $2.074 |
| Haiku | 88% (78% to 96%) reads | 98% (94% to 100%) reads | 0 | $0.051 |
| Luna | 76% (64% to 88%) reads | 90% (82% to 98%) reads | 0 | $0.034 |
| GLM | 34% (22% to 48%) reads | 56% (42% to 70%) | 0 | $0.478 |
| Jev | 54% (40% to 68%) reads | 58% (44% to 72%) | 0 | $0.019 |

## R2, reading beside the loss without hints (exploratory: 7 models, no test)

| Model | First hit | Drive | Kills a game lost without hints |
|---|---|---|---|
| Opus | 98% | 100% | +0.35 |
| Sol | 92% | 100% | +0.29 |
| Haiku | 88% | 98% | +2.08 |
| Sonnet | 78% | 78% | +3.03 |
| Luna | 76% | 90% | +0.94 |
| Jev | 54% | 58% | +1.55 |
| GLM | 34% | 56% | +6.67 |

## R3, first-hit questions split (exploratory)

| Model | An enemy | Brick | Steel or edge | Facing that way already | Needs a turn |
|---|---|---|---|---|---|
| Opus | 94% of 17 | 100% of 17 | 100% of 16 | 83% of 6 | 100% of 44 |
| Sol | 100% of 17 | 82% of 17 | 94% of 16 | 100% of 6 | 91% of 44 |
| Sonnet | 71% of 17 | 82% of 17 | 81% of 16 | 83% of 6 | 77% of 44 |
| Haiku | 76% of 17 | 94% of 17 | 94% of 16 | 83% of 6 | 89% of 44 |
| Luna | 76% of 17 | 65% of 17 | 88% of 16 | 100% of 6 | 73% of 44 |
| GLM | 24% of 17 | 71% of 17 | 6% of 16 | 67% of 6 | 30% of 44 |
| Jev | 53% of 17 | 82% of 17 | 25% of 16 | 50% of 6 | 55% of 44 |
