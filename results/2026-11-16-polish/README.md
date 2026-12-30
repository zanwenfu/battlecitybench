# Three free checks the reviewers asked for: cost per game, repeat-run reliability, ratings with error ranges (16 Nov 2026)

**Plan, fixed before any number:** `research_notes/polish_plan_2026-11-16.md` (predictions C1-C3, R1-R3, K1-K4).
**The author's yes:** 16 Nov, about 2:09 am ET ("the free polish alongside"). Free: saved game records only, no model.

## What was done

`tools/polish.py` reads the saved records and prints `outputs/polish.txt`. Intervals are 95%, the maps resampled with
their variations (10,000 draws, seed 1).

- **Cost of each arrangement:** dollars a game at list price (each log's own cost), answers and tokens a game:
  - one model alone: 105 games each (`results/paper/per_game.csv`, table common105);
  - two Haiku 5.5 teammates without talk: through the API (35 games, maps 1-35, variation 6, 2 Nov) and through the
    command line on the author's subscription (105 games, variations 6-8);
  - two Haiku with talk, through the command line (35 games, variation 6);
  - paired ratios on the same 35 games (variation 6).
- **Repeat-run reliability:** the only games played twice under the same rules. The Haiku pair played maps 1-35,
  variation 6, with the same team rules (checked identical), model and effort, through the API on 2 Nov and through
  the command line on 14-15 Nov. The route differs, so this bounds the rerun noise from above.
- **Ratings:** Bradley-Terry ratings (Elo scale, mean 0) of the 1,470 eagle duels (7 agents, 21 pairs, 70 games a pair:
  35 maps, each agent on each side once), fitted by maximum likelihood; draws and the 3 games that ran out of time
  count as half a win each.
  - Intervals: maps resampled, the model refitted each time.
  - Split halves: 1,000 random splits of the maps into 17 and 18.
  - Transitivity: clear pairs against the rating order, and cyclic triads among clear pairs.

## Results (`outputs/polish.txt`)

### 1. Cost of each arrangement

| Arrangement | Dollars a game (95% interval) | Answers a game |
|---|---|---|
| One Opus 5.5 alone | 2.077 (1.952-2.191) | 126 |
| One Sol alone | 1.257 (1.182-1.328) | 114 |
| One Sonnet 5.5 alone | 0.547 (0.501-0.595) | 101 |
| One GLM 5 alone | 0.486 (0.446-0.528) | 96 |
| One Luna alone | 0.080 (0.071-0.089) | 100 |
| One Haiku 5.5 alone | 0.059 (0.053-0.066) | 114 |
| One Jev alone | 0.019 (0.017-0.021) | 78 |
| Two Haiku, API, no talk (35 games) | 0.126 (0.117-0.135) | 249 |
| Two Haiku, command line, no talk (105) | 0.172 (0.165-0.179) | 238 |
| Two Haiku, command line, talk (35) | 0.192 (0.176-0.208) | 241 |
| Script teams | 0 | - |

- **Paired on the same 35 games** (ratios of dollars a game):
  - C1. two Haiku against one, through the API: 2.16 (1.88 to 2.49);
  - C2. the command line against the API, the same pair: 1.37 (1.27 to 1.47);
  - C3. talk against no talk, both through the command line: 1.11 (1.04 to 1.19), +$0.020 a game.
- **Where talk's extra cost goes** (Haiku 5.5's list prices): writing the longer text into the cache each turn
  +$0.0149 (the messages read), output +$0.0042 (the messages written), cache reads +$0.0007. About three quarters of
  the extra is reading the messages.
- **Totals at list price:** $4.40 (API pair), $18.08 (command-line pair, 105 games), $6.73 (talk). The command-line
  games were not billed.

### 2. Repeat-run reliability (the Haiku pair, the same 35 games, twice)

- **Wins:** 19 of 35 both times. The same outcome in 25 of 35 games, 71% (57% to 86%); kappa 0.42 (0.10 to 0.71).
- **Base lost:** 3 against 5; the same outcome in 31 of 35.
- **Team kills:** 16.17 against 16.40 a game, difference +0.23 (-1.23 to +1.63); correlation 0.60 (0.38 to 0.76).
- **Share of the variance from the map:** 0.61 (0.38 to 0.74) for team kills, 0.44 (0.10 to 0.72) for wins.
- **Plain conclusion:** the totals repeat (19 wins both times) while single games do not: a rerun changes the outcome of
  about 3 games in 10, and the map explains about 60% of the spread in kills. Per-game results are noisy; totals over 35
  maps are stable. This is an upper bound: the route also changed.

### 3. Ratings with error ranges (1,470 eagle duels)

| Agent | Rating (95% interval) | Rank (95% interval) | Solo kills a game |
|---|---|---|---|
| Sol | +434 (+363 to +523) | 1 (1-1) | 15.45 |
| Opus | +262 (+206 to +331) | 2 (2-2) | 15.69 |
| Luna | +52 (+1 to +102) | 3 (3-4) | 10.24 |
| Sonnet | -14 (-55 to +28) | 4 (3-5) | 10.53 |
| Haiku | -38 (-75 to -2) | 5 (4-5) | 10.43 |
| GLM | -262 (-307 to -225) | 6 (6-6) | 8.67 |
| Jev | -434 (-530 to -362) | 7 (7-7) | 4.67 |

- Elo scale, mean 0, maps resampled; all 10,000 refits finite and converged. Rank intervals hold one agent at a time.
- **Split halves:** Kendall's tau 0.97 on average between disjoint halves of the maps (middle 95% of splits 0.90 to
  1.00). The same full order in 66.1% of splits. Every disagreement is among the three middle agents: Sonnet-Haiku in
  30.8% of splits, Sonnet-Luna 5.1%, Haiku-Luna 0.2%.
- **Transitivity:** 19 of 21 pairs are clear; none goes against the rating order; no cycle among clear pairs. The two
  unclear pairs are Sonnet-Haiku and Sonnet-Luna.
- **Solo against duel:** Kendall's tau 0.71. The duel moves Luna up two places and swaps Sol and Opus.
- **Plain conclusion:** the duel ratings are consistent with one order, reproduce on disjoint maps, and separate 19 of
  21 pairs; only the three agents in the middle share ranks.

## Predictions (`research_notes/polish_plan_2026-11-16.md`)

- C1 held (2.16, predicted 1.6-2.4). C2 held (1.37, predicted 1.1-1.5).
- C3 held in size (+11%, predicted 5-40%), but its reason was wrong: the extra is mostly the messages read (cache
  writes of the longer text), not output.
- R1 held (71%, kappa 0.42). R2 held (correlation 0.60; difference 0.23). R3 held (0.61).
- K1 held (tau 0.97; same order 66.1%, predicted 40-70%). K2 held (none against, no cycle). K3 held (Jev alone last;
  Luna, Sonnet and Haiku share ranks). K4 held, barely (0.71, predicted 0.7 or more).

## Limits

- Cost: list prices; the command line's wrapper costs 37% more than the API for the same games. Scripts' compute time is
  not counted.
- Repeat runs: one arrangement, one model, 35 games, and the route changed between the runs.
- Ratings: one game (the duel), seven agents. The rank intervals are one agent at a time, not joint.
