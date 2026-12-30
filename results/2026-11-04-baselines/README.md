# Stronger baselines for single play (2026-11-04)

Author's yes, 2026-11-04 ~3:20 pm ET: "yes you can start items 1-3 now" (item 1: stronger baselines). No model was called
and nothing was paid: every game here is a scripted player or the game's own AI, played on the laptop under `nice`.
It answers the blind review's point that the published baselines (standing still, random moves) are strawmen
(`research_notes/blind_review_2026-11-04.md`, section 2.1).

All games are the Table 1 games: maps 1-35 x variations 6-8, turn mode, one answer per 30 frames, 180 s, one player,
hints on, prompt v1.2, through the harness's own `run_episode` (code at 0647631; the tools are in `tools/`).

## The players

- **Turret:** every answer faces up and fires; it never moves (the reviewer's policy).
- **Hint followers** (`tools/play_baselines.py`): read only the turn text a model gets and answer in the models'
  format. In order: a way out of an incoming bullet (DANGER); the first RIGHT NOW item that says what to do ("To stop
  it", "Safest", "Only way", "You could hit it by facing"); a clear shot in LINES OF FIRE; the quickest WHERE TO SHOOT
  FROM spot; the first leg of a power-up route; else the turret's answer. Never fires a way LINES OF FIRE marks as
  the eagle's.
  - *literal* takes every hint;
  - *careful* also skips firing spots an enemy already aims at, drives that cross a line of fire DRIVING warns about,
    and ways out that "put you in" another enemy's line of fire;
  - *stays home* never leaves for a firing spot or a power-up.
  The variants were built and compared on **variations 1-3** (105 other games of the same maps), never on the test
  games: three rounds of changes, one of which (not standing to shoot while another enemy has a line on the tank)
  did not help and was undone. Variations 1-3: literal 5 wins / 8.67 kills a game, careful 14 / 10.67, stays home
  5 / 8.63, turret 12 / 10.24.
- **The built-in AI at the models' pace** (`tools/autopilot_pace.ts`): the game's autopilot deciding once every 30
  frames instead of every frame. It keeps its own controls; a wrapper asks the brain on decision frames and carries the
  decision out in between (details and the two small adaptations in the file's header).

## Results (the 105 Table 1 games)

| Player | Wins | Eagle lost | Out of lives | Kills / game |
|---|---|---|---|---|
| Claude Opus 5.5 (Table 1) | 54 | 5 | 46 | 15.7 |
| gpt-6.1-sol (Table 1) | 49 | 5 | 51 | 15.4 |
| Built-in AI, every frame (Table 1) | 41 | 11 | 53 | 15.1 |
| gpt-6-luna (Table 1) | 18 | 7 | 80 | 10.2 |
| **Hint follower, careful** | **12** | 20 | 73 | **11.1** |
| Claude Haiku 5.5 (Table 1) | 11 | 16 | 78 | 10.4 |
| **Turret** | **9** | 64 | 32 | **9.2** |
| Claude Sonnet 5.5 (Table 1) | 8 | 16 | 81 | 10.5 |
| GLM 5 (Table 1) | 4 | 24 | 77 | 8.7 |
| **Hint follower, literal** | **4** | 15 | 85 | **9.3** |
| **Hint follower, stays home** | **3** | 41 | 61 | **9.3** |
| TypeSafe Jev 1.14 (Table 1) | 1 | 11 | 93 | 4.7 |
| **Built-in AI at the models' pace** | **0** | 7 | 98 | **3.4** |

The full tables with intervals and paired comparisons are in `results/paper/tables.md` (Tables 1, 2 and 5, rebuilt
with these rows); map-clustered tests with Holm correction are in `results/2026-11-04-statistics/`.

What it shows:
- **A script that only follows the hints, with no model, plays at the level of four of the seven models.** The careful
  hint follower wins more games than Haiku, Sonnet, GLM 5 and Jev and on average destroys more enemies a game than every model
  but Opus and gpt-6.1-sol. Paired on the same games, none of gpt-6-luna, Haiku and Sonnet differs from it on wins or
  kills; it beats GLM 5 (-2.39 kills a game, 95% CI -3.49 to -1.30) and Jev.
- **Opus and gpt-6.1-sol are far above every script**: +4.6 and +4.4 kills a game over the careful hint follower,
  +0.40 and +0.35 wins a game, 47 and 41 better games against 5 and 4 worse. The hints alone don't carry the top
  models.
- **The built-in AI depends on deciding every frame.** Its pace curve:

  | Decides every | 1 frame | 2 | 6 | 15 | 30 (the models') | 60 |
  |---|---|---|---|---|---|---|
  | Wins of 105 | 41 | 28 | 8 | 0 | 0 | 0 |
  | Kills / game | 15.1 | 12.7 | 10.0 | 5.5 | 3.4 | 2.0 |

  At the models' pace it loses all its lives in 98 of 105 games: its reflexes (shooting down bullets, stepping out of
  a line of fire) need per-frame reactions. So "Opus beats the built-in AI" compares a 2-per-second player with
  engine look-ahead in its prompt against a 60-per-second player without it; neither side of that comparison is
  like-for-like, and the paper should say so. The AI is a per-frame controller by design, so this row is "the same AI,
  slowed down", not "the best AI one could write for 2 decisions a second".

## Checks

- **Replay:** all 420 scripted-player logs replay exactly in the engine and match their per-game records
  (`validation.json`: 0 problems). Broken on purpose: one log with one changed answer and one record with one extra
  kill were both caught.
- **Known answer for the pace wrapper:** at one decision a frame it reproduces all 105 of the built-in AI's archived
  games (`results/2026-11-01-allmaps/builtin-ai/`) exactly: result, kills, lives lost and game seconds (0 differ).
- **The two adaptations cost nothing measurable:** switched on at one decision a frame they give 44 wins and 14.6
  kills against the AI's own 41 and 15.1 (`autopilot-pace/pace1-with-adaptations.jsonl`).
- **Deterministic:** the pace-30 run repeated gives a byte-identical file.
- A first pace wrapper played each decision through the models' answer format; even deciding every frame it lost 13
  of the AI's 41 wins, so it measured the translation, not the pace, and was dropped.

## Caveats

- The hint followers are hand-written scripts; a better one is surely possible. They are lower bounds on what the
  hints alone can do. The careful variant was chosen among three on variations 1-3; on the test games the literal and
  stay-at-home variants are reported too.
- The turret wins mostly by never leaving the eagle; it loses the eagle in 64 games.
- The built-in AI rows have no score (its games were recorded without one).

## Files

- `per-game/*.jsonl`: one line per game (stage, seed, result, kills, score, lives lost, game seconds, turns, log).
- `logs/baseline-*.tar.xz`, `sweeps/baseline-*.json`: the logs (no prompts; actions replay exactly) and manifests, as
  in `results/2026-11-02-baselines/`, read by `results/paper/make_tables.py`.
- `autopilot-pace/pace*.jsonl`: the built-in AI at 1, 2, 6, 15, 30 and 60 frames a decision.
- `validation.json`; `SHA256SUMS`.
- `tools/play_baselines.py`, `tools/validate_baselines.py`, `tools/autopilot_pace.ts`.

## Reproducing

```bash
cd python
python ../results/2026-11-04-baselines/tools/play_baselines.py $PWD RUNS OUT.jsonl hint-safe 6-8 4   # turret, hint, hint-safe, guard
python ../results/2026-11-04-baselines/tools/validate_baselines.py $PWD RUNS_PARENT ../results/2026-11-04-baselines/per-game OUT.json
cd ../env && npx esbuild ../results/2026-11-04-baselines/tools/autopilot_pace.ts --bundle --platform=node --format=esm --outfile=/tmp/ap.mjs
node /tmp/ap.mjs 30 1-35 6-8 OUT.jsonl                                                                 # ADAPT=1 with pace 1: the adaptation check
```
