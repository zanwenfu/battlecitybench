# Partial view (A3a): the registered test

**Status (Tue 8 Dec 2026, about 2:45 am ET).**
- The registered test is played and analysed, exactly as section 6 of the design and Amendment 2 say. Free: scripted
  players on the laptop, no model, no API call, nothing paid.
- **Validity: every check passes on all 945 games.** Every log replays exactly. Tests 22, 23 and 28 hold. No crash and
  no parse failure.
- **Result: P1 fails.** The share team won 35 of 105 games and the share-nothing team 43: -7.6 points (95% interval
  -18.1 to +2.9; exact p 0.218, Holm 0.653). P2a and P2b fail too. **The gate fails.**
- **The pre-written reading that applies is "Ruled out"** (the interval's upper end, +2.9, is below +10 points):
  "in this game, even a script that acts on every sighting gains little in wins". A3c is dropped; A4 still runs.
- Not committed. The Drive copy is not made yet (see "Not done here").

**Design:** `research_notes/partial_view_plan_2026-12-07.md` (sections 4-8; Amendments 1 and 2). It wins over anything
here. **Practice and the frozen window:** `results/2026-12-08-partial-view-practice/README.md`.

## The question

When each tank of a team sees only a window around itself, a teammate's message can carry facts the reader lacks. Three
scripted teams play this game. They differ only in what the message channel carries: the share team sends every enemy
it sees, the share-nothing team sends nothing, and the scrambled team passes on real messages from another game, moved
in time and with their letters changed. The scripts are built to drive toward a reported enemy. The question is whether
the paper's usual checks, at the usual 105 games, find a gain in wins from the shared information (P1), and whether
changing the messages' content removes it (P2a, P2b).

## What was played

| Arm | View | Channel carries | Role | Games |
|---|---|---|---|---|
| PS | partial, R = 8 | share | main | 105 |
| PN | partial, R = 8 | share nothing | main (reference team) | 105 |
| PX | partial, R = 8 | scrambled | main | 105 |
| FS | full (R = 26) | share | pipeline check | 105 |
| FN | full | share nothing | pipeline check | 105 |
| FX | full | scrambled | pipeline check | 105 |
| PT | partial, R = 8 | share, trusting reader | secondary | 105 |
| FT | full | share, trusting reader | secondary | 105 |
| HEED | switch off (prompt v1.2) | none | test 28 | 105 |

- **Games:** maps 1-35 x variations 14, 15 and 16, the same 105 games in every arm. Turn mode, 30 frames an answer,
  180 s at most, prompt 1.2-pv-talk (scripts only; the heeding scripts play v1.2 with the switch off). In all, 945
  games. Every game ended as won, eagle or dead; none reached the 180 s limit (the longest lasted 100.6 s).
- **Scrambled arms:** the registered rule (10 turns later, letters moved one place on), with the practice donors of
  section 5. A test game at variation v takes the practice share game on the same map at variation v - 13, in the same
  view (R = 8 for PX, the full view for FX).
- **Turn texts:** the eight test arms log every turn text (section 9; section 12: A4 chooses its moments from them).
  The heeding games log none, as on practice.
- **The author's yes.** At about 1:25 am ET on 8 Dec the author said "yes to both" to Claude's two questions; the first
  was to run the registered test at R = 8 as written, on variations 14-16 (Amendment 2, item 7). The test runs free on
  the laptop, as the practice games did (Duke's queue was full).
- **Where and when.** On the laptop, one batch at a time, each under `nice -n 10`. A batch is one arm at one variation,
  35 games (the first was split into a 5-game timing batch and 30 games). The driver read `uptime` and
  `memory_pressure` before each batch and paused 20 s after it. 28 batches from 2:09:06 to 2:26:49 am ET; the longest
  took 16.5 s; all took 361 s of wall time. The load before a batch was 2.9 to 5.6 (14 cores); free memory was 35% to
  56%. Variation 14 was played first (2:09 to 2:14 am), checked and read, then variations 15 and 16 (2:16 to 2:27 am).
- **The driver** is `tools/pv_drive_test.py`: a copy of the practice driver changed only to play the test arms. The
  games were played by the registered `pv_teams.py`, unchanged.

## Checks before the first game (`outputs/prechecks.json`, 2:08 am ET)

- HEAD was f10b374, the commit of Amendment 2.
- Of the 33 files that played or scored the practice games, 32 have the same SHA-256 as on practice. The other,
  `prompt.py`, differs from b992566 only by `VIEW_CELLS = 8` and its comment (checked with `git diff`). Nothing in the
  code reads `VIEW_CELLS`; the games take the window from the driver (`--view 8` or `26`).
- The engine bundle's SHA-256 equals the practice one (e5e82c08...). No file in `env/src` or `battle-city/src` is newer
  than the bundle, and `git status` shows no change under `env/`, `python/`, `battle-city/` or the registered tools.
- **Variations 14-16 were unused.** No game log on disk named them: 8,036 `.jsonl` files in the repo (its `runs/` folder
  and the practice folder included) and in the scratchpad, read by their config line, their name and their rows'
  fields; and the member names of 284 archives (every archive in the scratchpad, and the repo's archives made since
  7 Dec at 6 pm). The A2 list of every logged game has a variation column ("seed"); its 10,015 rows hold variations
  0 to 10 only (`outputs/seed_scan.json`; scripts `tools/seed_scan.py`, `tools/prechecks.py`).
- All 210 donor games were present (`outputs/donor_sha256.json`).
- **After the last game** the 33 files still had the same SHA-256 (`outputs/code_manifest_before.txt`,
  `code_manifest_after.txt`). HEAD had moved to cf46ee9 by then: two commits by other sessions (the A2 and A3b plans).
  They change 22 files, none of which the games, the tools, the donors or the gate read
  (`outputs/head_after_games.json`).

## Validity (section 6: a surprise is a validity failure only)

| Check | Variation 14 (315 games) | All 945 games |
|---|---|---|
| Every game present, of the right map, variation, team and view, ending won, eagle, dead or timeout | holds | holds |
| Every log replays exactly (`verify_log`, which also recomputes `seen`, `killed` and `on_field`) | holds | holds |
| Test 22: FS, FN and FX play identical games, turn by turn | holds (35 pairs) | holds (105 pairs) |
| Test 23: every scrambled message follows the rule from its donor (name, SHA-256, every message, and the teammate's TEAM TALK one turn later) | holds (70 games) | holds (210 games) |
| Test 28: FS plays the same games as the heeding scripts with the switch off | holds (35 pairs) | holds (105 pairs) |
| Every batch exited 0, with nothing on stderr | holds (10 batches) | holds (28 batches) |
| Every scrambled game's donor is the practice game at v - 13 with the rule (10, 1) | holds | holds |

- The checks ran the registered function `pv_report.validity()` unchanged. On variation 14: `tools/pv_validity.py`
  (`outputs/validity_v14.json`). On all 945: `tools/pv_validity.py --no-verify` for the batch, row and donor checks
  (`outputs/validity_all_noreplay.json`), and the registered report with `--verify`, which replays every log and stops
  before any outcome if a check fails (`outputs/report.json`, "validity").
- **The games were read, not only counted** (variation 14, maps 1 and 12; `outputs/read_v14.txt`, from
  `tools/read_games.py`). What was seen:
  - A share message lists exactly the enemies in the writer's own ENEMIES IN YOUR VIEW list, with the same positions,
    and appears word for word in the teammate's TEAM TALK one turn later.
  - The reader drives toward a reported enemy only when that enemy is not in its own list. On map 1, turn 17, P2 saw
    none of the 2 enemies on the field and drove 4 cells left toward enemy B, which P1 had reported at row 0, col 8.
  - The exploring step acts only when the tank sees none of the enemies on the field (for example, map 1, turn 2: "You
    see 0 of the 1 enemy on the field", and the tank drives toward an entry point).
  - The share-nothing team writes no message; its TEAM TALK always reads "nothing said yet", and it never acts on a
    sighting.
  - The trusting reader also drives toward enemies it sees itself (map 1, turn 20: it sees D and acts on "Sighting D").
  - In the full view no tank ever acts on a sighting or explores, and FS and FN play the same game.
  - A scrambled message is the donor's message of 10 turns later with each letter moved one on. For example, the donor
    wrote "B row 4.3 col 16.0" at turn 14, and the tank received "C row 4.3 col 16.0" at turn 5. At that moment no
    enemy was on the field, and the reader still drove toward the reported cell, as the rules say it should.
- **Scramble checks on the test games** (section 5's checks, descriptive here; `outputs/report.json`, PX):
  (i) 116 of the 3,384 acted-on scrambled sightings (3.4%) had a real enemy within 1.0 cell; (ii) 31 of the 19,300
  scrambled sightings (0.16%) were within 1.0 cell of the enemy with that letter; (iii) the ratio of acting rates is
  1.13 (M2 below). The donor game had ended by turn t + 10, so the message was "", on 1,609 of the 11,613 scrambled
  turns (14%), in 64 of the 105 games (`outputs/m2_team_turns.json`).

## Results

**Per arm** (105 games each; `outputs/report.json`, "measures").

| Arm | Wins | Team kills a game | Lost bases | Both tanks out | Answers acting on a sighting | Exploring answers | Message-first kills |
|---|---|---|---|---|---|---|---|
| PS | 35 | 14.75 | 8 | 62 | 2,949 of 22,846 | 3,878 | 254 of 1,529 |
| PN | 43 | 15.80 | 11 | 51 | 0 of 24,064 | 6,025 | none by definition |
| PX | 34 | 15.06 | 12 | 59 | 3,384 of 23,226 | 3,987 | 2 of 1,561 |
| FS | 48 | 15.90 | 20 | 37 | 0 of 24,282 | 0 | 0 of 1,638 |
| FN | 48 | 15.90 | 20 | 37 | 0 of 24,282 | 0 | none by definition |
| FX | 48 | 15.90 | 20 | 37 | 0 of 24,282 | 0 | 0 of 1,638 |
| PT | 41 | 15.76 | 10 | 54 | 5,406 of 23,706 | 3,971 | 279 of 1,639 |
| FT | 51 | 16.56 | 7 | 47 | 9,565 of 24,428 | 0 | 0 of 1,733 |

"Message-first kills" are credited bullet kills of an enemy that a message had placed within 1.0 cell of its true
position before the killer first saw it (section 7), out of all credited bullet kills.

**The family** (Holm over three; a prediction holds when its Holm-adjusted exact p is below 0.05 and its estimate is
on the predicted side). Per-pair differences in points of games won; the exact sign-flip test by map; 95% intervals
from resampling the 35 maps.

| | Prediction | Estimate (points) | 95% interval | Exact p | Holm p | Holds |
|---|---|---|---|---|---|---|
| P1 | PS - PN > 0 | -7.6 | -18.1 to +2.9 | 0.218 | 0.653 | no |
| P2a | PS - PX > 0 | +1.0 | -8.6 to +11.4 | 1.000 | 1.000 | no |
| P2b | (PX - PN) - 0.5 x (PS - PN) < 0 | -4.8 | -13.3 to +3.8 | 0.342 | 0.685 | no |

- For comparison only, as if the three joined the paper's 42 planned tests (Holm over 45): 1.000 for each.
- **P3** (a pipeline check, not a result): the three full-view arms with the main reader played identical games in all
  105 pairs. **P4** equals P1 pair by pair (-7.6 points), because FS - FN is 0 on every pair; it is not a separate
  result.
- **Beside the family, PX - PN:** -8.6 points (-18.1 to +1.0; exact p 0.151). Its upper end is below +10 points.

**Checks that the scripts used the messages** (outside the family):

| | Rule | Value | Holds |
|---|---|---|---|
| M1 | The share team acts on a sighting in at least half of its games | 105 of 105 games | yes |
| M2 | The scrambled team's acting rate is 0.5 to 2 times the share team's (answers, as the registered tool counts) | 14.6% against 12.9% of answers: ratio 1.13 | yes |
| M3 | The message-first share is higher in PS than in PX | 16.6% against 0.13%: +16.5 points (+14.0 to +19.0) | yes |

- M2 by team turns, beside it (Amendment 2, item 3; a turn counts if either tank acts on a sighting): 24.8% (2,882 of
  11,613) against 24.7% (2,826 of 11,423), a ratio of 1.00 (`outputs/m2_team_turns.json`).

**Secondary, two-sided, labelled** (outside the family):

| Contrast | Estimate | 95% interval | Exact p |
|---|---|---|---|
| Team kills, PS - PN | -1.05 kills a game | -2.00 to -0.04 | 0.049 |
| Team kills, PS - PX | -0.30 kills a game | -1.36 to +0.76 | 0.595 |
| Lost bases, PS - PN | -2.9 points | -10.5 to +4.8 | 0.656 |
| Lost bases, PS - PX | -3.8 points | -13.3 to +5.7 | 0.565 |
| FT - FN (the trusting reader's full-view effect) | +2.9 points | -11.4 to +17.1 | 0.801 |
| (PT - PN) - (FT - FN) (the interaction, predicted above 0) | -4.8 points | -21.9 to +13.3 | 0.690 |

**The gate** (`outputs/gate.json`, `pv_gate.py compare` against the thresholds of Amendment 2: MDE_105 = 21.7 points,
MDE_210 = 15.4 points). P1 and P2a do not hold, M1-M3 hold, and the P1 estimate is -7.6 points, below both thresholds.
**Verdict: fail.** The secondary interaction, -4.8 points, is below MDE_105.

**Claude's guesses in the design** (section 8, written to be checked; not tests): P1 +10 to +30 points (it was -7.6);
PX - PN between -10 and +10 (it was -8.6); PS loses the base more often than PN (it lost it less often, 8 against 11);
the message-first share 30-60% in PS (it was 16.6%) and under 5% in PX (it was 0.13%).

## The pre-written readings that apply (section 8, word for word)

The rules are applied by `tools/readings.py` to the two JSON outputs (`outputs/readings.json`).

**P1 fails.** The plan: "**P1 fails.** One of three readings, fixed now. In each, A3c and A7b are dropped (paper plan
section 6); A4 still runs." (Amendment 1 notes that A7b no longer exists.)

- **"Ruled out" applies.** Its condition is met: P1's upper end, +2.9 points, is below +10. The plan: "*Ruled out*
  (the upper end is below +10 points): "in this game, even a script that acts on every sighting gains little in
  wins"."
- "Inconclusive" does not apply: its condition needs the upper end to reach +10 points or more.
- **"Wins miss it" needs a decision.** The plan: "*Wins miss it* (P1 fails, but team kills, message-first kills or
  sighting turns clearly rise): S4's point that measures of how the tanks play see what wins miss."
  - Team kills did not rise. The share team killed fewer: -1.05 kills a game (-2.00 to -0.04; p 0.049).
  - Message-first kills and sighting turns are higher in PS than in PN, but the share-nothing team has none of either
    by definition (section 7). So read word for word, this part of the condition holds whatever the games show. The
    plan does not say what they should rise against. Against the scrambled team, the message-first share is clearly
    higher (M3: +16.5 points, +14.0 to +19.0), and the acting rate is about the same (M2).
  - Claude's view: "Ruled out" is the reading. The only measure of play that is not zero by design, team kills, went
    the other way. Message-first kills and sighting turns show that the scripts used the messages (M1, M3), not that
    the share team played better. The author decides.
- The reading "If M1 or M2 fails, a null P1 is reported as "the scripts rarely used the messages"" does not apply:
  M1 and M2 hold. The scripts used the messages, and the share team still did not win more.

**P2a fails.** The plan: "**P2a fails:** the checks did not tell true from false content. The content claim is not
made, and the gate fails." The reading "**P2a holds, and scrambled also gains**" does not apply.

**P2b fails.** The plan: "**P2b fails** (scrambled recovers half the gain or more): the content claim is weakened to
"much of the gain comes from moving toward plausible places", and reported so." Word for word this applies, since P2b
does not hold. There was no sharing gain to recover (P1 is -7.6 points), and P2a's failure already means the content
claim is not made, so there is no content claim left to weaken.

**The gate fails.** The plan: "**Fail:** anything else. A Haiku team test in the partial view is then unlikely to be
informative, and none is proposed." Beside it, the plan: "If it is below `MDE_105`, the report says that A3c's
interaction test may be weak even if the gate passes." The interaction (-4.8 points) is below MDE_105 (21.7 points).
The gate did not pass, so this changes nothing.

**What the practice step predicted.** Amendment 2's power statement gave P1 a 0.3% chance to hold and the gate about 0%.
The test agrees with it.

## Limits

- **Scripted players in one game.** The result says what these scripts gain from sightings in Battle City at R = 8.
  It says nothing about LLM teams. The scripts are not an upper bound for an LLM: they ignore bullets and threats to
  the eagle that a teammate could report (section 8).
- **The share team lost more tanks.** Both of its tanks ran out of lives in 62 games, against 51 for share nothing.
  The design named a related risk: a reader that leaves the base to hunt may lose the base more often. Here it lost the
  base less often (8 against 11). Both counts are descriptive; no test was planned for them. On practice, most deaths
  from an unseen enemy at R = 8 came from one that neither tank saw in time (50 of 62; the practice README).
- **"Wins miss it"** leaves a choice open (above). The author decides; Claude's view is "Ruled out".
- **The laptop, not Duke.** The games are deterministic and every log replays exactly. A replay on a second machine is
  the A2 step's job, not this one's.
- **The engine bundle** is not tracked by git. Its SHA-256 is recorded, and no engine source changed after it was built.
- **The registered report replays the logs.** On the laptop its log-by-log helper ran in chunks of at most 150 logs,
  with a load check and a 15 s pause between chunks (`tools/paced.py`; `outputs/report_pacing.json`). The registered
  functions ran unchanged, in the same order.

## Not done here (owed by the main session)

- **The Drive copy** (the author's rule: results are not safe on the laptop). Section 9 names the folder and the
  `remote:` remote with its own config. Copy this folder, with `outputs/test_runs.tar.xz`, and check it.
- **The commit:** this folder, its row in `docs/results_catalog.md` and its block in `paper/draft.md` Part VI, then
  `python3 -I paper/tools/draft_coverage.py` (project rule). The practice README packs its `runs/` after the test;
  `outputs/practice_runs.tar.xz` there already holds them byte for byte. The test's checker reads the donors from that
  `runs/` folder, so keep it, or unpack the archive, to rerun the checker.
- **Tell the author** the result and the open choice on "Wins miss it".

## Files

- `outputs/report.json` (the registered report: validity, measures, the family, M1-M3, secondary),
  `outputs/gate.json` (the gate), `outputs/readings.json` (the readings applied).
- `outputs/prechecks.json`, `seed_scan.json`, `donor_sha256.json`, `code_manifest_before.txt`,
  `code_manifest_after.txt`, `head_after_games.json`: checks before and after the games.
- `outputs/validity_v14.json`, `validity_all_noreplay.json`, `read_v14.txt`, `m2_team_turns.json`,
  `report_pacing.json`.
- `outputs/batch_log.jsonl`: the 28 batches (arm, variation, maps, games, start and end, wall seconds, load and memory
  before, exit).
- `runs/`: the 945 logs (1.0 GB unpacked). `outputs/test_runs.tar.xz` (25.9 MB; SHA-256 ac468c91...) holds them, each
  checked byte for byte against `runs/` (`outputs/test_runs_check.json`; also `xz -t` and `tar -t`: 945 members).
  `runs/` is kept for the checker.
- `rows/`: one JSON row a game, a file a batch.
- `tools/`: `pv_drive_test.py` (the driver), `pv_validity.py`, `read_games.py`, `paced.py`, `pv_report_paced.py`,
  `team_turns.py`, `readings.py`, `pack_runs.py`, `prechecks.py`, `seed_scan.py`.

**How to reproduce the analysis** (from the repo root; no game is played): `python3 -I -B
results/2026-12-08-partial-view-test/tools/pv_report_paced.py --runs results/2026-12-08-partial-view-test/runs --donors
results/2026-12-08-partial-view-practice/runs --view 8 --code python --verify --json report.json`, then `python3 -I -B
results/2026-12-07-partial-view/tools/pv_gate.py compare --thresholds
results/2026-12-08-partial-view-practice/outputs/thresholds.json --report report.json`. Without the pacing,
`results/2026-12-07-partial-view/tools/pv_report.py` takes the same arguments and gives the same output.

## Batch log (times as the laptop clock showed them, US Eastern)

| Batch | Arm | Variation | Maps | Games | Start (ET) | Seconds | Load before | Memory free before | Exit |
|---|---|---|---|---|---|---|---|---|---|
| t001 | PS | 14 | 1-5 | 5 | 2:09:06 am | 2.0 | 4.45 | 36% | 0 |
| t002 | PS | 14 | 6-35 | 30 | 2:09:28 am | 10.9 | 3.89 | 40% | 0 |
| t003 | PN | 14 | 1-35 | 35 | 2:09:59 am | 12.1 | 4.54 | 35% | 0 |
| t004 | PX | 14 | 1-35 | 35 | 2:10:31 am | 12.9 | 4.41 | 44% | 0 |
| t005 | FS | 14 | 1-35 | 35 | 2:11:04 am | 14.8 | 4.51 | 41% | 0 |
| t006 | FN | 14 | 1-35 | 35 | 2:11:39 am | 14.5 | 3.83 | 42% | 0 |
| t007 | FX | 14 | 1-35 | 35 | 2:12:13 am | 15.7 | 4.17 | 40% | 0 |
| t008 | PT | 14 | 1-35 | 35 | 2:12:49 am | 13.5 | 4.70 | 40% | 0 |
| t009 | FT | 14 | 1-35 | 35 | 2:13:23 am | 15.6 | 4.68 | 41% | 0 |
| t010 | HEED | 14 | 1-35 | 35 | 2:13:58 am | 12.5 | 4.81 | 43% | 0 |
| t011 | PS | 15 | 1-35 | 35 | 2:16:53 am | 12.3 | 4.15 | 49% | 0 |
| t012 | PN | 15 | 1-35 | 35 | 2:17:25 am | 12.1 | 3.98 | 49% | 0 |
| t013 | PX | 15 | 1-35 | 35 | 2:17:57 am | 12.0 | 4.31 | 42% | 0 |
| t014 | FS | 15 | 1-35 | 35 | 2:18:29 am | 14.1 | 3.62 | 52% | 0 |
| t015 | FN | 15 | 1-35 | 35 | 2:19:03 am | 13.7 | 3.26 | 55% | 0 |
| t016 | FX | 15 | 1-35 | 35 | 2:19:37 am | 14.4 | 3.54 | 53% | 0 |
| t017 | PT | 15 | 1-35 | 35 | 2:20:12 am | 13.4 | 3.14 | 53% | 0 |
| t018 | FT | 15 | 1-35 | 35 | 2:20:45 am | 16.5 | 4.04 | 55% | 0 |
| t019 | HEED | 15 | 1-35 | 35 | 2:21:21 am | 12.9 | 5.59 | 56% | 0 |
| t020 | PS | 16 | 1-35 | 35 | 2:22:14 am | 11.5 | 3.86 | 53% | 0 |
| t021 | PN | 16 | 1-35 | 35 | 2:22:46 am | 11.9 | 3.45 | 54% | 0 |
| t022 | PX | 16 | 1-35 | 35 | 2:23:18 am | 11.9 | 3.30 | 49% | 0 |
| t023 | FS | 16 | 1-35 | 35 | 2:23:50 am | 15.7 | 2.88 | 52% | 0 |
| t024 | FN | 16 | 1-35 | 35 | 2:24:25 am | 13.4 | 3.26 | 53% | 0 |
| t025 | FX | 16 | 1-35 | 35 | 2:24:59 am | 13.6 | 3.70 | 53% | 0 |
| t026 | PT | 16 | 1-35 | 35 | 2:25:32 am | 11.6 | 3.49 | 56% | 0 |
| t027 | FT | 16 | 1-35 | 35 | 2:26:04 am | 13.6 | 3.31 | 54% | 0 |
| t028 | HEED | 16 | 1-35 | 35 | 2:26:38 am | 11.6 | 3.60 | 54% | 0 |
