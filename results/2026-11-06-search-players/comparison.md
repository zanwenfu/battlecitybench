# The search players against everyone else

The same 105 games: every map x variations 6-8, turn mode, one answer per 30 frames, 180 s. The settings were fixed on variations 1-3 before these games were played. Each search game went through the normal harness and its replay check. "The same games" means the same maps and starting seeds: once two players' answers differ, their dice differ too, so pairs are by map.

| Player | Kills / game (95% by map) | Wins | Win rate (95% by map) | Eagle lost | Lives lost / game | Median s to win |
|---|---|---|---|---|---|---|
| Search that sees the future | 20.0 (20.0-20.0) | 105 | 100% (100-100%) | 0 | 0.03 | 62.6 |
| Search that knows the enemies' plans | 17.5 (16.2-18.5) | 71 | 68% (55-79%) | 16 | 1.32 | 71.3 |
| Claude Opus 5.5 | 15.7 (14.3-17.0) | 54 | 51% (40-63%) | 5 | 2.04 | 69.7 |
| gpt-6.1-sol | 15.4 (14.2-16.7) | 49 | 47% (37-56%) | 5 | 2.09 | 66.8 |
| Search, no enemy plans | 15.3 (13.7-16.8) | 46 | 44% (31-56%) | 32 | 1.69 | 71.2 |
| Built-in game AI | 15.1 (13.9-16.2) | 41 | 39% (28-50%) | 11 | 2.27 | 74.1 |
| Hint follower, careful (baseline) | 11.1 (9.7-12.4) | 12 | 11% (5-19%) | 20 | 2.57 | 82.0 |
| Claude Sonnet 5.5 | 10.5 (9.1-12.0) | 8 | 8% (2-14%) | 16 | 2.61 | 71.6 |
| Claude Haiku 5.5 | 10.4 (9.1-11.8) | 11 | 10% (3-20%) | 16 | 2.62 | 84.2 |
| gpt-6-luna | 10.2 (8.6-11.9) | 18 | 17% (10-26%) | 7 | 2.65 | 76.5 |
| Hint follower, stays home (baseline) | 9.3 (8.0-10.6) | 3 | 3% (0-7%) | 41 | 2.27 | 81.1 |
| Hint follower, literal (baseline) | 9.3 (8.1-10.5) | 4 | 4% (1-8%) | 15 | 2.78 | 79.8 |
| Turret (baseline) | 9.2 (7.6-10.9) | 9 | 9% (3-16%) | 64 | 1.64 | 89.3 |
| GLM 5 (open weights) | 8.7 (7.2-10.2) | 4 | 4% (1-8%) | 24 | 2.58 | 76.3 |
| TypeSafe Jev 1.14 | 4.7 (3.7-5.7) | 1 | 1% (0-3%) | 11 | 2.79 | 71.5 |
| Built-in game AI at the models' pace (baseline) | 3.4 (2.8-4.1) | 0 | 0% (0-0%) | 7 | 2.97 | - |
| Random moves (baseline) | 0.3 (0.2-0.5) | 0 | 0% (0-0%) | 97 | 0.63 | - |
| Standing still (baseline) | 0.0 (0.0-0.0) | 0 | 0% (0-0%) | 48 | 2.16 | - |

## Each player against the search without enemy plans, paired

Player minus search; p is exact, uncorrected.

| Player | Kills / game (95% by map), p | Wins / game (95% by map), p | Eagle lost / game (95% by map), p |
|---|---|---|---|
| Claude Opus 5.5 | +0.36 (-0.62 to +1.55), 0.5733 | +0.08 (-0.02 to +0.18), 0.2069 | -0.26 (-0.37 to -0.15), under 0.0001 |
| gpt-6.1-sol | +0.12 (-1.16 to +1.46), 0.8647 | +0.03 (-0.10 to +0.16), 0.7747 | -0.26 (-0.35 to -0.16), under 0.0001 |
| Built-in game AI | -0.26 (-1.53 to +1.16), 0.7304 | -0.05 (-0.18 to +0.09), 0.5754 | -0.20 (-0.32 to -0.07), 0.0095 |
| gpt-6-luna | -5.09 (-6.36 to -3.82), under 0.0001 | -0.27 (-0.35 to -0.18), under 0.0001 | -0.24 (-0.35 to -0.13), 0.0003 |
| Claude Haiku 5.5 | -4.90 (-6.15 to -3.62), under 0.0001 | -0.33 (-0.46 to -0.21), under 0.0001 | -0.15 (-0.27 to -0.04), 0.0239 |
| Claude Sonnet 5.5 | -4.79 (-6.26 to -3.27), under 0.0001 | -0.36 (-0.49 to -0.24), under 0.0001 | -0.15 (-0.29 to -0.03), 0.0385 |
| GLM 5 (open weights) | -6.66 (-7.83 to -5.49), under 0.0001 | -0.40 (-0.52 to -0.28), under 0.0001 | -0.08 (-0.23 to +0.08), 0.3954 |
| TypeSafe Jev 1.14 | -10.66 (-11.90 to -9.38), under 0.0001 | -0.43 (-0.55 to -0.30), under 0.0001 | -0.20 (-0.32 to -0.09), 0.0048 |
| Hint follower, careful (baseline) | -4.27 (-5.57 to -2.95), under 0.0001 | -0.32 (-0.46 to -0.20), under 0.0001 | -0.11 (-0.24 to +0.01), 0.1123 |
| Turret (baseline) | -6.08 (-7.88 to -4.24), under 0.0001 | -0.35 (-0.49 to -0.23), under 0.0001 | +0.30 (+0.17 to +0.44), 0.0003 |

## Maps 5-35 only (the prompt was developed on maps 1-4)

| Player | Kills / game | Wins |
|---|---|---|
| Search that knows the enemies' plans | 17.2 | 60/93 |
| Search, no enemy plans | 14.7 | 35/93 |
| Claude Opus 5.5 | 15.3 | 44/93 |
| gpt-6.1-sol | 15.2 | 40/93 |
| Hint follower, careful (baseline) | 10.6 | 8/93 |

## Are the hard maps the same?

Rank correlation of kills by map (35 maps).

| | Opus | Sol | Careful script |
|---|---|---|---|
| Search, no enemy plans | +0.73 | +0.50 | +0.64 |
| Search that knows the enemies' plans | +0.50 | +0.70 | +0.21 |
| Search that sees the future | -0.24 | -0.23 | -0.08 |

## 210 fresh games (every map x variations 20-25) against the careful script

Search, no enemy plans: 15.01 kills, 90 wins, eagle lost 49. Careful script: 11.10, 30, 42. Differences: kills +3.91 (+2.72 to +5.18), p under 0.0001; wins a game +0.286 (+0.200 to +0.376), p under 0.0001; eagle lost a game +0.033 (-0.057 to +0.129), p 0.5579.

## What computing buys: the same 105 games at more futures

Each answer tries all 50 answers against this many random futures, looking 6 answers ahead: 9,000 simulated frames an answer per future. None of these settings was chosen on these games: the sizes were set in advance and each was run once. 20 futures is the locked setting; the other rows came after it. Model minus search, paired by map; Holm over these 20 tests.

| Knows | Futures | Simulated frames an answer | Kills / game (95% by map) | Wins | Eagle lost | Lives lost / game | CPU s an answer | Opus minus it (95% by map), Holm | Sol minus it (95% by map), Holm |
|---|---|---|---|---|---|---|---|---|---|
| No enemy plans | 1 | 9,000 | 8.47 (7.2-9.7) | 2 | 31 | 2.49 | 0.27 | +7.22 (+6.21 to +8.30), under 0.0001 | +6.98 (+5.87 to +8.06), under 0.0001 |
| No enemy plans | 3 | 27,000 | 11.14 (9.5-12.8) | 19 | 34 | 2.18 | 0.66 | +4.54 (+3.36 to +5.76), under 0.0001 | +4.30 (+3.01 to +5.72), under 0.0001 |
| No enemy plans | 5 | 45,000 | 14.43 (12.8-15.9) | 31 | 19 | 2.17 | 1.05 | +1.26 (-0.03 to +2.59), 0.5905 | +1.02 (-0.41 to +2.48), 1.0000 |
| No enemy plans | 12 | 108,000 | 13.86 (12.3-15.3) | 31 | 31 | 1.97 | 2.42 | +1.83 (+0.74 to +2.94), 0.0416 | +1.59 (+0.38 to +2.80), 0.1640 |
| No enemy plans | 20 | 180,000 | 15.32 (13.7-16.8) | 46 | 32 | 1.69 | 3.59 | +0.36 (-0.62 to +1.55), 1.0000 | +0.12 (-1.16 to +1.46), 1.0000 |
| No enemy plans | 50 | 450,000 | 16.09 (14.6-17.4) | 55 | 28 | 1.44 | 9.14 | -0.40 (-1.40 to +0.68), 1.0000 | -0.64 (-2.05 to +0.81), 1.0000 |
| No enemy plans | 100 | 900,000 | 16.45 (15.0-17.8) | 62 | 24 | 1.43 | 17.57 | -0.76 (-1.88 to +0.43), 1.0000 | -1.00 (-2.34 to +0.35), 1.0000 |
| Rules text only | 20 | 180,000 | 12.68 (11.1-14.2) | 24 | 24 | 2.26 | 2.90 | +3.01 (+1.86 to +4.15), 0.0003 | +2.77 (+1.29 to +4.26), 0.0144 |
| Rules text only | 50 | 450,000 | 13.53 (12.0-15.0) | 34 | 25 | 2.07 | 7.07 | +2.15 (+1.10 to +3.26), 0.0084 | +1.91 (+0.47 to +3.29), 0.1507 |
| Rules text only | 100 | 900,000 | 14.22 (12.7-15.6) | 34 | 27 | 2.06 | 36.15 | +1.47 (+0.42 to +2.62), 0.1507 | +1.23 (+0.07 to +2.44), 0.4875 |

Rank correlation of futures with kills over the seven no-plans rows: +0.96. The curve isn't smooth (5 futures above 12), which shows the noise in 105 games.
From 20 to 100 futures: kills +1.12 (+0.21 to +2.11), p 0.0310, wins a game +0.15 (+0.05 to +0.27), p 0.0174, eagle lost a game -0.08 (-0.19 to +0.04), p 0.2716.

## What knowledge buys

"Rules text only" replaces each enemy in the copies with a brain written from the rules text alone (`DescribedBrain` in `tools/game.ts`; its numbers were set once before any game), and redraws spawn timers, spawn columns and gun cooldowns the text doesn't show. It keeps the perfect physics and the sub-cell bricks, and the order of the enemies to come, which the text shows. It is one reading of the text, not the only one.

| Step | Kills / game | Wins | Eagle lost | Gain over the step before (95% by map), p |
|---|---|---|---|---|
| Rules text only, 20 futures | 12.68 | 24 | 24 | - |
| Enemy code, timers and cooldowns as well, 20 futures | 15.32 | 46 | 32 | +2.65 (+1.50 to +3.74), under 0.0001 |
| The enemies' current plans as well, 5 futures, 8 ahead | 17.47 | 71 | 16 | +2.14 (+1.11 to +3.24), 0.0004 |
| The game's dice as well, width 30 | 19.99 | 105 | 0 | +2.52 (+1.46 to +3.78), under 0.0001 |

On the 210 fresh games: rules text only 12.92 kills, 56 wins, eagle lost 57. The enemy code and timers are worth +2.10 (+0.98 to +3.21), p 0.0010. Against the careful script +1.81 (+0.34 to +3.27), p 0.0208. On practice games (variations 1-3): 13.14 kills, 32 wins.

Each player against the rules-text search at 20 futures, paired by map; Holm over each column:

| Player | Kills / game (95% by map), Holm | Wins / game (95% by map), Holm | Eagle lost / game (95% by map), Holm |
|---|---|---|---|
| Claude Opus 5.5 | +3.01 (+1.86 to +4.15), 0.0002 | +0.29 (+0.19 to +0.39), under 0.0001 | -0.18 (-0.28 to -0.10), 0.0036 |
| gpt-6.1-sol | +2.77 (+1.29 to +4.26), 0.0044 | +0.24 (+0.13 to +0.34), 0.0017 | -0.18 (-0.28 to -0.10), 0.0054 |
| Built-in game AI | +2.39 (+1.26 to +3.60), 0.0026 | +0.16 (+0.05 to +0.28), 0.0538 | -0.12 (-0.24 to -0.01), 0.2916 |
| gpt-6-luna | -2.44 (-3.78 to -1.18), 0.0033 | -0.06 (-0.14 to +0.02), 0.2682 | -0.16 (-0.27 to -0.07), 0.0512 |
| Claude Haiku 5.5 | -2.25 (-3.52 to -1.02), 0.0044 | -0.12 (-0.22 to -0.03), 0.0749 | -0.08 (-0.17 to +0.01), 0.6183 |
| Claude Sonnet 5.5 | -2.14 (-3.46 to -0.92), 0.0045 | -0.15 (-0.25 to -0.07), 0.0234 | -0.08 (-0.17 to +0.02), 0.6183 |
| GLM 5 (open weights) | -4.01 (-5.21 to -2.83), under 0.0001 | -0.19 (-0.29 to -0.10), 0.0043 | +0.00 (-0.11 to +0.12), 1.0000 |
| TypeSafe Jev 1.14 | -8.01 (-9.31 to -6.73), under 0.0001 | -0.22 (-0.31 to -0.12), 0.0005 | -0.12 (-0.23 to -0.02), 0.2377 |
| Hint follower, careful (baseline) | -1.62 (-2.73 to -0.57), 0.0052 | -0.11 (-0.19 to -0.05), 0.0234 | -0.04 (-0.14 to +0.07), 1.0000 |
| Turret (baseline) | -3.43 (-5.23 to -1.58), 0.0044 | -0.14 (-0.25 to -0.04), 0.0749 | +0.38 (+0.27 to +0.50), under 0.0001 |

## How close is "level"?

Two one-sided tests at 5% amount to the 90% range lying inside a chosen bound. No bound was fixed before these games were seen, so nothing here is a planned test of equivalence. A bound of 1 kill is 5% of the cap; the smallest difference 35 maps can detect is about 1.5-1.9 kills.

| Pair | Difference | 90% by map | Smallest bound it fits | Inside 1 kill? | Inside 2 kills? |
|---|---|---|---|---|---|
| Opus, search at 20 futures | +0.36 | -0.49 to +1.33 | 1.33 | no | yes |
| Sol, search at 20 futures | +0.12 | -0.96 to +1.21 | 1.21 | no | yes |
| Opus, search at 50 futures | -0.40 | -1.26 to +0.50 | 1.26 | no | yes |
| Sol, search at 50 futures | -0.64 | -1.82 to +0.56 | 1.82 | no | yes |
| Opus, Sol | +0.24 | -0.87 to +1.34 | 1.34 | no | yes |
| Opus, built-in AI | +0.62 | -0.18 to +1.40 | 1.40 | no | yes |
| Luna, careful script | -0.82 | -1.90 to +0.19 | 1.90 | no | yes |
| Haiku, careful script | -0.63 | -1.60 to +0.32 | 1.60 | no | yes |
| Sonnet, careful script | -0.52 | -1.44 to +0.36 | 1.44 | no | yes |
| Luna, tank | +0.99 | -0.54 to +2.40 | 2.40 | no | no |
| Haiku, tank | +1.18 | -0.27 to +2.58 | 2.58 | no | no |
| Sonnet, tank | +1.29 | -0.11 to +2.62 | 2.62 | no | no |

## Real time: each answer held back a fixed time

The same 35 games (every map x variation 6). The search's thinking costs no game time: the delay is the only cost, as for the scripts. Its games ran on a game clock, the scripts' on the wall clock.

| Player | 0.25 s | 0.5 s | 1 s | 2 s | 4 s | 8 s | 16 s |
|---|---|---|---|---|---|---|---|
| Search, no enemy plans, kills / game | 12.54 | 15.11 | 12.86 | 9.83 | 8.06 | 7.66 | 8.63 |
| Search, no enemy plans, wins | 10 | 16 | 8 | 2 | 1 | 3 | 1 |
| Search, no enemy plans, eagle lost | 15 | 7 | 10 | 12 | 19 | 17 | 25 |
| Never-moving tank, kills / game | 9.86 | 9.49 | 10.14 | 10.80 | 10.40 | 10.20 | 8.37 |
| Careful script, kills / game | 7.31 | 6.54 | 4.89 | 4.06 | 5.66 | 5.63 | 5.97 |

The search without enemy plans against the never-moving tank at the same delay, paired by map; Holm over these seven:

| Delay | Kills / game (95% by map) | p | Holm |
|---|---|---|---|
| 0.25 s | +2.69 (+0.29 to +5.11) | 0.0401 | 0.1223 |
| 0.5 s | +5.63 (+3.03 to +8.23) | 0.0003 | 0.0020 |
| 1 s | +2.71 (+0.46 to +5.03) | 0.0305 | 0.1223 |
| 2 s | -0.97 (-3.31 to +1.31) | 0.4346 | 0.8691 |
| 4 s | -2.34 (-4.29 to -0.43) | 0.0245 | 0.1223 |
| 8 s | -2.54 (-4.26 to -0.71) | 0.0106 | 0.0636 |
| 16 s | +0.26 (-1.26 to +1.80) | 0.7736 | 0.8691 |

Each model against the search without enemy plans at the delay nearest its own answer time, paired by map; model minus search; Holm over these tests:

| Model and effort | Seconds an answer | Search's delay | Model's kills | Search's kills | Difference (95% by map) | p | Holm |
|---|---|---|---|---|---|---|---|
| Claude Opus 5.5, medium | 7.5 | 8 s | 6.17 | 7.66 | -1.49 (-4.06 to +1.00) | 0.2804 | 0.2804 |
| gpt-6.1-sol, medium | 3.8 | 4 s | 3.74 | 8.06 | -4.31 (-5.86 to -2.83) | under 0.0001 | under 0.0001 |
| gpt-6-luna, medium | 15.5 | 16 s | 4.43 | 8.63 | -4.20 (-6.34 to -1.94) | 0.0009 | 0.0019 |
| Claude Haiku 5.5, medium | 3.4 | 4 s | 3.17 | 8.06 | -4.89 (-6.60 to -3.26) | under 0.0001 | under 0.0001 |
| Claude Sonnet 5.5, medium | 1.7 | 2 s | 5.06 | 9.83 | -4.77 (-6.29 to -3.20) | under 0.0001 | under 0.0001 |
| GLM 5 (open weights), none set | 1.6 | 2 s | 2.26 | 9.83 | -7.57 (-9.46 to -5.77) | under 0.0001 | under 0.0001 |
| TypeSafe Jev 1.14, none | 0.2 | 0.25 s | 5.43 | 12.54 | -7.11 (-9.14 to -5.03) | under 0.0001 | under 0.0001 |
| Claude Opus 5.5, low | 2.3 | 2 s | 4.23 | 9.83 | -5.60 (-7.29 to -3.91) | under 0.0001 | under 0.0001 |
| gpt-6.1-sol, low | 3.1 | 4 s | 4.74 | 8.06 | -3.31 (-5.06 to -1.63) | 0.0006 | 0.0019 |
| gpt-6-luna, low | 3.5 | 4 s | 2.74 | 8.06 | -5.31 (-6.83 to -3.83) | under 0.0001 | under 0.0001 |
| Claude Haiku 5.5, low | 1.1 | 1 s | 3.54 | 12.86 | -9.31 (-11.46 to -7.14) | under 0.0001 | under 0.0001 |

Each model against the never-moving tank at the delay nearest its own answer time, paired by map; Holm over these tests:

| Model and effort | Tank's delay | Model's kills | Tank's kills | Difference (95% by map) | Holm |
|---|---|---|---|---|---|
| Claude Opus 5.5, medium | 8 s | 6.17 | 10.20 | -4.03 (-6.34 to -1.74) | 0.0040 |
| gpt-6.1-sol, medium | 4 s | 3.74 | 10.40 | -6.66 (-8.49 to -4.83) | under 0.0001 |
| gpt-6-luna, medium | 16 s | 4.43 | 8.37 | -3.94 (-6.31 to -1.49) | 0.0040 |
| Claude Haiku 5.5, medium | 4 s | 3.17 | 10.40 | -7.23 (-9.29 to -5.17) | under 0.0001 |
| Claude Sonnet 5.5, medium | 2 s | 5.06 | 10.80 | -5.74 (-7.91 to -3.57) | under 0.0001 |
| GLM 5 (open weights), none set | 2 s | 2.26 | 10.80 | -8.54 (-10.83 to -6.29) | under 0.0001 |
| TypeSafe Jev 1.14, none | 0.25 s | 5.43 | 9.86 | -4.43 (-6.17 to -2.66) | 0.0001 |
| Claude Opus 5.5, low | 2 s | 4.23 | 10.80 | -6.57 (-8.97 to -4.17) | under 0.0001 |
| gpt-6.1-sol, low | 4 s | 4.74 | 10.40 | -5.66 (-7.57 to -3.77) | under 0.0001 |
| gpt-6-luna, low | 4 s | 2.74 | 10.40 | -7.66 (-9.51 to -5.77) | under 0.0001 |
| Claude Haiku 5.5, low | 1 s | 3.54 | 10.14 | -6.60 (-8.66 to -4.54) | under 0.0001 |

Rank correlation of turn-mode kills (these 35 games) with real-time kills, the seven models at their main setting: +0.27.

The fall from turn mode on these 35 games, on two scales (exploratory; the two scales disagree, so neither is a finding). Share kept is real-time kills over turn-mode kills. The low-effort rows start from the medium-effort turn games, so they mix effort with delay. The search can always stand and fire, worth about 10 kills, so its fall has a floor.

| Model and effort | Model, turn to real time | Search, turn to that delay | Fall minus search's fall, kills (95% by map), Holm | Model's share kept over search's (95% by map) |
|---|---|---|---|---|
| Claude Opus 5.5, medium | 15.71 to 6.17 | 15.09 to 7.66 | -2.11 (-5.17 to +0.89), 0.9456 | 0.77 (0.52-1.13) |
| gpt-6.1-sol, medium | 15.57 to 3.74 | 15.09 to 8.06 | -4.80 (-6.91 to -2.66), 0.0017 | 0.45 (0.33-0.58) |
| gpt-6-luna, medium | 11.74 to 4.43 | 15.09 to 8.63 | -0.86 (-3.80 to +2.23), 1.0000 | 0.66 (0.39-1.01) |
| Claude Haiku 5.5, medium | 10.34 to 3.17 | 15.09 to 8.06 | -0.14 (-2.20 to +2.00), 1.0000 | 0.57 (0.39-0.80) |
| Claude Sonnet 5.5, medium | 10.34 to 5.06 | 15.09 to 9.83 | -0.03 (-2.40 to +2.29), 1.0000 | 0.75 (0.58-0.97) |
| GLM 5 (open weights), none set | 8.31 to 2.26 | 15.09 to 9.83 | -0.80 (-3.26 to +1.80), 1.0000 | 0.42 (0.28-0.61) |
| TypeSafe Jev 1.14, none | 5.40 to 5.43 | 15.09 to 12.54 | +2.57 (+0.11 to +5.26), 0.4483 | 1.21 (0.90-1.74) |
| Claude Opus 5.5, low | 15.71 to 4.23 | 15.09 to 9.83 | -6.23 (-9.06 to -3.34), 0.0013 | 0.41 (0.29-0.57) |
| gpt-6.1-sol, low | 15.57 to 4.74 | 15.09 to 8.06 | -3.80 (-5.89 to -1.77), 0.0120 | 0.57 (0.44-0.73) |
| gpt-6-luna, low | 11.74 to 2.74 | 15.09 to 8.06 | -1.97 (-4.11 to +0.26), 0.5901 | 0.44 (0.31-0.59) |
| Claude Haiku 5.5, low | 10.34 to 3.54 | 15.09 to 12.86 | -4.57 (-6.94 to -2.11), 0.0100 | 0.40 (0.27-0.57) |

## Real time with thinking limited to what the delay allows

The search above spends 3-17 times the thinking its delay allows, for free. Here it gets 50,000 simulated frames for each second of delay, which is what one cluster core delivered (43,000-59,000 measured), so up to 1 s a longer delay buys more futures; from 1 s up it stays at 5 and buys a longer look-ahead. The same 35 games. "Rules text only" is the search of the section above. "Aim" is a plain script: stand, face the nearest enemy, fire unless that line reaches your own eagle; it reads the game state, not the text. Its first version lost the eagle 8 of 8 practice games, so the eagle rule was added, once, before these games.

| Player | 0.25 s | 0.5 s | 1 s | 2 s | 4 s | 8 s | 16 s |
|---|---|---|---|---|---|---|---|
| Limited search, futures an answer | 1 | 2 | 5 | 5 | 5 | 5 | 5 |
| Search, no enemy plans, free thinking, kills / game | 12.54 | 15.11 | 12.86 | 9.83 | 8.06 | 7.66 | 8.63 |
| Search, no enemy plans, free thinking, wins | 10 | 16 | 8 | 2 | 1 | 3 | 1 |
| Search, no enemy plans, free thinking, eagle lost | 15 | 7 | 10 | 12 | 19 | 17 | 25 |
| Search, no enemy plans, limited, kills / game | 6.31 | 9.51 | 11.91 | 8.54 | 7.23 | 8.94 | 7.40 |
| Search, no enemy plans, limited, wins | 0 | 3 | 6 | 1 | 1 | 3 | 1 |
| Search, no enemy plans, limited, eagle lost | 8 | 6 | 12 | 11 | 14 | 14 | 19 |
| Search, rules text only, limited, kills / game | 5.40 | 5.97 | 7.09 | 4.26 | 5.80 | 5.49 | 6.17 |
| Search, rules text only, limited, wins | 0 | 1 | 1 | 0 | 0 | 0 | 0 |
| Search, rules text only, limited, eagle lost | 11 | 11 | 7 | 9 | 18 | 16 | 21 |
| Aim script, kills / game | 11.00 | 9.66 | 9.57 | 7.91 | 8.20 | 6.11 | 7.17 |
| Aim script, wins | 4 | 4 | 2 | 1 | 1 | 0 | 2 |
| Aim script, eagle lost | 17 | 25 | 19 | 18 | 17 | 22 | 22 |
| Never-moving tank, kills / game | 9.86 | 9.49 | 10.14 | 10.80 | 10.40 | 10.20 | 8.37 |

Against the never-moving tank at the same delay, paired by map; Holm over each column's seven:

| Delay | Limited search minus tank (95% by map), Holm | Rules-text search minus tank (95% by map), Holm | Aim script minus tank (95% by map), Holm |
|---|---|---|---|
| 0.25 s | -3.54 (-5.54 to -1.54), 0.0103 | -4.46 (-6.60 to -2.29), 0.0015 | +1.14 (-0.54 to +2.94), 0.6849 |
| 0.5 s | +0.03 (-2.34 to +2.34), 1.0000 | -3.51 (-5.71 to -1.40), 0.0100 | +0.17 (-1.37 to +1.71), 1.0000 |
| 1 s | +1.77 (-0.40 to +4.03), 0.5675 | -3.06 (-5.69 to -0.40), 0.0422 | -0.57 (-2.26 to +1.11), 1.0000 |
| 2 s | -2.26 (-4.60 to +0.03), 0.3389 | -6.54 (-8.80 to -4.29), under 0.0001 | -2.89 (-4.83 to -1.14), 0.0123 |
| 4 s | -3.17 (-4.91 to -1.46), 0.0077 | -4.60 (-6.54 to -2.66), 0.0004 | -2.20 (-3.57 to -0.94), 0.0088 |
| 8 s | -1.26 (-3.40 to +0.97), 0.8513 | -4.71 (-6.46 to -3.03), under 0.0001 | -4.09 (-5.91 to -2.34), 0.0007 |
| 16 s | -0.97 (-2.89 to +0.97), 0.8513 | -2.20 (-4.06 to -0.49), 0.0422 | -1.20 (-2.00 to -0.51), 0.0110 |

## Each model against a search held to that model's own delays

Each search game takes the delays of the model's game on that map, answer by answer, repeating them if its game runs longer, and is limited to the thinking those delays allow. Like the model, it isn't told the next delay: it plans for the mean of its last three, as the model's text says. Model minus search, paired by map; Holm over each comparison's eleven.

| Model and effort | Model's kills | Search, no enemy plans | Model minus it (95% by map), Holm | Search, rules text only | Model minus it (95% by map), Holm | 90% range against rules text | Smallest bound |
|---|---|---|---|---|---|---|---|
| Claude Opus 5.5, medium | 6.17 | 6.29 | -0.11 (-1.80 to +1.57), 0.9231 | 4.63 | +1.54 (-0.37 to +3.37), 1.0000 | -0.06 to +3.11 | 3.11 |
| gpt-6.1-sol, medium | 3.74 | 4.97 | -1.23 (-2.80 to +0.17), 0.5167 | 4.17 | -0.43 (-1.31 to +0.46), 1.0000 | -1.17 to +0.31 | 1.17 |
| gpt-6-luna, medium | 4.43 | 3.34 | +1.09 (-0.86 to +3.11), 0.6338 | 3.89 | +0.54 (-1.49 to +2.71), 1.0000 | -1.17 to +2.31 | 2.31 |
| Claude Haiku 5.5, medium | 3.17 | 6.66 | -3.49 (-5.20 to -1.86), 0.0011 | 4.17 | -1.00 (-2.49 to +0.54), 1.0000 | -2.23 to +0.29 | 2.23 |
| Claude Sonnet 5.5, medium | 5.06 | 8.77 | -3.71 (-5.80 to -1.71), 0.0060 | 5.09 | -0.03 (-1.29 to +1.23), 1.0000 | -1.09 to +1.03 | 1.09 |
| GLM 5 (open weights), none set | 2.26 | 7.11 | -4.86 (-6.80 to -3.06), under 0.0001 | 4.91 | -2.66 (-3.97 to -1.46), 0.0012 | -3.74 to -1.63 | 3.74 |
| TypeSafe Jev 1.14, none | 5.43 | 6.49 | -1.06 (-2.46 to +0.34), 0.5167 | 5.23 | +0.20 (-1.34 to +1.74), 1.0000 | -1.11 to +1.46 | 1.46 |
| Claude Opus 5.5, low | 4.23 | 7.97 | -3.74 (-5.46 to -2.09), 0.0010 | 4.63 | -0.40 (-1.74 to +0.97), 1.0000 | -1.54 to +0.77 | 1.54 |
| gpt-6.1-sol, low | 4.74 | 6.94 | -2.20 (-3.74 to -0.80), 0.0351 | 4.09 | +0.66 (-0.49 to +1.83), 1.0000 | -0.31 to +1.66 | 1.66 |
| gpt-6-luna, low | 2.74 | 6.46 | -3.71 (-4.83 to -2.63), under 0.0001 | 4.49 | -1.74 (-2.80 to -0.69), 0.0409 | -2.63 to -0.83 | 2.63 |
| Claude Haiku 5.5, low | 3.54 | 7.51 | -3.97 (-5.31 to -2.63), under 0.0001 | 4.51 | -0.97 (-2.20 to +0.31), 1.0000 | -2.00 to +0.11 | 2.00 |

Over the eleven settings, mean kills: models 4.14, search without enemy plans 6.59, rules-text search 4.53. Wins of 385: search without enemy plans 6, rules-text search 0. Eagle lost: 168, 150.
Rank correlation over the eleven settings of a model's kills with those of the search on its delays: -0.10; with the rules-text search: +0.23.

The same searches against the never-moving tank at the delay nearest that model's, paired by map; Holm over each column's eleven:

| On the delays of | Tank's delay | Tank's kills | No enemy plans minus tank (95% by map), Holm | Rules text only minus tank (95% by map), Holm |
|---|---|---|---|---|
| Claude Opus 5.5, medium | 8 s | 10.20 | -3.91 (-5.69 to -2.20), 0.0008 | -5.57 (-7.49 to -3.77), under 0.0001 |
| gpt-6.1-sol, medium | 4 s | 10.40 | -5.43 (-7.60 to -3.26), 0.0003 | -6.23 (-7.94 to -4.54), under 0.0001 |
| gpt-6-luna, medium | 16 s | 8.37 | -5.03 (-6.86 to -3.34), under 0.0001 | -4.49 (-6.60 to -2.57), 0.0002 |
| Claude Haiku 5.5, medium | 4 s | 10.40 | -3.74 (-5.86 to -1.71), 0.0071 | -6.23 (-8.57 to -3.91), under 0.0001 |
| Claude Sonnet 5.5, medium | 2 s | 10.80 | -2.03 (-4.26 to +0.46), 0.1117 | -5.71 (-8.03 to -3.31), 0.0002 |
| GLM 5 (open weights), none set | 2 s | 10.80 | -3.69 (-5.94 to -1.37), 0.0160 | -5.89 (-8.06 to -3.66), under 0.0001 |
| TypeSafe Jev 1.14, none | 0.25 s | 9.86 | -3.37 (-5.09 to -1.69), 0.0043 | -4.63 (-6.69 to -2.60), 0.0002 |
| Claude Opus 5.5, low | 2 s | 10.80 | -2.83 (-5.14 to -0.63), 0.0552 | -6.17 (-8.69 to -3.66), 0.0001 |
| gpt-6.1-sol, low | 4 s | 10.40 | -3.46 (-5.57 to -1.26), 0.0180 | -6.31 (-8.43 to -4.23), under 0.0001 |
| gpt-6-luna, low | 4 s | 10.40 | -3.94 (-5.86 to -2.06), 0.0021 | -5.91 (-7.97 to -3.89), under 0.0001 |
| Claude Haiku 5.5, low | 1 s | 10.14 | -2.63 (-4.63 to -0.63), 0.0552 | -5.63 (-7.77 to -3.49), 0.0001 |

What a varying delay costs (exploratory): the search on a model's delays minus the same search at the nearest fixed delay, which it knows exactly. The means differ a little too.

| On the delays of | Fixed delay | Its kills at the fixed delay | Its kills on the model's delays | Difference (95% by map), p |
|---|---|---|---|---|
| Claude Opus 5.5, medium | 8 s | 8.94 | 6.29 | -2.66 (-4.83 to -0.60), 0.0197 |
| gpt-6.1-sol, medium | 4 s | 7.23 | 4.97 | -2.26 (-3.80 to -0.74), 0.0082 |
| gpt-6-luna, medium | 16 s | 7.40 | 3.34 | -4.06 (-6.03 to -2.23), 0.0001 |
| Claude Haiku 5.5, medium | 4 s | 7.23 | 6.66 | -0.57 (-2.46 to +1.31), 0.5884 |
| Claude Sonnet 5.5, medium | 2 s | 8.54 | 8.77 | +0.23 (-1.66 to +2.23), 0.8472 |
| GLM 5 (open weights), none set | 2 s | 8.54 | 7.11 | -1.43 (-3.09 to +0.23), 0.1098 |
| TypeSafe Jev 1.14, none | 0.25 s | 6.31 | 6.49 | +0.17 (-1.40 to +1.71), 0.8603 |
| Claude Opus 5.5, low | 2 s | 8.54 | 7.97 | -0.57 (-1.89 to +0.74), 0.4356 |
| gpt-6.1-sol, low | 4 s | 7.23 | 6.94 | -0.29 (-2.23 to +1.60), 0.7974 |
| gpt-6-luna, low | 4 s | 7.23 | 6.46 | -0.77 (-2.49 to +0.86), 0.3972 |
| Claude Haiku 5.5, low | 1 s | 11.91 | 7.51 | -4.40 (-6.40 to -2.43), 0.0002 |

The same delays with thinking left free (20 futures an answer, whatever the delay), so one cluster core isn't the limit. Holm over each column's eleven:

| Model and effort | Model's kills | Tank | No enemy plans, free | Model minus it (95% by map), Holm | It minus tank (95% by map), Holm | Rules text only, free | Model minus it (95% by map), Holm | It minus tank (95% by map), Holm |
|---|---|---|---|---|---|---|---|---|
| Claude Opus 5.5, medium | 6.17 | 10.20 | 7.97 | -1.80 (-3.63 to -0.03), 0.1351 | -2.23 (-4.23 to -0.29), 0.1450 | 4.91 | +1.26 (-0.54 to +3.03), 0.9407 | -5.29 (-7.23 to -3.46), under 0.0001 |
| gpt-6.1-sol, medium | 3.74 | 10.40 | 6.97 | -3.23 (-4.66 to -1.71), 0.0008 | -3.43 (-5.60 to -1.40), 0.0280 | 4.40 | -0.66 (-1.83 to +0.57), 1.0000 | -6.00 (-7.97 to -4.06), under 0.0001 |
| gpt-6-luna, medium | 4.43 | 8.37 | 3.94 | +0.49 (-1.29 to +2.31), 0.6312 | -4.43 (-6.11 to -2.89), under 0.0001 | 3.74 | +0.69 (-1.17 to +2.63), 1.0000 | -4.63 (-6.77 to -2.46), 0.0011 |
| Claude Haiku 5.5, medium | 3.17 | 10.40 | 7.97 | -4.80 (-6.37 to -3.23), under 0.0001 | -2.43 (-4.31 to -0.51), 0.1257 | 5.69 | -2.51 (-4.17 to -0.91), 0.0398 | -4.71 (-6.69 to -2.83), 0.0002 |
| Claude Sonnet 5.5, medium | 5.06 | 10.80 | 9.09 | -4.03 (-5.66 to -2.43), 0.0002 | -1.71 (-4.06 to +0.69), 0.3593 | 6.23 | -1.17 (-2.54 to +0.17), 0.6856 | -4.57 (-6.83 to -2.34), 0.0012 |
| GLM 5 (open weights), none set | 2.26 | 10.80 | 8.17 | -5.91 (-7.77 to -4.23), under 0.0001 | -2.63 (-4.57 to -0.54), 0.1257 | 5.77 | -3.51 (-4.63 to -2.49), under 0.0001 | -5.03 (-7.43 to -2.60), 0.0012 |
| TypeSafe Jev 1.14, none | 5.43 | 9.86 | 11.94 | -6.51 (-8.46 to -4.63), under 0.0001 | +2.09 (+0.11 to +4.06), 0.1520 | 9.29 | -3.86 (-6.17 to -1.57), 0.0215 | -0.57 (-2.83 to +1.74), 0.6452 |
| Claude Opus 5.5, low | 4.23 | 10.80 | 8.34 | -4.11 (-5.97 to -2.29), 0.0008 | -2.46 (-4.34 to -0.63), 0.1257 | 4.89 | -0.66 (-1.89 to +0.54), 1.0000 | -5.91 (-8.20 to -3.60), 0.0001 |
| gpt-6.1-sol, low | 4.74 | 10.40 | 8.11 | -3.37 (-5.11 to -1.69), 0.0020 | -2.29 (-4.26 to -0.34), 0.1424 | 4.66 | +0.09 (-0.97 to +1.20), 1.0000 | -5.74 (-7.69 to -3.86), under 0.0001 |
| gpt-6-luna, low | 2.74 | 10.40 | 7.37 | -4.63 (-6.54 to -2.83), 0.0001 | -3.03 (-4.97 to -1.09), 0.0405 | 5.03 | -2.29 (-3.63 to -1.00), 0.0197 | -5.37 (-7.34 to -3.34), under 0.0001 |
| Claude Haiku 5.5, low | 3.54 | 10.14 | 9.77 | -6.23 (-8.49 to -3.89), 0.0001 | -0.37 (-3.14 to +2.37), 0.8091 | 6.49 | -2.94 (-4.46 to -1.40), 0.0080 | -3.66 (-5.80 to -1.49), 0.0057 |

Over the eleven settings, mean kills: models 4.14; rules text only, limited 4.53, free 5.55; no enemy plans, limited 6.59, free 8.15. Rank correlation of a model's kills with the free search's on its delays: +0.22.

Each model against the aim script at the delay nearest its own answer time, paired by map; Holm over the eleven. The aim script wasn't played on the models' own delays:

| Model and effort | Aim's delay | Aim's kills | Model's kills | Model minus aim (95% by map), Holm |
|---|---|---|---|---|
| Claude Opus 5.5, medium | 8 s | 6.11 | 6.17 | +0.06 (-1.71 to +1.89), 0.9758 |
| gpt-6.1-sol, medium | 4 s | 8.20 | 3.74 | -4.46 (-6.29 to -2.60), 0.0003 |
| gpt-6-luna, medium | 16 s | 7.17 | 4.43 | -2.74 (-5.11 to -0.37), 0.0687 |
| Claude Haiku 5.5, medium | 4 s | 8.20 | 3.17 | -5.03 (-7.06 to -2.94), 0.0003 |
| Claude Sonnet 5.5, medium | 2 s | 7.91 | 5.06 | -2.86 (-4.51 to -1.26), 0.0062 |
| GLM 5 (open weights), none set | 2 s | 7.91 | 2.26 | -5.66 (-7.37 to -4.00), under 0.0001 |
| TypeSafe Jev 1.14, none | 0.25 s | 11.00 | 5.43 | -5.57 (-7.54 to -3.71), under 0.0001 |
| Claude Opus 5.5, low | 2 s | 7.91 | 4.23 | -3.69 (-5.63 to -1.71), 0.0052 |
| gpt-6.1-sol, low | 4 s | 8.20 | 4.74 | -3.46 (-5.40 to -1.57), 0.0062 |
| gpt-6-luna, low | 4 s | 8.20 | 2.74 | -5.46 (-6.97 to -3.91), under 0.0001 |
| Claude Haiku 5.5, low | 1 s | 9.57 | 3.54 | -6.03 (-7.49 to -4.60), under 0.0001 |

Seconds an answer against kills, rank correlation: +0.07 over the eleven settings, +0.14 over the main seven (few points: only about 0.62 or more would be clear on 11, about 0.79 on 7, and the settings aren't independent). The search's own kills against those delays: -0.73.

The top models' lead over the rules-text search, turn mode (105 games, 20 futures) against real time (their own delays, limited), paired by map:

| Model | Lead in turn mode | Lead in real time | Change (95% by map), p |
|---|---|---|---|
| Claude Opus 5.5 | +3.01 | +1.54 | -1.47 (-3.63 to +0.70), 0.2167 |
| gpt-6.1-sol | +2.77 | -0.43 | -3.20 (-4.93 to -1.50), 0.0013 |

## How much a real-time score moves

The tank and the careful script played all 35 games again at every delay, on the wall clock (one repeat of the three the review asked for: it shows more repeats add nothing). Same kills on how many of the 35 games, and kills in each play.

| Script | 0.25 s | 0.5 s | 1 s | 2 s | 4 s | 8 s | 16 s |
|---|---|---|---|---|---|---|---|
| Never-moving tank | 35 of 35; 9.86, 9.86 | 35 of 35; 9.49, 9.49 | 35 of 35; 10.14, 10.14 | 35 of 35; 10.80, 10.80 | 35 of 35; 10.40, 10.40 | 35 of 35; 10.20, 10.20 | 35 of 35; 8.37, 8.37 |
| Careful script | 31 of 35; 7.31, 7.89 | 33 of 35; 6.54, 6.69 | 34 of 35; 4.89, 4.91 | 32 of 35; 4.06, 4.09 | 35 of 35; 5.66, 5.66 | 35 of 35; 5.63, 5.63 | 35 of 35; 5.97, 5.97 |

So the same seeds and the same answers give nearly the same game: this repeat says almost nothing about chance. The swing that matters comes from the seeds, which is what the next table measures.

Kills a game on each of variations 6, 7 and 8 (35 games each):

| Player | 0.25 s | 0.5 s | 1 s | 2 s | 4 s | 8 s | 16 s |
|---|---|---|---|---|---|---|---|
| Never-moving tank | 9.9 / 9.6 / 10.5 | 9.5 / 10.3 / 10.5 | 10.1 / 10.7 / 9.8 | 10.8 / 10.2 / 9.7 | 10.4 / 9.9 / 10.3 | 10.2 / 9.8 / 9.8 | 8.4 / 8.4 / 8.5 |
| Careful script | 7.3 / 8.0 / 7.1 | 6.5 / 6.2 / 5.5 | 4.9 / 5.4 / 5.5 | 4.1 / 4.0 / 4.3 | 5.7 / 4.9 / 4.6 | 5.6 / 5.3 / 5.7 | 6.0 / 7.1 / 7.2 |
| Search that knows the enemies' plans, free thinking | 15.8 / 16.8 / 15.2 | 17.2 / 16.6 / 16.3 | 15.9 / 16.5 / 16.3 | 12.0 / 12.1 / 12.6 | 7.8 / 8.1 / 8.5 | 8.1 / 8.6 / 8.5 | 7.3 / 5.7 / 5.7 |
| Search, no enemy plans, free thinking | 12.5 / 12.7 / 12.4 | 15.1 / 14.9 / 13.4 | 12.9 / 12.0 / 12.0 | 9.8 / 9.9 / 9.8 | 8.1 / 10.1 / 10.1 | 7.7 / 8.1 / 8.4 | 8.6 / 8.3 / 9.1 |
| Search, no enemy plans, limited | 6.3 / 6.9 / 6.4 | 9.5 / 8.5 / 8.6 | 11.9 / 12.0 / 11.4 | 8.5 / 7.9 / 8.4 | 7.2 / 7.8 / 7.7 | 8.9 / 8.3 / 7.9 | 7.4 / 6.7 / 6.7 |
| Search, rules text only, limited | 5.4 / 5.6 / 5.6 | 6.0 / 6.6 / 6.6 | 7.1 / 5.7 / 6.2 | 4.3 / 5.2 / 4.7 | 5.8 / 5.7 / 4.5 | 5.5 / 5.1 / 5.4 | 6.2 / 5.5 / 5.2 |
| Aim script | 11.0 / 10.0 / 10.7 | 9.7 / 10.3 / 11.1 | 9.6 / 8.5 / 9.0 | 7.9 / 9.1 / 7.3 | 8.2 / 8.7 / 7.8 | 6.1 / 7.7 / 8.1 | 7.2 / 6.2 / 6.7 |

The gap between one player's best and worst variation at one delay: median 0.86 kills, largest 2.03. The tank against itself on another variation: median gap 0.43, largest 1.06, per-map spread of the difference about 5.6 kills, so a standard error near 0.94 and a smallest detectable difference (80% power) near 2.6 kills on 35 games. Any real-time comparison on one variation has that much slack.

Against the never-moving tank at the same delay on all three variations, 105 games a cell, paired by map; Holm over each column:

| Delay | Tank's kills | Knows the plans, free, minus tank (95% by map), Holm | Free thinking minus tank (95% by map), Holm | Limited minus tank (95% by map), Holm | Rules text, limited, minus tank (95% by map), Holm | Aim script minus tank (95% by map), Holm | Careful script minus tank (95% by map), Holm |
|---|---|---|---|---|---|---|---|
| 0.25 s | 9.97 | +5.96 (+4.01 to +7.97), under 0.0001 | +2.56 (+0.70 to +4.54), 0.0727 | -3.44 (-4.98 to -1.92), 0.0009 | -4.43 (-6.13 to -2.74), under 0.0001 | +0.59 (-0.42 to +1.70), 0.6290 | -2.49 (-3.87 to -1.04), 0.0029 |
| 0.5 s | 10.10 | +6.61 (+4.66 to +8.57), under 0.0001 | +4.36 (+2.60 to +6.17), 0.0002 | -1.25 (-3.14 to +0.60), 0.2073 | -3.73 (-5.45 to -2.02), 0.0003 | +0.22 (-0.76 to +1.26), 0.6867 | -4.03 (-5.50 to -2.49), under 0.0001 |
| 1 s | 10.20 | +6.05 (+4.22 to +7.94), under 0.0001 | +2.10 (-0.01 to +4.24), 0.2553 | +1.57 (-0.23 to +3.33), 0.1953 | -3.86 (-5.70 to -2.07), 0.0003 | -1.18 (-2.26 to -0.03), 0.1343 | -4.94 (-6.40 to -3.55), under 0.0001 |
| 2 s | 10.24 | +2.00 (-0.03 to +4.03), 0.1357 | -0.41 (-2.36 to +1.50), 1.0000 | -1.97 (-3.67 to -0.24), 0.1094 | -5.51 (-7.30 to -3.70), under 0.0001 | -2.14 (-3.28 to -1.05), 0.0023 | -6.13 (-7.75 to -4.50), under 0.0001 |
| 4 s | 10.21 | -2.08 (-3.82 to -0.24), 0.1018 | -0.81 (-2.27 to +0.70), 0.9102 | -2.63 (-4.52 to -0.72), 0.0680 | -4.89 (-6.38 to -3.42), under 0.0001 | -2.00 (-3.01 to -1.05), 0.0010 | -5.15 (-6.34 to -4.02), under 0.0001 |
| 8 s | 9.93 | -1.51 (-3.10 to +0.06), 0.1357 | -1.87 (-3.13 to -0.54), 0.0598 | -1.54 (-2.83 to -0.27), 0.1094 | -4.61 (-5.97 to -3.30), under 0.0001 | -2.66 (-3.56 to -1.80), under 0.0001 | -4.41 (-5.69 to -3.18), under 0.0001 |
| 16 s | 8.44 | -2.17 (-3.31 to -1.11), 0.0010 | +0.23 (-0.86 to +1.38), 1.0000 | -1.53 (-2.70 to -0.45), 0.0680 | -2.81 (-4.11 to -1.61), 0.0003 | -1.74 (-2.37 to -1.17), under 0.0001 | -1.69 (-2.60 to -0.72), 0.0029 |

## Every setting tried before the test games

Every map x variations 1-3, 105 games each, on these practice games. The careful script on them: 10.67 kills, 14 wins. The test games were played once, after the lock. The real-time practice sets and the small first trials follow the table. All practice and test games are on the same 35 maps: only the seeds differ.

| Player | Setting | Kills / game | Wins | Eagle lost | Lives lost / game | CPU s a game |
|---|---|---|---|---|---|---|
| Sees the future | width 6 | 19.54 | 95 | 8 | 0.53 | 34 |
| Sees the future | width 30 (locked) | 19.96 | 104 | 1 | 0.02 | 361 |
| Knows the plans | 1 future, 4 answers ahead | 14.10 | 36 | 13 | 2.25 | 17 |
| Knows the plans | 1 future, 8 ahead | 12.12 | 18 | 23 | 2.35 | 80 |
| Knows the plans | 1 future, 12 ahead | 11.11 | 13 | 35 | 2.22 | 42 |
| Knows the plans | 3 futures, 8 ahead | 16.61 | 57 | 21 | 1.65 | 90 |
| Knows the plans | 5 futures, 8 ahead (locked) | 17.72 | 73 | 17 | 1.31 | 151 |
| Fair | 1 future, 8 ahead | 6.94 | 5 | 44 | 2.26 | 25 |
| Fair | 3 futures, 6 ahead | 11.67 | 18 | 29 | 2.29 | 173 |
| Fair | 3 futures, 8 ahead | 11.20 | 10 | 35 | 2.35 | 88 |
| Fair | 3 futures, 8 ahead, guard weight 20 | 11.19 | 10 | 31 | 2.42 | 235 |
| Fair | 5 futures, 8 ahead | 11.79 | 22 | 35 | 2.12 | 140 |
| Fair | 12 futures, 8 ahead | 13.65 | 33 | 35 | 1.85 | 354 |
| Fair | 20 futures, 6 ahead (locked) | 14.02 | 40 | 32 | 1.70 | 413 |
| Fair | 50 futures, 6 ahead (after the lock, a curve point only) | 15.76 | 53 | 24 | 1.53 | 1163 |

Real-time practice (every map x variation 1, 35 games each) and small first trials (8 games each):

| Set | Setting | Kills / game | Wins | Eagle lost |
|---|---|---|---|---|
| tune-rtb206-60 | no enemy plans, 20 futures, 6 ahead, 1 s delay | 11.63 | 5 of 35 | 11 |
| tune-rtb206-240 | no enemy plans, 20 futures, 6 ahead, 4 s delay | 7.83 | 1 of 35 | 15 |
| tune-rtf58-60 | knows the plans, 5 futures, 8 ahead, 1 s delay | 16.60 | 17 of 35 | 10 |
| t-rt60 | knows the plans, 1 future, 8 ahead, 1 s delay | 13.25 | 2 of 8 | 2 |
| t-fair | knows the plans, a first trial | 16.62 | 4 of 8 | 0 |
| t-ahead | sees the future, a first trial | 20.00 | 8 of 8 | 0 |
| tune-rules | rules text only, 20 futures, 6 ahead (every map x variations 1-3; settings as the no-plans search, not tuned) | 13.14 | 32 of 105 | 18 |
| s-budget | limited thinking, 1 s delay | 14.75 | 2 of 8 | 1 |
| s-rules | rules text only, 3 futures, 6 ahead, turn mode | 12.62 | 2 of 8 | 1 |
| s-seq | limited thinking on Opus's delays, a code check on 2 test seeds | 2.50 | 0 of 2 | 1 |
| s-aim | aim script's first version, no eagle rule, 1 s delay | 1.50 | 0 of 8 | 8 |
| s-aim2 | aim script with the eagle rule, 1 s delay | 8.38 | 0 of 8 | 6 |
| s-aim3 | aim script with the eagle rule, 8 s delay | 7.88 | 0 of 8 | 4 |
| t-v4 | code check, turn mode | 15.25 | 1 of 8 | 4 |
| t-v5 | code check, turn mode | 15.25 | 1 of 8 | 4 |
| s-v6 | code check, turn mode | 15.25 | 1 of 8 | 4 |
| s-v7 | code check, turn mode | 15.25 | 1 of 8 | 4 |
| s-v6rt | code check, real time | 15.50 | 0 of 4 | 1 |

## Leave maps out

Practice and test share all 35 maps, so this checks what the seed split can't. The search's setting: the seven no-plans settings tried before the lock, chosen on practice games of half the maps (2,000 random halves), then scored on practice games of the other half.

The chosen setting: tune-b206 74%, tune-b128 26% (`tune-b206` is the locked one). Chosen setting minus the locked one on the held-out maps: mean -0.26 kills, 2.5-97.5% of splits -1.37 to +0.00. Leaving out one map at a time: tune-b206 35 of 35.

The 12 core maps against the other 23, every player in the table above (18): rank correlation of kills +0.99, of wins +0.94. The core maps are easier for most: mean kills 11.52 against 9.73.

The hint effect on the core maps and the others, for the two models played on all 105 (without minus with; 95% by map):

| Model | Core 12 maps | Other 23 maps |
|---|---|---|
| Claude Haiku 5.5 | -2.53 (-5.19 to +0.31) | -1.84 (-3.33 to -0.26) |
| gpt-6-luna | -0.94 (-3.00 to +1.06) | -0.94 (-2.74 to +0.78) |

Main differences with maps taken away: the mean with any one map left out, then with the three maps that favour it most left out.

| Difference | All maps | One left out, lowest to highest | Best three out |
|---|---|---|---|
| Opus minus careful script | +4.63 | +4.45 to +4.86 | +4.10 |
| Sol minus careful script | +4.39 | +3.99 to +4.71 | +3.49 |
| Opus minus tank | +6.44 | +6.18 to +6.82 | +5.74 |
| Sol minus tank | +6.20 | +5.81 to +6.69 | +5.25 |
| Opus minus rules-text search | +3.01 | +2.77 to +3.27 | +2.47 |
| Sol minus rules-text search | +2.77 | +2.51 to +3.14 | +2.06 |
| Tank minus Opus, real time | +4.03 | +3.59 to +4.41 | +2.78 |
| Tank minus Sol, real time | +6.66 | +6.29 to +6.97 | +5.72 |
| Tank minus Luna, real time | +3.94 | +3.56 to +4.59 | +2.78 |

Checks: 315 of 315 test games ended exactly as the search predicted; 0 replay problems.
