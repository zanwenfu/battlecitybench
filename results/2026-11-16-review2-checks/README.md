# Checks asked for by the second round of blind reviews of the workshop PDF (16-17 Nov 2026, night; free)

**Why:** four blind reviewers read the revised workshop PDF (`research_notes/blind_review_2026-11-16-paper2/`). The
statistics reviewer asked for exact tests, a correction across the planned tests, the detectable effect of each null,
a test-retest check, draws, and game counts for new maps. Each point was checked on saved data before any text changed.
**Cost:** none; saved records only, no game, no model. **Tool and output:** `tools/review2_checks.py`,
`outputs/review2_checks.txt` (15 s on the laptop).

## 1. The planned family, with exact tests and corrections

Every claim the paper's Table 4 labels planned or held out that is a test: 18 tests on 16-17 Nov night, **22 since the
authorship re-ask of 17 Nov** (`results/2026-11-17-authorship-probes`) added four. Two-sided p from a sign-flip test by
map (exact by convolution where the per-map statistic is a whole number; otherwise 200,000 random label swaps within
maps, matching the paper's pooled statistic). Two nulls whose statistic is not a difference of per-map sums use a normal
approximation from their interval; the hold-fire comparison of two groups uses Fisher's exact test. Every point
estimate reproduces the paper's. Corrected values below are across all 22.

| Claim | Number | p | Holm (22) | BH (22) |
|---|---|---|---|---|
| Joint search beats separate search | +12.4 | 0.018 | 0.23 | **0.039** |
| Stronger search: joint gains nothing | 0.0 | 1 | 1 | 1 |
| Haiku pair ties the heeding scripts | 0.0 | 1 | 1 | 1 |
| Same target, Haiku against heeding (normal) | +0.8 | 0.46 | 1 | 0.59 |
| Haiku obeys the teammate warning (Fisher) | 0 of 376 against 390 of 696 | 2.5e-98 | **<0.001** | **<0.001** |
| Talk: wins | -8.6 | 0.58 | 1 | 0.71 |
| Talk: standing still, maps 13-35 | +14.3 | 2.5e-5 | **<0.001** | **<0.001** |
| Talk: nearer the eagle, maps 13-35 | 1.64 cells | 0.014 | 0.20 | **0.035** |
| Talk: from the first turn | +8.6 | 0.031 | 0.34 | 0.054 |
| Talk: read requests (normal) | -2.7 | 0.20 | 1 | 0.31 |
| Re-asked: the channel (A-D) | +12.2 | 1.3e-6 | **<0.001** | **<0.001** |
| Re-asked: words against silence (A-B) | -0.3 | 1 | 1 | 1 |
| Re-asked: words against another game's (A-C) | +2.1 | 0.31 | 1 | 0.42 |
| Re-asked: explicit orders followed (E-A, all) | +28.6 | 2.3e-10 | **<0.001** | **<0.001** |
| Re-asked: the channel's rules alone (F-D) | +4.7 | 0.021 | 0.25 | **0.042** |
| Re-asked: six of the tank's own messages (B-F) | +7.8 | 0.0015 | **0.025** | **0.005** |
| Re-asked: own lines against the teammate's, same count (H-G) | +1.0 | 0.63 | 1 | 0.73 |
| Re-asked: the tank's own lines alone (H-F) | +5.5 | 0.0058 | 0.092 | **0.018** |
| Re-asked: the teammate's lines alone (G-F) | +4.4 | 0.032 | 0.34 | 0.054 |
| Re-asked: the teammate's lines added to own (A-H) | +2.1 | 0.31 | 1 | 0.42 |
| Better solo agent wins | 81.2% | 5.8e-11 | **<0.001** | **<0.001** |
| Sol over Opus (raw; planned with Holm over 10 pairs: 0.029) | net +26 | 0.014 | 0.20 | **0.035** |

- **Holm keeps 6 of 22; Benjamini-Hochberg (false discovery rate 5%) keeps 11.** Under Holm, the joint team's gain,
  the distance to the eagle, the channel's rules alone, the tank's own lines alone and Sol over Opus are no longer
  clear; the first-turn gap and the teammate's lines alone are not clear under either. (With the first 18 tests: Holm
  kept the same 6, Benjamini-Hochberg 10.)
- **The exact tests are more cautious than the paper's percentile intervals** with 35 maps: the joint team's interval
  (+3.8 to +21.0) suggests p near 0.005; the exact test gives 0.018. The reviewer predicted this.

Outside the family, the same exact test:
- the stronger separate search (5 futures, 500 simulated futures a turn) minus the joint search (3 futures, 492 a turn):
  +11.4 points, **p = 0.064** (exploratory): at about equal computing, sampling more futures wins more often than planning
  jointly, but not clearly;
- the heeding scripts minus the separate search team: +14.3 points, p = 0.043 (descriptive).

## 2. Does the joint gain shrink at the stronger level?

The weaker level's gain minus the stronger level's, paired by game: **+12.4 points (+0.0 to +23.8), p = 0.079.** Not
shown. The paper must not say that coordination pays less at the stronger level.

## 3. Test-retest: the same Haiku team played twice

The no-talk Haiku pair on the same 35 games (variation 6), once through the Messages API (2 Nov) and once through the
Claude subscription (the talk test's no-talk arm, 14 Nov):
- **wins 19 and 19, but the result differs on 10 of the 35 games** (both won 14, each run alone 5, neither 11);
- standing still 42.9% against 45.7%, a per-map difference of +3.0 points (-0.4 to +6.4); team kills +0.23 (-1.23 to
  +1.63);
- for scale, talk minus no talk on the same games: +15.3 points of standing still (+11.9 to +18.7).

**Plain conclusion:** a game's result is noisy even for the same agent on the same map and seed; a whole run's win count
and its standing still repeat. The talk effect on standing still is about five times the run-to-run difference.

## 4. Draws in the round robin

57 of 1,470 games are draws; Opus is in 36 of them (Sonnet 27, Haiku 24, Luna 19, GLM 6, Sol 2). Counting a draw as half
a game moves the shares little: the solo-kills leader takes 80.0% of all games (81.2% of decided ones), 89.2% across
tiers (90.4%) and 41.2% within the close pairs (40.5%).

## 5. Games needed for new maps (exploratory)

The paper's check splits our 35 maps into two disjoint arenas, so it stops at 17 maps (34 games) a pair and, as the
reviewer argued, overstates agreement on new maps. Here each arena draws its n maps with replacement from the 35, as if
new maps were like ours, up to 200 maps (400 games); a level record never counts as agreement, as in the paper.

| Pair | Agreement at 34 games (paper: split, `results/2026-11-15-games-planning`) | Agreement at 34 games (fresh) | Games for 95% (fresh) |
|---|---|---|---|
| Sol-Opus | 98% | 92.8% | **50** |
| Luna-Haiku | 94% | 83.9% | **70** |
| Luna-Sonnet | 92% | 80.4% | **100** |
| Sonnet-Haiku | 63% | 59.7% | **300** |
| Whole order of seven | 59.4% | 49.6% | about 300 (96.5%) |

- The median of the other 17 pairs reaches 99.6% at 10 games.
- **Plain conclusion:** for new maps, the close pairs need 50 to 300 games, not "34 or more". These counts still treat
  our 35 maps' outcomes as the truth, so a pair whose true difference is smaller needs more.

## 6. Smallest detectable effects of the null results

80% power, two-sided 5%, from each interval (2.80 standard errors, the standard error read as width / 3.92):

| Null result | Detectable | Interval rules out beyond |
|---|---|---|
| Stronger search, joint minus separate (wins) | 15.6 points | -11.4, +10.5 |
| Haiku pair minus heeding scripts (wins) | 15.6 points | -11.4, +10.5 |
| Same target, Haiku minus heeding | 3.0 points | -1.3, +2.9 |
| Talk: wins | 28.6 points | -28.6, +11.4 |
| Talk: read requests (standing still) | 5.9 points | -6.9, +1.3 |
| Re-asked: words against silence | 4.1 points | -3.1, +2.6 |
| Re-asked: words against another game's | 5.0 points | -1.3, +5.7 |

## Other points of the review, checked

- **Shared futures:** the joint team scores all 64 pairs on the same imagined futures as the separate team's answers
  (one random stream per future, the same for every answer and pair; `results/2026-11-15-positive-control/tools/team_search.ts`).
  So the third of turns on which its pair differs is not noise from new draws.
- **"Looking further ahead" was wrong:** both searches look six answers ahead; the stronger one samples five futures
  instead of three (Appendix C already said so). Fixed in the text.
- **The talk test's no-talk games are the Haiku pair's games on that seed in Section 4**, not a separate run; the
  independent second run is the API games above. The text said otherwise after the last edit; fixed.
- **Sampling settings:** Haiku at medium effort through Claude Code, the default sampling; one answer per moment and
  version in every re-ask.
- **Ties in the games-needed check:** a pair whose two arenas give a level record counts as not agreeing.

## Limits

- The two normal approximations and the Fisher test differ in method from the sign-flip tests; none of the three is
  near a threshold.
- The family is the paper's Table 4; a different grouping (one family a section) would keep more.
- Section 5 resamples our own 35 maps; it removes the split pool's optimism, not the pool's own.

## Update, 17 Nov (after the talk replication)

The talk replication (`results/2026-11-17-talk-replication`) adds three planned tests (standing still and the nearer
tank's distance from the eagle on 70 new games, both held; standing still at the first turn, failed) and widens the talk
wins test to all 105 games (-5.7 points, p = 0.29). The family is now **25 tests: Holm keeps 8, Benjamini-Hochberg 13**.
Rerun on the Duke cluster (the laptop was busy) from a copy of this repository's results and code; only the family's
lines of `outputs/review2_checks.txt` changed (every other section identical), and the existing tests' corrected values
moved slightly for the larger family (for example the joint search 0.229 to 0.246).

## Update, 17 Nov evening (one Haiku for both tanks, and GPT-6 Luna)

The one-Haiku experiment (`results/2026-11-17-joint-control`) adds four planned tests (PJ1 wins, PJ2 hits on the
teammate, PJ3 same target above chance, PJ4 staying put) and the Luna experiment (`results/2026-11-17-luna-teams-talk`)
five (PL1 the Luna pair's wins against the heeding scripts, PL3 Luna's standing still with talk, and the three PL5
re-asked contrasts A-D, A-F and H-G). Each new block runs only when its saved games are present. The family is now
**34 tests: Holm keeps 12, Benjamini-Hochberg 18.**

- New tests (p, Holm, BH): PJ1 1, 1, 1; PJ2 1.5e-06, <0.001, <0.001; PJ3 0.00027, 0.007, 0.001 (label swap by map,
  200,000); PJ4 5e-06, <0.001, <0.001 (label swap); PL1 0.87, 1, 0.98; PL3 0.00038, 0.009, 0.001 (label swap); PL5 A-D
  0.021, 0.38, 0.040; A-F 0.15, 1, 0.24; H-G 0.099, 1, 0.16.
- The earlier tests' corrected values moved for the larger family: joint search 0.334 (BH 0.037), standing still on maps
  13-35 0.001, nearer the eagle on maps 13-35 0.284, the first turn 0.50, the rules alone 0.379, the tank's own messages
  0.034, its own lines alone 0.127, the teammate's lines alone 0.500, Sol over Opus 0.285.
- Benjamini-Hochberg keeps, beyond Holm's 12, the joint search, nearer the eagle (maps 13-35), the rules alone, the tank's
  own lines alone, Luna's re-asked channel (A-D) and Sol over Opus.
- Run on the laptop (32 s); only the family's lines of `outputs/review2_checks.txt` changed.

## Update, 17 Nov night (the search teams with the hold-fire rule)

The hold-fire experiment (`results/2026-11-17-holdfire-control`) adds two planned tests: PH1 (joint minus separate, both
holding fire) and PH2 (the separate team holding fire minus the original). PH3, hits on the teammate, is a mechanism check
with a stated direction, not a test in the family. The new block reads the counted games from
`results/2026-11-17-holdfire-control/outputs/holdfire_plans_games.tar.xz` (the harness's game summaries) and runs only
when they are present. The family is now **36 tests: Holm keeps 12, Benjamini-Hochberg 18** (the same claims as before).

- New tests (p, Holm, BH): PH1 0.23, 1, 0.350; PH2 0.71, 1, 0.829 (exact sign-flip by map).
- Corrected values that moved: joint search 0.370 (BH 0.040), nearer the eagle on maps 13-35 0.311, the first turn 0.562,
  the rules alone 0.421, the tank's own messages 0.037, its own lines alone 0.139, the teammate's lines alone 0.562, Luna's
  standing still with talk 0.010, Luna's re-asked channel 0.421, Sol over Opus 0.314. The paper's claims table uses these.
- Run on the laptop; only the family's lines of `outputs/review2_checks.txt` changed.

## Update, 18 Nov just after midnight (the content re-ask)

The content re-ask (`results/2026-11-17-content-probes`) adds four planned tests at the same 385 moments: PC1 (content-free
text over the empty channel, N - F), PC2 (the real words over content-free text, A - N), PC3 (the holding language,
A - S) and PC4 (another Haiku game's words over Luna's, C - L). The new block reads that folder's answers and runs only when
all four batches are present. The family is now **40 tests: Holm keeps 13, Benjamini-Hochberg 20** (PC2 joins both; PC3
joins Benjamini-Hochberg only).

- New tests (p, Holm, BH): PC1 1, 1, 1; PC2 0.0002, 0.006, 0.001; PC3 0.021, 0.484, 0.043; PC4 1, 1, 1 (exact sign-flip
  by map).
- Corrected values that moved: joint search 0.422 (BH 0.041), nearer the eagle on maps 13-35 0.352, the first turn 0.625,
  the rules alone 0.484, the tank's own messages 0.041, its own lines alone 0.156, the teammate's lines alone 0.625, the
  one Haiku's same target 0.008, Luna's standing still with talk 0.011, Luna's re-asked channel 0.484, Sol over Opus 0.356.
  The paper's claims tables use these.
- Benjamini-Hochberg keeps, beyond Holm's 13, the joint search, nearer the eagle (maps 13-35), the rules alone, the tank's
  own lines alone, the holding language (PC3), Luna's re-asked channel and Sol over Opus.
- Run on the laptop; only the family's lines of `outputs/review2_checks.txt` changed (checked with a diff against the
  previous output).

## Update, 18 Nov evening (the coordination control)

The coordination control (`results/2026-11-18-coordination-control`, step 2) adds two planned tests on the 105 search
games: CC1 (joint minus the stronger separate search, under the rule that an armor tank needs both tanks within 3 s) and
CC2 (that difference minus the same difference in the base game, the hold-fire games). The new block reads the counted
games' rows (the harness's check of every game) and the hold-fire control's five-future games, and runs only when they
are present. The family is now **42 tests: Holm keeps 13, Benjamini-Hochberg 20** (the same claims as before).

- New tests (p, Holm, BH): CC1 0.45, 1, 0.598; CC2 0.13, 1, 0.219 (exact sign-flip by map; the same p as the
  experiment's own report).
- Corrected values that moved (Holm): joint search 0.458 (BH 0.043), nearer the eagle on maps 13-35 0.379, the first turn
  0.688, the rules alone 0.526, the tank's own messages 0.044, its own lines alone 0.168, the teammate's lines alone 0.688,
  the holding language 0.526, the one Haiku's same target 0.009, Luna's standing still with talk 0.012, Luna's re-asked
  channel 0.526, Sol over Opus 0.385. The paper's claims tables use these.
- Run on the laptop (31 s); only the family's lines of `outputs/review2_checks.txt` changed (checked with a diff against the
  previous output).
