# The 8 cut-off duels, re-played (2026-11-04 evening)

The duel round robin's two batches top-oh (Opus against Haiku, cap $30) and top-os (Opus against gpt-6.1-sol, cap
$50) passed spend caps I had set while 8 games were still running, and the sweep stopped those games
(`results/2026-11-04-duel-35-maps/README.md`, correction). The author first chose to leave them out; after learning the
per-batch caps were mine and two were too tight, they agreed to re-play them ("yes to both", 2026-11-04 ~7:20 pm ET).

## How they were played

- From the start, as new games (a stopped game can't be resumed), with the round robin's code and settings: code
  3a2eb34 (the cluster's code22, the code every game of the round robin ran on), prompt versus-4, the mirrored versus
  rules without fair pickups, variation 6, turn mode, one answer per 30 frames, 180 s, medium effort; gpt-6.1-sol with
  its 2,048-token output cap through Amazon Bedrock, as before.
- `tools/replay_duels.py`: every game plays to its end; passing the projection is reported, and only the emergency stop
  stops games. It replaces the round robin's re-play tool, which capped each game at $3 (a long Opus-Sol duel costs
  about $7). Checked first: a free dry run of all 6 Opus-Sol games locally and on a cluster node (every log replays),
  and the emergency stop broken on purpose (both games of a dry run end "stopped").
- Batches (`jobs/cut8-1.json`, `jobs/cut8-2.json`, `jobs/cut8.sbatch`):

  | Batch | Games | Projection | Emergency stop | Spent | Account |
  |---|---|---|---|---|---|
  | 1 (the sample): Opus against Haiku, maps 15 and 20, Opus as P1 | 2 | $6 | $12 | $0.42 | Taste's Anthropic organization |
  | 2: Opus against gpt-6.1-sol, maps 8 and 35 from both sides, 31 and 33 with Sol as P1 | 6 | $29 | $70 (the most 6 games can cost if all run 3 minutes) | $32.50 (Opus $19.44, Sol $13.06) | Taste's organization and the AWS credits |

  $32.92 in all. Batch 2 passed its projection (reported at once) because two games ran to the 3-minute limit; nothing
  stopped. 0 unusable answers, 0 retried requests, 0 answers cut by an output cap; Opus read 70% of its input from the
  cache (gpt-6.1-sol read almost nothing: these requests used Bedrock's default caching, which reuses only a whole
  earlier request; explicit cache marks, tested 2026-11-05, read its rules from the cache on every answer after the
  first, see results/2026-11-05-hints-off-frontier). Taste was told before and after.

## Results

| Map | P1 | P2 | Result | Game seconds | Before (stopped at) |
|---|---|---|---|---|---|
| 15 | Opus | Haiku | Opus | 7.5 | 112.6 s |
| 20 | Opus | Haiku | Opus | 5.9 | 94.1 s |
| 8 | Opus | gpt-6.1-sol | Opus | 11.0 | 108.6 s |
| 8 | gpt-6.1-sol | Opus | Opus | 56.9 | 71.1 s |
| 35 | Opus | gpt-6.1-sol | Opus | 63.7 | 74.6 s |
| 35 | gpt-6.1-sol | Opus | time limit (draw) | 180.0 | 9.1 s |
| 31 | gpt-6.1-sol | Opus | time limit (draw) | 180.0 | 11.6 s |
| 33 | gpt-6.1-sol | Opus | gpt-6.1-sol | 24.3 | 12.1 s |

With them the round robin is complete, 700 games (`results/paper/versus_tables.md`, Table V1): gpt-6.1-sol against
Opus 47-21 with 2 drawn (46-18 before), still the clearest separation at the top (map-level sign-flip p = 0.014, Holm
0.029; `results/2026-11-04-statistics`); Opus against Haiku 56-4 with 10 drawn. Ratings: gpt-6.1-sol +2.14, Opus +1.20,
gpt-6-luna -0.09, Haiku -0.65, Jev -2.60. The duel diagnosis was re-run on the 700 games; none of its findings changed.

## Checks

- Every log replays exactly, on the cluster after each batch and again on the laptop with today's code.
- Each game is the same map, variation, pairing and side as the game it replaces (`was` in the manifests).

## Files

- `logs/duel-cut8.tar.xz`: the 8 logs, with prompts; `sweeps/cut8-r1.json`, `sweeps/cut8-r2.json`: their manifests.
- `tools/replay_duels.py`; `jobs/`: the game lists, the cluster job script and its logs.

Re-run (on the cluster, with code 3a2eb34 and the key file the job reads and deletes):
`sbatch jobs/cut8.sbatch 1 2 6 12`, then `sbatch jobs/cut8.sbatch 2 6 29 70`.
