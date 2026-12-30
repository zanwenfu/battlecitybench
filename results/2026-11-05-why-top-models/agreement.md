# Why do the top models score above the scripts? What the 105 Table 1 games show

No model was called. Observational: it shows where the difference appears, not what causes it. A window is the answer and the next five (3 s of game time).

## 1. How each player plays

| Player | Kills / game | Answers / game | Kills per 100 answers | Shots per kill | Lives lost per minute | Drive | Stand | Turn in place | Asks to fire |
|---|---|---|---|---|---|---|---|---|---|
| Opus | 15.7 | 126 | 12.5 | 4.1 | 1.93 | 61% | 24% | 15% | 48% |
| gpt-6.1-sol | 15.4 | 114 | 13.6 | 4.0 | 2.19 | 84% | 11% | 5% | 45% |
| gpt-6-luna | 10.2 | 100 | 10.2 | 4.6 | 3.15 | 82% | 13% | 5% | 44% |
| Haiku | 10.4 | 114 | 9.2 | 3.2 | 2.75 | 59% | 37% | 4% | 33% |
| Sonnet | 10.5 | 101 | 10.4 | 4.4 | 3.07 | 61% | 26% | 14% | 39% |
| GLM 5 | 8.7 | 96 | 9.1 | 4.9 | 3.21 | 78% | 18% | 4% | 33% |
| Jev | 4.7 | 78 | 6.0 | 2.8 | 4.28 | 55% | 39% | 7% | 12% |
| Careful script | 11.1 | 114 | 9.7 | 7.3 | 2.70 | 35% | 10% | 55% | 87% |

Check against each game's own summary (counted here / logged): Opus kills 1647/1647, lives 214/214; gpt-6.1-sol kills 1622/1622, lives 219/219; gpt-6-luna kills 1075/1075, lives 278/278; Haiku kills 1095/1095, lives 275/275; Sonnet kills 1106/1106, lives 274/274; GLM 5 kills 910/910, lives 271/271; Jev kills 490/490, lives 293/293; Careful script kills 1161/1161, lives 270/270.

## 2. How often a model does what the careful script would do on the same text

| Player | Same move | Same kind of move (drive, stand, turn) | Same fire choice |
|---|---|---|---|
| Opus | 40% | 47% | 57% |
| gpt-6.1-sol | 36% | 41% | 56% |
| gpt-6-luna | 40% | 45% | 51% |
| Haiku | 36% | 40% | 45% |
| Sonnet | 40% | 47% | 51% |
| GLM 5 | 32% | 42% | 43% |
| Jev | 26% | 31% | 19% |

## 3. By what the script would do at that moment

*Turret* means the script has nothing to follow, so it faces up and fires.

| Player | Script's rule | Share of answers | Same move as the script | Model drives | Kills in the window, per answer | Died in the window |
|---|---|---|---|---|---|---|
| Opus | Turret | 44% | 7% | 58% | 0.60 | 6% |
| Opus | Clear shot | 14% | 58% | 18% | 1.05 | 14% |
| Opus | Firing spot | 20% | 79% | 90% | 0.81 | 13% |
| Opus | Right now | 8% | 66% | 63% | 1.06 | 20% |
| Opus | Dodge | 1% | 68% | 51% | 1.08 | 19% |
| Opus | Power-up | 12% | 52% | 70% | 0.57 | 5% |
| gpt-6.1-sol | Turret | 49% | 1% | 86% | 0.67 | 8% |
| gpt-6.1-sol | Clear shot | 15% | 41% | 56% | 1.17 | 15% |
| gpt-6.1-sol | Firing spot | 18% | 84% | 97% | 0.95 | 13% |
| gpt-6.1-sol | Right now | 7% | 90% | 82% | 1.09 | 25% |
| gpt-6.1-sol | Dodge | 1% | 77% | 70% | 1.00 | 30% |
| gpt-6.1-sol | Power-up | 11% | 75% | 91% | 0.55 | 4% |
| gpt-6-luna | Turret | 49% | 1% | 86% | 0.40 | 10% |
| gpt-6-luna | Clear shot | 14% | 60% | 36% | 0.99 | 21% |
| gpt-6-luna | Firing spot | 19% | 91% | 99% | 0.77 | 19% |
| gpt-6-luna | Right now | 9% | 94% | 87% | 0.93 | 34% |
| gpt-6-luna | Dodge | 1% | 89% | 76% | 0.75 | 35% |
| gpt-6-luna | Power-up | 8% | 64% | 97% | 0.58 | 13% |
| Haiku | Turret | 50% | 1% | 51% | 0.35 | 8% |
| Haiku | Clear shot | 12% | 68% | 29% | 0.97 | 21% |
| Haiku | Firing spot | 20% | 76% | 85% | 0.67 | 17% |
| Haiku | Right now | 8% | 95% | 84% | 0.94 | 30% |
| Haiku | Dodge | 1% | 89% | 67% | 0.93 | 35% |
| Haiku | Power-up | 9% | 43% | 65% | 0.47 | 12% |
| Sonnet | Turret | 46% | 8% | 56% | 0.40 | 9% |
| Sonnet | Clear shot | 13% | 63% | 20% | 1.06 | 20% |
| Sonnet | Firing spot | 22% | 72% | 84% | 0.72 | 19% |
| Sonnet | Right now | 9% | 84% | 80% | 0.96 | 32% |
| Sonnet | Dodge | 1% | 89% | 61% | 0.72 | 49% |
| Sonnet | Power-up | 10% | 42% | 69% | 0.53 | 13% |
| GLM 5 | Turret | 48% | 1% | 83% | 0.33 | 10% |
| GLM 5 | Clear shot | 12% | 52% | 41% | 1.00 | 24% |
| GLM 5 | Firing spot | 22% | 57% | 82% | 0.63 | 20% |
| GLM 5 | Right now | 9% | 88% | 81% | 0.89 | 30% |
| GLM 5 | Dodge | 1% | 88% | 70% | 0.71 | 32% |
| GLM 5 | Power-up | 8% | 45% | 93% | 0.45 | 14% |
| Jev | Turret | 58% | 0% | 45% | 0.18 | 12% |
| Jev | Clear shot | 13% | 48% | 48% | 0.80 | 37% |
| Jev | Firing spot | 16% | 70% | 84% | 0.51 | 31% |
| Jev | Right now | 8% | 88% | 77% | 0.73 | 43% |
| Jev | Dodge | 1% | 85% | 63% | 0.69 | 55% |
| Jev | Power-up | 5% | 29% | 56% | 0.25 | 26% |
| Careful script | Turret | 50% | - | 0% | 0.35 | 6% |
| Careful script | Clear shot | 14% | - | 0% | 1.02 | 20% |
| Careful script | Firing spot | 21% | - | 100% | 0.73 | 19% |
| Careful script | Right now | 9% | - | 86% | 0.87 | 32% |
| Careful script | Dodge | 1% | - | 77% | 0.71 | 48% |
| Careful script | Power-up | 6% | - | 100% | 0.53 | 11% |

## 4. What happens next when a model agrees or differs

| Player | Rule | Answers agreeing | Kills / window, agree | Kills / window, differ | Died, agree | Died, differ |
|---|---|---|---|---|---|---|
| Opus | Turret | 7% | 0.61 | 0.60 | 6% | 6% |
| Opus | Clear shot | 58% | 1.06 | 1.03 | 13% | 14% |
| Opus | Firing spot | 79% | 0.83 | 0.75 | 13% | 10% |
| gpt-6.1-sol | Turret | 1% | 0.92 | 0.67 | 6% | 8% |
| gpt-6.1-sol | Clear shot | 41% | 1.28 | 1.10 | 15% | 16% |
| gpt-6.1-sol | Firing spot | 84% | 0.95 | 0.93 | 13% | 12% |
| gpt-6-luna | Turret | 1% | 0.41 | 0.40 | 14% | 10% |
| gpt-6-luna | Clear shot | 60% | 1.04 | 0.91 | 20% | 24% |
| gpt-6-luna | Firing spot | 91% | 0.75 | 0.95 | 19% | 24% |
| Haiku | Turret | 1% | 0.56 | 0.34 | 0% | 8% |
| Haiku | Clear shot | 68% | 1.04 | 0.80 | 17% | 29% |
| Haiku | Firing spot | 76% | 0.73 | 0.49 | 18% | 16% |
| Sonnet | Turret | 8% | 0.39 | 0.40 | 6% | 9% |
| Sonnet | Clear shot | 63% | 1.17 | 0.86 | 16% | 27% |
| Sonnet | Firing spot | 72% | 0.77 | 0.61 | 19% | 19% |
| GLM 5 | Turret | 1% | 0.40 | 0.33 | 10% | 10% |
| GLM 5 | Clear shot | 52% | 1.11 | 0.89 | 20% | 29% |
| GLM 5 | Firing spot | 57% | 0.67 | 0.58 | 19% | 21% |
| Jev | Clear shot | 48% | 0.82 | 0.78 | 39% | 36% |
| Jev | Firing spot | 70% | 0.52 | 0.48 | 32% | 29% |
