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

## Amendment 1 (Tue 8 Dec 2026, written about 2:25 am ET, before any A2 run): pass 2 on Arm

The author chose the option of section 5.1 at about 2:25 am ET ("Yes, Arm"), after being told: three machine runs, at
most about $3.10 of AWS credit under the $15 stop, and pass 2 on an Arm machine for about the same cost plus a
10-minute Arm test of about $0.10.
- **Run 3 (pass 2) runs on c7g.4xlarge** (AWS Graviton3, Arm, 16 virtual cores, 32 GB), in an availability zone
  different from runs 1 and 2, launched only after run 2's machine is terminated. Runs 1 and 2 stay on c7i.4xlarge.
- **Before run 3, a 10-minute Arm test** with the same checks as the 8 Dec test (build, bundle hashes, tests, fixture
  replays). Before that test: the c7g.4xlarge price read from AWS's public price file, the Node 22.22.1 Linux Arm
  package's SHA-256 from nodejs.org's list, the Arm image filter in the launch code, and a laptop check that the author
  data picks the Arm package on Arm.
- **Criterion 4 now compares two processor families and instruction sets:** pass 1 on Intel x86-64, pass 2 on Arm.
  A difference found only between them is a case (a) of section 7 (the machine), with the same stop and report.
- The engine bundle must be byte-identical on both (it is built from the same source by the same esbuild version; the
  Arm build of esbuild is pinned in the lock file). If it is not, the Arm run stops before any replay, and the report
  says so.
- Nothing else changes: the list, the code map, the criteria and the order of work.

## Amendment 2 (Tue 8 Dec 2026, written about 7:35 am ET, before any A2 run): what the dry run and the review changed

The job scripts and tools were written, run through every stage on the laptop (section 8, step 2), and read by an
independent reviewer. No A2 machine has run, so no change below was chosen after seeing an A2 output. This amendment is
committed with the jobs, before run 1, because `inputs.tar` and every run's `COMMIT.txt` come from that commit.

**Breaks (section 5.4).** The dry run found two cases the planned breaks cannot handle. A log with no turn is only its
opening state, which does not depend on the variation, so moving the variation changed nothing (seen on the 1 Nov game
that stopped before its first turn, and on a launcher start). In a one-against-two game, P1 may never fire, and with no
enemies the variation is not used. So each log is now broken by the first change in this order that changes the game:
1. P1's fire presses, latest first, 20 at most;
2. each other player's presses, in slot order, 20 at most each;
3. the variation moved by one;
4. the map moved by one (map 35 moves to 34).

A change "did nothing" only when the hash is the same, the checkpoint check finds no difference and the replay has no
error. It is listed, and the next change is tried. A change that leaves the hash the same while the checkpoint check or
the replay does find a difference is a miss of the hash, and it fails criterion 6. When a pair's first log has no turn,
the pair's first log with a turn is broken too, and both must pass. A log whose break needed the variation or the map is
reported as "no effective fire found": `break.md` marks it, and `compare.md` counts it, with the logs where no answer
fired at all. Logs with a bullet limit still also get one bullet more.

**Criterion 3 (section 6).** Criterion 3 now also fails on every replay that has no error but compared fewer checkpoints
than its log holds, in either pass and on the laptop. Before this, a code whose check skipped its checkpoints would show
0 differences and pass. In real time the check compares one state per frame, so the count to reach is the number of
frames with a checkpoint, and two checkpoint records at the same frame must hold the same state. In the fixtures, two
answers at one frame are the only cause of a gap: a real-time one-against-two game has 84 records at 82 frames, and the
check compared 82. The same test is part of the project-rule check for the current code. On every dry-run row, the rule
flags nothing.

**Checkpoint counts of real-time arena logs.** `scan.py` counted the "step" records of every arena log. A real-time
arena log has none: its checkpoints are the `at` values of its turn records, as in every real-time log. The A2 tools now
count those. No listed log is a real-time arena game, so the list and `checkpoints.tsv` do not change. This matters for
the December addendum (section 11).

**Which rows count (criteria 1 and 5).** A row counts only if its code is the code map's code for its game and role. A
row made by another code, or for a game not in the list, is listed under criterion 1, and its game then counts as
missing. Criterion 5 also needs both rows of each model game, the laptop's and run 2's, to have read the listed bytes.

**The Duke archive on the machine (sections 4 and 9).**
- *Links.* Every unpacked link is logged with its target. A target inside the Duke folder the archive was made from does
  not exist on the machine, so such a link is pointed at the same path in the unpacked copy, and that is logged too. The
  link is still followed as it was on Duke. The code check prints each server's real path and stops the run if that path
  is outside the machine's work folder. The one link A2 needs, `model-vs-script-2026-11-14/env`, is the only path to the
  server of 1,295 listed games. The manifest records it with a size of 25 bytes. For a link, the manifest's size is the
  length of its target (checked on a link whose target a job script names: 79 bytes, the length of that absolute path),
  and `../moments-2026-11-11/env` is 25 characters, so the link is most likely relative. The new step covers the other
  case as well.
- *Hard links.* The manifest cannot show hard links. If the selective unpack fails (for example, because a listed file
  is stored as a hard link to a file that is not unpacked), the whole archive is unpacked instead: 12.67 GB, which fits
  on the 40 GB disk. Either way, every listed path must then exist, or the run stops before any replay.

**Checks before run 1 (section 3.3).** Before it builds anything, `build_inputs_a2.sh` now checks the committed list's
SHA-256 and fingerprint (`40481466...`), that the chain's re-run gave the same list, the chain's on-disk list's SHA-256
(`4964df32...`) and fingerprint (`4f37244d...`), and that the chain's `checkpoints.tsv` equals the committed one. The
code check also compares every engine bundle built on the machine with the laptop's build of the same commit in runs 1
and 2, not only in run 3.

**The laptop part (section 5.3).** It now needs the list of server builds of the `inputs.tar` the machines ran, and
stops without it, so the laptop's servers are known to be the machines' builds (criterion 5). Only the laptop dry run
may leave it out. A name check ends every laptop run: the other person's name is read in memory from the `runs/` file
names, and it must occur in no output file and not in the laptop part's own console log, in any case. Only a count is
printed. The scratch file that lists the `runs/` paths is deleted whatever stops the script.

**Re-render (section 5.5).** Each re-ask's saved prompts file is deleted from its scratch copy before the build. Without
this, a build that wrote nothing would be compared with the saved file itself and pass.

**Descriptive lines.** `compare.md` also lists the code24 rows (not counted) with an error, a checkpoint difference or a
checkpoint not compared, and its list of logs with no checkpoint uses the count the check really compared.

**Output names (section 10).** Pass 1 runs on two machines, so it is two files: `pass1-run1.jsonl.xz` (run 1, the sample
of 50 games) and `pass1-run2.jsonl.xz` (run 2, the rest). Together they are pass 1. `breaks.jsonl` is small and is not
compressed. Every run also writes `machine.txt`, `timings.tsv`, `failed_steps.txt`, `tools_commit.txt` and `logs/`, one
file per step.

**What did not change.** The list, the code map, the sample of run 1 (its rule still gives `jobs/sample_run1.tsv` byte
for byte), the machines, the order of work, and the criteria apart from the stricter criterion 3 and the row rules
above.

*Commit note (Tue 8 Dec 2026, about 7:55 am ET):* this amendment was meant to go in with the jobs and tools in commit f49ed86; a script step failed, so it is added in the next commit, still before run 1 and before `inputs.tar` is built.

## Amendment 3 (Tue 8 Dec 2026, before any replay row): the code check's expected commit for code36

*Written about 3:40 pm ET, after run 1 stopped and before any replay. To be added to the plan, with the fixed tools, in
the commit that `inputs.tar` for the new run 1 is built from.*

**What run 1 found.** Run 1 (3:10-3:16 pm ET, c7i.4xlarge) stopped at the code check of section 4, before any replay.
27 of the 28 codes matched. The 28th, the Duke folder code36, had the right server (259,713 bytes, SHA-256
`4596c5aca704455d...`), but its `COMMIT` file said `01fb61e`, and the check expected `a05279c`
(`outputs/run1/out/job/code_check.md`). No game was replayed, so nothing below was chosen after seeing a replay result.

**Why the expected text was wrong.** The job that played code36's games names two commits: the branch commit `01fb61e`,
and `a05279c`, master's merge of that branch. Section 4's table gives both ("the job script: 01fb61e merged as
a05279c"), but its check sentence and `code_map.tsv` expected the merge, while the folder was copied from the branch
commit. The two commits hold the same `python/`, `env/` and `battle-city/` (git tree ids `d08de672...`, `82086593...`,
`d09fde74...`, the same as at `dd00558`), so the code is the same either way. Only the expected text was wrong.

**Written evidence, found apart from any replay.**
1. The job script, `results/2026-11-08-new-rules-2/cluster/still.sbatch` (committed 8 Nov 2026, 7:01 pm ET, before
   the games), lines 10-11: "Code: the merged rules (branch 01fb61e, master a05279c), copied to code36 with its server
   build (sha256 4596c5aca704455d)." Line 18 sets `CODE=$D/code36`. Line 52 prints the `COMMIT` file into the job's
   log: `echo "$MODE: code $(cat "$CODE/COMMIT"), server ..."`.
2. That job's own log of 8 Nov, `bcb-still-13483490.log` in `results/2026-11-08-new-rules-2/logs/still-results.tar.xz`
   (MD5 `5cd068d8...`, the value its README records), line 4: "paid: code 01fb61e, server 4596c5aca704455d, on
   node-39, started 2026-11-09T00:01:50Z". The two free tests before it (`dry-p.log`, `dry-f.log`,
   line 1) print the same. So the file said `01fb61e` when the games were played.
3. The results README, `results/2026-11-08-new-rules-2/README.md` line 158: "`cluster/still.sbatch all` (Duke job
   13483490, code 01fb61e merged as a05279c, copied to code36 with server sha256 4596c5aca704455d)".
4. The Duke archive's manifest (`manifest-all.tsv.gz`, SHA-256 `c1a08213...`, pinned in `tools/duke_scan.py`):
   `code36/COMMIT` is 8 bytes (seven hex digits and a newline) and was last written on 8 Nov at 6:47:57 pm ET.
   `01fb61e` was committed at 6:36:46 pm ET and `a05279c` at 7:00:22 pm ET, so the file was written before the merge
   existed.
5. Git: `a05279c` is a merge whose second parent is `01fb61e`.

A consistency check, not used as the reason for the change: run 1 recorded code36's Python package (20 files,
`outputs/run1/out/job/code_hashes.tsv`), and all 20 files equal those of `01fb61e` (and so of `a05279c`).

**The change.**
- `code_map.tsv`, the code36 row of the standing-still games: the text the machine must find changes from
  `COMMIT 'a05279c'` to `COMMIT '01fb61e' (the branch commit, which master merged as a05279c with the same python/,
  env/ and battle-city/; plan Amendment 3)`. Its evidence column now quotes the job script word for word (it had
  misquoted it) and names the log line and the manifest time. `tools/code_map.py` writes the file. Regenerated with the
  same inputs as on 8 Dec, it differs from the committed file only in these two text columns of this one row. The
  row's code (`code36`), its kind and its server path, and every other row, are unchanged.
- `tools/code_check.py`: code36's expected `COMMIT` text is `01fb61e` (only). The check's table now also shows the
  `COMMIT` text it found in each Duke folder that has one, so the record shows it even on a pass. Its steps now run
  inside a `main()` function, so the tests can read its table of expected values. On the same inputs, the old and the
  new tool write the same `code_hashes.tsv` and the same console lines; `code_check.md` differs only in the new column
  title ("Found") and the `COMMIT` text shown.
- `tools/test_code_check.py` (new, 8 tests, about 2 seconds, free): a work folder laid out as on the machine, holding
  what run 1 found in code36 (`COMMIT` `01fb61e`, the server rebuilt from git byte for byte as run 1 recorded it, the
  20 package files), passes the check. A planted `COMMIT` of `a05279c`, `deadbee` or `01fb61f`, or no `COMMIT` file,
  stops it and names the mismatch. A planted server change stops it. The old text put back into the map stops it.
  Every expected `COMMIT` text and server hash prefix equals what the folder's own job printed on Duke (the logs named
  below), and, given the Duke manifest, every expected server size equals the manifest's and code36's `COMMIT` file
  predates `a05279c`. Three planted-defect rounds (the old code36 value with the old map; the new tool with the old map;
  code37's expected commit changed by one digit) each fail the tests, and the fixed tool and map pass them all.
- Section 4's sentence "(code36 `a05279c`, code37 ...)" reads "(code36 `01fb61e`, code37 ...)" from this amendment
  on.

**Every other expected value, checked against written evidence.** All of them also matched in run 1.

| Code | The check expects | Written evidence |
|---|---|---|
| code22 | server 240,373 bytes | Duke manifest; `results/2026-11-04-duel-35-maps/jobs/sidebias.sbatch` line 13 `CODE=$D/code22`; the archive's `checkouts.tsv`: code22 at `3a2eb34`. The laptop's build of `3a2eb34` is the same server (`d9e6e93d1653f41d...`) |
| code35 | server 256,083 bytes, `108c9872353cac3b` | Duke manifest; `results/2026-11-08-q1q2/cluster/q12.sbatch` line 9 "code ce656c3 (code35)"; its log `bcb-q12-13481861.log` line 4 "paid: code ce656c3, server 108c9872353cac3b". The laptop's build of `ce656c3` is the same server |
| code37 | `COMMIT` `1902d15`; 259,713 bytes, `4596c5aca704455d` | `results/2026-11-08-new-rules-2/cluster/still2.sbatch` line 11 "Code: master 1902d15, copied to code37 with the server build of code36 (sha256 4596c5aca704455d; no engine change)", line 56 prints the `COMMIT` file; its log `bcb-still2-13484067.log` (in `logs/still2-results.tar.xz`) line 5 "paid: code 1902d15, server 4596c5aca704455d"; README line 199; manifest: `COMMIT` 8 bytes, written 8:02:52 pm ET, 12 s after `1902d15` |
| code38 | `COMMIT` `6239dca` or `a7f85e0`; 259,713 bytes, `4596c5aca704455d` | `results/2026-11-08-final-runs/cluster/final.sbatch` line 9 "code a7f85e0 (code38)", line 59 prints the `COMMIT` file; its log `bcb-final-13485483.log` (in `logs/final-results.tar.xz`, MD5 `505b0277...` as its README line 44 records) line 4 "paid: code 6239dca, server 4596c5aca704455d"; README line 25 "code 6239dca as code38, server sha256 4596c5aca704455d"; manifest: `COMMIT` written 11:18:09 pm ET, 23 s after `6239dca`. The check keeps both values (the two commits hold the same code); the logs show `6239dca` |
| code42 | `COMMIT` `2e93407`; 259,713 bytes, `4596c5aca704455d` | `results/2026-11-09-full-package/cluster/full.sbatch` line 10 "Code 2e93407 (code42 ...)", line 80 prints the `COMMIT` file; all five logs `cluster/logs/bcb-full-*.log`, line 1, "code 2e93407, server 4596c5aca704455d"; manifest: `COMMIT` written 9 Nov 12:56:10 am ET, 90 s after `2e93407` |
| moments-2026-11-11, model-vs-script-2026-11-14, talk-2026-11-14, positive-control-2026-11-15, joint-2026-11-17, luna-2026-11-17 | server 259,713 bytes | Duke manifest: each `env/dist/server.mjs` is 259,713 bytes; `model-vs-script-2026-11-14/env` is a 25-byte link to `../moments-2026-11-11/env`. In run 1 all six servers were `4596c5aca704455d...` |
| the 16 codes built from git | the laptop's build of the same commit | `expected_bundles.tsv` in `inputs.tar`, built from git by `jobs/build_inputs_a2.sh` with esbuild 0.25.12; run 1's builds equalled all 16 |

Run 1 also recorded the Python package of code37, code38 and code42; each equals its commit's files (20, 20 and 21
files). With the corrected value, every row of run 1's code check passes.

**What does not change.** Which code plays any game (code36 still plays the standing-still games and their practice),
the list, the code of every family, run 1's sample, the criteria, the machines and the order of work.

**Also changed before the new run 1 (outside the plan's rules).** The upload-link relay of the AWS package now also
stops waiting, and deletes the link tags, as soon as `out.tar.gz` is in S3 at the READY line's size, not only when
`LINKS-READ` shows on the console; the 150 s cap stays. Section 9's rule (the tags are deleted as soon as the machine has
read them) holds, only sooner. The package's laptop test passed 91 of 91 checks after the change.

**Run 1 is run again from the start.** Section 7: errors that are not differences are fixed, and the affected part is
rerun from the start on a new machine; no partial pass counts. Run 1 is launched again on a new machine, with a new
`inputs.tar` built from the commit that holds this amendment and the fixed tools. Both runs are reported (section 4):
the first as stopped at the code check, with its cost (about $0.13 of the $15).

## Amendment 4 (Tue 8 Dec 2026, before any replay row): the 70 Duke logs the copy check found

*Written about 4:35 pm ET, after run 1b stopped and before any replay. To be added to the plan, with the changed tools
and lists, in the commit that `inputs.tar` for run 1c is built from.*

**What run 1b found.** Run 1b (3:59-4:05 pm ET, c7i.4xlarge, about $0.12) was run 1 started again after Amendment 3.
- The code check passed: 28 of 28 codes.
- The Duke count passed: all 4,251 listed Duke logs read, every one complete, with a checkpoint on every turn.
- The Duke copy check of section 5.6 stopped the run before pass 1. It hashed 9,612 files: the 9,182 game-named Duke
  logs written after the cut, and 430 game logs in the two Duke archives with no git twin. 6,758 equal a git log, 2,784
  are in the list, and 70 equal neither (`outputs/run1b/out/job/duke_copies.tsv`).

No game was replayed, so nothing below was chosen after seeing a replay result. The run's first report said that no
file of these names is in git. That was wrong, as the independent reading found: every one of the 70 has a git log of
the same name.

**Which 70.**
- **69** are games of the bullets-why result's script job (`moments-2026-11-11/scripts35_runs/`), all variation 6, on
  the 12 core maps (1, 10, 12, 13, 15, 17, 20, 25, 28, 29, 30, 34). Each is one of three scripts (thrifty, hint-safe,
  turret), with 30 bullets fired at most once an answer, or with free bullets.
- **1** is `model-vs-script-2026-11-14/check_focus/team-script_none_turn_stage3_seed6.jsonl`: the focus-fire team's
  game on map 3 in the 2-map check that came before the team-control games of 15 Nov.

**Why the list left them out.** Section 3.1's Duke rule takes a Duke log as a copy of a git log when a git log has the
same file name and size. It does not read bytes, because the 2.16 GB archive is opened only on the machine. Each of the
70 has such a git log:
- the 69 in `results/2026-11-08-limited-bullets/logs-scripts-v6.tar.xz`: the 8 Nov script games on the same maps,
  which the 8 Nov pass hashed on two machines;
- check_focus in `results/2026-11-15-team-control/outputs/team_runs_ctl.tar.xz` (`team_runs_focus/`): a counted game,
  already in the list (tier A).

Their bytes differ in one value only: the summary's `wall_seconds`, the clock time the game took (0.1-1.2 s in git,
0.6-2.8 s on Duke). Changing only that value in each git twin gives the SHA-256 the machine recorded, for 70 of 70. The
independent reader found this first; it was repeated on the laptop for this amendment, from the twins read with
`git show b992566`. So each of the 70 holds the same config, actions and checkpoints as its twin. The current replay
code does not read `wall_seconds` (it reads only `end_tick` from the summary). Section 5.6 still applies: a Duke log
whose bytes equal no listed log and no git log joins the list and is replayed in both passes.

**The 69 are behind a result (tier A).** The bullets-why result uses all 210 games of its script job, not only the 138
on the 23 other maps:
- `results/2026-11-12-bullets-why/tools/scripts35.sbatch` line 13 plays maps `1-35` for each of the six
  script-and-bullet settings;
- its rows, `outputs/scripts35_*.jsonl` (6 files of 35 rows), name all 35 maps;
- its README (lines 85-86) lists "`outputs/scripts35_*.jsonl` (the 210 script games)".

Table D and section 3.2 called this family "scripts on 23 more maps" (138 logs) only because the name-and-size rule had
left out its core-map games. Of the 72 core-map games, 69 are added here. The other 3 (thrifty, 30 bullets once an
answer, maps 10, 13 and 29) equal listed bullet-aware logs byte for byte
(`aware_runs/aware-thrifty-ammo30once_none-thrifty_turn_stage{10,13,29}_seed6.jsonl`). The copy check counted them as
in the list. They are replayed through those logs, as every Duke copy is (section 3.4).

**check_focus is a record, not a counted game (tier R).** The team-control plan
(`research_notes/team_control_plan_2026-11-15.md`, lines 53-56) runs "a free check on 2 maps each" before the 70
counted games. Line 91: "15 Nov, 5:35-5:36 pm ET: the 2-map check passed". The check left four logs (the guard team
and the focus team, maps 3 and 7) in `check_guard/` and `check_focus/`. Three equal counted games byte for byte; the
fourth is this one. Its folder had no row in table D.

**The list rule, changed (section 3.1).** The Duke rule gets a third case. A Duke log joins the list when:
- (as before) it was modified at or after the cut, and no git log has its size and file name; or
- (as before) it is a side-bias log of 4 Nov; or
- **(new) run 1b's copy check marked it UNMATCHED.** The check's table is `outputs/run1b/out/job/duke_copies.tsv`
  (committed in 15e889c; SHA-256 0b018a5e42487475d4406c1fe183b106535bb7f6d7675ecfc7c481ab093fc28c). Such a log joins by
  its Duke path and size. The name-and-size rule never applies to it.

`tools/duke_only.py` applies the new case. It stops the build unless the table has the pinned SHA-256 and exactly 70
UNMATCHED rows, and unless each of them:
- is a game-named Duke log of the keep list, modified after the cut;
- has the size the manifest records;
- has a git log of its name and size (the reason the old rule left it out);
- is not already in the list.

Four planted tables were each refused: one byte changed; one size changed; a listed log put in place of one of the 70;
one of the 70 left out. `tools/run_chain.sh` takes the table as a sixth argument. With `none` in its place, the chain
rebuilds the list of 8 Dec.

Table D, changed (`tools/build_list.py`):

| Prefix | Family | Tier | Results folder |
|---|---|---|---|
| `moments-2026-11-11/scripts35_runs/` | T1 scripts on all 35 maps (scripts35 job); was "T1 scripts on 23 more maps" | A | 2026-11-12-bullets-why |
| `model-vs-script-2026-11-14/check_focus/` (new) | S4 focus-fire script team, 2-map check | R | 2026-11-15-team-control |

**The code for the new logs, from written evidence (section 4).**
- **The 69: the `moments-2026-11-11` folder.** This is already their family's code (section 4: "Bullets-why scripts |
  Duke | the moments-2026-11-11 folder"). `scripts35.sbatch` line 8: `cd ${BCB_WORK}/moments-2026-11-11`.
  Line 9: `export BATTLE_CITY_SERVER=${BCB_WORK}/moments-2026-11-11/env/dist/server.mjs`. Line 13
  runs `results/2026-11-08-limited-bullets/tools/play_ammo.py` with that folder's `python/` on maps `1-35`, writing to
  `.../moments-2026-11-11/scripts35_runs`. Its log, `outputs/scripts35_run.log`, runs 12 Nov 7:01:42-7:02:03 pm ET. The
  code map row now quotes these lines; its code is unchanged.
- **check_focus: the `model-vs-script-2026-11-14` folder** (its `python/` and its server, `env` being a link to
  `moments-2026-11-11/env`; 259,713 bytes). The code check already checks this folder. **No job script, job log or note
  records the check's exact command.** What is written down:
  1. The Duke manifest (SHA-256 pinned in `duke_scan.py`):
     - `tools/team_control_pairs.py` (5,581 bytes, the size of the committed tool) was copied into
       `model-vs-script-2026-11-14/results/2026-11-15-team-control/tools/` at 5:35:48 pm ET;
     - the bytecode of `results/2026-11-14-team-fixes/tools/team_pairs.py`, which that tool imports, was written
       beside that file, inside `model-vs-script-2026-11-14`, by Python 3.14 (Duke's; the laptop runs 3.12) at 5:35:50;
     - the logs in `check_guard/` (maps 3 and 7) were written at 5:35:51 and those in `check_focus/` (maps 3 and 7)
       at 5:35:52;
     - so were the check's rows in that folder's `results/2026-11-15-team-control/outputs/`: `check_guard.jsonl` at
       5:35:51 and `check_focus.jsonl` (325 bytes) at 5:35:52.
  2. Git: `results/2026-11-15-team-control/outputs/check_focus.jsonl` (325 bytes, committed in f941eec at 5:46 pm ET)
     holds two rows, maps 3 and 7, team focus, naming `team-script_none_turn_stage3_seed6.jsonl` and the map-7 log. The
     README lists it among the outputs (line 113), and `check_pairs.py` as "the 2-map check and the 70-game check"
     (line 108).
  3. The tool's usage line: `team_control_pairs.py CODE_PYTHON_DIR RUNS_DIR OUT_JSONL guard|focus WORKERS [MAPS, e.g.
     1-35 or 3,7]`.
  4. `results/2026-11-15-team-control/jobs/teamctl.sbatch`, copied to Duke at 5:36:41 pm ET, 49 s after the check: "The
     free 2-map check passed first". It runs `cd .../model-vs-script-2026-11-14`, sets
     `BATTLE_CITY_SERVER=$PWD/env/dist/server.mjs`, and gives the tool `$PWD/python` as its code.
  5. The plan note, line 91 (above).

  So the check ran on Duke, in the `model-vs-script-2026-11-14` folder, with the team-control tool. **Its own code
  argument and its server variable are not written down anywhere.** The folder's code is given on that basis, and the
  report says so. A consistency check, not the reason: the log equals the counted focus game on map 3 (played by
  `teamctl.sbatch` with this folder's code) except for `wall_seconds`.
- Section 4's table: the row "Hunt ladder, script teams (...)" also covers the focus-fire team's 2-map check.
- `code_map.tsv` is regenerated by `tools/code_map.py` with the same inputs as on 8 Dec (the committed tool and list
  still give the committed file byte for byte). It differs from the committed file in three rows only:
  - the scripts35 row: the new family name, 207 logs, and evidence that quotes the job script's lines;
  - a new row for check_focus, with the evidence above;
  - the current-code row's count, 10,015 to 10,085.

**New counts (section 3.2).** 10,085 logs: 8,723 in tier A, 185 in tier R, 1,177 in tier P. 5,760 come from git, 4,321
from the Duke archive and 4 from the laptop.
- Tier A: the row "2026-11-12-bullets-why | Scripts on the 23 other maps, with and without bullets | Duke | 138 | 6"
  becomes "Scripts on all 35 maps, with and without bullets (the scripts35 job; on the 12 core maps, 69 of its 72 games:
  the other 3 are byte copies of listed bullet-aware logs) | Duke | 207 | 6".
- Tier R adds the focus-fire team's 2-map check: 1 log (the check's other 3 logs equal counted games).
- Section 3.1's sentence about the 9,182 after-cut Duke logs now reads: 2,851 are in the list (2,781 by the
  name-and-size rule, 70 by path). The other 6,331 have a git log of their name and size: 6,328 equal a git log byte for
  byte, and 3 equal listed bullet-aware logs. All their bytes are checked on the machine (section 5.6).
- Section 5.2: 4,321 Duke logs are read only on the machine. The 70 new ones hold their git twins' configs and
  checkpoints: all 70 are complete, with a checkpoint on every turn. 36 are one script with free bullets (v1.2), 33 are
  one script with 30 bullets once an answer (1.2-ammo2), and 1 is a script team (v1.2). Run 1c's Duke count checks this
  on the machine.
- Section 6: the claim's "including the 8,654 checked here" becomes 8,723, and N is 20,810 + 8,723 less any games of
  the earlier passes that are not behind a result.

**Listed Duke logs with the same bytes: the counting rule.** Run 1b read every listed Duke log. Four pairs have the same
bytes: the bullet-aware thrifty script and the scripts35 thrifty script, with 30 bullets once an answer, on maps 2, 9, 21
and 31. All eight logs are tier A, in the bullets-why result. The list cannot merge them, because Duke logs are listed
by path and size before their bytes are read. The rule:
- both logs of each pair stay listed, and both are replayed in both passes, each with its own row;
- every count of the list and of the claim counts distinct logs by path, and says how many share bytes. Here: 10,085
  listed logs (8,723 in tier A), of which 8 Duke logs (4 pairs, tier A) share their bytes with another listed log. That
  makes 10,081 distinct contents (8,719 in tier A).

The 70 new logs share bytes with no listed log, and no two of them share bytes. Section 3.1's rule for git and laptop
logs ("Logs with identical bytes count once") is unchanged.

**The copy check, made stricter (section 5.6).** `tools/duke_copies.py` reads every listed Duke log first. Until now, a
listed log it could not read was skipped without a word (`except OSError: pass`). That log would then only have been
missing from the byte comparison.
- Now each listed Duke log that cannot be read is named in `duke_copies.md`, in `duke_copies.json`
  (`listed_unreadable`) and on the console, and it fails the check, so the run stops before pass 1.
- This had no effect on run 1b. The Duke count read all 4,251 listed logs, and every after-cut listed log matched by
  name.
- In run 1b the summary's `listed_duke_logs_read` (4,247) counted distinct SHA-256 values, not files read. It now counts
  paths read. `listed_duke_logs`, `listed_duke_distinct_sha256` and `listed_same_bytes` (the groups above) sit beside it.
- `duke_copies.md` now says when more than its 50 shown files are unmatched (run 1b's showed 50 of 70; all are in the
  `.tsv`).
- The job runs the check on the list the Duke count reads (`CHECK_LIST` in `jobs/job_lib.sh`). On the machine that is
  the list itself, so nothing changes there. In the laptop dry run it is the dry list, whose Duke logs the small fake
  archive holds.

The new test, `tools/test_duke_copies.py` (6 tests, under a second, free), checks four things:
- a folder where every file is accounted for passes;
- a listed Duke log that is missing, or is a folder, is named and stops the check;
- the tool as committed before this amendment (read from bd0106d) passes the folder with the missing log, because it
  skipped that log;
- two listed logs with the same bytes both pass and are reported as a group, and an unmatched after-cut log still stops
  the check.

Two planted defects (the stop on an unreadable log removed; the unreadable log not recorded) each fail the two tests of
the unreadable log. `tools/test_code_check.py` still passes (8 tests, with the Duke manifest).

**Fingerprints (section 3.3).** The whole chain was re-run from scratch on 8 Dec, 4:23:17-4:24:02 pm ET, at `nice -n 10`,
with run 1b's `duke_copies.tsv` as its sixth argument:
- with the file names as they are on disk: fingerprint
  `bab9dde7029b086a2dd41139bd59faba2b020aacbf443ad0daacde3f6b911d28` (10,085 lines); the list file has SHA-256
  3de18b963ec7b36a318da9bc71340637ee885726df07081b781bf8eceb4a2d4a;
- the committed `game_list.tsv` (another person's name withheld in two laptop file names): fingerprint
  `0b7c4088594649cf93b263d70acf6e3090d54c2e8fd9db508242b944eb0eaeab`; the file has SHA-256
  d0ef5baea1533da031c3b6ff03b71b04148749e73ff340d3924db346efca6e52;
- `checkpoints.tsv`: SHA-256 42769cabd02f868c5227d7c9a9734ff2fc8d17c4d582c7bebabbfb634ef6063d (the scripts35 row
  renamed, with 207 logs; a new tier R row for check_focus);
- `code_map.tsv`: SHA-256 47a7817bdebdc708a195888b8359825114e1f203f119229508e2cda71696a3f3.

Two checks on the rebuild:
- With `none` as the sixth argument, the same chain gives the 8 Dec fingerprints (`4f37244d...` and `40481466...`,
  10,015 lines). Its list files differ from 8 Dec's only in the family name of the 138 scripts35 rows.
- With run 1b's table, the list adds exactly the 70 rows, removes none and changes nothing else.

`jobs/build_inputs_a2.sh` now pins the four new values and 10,085 lines. The machine's data lists built from the new
list (`git_logs.tsv`, `duke_after.tsv`, `duke_extract.txt`, 11,327 Duke members to unpack) are byte for byte run 1b's:
the 70 logs were already unpacked and hashed there.

**Run 1's sample.** `jobs/sample_run1.tsv` was derived again by its rule (`tools/plan_pass.py sample`). On the committed
8 Dec list and code map, the rule still gives the old file byte for byte. On the new list it changed (SHA-256 725c7a57...
to 2e4f39f945e87f888a3fb695925d9eaf8bc1021818c4acaaf78627f0b7282d29), in three places:
1. In list order, the first game of the `model-vs-script-2026-11-14` code is now the check_focus log (map 3), taken as
   that code's game. The hunt-ladder game it replaces there (hunt-careful, map 10, variation 1) is still in the sample,
   as its family's game.
2. The scripts35 family's game is now its map-10 log (hint-safe, 30 bullets once an answer), one of the 69, instead of
   its map-11 log.
3. To stay at 50, the last game the rule took before, a strong-control calibration game (git, map 10, variation 1),
   drops out. Its code is still in the sample.

The sample still has 50 games (38 from git, 12 from Duke) and 26 codes: every code that played a machine game. It still
has a game from each of the ten Duke folders, and the 11 games of 1 Nov with code24 beside them: 61 replays in all. Both
kinds of new log are in it.

**What run 1c should show before pass 1.** Worked out from run 1b's own hashes, before any replay:
- the copy check: 9,612 files; 6,758 equal a git log; 2,854 in the list (2,851 by name, 3 by bytes); 0 unmatched;
- 4,321 listed Duke logs read: 4,317 distinct contents, with 4 pairs that share bytes;
- the Duke count: 4,321 logs.

**What does not change.** The code of every family: the 69 take the code of the moments-2026-11-11 family, and
check_focus takes the folder the code check already checks. Also unchanged: every earlier row of the list (apart from
the family name of the 138 scripts35 rows), the git and laptop rules, the criteria, the machines, the cost limits and
the order of work. Section 10 adds `tools/test_duke_copies.py` to the saved files. All the work above ran on the
laptop at low priority, free: no machine, model or paid call.

**Run 1 is run again from the start (run 1c).** Section 7 says errors that are not differences are fixed, and the
affected part is rerun from the start on a new machine; no partial pass counts. Run 1 is launched again on a new machine,
with a new `inputs.tar` built from the commit that holds this amendment, the changed tools, the new list, the code map,
the checkpoint table and the sample. Before that build, the chain is re-run and must give the four values above.
Both runs are reported:
- run 1b, as stopped at the copy check, with its cost (about $0.12 of the $15);
- the total so far, about $0.33 (the ledger's upper bounds give $0.3827).

Run 1c's outputs are read in full before run 2.

*Note from the independent check (Tue 8 Dec 2026, about 4:42 pm ET):* `tools/test_code_check.py` passes 8 of 8 with `A2_DUKE_DIR` set to the Duke records, and 7 with 1 skipped (the Duke manifest test) without it. Every Duke row's kind column is a placeholder ('(from log)'); the machine reads each log's real kind from its config.
