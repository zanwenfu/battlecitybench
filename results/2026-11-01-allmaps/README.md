# All 35 maps, prompt v1.2 (2026-11-01, 11:18-11:36 pm ET)

Haiku 5.5 and Sonnet 5.5 at medium effort on maps 5-35 x variations 6-8 (93 games each), turn mode, 0.5 s
turns, 180 s game limit, one player, engine hints on, code `62222f1` (tag `prompt-v1.2`), Duke CS cluster,
all 186 games at once. Maps 1-4 x variations 6-13 were played earlier the same night
(`../2026-11-01/`, sweeps `confirm-v1.2-haiku` and `confirm-v1.2-sonnet`).

Validation (`validation.json`): every one of the 186 logs replayed on the cluster and reproduced every
recorded state; settings matched the manifests; summaries matched the turn records; 0 problems. Every
Mac copy matched the validated copy byte for byte before archiving.

| Sweep | Wins | Base lost | Mean kills | Mean lives lost | s per answer | Cost |
|---|---|---|---|---|---|---|
| `allmaps-v1.2-haiku` | 4/93 | 15 | 9.76 | 2.71 | 4.0 | $5.25 |
| `allmaps-v1.2-sonnet` | 5/93 | 14 | 9.91 | 2.66 | 1.4 | $49.84 |

## Against the game's built-in AI, on identical games (variations 6-8)

The built-in AI is the game's own autopilot (the player controller in `battle-city/src/engine/ai`),
played through the same environment with the same stages, seeds and 180 s limit
(`tools/autopilot_games.py`, run on the cluster at the same code; it is deterministic, so a rerun gives
the same games). It acts every frame; the models act every 30 frames (0.5 s) with the game paused.
`builtin-ai/autopilot-maps1-35-variations6-13.jsonl` has all 280 of its games (112 won).

| Maps | Games | Haiku wins | Sonnet wins | Built-in AI wins | Haiku kills | Sonnet kills | Built-in AI kills |
|---|---|---|---|---|---|---|---|
| 1-4 | 12 | 7 | 3 | 10 | 15.6 | 15.3 | 18.7 |
| 5-35 | 93 | 4 | 5 | 31 | 9.8 | 9.9 | 14.6 |
| 1-35 | 105 | 11 | 8 | 41 | 10.4 | 10.5 | 15.1 |

Per game: `per-game-maps1-35-variations6-8.csv` (maps 1-4 from the confirmation sweeps' variations 6-8).

## Files

As in `../2026-11-01/README.md`: `logs/*.tar.xz`, `sweeps/*.json`, `reports/*.txt` (rebuilt from the
archived logs), `validation.json`, `SHA256SUMS`; plus `builtin-ai/`, the per-game CSV and `tools/` (the
exact scripts used: validation, the built-in AI games, the combined Sonnet-high set, the archive builder).
