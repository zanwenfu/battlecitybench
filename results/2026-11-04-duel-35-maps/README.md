# The duel on all 35 maps with five models, the hint test on 27 more maps, the hint-following tank, and the side-bias test (2026-11-04)

> **Correction, 7 Dec 2026:** The power-up fix this README calls for was made after these duels (fair pickups, with a test), and replaying all 1,470 duels with it on changes none of them; the five-model ratings here are superseded by the seven-model ratings over all 1,470 duels (Table V1c, results/2026-11-09-full-package/README.md); see paper/draft.md VI.1.

Author's yes, 2026-11-04 ~12:15 am ET: "yes to items 1-4, and make sure you maximize the speed and minimize our cost".
All games: duel, prompt versus-4 (the hint test also versus-2), the mirrored versus rules, variation 6, 180 s, turn
mode, one answer per 30 frames, code 3a2eb34 (Duke folder code22), Duke cluster, 1:08-1:47 am ET. Every log replays
exactly (`python -m battle_city_bench.llm.replay`; each job's replay check: 0 logs did not reproduce).

Models: Claude Opus 5.5 and Haiku 5.5 (medium effort, Anthropic API, Taste's organization), gpt-6.1-sol (medium,
output cap 2,048, as in its single-player games) and gpt-6-luna (medium, cap 4,096) on Amazon Bedrock (AWS credits),
TypeSafe Jev 1.14 (the author's TypeSafe credit). Player lists: `jobs/vs-players-*.json`.

| Archive (`logs/`) | Sweeps | What | Games | Spend |
|---|---|---|---|---|
| `duel-opus.tar.xz` | top-oh-t, top-ol-t, top-oj-t (map 1, the trial of 2026-11-03), top-oh, top-ol, top-oj (the other 34 maps) | Opus against Haiku, gpt-6-luna and Jev, both sides | 210 | $71.93 (trial $1.79 of it) |
| `duel-sol.tar.xz` | top-sh-t, top-sl-t, top-sj-t, top-os-t (map 1), top-sh, top-sl, top-sj, top-os (34 maps), top-sl-r (2 re-plays) | gpt-6.1-sol against Haiku, gpt-6-luna, Jev and Opus, both sides | 282 | $81.03 |
| `duel-cheap-27-maps.tar.xz` | d35-hl, d35-lj, d35-hj | Haiku, gpt-6-luna and Jev on the 27 maps the versus rounds had not used (with v4m-* of 2026-11-03: all 35) | 162 | $3.10 |
| `hint-test-versus-2-27-maps.tar.xz` | v2n-hl | Haiku against gpt-6-luna with prompt versus-2 on the same 27 maps (with v2m-hl: all 35) | 54 | $2.37 |
| `hint-tank.tar.xz` | hf-h, hf-l, hf-j (35 maps), hf-o, hf-s (maps 1, 3, 4, 8, 12, 15, 22, 34) | The hint-following scripted tank against each model, both sides | 242 | $8.58 |
| `duel-jev-reruns.tar.xz` | jev-r1 (2-game sample), jev-r2 (57) | The 59 games re-played after Jev's credit ran out (below) | 59 | $9.44 |

New spend this round: $174.65 (Opus $102.84 and Haiku $4.77 on Taste's org; gpt-6.1-sol $59.50 and gpt-6-luna $5.84
on AWS credits; Jev $1.72 TypeSafe), against the estimate of about $214 plus about $7 for the re-plays. 0 unusable
answers of about 27,000.

**Re-plays:** Jev's TypeSafe credit ran out at about 1:17 am ET (API error 402). 59 games ended on that error: 50 of
gpt-6.1-sol against Jev (top-sj), 8 of Jev against gpt-6-luna on the new maps (d35-lj), 1 of Opus against Jev
(top-oj, map 12). After the author's top-up (~2:20 am ET) the same 59 games were played again with
`tools/scripted_duels.py redo` (`jobs/redojev.sbatch`, `jobs/redo-jev-1.json` then `-2.json`: a 2-game sample, read,
then 57), as jev-r1 and jev-r2; every table counts the re-play and leaves the broken game out. They cost $9.44 against
the estimate of about $7 (gpt-6.1-sol's games against Jev ran longer than its average). Two games of gpt-6-luna
against gpt-6.1-sol ended before their first turn on a Bedrock connection error and were re-played (top-sl-r).

**Correction (2026-11-04, 3:30 am ET): 8 games were cut short by spend caps and are not finished.** Two sweeps passed
their own spend cap while games were still running, and the sweep stopped those games (result "stopped"): top-oh
passed $30 (Opus against Haiku, maps 15 and 20, Opus as P1) and top-os passed $50 (Opus against gpt-6.1-sol, maps 8
and 35 from both sides, and maps 31 and 33 with gpt-6.1-sol as P1). An earlier version of these tables counted them as
undecided; they are now left out like the API-error games. The author first chose to leave them out, then (after
learning the caps were mine and too tight) agreed to re-play them: they were re-played from the start on 2026-11-04
evening with the same code and settings (results/2026-11-04-duel-cut8; $32.92), and every game now plays to its end
(docs/handoff.md §5). The tables below are `results/paper/make_versus_tables.py`'s (700 games, the re-plays in).

The side-bias test's 1,470 scripted games (sweeps sb-engine-*, sb-mirrored-*) cost nothing and replay exactly from
the code, so their logs are not kept here (a copy is on the author's Drive); re-create them with `jobs/sidebias.sbatch`.

## The duel round robin on 35 maps

700 games between different models: every pair on every map from both sides, 70 a pair (the 8 cut-off games by
their re-plays). Bradley-Terry ratings (a draw counts
half a win to each side), log scale with mean 0, 95% intervals by resampling the 35 maps:

| Model | Won-lost-undecided | Rating (95% CI) |
|---|---|---|
| gpt-6.1-sol | 248-30-2 | +2.14 (+1.79 to +2.60) |
| Claude Opus 5.5 | 193-66-21 | +1.20 (+0.90 to +1.58) |
| gpt-6-luna | 124-142-14 | -0.09 (-0.39 to +0.23) |
| Claude Haiku 5.5 | 93-172-15 | -0.65 (-0.94 to -0.36) |
| TypeSafe Jev 1.14 | 16-264-0 | -2.60 (-3.24 to -2.17) |

Head to head (row's wins-losses-undecided against column):

| | Haiku | Jev | gpt-6-luna | Opus | gpt-6.1-sol |
|---|---|---|---|---|---|
| Haiku | | 61-9-0 | 24-41-5 | 4-56-10 | 4-66-0 |
| Jev | 9-61-0 | | 5-65-0 | 2-68-0 | 0-70-0 |
| gpt-6-luna | 41-24-5 | 65-5-0 | | 13-48-9 | 5-65-0 |
| Opus | 56-4-10 | 68-2-0 | 48-13-9 | | 21-47-2 |
| gpt-6.1-sol | 66-4-0 | 70-0-0 | 65-5-0 | 47-21-2 | |

Sides: P1 won 335, P2 won 339, 26 undecided. In single play Opus and gpt-6.1-sol were level (51% and 47% wins, CIs
overlapping); in the duel gpt-6.1-sol beats Opus 47-21 with 2 drawn (46-18 on the 692 games before the re-plays).

## The hint test on all 35 maps (Haiku against gpt-6-luna, variation 6)

| Maps | versus-2 (no eagle routes or hit times) | versus-4 |
|---|---|---|
| The 8 of the earlier rounds | gpt-6-luna 12-3 (1 undecided) | Haiku 8-7 (1) |
| The 27 new ones | Haiku 27-25 (2) | gpt-6-luna 34-16 (4) |
| All 35 | Haiku 30-37 (3) | Haiku 24-41 (5) |

Fisher exact on decided games: 8 maps p = 0.13 (with both plays of 2026-11-03, 7-22 against 16-14, p = 0.033); 27 new
maps p = 0.047, the other way; all 35 p = 0.38. By map, Haiku did better with the hints on 10, worse on 14, the same
on 11 (sign test p = 0.54). **The earlier reversal does not generalize:** the hints change who wins, but the direction
depends on the map, and over all 35 maps there is no net effect.

## The hint-following tank (a script that takes the versus-4 eagle hints literally)

| Against | Maps | Model won | Script won | Undecided |
|---|---|---|---|---|
| gpt-6.1-sol | 8 | 16 | 0 | 0 |
| Opus | 8 | 15 | 1 | 0 |
| gpt-6-luna | 35 | 41 | 18 | 11 |
| Haiku | 35 | 37 | 22 | 11 |
| Jev | 35 | 15 | 51 | 4 |

The hints alone do not win the duel: every model but Jev beats the script, the two strongest almost always.

## The side-bias test (no model, no cost)

A scripted tank plays itself, both sides the same policy and the same random stream, on all 35 maps, under the
engine's rules and under the mirrored versus rules. With identical play, any win by one side comes from the rules.
Policies: hint (variation 6), noisy (30% random answers, variations 1-10), wild (60% random, variations 1-10).

| Policy | Rules | Games | P1 won | P2 won | Draw | Time out | Maps with a side win |
|---|---|---|---|---|---|---|---|
| hint | engine | 35 | 4 | 17 | 4 | 10 | 21 |
| hint | mirrored | 35 | 1 | 1 | 22 | 11 | 2 |
| noisy | engine | 350 | 41 | 131 | 151 | 27 | 28 |
| noisy | mirrored | 350 | 1 | 0 | 311 | 38 | 1 |
| wild | engine | 350 | 47 | 129 | 156 | 18 | 33 |
| wild | mirrored | 350 | 0 | 0 | 314 | 36 | 0 |

Under the engine's rules, a tank playing itself wins on one side in about half the games, P2 three times as often as
P1. Under the mirrored rules 3 of 1,035 games had a side win. `tools/first_split.py` found the cause in all three: a
**fifth asymmetry**. Power-ups come in mirrored pairs; when the two tanks meet head on in the middle, one tank can
touch both of a pair, and the engine handles P1 first, so P1 takes both (one game ended P1 2 stars, P2 none). None of
the 1,073 finished model duels under the mirrored rules shows this (`tools/pickups.py`: 50 reached any power-up, 0 in
the double-pickup pattern). A fix belongs in the next version of the mirrored rules, with a test.

## Reproducing

Unpack the logs into `runs/` and copy `sweeps/*.json` into `runs/sweeps/` (with the 2026-11-03 archives for v4m-*,
d7-* and v2m-*). From the repository root:

```bash
T=results/2026-11-04-duel-35-maps/tools
python $T/duel_round.py v4m-hl v4m-lj v4m-hj d35-hl d35-lj d35-hj top-oh-t top-ol-t top-oj-t top-sh-t top-sl-t top-sj-t top-os-t top-oh top-ol top-oj top-sh top-sl top-sj top-os top-sl-r jev-r1 jev-r2
```

The side-bias tables come from `tools/side_bias.py` on the cluster's runs folder after `jobs/sidebias.sbatch`.
