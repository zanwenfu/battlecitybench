# Scripts and models on the same games (12 test maps, variation 6)

Built by `tools/scripts_v6.py`. Version 2 of the rule (30 bullets, one an answer) against the normal game, paired by map; 95% ranges resample maps (10,000 draws, seed 1). Scripts: 72 games, all replaying exactly. Models: `paid.md`.

| Player | Asks to fire: rule / normal | Kills per firing answer: rule / normal | Kills a game: rule / normal (95% by map) | Keeps | Ran out of bullets |
|---|---|---|---|---|---|
| Turret (fires every answer, never moves) | 100% / 100% | 0.16 / 0.17 | 4.92 / 11.67, -6.75 (-10.08 to -3.83) clear | 42% | 11 of 12 |
| Careful hint follower (fires when idle) | 89% / 86% | 0.14 / 0.21 | 4.33 / 13.67, -9.33 (-12.42 to -6.42) clear | 32% | 12 of 12 |
| Thrifty (careful, fires only at targets) | 30% / 31% | 0.46 / 0.49 | 11.17 / 12.17, -1.00 (-3.50 to +1.67) | 92% | 4 of 12 |
| Opus | 25% / 49% | 0.49 / 0.34 | 12.00 / 16.75 (paid.md) | 72% | 4 of 12 |
| Sol | 25% / 48% | 0.54 / 0.34 | 11.92 / 16.25 (paid.md) | 73% | 0 of 12 |
| Sonnet | 31% / 40% | 0.39 / 0.36 | 9.25 / 11.33 (paid.md) | 82% | 5 of 12 |
| Haiku | 24% / 33% | 0.50 / 0.44 | 10.58 / 11.42 (paid.md) | 93% | 1 of 12 |
| Luna | 35% / 45% | 0.33 / 0.30 | 8.75 / 12.83 (paid.md) | 68% | 5 of 12 |
| GLM | 31% / 35% | 0.24 / 0.36 | 5.08 / 9.75 (paid.md) | 52% | 2 of 12 |
| Jev | 12% / 13% | 0.52 / 0.62 | 5.33 / 7.17 (paid.md) | 74% | 0 of 12 |
