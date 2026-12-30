# Real-time order correlations (claims-table row S2.6; 7 Dec 2026; exploratory)

Made by `tools/s2_order_corr.py` from saved files only. Spearman's rank correlation (ties share their mean rank) and an exact two-sided permutation p over every order of the second list. With so few points, only a correlation of 0.89 or more (six points) or 0.79 or more (seven) would be clear at 5%.

| Agent | Turn-mode kills (35 games) | Real-time kills (35 games) | Seconds an answer (real time) |
|---|---|---|---|
| Opus | 15.71 | 6.17 | 7.5 |
| Sol | 15.57 | 3.74 | 3.8 |
| Sonnet | 10.34 | 5.06 | 1.7 |
| Haiku | 10.34 | 3.17 | 3.4 |
| Luna | 11.74 | 4.43 | 15.5 |
| GLM | 8.31 | 2.26 | 1.6 |
| Jev | 5.40 | 5.43 | 0.2 |

| Correlation | Spearman | Exact p | Orders |
|---|---|---|---|
| (1) turn-mode kills against real-time kills, seven agents | +0.27 | 0.558 | 5,040 |
| (2) turn-mode kills against real-time kills, six LLMs (no Jev) | +0.70 | 0.133 | 720 |
| (3) seconds an answer against real-time kills, six LLMs | +0.54 | 0.297 | 720 |
| (4) seconds an answer against real-time kills, seven agents | +0.14 | 0.783 | 5,040 |

Checks passed: (1) equals the +0.27 and (4) the +0.14 that `comparison.md` states; the real-time kills in the two input files agree.
