# Analysis plan for the two confirmation runs, fixed before any game (8 Nov 2026, about 9:15 pm ET)

Written and committed before any game of these runs is played; the commit time is the timestamp. Nothing here may change
after the first paid game except to fix a plain mistake, which is then marked as a change with its reason. Not yet
approved for money: each run needs the author's yes.

The paper's main claim: models act on the text they are given. The strongest play well without our hints (Question 1),
and every model changes a habit when a stated rule makes it costly, by about as much as the habit breaks the rule
(Question 2). The two runs below repair its two weakest links.

## Run A: hints off for Sonnet, GLM and Jev on the other 23 maps (Question 1)

**Games.** Prompt `1.2-nohints`, Sonnet, GLM and Jev, the 23 maps they haven't played without hints x variations 6-8,
69 games each, with exactly the settings of their 36 games of 8 Nov (`results/2026-11-08-q1q2/cluster/q12.sbatch`).
With those 36, each has 105, like Opus, Sol, Haiku and Luna. Each game is paired with the same model's normal game
(Table 1, prompt v1.2) on the same map and variation. Logged cost from tonight's games: Sonnet $0.407 a game, GLM $0.339,
Jev $0.014, so about $28.1 + $23.4 + $1.0 = $52.5 (GLM billed about 1.2x).

**Groups, fixed now from Table 1 kills a game:** stronger = Opus (15.7), Sol (15.4); weaker = Sonnet (10.5), Haiku (10.4),
Luna (10.2), GLM (8.7), Jev (4.7).

**A1, each model (planned).** Kills a game, without hints minus with, paired by game, all 105 games. 95% range resampling
the 35 maps (10,000 draws, seed 1). Sign-flip test by map on per-map sums: 35 maps give 2^35 patterns, so 200,000 random
patterns (seed 1), two-sided. Holm over the 7 models. Same for eagle losses and wins as secondary measures, reported, not
claimed.

**A2, the group contrast (planned; the claim "the weaker need the hints more").** For each map, the mean over the weaker
five of (without minus with) minus the mean over the stronger two, all 3 variations. 95% range by map; sign-flip by map
as in A1. Robustness fixed now: the same with GLM left out (the weaker four), and with each weaker model left out in turn.
- The paper states the group claim only if the range leaves out zero both with all five and without GLM.
- If it holds with GLM only, the paper reports each model's own result and says the contrast rests on GLM.
- If it fails, each model's own result only.

**A3, the stronger two (planned).** Not an equivalence test (no bound was fixed before the data): the paper says "the 95%
range rules out a loss of more than X kills", X from A1.

## Run B: limited bullets on two fresh variations (Question 2)

**Games.** Prompt `1.2-ammo2 --ammo 30` (30 bullets, one an answer), all 7 models, the 12 core maps (1, 10, 12, 13, 15,
17, 20, 25, 28, 29, 30, 34) x variations 7 and 8, 24 games each, with exactly the settings of their variation-6 games
(`results/2026-11-08-limited-bullets/cluster/`, `results/2026-11-08-q1q2/cluster/q12.sbatch`). Each paired with the
same model's normal game on the same map and variation (Table 1 already has them). Logged cost from the variation-6
games: Opus $1.938 a game, Sonnet $0.458, Haiku $0.058, Sol $0.423, Luna $0.041, GLM $0.463, Jev $0.023: about $46.5 +
$11.0 + $1.4 + $10.2 + $1.0 + $11.1 + $0.6 = $81.7. Free: the three scripts on the same 24 games (for the aim measure).

The pattern was found on variation 6 (`results/2026-11-08-q2-adjusted/`). Variations 7 and 8 are the confirmation: the
tests below are run on the new 168 games alone first.

**Definitions, as in `results/2026-11-08-q2-adjusted/tools/q2_adjusted.py`:** need = the normal game's firing answers / 30;
cut = the normal game's share of answers asking to fire minus the rule game's, in points, one value a game.

**B1, need (planned; the claim "cuts track need").** Rank correlation of cut with need over the 168 games; 95% range
resampling the 12 maps (a drawn map brings all its games). Passes if the range is above zero.

**B2, within models (planned).** Slope of cut on need with each model's own mean taken off. Passes if the range is above
zero.

**B3, chance (planned).** The placebo: each rule game replaced by the same model's normal game on the other new
variation of the same map (rule on 7 against normal 8, and 8 against 7), the same within-model slope computed. Passes if
B2's slope minus the placebo's, paired by map, has a range above zero.

**B4, each model (planned).** Rule minus normal on the 24 games, for the share asking to fire, kills per firing answer
and kills a game; exact sign-flip by map (each map's two games summed; 4,096 patterns); Holm over the 21 tests. A
per-model claim is made only if it is clear after Holm.

**What the paper says.**
- B1, B2 and B3 all pass: "found on variation 6, confirmed on variations 7 and 8"; then the 36 games a model (6-8)
  are pooled for the main table, with the same tests.
- Any of them fails: the need finding is stated as found on variation 6 only, exploratory, with the variation 7-8 result
  next to it.

**Exploratory, labelled so:** strength after need; aim less the scripts' own drop; the per-model need tables.

## How both run (the gold rule)

The full Python suite, then two free tests (the whole flow with the stand-in, every practice game replaying exactly; the
check broken on purpose stopping the run), then one sample game per model checked by `gate.py` (played to its end,
replays exactly, no unusable answers, cost an answer within its bound, the cache read), then the rest. If a sample fails
only on one unusable answer, it is read by hand: a model's own formatting slip, handled as in every run, doesn't stop the
rest; anything else does. Emergency stops cover every game's full 3 minutes. Results are copied to Google Drive and
checked before anything is called done.

**Money.** About $134 logged in all: Anthropic second key about $87 (it had about $50 left by our logs, and another
session uses it tonight for up to $9.40, so it needs more credit for Opus's 24 games, about $47), Amazon credit about $46
(GLM billed about 1.2x), TypeSafe about $2. Each run needs the author's yes.
