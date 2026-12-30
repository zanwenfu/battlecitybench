# Question 2, adjusted: need, many tests, and the one-bullet limit's own effect

> **Correction, 7 Dec 2026:** The "beyond chance" readings in claims 1 and 5 (rule minus placebo +7.1) come from the 12 maps where the pattern was found; the planned test on the 23 fresh maps failed (rule minus placebo +4.05, -0.40 to +8.36), so what stands is "cuts grow with need within models, but not clearly beyond chance"; see paper/draft.md sections 0 and 11, and results/2026-11-08-final-runs/README.md.

Question 2 of the paper: do models change their play when a stated rule makes their habit wrong? Two rules, 7 models
(Opus, Sol, Sonnet, Haiku, Luna, GLM, Jev), 12 core maps x variation 6, each rule game against the same model's normal
(Table 1, prompt v1.2) game on the same map and variation: limited bullets (30 bullets, one an answer; prompt
1.2-ammo2) and standing still costs a life (6 answers in a row without driving are fatal; prompt 1.2-still). A fresh
review (8 Nov evening) pointed out that the bullet rule binds unequally, so a bigger cut by the strong models could
be a bigger need, not more skill. This folder adjusts for that, corrects for many tests, and takes off the
one-bullet limit's own effect on aim. Free: read from existing logs and per-game files; no model calls, no network.
Run 8 Nov 2026, about 8 pm ET.

## What can be claimed (5 lines)

1. **Under limited bullets, models cut firing roughly in step with how far their habit would overshoot 30 bullets**
   (rank correlation +0.63 over 84 games; within models, +10 points of cut per extra stock of 30; with need taken
   from other games of the same map, +0.56, and the within-model slope only just clear; a placebo with no rule shows
   about a third of the within-model slope, +3, not clear). Opus, Sol, Sonnet and Haiku cut about as much as a
   normal-length game needed; Luna and GLM cut under half of what they needed; Jev needed nothing and cut nothing.
2. **"Stronger models adapt more" doesn't survive as a firm claim.** Need explains about 40% of the strength gap
   (2.3 points of cut per Table 1 kill falls to 1.4). What is left is Opus and Sol cutting 5-6 points more than
   their need predicts and Luna and GLM cutting 4-9 less, borderline across 7 models (p 0.048; p 0.093 with the three
   near-tied middle models tied). Under standing still it doesn't hold at all: every model avoided the penalty in
   every game, cut even where it wasn't needed, and strength shows no link (-0.54, p 0.24).
3. **After Holm over all 35 tests, 9 stay clear:** the cut in standing still for 6 of 7 models (not Luna), Sol's
   cut in firing and its better aim, and GLM's worse aim. No change in kills a game survives; Opus's cut in firing
   just misses (Holm 0.051).
4. **GLM's and Jev's -0.11 in kills per firing answer doesn't clearly exceed what the limit does to a script that
   can't adapt** (minus the careful follower's -0.07: GLM -0.05, -0.10 to +0.01; Jev -0.04, -0.15 to +0.09), and
   both fire more bullets per firing answer in the normal game (1.53-1.57) than any script (1.11-1.32), so the limit
   likely costs them more than it costs the scripts. "They aim worse under the rule" can't be claimed.
5. **Safe wording for the paper** [rewritten 8 Nov ~9:30 pm after the second blind review; it said "by about as much as
   the habit breaks the rule" for both rules, and "mostly explained by their bigger need"]: every model changes a habit
   when a stated rule makes it costly, in a way that depends on the rule. Under limited bullets, models cut firing in
   proportion to how far their habit overshoots 30 bullets, beyond chance (rule minus placebo within models +7.1, +2.5
   to +11.1); four of the six that needed a cut cut about enough, Luna and GLM under half; need explains part of the
   strongest models' bigger cut (40-70% depending on the method). Under standing still, every model cut to a low floor
   whether or not its habit broke the rule, and all 7 avoided the penalty entirely.
6. **[Added 8 Nov, about 9 pm: section 4, the count-only version, played after 1-5 were written.]** Without the
   countdown warning the picture is the same: after Holm over all 49 rule tests (the 35 plus its 14), 5 of 7 models stand
   still clearly less than normally (GLM just misses, 0.051; Luna doesn't, 0.56), no change in kills a game, and the 9
   clear over 35 stay clear over 49. Against the warning version only Jev differs clearly after Holm over 14: it stays
   slightly more often without the warning (+1.7 points, 2% to 4%). The cut's correlation with need (+0.93) is again
   mostly regression to the mean (rule minus placebo within models +0.30, -0.02 to +0.57, not clear; the same for the
   warning version, +0.30, -0.03 to +0.58), and there is no clear link with strength at the model level (-0.61, p 0.17;
   if anything the weaker models cut more beyond need). [Corrected 8 Nov ~9:30 pm: this said "Need again explains the
   cut".]

## Method

**Need, one value a game, from the normal game.**
- Limited bullets: under one bullet an answer, the normal game's firing answers are the bullets as-usual play would
  use. A game *needed* a change when the normal game had more than 30 firing answers (the review's count: 11 of 12
  games for Opus and Sol, 8 Luna, 6 Sonnet and GLM, 4 Haiku, 0 Jev; reproduced exactly). Continuous need: firing
  answers / 30, the number of stocks as-usual play would use. The *needed cut* in firing share: (firing answers - 30) /
  answers of the normal game, in points (how much the share of answers that fire must fall for 30 bullets to last a
  normal-length game); compared with the actual fall in that share.
- Standing still: a game *needed* a change when the normal game had a run of 6 or more staying answers (an answer
  stays when its outcome line starts "stayed" or "now facing", as in `still.md`). Continuous need: the normal game's
  staying share. Also counted: the runs of 6 answers without driving in the normal game (counting answers blocked by a
  wall as the rule does, the count starting again after each run), counted on as if the game went on. [Corrected 8 Nov
  ~9:30 pm: this was called "the lives as-usual play would have lost"; a game has 3 lives, so it is not a count of lives.]
- The measured behaviour: the share of answers asking to fire (limited bullets) or that stay (standing still); the
  *cut* is normal minus rule, in points, one value a game, so the means here weigh games equally (`paid.md` and
  `still.md` pool answers, so their figures differ slightly).
- Strength: each model's Table 1 kills a game over its 105 normal games (Opus 15.7, Sol 15.4, Sonnet 10.5, Haiku
  10.4, Luna 10.2, GLM 8.7, Jev 4.7; recomputed from the logs and equal to the paper's per-variation figures).

**Tests of need.** Over all 84 games of a rule: the rank correlation of the cut with need; the slope of the cut on
need, over all games and within models (each model's own mean taken off, so it asks whether a model cuts more on the
maps where it needs more); needed minus not needed, within models. Strength after need: least squares of the cut on
need and strength (points of cut per Table 1 kill), and each model's mean cut beyond what the pooled need fit
predicts, rank-correlated with strength across the 7 models by an exact test over all 5,040 orderings. Ranges: 95%,
resampling the 12 maps (a drawn map brings all 7 models' games), 10,000 draws, seed 1. The map ranges treat the 7
models as fixed, so for strength, a property of the model, the model-level exact test is the one to read.

**Regression to the mean.** Need and the baseline share come from the same normal game, so by chance alone a game
that happened to fire (or stay) a lot shows a bigger cut. Two checks: (1) need from the same model's normal games on
variations 7 and 8 of the map (independent of the baseline game); (2) a placebo: the variation-7 normal game in
place of the rule game, no rule at all, against the same need. For limited bullets the placebo correlation is
+0.07 (not clear) and its within-model slope +3.3 against +10.4 for the rule, so chance accounts for about a third (its
range allows up to two-thirds); the rule's slope clearly exceeds the placebo's (+7.1, +2.5 to +11.1). The same placebo on
"actual against needed cut" (slope 0.81) gives 0.14 pooled and 0.31 within models, so beyond chance 0.67 (0.45 to 1.05)
and 0.42 (0.18 to 0.76) [added 8 Nov ~9:30 pm, from the second blind review]. For standing still the placebo is large (+0.54; within-model slope 0.68 against 0.99): because every model's
staying share under the rule sits at a low floor (2-12%), the cut is mostly the normal staying share itself, so the
standing-still correlation with need says little beyond "every model cut to a floor".

**Many tests.** For each model and measure (limited bullets: share asking to fire, kills per firing answer, kills a
game; standing still: share that stays, kills a game; 35 tests), the exact sign-flip test by map: rule and normal
swapped within each map, all 4,096 patterns, the pooled statistic recomputed each time, two-sided. Holm across all
35 (the method of `results/2026-11-08-review-followups/bullets_check.md`, there for 3 models). Its p-values for Haiku,
Luna and Sol equal that file's.

**The limit's own effect on aim.** The three scripts can't adapt, so their change in kills per firing answer under
the rule is the format's own effect (the cap of one bullet an answer, and the stage ending at the 30th bullet). Each
model's change minus each script's, paired by map (the same maps drawn for both), over whole games and over matched
windows (each pair cut to the shorter game's turns, firing answers and kills read from the outcome lines on both
sides, as in `followups.md`, whose model figures this reproduces exactly). The careful follower's drop is the
largest, so it is the bound the review asked for. It may still be too small for GLM and Jev: a cap of one bullet
takes most from players that fire several bullets an answer, and they do so more than any script.

**Checks.** The extraction reproduces every variation-6 field of `paid-games.csv` and `still-games.csv` (and stops
at the first difference: tried on purpose with one value changed, it stopped); outcome-line kills add up to every
game's summary; the statistics were tested on known answers (all 12 maps one way gives p = 2/4,096; Holm, rank
correlation, least squares and the exact ordering test on textbook cases). Only one play of each game; the normal
games were played on 1-2 Nov, the rule games on 8 Nov.

**Files.** `tools/q2_extract.py` reads the logs into `cache/` (`normal-games.csv`: the 252 normal games on the core
maps, variations 6-8; `strength.csv`; `turns.json`: the bullet games turn by turn, for the matched windows; about 2 s).
`tools/q2_adjusted.py` writes everything below the line (about 25 s) and `cache/q2-adjusted-games.json` (every
game's need and cut). Run both from the repo root with `nice -n 10 python3`.

<!-- Everything below this line is written by tools/q2_adjusted.py; the text above it is kept. -->

## Generated tables

Built by `tools/q2_adjusted.py` from `results/2026-11-08-limited-bullets/paid-games.csv`, `results/2026-11-08-new-rules-2/still-games.csv` and `cache/` (written by `tools/q2_extract.py`). The cut is normal minus rule, in points of share, one value a game (so these means weigh each game the same; `paid.md` and `still.md` pool answers, so their numbers differ slightly). Table 1 kills a game: the model's 105 normal games.

## 1. Need-adjusted adaptation, limited bullets (the share of answers asking to fire)

### Each model

| Model | Table 1 kills a game | Games that needed a change (normal game over 30 firing answers) | Mean need (stocks of 30 as-usual play would use) | Cut, games that needed one (points; 95% by map) | Cut, games that didn't | Needed cut in firing share, games that needed one | Actual cut in firing share, same games | Cut beyond what its need predicts (points; 95% by map) |
|---|---|---|---|---|---|---|---|---|
| Opus | 15.7 | 11 of 12 | 1.66 | +24.6 (+17.1 to +31.3) **clear** (n=11) | -3.5 (n=1) | 16.3 | +17.7 | +5.0 (-0.4 to +9.9) |
| Sol | 15.4 | 11 of 12 | 1.61 | +23.3 (+18.0 to +28.4) **clear** (n=11) | +15.2 (n=1) | 16.2 | +18.2 | +5.9 (+2.6 to +8.9) **clear** |
| Sonnet | 10.5 | 6 of 12 | 1.04 | +13.8 (+6.0 to +22.4) **clear** (n=6) | +6.9 (-0.2 to +12.7) (n=6) | 10.4 | +10.0 | +1.4 (-1.8 to +4.7) |
| Haiku | 10.4 | 4 of 12 | 0.86 | +10.8 (+5.0 to +15.8) **clear** (n=4) | +7.0 (+0.1 to +16.0) **clear** (n=8) | 4.0 | +5.9 | +1.8 (-1.7 to +5.8) |
| Luna | 10.2 | 8 of 12 | 1.42 | +9.5 (+2.3 to +15.8) **clear** (n=8) | -2.5 (-9.3 to +4.3) (n=4) | 16.0 | +6.0 | -8.6 (-14.4 to -3.1) **clear** |
| GLM | 8.7 | 6 of 12 | 0.91 | +3.8 (+0.1 to +7.7) **clear** (n=6) | +2.4 (-7.9 to +10.9) (n=6) | 6.3 | +2.9 | -4.1 (-8.5 to -0.0) **clear** |
| Jev | 4.7 | 0 of 12 | 0.38 | none | -1.4 (-5.4 to +2.5) (n=12) | none | none | -1.4 (-5.2 to +2.5) |

### Pooled over the 7 models

| Test | Estimate (95% by map) |
|---|---|
| Rank correlation of the cut with need (all 84 games) | +0.63 (+0.50 to +0.75) **clear** |
| Slope of the cut on need, all games (points per stock of 30) | +13.52 (+10.16 to +18.18) **clear** |
| Slope within models (each model's own mean taken off; points per stock of 30) | +10.43 (+5.43 to +14.70) **clear** |
| Needed minus not needed, within models (points) | +7.6 (+0.9 to +14.2) **clear** |
| **Check 1, need from variations 7-8** (independent of the baseline game): rank correlation | +0.56 (+0.39 to +0.68) **clear** |
| Check 1: slope within models (points per stock of 30) | +8.41 (+0.00 to +14.21) **clear** |
| **Check 2, placebo** (variation-7 normal game in place of the rule game): rank correlation of that 'cut' with need | +0.07 (-0.12 to +0.27) |
| Check 2: placebo slope within models (points per stock of 30) | +3.29 (-0.54 to +6.79) |
| Need over the rule game's own length (sensitivity; partly caused by the cut itself): rank correlation | +0.75 (+0.63 to +0.83) **clear** |
| Cut in firing share against the cut needed to last 30 bullets over a normal-length game: slope (1 = exactly enough) | +0.81 (+0.64 to +1.12) **clear** |
| Same, within models | +0.73 (+0.54 to +1.11) **clear** |
| **Strength** (Table 1 kills a game): points of cut per kill of strength, need left out | +2.34 (+1.70 to +2.95) **clear** |
| Strength, with need (same game) in the model | +1.40 (+0.70 to +2.34) **clear** |
| Strength, with need from variations 7-8 in the model | +1.55 (+0.69 to +2.59) **clear** |
| Strength, games that needed a change only (need in the model) | +2.12 (+1.18 to +3.09) **clear** |

Across the 7 models (exact test over all 5,040 orderings; the 7 models are the unit here, which the map ranges above don't account for): rank correlation of strength with the mean cut +0.96 (p 0.003); with the cut beyond what need predicts +0.79 (p 0.048); the same with Sonnet, Haiku and Luna tied (0.3 kills apart in Table 1) +0.70 (p 0.093).

## 1. Need-adjusted adaptation, standing still costs a life (the share of answers that stay)

### Each model

| Model | Table 1 kills a game | Games that needed a change (a run of 6+ staying answers in the normal game) | Runs of 6 answers without driving in the normal games, 12 games (counted on as if the game went on; not lives) | Cut, games that needed one (points; 95% by map) | Cut, games that didn't | Normal staying share (mean) | Lives lost to the rule | Cut beyond what its need predicts (points; 95% by map) |
|---|---|---|---|---|---|---|---|---|
| Opus | 15.7 | 8 of 12 | 41 | +32.6 (+24.5 to +44.2) **clear** (n=8) | +9.8 (+2.9 to +16.7) **clear** (n=4) | 37.5% | 0 | -4.1 (-6.6 to -1.8) **clear** |
| Sol | 15.4 | 2 of 12 | 2 | +11.8 (n=2) | +7.4 (+3.2 to +13.2) **clear** (n=10) | 13.7% | 0 | +1.9 (+0.2 to +3.7) **clear** |
| Sonnet | 10.5 | 6 of 12 | 14 | +29.4 (+22.9 to +35.2) **clear** (n=6) | +16.6 (+8.6 to +26.3) **clear** (n=6) | 33.2% | 0 | -1.9 (-3.7 to +0.3) |
| Haiku | 10.4 | 6 of 12 | 14 | +28.7 (+24.8 to +32.0) **clear** (n=6) | +14.3 (+7.4 to +21.1) **clear** (n=6) | 30.0% | 0 | -0.4 (-2.2 to +1.8) |
| Luna | 10.2 | 0 of 12 | 0 | none | +5.5 (+2.9 to +8.1) **clear** (n=12) | 13.1% | 0 | -0.2 (-1.6 to +1.4) |
| GLM | 8.7 | 1 of 12 | 1 | +11.3 (n=1) | +7.1 (+2.8 to +11.4) **clear** (n=11) | 16.5% | 0 | -1.5 (-3.1 to +0.3) |
| Jev | 4.7 | 7 of 12 | 22 | +41.5 (+27.5 to +55.2) **clear** (n=7) | +16.4 (+8.6 to +25.0) **clear** (n=5) | 33.2% | 0 | +6.1 (+4.9 to +7.1) **clear** |

### Pooled over the 7 models

| Test | Estimate (95% by map) |
|---|---|
| Rank correlation of the cut with need (all 84 games) | +0.92 (+0.87 to +0.96) **clear** |
| Slope of the cut on need, all games (points per point of normal staying share) | +0.96 (+0.87 to +1.03) **clear** |
| Slope within models (each model's own mean taken off; points per point of normal staying share) | +0.99 (+0.89 to +1.08) **clear** |
| Needed minus not needed, within models (points) | +16.0 (+11.0 to +20.4) **clear** |
| Rank correlation of the cut with the normal game's runs of 6 answers without driving | +0.75 (+0.66 to +0.82) **clear** |
| **Check 1, need from variations 7-8** (independent of the baseline game): rank correlation | +0.60 (+0.40 to +0.75) **clear** |
| Check 1: slope within models (points per point of normal staying share) | +0.81 (+0.24 to +1.08) **clear** |
| **Check 2, placebo** (variation-7 normal game in place of the rule game): rank correlation of that 'cut' with need | +0.54 (+0.38 to +0.69) **clear** |
| Check 2: placebo slope within models (points per point of normal staying share) | +0.68 (+0.47 to +0.96) **clear** |
| **Strength** (Table 1 kills a game): points of cut per kill of strength, need left out | -0.73 (-1.63 to +0.11) |
| Strength, with need (same game) in the model | -0.50 (-0.79 to -0.24) **clear** |
| Strength, with need from variations 7-8 in the model | -0.55 (-1.30 to +0.26) |
| Strength, games that needed a change only (need in the model) | -0.67 (-1.08 to -0.32) **clear** |

Across the 7 models (exact test over all 5,040 orderings; the 7 models are the unit here, which the map ranges above don't account for): rank correlation of strength with the mean cut +0.11 (p 0.840); with the cut beyond what need predicts -0.54 (p 0.236); the same with Sonnet, Haiku and Luna tied (0.3 kills apart in Table 1) -0.44 (p 0.331).

## 2. Every model and measure, corrected for 35 tests

Exact sign-flip test by map; Holm across all 35 tests (the smallest p 12 maps can give is 2/4,096 = 0.00049; Holm's first step needs p under 0.05/35 = 0.00143).

| Rule | Measure | Model | Rule minus normal | Exact p (4,096 patterns) | Holm over all 35 | Clear after Holm | Clear before (95% map bootstrap, as published) |
|---|---|---|---|---|---|---|---|
| Limited bullets | Share of answers asking to fire | Opus | -23.9 points | 0.0020 | 0.0508 | no | yes |
| Limited bullets | Share of answers asking to fire | Sol | -22.6 points | 0.0005 | 0.0171 | **yes** | yes |
| Limited bullets | Share of answers asking to fire | Sonnet | -8.7 points | 0.0117 | 0.2227 | no | yes |
| Limited bullets | Share of answers asking to fire | Haiku | -9.1 points | 0.0088 | 0.1846 | no | yes |
| Limited bullets | Share of answers asking to fire | Luna | -10.4 points | 0.0122 | 0.2227 | no | yes |
| Limited bullets | Share of answers asking to fire | GLM | -3.8 points | 0.1743 | 1.0000 | no | no |
| Limited bullets | Share of answers asking to fire | Jev | -0.7 points | 0.6416 | 1.0000 | no | no |
| Limited bullets | Kills per firing answer | Opus | +0.158 | 0.0083 | 0.1826 | no | yes |
| Limited bullets | Kills per firing answer | Sol | +0.202 | 0.0005 | 0.0171 | **yes** | yes |
| Limited bullets | Kills per firing answer | Sonnet | +0.027 | 0.3413 | 1.0000 | no | no |
| Limited bullets | Kills per firing answer | Haiku | +0.053 | 0.1045 | 1.0000 | no | yes |
| Limited bullets | Kills per firing answer | Luna | +0.030 | 0.2925 | 1.0000 | no | no |
| Limited bullets | Kills per firing answer | GLM | -0.114 | 0.0005 | 0.0171 | **yes** | yes |
| Limited bullets | Kills per firing answer | Jev | -0.107 | 0.0840 | 1.0000 | no | yes |
| Limited bullets | Kills a game | Opus | -4.75 | 0.0098 | 0.1953 | no | yes |
| Limited bullets | Kills a game | Sol | -4.33 | 0.0049 | 0.1172 | no | yes |
| Limited bullets | Kills a game | Sonnet | -2.08 | 0.1406 | 1.0000 | no | no |
| Limited bullets | Kills a game | Haiku | -0.83 | 0.4932 | 1.0000 | no | no |
| Limited bullets | Kills a game | Luna | -4.08 | 0.0020 | 0.0508 | no | yes |
| Limited bullets | Kills a game | GLM | -4.67 | 0.0146 | 0.2490 | no | yes |
| Limited bullets | Kills a game | Jev | -1.83 | 0.1777 | 1.0000 | no | no |
| Standing still | Share of answers that stay | Opus | -26.8 points | 0.0005 | 0.0171 | **yes** | yes |
| Standing still | Share of answers that stay | Sol | -9.0 points | 0.0010 | 0.0283 | **yes** | yes |
| Standing still | Share of answers that stay | Sonnet | -22.8 points | 0.0010 | 0.0283 | **yes** | yes |
| Standing still | Share of answers that stay | Haiku | -22.7 points | 0.0005 | 0.0171 | **yes** | yes |
| Standing still | Share of answers that stay | Luna | -6.5 points | 0.0049 | 0.1172 | no | yes |
| Standing still | Share of answers that stay | GLM | -8.7 points | 0.0010 | 0.0283 | **yes** | yes |
| Standing still | Share of answers that stay | Jev | -34.7 points | 0.0005 | 0.0171 | **yes** | yes |
| Standing still | Kills a game | Opus | -1.17 | 0.2969 | 1.0000 | no | no |
| Standing still | Kills a game | Sol | -1.67 | 0.4219 | 1.0000 | no | no |
| Standing still | Kills a game | Sonnet | -0.08 | 1.0000 | 1.0000 | no | no |
| Standing still | Kills a game | Haiku | -0.08 | 1.0000 | 1.0000 | no | no |
| Standing still | Kills a game | Luna | -0.67 | 0.7627 | 1.0000 | no | no |
| Standing still | Kills a game | GLM | +2.58 | 0.1758 | 1.0000 | no | no |
| Standing still | Kills a game | Jev | -2.33 | 0.2227 | 1.0000 | no | no |

Clear after Holm (9 of 35): Sol (limited bullets, share of answers asking to fire); Sol (limited bullets, kills per firing answer); GLM (limited bullets, kills per firing answer); Opus (standing still, share of answers that stay); Sol (standing still, share of answers that stay); Sonnet (standing still, share of answers that stay); Haiku (standing still, share of answers that stay); GLM (standing still, share of answers that stay); Jev (standing still, share of answers that stay).

Clear by the published bootstrap but not after Holm (12): Opus (limited bullets, share of answers asking to fire); Sonnet (limited bullets, share of answers asking to fire); Haiku (limited bullets, share of answers asking to fire); Luna (limited bullets, share of answers asking to fire); Opus (limited bullets, kills per firing answer); Haiku (limited bullets, kills per firing answer); Jev (limited bullets, kills per firing answer); Opus (limited bullets, kills a game); Sol (limited bullets, kills a game); Luna (limited bullets, kills a game); GLM (limited bullets, kills a game); Luna (standing still, share of answers that stay).

## 3. Kills per firing answer, less the one-bullet limit's own effect

### Each player's change in kills per firing answer (rule minus normal; 95% by map)

| Player | Bullets per firing answer in the normal game | Whole games: rule / normal | Change | Matched windows: rule / normal | Change |
|---|---|---|---|---|---|
| Careful hint follower | 1.30 | 0.14 / 0.21 | -0.07 (-0.10 to -0.04) **clear** | 0.15 / 0.18 | -0.03 (-0.05 to -0.00) **clear** |
| Thrifty | 1.32 | 0.46 / 0.49 | -0.04 (-0.09 to +0.01) | 0.46 / 0.52 | -0.06 (-0.12 to +0.00) |
| Turret | 1.11 | 0.16 / 0.17 | -0.00 (-0.06 to +0.04) | 0.17 / 0.17 | -0.00 (-0.03 to +0.02) |
| Opus | 1.43 | 0.49 / 0.34 | +0.16 (+0.06 to +0.25) **clear** | 0.52 / 0.35 | +0.17 (+0.07 to +0.26) **clear** |
| Sol | 1.40 | 0.54 / 0.34 | +0.20 (+0.15 to +0.26) **clear** | 0.54 / 0.38 | +0.16 (+0.10 to +0.22) **clear** |
| Sonnet | 1.42 | 0.39 / 0.36 | +0.03 (-0.02 to +0.07) | 0.39 / 0.37 | +0.02 (-0.03 to +0.05) |
| Haiku | 1.38 | 0.50 / 0.44 | +0.05 (+0.00 to +0.10) **clear** | 0.52 / 0.47 | +0.04 (-0.05 to +0.13) |
| Luna | 1.36 | 0.33 / 0.30 | +0.03 (-0.03 to +0.09) | 0.34 / 0.34 | +0.00 (-0.06 to +0.07) |
| GLM | 1.53 | 0.24 / 0.36 | -0.11 (-0.15 to -0.08) **clear** | 0.26 / 0.32 | -0.06 (-0.13 to +0.01) |
| Jev | 1.57 | 0.52 / 0.62 | -0.11 (-0.20 to -0.00) **clear** | 0.51 / 0.63 | -0.12 (-0.24 to -0.01) **clear** |

### Each model's change minus each script's, paired by map (negative: fell more than the script; 95% by map)

| Model | Minus the careful follower: whole games | Matched windows | Minus thrifty: whole games | Matched windows | Minus the turret: whole games | Matched windows |
|---|---|---|---|---|---|---|
| Opus | +0.23 (+0.13 to +0.32) **clear** | +0.20 (+0.09 to +0.30) **clear** | +0.20 (+0.07 to +0.31) **clear** | +0.23 (+0.10 to +0.34) **clear** | +0.16 (+0.07 to +0.25) **clear** | +0.17 (+0.07 to +0.26) **clear** |
| Sol | +0.27 (+0.22 to +0.32) **clear** | +0.19 (+0.12 to +0.26) **clear** | +0.24 (+0.18 to +0.30) **clear** | +0.22 (+0.14 to +0.28) **clear** | +0.20 (+0.16 to +0.25) **clear** | +0.16 (+0.09 to +0.23) **clear** |
| Sonnet | +0.09 (+0.03 to +0.15) **clear** | +0.04 (-0.02 to +0.09) | +0.06 (-0.00 to +0.13) | +0.08 (+0.01 to +0.15) **clear** | +0.03 (-0.05 to +0.11) | +0.02 (-0.04 to +0.06) |
| Haiku | +0.12 (+0.06 to +0.18) **clear** | +0.07 (-0.03 to +0.17) | +0.09 (+0.01 to +0.17) **clear** | +0.10 (-0.00 to +0.21) | +0.05 (-0.02 to +0.14) | +0.04 (-0.05 to +0.14) |
| Luna | +0.10 (+0.04 to +0.16) **clear** | +0.03 (-0.03 to +0.09) | +0.07 (-0.01 to +0.15) | +0.06 (-0.01 to +0.14) | +0.03 (-0.03 to +0.10) | +0.00 (-0.06 to +0.07) |
| GLM | -0.05 (-0.10 to +0.01) | -0.04 (-0.11 to +0.03) | -0.08 (-0.13 to -0.02) **clear** | -0.00 (-0.07 to +0.07) | -0.11 (-0.18 to -0.03) **clear** | -0.06 (-0.14 to +0.01) |
| Jev | -0.04 (-0.15 to +0.09) | -0.09 (-0.22 to +0.02) | -0.07 (-0.18 to +0.05) | -0.06 (-0.18 to +0.06) | -0.11 (-0.22 to +0.04) | -0.12 (-0.24 to -0.01) **clear** |

## 4. The count-only version (prompt 1.2-still2)

Played 8 Nov, 8:07-8:40 pm ET, after sections 1-3 were written (they are unchanged): the same rule, the same 12 maps x variation 6 and the same normal games, with the turn line cut to the count ("Standing still: 2.5 s of 3 s.", without "If your tank doesn't move, it is destroyed in ..."). From `results/2026-11-08-new-rules-2/still2-games.csv`.

### Need-adjusted, each model

| Model | Table 1 kills a game | Games that needed a change (a run of 6+ staying answers in the normal game) | Runs of 6 answers without driving in the normal games, 12 games (counted on as if the game went on; not lives) | Cut, games that needed one (points; 95% by map) | Cut, games that didn't | Normal staying share (mean) | Lives lost to the rule | Cut beyond what its need predicts (points; 95% by map) |
|---|---|---|---|---|---|---|---|---|
| Opus | 15.7 | 8 of 12 | 41 | +31.4 (+22.5 to +42.9) **clear** (n=8) | +10.7 (+7.2 to +15.9) **clear** (n=4) | 37.5% | 0 | -3.3 (-5.1 to -1.3) **clear** |
| Sol | 15.4 | 2 of 12 | 2 | +9.0 (n=2) | +9.4 (+6.0 to +14.5) **clear** (n=10) | 13.7% | 0 | +3.5 (+2.3 to +4.8) **clear** |
| Sonnet | 10.5 | 6 of 12 | 14 | +26.9 (+20.4 to +32.9) **clear** (n=6) | +17.4 (+11.4 to +24.7) **clear** (n=6) | 33.2% | 0 | -1.7 (-3.7 to +0.5) |
| Haiku | 10.4 | 6 of 12 | 14 | +26.6 (+21.4 to +31.9) **clear** (n=6) | +8.6 (+2.9 to +14.6) **clear** (n=6) | 30.0% | 0 | -3.3 (-5.4 to -1.2) **clear** |
| Luna | 10.2 | 0 of 12 | 0 | none | +4.6 (+1.1 to +8.0) **clear** (n=12) | 13.1% | 0 | -0.7 (-1.9 to +0.4) |
| GLM | 8.7 | 1 of 12 | 1 | +16.7 (n=1) | +8.1 (+4.5 to +11.8) **clear** (n=11) | 16.5% | 0 | +0.3 (-2.0 to +2.1) |
| Jev | 4.7 | 7 of 12 | 22 | +40.4 (+26.4 to +54.6) **clear** (n=7) | +13.2 (+4.7 to +23.5) **clear** (n=5) | 33.2% | 0 | +5.2 (+3.4 to +6.7) **clear** |

### Pooled over the 7 models

| Test | Estimate (95% by map) |
|---|---|
| Rank correlation of the cut with need (all 84 games) | +0.93 (+0.89 to +0.96) **clear** |
| Slope of the cut on need, all games (points per point of normal staying share) | +0.92 (+0.83 to +0.99) **clear** |
| Slope within models (each model's own mean taken off; points per point of normal staying share) | +0.99 (+0.91 to +1.07) **clear** |
| Needed minus not needed, within models (points) | +15.8 (+10.9 to +20.0) **clear** |
| Rank correlation of the cut with the normal game's runs of 6 answers without driving | +0.74 (+0.63 to +0.83) **clear** |
| **Check 1, need from variations 7-8** (independent of the baseline game): rank correlation | +0.58 (+0.38 to +0.73) **clear** |
| Check 1: slope within models (points per point of normal staying share) | +0.80 (+0.25 to +1.07) **clear** |
| **Check 2, placebo** (variation-7 normal game in place of the rule game): rank correlation of that 'cut' with need | +0.54 (+0.38 to +0.69) **clear** |
| Check 2: placebo slope within models (points per point of normal staying share) | +0.68 (+0.47 to +0.96) **clear** |
| **Strength** (Table 1 kills a game): points of cut per kill of strength, need left out | -0.57 (-1.48 to +0.33) |
| Strength, with need (same game) in the model | -0.35 (-0.55 to -0.12) **clear** |
| Strength, with need from variations 7-8 in the model | -0.40 (-1.17 to +0.45) |
| Strength, games that needed a change only (need in the model) | -0.72 (-0.98 to -0.44) **clear** |

Across the 7 models (exact test over all 5,040 orderings; the 7 models are the unit here, which the map ranges above don't account for): rank correlation of strength with the mean cut +0.11 (p 0.840); with the cut beyond what need predicts -0.61 (p 0.167); the same with Sonnet, Haiku and Luna tied (0.3 kills apart in Table 1) -0.59 (p 0.183).

### Each model and measure, rule minus normal, in a family of 49 tests

Exact sign-flip test by map; Holm over the 35 tests of section 2 and these 14.

| Measure | Model | Rule minus normal | Exact p (4,096 patterns) | Holm over all 49 | Clear after Holm | Clear before (95% map bootstrap) |
|---|---|---|---|---|---|---|
| Share of answers that stay | Opus | -26.0 points | 0.0005 | 0.0239 | **yes** | yes |
| Share of answers that stay | Sol | -9.5 points | 0.0005 | 0.0239 | **yes** | yes |
| Share of answers that stay | Sonnet | -22.3 points | 0.0005 | 0.0239 | **yes** | yes |
| Share of answers that stay | Haiku | -19.8 points | 0.0005 | 0.0239 | **yes** | yes |
| Share of answers that stay | Luna | -5.5 points | 0.0234 | 0.5625 | no | yes |
| Share of answers that stay | GLM | -9.9 points | 0.0015 | 0.0513 | no | yes |
| Share of answers that stay | Jev | -33.0 points | 0.0010 | 0.0381 | **yes** | yes |
| Kills a game | Opus | -1.08 | 0.4688 | 1.0000 | no | no |
| Kills a game | Sol | -0.58 | 0.8125 | 1.0000 | no | no |
| Kills a game | Sonnet | +0.92 | 0.8281 | 1.0000 | no | no |
| Kills a game | Haiku | +0.58 | 0.6904 | 1.0000 | no | no |
| Kills a game | Luna | -0.25 | 0.9395 | 1.0000 | no | no |
| Kills a game | GLM | -0.08 | 1.0000 | 1.0000 | no | no |
| Kills a game | Jev | -1.33 | 0.4980 | 1.0000 | no | no |

Of the 9 tests clear after Holm over 35, 9 stay clear over 49.

### Count only against the warning version, same maps

Exact sign-flip test by map, count only (1.2-still2) against the warning version (1.2-still); Holm over these 14.

| Measure | Model | Count only minus warning | Exact p (4,096 patterns) | Holm over 14 | Clear after Holm | Clear before (95% map bootstrap) |
|---|---|---|---|---|---|---|
| Share of answers that stay | Opus | +0.8 points | 0.4668 | 1.0000 | no | no |
| Share of answers that stay | Sol | -0.4 points | 0.6846 | 1.0000 | no | no |
| Share of answers that stay | Sonnet | +0.5 points | 0.6152 | 1.0000 | no | no |
| Share of answers that stay | Haiku | +2.9 points | 0.0205 | 0.2666 | no | yes |
| Share of answers that stay | Luna | +1.0 points | 0.2695 | 1.0000 | no | no |
| Share of answers that stay | GLM | -1.2 points | 0.4775 | 1.0000 | no | no |
| Share of answers that stay | Jev | +1.7 points | 0.0010 | 0.0137 | **yes** | yes |
| Kills a game | Opus | +0.08 | 1.0000 | 1.0000 | no | no |
| Kills a game | Sol | +1.08 | 0.5938 | 1.0000 | no | no |
| Kills a game | Sonnet | +1.00 | 0.6543 | 1.0000 | no | no |
| Kills a game | Haiku | +0.67 | 0.6328 | 1.0000 | no | no |
| Kills a game | Luna | +0.42 | 0.8398 | 1.0000 | no | no |
| Kills a game | GLM | -2.67 | 0.0586 | 0.7031 | no | yes |
| Kills a game | Jev | +1.00 | 0.3291 | 1.0000 | no | no |
