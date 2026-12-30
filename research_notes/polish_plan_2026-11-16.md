# Three free checks the reviewers asked for: cost per game, repeat-run reliability, ratings with error ranges (plan, 16 Nov 2026, 2:40 AM ET, before any number)

## Why, and is it worth it

- **Who asked:** the statistics reviewer (items 5, 6 and 8 of the second round) and the evaluation reviewer (item 7).
- **What each answers:**
  - **Cost:** the workshop call's "when collectives outperform individuals or merely add cost". The paper never gives
    the cost of a team or of talk.
  - **Repeat runs:** the call's "reproducibly". The engine replays exactly, but nothing says how much a model's
    result moves when the same games are played again.
  - **Ratings:** Finding 3 gives agreement and games needed, but no rating with an error range, no graded
    split-half agreement, and no count of pairs that break a single order.
- **Benefit:** low to moderate each. Each fills a gap a reviewer named, with saved data only.
- **Necessity:** not necessary for the claims; useful for the paper's tables.
- **Cost:** free. Computing only, a few minutes on the laptop, run between probe batches.
- **The author's "yes":** 16 Nov, about 2:09 am ET ("the free polish alongside").

## 1. Cost of each arrangement

- **Arrangements:**
  - one model alone: the 105 solo games per model (`results/paper/per_game.csv`, table common105);
  - two Haiku without talk, through the API: 35 games, maps 1-35, variation 6 (2 Nov);
  - two Haiku without talk, through the command line: 105 games (maps 1-35, variations 6-8);
  - two Haiku with talk, through the command line: 35 games (variation 6);
  - script teams: no model, no cost.
- **Measures:** dollars a game at list price (the logs' own cost), answers a game, input and output tokens a game.
  Intervals: 95%, maps resampled with their variations (10,000 draws, seed 1).
- **Paired comparisons on the same 35 games** (maps 1-35, variation 6):
  - the command line against the API for the same arrangement (the pair without talk);
  - talk against no talk (both through the command line);
  - a lone Haiku against the pair, through the API.
- **Not billed:** every command-line game ran on the author's subscription. Their dollars are list-price equivalents.
- **Predictions:**
  - C1. Through the API, the Haiku pair costs 1.6 to 2.4 times a lone Haiku a game.
  - C2. The command line costs 1.1 to 1.5 times the API for the same pair games: its wrapper adds about 600 tokens an
    answer.
  - C3. Talk adds 5% to 40% to the pair's cost a game, mostly in output tokens.

## 2. Repeat-run reliability

- **Data:** the only games played twice under the same rules. The Haiku pair, v1.2 team rules (checked identical),
  Claude Haiku 5.5 at medium effort, on maps 1-35, variation 6:
  - through the API (2 Nov);
  - through the command line (the talk test's no-talk arm, 14-15 Nov).
- **Caution:** the route differs (the command line adds its wrapper), so this bounds the rerun noise from above.
- **Measures:**
  - wins: the share of the 35 games with the same outcome, and Cohen's kappa (agreement beyond chance);
  - team kills: the correlation, and the mean difference with its interval;
  - the share of the variance in team kills that comes from the map rather than the rerun (intraclass correlation,
    one-way, 35 maps x 2 runs);
  - base lost: same-outcome share.
- **Predictions:**
  - R1. Wins agree on 65% to 85% of games; kappa 0.3 to 0.7.
  - R2. Team kills correlate at 0.4 to 0.8. The two runs' means differ by less than 1.5 kills.
  - R3. Maps explain 30% to 70% of the variance in team kills.

## 3. Ratings with error ranges (the eagle duels)

- **Data:** the 1,470 eagle duels: 7 agents, 21 pairs, 70 games a pair (35 maps, each agent on each side once).
- **Model:** Bradley-Terry, the standard rating model for pairwise results.
  - Each agent gets a rating; agent a beats agent b with chance 1 / (1 + 10^((Rb - Ra) / 400)), on the Elo scale.
  - Draws count as half a win for each side.
  - Fitted by maximum likelihood; ratings centred on a mean of 0.
- **Intervals:** maps resampled (10,000 draws, seed 1), the model refitted on each draw.
  - 95% intervals for each rating, and for each agent's rank. These rank intervals hold one agent at a time; they are
    not the joint confidence sets of Mogstad et al.
- **Split halves:** 1,000 random splits of the 35 maps into 17 and 18 (seed 1), the model fitted on each half.
  - Report Kendall's tau between the two halves' orders (1 means the same order), its mean over the splits, and the
    share of splits with the same full order.
- **Transitivity:**
  - pairs whose head-to-head result is clear (map-resampled interval of the win share excludes 50%) that go against
    the rating order;
  - cyclic triads among clear pairs (a beats b, b beats c, c beats a).
- **Solo against duel:** Kendall's tau between the solo order (kills a game, 105 games) and the rating order.
- **Predictions:**
  - K1. Mean split-half tau is 0.75 or more. The same full order in 40% to 70% of splits, since four near-ties
    decide it.
  - K2. No clear pair goes against the rating order, and there is no cyclic triad among clear pairs.
  - K3. Jev's rank interval is the last place alone. At least one pair of neighbouring ranks shares its interval.
  - K4. The solo-duel tau is 0.7 or more.

## Output

- `results/2026-11-16-polish/`: tool, outputs and README.
- A block in `paper/draft.md`.
- Copied to Drive and checked.
