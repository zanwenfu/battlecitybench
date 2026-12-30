# Statistics with the map as the unit (2026-11-04)

The author's yes, 2026-11-04 ~3:25 pm ET: "yes you can start items 1-3 now" (item 3: the statistics). Free: no model
calls, nothing run on the cluster. It answers section 3 of the blind review (`research_notes/blind_review_2026-11-04.md`)
with our own computation, and says plainly what the numbers can and cannot separate.

Everything is in `outputs/report.md` (generated; every table and test) and `outputs/summary.json`. This page is the
short version.

## What was done

- `tools/data.py` re-reads the archived, validated logs and sweep manifests (the same game sets as
  `results/paper/make_tables.py` and `make_versus_tables.py`, checked: all 1,688 single-player games match
  `results/paper/per_game.csv` exactly) plus the scripted baselines in `results/2026-11-04-baselines/per-game/`.
- `tools/analyze.py` computes, for every table: intervals by resampling maps (10,000 resamples, seed 0), an exact paired
  sign-flip test with the map as the unit, exact McNemar on games for reference, Holm within each family of tests, the
  intraclass correlation of a map's games, a comparison of five metrics, an item-response model of map difficulty, and
  a core map set checked out of sample.
- `tools/stats.py` is the small library (standard library only; checked against scipy and numpy on test cases and on
  three real comparisons: same p-values).

## Results

**1. Maps as the unit.** Games on a map are correlated: the ICC of wins is 0.70 for Haiku (105 games are worth about
44 independent ones), 0.25 for Opus and the built-in AI, 0.14 for gpt-6-luna, 0.05 for gpt-6.1-sol; the reviewer's
estimates (0.70, 0.24, 0.24, 0.13, 0.04) hold. For *paired* differences between two players the clustering hardly
matters (the variance of a difference is almost all within a map), so most Table 2 intervals barely move (Opus vs
built-in AI: +0.019 to +0.238 by maps, +0.019 to +0.229 by games, as the reviewer found). Where one player's wins sit on
a few maps it matters a lot: Haiku against random moves is p < 0.001 by McNemar but p = 0.062 by map (Haiku's 11 wins
come from 5 maps).

**2. Holm within each family** (full list: report section 13).

| Family | Tests | Raw p < 0.05 | After Holm | Lost under Holm |
|---|---|---|---|---|
| Table 2, wins (map sign-flip) | 16 | 8 | 5 | Opus > built-in AI (0.045 -> 0.41); gpt-6-luna > Sonnet (0.039 -> 0.39); Sonnet > random (0.031 -> 0.34) |
| Table 2, eagle lost | 16 | 10 | 4 | every model-vs-model difference (only the 4 against random moves stay) |
| Table 2, kills | 16 | 10 | 10 | none |
| Effort (Table 3) | 4 | 0 | 0 | 4 maps: no map-level test can go below p = 0.125 |
| Prompt ablation (Table 4) | 6 | 1 | 0 | v1.3 loses the eagle more often than v1.2 (0.031 -> 0.19) |
| Real time (Table 6) | 7 | 6 | 6 | none (Jev unchanged) |
| Team (Table 7) | 4 | 2 | 2 | none; Haiku's team gain equals the built-in pair's exactly (+0.429 each, difference 0.000, -0.20 to +0.20) |
| Hint test (versus) | 6 | 3 | 1 | the 8-map reversal (0.033 -> 0.16) and the 27-map reversal the other way (0.047 -> 0.19); only the exploratory correlation with the soonest eagle hit survives (0.002 -> 0.012) |
| Duel round robin, pairs by map | 10 | 9 | 9 | gpt-6-luna > Haiku is not shown by map (p = 0.067; 0.046 on games) |
| Race | 3 | 2 | 2 | Haiku vs gpt-6-luna is level (0.38) |

The reviewer's numbers hold: Opus vs built-in AI McNemar 0.041 -> Holm 0.328; gpt-6-luna vs Sonnet 0.031 -> 0.278;
Sonnet vs random 0.0078 -> 0.078. gpt-6.1-sol > Opus in the duel survives by map (p = 0.014, Holm 0.029, on all 700 games with the 8 re-plays of
2026-11-04 evening; 0.007 and 0.013 on the 692 before them).

**What the 105 games can separate** (kills, map sign-flip, Holm over all 105 pairs of the 15 players: the 7 models,
the built-in AI, and 7 baselines with no model). (a) Opus, gpt-6.1-sol and the built-in AI: no pair inside separable
on any metric. (b) gpt-6-luna, Haiku, Sonnet and GLM 5 cannot be separated on kills from the turret (9.25 kills), the
stay-at-home and literal hint followers (9.32, 9.30) or each other; the careful hint follower (11.06, the best script)
beats GLM 5 (-2.39 kills, p < 0.001) and is not beaten by any model of this group. (c) Jev and the built-in AI at the
models' pace (4.67 and 3.45 kills; inseparable), then random moves and standing still. On wins, group (a) separates
from everyone else; below it only gpt-6-luna separates from random moves (and, by map, beats the stay-at-home and
literal hint scripts: +0.14 and +0.13 wins a game, Holm 0.013 and 0.009); Haiku, Sonnet and GLM 5 cannot be told
apart from random moves.
The smallest difference 35 maps x 3 variations can detect (80% power) is about 1.5-2.1 kills and 0.16-0.19 wins a
game for the top players; Opus vs gpt-6.1-sol differ by 0.24 kills and 0.048 wins.

**3. Primary metric: kills per game** (enemies destroyed of the stage's 20, so how far a player gets).

| Metric (13 players with a score, 78 pairs) | Pairs separated | Kendall tau, variation 6 vs 7-8 | Map-level r, 6 vs 7-8 | Games at floor / ceiling |
|---|---|---|---|---|
| kills | 51 | 0.86 | 0.45 | 15% / 12% |
| wins | 25 | 0.69 | 0.19 | 87% / 13% |
| score | 55 | 0.79 | 0.39 | 15% / - |
| eagle kept | 39 | 0.86 | 0.35 | 27% / 73% |
| lives lost | 33 | 0.86 | 0.29 | 13% / 2% |

Among the 8 ranked players (no score for the built-in AI): kills separates 20 of 28 pairs, wins 16. Kills separates
twice as many pairs as wins, is twice as repeatable map by map, and has almost no floor (78-87% of games are not won).
Score separates a few more pairs but is less repeatable (power-up points add noise) and the built-in AI's games have
none. No metric put a pair it separates in the opposite order between the seed splits. Recommend: **kills per game
primary**; wins (the headline people understand), eagle lost and lives lost as secondary; cost per game always.

**4. Map difficulty** (report section 10). Hardest by the item-response model: 32 and 33 (no model or the built-in AI
wins a game; the turret and hint-safe scripts each won map 32 once), then 15, 23, 11, 27, 35. Map 27 carries no kills
signal (between-player share -0.06). No map ranks the players the wrong way (every item-rest correlation is positive:
kills 0.60-0.96; wins lowest on 15 and 23, 0.25). The 2PL discriminations (0.83-1.87) are mostly prior with 8 players.

**5. Core map set: 12 maps chosen on kills: 1, 10, 12, 13, 15, 17, 20, 25, 28, 29, 30, 34.** Chosen with variation 6
only, it orders the 8 players on variations 7-8 exactly as all 35 maps do (Kendall tau 1.00; 8% of 2,000 random 12-map
sets do as well, mean tau 0.86), reverses none of the 20 separated pairs, and leaving any one player out of the choice
reverses none of its separated pairs. K = 8 (1, 10, 12, 13, 15, 20, 30, 34): tau 0.93, one unseparated pair out of
order. Choosing on wins does no better than random sets. It keeps the duel's order (tau 1.00), but 97% of random 12-map
sets also do, so that check says little. Saving: Opus $218 -> $75 for 36 games, gpt-6.1-sol $132 -> $45; the duel
round robin about $173 -> $59 (with the long re-played games).

**6. Other reviewer numbers.** Output tokens per answer at medium effort: GLM 5 60, Sonnet 75, gpt-6.1-sol 126, Jev
355, Opus 421, Haiku 578, gpt-6-luna 606 (reviewer: same). Team gains: built-in pair +0.429, Haiku pair +0.429 (same).

## Caveats

- The core set is validated across seeds and model samples on the same maps, not on new maps, and for 8 players; a new
  model far from these could behave differently.
- The baselines are `results/2026-11-04-baselines/per-game/` as of 2026-11-04 evening (turret, guard, hint,
  hint-safe, and the built-in AI at the models' pace); re-run both tools if they change. The metric comparison uses
  the players with a score, so neither built-in AI row is in it.
- Effort (4 maps) and prompt ablation (16 maps, 24 games) are too small for map-level claims; they say so.
- The race and hint-test families use Holm over the tests reported; other groupings would change the adjusted values
  a little, not which results survive.

## Reproduce

```bash
.venv/bin/python results/2026-11-04-statistics/tools/data.py      # about 10 s; writes outputs/games.json, versus_games.json
.venv/bin/python results/2026-11-04-statistics/tools/analyze.py   # about 20 s; writes outputs/report.md, summary.json
```

Deterministic (fixed seeds). `BASELINES_DIR=...` points data.py at another baseline folder (for tests only).
