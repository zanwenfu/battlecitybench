# Partial view (A3a): the practice games, the window size, and the power statement

**Status (Tue 8 Dec 2026, about 1:50 am ET).**
- The practice step of the pre-registered design is done (section 2, steps 2-6). **The window-size rule chose R = 8.**
- **The power statement is very low.** At R = 8, the chance that P1 holds on the test games is about 0.3%, and the
  chance that the gate passes is about 0% (0.01%). The design (section 2, step 6) says this must be said before any test
  game. It was said to the author at about 1:10 am ET, with the pictures.
- **The author's decision, at about 1:25 am ET: "yes to both".** (1) The registered test runs at R = 8 as written, on
  variations 14-16. (2) The full-use reader goes forward as a separate design. Its practice games (1:13 to 1:32 am ET)
  showed that it gains nothing (see "Exploratory" below), so (2) will not be tested. Claude tells the author before any
  test game.
- **Amendment 2** (`amendment2_draft.md`) is ready. It is to be appended word for word below Amendment 1 of the design,
  and committed with `VIEW_CELLS = 8` and this folder, before any test game (owed by the main session; see the end).
- No test variation (14 to 19) was played or read. Free: scripted players on the laptop, no model, no API call.
- Practice numbers are only inputs to the registered rules. None of them is a finding.

**Design:** `research_notes/partial_view_plan_2026-12-07.md` (sections 2, 5, 6, 8 and 9; Amendments 1 and 2). It wins
over anything here. **Tools:** the games were played and scored by the registered tools in
`results/2026-12-07-partial-view/tools/`, unchanged. The laptop driver that played them is `tools/pv_drive_as_run.py`.

## What was run

| Arm | View | Team | Games | Why (design) |
|---|---|---|---|---|
| Window choice | R = 4, 6, 8 and 10 | share, share nothing | 8 x 105 = 840 | section 2, step 2 |
| Full-view share | R = 26 | share | 105 | section 2, step 2 (the full-view donors); test 28 |
| Heeding scripts | switch off (prompt v1.2) | heed | 105 | test 28 (section 2, step 6) |
| Scrambled | R = 8 (the chosen size) | scrambled, rule (10, 1) | 105 | section 2, step 6; section 5 |

Each arm played maps 1-35 x practice variations 1-3: turn mode, 30 frames an answer, 180 s at most, prompt 1.2-pv-talk
(scripts only; the heeding arm plays v1.2 with the switch off). In all, 1,155 games. Every game ended as won, eagle or
dead, and none reached the 180 s limit (the longest lasted 170.6 s of game time). Every batch exited without error.
Practice logs keep no turn texts (section 3).

## How the games were run

- **On the laptop, not on Duke.** Section 9 planned the Duke cluster. Its queue was full: a setup job queued at
  11:57 pm ET on 7 Dec had a start estimate of 15 Dec (`results/2026-12-08-duke-setup.md`). So, by the author's yes of
  about 12:20 am ET on 8 Dec, the practice games ran on the laptop, and the test games will run there too.
- **One batch at a time.** A batch is one team at one view and one variation, 35 games. The first was split into a
  5-game timing batch, run by hand, and 30 games. Each batch ran under `nice -n 10`. The driver read `uptime` and
  `memory_pressure` before each batch and paused 20 s after it. The load before a batch was 2.5 to 7.0 (14 cores), and
  free memory was 34% to 52%.
- **Time.** 34 batches, from about 12:42 am to 1:01:24 am ET. The longest took 15.6 s. All 34 took 418 s of wall time,
  0.36 s a game. The batch table is at the end.
- **The driver.** `tools/pv_drive_as_run.py` is the driver exactly as it played these games. It is byte-identical to
  the scratch copy the batches ran from, which was last changed at 12:43:03 am ET, before batch b002 started
  (12:43:07 am). `tools/pv_drive.py` is the same driver, later extended with an exploratory phase (see "Exploratory");
  its registered phases are unchanged.
- **The code.** The SHA-256 of the 33 files that played or scored the games (the engine bundle, the Python package and
  the registered tools) was taken before the first game and after the last. The two lists are equal
  (`outputs/code_manifest_before.txt`, `outputs/code_manifest_after.txt`).
  - The engine bundle `env/dist/server.mjs` (SHA-256 e5e82c08...) is not tracked by git. It was built at 11:02:03 pm ET
    on 7 Dec, and no file in `env/src` or `battle-city/src` has changed since (file times, checked at about 1:40 am ET
    on 8 Dec). A rebuild from the commit on Duke, which would compare the hash, had not run when the Duke note was
    written.
  - The run agent's `git status` before the first game showed no change under `env/` or `python/`. This was not
    checked again here, because this step ran no git command.
  - Since the games, one listed file has changed: `python/battle_city_bench/llm/prompt.py`, at 1:26 am ET, which now
    sets `VIEW_CELLS = 8` (the freeze). The other 32 files still match the lists.
- **The logs stay unpacked in `runs/` on purpose.** The registered test's scrambled team uses the practice share games
  as its donors (section 5), so the test reads them there. They are packed into `outputs/practice_runs.tar.xz` after
  the test. That archive already exists (SHA-256 283415c3f786b01c6b62d10e65c760667747a39f5344880b96cf42380572f879):
  it holds the 1,155 logs, each byte-identical to its copy in `runs/` (checked again at about 1:41 am ET). Unpacked,
  the logs take about 228 MB.

### Two agents ran this step

- **A second agent was started** on the same step during an account switch, while the first was still running. It
  played the same three scrambled batches at R = 8, starting at 12:59:46, 1:00:19 and 1:00:52 am ET. The first agent's
  three scrambled batches started at 1:00:04, 1:00:38 and 1:01:11 am ET.
- **The 20 s pause did not hold across the two agents.** No two batches ran at the same moment, but from 12:59:46 to
  1:01:24 am each batch began only 1 to 6 s after the other agent's batch ended (for example, one ended at 1:00:18 and
  the next began at 1:00:19). The load before these six batches was 4.1 to 4.9.
- **Its games are exact repeats.** The games are deterministic. Its per-game rows equal the first agent's in every field
  except wall time (checked for all 105). The logs on disk are the first agent's, written last.
- **Batch names.** Each driver counted the lines of the one shared batch log once, when its scrambled phase began, and
  numbered on from there. The second agent began first and logged its first batch as b032. So the first agent's
  scrambled batches are b033, b034 and b035 (variations 1, 2 and 3), and the second agent's are b032, b033 and b034
  (also variations 1, 2 and 3). Its three lines
  were moved to `outputs/duplicate_scrambled_batches.jsonl` and its rows to `outputs/duplicate_rows/`. So
  `outputs/batch_log.jsonl` has no b032, and the names b033 and b034 appear in both places for different variations.
- **What the second agent did after 1:01 am.**
  - It ran the scramble check once. Its output is byte-identical to `outputs/scramble.json`.
  - It improved the picture tool (each panel's shading from the window rule at that size, the eagle labelled, wrapped
    text) and drew the final pictures at about 1:06 am. The first agent had written the first version of the tool.
  - At about 1:08 am it computed the gate's thresholds and the power statement again. `outputs/thresholds.json` and
    `outputs/power.json` carry that time. An independent re-run from the saved logs gives the same files byte for byte.
  - It extended `tools/pv_drive.py` with an exploratory phase, wrote the exploratory tools, and played the exploratory
    full-use games from 1:13 to 1:32 am (see "Exploratory").

## The window size (section 2, steps 3-5)

Rule (a) uses the share-nothing games, with both tanks pooled. It counts the turns where a tank is on the field and at
least two enemies are on the field. The tank may see all of them on at most 20% of those turns. Rule (b): share nothing
wins at least 10 of the 105 games, and share wins at most 95. The choice: among eligible sizes, the largest R whose
share minus share-nothing difference in wins is within 2 points of the best.

| R | Window | (a) sees all | (a) | Share wins | Share-nothing wins | (b) | Eligible | Share minus share nothing, points (95% interval; exact p) |
|---|---|---|---|---|---|---|---|---|
| 4 | 10 cells | 122 of 13,410 (0.9%) | holds | 12 | 13 | holds | yes | -1.0 (-9.5 to +8.6; p 1.00) |
| 6 | 14 cells | 490 of 13,856 (3.5%) | holds | 31 | 34 | holds | yes | -2.9 (-15.2 to +9.5; p 0.77) |
| 8 | 18 cells | 1,457 of 13,699 (10.6%) | holds | 47 | 44 | holds | yes | +2.9 (-6.7 to +12.4; p 0.69) |
| 10 | 22 cells | 2,949 of 14,741 (20.005%) | fails | 46 | 57 | holds | no | -10.5 (-21.9 to +0.0; p 0.10) |

- **Output: R = 8.** The best eligible difference is +2.9 points, at R = 8. A size within 2 points of it would need at
  least +0.9 points, and only R = 8 has that. So the tie rule changes nothing.
- **R = 10 misses rule (a) by one turn:** 2,949 turns, when at most 2,948 are allowed (20% of 14,741 is 2,948.2). Had it
  been eligible, the choice would be the same: its difference, -10.5 points, is 13.3 points below the best.
- A second script recounted rule (a) and the wins from the logs and found the same numbers.
- The full-view share team won 60 of the 105 games.

## Test 28 on the practice seeds (section 2, step 6)

The full-view share games equal the heeding scripts with the switch off, action for action, on all 105 practice pairs
(`outputs/identity.json`). **Holds.**

## The scramble checks at R = 8 (section 5)

The registered rule (10 turns later, letters moved one place on) passes all three checks, so the fallback rule (20
turns, two places) was not played. True positions come from replaying the logs.

| Check | Bound | Scrambled team | Share team (for comparison) | Verdict |
|---|---|---|---|---|
| (i) acted-on sightings with any real enemy within 1.0 cell | at most 10% | 111 of 3,502 (3.2%) | 3,200 of 3,200 (100%) | holds |
| (ii) sightings within 1.0 cell of the enemy with that letter | at most 10% | 44 of 19,500 (0.2%) | 21,340 of 21,340 (100%) | holds |
| (iii) answers acting on a sighting, scrambled over share | 0.5 to 2 | 3,502 of 24,624 (14.2%) | 3,200 of 24,048 (13.3%) | ratio 1.07, holds |

- **The unit of check (iii).** The design says "share of turns". The registered tool counts answers, one per tank per
  turn. Counted by team turns instead (a turn counts if either tank acts on a sighting), the rates are 24.6% (3,027 of
  12,312) for the scrambled team and 25.5% (3,066 of 12,024) for the share team, a ratio of 0.96. The verdict is the
  same.
- **Empty donor messages.** When the donor game had ended by turn t + 10, the message was "" (section 5). That happened
  on 2,214 of the 12,312 scrambled turns (18%), in 69 of the 105 games.
- Every scrambled game passed test 23 against its donor (name, SHA-256 and every message).
- Reported beside the checks, as the design asks: PX - PN on practice is -1.9 points (-13.3 to +8.6; p 0.87). The
  scrambled team won 42 of the 105 games.

## The gate's thresholds (section 8)

| Input | Value |
|---|---|
| `SE_S`: bootstrap SE of PS - PN over the 105 practice pairs at R = 8 | 4.79 points |
| `SE_H`: the same for Haiku talk minus silent (S5, 105 pairs; reproduces the published -5.7 points, -14.3 to +2.9) | 4.40 points |
| `k`: Holm's strictest step of a family of four, 80% power | 3.34 |
| `MDE_105` = k x sqrt(max(SE_S, SE_H)^2 + SE_H^2) | **21.7 points** |
| The square-root-of-2 check on the Haiku pairs: SE with one, two and three variations a map | 9.59, 6.06 and 4.40; doubling cuts it by 1.58, more than sqrt(2) |
| `MDE_210` = MDE_105 / sqrt(2) | **15.4 points** |

After the test there is one comparison (`pv_gate.py compare`). The gate passes at 105 games a view only if P1 and P2a
hold, M1-M3 hold, and the P1 estimate is at least 21.7 points. It passes only at 210 games a view if the estimate is
from 15.4 to 21.7 points.

## The power statement (section 2, step 6)

The best of four sizes was picked, so the practice gain overstates the test gain, by up to about one standard error.

| | P1 (PS - PN) | P2a (PS - PX) | P2b ((PX - PN) - 0.5 (PS - PN)) |
|---|---|---|---|
| Practice estimate at R = 8 (points) | +2.9 | +4.8 | -3.3 |
| Standard error over maps (joint bootstrap) | 4.79 | 6.37 | 5.45 |
| Expected test value (share wins lowered by one SE of P1) | **-1.9** | -0.0 | -0.9 |

- **What 105 pairs can detect** with 80% power at this spread: 13.4 points for a single test, 15.5 at Holm's strictest
  step.
- **The chance that the registered test passes,** simulated (normal approximation, 20,000 draws, the three estimates
  drawn together with the practice covariance; Holm over P1, P2a and P2b; M1-M3 assumed to hold):

| Event | Chance |
|---|---|
| P1 holds | 0.3% |
| P1 and P2a hold | 0.1% |
| The gate passes at 105 games a view (P1 at least 21.7) | 0.0% |
| The gate passes only at 210 a view (P1 from 15.4 to 21.7) | 0.01% |

**So the chance is very low, and this was said before any test game, as section 2 requires.** If the test is played as
registered, P1 will very likely fail. The design has already fixed what that means (section 8, "P1 fails"): A3c is
dropped, and the result is read as inconclusive, ruled out or "wins miss it", by the rules written there. This report
does not choose between them; that is read only from the test games. On practice, two of the three checks that the
scripts used the messages would hold (M3 was not computed on practice): all 105 share games at R = 8 acted on a
sighting at least once (M1 needs half of the games), and check (iii) gives the scrambled team's acting rate as 1.07
times the share team's (M2's bounds are 0.5 to 2).

**Other measures, descriptive only** (practice, share minus share nothing, the same 105 pairs):
- **Team kills show no clear gain at any size:** -0.6, -0.8, +0.3 and -1.35 kills a game at R = 4, 6, 8 and 10. At
  R = 10 the interval is -2.1 to -0.6, so the share team killed fewer.
- **Lost bases point both ways.** The share team lost the base more often at R = 4, 6 and 10 (+5.7, +2.9 and +10.5
  points), and less often at R = 8 (-7.6 points: 9 games against 17; interval -15.2 to 0.0).
- Message-first kills, the third measure behind section 8's "wins miss it" reading, were not computed on practice.
- Losing sight costs the share-nothing team many wins: the full-view team won 60 of 105, and share nothing won 13, 34
  and 44 at R = 4, 6 and 8. In wins, the share team's practice gain over share nothing was at most +2.9 points.

## Pictures for the author (section 2, step 7)

In `pictures/`, from one practice moment: map 1, practice variation 1, the share team at R = 8, turn 41. This is the
first turn from turn 20 on with both tanks on the field, at least three enemies on the field, the two tanks seeing
different enemies, and one enemy seen by neither. At that moment P1 sees enemy G, P2 sees G and H, and enemy E, close to
the eagle, is seen by neither tank.

- `windows_by_size.png`: the same moment four times, with each tank's window drawn at R = 4, 6, 8 and 10. Each panel
  says which enemies each tank would see at that size, from the window rule. The game itself was played at R = 8.
- `window_chosen.png`: the same moment at R = 8, larger, each enemy marked by which tank sees it.
- `turn_text_chosen.png` and `turn_text_chosen.txt`: P1's turn text at that moment, as the scripts read it. It comes
  from a replay of the same game with its texts logged. The tool stops unless the replay repeats the practice game's
  actions turn for turn.
- `pictures.json`: the moment and what each tank sees. The tool stops if the window rule drawn in the picture does not
  give the letters the game logged; at R = 8 they agree.
- **Two limits.** The pictures come from a separate drawing tool (`tools/pv_pictures.py`: the engine's replayed state,
  drawn with matplotlib), not from the replay viewer that design step 7 names. And the white dot near the top (row 0.5,
  col 16.9) has no label: it is P2's bullet, flying up, as the turn text's BULLETS line says.
- An independent reader checked each window against the tank positions in the turn text at all four sizes. The letters
  each panel gives are right.

## The author's decision (section 2, step 7)

- **What the author was shown.** At about 1:10 am ET on Tue 8 Dec 2026, Claude sent the author the two pictures
  (`windows_by_size.png` and `window_chosen.png`) and the power statement: P1 about +3 points on practice, a chance of
  about 0.3% that P1 holds, and a chance of about 0% that the gate passes. Claude asked two things: (1) run the
  registered test at R = 8 as written, on variations 14-16; (2) take the full-use reader forward as a separate design.
- **The author's reply, at about 1:25 am ET:** "yes to both".
- **What follows.** (1) The test runs as registered (section 6), at R = 8, on the laptop. (2) is not taken further: the
  practice games below showed that the full-use reader gains nothing, so it will not be tested. Claude tells the author
  before any test game.
- **The order differs from step 7.** Step 7 orders the commit of Amendment 2 first, then the author's yes. Here the author
  saw R and the pictures before the commit. R and every result of step 6 (the window choice, test 28, the scramble
  checks, the thresholds and the power statement) were in the registered tools' saved outputs before the author was shown
  anything (the last at about 1:08 am ET), and none has changed since. The other numbers here are descriptive or
  exploratory and feed no rule. Amendment 2 is committed before any test game.

## Games on the practice variations outside this step (disclosure)

Section 2, step 2, says that no partial-view game had used variations 1-3. Two sets of scratch games did use them:
- **The dry run of 7 Dec, about 11:14 pm ET, before this step:** 12 games, on map 1 at variations 1 and 2 and on map 17
  at variation 3, at R = 6 and in the full view. Its checker printed only validity facts, but its play tool printed each
  set's wins. The three share games at R = 6 among them have the same results as the practice games played later. The
  7 Dec report's line that its dry run never used variations 1-3 is wrong for these 12 games.
- **At 1:07 am ET on 8 Dec, after every practice game:** 15 share-nothing games at R = 6 (maps 1-5 x variations 1-3),
  in scratch and in no batch log. Their results equal the practice games' results.
- The Duke setup job queued at 11:57 pm ET on 7 Dec, when it runs, plays one of these games again (the share team at
  R = 6, map 1, variation 1) to compare the two machines.
- None of these games feeds any rule, and none used variations 14-19.

## Exploratory: the full-use reader (outside the design; it will not be tested)

**Why it was tried.** The registered reader uses a teammate's sightings only to drive toward them when nothing else
applies. On practice, its sharing gain in wins was at most +2.9 points at every size, while losing sight cost the
share-nothing team 15.2 to 44.8 points of wins against the full-view team at R = 8 to 4. At about 1:12 am ET the
coordinating session asked for a reader that uses the messages more. The full-use reader also aims and fires at a
reported enemy that is straight ahead of one of its four facings, with a clear line, when its gun is ready. When the gun
is not ready and such an enemy faces it, it drives 2 cells sideways. These two steps act only where the registered
reader would go to a firing spot (step 4), a power-up or the turret answer, so they can take the firing spot's place.
The senders, the scramble rule and the registered reader's other steps are unchanged; the scrambled team's donors are
the full-use share games.

**What was played.** Practice games only: maps 1-35 x practice variations 1-3, at R = 4, 6 and 8, with the share,
share-nothing and scrambled teams. That is 945 games in 27 batches of 35, on the laptop, from 1:13 to 1:32 am ET. The
driver was stopped at about 1:15 am after three batches and resumed at 1:19:27 am; nothing was lost. The registered
rules were then applied with the registered tools' own functions.

| R | Wins of 105: share / share nothing / scrambled | P1 (share minus share nothing, points) |
|---|---|---|
| 4 | 11 / 13 / 18 | -1.9 |
| 6 | 32 / 34 / 38 | -1.9 |
| 8 | 44 / 44 / 39 | 0.0 |

- **It gains nothing.** The size rule would pick R = 8, where P1 is 0.0 points. The chance that P1 holds on test games
  is 0.035% (7 of 20,000 simulated draws), and the chance that the gate passes is 0%.
- **Its new steps acted rarely.** In the 105 share games at R = 8, the tanks fired at a reported enemy in 90 answers and
  sidestepped in 96, against 3,038 answers that drove toward a sighting.
- **The one other outcome its report computes, team kills, shows no clear gain either:** +0.2 kills a game at R = 8
  (-0.5 to +1.0).
- With an empty channel the reader never acts on a message, so the share-nothing games equal the registered ones,
  action for action, at R = 4, 6 and 8 (checked). This includes the games played after `prompt.py` changed at 1:26 am.
- **It will not be tested.** Its practice chance that P1 holds is about 0%, so no plan is written for it and none of its
  games is played on fresh variations.
- **Four more reader variants** are written in `tools/pv_variants.py`: trusting (the registered secondary reader),
  guard (acts only on sightings in the lower half of the map), avoid (sidesteps a reported enemy that faces it) and no
  exploring. According to the exploratory record, they were smoke-tested on 6 games in scratch only; those logs were
  not kept. None of them was played in this folder.

**Where it is.** `exploratory/` holds everything: `MANIFEST.md`, the 945 logs in `fulluse_runs.tar.xz` (renamed from
`pv-` to `pvfu-` so they can never be mixed with the registered logs; SHA-256 of each in `fulluse_runs.sha256`), the
rows, the batch log `fulluse_batch_log.jsonl`, the driver's output, the report `fulluse_report.json`, and copies of the
three tools. None of it is an input to any registered rule.

## Files

- `outputs/choose.json` (the window rule), `identity.json` (test 28), `scramble.json` (checks (i)-(iii), rule (10, 1)),
  `thresholds.json` (the gate), `power.json` (the power statement): the registered tools' own outputs.
- `outputs/batch_log.jsonl` (the first agent's 34 batches); `outputs/duplicate_scrambled_batches.jsonl` and
  `outputs/duplicate_rows/` (the second agent's identical scrambled batches); `outputs/code_manifest_before.txt` and
  `code_manifest_after.txt`.
- `runs/`: the 1,155 practice logs, kept unpacked for the test's donors. `outputs/practice_runs.tar.xz` (5.3 MB): the same
  logs, packed.
- `rows/`: one JSON row a game, a file a batch.
- `pictures/`: the two window pictures, the turn text (as text and as a picture) and `pictures.json`.
- `tools/pv_drive_as_run.py` (the driver as it played these games), `tools/pv_drive.py` (the same driver with the
  exploratory phase), `tools/pv_pictures.py` (the pictures). The exploratory tools `tools/pv_fulluse.py`,
  `tools/pv_fulluse_report.py`, `tools/pv_variants.py` and `tools/pv_drive_variants.py` are not used by anything above.
- `exploratory/`: the full-use reader's record (above).

**How to reproduce** (from the repo root; no game is played). With `T=results/2026-12-07-partial-view/tools` and
`P=results/2026-12-08-partial-view-practice`, run `python3 -I -B $T/pv_window.py choose --runs $P/runs`, then the same
with `identity` and with `scramble --view 8`, then `python3 -I -B $T/pv_gate.py thresholds --runs $P/runs --view 8
--json th.json` and `python3 -I -B $T/pv_window.py power --runs $P/runs --view 8 --thresholds th.json`. Each takes
`--json FILE` to write its output.

## Why a smaller view loses, and whether a teammate could have warned in time (exploratory, 8 Dec, about 1:41-1:47 am ET)

`exploratory/diagnosis.md` and `diagnosis.json`; scripts in `exploratory/tools/diagnosis/`, per-game events in
`exploratory/diagnosis_events.tar.xz`. It replayed 525 registered practice games (share nothing at R = 4, 6 and 8, the
full-view share team, share at R = 8) with read-only hooks that record who fired each fatal bullet. Every replay
matched every logged checkpoint. Descriptive counts on practice games only; no test.
- **A smaller view loses because the tanks run out of lives,** not because the eagle falls: games ending with both
  tanks out of lives go from 33 of 105 in the full view to 44, 57 and 77 at R = 8, 6 and 4.
- **Most deaths from an unseen enemy come from one that neither tank saw in time:** 50 of 62 such deaths at R = 8
  (81%), 114 of 148 at R = 6, 262 of 286 at R = 4 (killer outside the dying tank's window for its last 4 turns, and
  outside the teammate's window early enough for a message to arrive).
- **So a sighting message has little to work with.** At R = 8, even if every warning that could arrive in time saved
  its game, it would recover at most 7 of the 16 games the smaller view costs (6.7 points; 15 games, 14.3 points, under
  a generous count). 105 pairs detect about 13.4 points, and the gate needs 21.7.
- The share team's 9 warnings that did arrive in time saved none of those tanks.
- **What this means for the design:** in this game, a scripted reader of sightings cannot show a detectable gain at the
  usual number of games, whatever it does with them. No further reader design is tried.

## Not done here (owed by the main session)

- Pack `runs/` after the registered test (its scrambled team uses these games as donors); the archive
  `outputs/practice_runs.tar.xz` already holds them byte for byte.
- The prompt wording (design section 11) is still a draft. No model plays the partial view until the author approves it.

## Batch log (times as the laptop clock showed them, US Eastern)

The first agent's 34 batches (`outputs/batch_log.jsonl`):

| Batch | Team | View | Variation | Maps | Games | Start (ET) | Seconds | Load before | Memory free before | Exit |
|---|---|---|---|---|---|---|---|---|---|---|
| b001 | share | R = 4 | 1 | 1-5 | 5 | about 12:42 am | 1.9 | 2.47 | 41% | 0 |
| b002 | share | R = 4 | 1 | 6-35 | 30 | 12:43:07 am | 10.4 | 3.22 | 41% | 0 |
| b003 | share | R = 4 | 2 | 1-35 | 35 | 12:43:37 am | 11.9 | 3.97 | 41% | 0 |
| b004 | share | R = 4 | 3 | 1-35 | 35 | 12:44:09 am | 11.3 | 4.24 | 42% | 0 |
| b005 | share nothing | R = 4 | 1 | 1-35 | 35 | 12:44:41 am | 11.3 | 3.55 | 49% | 0 |
| b006 | share nothing | R = 4 | 2 | 1-35 | 35 | 12:45:12 am | 11.6 | 3.01 | 48% | 0 |
| b007 | share nothing | R = 4 | 3 | 1-35 | 35 | 12:45:43 am | 11.0 | 6.85 | 49% | 0 |
| b008 | share | R = 6 | 1 | 1-35 | 35 | 12:46:14 am | 11.8 | 4.88 | 48% | 0 |
| b009 | share | R = 6 | 2 | 1-35 | 35 | 12:46:46 am | 12.5 | 4.33 | 49% | 0 |
| b010 | share | R = 6 | 3 | 1-35 | 35 | 12:47:19 am | 11.4 | 3.38 | 52% | 0 |
| b011 | share nothing | R = 6 | 1 | 1-35 | 35 | 12:47:50 am | 11.7 | 2.83 | 48% | 0 |
| b012 | share nothing | R = 6 | 2 | 1-35 | 35 | 12:48:22 am | 11.9 | 2.81 | 47% | 0 |
| b013 | share nothing | R = 6 | 3 | 1-35 | 35 | 12:48:54 am | 11.7 | 2.99 | 38% | 0 |
| b014 | share | R = 8 | 1 | 1-35 | 35 | 12:49:26 am | 12.7 | 3.48 | 40% | 0 |
| b015 | share | R = 8 | 2 | 1-35 | 35 | 12:49:58 am | 11.6 | 6.67 | 37% | 0 |
| b016 | share | R = 8 | 3 | 1-35 | 35 | 12:50:30 am | 12.5 | 5.64 | 39% | 0 |
| b017 | share nothing | R = 8 | 1 | 1-35 | 35 | 12:51:03 am | 11.8 | 4.94 | 38% | 0 |
| b018 | share nothing | R = 8 | 2 | 1-35 | 35 | 12:51:34 am | 12.7 | 4.53 | 37% | 0 |
| b019 | share nothing | R = 8 | 3 | 1-35 | 35 | 12:52:07 am | 12.6 | 4.51 | 37% | 0 |
| b020 | share | R = 10 | 1 | 1-35 | 35 | 12:52:40 am | 14.0 | 3.92 | 37% | 0 |
| b021 | share | R = 10 | 2 | 1-35 | 35 | 12:53:14 am | 15.6 | 7.01 | 34% | 0 |
| b022 | share | R = 10 | 3 | 1-35 | 35 | 12:53:49 am | 13.0 | 6.03 | 46% | 0 |
| b023 | share nothing | R = 10 | 1 | 1-35 | 35 | 12:54:22 am | 13.4 | 4.85 | 47% | 0 |
| b024 | share nothing | R = 10 | 2 | 1-35 | 35 | 12:54:56 am | 12.8 | 4.07 | 45% | 0 |
| b025 | share nothing | R = 10 | 3 | 1-35 | 35 | 12:55:29 am | 12.7 | 3.42 | 46% | 0 |
| b026 | share | full (R = 26) | 1 | 1-35 | 35 | 12:56:01 am | 14.8 | 4.18 | 43% | 0 |
| b027 | share | full (R = 26) | 2 | 1-35 | 35 | 12:56:36 am | 14.3 | 3.99 | 44% | 0 |
| b028 | share | full (R = 26) | 3 | 1-35 | 35 | 12:57:11 am | 14.3 | 3.99 | 41% | 0 |
| b029 | heed | switch off | 1 | 1-35 | 35 | 12:57:45 am | 13.1 | 3.37 | 45% | 0 |
| b030 | heed | switch off | 2 | 1-35 | 35 | 12:58:18 am | 13.0 | 3.54 | 43% | 0 |
| b031 | heed | switch off | 3 | 1-35 | 35 | 12:58:51 am | 12.8 | 4.47 | 39% | 0 |
| b033 | scrambled | R = 8 | 1 | 1-35 | 35 | 1:00:04 am | 14.0 | 4.9 | 40% | 0 |
| b034 | scrambled | R = 8 | 2 | 1-35 | 35 | 1:00:38 am | 13.2 | 4.27 | 42% | 0 |
| b035 | scrambled | R = 8 | 3 | 1-35 | 35 | 1:01:11 am | 12.9 | 4.12 | 43% | 0 |

The second agent's three batches (`outputs/duplicate_scrambled_batches.jsonl`; set aside, identical games):

| Batch | Team | View | Variation | Maps | Games | Start (ET) | Seconds | Load before | Memory free before | Exit |
|---|---|---|---|---|---|---|---|---|---|---|
| b032 | scrambled | R = 8 | 1 | 1-35 | 35 | 12:59:46 am | 12.7 | 4.9 | 41% | 0 |
| b033 | scrambled | R = 8 | 2 | 1-35 | 35 | 1:00:19 am | 13.9 | 4.62 | 43% | 0 |
| b034 | scrambled | R = 8 | 3 | 1-35 | 35 | 1:00:52 am | 12.4 | 4.8 | 39% | 0 |
