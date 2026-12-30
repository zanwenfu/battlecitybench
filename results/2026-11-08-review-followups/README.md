# Three statistics problems a reviewer raised, checked (8 Nov 2026)

Free analysis only: no model calls, no network, no paid runs; standard-library Python on the laptop, one process at a
time, each under a second. Done on 8 Nov 2026, about 5:15-5:30 pm ET. Nothing outside this folder was changed.

The reviewer's three points: (1) Table 1 orders seven models, but how stable is that order? (2) Rule 2's 21 pair tests
are uncorrected. (3) The paper doesn't say which claims were planned and which were chosen after the data.

## What was done

1. **Order stability** (`tools/order_stability.py` -> `order_stability.md`, `.json`). The 735 games behind Table 1's
   seven model rows (35 maps x variations 6-8; `results/paper/per_game.csv`, checked game by game against the statistics
   folder's own re-read of the logs: equal). Main measure: kills a game. 10,000 draws resampling the 35 maps with
   replacement, each map with its 3 games, the same maps for all seven models in a draw, seed 1. Also, for all 21 pairs,
   the exact sign-flip test by map (Table 2b's test; the p-values reproduce Table 2b's) with Holm over the 21.
2. **Rule 2's pair tests** (`tools/rule2_holm.py` -> `rule2_holm.md`, `.json`). Read the 12 Rule 2 games as the
   folder's tool does, reproduced its pair list digit for digit, then added p-values and Holm across the 21 pairs.
3. **Planned or exploratory** (`labels.md`). Every claim in the claims sheet (claims 1-12) and in the draft's sections
   1-15, checked against the two written analysis plans, the record's dated entries and the results folders.
4. **A side check found while doing 3** (`tools/bullets_check.py` -> `bullets_check.md`). The limited-bullets measures
   with the test and correction the plan names.

## 1. How stable is Table 1's order?

Table 1's order on kills a game: Opus 15.69, Sol 15.45, Sonnet 10.53, Haiku 10.43, Luna 10.24, GLM 5 8.67, Jev 4.67.

| Adjacent pair | Difference | 95% range by map | Draws keeping the order |
|---|---|---|---|
| Opus > Sol | +0.24 | -1.07 to +1.54 | 64.1% |
| Sol > Sonnet | +4.91 | +3.28 to +6.55 | 100.0% |
| Sonnet > Haiku | +0.10 | -0.80 to +1.04 | 57.6% |
| Haiku > Luna | +0.19 | -0.83 to +1.19 | 63.8% |
| Luna > GLM 5 | +1.57 | +0.49 to +2.68 | 99.7% |
| GLM 5 > Jev | +4.00 | +3.02 to +5.05 | 100.0% |

- **The full order of seven holds in 20.5% of draws.** Ties in a draw count as not kept (0.5-0.7% for the close pairs).
- **Kendall's tau-b** between a draw's order and Table 1's: median 0.905 (one swapped pair), 95% range 0.619 to 1.000.
  Draws with exactly one swap: 34%, two: 28%, three: 12%.
- **Ranks:** Opus and Sol each sit at rank 1-2; Sonnet, Haiku and Luna each anywhere in 3-5; GLM 5 at 6 in 99.4% of
  draws; Jev at 7 in all.
- **Tiers that can't be told apart** (sign-flip by map, Holm over the 21 model pairs):
  - **Top:** Opus and Sol (p 0.74). Both clearly above every other model (Holm < 0.001).
  - **Middle:** Sonnet, Haiku and Luna (p 0.57-0.84 among them).
  - **GLM 5, just below the middle:** clearly below Sonnet (Holm 0.018); below Haiku and Luna in 99.6-99.7% of draws, but
    not after Holm (0.069 and 0.057). So it is a step down, firm only against Sonnet.
  - **Bottom:** Jev, clearly below all six (Holm < 0.001).
- **Plain reading:** the tiers are firm; the order inside a tier is not. Quote the tiers, not ranks 1-5.

## 2. Rule 2's 21 pairs

**How the folder computed them:** it computed no p-values. `results/2026-11-06-new-rules/tools/tables.py` drew a 95%
percentile bootstrap range of each pair's per-game kills difference (10,000 draws over the 12 games, one random stream
seeded 1 shared by all its bootstraps in turn) and listed the 10 pairs whose range missed zero, under the line "before any
correction for the 21 pairs". So the folder reports no correction. The plan written before any game
(`research_notes/analysis_plan_new_rules_2026-11-06.md`, section 5) names exact sign-flip tests and Holm across models
within a rule; neither was applied.

**Recomputed:** an exact sign-flip test on the 12 per-game differences (all 4,096 sign patterns; one game a map, so the
game is the map), and, as a check on the tool's own method, a bootstrap p-value; Holm across the 21 for each.

| Pair | Difference a game | Games one way / the other | Uncorrected range missed zero | Sign-flip p | Holm over 21 |
|---|---|---|---|---|---|
| Sol > Jev | +2.75 | 11 / 0 | yes | 0.0010 | **0.021** |
| Sonnet > Jev | +2.25 | 11 / 0 | yes | 0.0010 | **0.021** |
| Opus > Jev | +2.33 | 10 / 0 | yes | 0.0020 | **0.037** |
| Sol > Haiku | +2.17 | 11 / 1 | yes | 0.0024 | **0.044** |
| Luna > Jev | +2.17 | 9 / 0 | yes | 0.0039 | 0.066 |
| Sonnet > Haiku | +1.67 | 8 / 2 | yes | 0.0176 | 0.281 |
| Opus > Haiku | +1.75 | 7 / 3 | yes | 0.0547 | 0.820 |
| GLM > Jev | +1.33 | 6 / 1 | yes | 0.0625 | 0.875 |
| Opus > GLM | +1.00 | 7 / 1 | yes | 0.1016 | 1.000 |
| Luna > Haiku | +1.58 | 7 / 3 | yes | 0.1055 | 1.000 |
| The other 11 pairs | | | no | 0.117-1.000 | 1.000 |

- **4 of 21 pairs stay clear after Holm:** Sol, Sonnet and Opus above Jev, and Sol above Haiku.
- Before correction the sign-flip test clears only 6 pairs, not 10: the bootstrap's range on 12 games is too narrow (it
  clears Opus > GLM at p 0.10 by the exact test). With the bootstrap p-values and Holm, 6 pairs stay (the four above,
  Sonnet > Haiku, Luna > Jev).
- **What this changes:** claim 11's "each of the top four clearly above Haiku and Jev, Opus above GLM, GLM above Jev"
  and the draft's "two groups, the top four against GLM, Haiku and Jev" don't hold after correction. GLM can't be told
  from any of the top four (even before correction, by the exact test). The planned rank correlation with Table 1
  stands: +0.857, exact permutation p 0.024 (two-sided, all 5,040 orders).

## 3. Planned or exploratory

Full table: `labels.md` (50 rows: the 12 claims split where parts differ, plus the draft-only claims). **13 planned (one
withdrawn), 37 exploratory.**

- **Planned:** the real-time advice test (plan written before any game, reading table fixed) and its first repeat; the
  replay check; Rule 1's main measure (lone model's share of wins) for both pairs, Rule 2's kills a game and its rank
  correlation with Table 1; the person's 12 test maps (set in the draft before play); the scripts' gates for the new
  rules; the reference search players' own numbers (settings fixed on practice seeds); the limited-bullets rule's kills a
  game (a named secondary) and its withdrawn main measure.
- **Exploratory:** everything in turn mode and real time about the models except the advice test: kills as the main
  measure (named 4 Nov, after the data), the tiers, the scripts and search comparisons, every real-time reading (changed
  four times), the hint study's headline, the duel habit, solo against duel, teams; Rule 1's "half against the weakest,
  a quarter against mid-table" contrast (second pair chosen after the first's results); Rule 2's pair list; the
  limited-bullets fire-asking share and kills per firing answer (they replaced the planned kills a bullet after the
  results, because the one-bullet-an-answer cap raises kills a bullet by itself).
- Several planned results came with a design change after the data, stated in `labels.md`: Rule 1's pair and games per
  map, Rule 1's Haiku-Luna arm stopped at 12 of 24 games, Rule 2 stopped at 12 games instead of 14 or 21.

## Side check: limited bullets with the plan's correction

`results/2026-11-08-limited-bullets/paid.md` calls a difference "clear" when its 95% map range leaves out zero, with no
correction across the three models. With an exact paired test (rule and normal swapped within each map, 4,096
relabellings) and Holm across the three models, as the plan says:

- Asks to fire less: Haiku, Luna and Sol all clear (Holm 0.018, 0.018, 0.0015).
- Kills per firing answer: Sol clear (+0.20, Holm 0.0015); **Haiku's +0.05 is not** (p 0.10, Holm 0.21); Luna not.
- Kills a game: Luna and Sol lower, clear (Holm 0.006, 0.010); Haiku not (0.49).

Another session's follow-up (`results/2026-11-08-limited-bullets/followups.md`, not mine) reached the same verdict on
Haiku by a different route.

## Things that look wrong in the existing tables and notes

1. **Rule 2's pair list is uncorrected and uses a looser test than its plan** (section 2 above). Claim 11, the draft
   section 15 and the record's part 4 repeat it.
2. **Haiku's "+0.05, just clear"** (paid.md, draft 15, record part 4): not clear by the plan's test.
3. **Stale numbers in the draft:** Rule 2's ranges for Sonnet (2.58-4.17) and Luna (2.17-4.50) differ from tables.md
   (2.58-4.08, 2.17-4.42, which the tool reproduces); the person's margin over the tank is "-3.17 to +4.17" in draft 5
   but "-3.50 to +4.25" in the human README and the claims sheet.
4. **The human README** says "all 10 replay exactly" and, in the same sentence, "16 games, all exact" (a stale count);
   its dozen or so comparisons with the tank and the models carry no correction.
5. **Draft section 7's tiers** ("middle, 9-11; low, 3-5") leave GLM 5 (8.67) in neither; job 1 puts it just below the
   middle. The statistics folder's "GLM can't be separated from the middle" uses Holm over 105 pairs of 15 players; over
   the 21 model pairs it is clearly below Sonnet. Both are defensible; the paper should say which family it uses.
6. **Table 1f** says the futures sizes were "chosen in advance and run once"; the search README says the 50-future run
   came after the lock, as a curve point. Not a wrong number, but the wording should match.

## Limits

- Job 1 resamples maps, the right unit for these games, but each game was played once: it says nothing about re-running
  a model on the same game. Holm over 21 is one choice of family.
- Job 2 has 12 games; the smallest p the sign-flip test can reach is 0.0005, so with 21 pairs only near-unanimous pairs
  can clear. That is the honest power of 12 games, not a flaw of the test.
- Job 3's labels rest on what was written down and dated. Where nothing was written before the data, the claim is
  labelled exploratory even if the measure was the obvious one.

## Reproduce (from the repo root, about a second each)

```bash
nice -n 10 python3 results/2026-11-08-review-followups/tools/order_stability.py
nice -n 10 python3 results/2026-11-08-review-followups/tools/rule2_holm.py
nice -n 10 python3 results/2026-11-08-review-followups/tools/bullets_check.py
```

Deterministic (fixed seeds; exact tests). Checks built in: per_game.csv equals the statistics folder's re-read of the
logs; Rule 2's kills equal its deaths in every game; the original ten pair lines are reproduced exactly; the sign-flip
test is checked against a brute-force listing of all sign patterns. Separately checked once: Holm and sign-flip values
equal those of `results/2026-11-04-statistics/tools/stats.py`, and job 1's pair p-values equal Table 2b's.
