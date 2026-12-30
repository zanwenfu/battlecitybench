# Versus games of 2026-11-02 and 2026-11-03: duels and the power-up race

> **Correction, 7 Dec 2026:** The 8-map hint finding ("The direction is clear; the size needs more maps") did not hold: on 27 new maps the effect went the other way, and over all 35 maps the eagle hints had no net effect (p 0.38); the game records here stand; see results/2026-11-04-duel-35-maps/README.md and paper/draft.md VII.1.

Every game is turn mode, variation (seed) 6, on maps 1, 3, 4, 8, 12, 15, 22 and 34, with Claude Haiku 5.5, gpt-6-luna
(medium reasoning, via Amazon Bedrock) and TypeSafe's Jev 1.14. All runs ran on the Duke cluster; every log replays
exactly (`python -m battle_city_bench.llm.replay`). docs/handoff.md §5 has the decisions behind each round.

| Archive (`logs/`) | Sweeps | What | Code | Spend |
|---|---|---|---|---|
| `duel-versus-2.tar.xz` | vs8, vs8-self-hj, vs8-self-luna | Duel, prompt versus-2, 72 games | 7aa34c4 | $6.06 |
| `duel-versus-3.tar.xz` | vs12-v3, vs12-v3-self (map 12), vs7-v3, vs7-v3-self-h, vs7-v3-self-luna (the other 7 maps; no Jev against itself) | Duel, prompt versus-3, 65 games | f818ad9, 43864e9 | $1.93 |
| `duel-versus-4-sample.tar.xz` | vs8-v4 | Duel, prompt versus-4, Haiku against gpt-6-luna both sides, 16 games | a97272e | $0.46 |
| `duel-versus-4-mirrored.tar.xz` | v4m-hl, v4m-lj, v4m-hj, v4m-self-h, v4m-self-j, v4m-self-l | Duel, prompt versus-4 with the mirrored versus rules, 72 games | 3a2eb34 | $2.68 |
| `race.tar.xz` | race1, race2 (samples, maps 1 and 15), race8, race8-self-h, race8-self-luna, race8-self-jev | Power-up race, collect-1 (race1) and collect-2, 96 games | 81f14f0, 43864e9 | $10.15 |
| `race-mirrored.tar.xz` | rf-hl, rf-lj, rf-hj, rf-self-h, rf-self-j, rf-self-l | Power-up race, collect-2 with the mirrored versus rules, the 72 games of race8 | 3a2eb34 | $7.60 |
| `duel-versus-4-mirrored-repeat.tar.xz` | d7-hl, d7-lj, d7-hj | Duel, versus-4, mirrored rules, variation 7: in effect a repeat of variation 6 (see below), 48 games | 3a2eb34 | $1.02 |
| `race-mirrored-variation-7.tar.xz` | r7-hl, r7-lj, r7-hj | Power-up race, collect-2, mirrored rules, variation 7, 48 games | 3a2eb34 | $5.03 |
| `duel-versus-2-mirrored.tar.xz` | v2m-hl, v2m-lj, v2m-hj | Duel, prompt versus-2 with the mirrored rules, variations 6 and 7: the hint test, 96 games | 3a2eb34 | $7.47 |
| `duel-opus-trial.tar.xz` | top-oh-t, top-ol-t, top-oj-t | Duel, versus-4, mirrored rules: Claude Opus 5.5 against the three others on map 1, both sides, 6 games | 3a2eb34 | $1.79 |

Played with the mirrored versus rules (env versus.ts): `duel-versus-4-mirrored`, `race-mirrored` and every archive
of 2026-11-03 night (the last four rows). The others have the engine's small asymmetries between the two sides.
Rounds of 2026-11-03 night left out each model against itself (the mirrored rules make the sides equal).

**A duel's variation barely changes the game.** In a duel the variation (seed) only picks the power-ups, and the
first pair comes 20 s in (POWER_UP_PAIR_MS), while the median duel ends at about 10 s. All 48 games of variation 7
began with the same prompt as their variation-6 twins; 38 of 48 ended with the same winner, and the records came out
identical. So the duel's variations 6 and 7 are repeats that measure the models' run-to-run noise, not new games;
variety in the duel has to come from more maps. The race's variations differ from the first turn (power-up places).

## Reproducing the tables

Unpack the logs into `runs/` (`tar xJf results/2026-11-03-versus/logs/<archive> -C runs`) and copy `sweeps/*.json`
into `runs/sweeps/`. Then, from `python/` (duel scripts replay each game in the engine):

```bash
T=../results/2026-11-03-versus/tools
PYTHONPATH=. python $T/duel_endings.py /tmp/v2.json vs8 vs8-self-hj vs8-self-luna
PYTHONPATH=. python $T/duel_endings.py /tmp/v3.json vs7-v3 vs7-v3-self-h vs7-v3-self-luna vs12-v3 vs12-v3-self
PYTHONPATH=. python $T/duel_endings.py /tmp/v4.json v4m-hl v4m-lj v4m-hj v4m-self-h v4m-self-j v4m-self-l
python $T/duel_compare.py "versus-2=/tmp/v2.json" "versus-3=/tmp/v3.json" "versus-4 mirrored=/tmp/v4.json"
PYTHONPATH=. python $T/duel_endings.py /tmp/d7.json d7-hl d7-lj d7-hj
PYTHONPATH=. python $T/duel_endings.py /tmp/v2m.json v2m-hl v2m-lj v2m-hj
python $T/duel_compare.py "versus-4 mirrored, variation 6=/tmp/v4.json" "versus-4 mirrored, variation 7=/tmp/d7.json" "versus-2 mirrored=/tmp/v2m.json"
PYTHONPATH=. python $T/spot_choice.py v4m-hl v4m-lj v4m-hj          # drives to a slower-to-hit eagle spot
PYTHONPATH=. python $T/spot_choice.py "--only=haiku_vs_luna|luna_vs_haiku" vs7-v3 vs12-v3 vs8-v4
```

and from the repository root:

```bash
python results/2026-11-03-versus/tools/route_follow.py v4m-hl v4m-lj v4m-hj     # route shown / taken, standing still
python results/2026-11-03-versus/tools/race_h2h.py race8 race8-self-h race8-self-luna race8-self-jev
python results/2026-11-03-versus/tools/race_h2h.py rf-hl,rf-lj,rf-hj rf-self-h rf-self-j rf-self-l
python results/2026-11-03-versus/tools/race_compare.py rf-hl rf-lj rf-hj rf-self-h rf-self-l rf-self-j
python results/2026-11-03-versus/tools/race_compare.py race1 race2 race8
python results/2026-11-03-versus/tools/race_h2h.py r7-hl,r7-lj,r7-hj
python results/2026-11-03-versus/tools/race_h2h.py rf-hl,rf-lj,rf-hj,r7-hl,r7-lj,r7-hj
```

## The hint test under the same rules (2026-11-03 night)

Prompt versus-2 (no routes to a spot that hits the eagle, no "would hit the eagle about N turns from now") against
versus-4, both with the mirrored rules, on the same 8 maps, each played twice (variations 6 and 7, which in the duel
are near-repeats). Games between different models, won-lost (undecided):

| | versus-2, mirrored | versus-4, mirrored |
|---|---|---|
| Haiku | 33-23 (8) | 46-16 (2) |
| gpt-6-luna | 52-7 (5) | 46-16 (2) |
| Jev | 1-56 (7) | 2-62 |
| Haiku against gpt-6-luna | 7-22 (3) | 16-14 (2) |
| Games to the time limit | 10 of 96 | 0 of 96 |

Haiku against gpt-6-luna, decided games, versus-2 against versus-4: Fisher exact p = 0.033. The two plays of each
game are not independent, so the honest unit is the map: Haiku's share rose on 6 maps, fell on 1 (map 12) and stayed
the same on 1 (map 4); a sign test on 7 maps gives p = 0.125. The direction is clear; the size needs more maps.

## Headline numbers

Duel, games between different models (32 a model), won-lost (undecided):

| | versus-2 | versus-3 | versus-4, mirrored rules |
|---|---|---|---|
| Haiku | 15-13 (4) | 24-8 | 23-8 (1) |
| gpt-6-luna | 25-5 (2) | 19-13 | 23-8 (1) |
| Jev | 4-26 (2) | 5-27 | 1-31 |
| Haiku against gpt-6-luna | 2-12 | 10-6 | 8-7 (1 drawn) |
| P1 against P2 wins | 22-22 | 23-25 | 25-22 |

Race, games between different models (32 a model), won-drawn-lost and points a game:

| | race8 (engine rules) | race again, mirrored rules |
|---|---|---|
| Haiku | 19-6-7, 13.7 | 20-10-2, 13.8 |
| gpt-6-luna | 20-6-6, 14.2 | 16-10-6, 13.8 |
| Jev | 2-2-28, 6.2 | 0-4-28, 5.9 |
| Haiku against gpt-6-luna | 6-5, 5 drawn (points 187-190) | 6-2, 8 drawn (points 191-185) |

Race, variation 7 (mirrored rules): Haiku 12-18-2, 13.0 points a game; gpt-6-luna 15-15-2, 13.4; Jev 1-7-24, 7.7;
Haiku against gpt-6-luna 1-2 with 13 drawn (points 188-191). Variations 6 and 7 together: Haiku 32-28-4, gpt-6-luna
31-25-8, Jev 1-11-52; Haiku against gpt-6-luna 7-4 with 21 drawn (points 379-376).
