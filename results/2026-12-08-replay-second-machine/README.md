# A2: every game since the 8 Nov evening pass, replayed on a second machine

**Status (Tue 8 Dec 2026, about 10:16 pm ET; a checker's corrections about 10:30 pm ET).**
- **A2 passes: every criterion of the plan holds** (`outputs/compare.md`). All 10,085 listed game logs were replayed.
  Each of the 10,081 logs replayed on the rented machines (all but the 4 laptop files of 10 Nov, which stayed on the
  laptop) gave the same whole-state hash on an Intel machine and on an Arm machine, with the code that played it, and
  every checkpoint the playing machine had logged was matched. Replayed on the laptop with the current code, the 2,118
  model games gave the same hash as the Intel machine with the current code. Every game broken on purpose was caught,
  and all 6,135 re-ask prompts were rebuilt word for word.
- No difference was found, so nothing stops new games (plan section 7).
- Cost: about $1.38 of AWS credit for A2's six machine runs, by the ledger's upper bounds (the plan allowed at most
  about $3.10). No model was called and no key was used.
- Not committed yet. The laptop part's outputs, `outputs/compare.md`, `outputs/break.md` and this README are not yet on
  Drive (see "Not done here").

**Design:** `plan.md` in this folder (sections 5-10, Amendments 1-4). It wins over anything here.

## The question

The paper says every game replays exactly. Three earlier passes showed this for 20,810 games, each with a whole-state
hash on two cluster machines. Games logged after the 8 Nov evening pass were checked only on the machine that played
them, and two older sets (the side-bias test of 4 Nov and the first single games of 1 Nov) were never in any pass.
A2 asks: **does each of these games give the same whole game on a second machine, with the code that played it?**

Words used here (plan section 2):
- **Whole-state hash:** every observation the engine reports, after the reset and after every step, fed into one
  SHA-256 per game. Two replays with the same hash reported the same observations after the reset and after every
  step.
- **Checkpoint:** a value the playing machine wrote into the log during the game (frame, tank positions, score). The
  **checkpoint check** replays the logged answers and compares each checkpoint with the replay. So it compares the
  second machine with the first one.
- **The code that played it:** the Python package and game server that the game's own job used. `code_map.tsv` names
  it for every family, with written evidence for each row (a job script, a job log, a README), never a replay result.
- **Tiers:** A, behind a result; R, kept as a record but not counted; P, practice games played by stand-ins (free fake
  players) before a paid batch.

## What was replayed

The list (`game_list.tsv`, built by the scripts in `tools/`, fingerprinted in plan section 3.3 and Amendment 4) holds
**10,085 game logs**: 8,723 in tier A, 185 in tier R and 1,177 in tier P. 5,760 come from git, 4,321 from the Duke
archive and 4 from the laptop.
- Four pairs of Duke logs have the same bytes. Both logs of each pair stay listed and were replayed. So the list holds
  4 fewer distinct contents than it has logs (8,719 distinct in tier A).
- 2,118 of the git logs were played by models (2,094 in tier A, 24 in tier R).
- The 4 laptop files of 10 Nov are two launcher starts that stopped at a credit error before any turn, and two games
  that another person played. None is behind a result. They never left the laptop, and no file names that person.
- The per-family list is in plan section 3.2 (with Amendment 4's changes) and in the per-family line of
  `outputs/compare.md`.

**Not in the list:** the 20,810 games of the earlier passes; older logs behind no result; two kinds of result with no
game log of their own (the 14 Nov branch games and the 10 Nov moments); and every December game (plan section 3.4).

## Machines and runs

| Run | Machine | When (Tue 8 Dec, ET) | What it did | Outcome | Cost, ledger upper bound (rounded) |
|---|---|---|---|---|---|
| Run 1 | c7i.4xlarge, Intel Xeon Platinum 8488C, us-east-1a | 3:10-3:16 pm | code check | stopped before any replay: code36's commit text was expected wrong (Amendment 3) | $0.17 |
| Run 1b | the same type, us-east-1a | 3:59-4:05 pm | code check, Duke checks | stopped before any replay: 70 Duke logs equalled neither a listed log nor a git log (Amendment 4) | $0.13 |
| Run 1c | the same type, us-east-1a | 4:49-4:55 pm | code check, Duke checks, pass 1 on a sample of 50 games (61 replays) | PASS | $0.15 |
| Run 2 | the same type, us-east-1a | 8:05-8:37 pm | the rest of pass 1 (10,055 replays), the current code (10,081), the breaks, the re-render | PASS | $0.46 |
| Arm test | c7g.4xlarge, AWS Graviton3 (Arm), us-east-1a | 8:51-9:16 pm | build, bundle hashes, tests, fixture replays, compared with the Intel test of 1:23-1:29 am | PASS | $0.25 |
| Run 3 | c7g.4xlarge (Arm), us-east-1b | 9:29-9:45 pm | pass 2 (10,116 replays) | PASS | $0.23 |
| Laptop | Apple M4 Pro, macOS 15.7.3 | about 10:00-10:08 pm | the 2,118 model games with the current code; the 4 laptop files | PASS | free |

- **Pass 1 ran on Intel x86-64 and pass 2 on Arm** (the author's "Yes, Arm", Amendment 1). Each game was also checked
  against the checkpoints of the machine that played it: AMD EPYC nodes on Duke, the Apple M4 Pro laptop, or AMD-based
  AWS machines of 17 and 18 Nov.
- Runs 1c, 2 and 3 ran Amazon Linux 2023, Python 3.12.16, Node 22.22.1 and the tools of commit d8372a5. The list
  (SHA-256 `d0ef5bae...`) and the code map (`47a7817b...`) are those of Amendment 4, unchanged since.
- **Code:** 26 codes played the machine games: Duke folders, git commits with a server kept from Duke, and git
  commits built on the machine. code24 also replayed the 35 games of 1 Nov beside their own commits (plan section 4).
  The current code is commit b992566. The code check ran in runs 1c, 2 and 3 and passed all 28 codes each time (the 26,
  code24 and the current code). Every
  engine bundle built on a machine, Intel or Arm, was byte for byte the laptop's build of the same commit. The 566
  code files and servers were the same in all three runs.
- Runs 1 and 1b stopped before any replay. Their causes were fixed by Amendments 3 and 4, written from evidence found
  apart from any replay, and run 1 was run again from the start each time (plan section 7).
- Run 3 ran on a fresh machine in another zone, after run 2's machine was terminated.

## The pass criterion and its outcome

From `outputs/compare.md` (plan section 6, with Amendments 2-4). "Replays" counts 10,081 logs with the code that
played them plus the 35 code24 replays of the 1 Nov games.

| # | Criterion | Outcome | Counts |
|---|---|---|---|
| 1 | every game in both passes, same bytes | PASS | 10,116 replays in each pass, and the 4 laptop files twice; 0 missing, 0 with other bytes, 0 rows of another code |
| 2 | 0 errors | PASS | 0 errors (the longest replay took 7.4 s, against a limit of 600 s) |
| 3 | 0 checkpoint differences, with the code that played each game | PASS | 0 differences; 0 replays that compared fewer checkpoints than the log holds (about 910,000 checkpoints compared in each pass) |
| 4 | 0 differences between the passes | PASS | 0 games differ: all 10,116 replays have the same whole-state hash on Intel and on Arm |
| 5 | the laptop equals run 2's current code on the 2,118 model games | PASS | 2,118 of 2,118 the same; both rows of each game read the listed bytes |
| 6 | every broken game caught, plain replays agree | PASS | one log of each family and kind of game (a family-kind pair) broken on purpose: 62 pairs, 63 logs, 70 breaks; all caught by the whole-state hash |
| 7 | re-ask prompts rebuilt byte for byte | PASS | 6,135 of 6,135 prompts (4,210 Haiku, 1,925 Luna) and 5 system-text records, with the code that made them; version A and the system texts also with the current code |
| 8 | every Duke copy accounted for | PASS | 9,612 files: 6,758 equal a git log, 2,854 are in the list, 0 match nothing |
| | (the project rule, reported apart) the current code verifies every listed log | PASS | 10,085 replays; 0 failing, 0 missing |

The compare tool also proved it can fail: in copies of the data it planted a changed hash, a missing game, a skipped
checkpoint, a row of another code and a laptop row with other bytes, and each was flagged.

## Descriptive notes

These come from the independent readers of runs 2 and 3, and from a recount of the rows. None changes a criterion.
`outputs/compare.md` gives them in full.
- **Breaks.** Run 2 broke 61 logs in 60 family-kind pairs; the 1 Nov pair has two logs, because its first log has no
  turn. The laptop broke 2 more, so 63 logs in all. The 7 broken logs with a bullet limit were also given one bullet
  more, which makes 70 breaks. The whole-state hash caught all 70; the checkpoint check alone caught 35. In 14 logs no
  answer fired at all, so moving the variation or the map broke them: 12 stand-in practice logs, the 1 Nov log with no
  turn and a launcher start.
- **The 1 Nov games under the current code.** All 35 give a different whole-state hash under the current code than
  under their own commits, with the same steps, frames, end status and checkpoints. code24 gives the current code's
  hash for all 35. The readers traced this to the engine's observation code: `env/src/env.ts` and
  `env/src/perception.ts` changed between 96182d4 (1 Nov, the newest of these games' own commits) and b52a08c (code24,
  5 Nov). The commit within that range that causes it is not pinned.
  The plan treats this comparison as descriptive (section 5.3). All 35 verify with 0 checkpoint differences under both
  codes.
- **Logs with no checkpoint.** Three logs have no turn, so the checkpoint check has nothing to compare. One is in tier
  A: the 1 Nov game that stopped at an error before its first turn (only its opening state is hashed). For it, A2
  shows only that the Intel and Arm machines agree. The other two are the launcher starts of 10 Nov (tier R), which
  two runs on the laptop agree on.
- **Logs that stop mid-game.** 22 tier R logs stop mid-game, with no closing summary (20 Luna games lost to the key
  and 2 screen test logs). They replay up to their last turn, and every checkpoint they hold was matched. Every
  tier A log ends with its game's closing summary (the 1 Nov log above has one too, though its game stopped at an error
  before its first turn).
- **Count "the same state on two machines" in logs.** The 10,081 logs replayed on the machines hold 10,077 distinct
  contents and 8,367 distinct whole states. Logs with different bytes can hold the same game: 2,343 logs fall into 629
  groups that share one whole state, each group on one map and variation, almost all with no model.
- **Run 3's own VERDICT counts only its rows.** It does not compare the two passes. The claim of criterion 4 rests on
  the compare tool, which run 3's independent reader recomputed.
- **The laptop's Node.** The laptop part took Node from the laptop's path (24.11.0 when checked after the run; its log
  does not record the version). The machines ran 22.22.1. The game servers were the builds listed in the machines'
  inputs (b992566's was also built on every machine; no machine built d4f2c3b).

## What the paper may now say

Plan section 6, with Amendment 4's count, gives the claim: "Every one of the N game logs behind our results, including
the 8,723 checked here, replays exactly, with the same whole state on two machines; the logs with no recorded checkpoint
(listed) are checked only between those two machines." The listed log is the 1 Nov game with no turn. The paper also
says that two kinds of result (the 14 Nov branch games and the 10 Nov moments) have no game log.

Since 8 Dec this wording is too broad: A3a's test and A3b put December games behind results, and A2 does not cover
them. Until the addendum of plan section 11 runs, the paper must say "logged before 1 Dec", or name those games as not
yet checked on a second machine.

**N is not computed here.** The plan defines it as 20,810 + 8,723, less any games of the earlier passes that are not
behind a result, so it is at most 29,533. It counts no December game. Working it out needs a tier for each game of the
three earlier passes.

## Cost

AWS credit, at list price, from `outputs/cost.md`. A2's six machine runs came to about $1.38 by the shared ledger's
upper bounds, well under the plan's limit for A2 (about $3.10). Everything run under the author's $15 so far comes to
$3.10 in all (A2 $1.38, A3b $1.63, the 8 Dec test $0.08); that it equals A2's limit is a coincidence. The Arm test
cost about $0.19 more than planned, because its machine waited 19 minutes for its upload links after the job had ended. No timer stopped any run. After every run the machine
was terminated, nothing was left behind (disk, key pair, security group or link tag), and the S3 work objects were
deleted by version id.

## Limits

- **One game, our own code.** A2 shows that this engine replays exactly on these machines. It says nothing about other
  benchmarks.
- **One tier A log has no checkpoint** (above). Its check is between two machines only.
- **The laptop comparison uses the current code,** not each game's own code: the old code copies live only in the
  2.16 GB Duke archive, which does not come to the laptop (plan section 5.3).
- **The focus-fire team's 2-map check (one tier R log):** no record gives its exact command, so its code is the
  folder it ran in (Amendment 4). It replays with 0 differences under that code.
- **December games are not in the list.** A3a's test, A3b, A3c, A9 and the partial-view games need the addendum of plan
  section 11.

## Not done here (owed by the main session)

- **The commit:** this README; `outputs/compare.md` and `outputs/break.md`; `outputs/laptop/` (`laptop.jsonl`,
  `laptop_files.jsonl`, `laptop_models.jsonl`, `laptop_breaks.jsonl`, `laptop_part.log`); the A2 row of
  `docs/results_catalog.md` and the block VI.115 of `paper/draft.md` (both written, not committed).
- **The Drive copy** of the same files, checked with `rclone check --one-way`. Drive already holds `outputs/cost.md`
  and every machine run's folder, each checked after its run.
- **An independent read** of the laptop part and of `outputs/compare.md` (runs 2 and 3 had one each).
- **N** for the paper's claim (above).
- **The addendum for December games** (plan section 11). Until it runs, the claim says "logged before 1 Dec" (above).
- **Optional:** pin the commit behind the 1 Nov hash change by replaying one 1 Nov game at each `env/src` commit from
  96182d4 to b52a08c (free, on the laptop).
- **`docs/paper_plan.md` and `docs/status.md`:** the A2 row still reads as not run.
- **Tell the author** the result.

## Files

- `plan.md`: the pre-registration, with Amendments 1-4.
- `game_list.tsv`, `code_map.tsv`, `checkpoints.tsv`: the list, the code for every game, and the checkpoint counts.
- `tools/`: the list scripts (`run_chain.sh`, `scan.py`, `added.py`, `cover.py`, `duke_scan.py`, `duke_only.py`,
  `laptop_scan.py`, `build_list.py`, `code_map.py`), the replay and check tools (`a2common.py`, `full_state.py`,
  `replay_code.py`, `break_check.py`, `code_check.py`, `duke_copies.py`, `duke_counts.py`, `rerender.py`,
  `input_lists.py`, `plan_pass.py`, `laptop_replay.py`), the comparison `compare_runs.py`, and the tests
  `test_code_check.py` and `test_duke_copies.py`.
- `jobs/`: `build_inputs_a2.sh`, `job_lib.sh`, `job_run1.sh`, `job_run2.sh`, `job_run3.sh`, `laptop_part.sh`, and run
  1's sample `sample_run1.tsv`.
- `outputs/compare.md`: the pass criterion, with the notes added by hand. `outputs/break.md`: every break.
- `outputs/cost.md`: each machine's times and cost, its clean-up, and the shared ledger.
- `outputs/run1/`, `run1b/`, `run1c/`, `run2/`, `run3/`, `arm-test-1/`, `aws-test-1/`, one folder per machine:
  `out.tar.gz` (everything the machine uploaded), `log.txt` (its progress lines), `console_bcb_lines.txt` (what each
  watch saw) and `out/` (the archive unpacked). The rows are in `out/job/`: `pass1-run1.jsonl.xz` (run 1c),
  `pass1-run2.jsonl.xz`, `current.jsonl.xz`, `breaks.jsonl`, `rerender.json` and `rerender.md` (run 2), and
  `pass2.jsonl.xz` (run 3); also `code_check.md`, `code_hashes.tsv`, `duke_counts.tsv`, `VERDICT` and `timings.tsv`,
  and in run 1c `duke_copies.md`, `.json` and `.tsv`.
- `outputs/laptop/`: `laptop.jsonl` (all 2,130 laptop rows), made of `laptop_files.jsonl` (the 4 laptop files) and
  `laptop_models.jsonl` (the 2,118 model games); `laptop_breaks.jsonl`; `laptop_part.log`.

**Where they are kept.**
- **Git:** everything above. The machine folders' `out/` files are small and tracked.
- **Drive:** `remote:battle-city-bench-archive-2026-11/results/2026-12-08-replay-second-machine/outputs/` holds
  `cost.md` and every machine run's folder. The files of the laptop part, the comparison and this README are owed.
- **Not kept here:** the Duke archive (2.16 GB) stays on Drive and in S3 (`duke-cluster/final-2026-11-21/`); the
  machines read it in place.

**How to rerun the comparison** (free, about 2 s; from this folder): the command in the notes of `outputs/compare.md`.
It rewrites the tool's part of `compare.md`, so the notes added by hand must be added again.
