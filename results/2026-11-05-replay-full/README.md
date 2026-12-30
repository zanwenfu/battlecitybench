# Full-state replay of every archived game, on two machines (2026-11-05)

The author's yes, 2026-11-05: free items 1-5. The blind review (`research_notes/blind_review_2026-11-05.md`) pointed out that "bit-exact replay" claimed more than was checked: the usual check compares only the frame, tank positions and score at each answer. No model was called and no credit was spent.

**Result: 4,664 of 4,664 games reproduce the whole game state, identically on two machines.** The word "exact" is now earned for the engine.

## What was done

`tools/full_state.py` replays each archived game's logged actions in the engine and hashes the whole state after every step: tanks, bullets, terrain, the eagle, power-ups and enemies to come. It ran twice as cluster jobs, on two different machines (node-35 and node-38), over every log in all 75 archives in 20 results folders. `tools/compare_runs.py` compares the two passes; its output is `outputs/compare.md`.

## Results

| Measure | Count |
|---|---|
| Games | 4,664 |
| Steps hashed | 393,297 |
| Frames replayed | 11,882,167 |
| Same whole-state hash on both machines | 4,664 |
| Different | 0 |
| Replay errors | 0 |
| Differ from a logged checkpoint | 0 |
| Logs too old to have checkpoints | 0 |

Time: about 10 minutes a pass on 16 cores.

## The check can fail

`tools/break_check.py` replayed one game as logged, twice (same hash), then with the fire button of one answer turned off near the end (turn 139 of 141). The hash changed, and the usual check reported 3 problems.

## What this doesn't show

- It checks that the engine reproduces a game from its logged actions. It says nothing about re-running a model, which gives different answers each time; that is the unmade repeat run.
- Both machines are the same kind in the same cluster, with the same Node and Python. It doesn't test other operating systems or chips.
- The hash covers what the environment reports each step; anything inside the engine that never reaches that report isn't covered, though it would have to stay invisible through a whole game to matter.

The status counts in the per-game records show "playing" for duels and for time-limit games: the harness ends those, not the engine, so the engine's own status doesn't change.
