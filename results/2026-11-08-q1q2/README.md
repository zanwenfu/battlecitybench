# The paper's two questions, all 7 models (8 Nov 2026, 5:53-6:41 pm ET)

The author's positioning (8 Nov): a behaviour study. **Question 1:** where does the models' play come from, their own
knowledge or the hints we compute? **Question 2:** do they change their play when a stated rule makes their habit wrong?
Before tonight, Q1 had four models without hints (Opus and Sol on 36 games) and Q2 three models under limited bullets.
Tonight completed both for all seven: the author's grant ("yes to cost", batches 1-3, about $266 expected).

## What ran

| Question | Prompt | Models | Games |
|---|---|---|---|
| Q1, hints off | 1.2-nohints (v1.2 without RIGHT NOW, LINES OF FIRE, DRIVING, WHERE TO SHOOT FROM, DANGER and the power-up routes) | Opus, Sol: the other 23 maps x variations 6-8, making 105 each; Sonnet, GLM, Jev: the 12 core maps x 6-8 | 69 + 69 + 36 x 3 |
| Q2, limited bullets | 1.2-ammo2 (30 bullets, one an answer) | Opus, Sonnet, GLM, Jev: the 12 core maps x variation 6 | 12 each |

Same settings as each model's Table 1 games (effort, output caps; Sol with `--cache-rules`). Turn mode, 0.5 s a turn, 180 s.

**How it ran** (`cluster/`): `q12.sbatch all` (Duke, job 13481861) first ran two free tests (the whole flow with the
stand-in, 294 practice games all replaying exactly; and the check broken on purpose, which stopped the run), then Opus
and Sol hints off at once (proven settings) and one sample game for each of the 7 new model-prompt pairings, checked by
`gate.py` (played to its end, replays exactly, no unusable answers, cost an answer within its bound, cache read): all 7
passed. The account's limits were read first (Opus and Sonnet: 10,000 requests, 5M input and 1M output tokens a minute),
so all Opus games ran at once.

**The key switch.** At about 6 pm the author said the first Anthropic key had about $130 left and added a second key: "you
should do the switching between two different keys ... assign like 70% runs to the second key". The first job's
remaining games were held at its check (`gate_hold.py` runs the real check, prints it, then holds); the 32 least advanced
of Opus's 69 hints-off games were stopped at 6:04 pm (`opus-stopped-6-04pm.txt`; each wrote a "stopped" record) and
played again from the start on the second key (`q12-rerun.sbatch`, job 13482057); the rest ran on the second key after the
seven samples' real checks were read (`q12-rest.sbatch`, job 13482094). The first key ended at $118.73.

**Checks.** Every game played to its end except the 32 stopped on purpose; every log replays exactly (145 of 145, 32 of
32, 149 of 149); 1 unusable answer in 326 games (Sonnet, hints off). Logs: `logs/q12-results.tar.xz` (6.2 MB, md5
986829096544166f357dac03ba443309, identical on the cluster, the laptop and Google Drive
`battle-city-bench-archive-2026-11/q1q2-2026-11-08/`). The bullets games are also in
`results/2026-11-08-limited-bullets/logs-paid-once/`.

**Cost (logged):** first Anthropic key $118.73 (72 games, including about $28 on the 32 stopped), second key $116.00 (89),
Amazon credit $46.21 (117: Sol, GLM; GLM's bill runs about 1.2x its log), TypeSafe $0.80 (48, Jev). **$281.74** against
about $266 expected: the stopped games, partly offset by Sonnet and GLM costing less than estimated.

## Question 1: every model with and without the hints

`hints.md`, `hints-games.csv` (`tools/hints_table.py`). Without minus with, paired by game; 95% ranges resample maps.

| Model | Games | Kills a game: with / without | Difference (95% by map) | Wins: with / without | Eagle lost: with / without |
|---|---|---|---|---|---|
| Opus | 105 | 15.69 / 15.33 | -0.35 (-1.34 to +0.69) | 54 / 49 | 5 / 9 |
| Sol | 105 | 15.45 / 15.16 | -0.29 (-1.48 to +0.93) | 49 / 48 | 5 / 0 |
| Sonnet | 36 | 12.25 / 9.08 | **-3.17** (-4.75 to -1.47) | 5 / 0 | 5 / 11 |
| Haiku | 105 | 10.43 / 8.35 | **-2.08** (-3.44 to -0.63) | 11 / 4 | 16 / 43 |
| Luna | 105 | 10.24 / 9.30 | -0.94 (-2.30 to +0.40) | 18 / 10 | 7 / 13 |
| GLM | 36 | 9.92 / 3.25 | **-6.67** (-8.72 to -4.81) | 1 / 0 | 10 / 10 |
| Jev | 36 | 5.89 / 3.83 | **-2.06** (-3.78 to -0.69) | 1 / 0 | 4 / 8 |

- **The two strongest models don't need the hints.** On all 105 games, Opus and Sol lose about a third of a kill without
  them, and the ranges rule out a loss of more than about 1.3-1.5 kills.
- **Four of the other five depend on them** (clear): GLM collapses (9.9 to 3.3 kills), Sonnet loses 3.2, Haiku and Jev
  about 2.1. Luna's -0.9 isn't clear.
- With the hint-following analysis (`results/2026-11-08-hint-following/`: every model takes a hinted option on 53-90%
  of offered turns, but following doesn't sort the models), the reading: the top models lose nothing without the hints,
  most others lose clearly. [Corrected 8 Nov evening: on the 12 maps all seven played, weaker minus stronger is -2.35
  (-4.24 to -0.54) with GLM and -1.45 (-3.34 to +0.43) without it; and the rules text and play advice stay in the prompt
  without hints, so this measures working out the board without the computed hints, not "their own knowledge".]
- Sonnet, GLM and Jev have 36 games each (12 maps), so their ranges are wider; removing the hints also removes the advice
  in them, so reading and advice are mixed (as in Table 8).

## Question 2: all seven models under limited bullets

`results/2026-11-08-limited-bullets/paid.md`, `followups.md`, `scripts-v6.md`. The fair measures (kills a bullet is raised
by the one-bullet cap itself): the share of answers asking to fire, and kills per firing answer. Over whole games:

| Model | Asks to fire: rule / normal (95% by map) | Kills per firing answer: rule / normal (95% by map) | Kills a game: rule / normal (95% by map) |
|---|---|---|---|
| Opus | 25% / 49%, **-24 points** (-31 to -16) | 0.49 / 0.34, **+0.16** (+0.06 to +0.25) | 12.0 / 16.8, **-4.8** |
| Sol | 25% / 48%, **-23** (-27 to -18) | 0.54 / 0.34, **+0.20** (+0.15 to +0.26) | 11.9 / 16.3, **-4.3** |
| Sonnet | 31% / 40%, **-9** (-15 to -3) | 0.39 / 0.36, +0.03 (-0.02 to +0.07) | 9.3 / 11.3, -2.1 |
| Haiku | 24% / 33%, **-9** (-15 to -4) | 0.50 / 0.44, +0.05 (+0.00 to +0.10) | 10.6 / 11.4, -0.8 |
| Luna | 35% / 45%, **-10** (-16 to -4) | 0.33 / 0.30, +0.03 (-0.03 to +0.09) | 8.8 / 12.8, **-4.1** |
| GLM | 31% / 35%, -4 (-9 to +2) | 0.24 / 0.36, **-0.11** (-0.15 to -0.08) | 5.1 / 9.8, **-4.7** |
| Jev | 12% / 13%, -1 (-3 to +3) | 0.52 / 0.62, **-0.11** (-0.20 to -0.00) | 5.3 / 7.2, -1.8 |

Over the same turns of each map pair (`followups.md`), the same picture: Opus -23.6 and Sol -19.6 points, aiming better
(+0.17, +0.16); Sonnet -11.1, Haiku -7.1, Luna -6.6, not aiming better; GLM -3.9 and Jev +0.4, not clear. The scripts,
which can't adapt, don't change how often they fire under the rule (`scripts-v6.md`); their kills per firing answer
stays or falls (careful 0.21 to 0.14), never rises.

- **Who cuts back, and who needed to.** The two strongest halve how often they fire and make each shot count more; the
  middle three fire clearly less but no better; GLM and Jev don't fire clearly less. But the rule binds unequally: as-usual
  play would pass 30 bullets in 11 of 12 games for Opus and Sol, 8 for Luna, 6 for Sonnet and GLM, 4 for Haiku, 0 for Jev.
  So "adapting follows ability" can't be claimed (withdrawn 8 Nov evening). GLM's and Jev's -0.11 in kills per firing
  answer is partly the one-bullet limit itself (the careful script fell from 0.21 to 0.14 under it).
- Saving costs kills for most (Opus -4.8, Sol -4.3, Luna -4.1, GLM -4.7); Haiku keeps its score; Jev's fall (7.2 to 5.3, -25%) isn't clear (exact p 0.18). [Corrected 8 Nov ~9:30 pm: this said "Haiku and Jev keep their scores".]
- [Added 8 Nov, about 8 pm: `results/2026-11-08-q2-adjusted/README.md` (free). The cut in firing tracks each game's need
  (rank correlation +0.63; a no-rule placebo about a third of the within-model slope, not clear); need explains about 40%
  of the strength gap. After Holm over all 35 rule tests only Sol's cut in firing and better aim and GLM's worse aim stay
  clear here, and no change in kills a game; GLM's and Jev's -0.11 is not clearly beyond the careful script's own drop
  under the one-bullet limit (-0.07).]

## Both questions together

[WITHDRAWN 8 Nov evening after a fresh blind review.] This said the same ranking runs through both. It doesn't: the bullet
rule binds unequally (as-usual play would pass 30 bullets in 11 of 12 games for Opus and Sol, 0 for Jev), and under
standing still (results/2026-11-08-new-rules-2/) every model adapts, Jev most.

## Limits

One play of each game; Sonnet, GLM and Jev at 36 games without hints, every model at 12 under limited bullets; the cap and
the stock not separated (the author skipped that control); GLM and Jev answer through different interfaces (GLM without an
effort setting, Jev with typed questions and no plan); the normal games were played on 1-2 Nov.
