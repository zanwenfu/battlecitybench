# Two free checks of "how many games it takes" (plan, 15 Nov 2026, written and pushed before any number was computed)

## The author's decision

15 Nov, shortly before 4:16 am ET (corrected; first written as "about 4:20"), "yes" to: "Run the two free analyses on the games we already have: the saving from using solo
scores to plan games, and 'how many games' checked on held-out maps."

## Why

- **The workshop paper's claim C3 may be optimistic.** "How many games" draws n of the 35 maps and compares the result
  with all 70 duels a pair. The drawn maps are part of that truth, so agreement is overstated, more so as n grows. The
  paper lists this as a limit; a reviewer will call the counts optimistic. Check 1 measures it.
- **Claim C2 invites "so what?".** Head-to-head mostly re-measures solo play. If solo scores tell an arena in advance
  which pairs are close, the arena can spend its games there. Check 2 measures the saving.

## Data (no new games, no model, no money)

- The 1,470 one-on-one duels: 21 pairs, 70 a pair, each of the 35 maps played twice (the two sides swapped). They are
  read exactly as in `results/2026-11-12-how-many-games/tools/subsample.py`.
- The solo scores: the common 105 solo games a player (35 maps x 3 variations; `results/paper/per_game.csv`, table
  `common105`).
- **Definitions, as in the earlier analysis:**
  - a pair's leader is the side with more wins;
  - the order is a Bradley-Terry fit with draws as halves (prior 0.1);
  - the truth, where one is used, is all 70 duels a pair.
  - The tool must reproduce the earlier full-data order (Sol, Opus, Luna, Sonnet, Haiku, GLM, Jev) or stop.

## Check 1: two arenas on different maps

- For n = 1, 2, 3, 5, 8, 12 and 17 maps, 2,000 draws (seed 1). Each draw shuffles the 35 maps. Arena 1 takes the first
  n, arena 2 the next n, so no map is shared. Each arena plays both duels of every pair on its maps.
- **Measures:**
  - for each pair, the share of draws in which the two arenas name the same leader (a tied record in either arena
    counts as not the same);
  - the share in which the whole order is the same;
  - the share in which every pair's leader is the same;
  - for each pair, the smallest n tried at which the two arenas agree in at least 95% of draws.
- The earlier figures (n maps against all 70 duels) are shown beside them.
- **Why this measure:** agreement between two arenas on different maps is what a reader can expect from rerunning the
  arena on other maps, and it needs no truth.

## Check 2: plan the games with the solo scores

- **Pre-screen.** For each pair: the paired difference in solo kills a game over the same 35 maps (the 3 variations
  averaged per map), with its 95% interval (maps resampled, 10,000 draws, seed 1). If the interval excludes 0 the pair
  is "clear", otherwise "close".
- **Three ways to spend a budget of B duels in one arena** (each arena takes its maps from one shuffled list, in order,
  so pairs share maps as far as their counts allow):
  - Even: every pair gets the same number of maps (as in the earlier analysis).
  - Solo-planned: clear pairs get 1 map (2 duels). The close pairs share the rest equally (whole maps, rounded down,
    capped). Unused duels are left unused.
  - Two-stage, without solo scores (one simple adaptive rule, for comparison): every pair gets 1 map. Pairs that did
    not win both duels the same way share the rest equally (whole maps, rounded down, capped).
- **Budgets:** B = 84, 126, 168, 210, 252, 336, 504 and 714 duels, which is 2, 3, 4, 5, 6, 8, 12 and 17 maps a pair
  under Even. 2,000 draws a budget (seed 1).
- **(a) Two arenas on different maps:** each arena's maps come from its own half of a shuffled list (the 35 maps split
  17 and 18). Each pair is capped at 17 maps. Measures: the whole order agrees; every pair's leader agrees.
- **(b) Against all 70 duels, as in the earlier analysis:** the whole order right; every pair's leader right. Caps at 35
  maps.
  - Caveat: once a close pair gets all 35 maps, its record is the truth by construction. This is why (a) is the main
    measure.
- **The pre-screen's own cost:** the solo scores use 105 games a player. The classification is repeated with each single
  variation (35 games a player) to see whether a third of the solo games gives the same close pairs.

## Predictions (mine, written before running)

- H1. Two arenas on different maps agree less than the earlier figures suggest. At 12 maps they agree on Sol against
  Opus in under 90% of draws (earlier: 97% against all duels). At 17 maps they agree on the whole order in under 60% of
  draws.
- H2. The pre-screen marks 4 to 6 pairs as close, including Sol-Opus, Luna-Sonnet, Luna-Haiku and Sonnet-Haiku.
- H3. In (a), at the same budget, Solo-planned arenas agree on the whole order more often than Even ones. Solo-planned
  reaches Even's agreement at 17 maps a pair (714 duels) with under half the duels.
- H4. Two-stage falls between Even and Solo-planned.

## What it would change in the paper

- **C3:** the counts become out of sample: how often two arenas on different maps agree, at n maps. They stand beside
  the in-sample counts, or replace them.
- **C2 gains a practical consequence if H3 holds:** solo scores tell an arena where to spend its games, at the same
  agreement with fewer duels. If H3 fails, the paper says solo scores did not help plan.

## Limits

- 35 maps, so two arenas on different maps have at most 17 maps each.
- One game and seven agents.
- The pre-screen's threshold (the paired interval excludes 0) is one choice, fixed here.
- The two-stage rule is one of many adaptive rules.

## Changes after this point

- **15 Nov, between 4:16 and 4:21 am ET (before any result was read): a tie rule.**
  - The tool's self-check found that the fast fit and a copy of the earlier code order two agents differently when
    their fitted strengths are equal. The two ties were broken by rounding noise, in 10 of 300 random small
    tournaments.
  - Rule added: strengths equal to 9 significant digits are tied, and an order with a tie counts as neither right nor
    agreeing.
  - The earlier analysis broke such ties by noise, so its in-sample figures come out somewhat lower under this rule
    (reported beside them).
- **15 Nov, 4:21 AM ET, after the results were read (H3 failed): one exploratory scheme, written here before it is run.**
  - Why: the pre-screen found the close pairs exactly (4 of 4), and the solo leader was the head-to-head leader for
    all 17 clear pairs. The planned scheme still failed, because 2 duels a clear pair often tie or flip.
  - "Tiers from solo play":
    - each arena screens its own maps' solo games (its 17 maps x 3 variations), with the same interval rule;
    - a clear pair is ordered by its solo scores, and plays no duels;
    - a close pair is ordered by its duels on the arena's maps (more wins; level counts as unresolved);
    - the order is by the number of pairs won (Copeland), and is unresolved if two agents tie.
  - Close pairs get k = 2, 3, 5, 8, 12 or 17 maps an arena. Even arenas are scored the same way (their duel leaders,
    Copeland) beside their Bradley-Terry order.
  - Reported cost: the duels, and the solo games each arena uses (7 x 17 x 3 = 357 solo games an arena).
  - This is exploratory: chosen after seeing that H3 failed.
- **15 Nov, 4:25 am ET: outcomes** (`results/2026-11-15-games-planning/README.md`):
  - H1 is half confirmed: 59.4% at 17 maps, but Sol-Opus agrees 92% at 12 maps;
  - H2 is confirmed;
  - H3 is not confirmed;
  - H4 is not confirmed.
  - The two-arena agreement is about the square of one arena's agreement with the full data, so the earlier counts
    look only mildly optimistic.

