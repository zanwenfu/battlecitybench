# Results of 2026-11-02 (all turn mode, 30 frames an answer, Duke CS cluster)

> **Correction, 7 Dec 2026:** The caching sentence is wrong: with one explicit cache mark at the end of the rules (the --cache-rules setting, from 5 Nov), Bedrock writes the rules once and every later turn reads them; and Luna's lead over Sonnet in wins does not survive correction for many tests on the 105-game set (p 0.039 becomes 0.39); the game results here stand; see results/2026-11-05-hints-off-frontier/README.md and results/2026-11-04-statistics/README.md (paper/draft.md VII.1 quotes the old lines).

Every game here passed validation (validation.json): it exists, matches its sweep's settings, its summary
agrees with its turns, and it replays exactly. SHA256SUMS covers every file, logs inside the archives included.

## gpt-6-luna (medium reasoning) through Amazon Bedrock, prompt v1.2, the 125 games Haiku and Sonnet played
Maps 1-4 x variations 6-13 and maps 5-35 x variations 6-8 (sweeps luna-v1.2-maps1-4, luna-v1.2-maps5-35;
combined in luna-v1.2-125). Paired against the v1.2 Haiku and Sonnet medium games of 2026-11-01
(haiku-v1.2-125, sonnet-v1.2-125; their logs are in results/2026-11-01 and results/2026-11-01-allmaps):

| | wins | base lost | lives lost | cost |
|---|---|---|---|---|
| gpt-6-luna | 27 | 8 | 326 | $10.26 (AWS credits, list prices) |
| Claude Haiku 5.5 | 21 | 19 | 315 | $7.75 |
| Claude Sonnet 5.5 | 16 | 17 | 319 | $70.64 |

Luna vs Sonnet: wins +0.09 per game (95% CI +0.02 to +0.17); base lost -0.07 (-0.13 to -0.02). Luna vs Haiku:
wins +0.05 (-0.02 to +0.12); base lost -0.09 (-0.16 to -0.02). Built-in AI on the same games: 56 wins.
Luna's caching on Bedrock reused nothing across turns (0.9% of input); tools/cache_test*.py show why: Bedrock
reuses only a whole earlier request as a prefix, not a shared start of independent requests.

## Prompt v1.3a and v1.3 on 24 sample games, Haiku 5.5 medium (paired with v1.2)
Maps 1-4 x variations 6-8, and maps 5, 8, 10, 12, 13, 16, 17, 22, 24, 28, 31, 34 x variation 6.

| | wins | base lost | lives lost | kills |
|---|---|---|---|---|
| v1.2 | 9 | 1 | 56 | 329 |
| v1.3a (own-tank look-ahead in turn mode) | 11 | 2 | 49 | 361 |
| v1.3 (v1.3a + too close, ice, guard post, don't fire) | 4 | 9 | 53 | 291 |

v1.3's gate (tools/gate_v13.py) stopped it after these 24, so the other 101 games never ran. All 9 eagles it
lost were shot by enemies; its plans show it driving to the guard post instead of shooting the attacker.

## Free checks
- With the v1.3 switches off, the code renders every logged v1.2 prompt exactly (326 games, 38,248 turns;
  tools/identity_check.py).
- lookahead-check.json, v13-check.json: on the v1.2 games, how often each new hint would show and whether it
  names the actual killer (tools/lookahead_check.py, tools/v13_check.py).
