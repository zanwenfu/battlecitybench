# Adaptation measured against each player's own unchanged play (9 Nov 2026; free; exploratory)

Three outside reviews of the paper (`results/2026-11-09-reviews/`) agreed that the adaptation half of the paper was its
weak link: the share of the score kept under a rule mixes adapting with how much the rule binds, and no per-model
adaptation score existed. Two reviewers proposed the same remedy: compare each model's score under the rule with what
its own unchanged play would have scored under the rule, using the logs we have. This folder does that. No model was
called; the tools replay logged games on the engine. Every analysis here was chosen after the games and after the
reviews, so all of it is exploratory.

## 1. Limited bullets: the gain from adapting

    nice -n 10 python3 results/2026-11-09-adaptation/tools/bullets_counterfactual.py      # from the repo root; about 30 s

The 245 rule games (35 maps, variation 6; the six LLMs and Jev) against each player's base game on the same map and
variation. **cf1**, the counterfactual: the base game replayed from its logged answers with the stock of 30 bullets on.
Until the base game's 30th bullet the replay is the base game itself (checked against the log at every turn); then the
gun is empty, the logged answers play on, and the game ends when no bullet is flying. The **gain from adapting** is the
kills under the rule minus cf1's kills. 95% intervals resample the 35 maps.

| Player | Base-game skill (105 games) | Base, these 35 | cf1: unchanged play with the stock | Under the rule | Gain (95% CI) | Stock cut the base game short |
|---|---|---|---|---|---|---|
| Opus | 15.69 | 15.71 | 6.80 | 10.66 | **+3.86** (+2.31 to +5.46) | 33 of 35 |
| Sol | 15.45 | 15.57 | 7.03 | 11.57 | **+4.54** (+3.09 to +6.06) | 32 of 35 |
| Sonnet | 10.53 | 10.34 | 5.54 | 7.20 | **+1.66** (+0.49 to +2.83) | 21 of 35 |
| Haiku | 10.43 | 10.34 | 8.00 | 9.26 | +1.26 (-0.11 to +2.69) | 17 of 35 |
| Luna | 10.24 | 11.74 | 5.54 | 8.00 | **+2.46** (+1.03 to +3.97) | 29 of 35 |
| GLM | 8.67 | 8.31 | 5.26 | 5.49 | +0.23 (-1.23 to +1.69) | 17 of 35 |
| Jev | 4.67 | 5.40 | 5.14 | 4.23 | -0.91 (-1.97 to +0.11) | 2 of 35 |

- **The gains differ between the six LLMs** (a permutation test that shuffles the six gains within each map: p = 0.0001).
- **They follow base-game skill:** Spearman's rho +0.77 over the six LLMs (exact p = 0.10), +0.86 with Jev (p = 0.024).
  The ordering: Sol, Opus, Luna, Sonnet, Haiku, GLM.
- **The rule's second part (one bullet an answer) is not in cf1**, because the base game cannot be replayed under it.
  The scripts settle how much it matters for play that does not adapt: on the same 105 practice games, adding it to the
  stock changes their kills by +0.15 (never moves, fires every answer), +0.64 (careful hint follower) and +0.19 (fires
  only at targets). Less the largest of these, the gains stay clear for Sol (+3.90; +2.45 to +5.42), Opus (+3.22; +1.68
  to +4.82) and Luna (+1.82; +0.39 to +3.33); Sonnet's becomes +1.02 (-0.15 to +2.19), Haiku's +0.62, GLM's -0.41.
- **A generous bound, cf2**: the base game's kills up to its 30th answer that fired, plus 3 turns, as if one bullet an
  answer had stretched the stock while every bullet still counted. It overstates unchanged play (the scripts show the
  one-bullet limit adds well under one kill), and against it only Sol's gain stays clear (+1.74; +0.06 to +3.46). The
  ordering by skill is the same (rho +0.77).
- **The share of the loss won back**, (rule - cf1) / (base - cf1): Opus 43%, Sol 53%, Sonnet 35%, Haiku 54% (wide:
  -6% to 116%), Luna 40%, GLM 7% (-48% to 54%); not defined for Jev, whose base play almost never runs out. It does not
  follow skill clearly (rho +0.49). The gain in kills is the better measure: it counts what adapting is worth in the game.
- **What this changes in the paper.** The share kept (66% to 90%) mixed adapting with how much the stock binds; Jev
  keeps 78% without changing how often it fires because the stock barely binds it (2 of 35 games). The gain separates
  the models, and the stronger models gain more. Under standing still nothing separates the models: no player lost a
  life under the rule, and the rule binds Sol, GLM and Luna in at most 2 of 12 base games (results/2026-11-09-appendix-topics).
- Files: `tools/bullets_counterfactual.py`; `outputs/bullets_counterfactual.txt`; `outputs/bullets_counterfactual.csv`
  (one row per player and map: base, cf1, cf2 and rule kills, the base game's bullets and firing answers, results).

## 2. Does a setting change the gaps between the models? (replaces the six-point rank correlations)

    nice -n 10 python3 results/2026-11-09-adaptation/tools/setting_by_model.py      # a few seconds

For each setting, each LLM's kills on each map minus the common scaling of all six (c = their total in the setting
over their total in the base game on the same games) times its base-game kills on that map. If the setting only scaled
every score, no model would stand apart. Test: the spread of the six models' mean changes, against shuffles of the six
models within each map (10,000; the map is the unit).

| Setting | Maps | Common scaling c | Do the models' changes differ beyond it? | Who stands apart (95% CI excludes zero) |
|---|---|---|---|---|
| Placebo: base game, variation 6 against 7-8 | 35 | 1.02 | p = 0.25 | Luna +2.05 (one of six intervals, as chance allows) |
| Limited bullets | 35 | 0.72 | p = 0.15 | Haiku +1.77 |
| Standing still (count only) | 12 | 0.99 | p = 0.92 | none |
| Real time | 35 | 0.34 | **p = 0.021** | Sol -1.62, Sonnet +1.49 |
| Without hints, all six | 12 (GLM's) | 0.82 | **p = 0.0001** | Opus +2.78, Sol +2.04, GLM -4.84 |
| Without hints, five LLMs | 35 | 0.89 | **p = 0.0001** | Opus +1.33, Sol +1.37, Sonnet -1.90 |

- Removing the hints and playing in real time change the gaps between the models; the two stated rules scale every
  model's score by about the same factor.
- **Read with section 1:** under limited bullets every model keeps about the same share of its score, yet the models
  adapt very differently. The stronger models fire most, so their unchanged play would lose the most to the stock (to
  43% and 45% of their base kills), and they win back the most by changing it (+3.9 and +4.5 kills a game). GLM's
  unchanged play would lose less and it wins back nothing. A uniform share kept hides this, which is why the paper's
  "share kept" and its rank correlations could not show adaptation.
- The placebo shows the test is not trigger-happy (p = 0.25). Per-model intervals are six at a time and uncorrected:
  one of six excludes zero in the placebo.

## 3. What the base-game score measures: agreement with the hint follower

    nice -n 10 python3 results/2026-11-09-adaptation/tools/hint_agreement.py      # about 12 s

Every base-game log stores the exact turn text the model read; the careful hint follower (the paper's scripted player)
reads only that text, so it can be asked what it would have answered on every logged turn (735 games). On the turns where
it follows a hint (42-56% of answers), the share of the player's answers that go the same way and fire the same (for a
dodge: any listed way out). Chance: the same with each answer swapped for a random answer of the same game.

| Player | Base kills | Agree | Chance | Dodge | Right now | Clear shot | Firing spot | Power-up | rho(agreement, kills) over its 105 games |
|---|---|---|---|---|---|---|---|---|---|
| Opus | 15.69 | 53% | 10% | 64% | 54% | 57% | 52% | 49% | -0.04 |
| Sol | 15.45 | 53% | 9% | 64% | 71% | 41% | 44% | 71% | -0.04 |
| Sonnet | 10.53 | 50% | 9% | 92% | 76% | 57% | 37% | 41% | -0.14 |
| Haiku | 10.43 | 62% | 8% | 89% | 87% | 65% | 59% | 41% | -0.14 |
| Luna | 10.24 | 56% | 11% | 69% | 67% | 59% | 49% | 58% | -0.18 |
| GLM | 8.67 | 39% | 8% | 80% | 71% | 40% | 23% | 41% | +0.02 |
| Jev | 4.67 | 19% | 5% | 48% | 46% | 10% | 8% | 28% | +0.15 |

- Every LLM follows the hints far above chance, on about half of the turns where one applies; the two strongest
  models follow them no more than the others (53%) and outscore the hint follower (11.1) by about 4.5 kills a game, so
  their lead does not come from following the hints. Haiku follows them most (62%) and scores about what the hint
  follower scores. Within each model, games with more agreement are not better games (rho -0.18 to +0.02).
- So the base-game score is not a score for following the hints: the hints set a floor that every LLM reaches, and the
  strongest models gain by doing something else on half of the turns.

## 4. How games are lost

    nice -n 10 python3 results/2026-11-09-adaptation/tools/how_games_are_lost.py      # about 50 s

Every base game replayed (735; every turn matches its log; lives lost equal the logs' summaries). No base game ran out of
time: each ended with a win, the eagle lost, or every life lost. Each lost life is sorted by the DANGER and DRIVING
sections of the turn text read before the fatal answer.

Lives lost a game (95% CI over maps):

| Player | All | In a line of fire the hints named | No warning possible | An enemy aiming; did a listed option | A bullet coming; no way out | Ignored a listed way out or option |
|---|---|---|---|---|---|---|
| Opus | 2.04 | **0.30** (0.18-0.42) | 0.96 | 0.46 | 0.20 | 10 of 214 lives (4.7%) |
| Sol | 2.09 | **0.29** (0.18-0.41) | 1.11 | 0.43 | 0.16 | 1 of 219 (0.5%) |
| Sonnet | 2.61 | **0.66** (0.50-0.82) | 0.83 | 0.60 | 0.28 | 5 of 274 (1.8%) |
| Haiku | 2.62 | **0.72** (0.55-0.90) | 1.08 | 0.36 | 0.30 | 0 of 275 |
| Luna | 2.65 | **0.66** (0.50-0.81) | 0.82 | 0.59 | 0.40 | 3 of 278 (1.1%) |
| GLM | 2.58 | **0.92** (0.74-1.11) | 0.85 | 0.43 | 0.24 | 5 of 271 (1.8%) |
| Jev | 2.79 | 0.84 (0.66-1.03) | 1.03 | 0.31 | 0.23 | 29 of 293 (9.9%) |

- Explicit warnings are almost never ignored (0 to 4.7% of the LLMs' lost lives). Losses no hint could foresee are about
  the same for every model (0.8-1.1 a game). **The weaker four lose 0.4-0.6 more lives a game by standing in, or
  driving into, a line of fire that DRIVING had named**: this accounts for most of the gap in lives lost (2.04-2.09
  against 2.58-2.65).
- Lost eagles: Opus 5, Sol 5, Luna 7, Sonnet 16, Haiku 16, GLM 24 (Jev 11). Most came after the warning "THE EAGLE COULD
  BE SHOT BEFORE YOUR NEXT ANSWER" in the turn of the loss or one of the two before (GLM 17 of 24, Sonnet 13 of 16,
  Haiku 14 of 16).
- The categories are read from the turn text with fixed patterns; "in a named line of fire" includes lines that DRIVING
  names but DANGER does not (an enemy facing along the tank's line without a clear shot yet).

## 5. What the models write and what they do (limited bullets, 35 maps)

    nice -n 10 python3 results/2026-11-09-adaptation/tools/say_and_do.py      # about 12 s

Each answer carries a one-line plan. Word rules copied unchanged from `results/2026-11-08-limited-bullets/tools/followups.py`
(STOCK: words that only make sense about a stock of bullets; SAVING: STOCK plus save, waste, spend, wisely); the base game,
which has no stock, gives the false-positive level. The 245 rule games (every stored copy of a game is identical) against
each player's base game on the same map and variation.

| Player | Plans naming the stock: rule / base | Plans about saving: rule / base | Fire asked: base | Rule, saving plan | Rule, other plans | Cut in other plans, points (95% CI) |
|---|---|---|---|---|---|---|
| Opus | 18.2% / 0.0% | 34.1% / 0.9% | 47.5% | 5.3% | 35.2% | **-12.3** (-16.3 to -8.1) |
| Sol | 57.3% / 0.0% | 66.0% / 3.7% | 45.3% | 12.1% | 46.7% | +1.4 (-3.5 to +6.8) |
| Sonnet | 16.6% / 0.1% | 21.0% / 0.2% | 38.2% | 3.9% | 33.8% | **-4.5** (-7.6 to -1.3) |
| Haiku | 3.0% / 0.1% | 4.1% / 0.3% | 33.3% | 9.0% | 26.8% | **-6.5** (-10.1 to -2.9) |
| Luna | 10.3% / 0.1% | 21.1% / 4.4% | 44.0% | 6.2% | 41.4% | -2.6 (-6.3 to +1.3) |
| GLM | 3.8% / 0.0% | 4.3% / 0.2% | 33.5% | 25.4% | 27.4% | **-6.1** (-8.6 to -3.6) |
| Jev | 0% / 0% | 0% / 0% | 11.7% | - | 12.6% | +1.0 (-0.9 to +2.8) |

- **Three patterns.** Sol puts its change into words: in answers whose plan does not mention saving it fires as often as
  in the base game, and its plans name the stock in 57% of answers. Opus, Haiku and Sonnet also change play that the plan
  does not mention (Haiku names the stock in 3% of its plans, yet fires 6.5 points less in the other answers). GLM's words
  and actions disagree: when its plan talks about saving, it still asks to fire in 25% of those answers, about as often
  as in its other answers (27%), while its unspoken cut is clear.
- So the plans are an incomplete and sometimes unfaithful account of what the models do: naming the rule is neither
  needed for a change in play (Haiku, Opus) nor enough for one (GLM). Read with section 1: GLM is also the LLM whose
  change brings no gain in kills.
- The plan is written with the answer, so agreement between words and action shows consistency, not cause.

## 6. Headline scores for the base game

    python3 results/2026-11-09-adaptation/tools/headline_scores.py      # a few seconds

Normalised score as Atari's human-normalised score (Mnih et al. 2015): 100 x (kills - random moves) / (search that sees
the future - random moves), anchors 0.32 and 19.99 kills over the same 105 games. Kills a minute: no ceiling. 95% CIs over maps.

| Player | Kills | Normalised (95% CI) | Kills a minute (95% CI) | Wins | Eagles lost | Games at 20 kills |
|---|---|---|---|---|---|---|
| Search that sees the future | 19.99 | 100 | 19.00 | 105 | 0 | 104 |
| Search that knows the enemies' plans | 17.47 | 87.2 (80.8-92.6) | 15.18 | 71 | 16 | 67 |
| **Opus** | 15.69 | **78.1** (70.8-84.8) | 14.87 (14.08-15.59) | 54 | 5 | 50 |
| **Sol** | 15.45 | **76.9** (70.5-83.1) | 16.19 (15.65-16.72) | 49 | 5 | 47 |
| Search, no enemy plans | 15.32 | 76.3 | 13.91 | 46 | 32 | 43 |
| The game's own AI | 15.07 | 75.0 | 14.35 | 41 | 11 | 38 |
| Search, rules text only | 12.68 | 62.8 | 13.45 | 24 | 24 | 22 |
| Careful hint follower | 11.06 | 54.6 (47.5-61.5) | 11.60 | 12 | 20 | 10 |
| **Sonnet** | 10.53 | **51.9** (44.6-59.3) | 12.39 (11.31-13.38) | 8 | 16 | 6 |
| **Haiku** | 10.43 | **51.4** (44.8-58.5) | 10.96 (10.06-11.85) | 11 | 16 | 9 |
| **Luna** | 10.24 | **50.4** (42.1-58.8) | 12.19 (11.13-13.15) | 18 | 7 | 15 |
| Tank that never moves (turret) | 9.25 | 45.4 (37.2-53.8) | 8.41 (7.14-9.62) | 9 | 64 | 9 |
| **GLM** | 8.67 | **42.4** (35.2-50.0) | 10.79 (9.53-11.96) | 4 | 24 | 4 |
| Jev | 4.67 | 22.1 | 7.15 | 1 | 11 | 1 |
| The game's own AI at the models' pace | 3.45 | 15.9 | 6.56 | 0 | 7 | 0 |
| Random moves | 0.32 | 0 | 1.21 | 0 | 97 | 0 |

- **"Four LLMs score about what a tank that never moves scores" holds for kills only.** On kills a minute every LLM is
  clearly faster than that tank (10.8-12.4 against 8.4, CIs apart), and the tank loses its eagle in 64 of 105 games
  against 5-24 for the LLMs. The paper must say which measure it means.
- **Headroom:** the search that sees the future reaches 20 kills in 104 of 105 games and 19.0 kills a minute; the best
  LLM is at 78 on the normalised score and 16.2 kills a minute. Kills a minute keeps separating the top: Sol is faster
  than Opus (16.2 against 14.9, CIs apart) though they are level on kills.

## 7. How the harness treats answers (from the code, for the paper's setup section)

Read from `python/battle_city_bench/llm/claude.py`, `openai_compat.py`, `typesafe.py`, `seats.py` and `run.py`:
- The answer must match a JSON schema (structured output). An answer that cannot be used (not valid JSON, a refusal, or
  the output limit reached before the answer) makes the tank stand still for that turn, and the next turn's outcome line
  says "YOUR REPLY WAS UNUSABLE (...), so you stood still". After 5 unusable answers in a row the game stops.
- In the 735 base games: **1 unusable answer in 76,385** (Sonnet: a drive of 0.0 cells). No base game stopped or ended in
  an error; every one ended as won, eagle lost, or all lives lost.
- Requests: a 120 s timeout per attempt and up to 5 retries by the provider's SDK; when the provider reports its rate
  limit or overload, further waits of 10, 20, 40, 60, 60, 60 and 60 s. In turn mode the game waits, so waits change nothing
  in the game; in real time the wait counts as thinking time.
- Sampling: no temperature or top-p is set, so each provider's default applies. Claude: adaptive thinking, the effort
  setting, 16,000 output tokens at most (thinking included), the rules sent as a cached system prompt. OpenAI-compatible
  routes: the `reasoning_effort` setting. Claude's server-side refusal fallback is on for Opus and Sonnet on the Anthropic
  API and off on Bedrock (which does not accept the field).

## 8. The limit the replay leaves out: one bullet an answer (10 Nov, after the third round-2 review)

`tools/one_bullet_check.py` (free, about a minute; writes `outputs/one_bullet_check.{txt,json}`). The gain from adapting
in section 1 is measured against cf1, the base game replayed with the stock alone. The rule also allows one bullet an
answer, which a base game cannot be replayed under. The check measures it on the same base games (35 maps, variation 6)
and on the scripted players' base games, which it also plays again as programs on the same maps: with no limit (they
give their logged base games, checked), with the stock alone (they give cf1, checked) and under the full rule (their
true unchanged play under it).

| Player | Share of the first 30 bullets that were a 2nd or later bullet of one answer | cf1 | cf2 | cf2 - cf1 |
|---|---|---|---|---|
| Opus | 26% | 6.80 | 10.03 | +3.23 |
| Sol | 28% | 7.03 | 9.83 | +2.80 |
| Sonnet | 28% | 5.54 | 7.51 | +1.97 |
| Haiku | 24% | 8.00 | 9.40 | +1.40 |
| Luna | 24% | 5.54 | 8.26 | +2.71 |
| GLM | 32% | 5.26 | 6.94 | +1.69 |
| Jev | 34% (3 games reach 30 bullets) | 5.14 | 5.40 | +0.26 |
| Scripted (careful hint follower) | 16% | 3.66 | 4.80 | +1.14 |
| Turret | 9% | 3.49 | 4.00 | +0.51 |

The scripts' true score under the full rule on these games: hint follower 3.83 (the limit adds +0.17 to the stock
alone; cf2 overstates by +0.97), turret 3.51 (+0.03; cf2 overstates by +0.49). A third estimate, cf3 (the logged answers
replayed open loop under the full rule), is badly low for the models (2.0 to 4.1, below cf1 by 2.3 to 4.2) because the
answers play on in a game that has drifted; it is not used.

Reading: the gain over cf1 is an upper estimate and the gain over cf2 a lower one. Against cf2 (section 1's table):
Sol +1.74 (+0.06 to +3.46), Opus +0.63 (-0.94 to +2.23), Sonnet -0.31, Haiku -0.14, Luna -0.26, GLM -1.46; the gains
differ at p = 0.053; rho with skill +0.77. For the scripts the truth lies near cf1, but the models fire about twice as
many extra bullets, so their true gains are less certain. The paper now says this in the abstract, introduction,
section 5, conclusion and limitations. A rule with the stock alone (prompt 1.2-ammo) would make the measure exact; that
needs paid games and is the author's decision.

`tools/middle_vs_refs.py` (free): the four weaker LLMs against the tank that never moves and the scripted player, paired
by map with Holm over four (`outputs/middle_vs_refs.txt`). Against the tank: Sonnet +1.29, Haiku +1.18, Luna +0.99,
GLM -0.58, none significant. Against the scripted player: GLM -2.39 (Holm p = 0.0003); the others -0.52 to -0.82, not
significant.

`tools/setting_by_model.py` now also gives each model's sign-flip test within a setting, with Holm over the models; the
paper's gaps table uses it (the uncorrected column had flagged Luna in the placebo).
