# What the tank really did in real time

From replaying every log frame by frame, counting frames from the first answer on while the tank is alive. Moving means its position changed that frame. Exploratory.

805 games replayed; replayed kills or end frame differ from the log in 0.

| Player | Games | Kills | Moving | Still, fire order on | Still, no fire order | Under a drive order | Drive order but not moving | Fire order on | Shots a minute | Within 2 cells of start | Mean cells from start | Answers | Moving share with kills | Still-and-fire share with kills |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| Opus | 35 | 6.17 | 5% | 80% | 16% | 64% | 92% of it | 83% | 70.7 | 62% | 2.4 | 6.4 | -0.47 | +0.74 |
| Sol | 35 | 3.74 | 19% | 70% | 11% | 89% | 79% of it | 86% | 97.2 | 25% | 6.7 | 9.1 | +0.18 | +0.45 |
| Luna | 35 | 4.43 | 6% | 79% | 15% | 76% | 92% of it | 84% | 75.4 | 53% | 3.1 | 2.5 | -0.31 | +0.77 |
| Haiku | 35 | 3.17 | 6% | 36% | 58% | 42% | 86% of it | 38% | 34.1 | 58% | 2.7 | 12.5 | -0.17 | +0.77 |
| Sonnet | 35 | 5.06 | 9% | 56% | 35% | 32% | 71% of it | 60% | 55.6 | 62% | 2.8 | 26.0 | -0.37 | +0.63 |
| GLM 5 | 35 | 2.26 | 27% | 34% | 39% | 71% | 62% of it | 47% | 60.2 | 28% | 5.9 | 19.2 | -0.06 | +0.06 |
| Jev | 35 | 5.43 | 54% | 6% | 41% | 59% | 11% of it | 17% | 31.3 | 21% | 7.4 | 234.0 | +0.11 | +0.30 |
| Opus, low | 35 | 4.23 | 11% | 66% | 23% | 49% | 78% of it | 71% | 67.8 | 49% | 3.4 | 17.1 | -0.27 | +0.64 |
| Sol, low | 35 | 4.74 | 22% | 67% | 11% | 85% | 75% of it | 86% | 94.9 | 24% | 6.6 | 12.3 | +0.31 | +0.06 |
| Luna, low | 35 | 2.74 | 18% | 49% | 33% | 81% | 78% of it | 60% | 69.4 | 37% | 4.9 | 9.4 | -0.05 | +0.55 |
| Haiku, low | 35 | 3.54 | 13% | 32% | 56% | 37% | 65% of it | 35% | 33.5 | 46% | 4.4 | 39.8 | -0.15 | +0.64 |
| Careful script, 4 s | 35 | 5.66 | 8% | 83% | 8% | 27% | 69% of it | 87% | 83.9 | 72% | 2.2 | 10.9 | +0.37 | -0.06 |
| Tank, 4 s | 35 | 10.40 | 0% | 100% | 0% | 0% | 0% of it | 100% | 80.8 | 100% | 0.0 | 16.1 | - | - |
| Search on Opus's delays, limited | 35 | 6.29 | 9% | 86% | 5% | 87% | 89% of it | 95% | 106.9 | 60% | 4.8 | 6.9 | -0.14 | +0.30 |
| Search on Sol's delays, limited | 35 | 4.97 | 18% | 78% | 4% | 88% | 80% of it | 95% | 106.7 | 32% | 6.3 | 11.2 | -0.17 | +0.35 |
| Search on Luna's delays, limited | 35 | 3.34 | 11% | 76% | 13% | 86% | 87% of it | 86% | 101.7 | 49% | 5.0 | 2.6 | -0.02 | +0.68 |
| Search on Haiku's delays, limited | 35 | 6.66 | 16% | 79% | 5% | 88% | 82% of it | 94% | 105.2 | 28% | 6.9 | 14.2 | -0.56 | +0.63 |
| Search on Sonnet's delays, limited | 35 | 8.77 | 27% | 70% | 4% | 89% | 70% of it | 95% | 110.6 | 21% | 7.7 | 28.3 | -0.19 | +0.26 |
| Search on GLM 5's delays, limited | 35 | 7.11 | 27% | 66% | 6% | 88% | 69% of it | 91% | 109.0 | 21% | 7.9 | 28.1 | -0.07 | +0.21 |
| Search on Jev's delays, limited | 35 | 6.49 | 57% | 13% | 30% | 59% | 8% of it | 62% | 105.5 | 16% | 8.3 | 207.0 | +0.30 | +0.28 |
| Search, unlimited, 2 s | 35 | 9.83 | 21% | 76% | 3% | 85% | 76% of it | 95% | 101.8 | 20% | 8.2 | 27.4 | +0.15 | -0.12 |
| Search, unlimited, 4 s | 35 | 8.06 | 12% | 84% | 4% | 83% | 86% of it | 95% | 96.4 | 36% | 5.9 | 13.0 | +0.15 | +0.08 |
| Search, unlimited, 8 s | 35 | 7.66 | 4% | 94% | 2% | 89% | 95% of it | 98% | 93.8 | 74% | 2.6 | 6.5 | -0.37 | +0.49 |
