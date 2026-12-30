# Real time at low effort against medium: the same 35 games (every map x variation 6)

Paired by map; low minus medium; 95% interval resamples the 35 maps; exact sign-flip on per-map differences; Holm over the 4 kill tests.

| Model | Kills, medium | Kills, low | Difference (95% interval) | p | Holm | Wins, medium | Wins, low | Eagle lost, medium | low | Out of lives, medium | low | Seconds an answer, medium | low | Answers a game, medium | low | Thinking text, low | Cost, low |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| Claude Opus 5.5 | 6.17 | 4.23 | -1.94 (-3.46 to -0.49) | 0.019 | 0.075 | 0 | 0 | 17 | 14 | 18 | 21 | 7.5 | 2.3 | 6.4 | 17.1 | 8% | $7.76 |
| gpt-6.1-sol | 3.74 | 4.74 | +1.00 (-0.20 to +2.20) | 0.135 | 0.361 | 0 | 0 | 11 | 8 | 24 | 27 | 3.8 | 3.1 | 9.1 | 12.3 | 0% | $2.01 |
| gpt-6-luna | 4.43 | 2.74 | -1.69 (-3.77 to +0.20) | 0.120 | 0.361 | 2 | 0 | 17 | 17 | 16 | 18 | 15.5 | 3.5 | 2.5 | 9.4 | 0% | $0.14 |
| Claude Haiku 5.5 | 3.17 | 3.54 | +0.37 (-1.11 to +1.86) | 0.663 | 0.663 | 0 | 0 | 16 | 15 | 19 | 20 | 3.4 | 1.1 | 12.5 | 39.8 | 2% | $0.47 |

## Against the never-moving tank (9.5 kills on these games, in turn mode)

| Model at low effort | Kills | Difference (95% interval) | p |
|---|---|---|---|
| Claude Opus 5.5 | 4.23 | -5.26 (-7.34 to -3.11) | 0.0000 |
| gpt-6.1-sol | 4.74 | -4.74 (-6.63 to -2.86) | 0.0000 |
| gpt-6-luna | 2.74 | -6.74 (-8.43 to -5.09) | 0.0000 |
| Claude Haiku 5.5 | 3.54 | -5.94 (-7.94 to -3.86) | 0.0000 |

Unusable answers: Claude Opus 5.5 1, gpt-6.1-sol 0, gpt-6-luna 0, Claude Haiku 5.5 0; retried requests: Claude Opus 5.5 0, gpt-6.1-sol 0, gpt-6-luna 0, Claude Haiku 5.5 0.

