# Free re-analyses for the claims table (Mon 7 Dec 2026)

**What this is.** Three free re-analyses that the claims table needs (paper plan, `docs/paper_plan.md`, section 6, row
A1): (a) which agents the solo score tells apart, with hints on and with hints off; (b) each model against players with
no model held to that model's own answer delays; (c) lost bases beside standing still in the talk games, and whether
requests to hold come before lost bases.

**Cost.** None. Saved data only. No game is played, no model is called, nothing runs on the cluster.

**Agents.** Opus (Claude Opus 5.5), Sol (gpt-6.1-sol), Sonnet (Claude Sonnet 5.5), Haiku (Claude Haiku 5.5), Luna
(gpt-6-luna), GLM (GLM 5, open weights) and Jev (TypeSafe Jev 1.14). Jev is not an LLM: it is TypeSafe's hosted
decision model, which picks among named options.

**Labels.** No committed plan covers the tests below, except where a rule says so. So every result here is
*exploratory* unless its rule names a plan.

## The rules, written before any number was computed (Mon 7 Dec 2026, 8:22 pm ET)

Nothing in parts (a), (b) and (c) below had been computed when these rules were written. Some numbers they reproduce
were already known from earlier folders; the rules say which.

### (a) Which agent pairs the solo score tells apart, hints on and hints off

- **Data.** `results/paper/per_game.csv`. Hints on: table `common105`, 105 games an agent (35 maps x variations 6-8).
  Hints off: table `nohints`, 105 games an agent, except GLM with 36 (the 12 core maps x variations 6-8).
  `results/paper/make_tables.py` built both from the validated logs; the hints-off games come from the folders
  2026-11-04-hints-off, 2026-11-05-hints-off-frontier, 2026-11-08-q1q2 and 2026-11-08-final-runs.
- **Data check first.** Each agent's kills a game lost without hints must equal the R2 table of
  `results/2026-11-08-final-runs/final-reading.md` (Opus +0.35, Sol +0.29, Haiku +2.08, Sonnet +3.03, Luna +0.94,
  Jev +1.55, GLM +6.67 on its 36 games). If any differs, stop part (a) and report it.
- **Pairs.** All 21 pairs of the seven agents. For a pair A and B: A's kills minus B's kills in the same game (same map
  and variation), averaged over the games. Hints on: all 105 games for every pair. Hints off: 105 games, or the 36
  core-map games for the six pairs with GLM.
- **Interval.** 95% percentile interval, maps resampled with all their games (10,000 draws, seed 0;
  `cluster_boot` in `results/2026-11-04-statistics/tools/stats.py`).
- **Test.** Exact two-sided sign-flip test on each map's summed difference (`signflip` in the same file), the test the
  4 Nov statistics used. Holm over the 21 pairs, separately in each condition. A pair **separates** if its Holm p is
  below 0.05.
- **Tiers.** The tiers the draft states (`paper/draft.md`, Part VI, "Tiers"): top = Opus, Sol; middle = Sonnet, Haiku,
  Luna, GLM; bottom = Jev. That makes 14 pairs across tiers and 7 pairs inside a tier.
- **Verdict, per condition.** The claim "the solo score tells apart only broad tiers" fits a condition if (1) all 14
  pairs across tiers separate, in the tiers' direction, and (2) no pair inside a tier separates. If (1) fails, the
  pairs that fail are named. If (2) fails, the pairs inside a tier that separate are named: there the score tells apart
  more than the tiers.
- **Reported beside it, no verdict.** (i) Wins (1 for a won game), the same way, Holm over its own 21. (ii) Both
  conditions on the same 36 core-map games for all 21 pairs, Holm over 21 in each, to show how much of a difference
  between the conditions comes from GLM's smaller hints-off set.
- **Already known before this rule:** the hints-on separations among 15 players (4 Nov statistics, Holm over 105 pairs:
  the 21 pairs here are a subset, tested in a smaller family). The hints-off pair results were never computed.
- **Label:** exploratory.

### (b) Each model against players with no model held to its own answer delays

- **Reuse.** This analysis exists: `results/2026-11-06-search-players/comparison.md`, section "Each model against a
  search held to that model's own delays", built by that folder's `tools/compare.py` (6-7 Nov). It is the analysis the
  draft mentions (`paper/draft.md`, "Held to each model's own delays, answer by answer"). Each search game took the
  delays of the model's game on that map, answer by answer (`delays/*.json`).
- **What exists and what does not.** Only four players with no model were held to the models' own delays, all of them
  searches: no enemy plans with thinking limited to the delay (`per-game/rt-seq-*`) or free (`rt-seqfree-*`), and rules
  text only, limited (`rt-rules-seq-*`) or free (`rt-rules-seqfree-*`). No hand-written script (the never-moving tank,
  the careful script, the aim script) was played on a model's own delays, only at fixed delays. So for scripts the
  nearest fixed delay is the closest saved comparison, and no new games are made.
- **What is recomputed.** From the per-game files, for all 11 settings (the seven agents at their main setting, and
  Opus, Sol, Luna and Haiku at low effort), on the 35 games (every map, variation 6), paired by map: (i) the model minus
  each of the four searches on its delays; (ii) each search on the model's delays minus the never-moving tank at the
  nearest fixed delay; (iii) the model minus the tank at the nearest fixed delay. 95% interval resampling maps (10,000
  draws, seed 0, the `boot` helper of `results/2026-11-04-hints-off/tools/compare.py`, as `comparison.md` used); exact
  sign-flip p; Holm over each column's 11 settings, the families `comparison.md` used. The mean seconds an answer per
  setting from `delays/*.json` (frames / 60), beside the seconds `comparison.md` states.
- **Check.** Every recomputed number must equal `comparison.md` to its printed digits. Any mismatch is reported, not
  hidden.
- **Verdicts.** "Every model scores below a tank that never moves" fits if, for each of the seven main settings, the
  model minus the tank at the nearest delay is below 0 with Holm p below 0.05. "A delay alone does the same to a player
  with no model" is judged per search: the count of settings (of 11, and of the seven main ones) where the search on
  that model's delays is below the tank with Holm p below 0.05; it fits a search only if all seven main settings are.
- **Output for the figure.** A plot-ready table per setting: seconds an answer, the model's real-time kills, the four
  searches on its delays, the tank at the nearest fixed delay.
- **Labels:** the model's drop below the tank is planned (paper plan, S2); the searches on the models' delays are
  exploratory (the delay-only control). *Corrected after the fresh-reader check (7 Dec, 8:50 pm ET):* the plan's
  "Drop planned" (S2) means the drop from turn mode to real time, not the drop below the tank. The comparison with the
  tank was fixed in the 13 Nov plan with no direction, so it is descriptive.

### (c) Talk: lost bases beside standing still, and hold requests before lost bases

- **Data.** The 105 paired Haiku team games (maps 1-35 x variations 6-8), loaded exactly as
  `results/2026-11-18-review4-checks/tools/review4_checks.py` loads them. Talk arm (prompt `1.2-talk`): the talk test's
  archives for variation 6 (`results/2026-11-14-talk-test/outputs/`) and the replication's `rep_runs.tar.xz` for 7-8.
  No-talk arm: the talk test's no-talk games for 6 and `results/2026-11-15-haiku-team-power/outputs/haiku78_runs.tar.xz`
  for 7-8. Extracted to the session's scratch folder, outside the repository, and deleted afterwards.

**c1, lost bases beside standing still.**
- Reproduce the 18 Nov numbers with the same code and seeds: base lost 25 against 15 games (+9.5 points, +1.0 to
  +19.0), standing still 62.7% against 45.3% of answers (mean of games), and the slopes within map and arm.
- Then split the base-lost count and standing still by seed: variation 6 (the first 35 pairs) and variations 7-8 (the
  70 new pairs). Descriptive, no test.
- **Labels:** standing still held out and replicated (its planned tests are in the talk-test and replication folders);
  lost bases exploratory.

**c2, do hold requests come before lost bases?**
- **Hold request.** A message that the listening check's classifier (`cue` in
  `results/2026-11-15-listening-check/tools/listening.py`, unchanged since 15 Nov) labels "hold": it asks the reader
  ("you" or the reader's name) to hold, stay, guard, defend, protect, cover, wait, camp or sit, and does not ask it to
  move.
- **Unit.** A reader-turn, as in the listening check: a tank on the field at turn t (its turn text does not say
  DESTROYED) that has read its teammate's message from turn t-1, for t from the game's second turn on. Its label is the
  class of that message (hold, move, neutral, both, or none sent).
- **Measure.** The hold share: the reader-turns whose message read is a hold request, over all reader-turns.
- **Window.** The last W = 20 turns of a game (10 s of game time): turns T-19 to T, where T is the game's last turn. The
  base was hit within the 30 frames after the answers of turn T.
- **Main statistic, D.** For each talk game k that ended with the base lost: h_k is its hold share in its last 20
  turns; c_k is the pooled hold share at the same turn numbers in every talk game that did not end with the base lost
  and was still being played then (its last turn is T_k or later), from any map and variation. D is the mean over the
  games k of (h_k - c_k), in points. A game k with no such control is dropped and counted.
- **Interval.** 95% percentile, maps resampled (10,000 draws, seed 1, as the talk tools). In each draw both the
  base-lost games and the control games come from the drawn maps, each as often as its map is drawn. Draws with no
  base-lost game are skipped and counted.
- **Verdict.** Hold requests come before lost bases more often than at the same time in other games if the interval
  lies above 0; less often if it lies below 0; otherwise no detectable difference.
- **Reported beside it, no separate verdict.** W = 10 and W = 40 turns; "both" counted as hold; and a within-game
  baseline (h_k minus the same game's hold share before its window). Also the number of hold requests read in the
  windows, and how many windows hold at least one.
- **What it cannot show.** Order in time is not cause: a tank may ask its teammate to hold because it already sees the
  threat.
- **Label:** exploratory.

## Results (computed 8:24-8:29 pm ET, after the rules above)

Run times on the laptop, at low priority: (a) 7 s, (b) 7 s, (c) 29 s. The talk archives were extracted to the session's
scratch folder and deleted after the run.

### (a) Results: which agent pairs the solo score tells apart

Files: `outputs/s1_pairs.md` (every pair), `outputs/s1_pairs.csv`, `outputs/s1_pairs_summary.json`; tool
`tools/s1_pairs.py`. **Label: exploratory.**

- **Data check passed.** Each agent's loss without hints matches the R2 table of `final-reading.md` to two decimals.
- **Hints on (kills; 105 games a pair).** 15 of 21 pairs separate.
  - All 14 pairs across tiers separate, in the tiers' direction. The top two lead the middle by 4.9 to 7.0 kills a game.
  - Inside the tiers, one pair separates: Sonnet above GLM, +1.87 kills (+0.76 to +3.01), Holm 0.018. Haiku and Luna
    above GLM come close (Holm 0.069 and 0.057).
  - Opus and Sol do not separate (+0.24; -1.08 to +1.53). Sonnet, Haiku and Luna are within 0.3 kills of each other.
  - **Verdict: does not fit.** Condition (1) holds: every pair across tiers separates. Condition (2) fails on one
    pair: the score also puts GLM below Sonnet.
- **Hints off (kills; 105 games a pair, 36 for the pairs with GLM).** 17 of 21 pairs separate.
  - The top two still separate from every other agent (+5.9 to +13.6 kills).
  - The tiers break. First, GLM falls to Jev's level: GLM minus Jev is -0.58 (-1.64 to +0.56), not separated.
    GLM is far below Sonnet, Haiku and Luna (5.8 to 7.7 kills; Holm 0.009 or lower).
  - Second, Sonnet falls below Luna: -1.79 kills (-2.99 to -0.60), Holm 0.040.
  - **Verdict: does not fit.** Without hints the score tells apart three groups: Opus and Sol; then Luna, Haiku and
    Sonnet; then GLM and Jev. Inside the middle group, Luna is above Sonnet.
- **Both conditions on the same 36 core-map games (reported beside it).**
  - Hints on, the tiers fit exactly: 14 of 14 pairs across tiers separate, none inside (Sonnet above GLM +2.33, Holm
    0.18).
  - Hints off, GLM again sits with Jev and below the other three middle agents. Sonnet and Luna do not separate on these
    games (-1.89, Holm 0.53).
  - So GLM below Sonnet with hints on needs all 105 games. GLM's gap without hints is large enough to show on its 36 games.
- **Wins (reported beside it).** Hints on: 11 of 21 pairs separate, none inside a tier. Of the middle four, only Luna
  separates from Jev on wins (+0.16 wins a game, +0.10 to +0.24; Holm 0.0027). Sonnet, Haiku and GLM do not, because
  almost nobody below the top two wins (middle 0.04 to 0.17 wins a game, Jev 0.01). Hints off: 8 of 21.
- **One pair depends on the family size.** Sonnet above GLM is clear with Holm over these 21 pairs. The 4 Nov
  statistics used Holm over 105 pairs of 15 players and did not separate them (`results/2026-11-04-statistics/outputs/report.md`,
  table "Not separated from": Sonnet's row lists GLM, and GLM's lists Sonnet).

### (b) Results: each model against players with no model held to its own delays

Files: `outputs/s2_own_delay.md`, `outputs/s2_own_delay.csv` (plot-ready, one row per setting); tool
`tools/s2_own_delay.py`.

- **Reused, not rebuilt.** The analysis exists in `results/2026-11-06-search-players/comparison.md`. All 110 cells
  recomputed from the per-game files (for 11 settings: the model minus each of the four searches, each search minus the
  tank, the model minus the tank, and the model's kills) equal `comparison.md` digit for digit.
- **Seconds an answer.** The values `comparison.md` states match the mean of the replayed delays to within 0.05 s,
  except Luna at medium effort (15.5 stated, 15.9 in the delay file). Nearest fixed delays do not change.
- **No script was held to a model's own delays.** Only the four searches were. The never-moving tank, the aim script
  and the careful script played fixed delays only; the table gives them at the nearest fixed delay.
- **Every model scores below the never-moving tank** at the nearest fixed delay: 7 of 7 main settings and 11 of 11
  settings, each clear after Holm (3.9 to 8.5 kills below). **Verdict: fits. Label: descriptive** (corrected after the
  fresh-reader check; first written as "planned"): the plan's "Drop planned" means the drop from turn mode to real time
  (S2.1), and the 13 Nov plan fixed this comparison with no direction.
- **The delay-only control** (each search on a model's own delays, minus the tank at the nearest fixed delay). **Label:
  exploratory.**

| Player with no model, on each model's delays | Clearly below the tank: main settings | All 11 settings | Fits the rule |
|---|---|---|---|
| Search, rules text only, thinking limited to the delay | 7 of 7 (-4.49 to -6.23) | 11 of 11 | yes |
| Search without enemy plans, thinking limited | 6 of 7 (not on Sonnet's delays: -2.03, Holm 0.11) | 8 of 11 | no |
| Search, rules text only, free thinking | 6 of 7 (not on Jev's delays: -0.57, Holm 0.65) | 10 of 11 | no |
| Search without enemy plans, free thinking | 2 of 7 (on Jev's delays it is above the tank: +2.09, Holm 0.15) | 3 of 11 | no |

- **What this means for S2.** "A delay alone does the same to a player with no model" holds for a search that knows
  only the rules text and must think within its delay. It does not hold in full for the search without enemy plans (it
  knows the enemy code, but not the enemies' current plans), or for a search that thinks for free. The paper has to name the player it means.
- **Models against the searches on their own delays (main settings).** No model is clearly above any of the four.
  Against the limited rules-text search, only GLM is clearly below (-2.66; -3.97 to -1.46); the other six are within
  1.6 kills, not clear. Against the limited search without enemy plans, Haiku, Sonnet and GLM are clearly below (-3.49
  to -4.86).

### (c) Results: talk, lost bases and hold requests

Files: `outputs/talk_holds.md`, `outputs/talk_holds.json`; tool `tools/talk_holds.py`.

**c1, lost bases beside standing still.** The 18 Nov numbers reproduce exactly.

| Measure, 105 paired games | Talk | No talk | Talk minus no talk | Label |
|---|---|---|---|---|
| Standing still, share of answers (mean of games) | 62.7% | 45.3% | +17.4 points (planned tests: +14.3 on the held-out maps 13-35, +18.9 on the 70 new games) | held out, replicated |
| Base lost | 25 games | 15 games | +9.5 points (+1.0 to +19.0) | exploratory |
| Wins | 53 | 59 | -5.7 points (-14.3 to +2.9) | planned |

- Across games of the same map and arm, 10 more points of standing still go with +6.0 points of base losses (-0.8 to
  +14.1): not clear.
- By seed (descriptive): the base was lost 7 against 5 times on the first 35 pairs, and 18 against 10 times on the 70
  new pairs. Standing still was 61.4% against 46.1%, and 63.3% against 45.0%. The base-loss gap points the same way in
  both sets of games, but it was never predicted, so it stays exploratory.

**c2, do hold requests come before lost bases?** **Label: exploratory.**

- **Hold requests are rare.** 915 of 24,314 reader-turns in the 105 talk games (3.8%). Only 10 reader-turns read a
  message that asked both to hold and to move.
- **Main statistic (last 20 turns, 10 s).** Before the 25 lost bases, tanks read 23 hold requests in 925 reader-turns.
  The hold share was 2.5% before a lost base, against 4.4% at the same turns in the 80 talk games that kept their base.
  D = -1.9 points (-3.1 to -0.2). **Verdict by the rule: hold requests come less often before lost bases, not more.**
- **This verdict is fragile.** With a 5 s window, D is -1.9 (-3.5 to +0.7); with 20 s, -0.6 (-1.9 to +1.2): no
  detectable difference. Counting those 10 mixed messages as hold requests changes nothing. Against the same games' earlier turns: -1.5
  (-3.2 to -0.2).
- **Plain conclusion.** We find no sign that hold requests come before lost bases. So the extra lost bases of talking
  teams are not explained by teammates asking each other to hold just before the loss. What comes with talk is more
  standing still overall; whether that standing still costs bases is not clear from these games.
- **Bootstrap note.** In 4,670 cases over the 10,000 draws, a lost game that was drawn had no control game on the drawn
  maps that lasted as long; it was left out of that draw.

## What changed against the paper plan's numbers

- **S1.** The plan says the hints-off verdict on tiers is "still to compute". It is now computed: without hints the
  tiers do not hold as stated, because GLM drops to Jev's level and Sonnet drops below Luna. The top two stay apart
  from everyone in both conditions. With hints on, the stated tiers hold except that GLM is also below Sonnet.
- **S2.** The plan's "the plot at each model's own delay is still to make": its data are now in one table
  (`outputs/s2_own_delay.csv`). The figure itself is not drawn. The delay-only control holds in full only for the
  weakest search (rules text only, limited thinking).
- **S5.** Lost bases stay exploratory and sit beside standing still. The new hold-request check finds no sign that
  hold requests come before lost bases.
