# The hint study re-tested (the same 36 games for all four models)

Without hints minus with hints. Intervals resample the 12 maps. No model was called.

## 1. Can a small loss be ruled out?

A loss is ruled out at a margin when the whole 90% interval stays above minus that margin (the usual equivalence test). The margins are stated here, not chosen in advance, so read them as a description.

| Model | Kills, difference | 90% interval | Within 1 kill? | Within 2 kills? | Within 3 kills? |
|---|---|---|---|---|---|
| Opus | -0.39 | -1.94 to +1.28 | no | yes | yes |
| Sol | -1.06 | -2.44 to +0.25 | no | no | yes |
| Luna | -0.94 | -2.64 to +0.72 | no | no | yes |
| Haiku | -2.53 | -4.83 to -0.14 | no | no | no |

## 2. Does the effect differ between models?

| Comparison | Measure | Difference | 95% interval | Exact p |
|---|---|---|---|---|
| Weak (Haiku, Luna) minus strong (Opus, Sol) | kills | -1.01 | -3.00 to +0.99 | 0.365 |
| Weak (Haiku, Luna) minus strong (Opus, Sol) | wins | -0.03 | -0.24 to +0.17 | 0.883 |
| Weak (Haiku, Luna) minus strong (Opus, Sol) | eagle lost | +0.21 | +0.10 to +0.32 | 0.012 |
| Haiku minus the other three | kills | -1.73 | -4.21 to +0.84 | 0.229 |
| Haiku minus the other three | wins | -0.06 | -0.29 to +0.15 | 0.695 |
| Haiku minus the other three | eagle lost | +0.31 | +0.11 to +0.50 | 0.020 |
| Luna minus Sol | kills | +0.11 | -2.11 to +2.42 | 0.947 |
| Luna minus Sol | wins | -0.06 | -0.31 to +0.17 | 0.844 |
| Luna minus Sol | eagle lost | +0.08 | -0.06 to +0.25 | 0.500 |

## 3. Does the 20-kill cap hide anything?

| Model | Games at 20 kills, with | without | Won under both prompts | Seconds to win, with | without |
|---|---|---|---|---|---|
| Opus | 20 | 17 | 13 | 68.4 | 69.3 |
| Sol | 17 | 15 | 9 | 65.2 | 64.4 |
| Luna | 5 | 3 | 2 | 74.5 | 64.3 |
| Haiku | 6 | 0 | 0 | - | - |

## 4. All four together

- **kills:** -1.229 a game (95% interval -2.528 to +0.132), exact p 0.108.
- **wins:** -0.125 a game (95% interval -0.243 to -0.014), exact p 0.086.
- **eagle lost:** +0.104 a game (95% interval +0.069 to +0.146), exact p 0.002.
