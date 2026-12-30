# A2: every game since the 8 Nov evening pass, replayed on a second machine (pre-registration)

Written Tue 8 Dec 2026, about 1:15 am ET, and revised before its commit after an independent check (section 12), before
any replay for A2. This file is the plan. It is committed before the first replay and is not edited after any A2 output
is read; changes go into a dated amendment at the end.

**What it serves.** Section M of `docs/paper_plan.md` (exact replay is the method that holds the paper together) and the
reject-hunter's argument 10 (release and replay). The plan's A2 row: "A list of every game logged after the 8 Nov evening
pass. A whole-state hash per game from two machines ... One game of each kind broken on purpose. Every re-ask prompt
re-rendered word for word ... Each game replayed with the code that played it." Success, as the plan wrote it first:
"0 differences, 0 errors, every broken game caught." If it fails: "Any difference stops new games until its cause is
found; the replay claim names only the games that match."

**Cost.** No model is called and no key is used. The replays run on rented AWS machines, under the author's yes of Tue 8 Dec
about 12:20 am ET (one machine at a time, up to $15 of AWS credit with a spend stop, a 10-minute test first; the test ran
at 1:23-1:29 am ET and cost about $0.07). This plan's share is at most about $3.10 (section 9). The laptop part is small
and free.

## 1. Why this check

The paper says every game replays exactly. Three earlier passes support that for 20,810 games: 4,664 on 5 Nov
(`results/2026-11-05-replay-full`), 9,237 search-player games on 6 Nov (`results/2026-11-06-search-players/replay`) and
6,909 on 8 Nov (`results/2026-11-08-replay-newer`). Each pass computed a whole-state hash (defined in section 2) on two
cluster machines and found 0 differences. The 8 Nov pass was set up at about 5:30 pm ET that day. Every game logged
after that was checked by its own job: replayed against the few values the log records (frame, tank positions,
score), usually on the machine that played it. That shows the game replays. It does not show that a second machine,
with a different processor, gives the same whole game.

While listing the logs for this plan, two older sets also turned out never to have been in any pass: the side-bias test's
1,470 scripted games of 4 Nov (`results/2026-11-04-duel-35-maps`, kept only on Duke) and the 35 first single games of
1 Nov (`results/2026-11-09-appendix-topics`). Both sit behind a result, so they join the list.

## 2. Words used here

- **Game log:** a `.jsonl` file whose first line is a `config` record. One log is one game.
- **Whole-state hash:** every observation the engine reports, after the reset and after every step, written as sorted
  compact JSON and fed into one SHA-256 per game. It is the 5 Nov tool's hash, unchanged
  (`results/2026-11-08-replay-newer/tools/full_state.py`).
- **Checkpoint:** a value the playing machine wrote into the log. In turn mode it is the `after` field of a turn record
  (frame, tank positions, score; for partial-view logs also what each tank saw). In real time it is the `at` field of a
  turn record. An arena game's turns are its `step` records.
- **Checkpoint check:** `replay.verify_log`. It replays the logged actions and compares each checkpoint with the replay's
  state. The checkpoints are the first machine's record, so this check compares the second machine with the first.
- **First machine:** the machine that played the game (the Duke cluster, the laptop, or a rented AWS machine of 17 or
  18 Nov). **Second machine:** a rented AWS machine of this plan (section 5.1).
- **The code that played it:** the Python package and the built game server the game's own job used (section 4).
- **Tier A:** games behind a result. **Tier R:** games kept as records but not counted (set aside, lost mid-game, checks).
  **Tier P:** practice games played by stand-ins (free fake players) before a paid batch.
- **Cut:** 8 Nov 2026, 5:30 pm ET (22:30 UTC), when the 8 Nov pass was set up. **End:** 1 Dec 2026, 00:00 ET
  (05:00 UTC). Later games go to the addendum (section 11).
- **Cannot replay:** the replay stops with an error, passes its time limit (section 5.2), or shows any checkpoint
  difference.

## 3. The list of games

### 3.1 The rule

The list is what the scripts in `tools/` build (section 3.3). In words:

**Git.** Every game log in a file under `results/` at commit b992566ac56d (loose `.jsonl` files, and members of `.tar.xz`,
`.tar.gz`, `.tgz` and `.tar` archives). The files are read from that commit with `git archive`, never from the working
copy. A log leaves the list when an earlier pass hashed it:
- the 8 Nov pass lists the same log bytes (SHA-256);
- the 5 Nov or 8 Nov pass lists the same archive and file name (for a loose log, the 8 Nov pass may list its folder);
- the log is in a `results/2026-11-06-search-players/logs/` file added before 7 Nov that the 8 Nov pass does not list
  (the 6 Nov search-player sets);
- or its bytes equal a log that left the list for one of these reasons.

Every git log that stays must fall under one prefix of table G. The prefix gives its family and tier. A log under no
prefix stops the build, so nothing joins the list without a row here.

**Table G: git prefixes (under `results/`).**

| Prefix | Family | Tier |
|---|---|---|
| `2026-11-08-limited-bullets/logs-paid-once/` | T1 bullets, models (8 Nov evening) | A |
| `2026-11-08-q1q2/` | S1 hints off and T1 bullets, models | A |
| `2026-11-08-new-rules-2/logs/still-results` | T1 standing-still rule, models | A |
| `2026-11-08-new-rules-2/logs/still2-results` | T1 standing-still rule, count only, models | A |
| `2026-11-08-new-rules-2/logs-per-game` | T1 new rules, scripts | A |
| `2026-11-08-final-runs/` | S1 hints off and T1 bullets, models (final list) | A |
| `2026-11-09-full-package/` | S3 duels, free-for-all, one against two, Opus bullets (models) | A |
| `2026-11-09-appendix-topics/` | first single games before the freeze (1 Nov, models) | A |
| `2026-11-14-group-additions/` | S4 careful-script team | A |
| `2026-11-14-talk-test/` | S5 talk test, Haiku pairs | A |
| `2026-11-14-team-fixes/` | S4 heeding and split script teams | A |
| `2026-11-15-haiku-team-power/outputs/haiku78` | S4 Haiku pairs, variations 7-8 | A |
| `2026-11-15-haiku-team-power/outputs/heed78` | S4 heeding scripts, variations 7-8 | A |
| `2026-11-15-positive-control/outputs/runs.tar` | S4 search teams, weaker search | A |
| `2026-11-15-positive-control/outputs/runs_check` | S4 search teams, 2-map check | R |
| `2026-11-15-team-control/` | S4 guard and focus-fire script teams | A |
| `2026-11-16-strong-control/outputs/calibration` | S4 search calibration (variation 1) | A |
| `2026-11-16-strong-control/outputs/runs.tar` | S4 search teams, stronger search | A |
| `2026-11-17-holdfire-control/outputs/holdfire_runs` | S4 hold-fire search teams | A |
| `2026-11-17-holdfire-control/outputs/holdfire_plans_games` | S4 hold-fire sample games | R |
| `2026-11-17-holdfire-control/outputs/batch1_first_run` | S4 hold-fire first run (set aside) | R |
| `2026-11-17-joint-control/` | S4 one Haiku for both tanks | A |
| `2026-11-17-luna-teams-talk/outputs/luna_k` | S5 Luna talk | A |
| `2026-11-17-luna-teams-talk/outputs/luna_t` | S4 Luna pairs | A |
| `2026-11-17-luna-teams-talk/outputs/luna_lost` | Luna games lost to the key (partial) | R |
| `2026-11-17-talk-replication/outputs/rep_runs` | S5 talk replication, Haiku pairs | A |
| `2026-11-17-talk-replication/outputs/rep_dry` | talk replication dry run (stand-ins) | P |
| `2026-11-18-coordination-control/outputs/counted/cc_runs` | P-variant coordination reward, search teams | A |
| `2026-11-18-coordination-control/outputs/counted/cc_script` | P-variant coordination reward, script teams | A |
| `2026-11-18-coordination-control/outputs/screen/cc_screen_runs` | P-variant screen games | A |
| `2026-11-18-coordination-control/outputs/screen/cc_screen_tests` | P-variant screen test batches | R |

**Duke.** The Duke archive is `bcb-duke-final.tar.gz` (2,158,522,553 bytes, MD5 08a87d98a238f4404b108fd7cfe89c81): the
57,022 files kept from the cluster on 21 Nov. Its primary copy is on Google Drive; a lasting second copy is in the S3
bucket under `duke-cluster/final-2026-11-21/`. The list uses its two records, pinned by SHA-256:
- the keep list, `keep-list.txt.gz`: 5d3892be64ed99be82a6a4c9ce4f4acf584c166f9c2d075cf6a78a2527afcb87;
- the full file manifest, `manifest-all.tsv.gz`: c1a0821343d69afd1d22e4d3e0f2278fab09d4a228a9259eeec27af1d8438849.

Their MD5s equal the archive's own `MD5SUMS.txt`. The 2.16 GB archive itself was not opened for this plan.

A Duke log is a kept file named `..._stage<N>_seed<N>.jsonl`. It joins the list when either:
- it was modified at or after the cut, and no git log has its size and its file name, with or without a
  `<map>_<variation>_` prefix (one review folder added it); or
- it is a side-bias log of 4 Nov: modified before the cut, under `repo/runs/`, with `_sb-engine-` or `_sb-mirrored-` in
  its name, and no git log has its name.

Every Duke log that joins must fall under one prefix of table D, or the build stops. The 4,251 Duke rows of the list
give each log's path and size, and the fingerprint (section 3.3) covers both.

**Table D: Duke prefixes (paths inside the archive).**

| Prefix | Family | Tier | Results folder |
|---|---|---|---|
| `repo/runs/` | S3 side-bias test, scripts (4 Nov; never hashed) | A | 2026-11-04-duel-35-maps |
| `model-vs-script-2026-11-14/hunt_runs/` | S1 stronger scripts (hunt ladder) | A | 2026-11-14-stronger-script |
| `moments-2026-11-11/aware_runs/` | T1 bullet-aware scripts | A | 2026-11-12-bullets-why |
| `moments-2026-11-11/scripts35_runs/` | T1 scripts on 23 more maps | A | 2026-11-12-bullets-why |
| `final/` | final list practice (stand-ins) | P | 2026-11-08-final-runs |
| `q12/` | two questions practice (stand-ins) | P | 2026-11-08-q1q2 |
| `still/` | standing-still practice (stand-ins) | P | 2026-11-08-new-rules-2 |
| `still2/` | standing-still count practice (stand-ins) | P | 2026-11-08-new-rules-2 |
| `joint-2026-11-17/` | one-Haiku practice (stand-ins) | P | 2026-11-17-joint-control |
| `luna-2026-11-17/` | Luna practice (stand-ins) | P | 2026-11-17-luna-teams-talk |
| `talk-2026-11-14/` | talk practice (stand-ins) | P | 2026-11-14-talk-test |

Of the 9,182 game-named Duke logs modified after the cut, 6,401 are copies of git logs by name and size; their bytes
are checked on the machine (section 5.6). The 1,735 Duke archives modified after the cut each have the same name and
size as a git file. Two Duke archives have no git twin: `full/full-samples-half1.tar.xz` (the full package's sample and
first-half logs, which `full-results.tar.xz` holds in full) and `full/full-records.tar.xz` (records, not logs). Their
members are checked on the machine too.

**Laptop.** Every `runs/*.jsonl` file whose first line is a config record, modified at or after the cut and before the
end, whose bytes equal no git log and whose name and size match no Duke log. Files modified at or after the end are not
read. Exactly 4 files qualify, all from 10 Nov:

| File | SHA-256 | What |
|---|---|---|
| `20261110T191341Z_anthropic-claude-haiku-5-5_turn_stage17_seed0.jsonl` | 1dabb484...9383fe | launcher start, stopped at a credit error before any turn |
| `20261110T191352Z_anthropic-claude-haiku-5-5_turn_stage17_seed0.jsonl` | 7e80cac1...7bb16e | the same |
| `20261110T191439Z_human-..._realtime_stage1_seed6.jsonl` | b1204422...1db85e | a game another person played |
| `20261110T191605Z_human-..._realtime_stage30_seed6.jsonl` | 128b9d41...a198c | a game another person played |

The two file names of the other person's games hold their name. It is left out here and in the committed list
(`human-withheld`); the SHA-256 names each file exactly (full values in `game_list.tsv`).

**Logs with identical bytes** (git and laptop) count once. Later copies are listed on the first one's row.

### 3.2 Counts

10,015 distinct logs: 8,654 in tier A, 184 in tier R, 1,177 in tier P. 5,760 come from git, 4,251 from the Duke archive
and 4 from the laptop. "Logs" counts distinct bytes; where a family holds byte copies, the note says so.

**Tier A (behind a result): 8,654.**

| Results folder | What | Where | Logs | Variations |
|---|---|---|---|---|
| 2026-11-04-duel-35-maps | Side-bias test: script duels (4 Nov; never hashed before) | Duke | 1,470 | 1-10 |
| 2026-11-09-appendix-topics | First single games before the interface froze (1 Nov; never hashed before) | git | 35 | 0-7 |
| 2026-11-08-limited-bullets | Models, 30 bullets, one an answer (8 Nov, 5:56-6:06 pm ET; each also sits in the q1q2 archive) | git | 48 | 6 |
| 2026-11-08-q1q2 | Models without hints | git | 278 | 6-8 |
| 2026-11-08-new-rules-2 | Models, standing still costs a life | git | 84 | 6 |
| 2026-11-08-new-rules-2 | Models, standing still, count only | git | 84 | 6 |
| 2026-11-08-new-rules-2 | Scripts under the new rules (laptop, 6:26-6:34 pm ET) | git | 1,162 | 1-3, 6 |
| 2026-11-08-final-runs | Models without hints and with 30 bullets (the final list) | git | 276 | 6-8 |
| 2026-11-09-full-package | Models: 770 duels, 23 free-for-all, 18 one against two, 23 Opus bullet games | git | 834 | 6 |
| 2026-11-12-bullets-why | Bullet-aware scripts | Duke | 420 | 1-3, 6 |
| 2026-11-12-bullets-why | Scripts on the 23 other maps, with and without bullets | Duke | 138 | 6 |
| 2026-11-14-stronger-script | The hunt ladder of stronger scripts | Duke | 1,050 | 1-3, 6-8 |
| 2026-11-14-group-additions | Careful-script team | git | 35 | 6 |
| 2026-11-14-talk-test | Haiku pairs, silent and talking | git | 70 | 6 |
| 2026-11-14-team-fixes | Heeding and split script teams | git | 70 | 6 |
| 2026-11-15-haiku-team-power | Haiku pairs | git | 70 | 7-8 |
| 2026-11-15-haiku-team-power | Heeding scripts | git | 70 | 7-8 |
| 2026-11-15-positive-control | Search teams, weaker search (joint and separate) | git | 210 | 6-8 |
| 2026-11-15-team-control | Guard and focus-fire script teams | git | 70 | 6 |
| 2026-11-16-strong-control | Search teams, stronger search (joint and separate) | git | 210 | 6-8 |
| 2026-11-16-strong-control | Calibration games (105 games; 4 are byte copies of others) | git | 101 | 1 |
| 2026-11-17-holdfire-control | Hold-fire search teams | git | 315 | 6-8 |
| 2026-11-17-joint-control | One Haiku driving both tanks | git | 105 | 6-8 |
| 2026-11-17-luna-teams-talk | Luna pairs | git | 105 | 6-8 |
| 2026-11-17-luna-teams-talk | Luna pairs, talking | git | 35 | 6 |
| 2026-11-17-talk-replication | Haiku pairs, talking | git | 70 | 7-8 |
| 2026-11-18-coordination-control | Search teams under the coordination rules | git | 315 | 6-8 |
| 2026-11-18-coordination-control | Script teams under the coordination rules | git | 700 | 6-8 |
| 2026-11-18-coordination-control | Screen games | git | 224 | 9 |

**Tier R (records, not counted): 184.** The weaker-search 2-map check (4); the hold-fire first run, set aside (105
games, 14 byte copies of counted games, so 91); the hold-fire sample games (2); Luna games lost to the key (24, of
which 20 stop mid-game); the coordination screen's test batches (121 logs, 62 byte copies of screen games, so 59; 2
stop mid-game); and on the laptop only, the 4 files of section 3.1.

**Tier P (practice with stand-ins): 1,177.** The talk replication's dry run (4, git); on Duke: the two questions
(620), the final list (284), standing still (91), standing still count only (168), one Haiku (2), Luna (4), talk (4).

**Model games:** 2,118 of the git logs (2,094 tier A, 24 tier R) were played by models. They matter for section 5.3.

### 3.3 The exact list

The list is built by seven scripts in `tools/`, run in order by `tools/run_chain.sh` at low priority (`nice -n 10`),
one process at a time. They only read: the repo through `git archive`, `git show` and `git log` of the pinned commit,
the two Duke records, and the laptop's `runs/`. They write only in a scratch folder.
1. `scan.py`: every git log at the commit, with its config, SHA-256 and checkpoint counts;
2. `added.py`: when each file under `results/` was first added (for the 6 Nov sets);
3. `cover.py`: what the earlier passes hashed (their records are read from the commit too);
4. `duke_scan.py`: the Duke records, after checking their pinned SHA-256;
5. `duke_only.py`: the Duke logs that join;
6. `laptop_scan.py`: `runs/`, with the cut and the end;
7. `build_list.py`: tables G and D, the list, its fingerprint and the checkpoint table.

The list has one row per log: where, source, member, SHA-256 (or byte size for Duke logs, whose bytes are read only on
the machine), tier, results folder, family, kind, map, variation, whether the game ended, and its byte copies.

**Fingerprint:** the SHA-256 of the sorted lines `where<TAB>source<TAB>member<TAB>sha256-or-bytes`, joined by newlines
with a final newline.
- With the file names as they are on disk: `4f37244daba2449f8e8168f02215006ad9fd4590d8551ca1486e98a6002e829b`
  (10,015 lines). The list file built that way has SHA-256 4964df326aa8bf0501ff1c145a28cfe1a2b5bd740fd43862bfd91dee8b00c42c.
- The committed `game_list.tsv` withholds the other person's name in two laptop file names. Its fingerprint is
  `40481466f16ff71406319a83c60d629688dce39c16ef8a2e4b1ce6bde5df8cf3`, and the file's SHA-256 is
  b89ebbb87e37e8c057f688d186b6e0b902753ba6190c7f5c17e19a640d030cf4.

**Re-run from scratch on 8 Dec, 1:54-1:55 am ET,** after the independent check: the whole chain, from `scan.py`, reading
commit b992566 through `git archive`. It gave the same fingerprint as the first build, `4f37244d...`, and a byte-identical
list file. Before run 1 (section 8) the chain runs once more on the laptop and must give both fingerprints again; if
either differs, no machine starts until the cause is found.

### 3.4 Not in the list, and why

- **Games already hashed on two machines:** the 20,810 of the three earlier passes.
- **Older logs found while listing that sit behind no result:** 163 Duke logs of 2-3 Nov (105 games of Grok, a model
  the paper does not use; 52 Luna and Sol game starts that were restarted; 6 duel samples), and stand-in practice runs
  from before the cut (on Duke and in scratch folders), as the 8 Nov pass left them out. The Duke rule leaves them out
  because they were modified before the cut and are not side-bias logs. Practice runs from after the cut are in the
  list (tier P) because their logs sit beside the games they rehearsed and replay as cheaply.
- **Copies:** byte copies inside the list count once. Duke copies of git logs are checked by bytes, not replayed twice.
- **Results with no game log of their own:** the 14 Nov branch games (`results/2026-11-14-model-vs-script`, part B:
  short continuations from saved games, kept as data rows with no logs) and the 10 Nov moments
  (`results/2026-11-10-moments`: turn tables read from saved games). A list of game logs cannot hold them. So the
  claim (section 6) speaks of every game *log* behind our results and names these two as outside it.
- **December games:** the partial-view dry runs (scratch folders), the partial-view practice games played on the laptop
  since 12:42 am ET today, and every later game (A3a's test games, A3b, A3c, A9). The pinned commit holds no December
  log, the Duke archive ends on 21 Nov, and the laptop scan reads nothing modified after the end. They go into an
  addendum with the same method (section 11).
- **BattleAgentBench games** (A9): they run in that benchmark's own code, not our engine.

**Variations seen in the list and everywhere else** (this also serves A3a and A3b). Recorded games use variations 0-13
and 20-25: in git logs, in the Duke manifest (every file that existed there on 21 Nov, kept or not), in the laptop's
`runs/`, in per-game data rows and in scratch dry runs. One 12 Nov stand-in run used 91 (scratch only). The partial-view
practice uses 1-3. Variations 14-19 appear in no recorded game. A3a's test uses 14-16; A3b takes 17-19.

## 4. The code that played each game

Each family is replayed with the code its own job used. `code_map.tsv` (written by `tools/code_map.py`, committed with
this plan) fixes it for every family, every 1 Nov game and every laptop file, and names the evidence for each row: a
job script, a job log line, a README sentence, the Duke archive's checkouts list or the commit history. No row was
chosen by a replay result.

Three kinds of code source:
- **A Duke folder,** taken from the Duke archive as it is: its Python package and its built game server, with its links
  followed as they were on Duke (for example, `model-vs-script-2026-11-14/env` points to `moments-2026-11-11/env`).
- **A git commit with the Duke server:** code22 and code35 were plain git checkouts, so the archive left out their
  tracked files (they equal the commit) and kept only the server built on Duke. The Python package comes from the commit.
- **A git commit:** Python package and engine from the commit, the server built from it on the machine.

For each git commit the map records the git tree ids of `python/`, `env/` and `battle-city/`, which pin their content.

| Games | First machine | Code for passes 1 and 2 |
|---|---|---|
| Side-bias test (4 Nov) | Duke | code22: commit 3a2eb34c15f9, its server from the archive |
| First single games (1 Nov) | laptop | per game, the newest first-parent master commit before its start (the UTC time in its file name): 11 commits in all, listed per game. code24 (b52a08c4cdf0), which replayed the other 1 Nov games in the 5 Nov pass, is run beside it for every one of these games (role "also") |
| Two questions (q1q2), the 48 bullet games of 5:56-6:06 pm, their practice | Duke | code35: commit ce656c3253cc, its server from the archive |
| Standing still, and its practice | Duke | the code36 folder (the job script: 01fb61e merged as a05279c) |
| Standing still, count only, and its practice | Duke | the code37 folder (the job script: 1902d15) |
| Scripts under the new rules | laptop | dd00558c8538, the master commit of 6:26 pm ET 8 Nov, which added the two rules and the test tools |
| Final list, and its practice | Duke | the code38 folder (README: 6239dca; the job script's header says a7f85e0, whose `python/`, `env/` and `battle-city/` are the same) |
| Full package | Duke | the code42 folder (job logs: 2e93407) |
| Bullets-why scripts | Duke | the `moments-2026-11-11` folder |
| Hunt ladder, script teams (team fixes, group additions, team control, heeding scripts 7-8) | Duke | the `model-vs-script-2026-11-14` folder |
| Talk test, Haiku pairs 7-8, talk replication, their practice | Duke, some batches on the laptop | the `talk-2026-11-14` folder (the laptop batches used the same harness code and server, by their READMEs) |
| Search teams (weaker, stronger, calibration, 2-map check) | Duke | the `positive-control-2026-11-15` folder |
| Hold-fire search teams, sample games, first run | rented AWS c7a.16xlarge, 17 Nov | commit f2e7f7558eed, the newest before the launch at 8:55 pm ET ("the code copied from the commit"); `python/`, `env/` and `battle-city/` are the same at every commit from 95d4f00 to f211286 |
| One Haiku for both tanks, and its practice | Duke (batch A), laptop (B, C) | the `joint-2026-11-17` folder; the laptop copy was equal to it in every game and harness file (its README) |
| Luna pairs, Luna talk, lost games, practice | Duke (samples), laptop (batches) | the `luna-2026-11-17` folder; the laptop copy was equal to it file for file (its README) |
| Coordination control (screen and counted run) | rented AWS c7a.16xlarge, 18 Nov | commit 43f12a46096b, the newest before the counted run's launch at 4:21 pm ET; `python/`, `battle-city/` and `env/` apart from `env/test/` are the same at every commit from 802582b (3:17 am) to 0037a99 (5:13 pm), which covers both runs |
| The 4 laptop files of 10 Nov | laptop | d4f2c3bfd889, the newest first-parent master commit before their starts |

**Before any replay, the machine checks each Duke folder against the map** (run 1, section 8): the text of its `COMMIT`
file where it has one (code36 `a05279c`, code37 `1902d15`, code38 `6239dca` or `a7f85e0`, code42 `2e93407`), and its
server's size and, where a job log printed it, the first 16 hex digits of its SHA-256 (code35 `108c9872353cac3b`;
code36, code37, code38 and code42 `4596c5aca704455d`). It writes the SHA-256 of every family's Python package files and
server into `outputs/code_hashes.tsv`. Any mismatch stops the run before pass 1.

**Changing the map.** A row changes only on written evidence found apart from any replay (a job script, a `COMMIT` file,
a README, a job log). The change goes into a dated amendment with that evidence before the family is replayed again.
Both runs, before and after the change, are reported.

**The 1 Nov games.** They were played from the laptop's working copy, which may have held changes not yet committed. So
both codes run for every one of them, in both passes. Only the per-game commit counts for criterion 3. If it cannot
replay a game and code24 can, the report lists that game as "replays only with a later code (code24)", and the claim
says so.

## 5. Method

### 5.1 Machines

- **Second machine:** AWS EC2 c7i.4xlarge (16 virtual cores, Intel Xeon Platinum 8488C on the 8 Dec test), us-east-1,
  Amazon Linux 2023. The first machines were AMD EPYC 9554 nodes on Duke, an Apple M4 Pro laptop (macOS, Arm), and
  AMD-based AWS c7a.16xlarge machines (17 and 18 Nov). So every game meets a different processor family on the second
  machine.
- **Runs:** three machine runs, one at a time (section 8). Pass 2 runs on a fresh machine in a different availability
  zone, launched only after the earlier one is terminated, so the two passes run on different physical machines. Every
  run is set up from scratch by the same script.
- **The default is c7i.4xlarge for both passes,** as the author's yes named. Two machines of one type test whether a game
  replays the same on every run of the same hardware. They do not test whether a different processor gives the same
  whole state. That cross-processor test comes from two other places: the checkpoint check (the AWS replay against the
  first machine's own record, section 5.2), and the laptop's whole-state hashes of the 2,118 model games against the AWS
  machine's (Intel and Linux against Arm and macOS, section 5.3).
- **Option, only with the author's yes: pass 2 on another processor.** The paper plan asked for "two machines in two node
  groups". Pass 2 on an Arm machine, c7g.4xlarge (AWS Graviton3, 16 virtual cores, 32 GB), would give a second full
  whole-state pass on a different processor and instruction set for all 10,015 logs. c7a.4xlarge (AMD EPYC, 4th
  generation) is the other choice, but it is the same processor family as Duke's EPYC 9554 and the c7a.16xlarge of
  17-18 Nov, so it adds less.
  - **It should run there in principle.** The game server is one JavaScript bundle run by Node, with no runtime package.
    The engine's build tool has an Arm Linux build in the lock file. Node 22.22.1 has an official Linux Arm build.
    Amazon Linux 2023 has an Arm image. The Python packages with compiled parts (`pydantic_core`, `jiter`) publish Arm
    Linux wheels. The laptop is Arm and runs the engine and every test.
  - **What it needs first:** the Arm Node package's SHA-256 from nodejs.org's list, the Arm image filter in the launch
    code, a laptop check that the user data picks the Arm package, and a 10-minute test of its own (about $0.10).
  - **Cost:** list price about $0.58 an hour against c7i's $0.714 (to be read from AWS's public price file before asking;
    not checked yet). With the same 90-minute timer, at most about $0.87 instead of $1.07, plus the test. c7a.4xlarge:
    about $0.82 an hour, at most about $1.23.
- **Software:** Node 22.22.1, the official Linux x64 package, its SHA-256 (9a6bc82f...) checked against nodejs.org's
  list (Duke ran 22.22.1). Python 3.12 from Amazon Linux 2023 (3.12.16 on the 8 Dec test) for every family, with the
  current commit's `python/requirements-lock.txt` (the locked third-party packages). Duke ran Python 3.14.4 and the
  laptop runs 3.12. The games run in Node, so the Python version should not change a game. If an old family's code
  does not run under 3.12, the laptop dry run (section 8) finds it, and that family gets a stated Python version: an
  environment fix, logged and reported, not a replay result.

### 5.2 Passes 1 and 2

For each game in the list, with the code that played it:
1. compute the SHA-256 of the log's bytes (for git and laptop logs it must equal the list's);
2. replay it through the checkpoint check, wrapped by the whole-state hash tool, as in the 8 Nov pass, with a limit of
   600 s of wall time per game (the largest log in the list is 4.5 MB; on the 8 Dec test machine the largest fixture
   logs replayed in under 1 s each). Passing the limit is an error;
3. write one row: source, member, log SHA-256, code used, kind, whole-state hash, steps hashed, frames replayed, turns,
   checkpoints compared, final status, checkpoint problems, errors.

Logs that stop mid-game replay up to their last turn.

**What the checkpoint check covers.** `scan.py` counted the turns and checkpoints of every git and laptop log in the
list (`checkpoints.tsv`):
- 5,759 of the 5,760 git logs, and the 2 games of the other person, carry a checkpoint on every turn. This includes the
  7 real-time games of 1 Nov, whose checkpoints are the `at` values (a quick read had counted them as having none).
- 3 logs have no turn at all, so nothing to compare: one game of 1 Nov that stopped at an error before its first turn,
  and the 2 launcher starts of 10 Nov.
- The 4,251 Duke logs are read only on the machine. Run 1 counts their turns and checkpoints before any replay. Every
  git log of the same folders and code with a turn carries a checkpoint on every turn, so the same is expected; the
  report lists any Duke log without one.

For a log with no checkpoint, A2 shows only that the two AWS machines give the same whole state. The report and the
claim say which logs these are.

### 5.3 Current code, and the laptop

- **Current code (run 2, after pass 1):** every game in the list is replayed again through the checkpoint check with
  commit b992566ac56d, fixed in `code_map.tsv` now. Its whole-state hashes are kept. Where the engine's observations have
  not changed since the game was played they should equal pass 1's; every difference is listed with the code change
  that explains it. This comparison is descriptive.
  - When this plan was revised, the working copy held one uncommitted change, in `python/battle_city_bench/llm/prompt.py`:
    `VIEW_CELLS` set from None to 8, and its comment. `VIEW_CELLS` is used only by the partial-view texts (`1.2-pv`,
    `1.2-pv-talk`). It does not touch the locked v1.2 or 1.2-talk text, and it is not in commit b992566.
  - If a later commit (for example, the one holding the partial-view amendment) should be the current code instead, a
    dated amendment names it before run 2 and lists its changes to `python/`, `env/` and `battle-city/` against b992566.
- **Laptop (third platform, model games only):** the 2,118 model games in git, with the same current code, one process
  at low priority (`nice -n 10`), in batches that each take under 2 minutes, only while no partial-view or other game
  process of the project runs. Its hashes are compared with run 2's current-code hashes: the same code on Intel and
  Linux against Arm and macOS. The old code copies live only in the 2.16 GB Duke archive, which does not come to the
  laptop, so the laptop uses the current code.
- **The 4 laptop files** (two launcher starts, two games by another person) are replayed twice on the laptop only, with
  commit d4f2c3bfd889. The other person's games never leave the laptop. None of the four is behind a result.

### 5.4 Broken on purpose

For each family, the job reads each log's kind from its config: mode; player type (model, script, search, stand-in,
person); shape (one tank, team, talking team, one model for both tanks, duel, free-for-all, one against two); rule
(prompt version, hints off, a bullet limit, one bullet an answer, the standing-still limit, the paired-armor rule, the
open eagle wall). The git logs give 43 family-kind pairs; the Duke and laptop logs add theirs once read (at least 13
more). For each pair, the first log in name order is replayed twice plainly (same hash), then broken:
- **Fire turned off** for the latest answer that fired before the last answer (for a team, P1's). If the whole-state
  hash stays the same (the press did nothing in the game), the next earlier answer that fired is tried, going back one
  answer at a time, up to 20 answers. If none changes the hash, the pair is reported as "no effective fire found" and
  broken by the variation move below instead.
- **One bullet more** at the start, for logs with a bullet limit.
- **The variation moved by one** in the config, for logs with no answer that fired (the launcher starts) and for the
  case above.

A broken game is **caught** when its whole-state hash differs from the plain one. The report also says whether the
checkpoint check alone caught it (on 8 Nov it missed 5 of 13 kinds while the hash caught all).

### 5.5 Re-ask prompts, re-rendered word for word

The re-asks saved every prompt they sent. Each is rebuilt from the saved games and moments by the build step of the tool
that made it, with the code that made it, on the machine (run 2), into a scratch copy. The rebuilt text must equal the
saved text byte for byte, after decompression. Each re-ask built its prompts on the laptop from the repo. Its code is
the commit that added its saved prompts file (`code_map.tsv`, role "reask"); for the four Haiku re-asks the tool and
the prompts file came in that same commit.

| Re-ask | Saved prompts | Versions | Prompts | Build step | Code |
|---|---|---|---|---|---|
| `2026-11-16-talk-probes` | `outputs/prompts.jsonl.xz` | A, B, C, D | 1,540 | `tools/probe.py build` | 1008287474e3 |
| `2026-11-16-listening-probes` | `outputs/prompts2.jsonl.xz` | E (360 moments), F | 745 | `tools/probe2.py build` | c340a67fab17 |
| `2026-11-17-content-probes` | `outputs/prompts4.jsonl.xz` | N, S, L | 1,155 | `tools/probe4.py build` | 3a901e0958ae |
| `2026-11-17-authorship-probes` | `outputs/prompts3.jsonl.xz` | G, H | 770 | `tools/probe3.py build` | bca3f27a079d |
| Haiku, all 11 versions at the 385 moments | | | **4,210** | | |
| `2026-11-17-luna-teams-talk` | `outputs/probe_prompts.jsonl.xz` | A, D, F, G, H | **1,925** | `tools/luna_probe.py` build step | f56a052eaa90 (the tool came at 7e19b78; the prompts were committed after the re-asks of 17 Nov, 4:25-5:18 pm ET) |

Each file also holds one record of the system texts; it is compared too.

**The same rebuild with the current code** (b992566) is reported beside it, with one rule fixed now: version A, the text
the tank saw, built by the locked 1.2-talk code, must come out byte for byte the same at every moment, and so must the
system texts. A change there fails criterion 7. Any change in another version's text is listed and explained, and does
not fail A2.

### 5.6 Duke copies, first

In run 1, before any replay, every game-named log written on Duke after the cut (9,182) and every member of the two
Duke archives with no git twin is hashed by its bytes. Each must equal a log in the list or a git log. If all do, pass 1
starts. If any matches neither, the machine names it and stops before pass 1. It is then added to the list in a dated
amendment, with its code from written evidence, and a new fingerprint; it is replayed in both passes like the rest and
named in the report.

## 6. Pass criterion

A2 passes when all of these hold:
1. Every game in the list is replayed in both passes, and both passes read the same bytes for every log (equal SHA-256).
2. **0 errors** (crashes, timeouts, unreadable logs) in either pass.
3. **0 checkpoint differences** with the code that played each game: every logged checkpoint equals the replay's state.
4. **0 differences between passes:** every game's whole-state hash is the same on both machines.
5. **The laptop's whole-state hashes equal run 2's current-code hashes** for all 2,118 model games.
6. **Every broken game is caught** by the whole-state hash, and every pair of plain replays agrees.
7. **All 6,135 re-ask prompts** (4,210 Haiku, 1,925 Luna) and the 5 system-text records are rebuilt byte for byte with
   the code that made them, and version A and the system texts also with the current code (section 5.5).
8. **Every Duke copy** is accounted for (section 5.6).

**A check of the project rule, reported apart from the claim.** The project rule says old logs keep verifying. So the
current code must verify every log in the list that has checkpoints with 0 differences, and replay the others without
error. A failure here is a backward-compatibility bug in today's code. It is reported per family with the code change
that caused it, and fixed in the current code. It does not change the replay claim, which rests on the code that played
each game (criteria 1-4) and on the same code on two platforms (criterion 5).

The claim the paper may then make: "Every one of the N game logs behind our results, including the 8,654 checked here,
replays exactly, with the same whole state on two machines; the logs with no recorded checkpoint (listed) are checked
only between those two machines." N is 20,810 + 8,654 less any games of the earlier passes that are not behind a
result; the report computes it. The paper also says that two kinds of result have no game log (section 3.4).

## 7. If anything differs

- **Stop.** No new counted game (A3a's test, A3b, A3c, A9) starts until the cause is found. Practice games may go on.
- **Find the first differing step:** replay the game on both machines with a hash after every step, and compare.
- **Name the cause**, one of:
  (a) **the machine:** the same code and log give different states on two machines (for example floating point or the
  order of a hash map). This is the serious case: the report says which engine part, how many games it touches, and
  whether the current code has it;
  (b) **the code map:** written evidence found apart from the replay shows a family used other code (section 4). The
  map changes by a dated amendment, that family is replayed in both passes, and both runs are reported. A map change
  that rests only on a replay result is not allowed;
  (c) **the log:** its bytes differ from the recorded copy (checked against the archive's MD5 and Drive);
  (d) **the tool** (the hash or break tool itself). Fix it, show the fix on a broken-on-purpose case, and rerun every
  affected game in both passes.
- **The replay claim names only the games that match.** Games with an unexplained difference are named in the paper,
  never dropped silently.
- A difference in a tier R or P log follows the same steps; it changes the claim only if its cause could touch a counted
  game.
- Errors that are not differences (a missing package, a machine that stopped at its timer) are fixed and the affected
  part is rerun from the start on a new machine. No partial pass counts.

## 8. Order of work

1. **Free, on the laptop, before any machine:** run `tools/run_chain.sh` again (both fingerprints of section 3.3 must
   come out); write the job script and its tools (adapted copies of the 8 Nov tools: `full_state.py` with a per-family
   code path, `break_check.py`, `compare_runs.py`, plus the Duke check, the code check and the re-render driver), and
   commit them. The commit that holds them is recorded in every run's outputs.
2. **Dry run through every stage on the laptop**, on 2-3 small git logs of each code source that the laptop can build
   from git (including each of the 11 commits of the 1 Nov games, code24, dd00558, f2e7f75, 43f12a4 and d4f2c3b), and on
   the fixtures in `python/tests/fixtures/logs/` (one each per stage: pass rows, current-code rows, one break per break
   type, the compare report, and a re-render of 5 moments of each re-ask). The compare tool must flag a planted
   difference (one hash changed by hand) and a missing game. This is free and runs under the laptop rules.
3. **The 10-minute machine test:** done on 8 Dec, 1:23-1:29 am ET, PASS, about $0.07.
4. **Run 1** (c7i.4xlarge, hard stop 30 minutes): setup; the code check of section 4; the Duke copy check of section
   5.6; the turn and checkpoint count of the Duke logs; then pass 1 on a sample of 50 games across code sources and
   kinds. Upload. Claude reads it in full (rows, a few logs' states, the Duke and code checks) before run 2.
5. **Run 2** (c7i.4xlarge, hard stop 120 minutes): the rest of pass 1, then the current-code run, the breaks and the
   re-render. Upload, and read the results themselves, not only the counts.
6. **Run 3** (c7i.4xlarge by default, or the option of section 5.1 with the author's yes; another availability zone; hard
   stop 90 minutes): pass 2 only.
7. **Laptop:** the model games with the current code, in batches under 2 minutes, only while no other game process of
   the project runs.
8. **Compare and report** (`outputs/compare.md`); write the README; add the catalog row and the draft block
   (`paper/draft.md` Part VI); copy everything to Drive and check it; delete the S3 work objects by version id.

## 9. Machine, cost, spend stop and data

- **Type:** c7i.4xlarge on demand, us-east-1, $0.714 an hour at list price (AWS's public price file, read on 8 Dec).
  Disk: one 40 GB gp3 volume (the Duke archive and its unpacked folders need more than the test's 16 GB), deleted on
  termination.
- **Every instance:** `InstanceInitiatedShutdownBehavior=terminate`; a user-data script whose first line is a hard
  `shutdown -h +N`, backed by a forced power-off 3 minutes later; tags `Project=battle-city-bench`,
  `Owner=claude-session`, `Name` and `Run`; IMDSv2 only, with instance tags readable through the metadata service; no
  SSH key, no instance role and no open inbound port. One instance at a time. N = 30 minutes for run 1, 120 for run 2
  and 90 for run 3. Inside N the job stops early enough to leave the upload window free.
- **Most it can cost:** all three timers in full, 4 hours, $2.86, plus the volumes (under $0.02), the public addresses
  ($0.005 an hour, $0.02), and reading the Duke archive from S3's Glacier Instant Retrieval class three times
  ($0.03 a GB, about $0.19). Under $3.10 in all. Expected about $1.50-2.00. The option of section 5.1 changes this by
  less than $0.20 either way.
- **Spend stop:**
  - Each machine stops itself at its timer. Its unfinished part is rerun on a new machine.
  - Before each launch, Claude adds up the recorded machine time of every run under the author's $15 (the test, A2 and
    A3b), at list price. No launch happens if that sum plus the new timer's full cost would pass $15.
  - Claude checks each instance at most every 2 minutes and terminates it as soon as its outputs are copied.
- **How data moves** (the method the 8 Dec test proved; `aws_pkg/README.md` in the session's scratchpad until the job
  scripts are committed beside this plan):
  - Presigned S3 links last at most 15 minutes. So download links go in the user data and are used in the machine's
    first minutes: one `inputs.tar` (a `git archive` of the pinned commits' code, the old commits' Python packages and
    the listed git logs, with the job; SHA-256 checked) and the Duke archive, read in place from
    `duke-cluster/final-2026-11-21/` in bucket example-bucket.
  - The user data is read from S3 by the launch code and checked by SHA-256, so no link is pasted into a tool call.
  - **Progress** is read from the machine's serial console (`GetConsoleOutput`): a heartbeat each minute and short
    `BCB` lines per stage (logs done, errors so far). There is no progress file.
  - **Outputs** go back at the end. The machine prints `READY-FOR-UPLOAD` and waits. Claude makes fresh upload links,
    tests each with a small placeholder, and hands them over through the machine's own tags, which the machine reads
    through its metadata service (it has no credentials). Any other signal to the machine would also be a tag.
  - **The link tags are deleted as soon as the machine has read them.** The machine prints `LINKS-READ` the moment it
    holds both links in memory. The relay code watches for that line and then deletes every link tag, whether or not
    the line came. The links carry a temporary token, and anyone with EC2 read access can see an instance's tags, even
    after it is terminated (the test left them on its terminated machine until they were removed by hand at about
    1:55 am ET). Every listing of the project's machines shows tag names only, never values, and flags any link tag
    left on any machine.
  - Work objects go under `work/2026-12-08/<run>/` in the STANDARD class, so deleting them early costs nothing extra.
    The bucket keeps old versions, so clean-up deletes every version and delete marker by its version id.
  - No API key, token or Drive login goes on any machine. Links are never printed, and every local file that held one
    is deleted right after use.
- **After each run:** confirm the instance is terminated and no volume, key pair, security group or link tag is left;
  after the outputs are in the repo and on Drive, delete the `work/` objects of that run by version id.

## 10. What gets saved

In this folder, committed with the plan: `plan.md` (this file), `game_list.tsv`, `code_map.tsv`, `checkpoints.tsv`, and
`tools/` (`run_chain.sh`, `scan.py`, `added.py`, `cover.py`, `duke_scan.py`, `duke_only.py`, `laptop_scan.py`,
`build_list.py`, `code_map.py`). Then, before run 1: the job scripts and their tools in `jobs/` and `tools/` (with no
link). Then `outputs/`: `code_hashes.tsv`, `duke_copies.md`, `pass1.jsonl.xz`, `pass2.jsonl.xz`, `current.jsonl.xz`,
`laptop.jsonl`, `break.md`, `rerender.md`, `compare.md`, the machine logs and console lines, and `cost.md` (instance
times and the cost at list price). Everything goes to Drive under `results/2026-12-08-replay-second-machine/`, checked
with `rclone check --one-way` (0 differences) before the S3 work objects are deleted.

## 11. Addendum for later games

The December games (section 3.4) get the same treatment once they are done: the same list rule (every new log since
this list, with a new pinned commit and a new end), the same hash and checkpoint replays on two machines, the same
breaks for any new kind (the partial-view kinds are new), and the same pass criterion. Its list and fingerprint are
committed before it runs. A3a's and A3b's own plans already replay each of their games on the machine that played it;
the addendum adds the second machine.

## 12. Changes after the independent check (8 Dec 2026, before the commit)

An independent review (8 Dec, about 1:35-1:44 am ET) found 12 problems in the first draft. Each was fixed before this
plan's first commit and before any replay. No A2 output exists yet.

1. **The written list rule is now the rule the scripts use.** Section 3.1 now holds the scripts' folder tables (G for
   git, D for Duke), names the 4 laptop files with their SHA-256, and pins the two Duke records by SHA-256. The old text
   would also have taken the 163 older Duke logs and the December games; the tables and the dates leave them out.
2. **The list rebuild no longer depends on the working copy or on new laptop files.** `scan.py` reads commit b992566
   through `git archive`, and `cover.py` reads the earlier passes' records from the same commit. The laptop scan stops
   at an end date (1 Dec, 00:00 ET). The whole chain, from `scan.py`, was re-run at low priority on 8 Dec, 1:54-1:55 am
   ET, and gave the same fingerprint, `4f37244d...`, and a byte-identical list file. The committed list withholds another
   person's name in two file names, so it has its own fingerprint (`40481466...`); both are checked before run 1.
3. **What the checkpoint check covers is now stated** (section 5.2). The review's count of 7 games of 1 Nov with turns
   but no checkpoints was the 7 real-time games, whose checkpoints are the `at` values. By the scan, 3 logs have no
   checkpoint (no turn at all); the claim says that for them A2 shows only agreement between the two AWS machines.
4. **Both passes on one Intel type is stated as a limit,** with what tests another processor (the checkpoint check and
   the laptop's hashes). Pass 2 on Arm (c7g.4xlarge) or AMD (c7a.4xlarge) is written as an option that needs the
   author's yes, with its cost and what it needs first (section 5.1).
5. **No code is chosen after seeing a replay.** "Cannot replay" is defined (section 2). The 1 Nov games run both their
   per-game commit and code24, fixed now, and only the first counts. A code-map change needs written evidence found
   apart from the replay, and both runs are reported (sections 4 and 7).
6. **Criterion 5 no longer fails by design.** Current code verifying old logs is now a check of the project rule,
   reported apart from the claim. The laptop-against-AWS hash comparison stays a criterion. The current-code re-render
   has a fixed rule: version A and the system texts must not change (section 5.5).
7. **The current code is pinned** in `code_map.tsv` to commit b992566, committed with this plan. The uncommitted prompt
   change in the working copy (`VIEW_CELLS` to 8) touches only the partial-view texts, not v1.2 or 1.2-talk (section 5.3).
8. **Python is what will run:** Amazon Linux 2023's Python 3.12 (3.12.16 on the test machine), not 3.11 (section 5.1).
9. **The data route is the test's method:** progress from the console, fresh upload links through tags at
   `READY-FOR-UPLOAD`, link tags deleted as soon as the machine prints `LINKS-READ`, tag names only in any listing, and
   clean-up by version id (section 9).
10. **The Duke copy check runs first,** in run 1, before any replay. An unmatched log stops the run before pass 1 and
    joins the list by amendment (section 5.6).
11. **The re-asks have a code map:** each re-ask's commit is in `code_map.tsv` and in the table of section 5.5.
12. **Smaller gaps closed:** a 600-second limit per game replay (section 5.2); which earlier answer is broken next when a
    press did nothing (section 5.4); the 14 Nov branch games and the 10 Nov moments named as outside the list, and the
    claim now speaks of game logs (sections 3.4 and 6).

Also changed while fixing these, found by reading the records: the hold-fire games ran on a rented AWS c7a.16xlarge on
17 Nov from a commit, not from the Duke folder the first draft named (their Duke job was never run); the coordination
control's commit is now fixed from its README and the commit history, with no fallback; the final list's job script
and README name two commits (a7f85e0 and 6239dca) with the same code; the work is split into three machine runs, the
first of them small, inside the same $3.10 at most.
