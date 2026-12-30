# What delay alone costs in real time, with no model

Scripts that read only what a model reads, on Table 6's 35 games (every map x variation 6). Each answer is held back a fixed time. 490 games, no model.

| Script | Turn mode | 0.25 s | 0.5 s | 1 s | 2 s | 4 s | 8 s | 16 s |
|---|---|---|---|---|---|---|---|---|
| Never-moving tank, kills a game | 9.49 | 9.86 | 9.49 | 10.14 | 10.80 | 10.40 | 10.20 | 8.37 |
| wins of 35 | 1 | 3 | 2 | 5 | 6 | 5 | 3 | 3 |
| eagle lost of 35 | 25 | 19 | 22 | 18 | 21 | 18 | 24 | 26 |
| Careful hint follower, kills a game | 11.49 | 7.31 | 6.54 | 4.89 | 4.06 | 5.66 | 5.63 | 5.97 |
| wins of 35 | 4 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| eagle lost of 35 | 7 | 4 | 6 | 9 | 15 | 11 | 15 | 20 |

## Each model against the careful script at the nearest delay

Paired by map; model minus script; 95% interval resamples the maps; exact sign-flip; Holm over these tests. The script was tuned on turn-mode text.

| Model and effort | Seconds an answer | Script's delay | Model's kills | Script's kills | Difference (95% interval) | p | Holm |
|---|---|---|---|---|---|---|---|
| Claude Opus 5.5, medium | 7.5 | 8 s | 6.17 | 5.63 | +0.54 (-1.66 to +2.71) | 0.655 | 1.000 |
| gpt-6.1-sol, medium | 3.8 | 4 s | 3.74 | 5.66 | -1.91 (-3.23 to -0.66) | 0.008 | 0.070 |
| gpt-6-luna, medium | 15.5 | 16 s | 4.43 | 5.97 | -1.54 (-3.43 to +0.43) | 0.138 | 0.688 |
| Claude Haiku 5.5, medium | 3.4 | 4 s | 3.17 | 5.66 | -2.49 (-3.89 to -0.97) | 0.002 | 0.024 |
| Claude Sonnet 5.5, medium | 1.7 | 2 s | 5.06 | 4.06 | +1.00 (-0.26 to +2.23) | 0.147 | 0.688 |
| GLM 5 (open weights), none set | 1.6 | 2 s | 2.26 | 4.06 | -1.80 (-3.09 to -0.57) | 0.010 | 0.078 |
| TypeSafe Jev 1.14, none | 0.2 | 0.25 s | 5.43 | 7.31 | -1.89 (-3.26 to -0.51) | 0.012 | 0.086 |
| Claude Opus 5.5, low | 2.3 | 2 s | 4.23 | 4.06 | +0.17 (-1.49 to +1.86) | 0.872 | 1.000 |
| gpt-6.1-sol, low | 3.1 | 4 s | 4.74 | 5.66 | -0.91 (-2.49 to +0.57) | 0.275 | 0.825 |
| gpt-6-luna, low | 3.5 | 4 s | 2.74 | 5.66 | -2.91 (-4.17 to -1.71) | 0.000 | 0.000 |
| Claude Haiku 5.5, low | 1.1 | 1 s | 3.54 | 4.89 | -1.34 (-2.69 to +0.06) | 0.072 | 0.429 |

## Check: which rule does the careful script use?

Share of answers by the script's own rule name.

- **Turn mode** (4012 answers): Turret. 46.3%, Firing spot. 21.8%, Clear shot. 14.8%, Right now. 10.5%, Power-up. 5.9%, Dodge. 0.8%
- **Real time, 0.25 s** (5785 answers): Turret. 49.9%, Firing spot. 21.7%, Clear shot. 16.4%, Power-up. 7.4%, Right now. 4.6%
- **Real time, 2 s** (674 answers): Turret. 53.3%, Firing spot. 17.5%, Clear shot. 15.3%, Right now. 7.9%, Power-up. 6.1%
- **Real time, 16 s** (109 answers): Turret. 64.2%, Firing spot. 12.8%, Clear shot. 10.1%, Power-up. 6.4%, Right now. 6.4%
