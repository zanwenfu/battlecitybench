# The partial-view game with scripted teams (A3a): built and checked, no game played yet

**Status (Mon 7 Dec 2026, about 11:10 pm ET).** The code of the pre-registered design is built and tested. No practice
or test game has been played, so there is no result yet. Nothing was paid; no model was called.

- **Design:** `research_notes/partial_view_plan_2026-12-07.md` (pre-registered; Amendment 1 holds the author's answers of
  7 Dec evening). It wins over anything here.
- **Choices the design did not settle:** `results/2026-12-07-partial-view-build-notes.md`, one line each, with the
  reason.

## The question

In every team game so far each tank sees the whole board, so a teammate's message can only repeat what the reader
already sees. The partial view lets each tank see enemies, bullets and power-ups only in a square around itself. Three
scripted teams then play it: one shares what it sees, one shares nothing, one passes on sightings from another game.
The question is whether the paper's checks find the gain the sharing scripts are built to get, and whether changing
the messages removes it (P1, P2a and P2b of the design's section 8).

## What is built

- **The engine** (`env/src/partialview.ts`, `env/src/env.ts`): the reset option `viewWindow` (off by default). Each
  player gets its own view, with every hint recomputed from what that tank sees; a kill recorder lists each enemy
  destroyed, by whom and how. With the switch off, every observation, prompt and log is byte for byte as before.
- **The Python harness** (`python/battle_city_bench/llm/prompt.py`, `run.py`, `replay.py`, `env.py`): prompts
  `1.2-pv` and `1.2-pv-talk` (the draft wording of section 11, for the author's later OK), letters by creation order, the
  log fields `view_window`, `seen`, `killed` and `on_field`, which the replay recomputes. Only two scripted players may
  play it; neither version can be picked by the sweep or the launcher.
- **The replay viewer** (`env/viewer/replay.ts`, `main.ts`): passes the window to the engine, names the rule in the
  title, and outlines each tank's window (P1 yellow, P2 green), for the pictures the author sees before approving R.
- **Tools** (`tools/`):
  - `pv_teams.py`: the three teams (share, share nothing, scrambled), the trusting reader, and the runner of one arm.
  - `pv_window.py`: the practice report. It applies window rules (a) and (b) and the tie rule to choose R, runs the
    scramble checks (i)-(iii) with the fallback rule, runs test 28 on the practice seeds, and writes the power statement.
  - `pv_gate.py`: the gate's thresholds (SE_S, SE_H, MDE_105, MDE_210) before any test game, and the one comparison
    after the test.
  - `pv_report.py`: the test report. Validity comes first (tests 22, 23 and 28, and optionally a replay of every log).
    Then the measures of section 7, P1, P2a and P2b with Holm, M1-M3, and the secondary contrasts.
  - `pv_common.py`: what the three report tools share (reading logs, replaying for true positions, the house
    statistics).
  - `make_fixture.py`: writes the three log fixtures.
  - `break_checks.py`: breaks each check on purpose and confirms its test fails, restoring every file.

## Checks so far (free)

- **Switch off:** the engine's whole-game identity tests and the byte-for-byte rules and turn-text tests pass.
- **What is hidden:** engine tests 5-12 pass, and Python tests 13-17 and 24-27 pass.
- **Tool tests:** `python/tests/test_pv_tools.py` checks three things. The interval and the exact test are the house
  helpers. The window rules follow section 2. The Haiku talk pairs give the published -5.7 points (-14.3 to +2.9;
  SE_H 4.40).
- **Deliberate breaks:** 34 of 34 caught (15 engine, 12 Python, 7 tools; `tools/break_checks.py`), on top of the 28
  team-script breaks recorded in the build notes.
- **A dry run** went through every tool, in scratch only, never on 14-19. Correction (8 Dec): it did use practice
  variations 1-3 (12 games on map 1, variations 1-2, and map 17, variation 3); this is disclosed in Amendment 2 of
  the plan and in `results/2026-12-08-partial-view-practice/README.md`.
  The share team's own sightings were always where the enemy with that letter really was (100%). That shows the letters,
  the reference turn and the replayed positions line up. No outcome of it is a result.

## What comes next (each step in the design)

1. The practice games on the Duke cluster (section 2, step 2; section 9), then `pv_window.py choose`, `scramble`,
   `identity`, `pv_gate.py thresholds` and `pv_window.py power`.
2. The window-size amendment with all of these. Then the author sees R and viewer pictures and says yes before any test
   game.
3. The test games in batches (variation 14 first), `pv_report.py` after each batch, and `pv_gate.py compare` at the
   end.

No LLM plays the partial view until the author approves the prompt wording (section 11). Any LLM game also needs the gate
and its own yes.
