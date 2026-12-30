# Results of 2026-11-01

Every game played for results on 2026-11-01: turn mode, 0.5 s turns (30 frames), 180 s game limit, one
player, engine hints on. 13 sweeps, 200 game logs (232 entries counting the combined set). Each log was
replayed from its actions on the Duke cluster and reproduced every recorded state exactly; its settings
matched its sweep's manifest; its summary agreed with its turn records (`validation.json`: 0 problems).
Every Mac copy matched the validated copy byte for byte before archiving.

| Sweep | Model, effort | Code | Maps x variations | Wins | Base lost | Mean kills | Mean lives lost | s per answer | Cost |
|---|---|---|---|---|---|---|---|---|---|
| `v1-base` | haiku-5-5, medium | 1dd8307 | 1-4 x 3,4,5 | 1/12 | 3 | 12.25 | 2.58 | 3.4 | $0.634 |
| `v1.1` | haiku-5-5, medium | 88f804f | 1-4 x 3,4,5 | 0/12 | 3 | 11.25 | 3.00 | 3.5 | $0.631 |
| `v1.1-sonnet` | sonnet-5-5, medium | 88f804f | 1-4 x 3,4,5 | 3/12 | 0 | 13.75 | 3.08 | 1.6 | $7.457 |
| `v1.2` | haiku-5-5, medium | 62222f1 | 1-4 x 3,4,5 | 6/12 | 1 | 16.25 | 2.08 | 3.8 | $0.792 |
| `map1-driving` | haiku-5-5, medium | 1dd8307 | 1 x 3-12 | 7/10 | 1 | 18.60 | 1.70 | 3.6 | $0.647 |
| `map1-v1.1` | haiku-5-5, medium | 88f804f | 1 x 3-12 | 6/10 | 1 | 17.70 | 1.90 | 3.6 | $0.677 |
| `confirm-v1.2-haiku` | haiku-5-5, medium | 62222f1 | 1-4 x 6-13 | 17/32 | 4 | 15.56 | 1.97 | 3.9 | $2.497 |
| `confirm-v1.2-haiku-high` | haiku-5-5, high | 62222f1 | 1-4 x 6-13 | 20/32 | 3 | 16.44 | 1.88 | 6.0 | $3.526 |
| `confirm-v1.2-sonnet` | sonnet-5-5, medium | 62222f1 | 1-4 x 6-13 | 11/32 | 3 | 15.66 | 2.25 | 1.4 | $20.796 |
| `confirm-v1.2-sonnet-high` | sonnet-5-5, high | 62222f1 | 1-4 x 6-13 | 17/28 | 1 | 17.50 | 2.00 | 5.3 | $40.014 |
| `confirm-v1.2-sonnet-high-redo-a` | sonnet-5-5, high | 62222f1 | 3 x 6 | 1/1 | 0 | 20.00 | 3.00 | 4.6 | $1.308 |
| `confirm-v1.2-sonnet-high-redo-b` | sonnet-5-5, high | 62222f1 | 4 x 7,8,13 | 0/3 | 0 | 12.00 | 3.00 | 6.1 | $3.645 |
| `confirm-v1.2-sonnet-high-final` | sonnet-5-5, high | 62222f1 | 1-4 x 6-13 | 18/32 | 1 | 17.06 | 2.12 | 5.4 | $38.677 |

- Code: `1dd8307` is the DRIVING prompt (baseline), `88f804f` is v1.1, `62222f1` is v1.2 (git tag
  `prompt-v1.2`, locked by the author).
- `confirm-v1.2-sonnet-high` hit its $40 cap and stopped 4 games (map 3 v6, map 4 v7, v8, v13; kept here
  as they were). `-redo-a` and `-redo-b` replayed those 4 in full with the same code, model and effort.
  `confirm-v1.2-sonnet-high-final` is the 32-game set: the first sweep's 28 finished games plus the 4
  replays (its manifest lists them under "replaced"). Its logs are in the three tarballs it was built from.
- Cost is what the games in each row cost. For `-final` that leaves out the 4 stopped games ($6.29 of
  the first sweep's $40.01), so Sonnet high effort cost $44.97 in all ($40.01 + $1.31 + $3.65).
- Paired comparisons (same map and variation) are in `reports/compare-*.txt`.
- The v1-base, v1.1, v1.1-sonnet, v1.2 and map1 sweeps ran on the author's Mac; the confirm sweeps ran on
  the Duke CS cluster (Slurm, partition PARTITION).

## Files

- `logs/<sweep>.tar.xz`: the JSONL game logs (config, every turn with its prompt, answer, action, outcome
  and state checkpoint, summary).
- `sweeps/<sweep>.json`: each sweep's manifest (games, settings, code version).
- `reports/<sweep>.txt`: the sweep report, rebuilt from these logs (`python -m battle_city_bench.llm.sweep --report`).
- `validation.json`: per game, the checks and the sha256 of the log.
- `SHA256SUMS`: every log (as `logs/<file>.jsonl`, inside the tarballs) and every file here.

## Checking it

```bash
cd results/2026-11-01
shasum -a 256 -c <(grep -v "  logs/2026" SHA256SUMS)          # the files here
mkdir -p /tmp/unpack/logs && for t in logs/*.tar.xz; do tar -xJf "$t" -C /tmp/unpack/logs; done
(cd /tmp/unpack && grep "  logs/2026" "$OLDPWD/SHA256SUMS" | shasum -a 256 -c -)   # the 200 logs
cd ../../python && python -m battle_city_bench.llm.replay /tmp/unpack/logs/<a log>.jsonl   # replays exactly
```
