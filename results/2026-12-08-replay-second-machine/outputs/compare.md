# A2: the pass criterion (plan section 6)

Games in the list compared: 10085 (all). Pass 1 rows 10116, pass 2 rows 10116, current-code rows 10081, laptop rows 2130, break rows 63.

| Criterion | Result | Numbers |
|---|---|---|
| 1. every game in both passes, same bytes | PASS | 10116 replays a pass + 4 laptop files twice; missing 0, bytes differ 0, not the listed bytes 0, rows of another code or game (not counted) 0 |
| 2. 0 errors | PASS | 0 errors |
| 3. 0 checkpoint differences (code that played each game) | PASS | 0 games with a difference; 0 replays that compared fewer checkpoints than the log holds |
| 4. 0 differences between passes | PASS | 0 games differ |
| 5. laptop = run 2's current code on the 2,118 model games | PASS | 2118 model games (2,118 expected); 0 differ or are missing |
| 6. every broken game caught, plain replays agree | PASS | 62 family-kind pairs, 70 breaks; failing or missing 0; the checkpoint check alone caught 35 of 70 |
| 7. re-ask prompts re-rendered byte for byte | PASS | 6135 prompts (6,135 planned), 5 system records |
| 8. every Duke copy accounted for | PASS | 9182 logs after the cut + 430 archive members; {'equals a git log': 6758, 'in the list': 2854} |
| (project rule) current code verifies every log | PASS | 10085 replays; failing 0, missing 0 |

Duplicate rows: none.
Self-test of this tool: planted difference flagged: yes; missing game flagged: yes; row of another code flagged: yes; checkpoint skipped flagged: yes; laptop row with other bytes flagged: yes.

- 1 Nov games with code24 beside their own commit: 35; replay only with the later code (code24): 0 []
- code24 rows (not counted) with an error, a checkpoint difference or a checkpoint not compared: 0 []
- Current code against pass 1, whole-state hash (family: same / different): Luna games lost to the key (partial): 24 / 0; Luna practice (stand-ins): 4 / 0; P-variant coordination reward, script teams: 700 / 0; P-variant coordination reward, search teams: 315 / 0; P-variant screen games: 224 / 0; P-variant screen test batches: 59 / 0; S1 hints off and T1 bullets, models: 278 / 0; S1 hints off and T1 bullets, models (final list): 276 / 0; S1 stronger scripts (hunt ladder): 1050 / 0; S3 duels, free-for-all, one against two, Opus bullets (models): 834 / 0; S3 side-bias test, scripts (4 Nov; never hashed): 1470 / 0; S4 Haiku pairs, variations 7-8: 70 / 0; S4 Luna pairs: 105 / 0; S4 careful-script team: 35 / 0; S4 focus-fire script team, 2-map check: 1 / 0; S4 guard and focus-fire script teams: 70 / 0; S4 heeding and split script teams: 70 / 0; S4 heeding scripts, variations 7-8: 70 / 0; S4 hold-fire first run (set aside): 91 / 0; S4 hold-fire sample games: 2 / 0; S4 hold-fire search teams: 315 / 0; S4 one Haiku for both tanks: 105 / 0; S4 search calibration (variation 1): 101 / 0; S4 search teams, 2-map check: 4 / 0; S4 search teams, stronger search: 210 / 0; S4 search teams, weaker search: 210 / 0; S5 Luna talk: 35 / 0; S5 talk replication, Haiku pairs: 70 / 0; S5 talk test, Haiku pairs: 70 / 0; T1 bullet-aware scripts: 420 / 0; T1 bullets, models (8 Nov evening): 48 / 0; T1 new rules, scripts: 1162 / 0; T1 scripts on all 35 maps (scripts35 job): 207 / 0; T1 standing-still rule, count only, models: 84 / 0; T1 standing-still rule, models: 84 / 0; final list practice (stand-ins): 284 / 0; first single games before the freeze (1 Nov, models): 0 / 35; one-Haiku practice (stand-ins): 2 / 0; standing-still count practice (stand-ins): 168 / 0; standing-still practice (stand-ins): 91 / 0; talk practice (stand-ins): 4 / 0; talk replication dry run (stand-ins): 4 / 0; two questions practice (stand-ins): 620 / 0
- Logs with no checkpoint to compare (only the two machines agree on them): 1 ['git|results/2026-11-09-appendix-topics/logs/first-single-games.tar.xz|20261101T015328Z_anthropic-claude-haiku-5-5_turn_stage1_seed0.jsonl']
- Current-code replays that compared fewer checkpoints than the log holds (in the project-rule check): 0 []
- Broken logs where no fire press changed the game, so the variation or the map move broke them ("no effective fire found", plan 5.4): 14 of 63; no answer fired: 14; every press tried did nothing: 0 (break.md lists them)
- Git logs whose kind read here differs from the list's: 0 []
- Code files and servers, the same in every run: yes (566 files; runs compared: 3)

**A2 PASSES: every criterion holds.**

## Notes added by hand (Tue 8 Dec 2026, about 10:15 pm ET)

Everything above this heading is the tool's output. It was written by this command, run once from the results folder
at `nice -n 10` (1.7 s; exit 0), with the tools, list and code map of commit d8372a5, the commit the machines ran:

```
python3 -I tools/compare_runs.py --list game_list.tsv --codes code_map.tsv \
  --pass1 outputs/run1c/out/job/pass1-run1.jsonl.xz outputs/run2/out/job/pass1-run2.jsonl.xz \
  --pass2 outputs/run3/out/job/pass2.jsonl.xz --current outputs/run2/out/job/current.jsonl.xz \
  --laptop outputs/laptop/laptop.jsonl --breaks outputs/run2/out/job/breaks.jsonl outputs/laptop/laptop_breaks.jsonl \
  --rerender outputs/run2/out/job/rerender.json --duke-copies outputs/run1c/out/job/duke_copies.json \
  --code-hashes outputs/run1c/out/job/code_hashes.tsv outputs/run2/out/job/code_hashes.tsv \
  outputs/run3/out/job/code_hashes.tsv --out outputs/compare.md
```

It also wrote `break.md` beside this file. The notes below are descriptive. They come from the independent readers of
runs 2 and 3, and from a recount of the rows made for this note. None of them changes a criterion.

**Where each criterion's inputs come from.** Pass 1 is run 1c's sample (61 replays, Intel) plus run 2's rest (10,055,
Intel). Pass 2 is run 3 (10,116, Arm). The current code is run 2's current-code run (10,081). The laptop rows are the
laptop part (2,118 model games with the current code; the 4 laptop files twice with d4f2c3b and once with the current
code). Criterion 6 uses run 2's breaks and the laptop's. Criterion 7 uses run 2's re-render. Criterion 8 uses run 1c's
Duke copy check (with Amendment 4's stricter rules). The code check ran in runs 1c, 2 and 3 (28 of 28 codes each time),
and the Duke count of 4,321 logs, 0 problems, ran in all three.

**Breaks (criterion 6).**
- Run 2 broke 61 logs in 60 family-kind pairs. The 1 Nov pair (turn mode, a model, one tank, v1.2) has two logs,
  because its first log has no turn (Amendment 2). Run 2's own job line says "61 family-kind pairs"; that number
  counted logs.
- The laptop broke 2 more logs in 2 more pairs: a launcher start, by moving the map, and one game of the other person,
  by turning off a fire press. So the tool counts 62 pairs, 63 logs and 70 breaks.
- 14 logs needed "no effective fire found": 12 stand-in practice logs in which no answer fired, the 1 Nov log with no
  turn (broken by moving the map) and the laptop's launcher start (also the map). The whole-state hash caught every one.
- The whole-state hash caught all 70 breaks. The checkpoint check alone caught 35 of them: 35 of run 2's 68 and neither
  of the laptop's 2.

**The 35 games of 1 Nov under the current code.** All 35 give a different whole-state hash under the current code than
under their own commits. Their steps, frames, end status and checkpoints compared are the same for all 35. code24 gives
the same hash as the current code for all 35. The readers traced the difference to the engine's observation code:
`env/src/env.ts` and `env/src/perception.ts` changed between 96182d4 (1 Nov, the newest of these games' own commits)
and b52a08c (code24, 5 Nov). Of the game server's sources, only `env/src` changed in that range (also `server.ts`,
`versus.ts` and `versus-view.ts`); `battle-city/` is unchanged. The commit within the range that causes it is not
pinned. Plan section 5.3 treats this comparison as descriptive. Both the current code and each game's own commit verify
all 35 with 0 checkpoint differences.

**Logs with no checkpoint.** The tool's list names 1 log, by the count the check compared (Amendment 2): the 1 Nov game
that stopped at an error before its first turn (0 turns, 0 checkpoints in the log, 0 compared, 1 step hashed: its
opening state). It is in tier A. The tool's list covers only the machines' rows. The 2 launcher starts of 10 Nov (tier
R, replayed only on the laptop) also have no turn. For these 3 logs A2 shows only that two replays agree: the Intel
and Arm machines for the 1 Nov log, and two runs on the laptop for the launcher starts.

**Same state on two machines (criterion 4), counted in logs.** All 10,116 replays have the same whole-state hash on
Intel and on Arm: 10,081 logs with the code that played them, and the 35 code24 replays of the 1 Nov games. Count this
in logs, not in distinct games:
- the 10,081 machine logs hold 10,077 distinct contents (4 pairs of listed Duke logs share their bytes; Amendment 4);
- they hold 8,367 distinct whole states. Logs with different bytes can hold the same game: 2,343 logs fall into 629
  groups with one whole-state hash, each group on one map and variation. 2,319 of these logs have no model (scripts
  and stand-ins, many of them the same game played in more than one job); 24 are model duels of 11 or 13 steps.
- Tier A: 8,723 listed logs, 8,719 distinct contents, 8,101 distinct whole states.

**What each run's own VERDICT checks.** Run 3's VERDICT is PASS when every step succeeded and pass 2 has the expected
number of rows (10,116). The errors, checkpoint differences, uncompared checkpoints and byte mismatches it prints (all
0) do not change it, and it does not compare the two passes. So the claim that every log replayed on the machines has
the same whole state on Intel and on Arm rests on this tool's criterion 4, and on run 3's independent reader, who
recomputed it.

**The laptop part (criterion 5 and the 4 laptop files).** Run on 8 Dec, about 10:00-10:08 pm ET, on the laptop (Apple
M4 Pro, macOS 15.7.3), at `nice -n 10`, in three batches, with the servers of b992566 and d4f2c3b built there and
equal to the builds listed in the machines' inputs: `e5e82c08...`, which every machine also built for b992566, and
`4596c5ac...`, the same server as the Duke folders' (no machine built d4f2c3b). Node came from the laptop's own path
(24.11.0 when checked after the run; the part's log does not record it); the machines ran Node 22.22.1.
- The 2,118 model games (2,094 in tier A, 24 in tier R): every whole-state hash equals run 2's current-code hash;
  154,147 checkpoints compared, 0 errors, 0 differences.
- The 4 laptop files, twice with d4f2c3b: the same hash both times, 0 errors, 0 checkpoint differences. None is behind
  a result. The other person's two games never left the laptop, and no row names them.
- The name check: the other person's name, read in memory only, occurs in none of the laptop part's 5 output files.
