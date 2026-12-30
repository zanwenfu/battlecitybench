# A2 machine time and cost (plan section 9)

Every machine run under the author's $15 of AWS credit (yes of 8 Dec 2026, about 12:20 am ET; A2's three runs and the Arm
test, yes of about 2:25 am ET, "Yes, Arm"), at list price. Prices: AWS's public price file, on-demand Linux, us-east-1,
published 2026-12-07T19:42:34Z (`aws_pkg/prices/`): c7i.4xlarge $0.714 an hour, c7g.4xlarge $0.58 an hour. gp3 disk
$0.08 a GB-month; public IPv4 address $0.005 an hour; reading from S3 Glacier Instant Retrieval $0.03 a GB.

## Ledger before run 1 (written Tue 8 Dec 2026, 7:55 am ET)

| Run | Machine | Time | Cost at list price |
|---|---|---|---|
| aws-test-1 (the 10-minute test) | c7i.4xlarge, 16 GB disk | 1:23:38-1:29:20 am ET, about 6 min (5.7-6.6) | about $0.07 (bounds $0.068-0.079), plus under $0.001 for address and disk |
| **Sum so far** | | | **about $0.08** |

No other machine has run under the $15 (no Arm test, no A3b run). Read-only preflight at 7:54 am ET: no project machine
in any state, no project disk, key pair or security group, no link tag on any resource, no object or old version under
`work/`.

## Run 1's most it can cost (checked before launch)

- Machine: c7i.4xlarge, hard stop 30 min, forced power-off 3 min later: at most 33 min x $0.714 an hour = $0.393.
- Disk: 40 GB gp3 for at most 33 min: $0.003. Public address: $0.003.
- The Duke archive read once from Glacier Instant Retrieval: 2.16 GB x $0.03 = $0.065. Transfer from S3 to EC2 in the
  same region: free. inputs.tar (247 MB) in the STANDARD class for under an hour: under $0.001.
- **At most about $0.46.** With the test, at most about $0.54 under the $15. The launch may go ahead.

## Run 1: not launched (Tue 8 Dec 2026, 8:00 am ET)

The launch call was refused by the session's permission system before it ran. No machine, disk or tag was created.
- Machine time for run 1: **0 minutes, $0.** The Duke archive was not read (its link was never used): $0.
- S3: `inputs.tar` (247,446,016 bytes, SHA-256 46692fac..., ETag equal to its MD5) was uploaded at 7:55-7:59 am ET to
  `work/2026-12-08/a2-run1/` in the STANDARD class and is kept for the launch. It costs well under $0.001 a day. The
  user-data object, which held the two download links, was deleted by its version id at about 8:01 am ET.
- **Sum under the $15 so far: about $0.08** (the 8 Dec test only).

## Run 1: ran (Tue 8 Dec 2026, 3:10-3:16 pm ET)

Launched by the main session at 3:10:21 pm ET (20:10:21 UTC; the author's "Launch it here" in chat): i-0f1ad8291945e5cae,
c7i.4xlarge, us-east-1a, 40 GB disk, hard stop 30 minutes, job limit 12 minutes. Its outputs are in `run1/`.
- **Times (ET).** START line 3:10:32 pm; setup done and job started 3:11:27 pm; the job stopped itself at 3:12:38 pm
  (VERDICT FAIL: the code check found 1 mismatch, so no later step ran; see `run1/out/job/code_check.md`) and printed
  READY-FOR-UPLOAD; upload links handed over through the tags at about 3:15:30 pm; the machine read them and uploaded
  at 3:15:39 pm; it powered off at about 3:15:47 pm ET (kernel "Power down" at 321.05 s of uptime; uptime 313.45 s was
  20:15:39 UTC). The first watch that showed it `terminated` ran at about 3:18:55 pm ET.
- **Machine time:** 5 min 26 s (3:10:21 to about 3:15:47 pm ET), at most 8.6 min if billing ran until the terminated
  state was seen. At $0.714 an hour ($0.0119 a minute): **about $0.065** (bounds $0.065-0.102).
- Disk: 40 GB gp3 for about 5.5 min: $0.0004. Public address: $0.0005.
- The Duke archive, read once in full from Glacier Instant Retrieval (the job checked its size and MD5): 2.16 GB x
  $0.03 = **$0.065**.
- S3: `inputs.tar` (247 MB, STANDARD) kept from 7:55 am to the clean-up below, the two 41-byte placeholders, the
  outputs (13,175 bytes) and log (2,497 bytes), and the relay's tags object (deleted by the relay at once): well under
  $0.001.
- **Run 1 in all: about $0.13** (bounds $0.13-0.17). The 30-minute timer's full cost ($0.46) was not reached.
- Not recorded in a shared ledger: the package has no `ledger/` folder, so this file is the record.

**Sum under the $15 so far: about $0.21** (the 8 Dec test, about $0.08, and run 1, about $0.13).

**Clean-up after run 1 (Tue 8 Dec 2026, about 3:22 pm ET).** The machine is terminated; no project disk, key pair, security
group or link tag is left (names only were read). The outputs are in `run1/` (`out.tar.gz` SHA-256 equal to the
READY line's `29a96d4a...00b`) and on Drive (`rclone check --one-way`: 0 differences, 20 files). Then the 5 object
versions under `work/2026-12-08/a2-run1/` (`inputs.tar`, `out.tar.gz` and `log.txt` with their two 41-byte
placeholders) were deleted by version id, with no error; `work/` is empty. The laptop keeps its copy of
`inputs.tar` (SHA-256 `46692fac...`) in the session's scratchpad.

## Run 1b: ran (Tue 8 Dec 2026, 3:59-4:05 pm ET)

Run 1 again from the start after Amendment 3. Launched by the main session at 3:59:54 pm ET (20:59:54 UTC; the author's
"Launch it here" in chat): i-0cc0534cd46e9f067, c7i.4xlarge, us-east-1a, 40 GB disk, hard stop 30 minutes, job limit 12
minutes, inputs from commit bd0106d. Its outputs are in `run1b/` (`log.txt` holds the machine's BCB lines up to the
upload; `out/job.log` the job's lines).
- **Times (ET).** START line 4:00:03 pm; setup done and job started 4:01:03 pm; the job stopped itself at 4:02:32 pm
  (VERDICT FAIL: the code check passed, 28 codes; the Duke counts passed, 4,251 logs, 0 problems; the Duke copy check
  found 70 unmatched files, so pass 1's sample did not run; see `run1b/out/job/duke_copies.md`) and printed
  READY-FOR-UPLOAD; upload links handed over through the tags at about 4:04:00 pm (the relay saw `out.tar.gz` in S3 at
  the READY size after 12 s and deleted all 13 tags; none left); the machine read them and uploaded at 4:04:13 pm ET. It
  shut itself down (state reason: instance-initiated shutdown); the first watch that showed it `terminated` ran at
  about 4:05:15 pm ET. The console was already empty then, so the power-off second was not seen.
- **Machine time:** about 4.5 min (3:59:54 to about 4:04:20 pm ET, the upload plus the few seconds run 1 needed to power
  off), at most 5 min 21 s (to the terminated watch). At $0.714 an hour ($0.0119 a minute): **about $0.053** (bounds
  $0.053-0.064).
- Disk: 40 GB gp3 for about 5 min: $0.0004. Public address: $0.0004.
- The Duke archive, read once in full from Glacier Instant Retrieval (the job checked its size and MD5): **$0.065**.
- S3: `inputs.tar` (247 MB, STANDARD) for about 15 min, the two 46-byte placeholders, the outputs (739,478 bytes) and log
  (2,476 bytes), and the relay's tags object (deleted by the relay at once): well under $0.001.
- **Run 1b in all: about $0.12** (bounds $0.12-0.13). The 30-minute timer's full cost ($0.46) was not reached.
- Recorded in the shared ledger (`aws_pkg/ledger/ledger.tsv`) at about 4:07 pm ET, with run 1's row added after the fact; the
  ledger counts each machine to the first watch that showed it terminated (upper bounds): test $0.0809, run 1 $0.1703,
  run 1b $0.1315, **$0.3827 in all of the $15**.

**Sum under the $15 so far: about $0.33** (the 8 Dec test, about $0.08; run 1, about $0.13; run 1b, about $0.12); at most
$0.38 by the ledger's upper bounds.

**Clean-up after run 1b (Tue 8 Dec 2026, about 4:05-4:07 pm ET).** The machine is terminated; no project disk, key pair,
security group or link tag is left (names only were read). The outputs are in `run1b/` (`out.tar.gz` SHA-256 equal to the
READY line's `7cd6ed80...936`) and on Drive (`rclone check --one-way`: 0 differences). Then the 5 object versions under
`work/2026-12-08/a2-run1b/` (`inputs.tar`, `out.tar.gz` and `log.txt` with their two 46-byte placeholders) were deleted
by version id, with no error; `work/` is empty.

## Run 1c: ran (Tue 8 Dec 2026, 4:49-4:55 pm ET)

Run 1 again from the start after Amendment 4. Launched by the main session at 4:49:18 pm ET (21:49:18 UTC; the author's
"Launch it here" in chat): i-090ffe7d99e846679, c7i.4xlarge, us-east-1a, 40 GB disk, hard stop 30 minutes, job limit 12
minutes, inputs from commit d8372a5. Its outputs are in `run1c/` (`log.txt` holds the machine's BCB lines up to the
upload; `out/job.log` the job's lines; `console_bcb_lines.txt` what each watch saw).
- **Times (ET).** START line 4:49:28 pm; setup done and job started 4:50:27 pm; the job ended at 4:52:07 pm with
  **VERDICT PASS** (code check PASS, 28 codes; Duke counts 4,321 logs, 0 problems; Duke copy check PASS, 9,612 files =
  6,758 equal a git log + 2,854 in the list, 0 unmatched, all 4,321 listed Duke logs read; pass 1's sample 61 of 61
  replays, 0 errors, 0 checkpoint differences; see `run1c/out/job/`) and printed READY-FOR-UPLOAD; upload links handed
  over through the tags at about 4:54:10 pm (the relay saw `out.tar.gz` in S3 at the READY size after 12 s and deleted
  all 13 tags; none left); the machine read them and uploaded at 4:54:23 pm ET. The first watch that showed it
  `terminated` ran at about 4:55:45 pm ET. The console was already empty then, so the power-off second was not seen.
- **Machine time:** about 5.2 min (4:49:18 to about 4:54:30 pm ET, the upload plus the few seconds run 1 needed to power
  off), at most 6.5 min (to the terminated watch, 4:55:50 pm ET in the ledger). At $0.714 an hour ($0.0119 a minute):
  **about $0.062** (bounds $0.062-0.078).
- Disk: 40 GB gp3 for about 6 min: $0.0004. Public address: $0.0005.
- The Duke archive, read once in full from Glacier Instant Retrieval (the job checked its size and MD5): **$0.065**.
- S3: `inputs.tar` (STANDARD) for under an hour, the two 45-byte placeholders, the outputs (752,402 bytes) and log
  (2,440 bytes), and the relay's tags object (deleted by the relay at once): well under $0.001.
- **Run 1c in all: about $0.13** (bounds $0.13-0.15). The 30-minute timer's full cost ($0.46) was not reached.
- Recorded in the shared ledger (`aws_pkg/ledger/ledger.tsv`) at 4:56 pm ET (upper bound to the terminated watch):
  run 1c $0.1458; test $0.0809, run 1 $0.1703, run 1b $0.1315; **$0.5284 in all of the $15** (A2 $0.4476).

**Sum under the $15 so far: about $0.46** (the 8 Dec test, about $0.08; run 1, about $0.13; run 1b, about $0.12; run 1c,
about $0.13); at most $0.53 by the ledger's upper bounds.

**Clean-up after run 1c (Tue 8 Dec 2026, about 4:55-4:58 pm ET).** The machine is terminated; no project disk, key pair,
security group or link tag is left (names only were read). The outputs are in `run1c/` (`out.tar.gz` SHA-256 equal to the
READY line's `d322a4c5...cf3f`) and on Drive (`rclone check --one-way`: 0 differences). Then the 5 object versions under
`work/2026-12-08/a2-run1c/` (`inputs.tar`, `out.tar.gz` and `log.txt` with their two 45-byte placeholders) were deleted
by version id, with no error; `work/` is empty (no version, no delete marker).

## Run 2: ran (Tue 8 Dec 2026, 8:05-8:37 pm ET)

Launched by the main session at 8:05:36 pm ET (01:05:36 UTC 9 Dec; the author's "Yes, Arm" for A2's three machine runs and
their request to launch from the main session): i-07cd3f61559f66061, c7i.4xlarge, us-east-1a, 40 GB disk, hard stop 120
minutes, job limit 102 minutes, upload window 10 minutes, inputs of run 1c (commit d8372a5). Its outputs are in `run2/`
(`log.txt` holds the machine's BCB lines up to the upload; `out/job.log` the job's lines; `console_bcb_lines.txt` what
each watch saw).
- **Times (ET).** START line 8:05:47 pm; setup done and job started 8:06:44 pm; the code check (28 codes, PASS) and the
  Duke count (4,321 logs, 0 problems) again; the rest of pass 1 8:08:06-8:20:29 pm (743 s); the current-code run
  8:20:29-8:32:49 pm (740 s); the breaks 8:32:49-8:34:06 pm (77 s); the re-render 8:34:06-8:34:30 pm (24 s). The job
  ended at 8:34:33 pm with **VERDICT PASS** (rest of pass 1: 10,055 of 10,055 replays, 0 errors, 0 checkpoint
  differences, 0 checkpoints not compared, 0 logs with bytes not as listed; current code: 10,081 of 10,081, the same
  four zeros; breaks: 61 family-kind pairs, 68 breaks, every one caught and every pair of plain replays equal, the
  checkpoint check alone caught 35; re-render: 6,135 prompts and 5 system-text records PASS; see `run2/out/job/`) and
  printed READY-FOR-UPLOAD (`out.tar.gz` 1,913,827 bytes, SHA-256 `43767c18...d097`). Upload links handed over through
  the tags at about 8:36:30 pm (the relay saw `out.tar.gz` in S3 at the READY size after 12 s and deleted all 13 tags;
  none left); the machine read them and uploaded at 8:36:44 pm ET. The first watch that showed it `terminated` (state
  reason "User initiated") ran at about 8:37:45 pm ET.
- **Machine time:** about 31.3 min (8:05:36 to about 8:36:50 pm ET, the upload plus the few seconds run 1 needed to power
  off), at most 32.3 min (to the clock just after the terminated watch, 8:37:53 pm ET in the ledger). At $0.714 an hour
  ($0.0119 a minute): **about $0.37** (bounds $0.37-0.38).
- Disk: 40 GB gp3 for about 32 min: $0.002. Public address: $0.003.
- The Duke archive, read once in full from Glacier Instant Retrieval (the job checked its size and MD5): **$0.065**.
- S3: `inputs.tar` (STANDARD) for under an hour, the two 45-byte placeholders, the outputs (1,913,827 bytes) and log
  (4,182 bytes), and the relay's tags object (deleted by the relay at once): well under $0.001.
- **Run 2 in all: about $0.44** (bounds $0.44-0.46). The 120-minute timer's full cost (about $1.54) was not reached.
- Recorded in the shared ledger (`aws_pkg/ledger/ledger.tsv`) at about 8:40 pm ET (upper bound to the terminated watch):
  run 2 $0.4562; A2 $0.9038 in all (run 1 $0.1703, run 1b $0.1315, run 1c $0.1458, run 2 $0.4562); A3b $1.6345; test
  $0.0809; **$2.6192 in all of the $15**.

**Sum under the $15 so far, by the ledger's upper bounds: $2.62** (A2 $0.90, A3b $1.63, the 8 Dec test $0.08).

**Clean-up after run 2 (Tue 8 Dec 2026, about 8:37-8:41 pm ET).** The machine is terminated; no project disk, key pair,
security group or link tag is left, and no `bcb*` tag key is on any EC2 resource (names only were read). The outputs are
in `run2/` (`out.tar.gz` SHA-256 equal to the READY line's `43767c18...d097`; the archive was checked before unpacking:
31 entries, all under `out/`, no absolute path, no `..`, no link) and on Drive (`rclone check --one-way`: 0
differences). Then the 5 object versions under `work/2026-12-08/a2-run2/` (`inputs.tar`, `out.tar.gz` and `log.txt`
with their two 45-byte placeholders) were deleted by version id, with no error; `work/` is empty (no version, no delete
marker).

## The Arm test: ran (Tue 8 Dec 2026, 8:51-9:16 pm ET)

The 10-minute Arm test that Amendment 1 requires before run 3. Launched by the main session at 8:51:43 pm ET (01:51:43
UTC 9 Dec; the author's "Yes, Arm" and their request to launch from the main session): i-00c80ec278e29079f, c7g.4xlarge
(arm64, AWS Graviton3), us-east-1a, 16 GB disk, hard stop 30 minutes, job `job_test_arm.sh` with limit 12 minutes,
upload window 10 minutes, the test inputs of commit b992566 (`inputs.tar` SHA-256 `ffd08b5c...`). Its outputs are in
`arm-test-1/` (`log.txt` holds the machine's BCB lines up to the upload; `out/job.log` the job's lines). The Intel test of
8 Dec, 1:23-1:29 am ET, that it is compared with is now in `aws-test-1/` (copied from the session's scratchpad; its
`SHA256SUMS` checked, and `out/` equal to a fresh unpack of its `out.tar.gz`).
- **Times (ET).** START line 8:51:54 pm; setup done and job started 8:52:39 pm (inputs 1 s, packages 30 s, Node 2 s, venv
  12 s); the job ended at 8:56:46 pm (247 s) with **VERDICT PASS** and printed READY-FOR-UPLOAD (`out.tar.gz` 149,234
  bytes, SHA-256 `afb62745...b004`). The upload links were then not handed over for about 19 minutes. **The main session
  made the hand-over at 9:15:41-9:16 pm ET because the upload window was about to close** (9:19:54 pm ET, 28 minutes after
  START): two links tested with a 37-byte placeholder (HTTP 200 each), 13 tags set; the relay saw `out.tar.gz` in S3 at
  the READY size after 12 s and deleted every tag (none left). The machine read the links and uploaded at 9:16:09 pm ET.
  The first watch that showed it `terminated` (state reason "User initiated", no volume left) ran at about 9:16:50 pm ET.
- **What it found (read by an independent reader, every comparison recomputed from both outputs).** The machine was
  aarch64 (Linux 6.12.116 aarch64; 16 cores, 1 thread a core), Node 22.22.1 as linux-arm64 from the arm64 package (SHA-256
  `0f3550d5...`), esbuild 0.25.12 as its native `@esbuild/linux-arm64` build. The engine bundle (`e5e82c08...`) and the
  search bundle (`b433c413...`) are byte for byte the laptop's and the Intel test's. Tests: 23 of 23 and 8 of 8 OK. The
  20 largest fixture logs replayed exactly, the same 20 as on Intel with the same results. The three search games
  (joint and separate search, k=5, map 1) are the Intel test's answer for answer: every plan field is equal except the
  wall time; two of the three run logs are byte-identical, and the third differs only in its one `wall_seconds` field.
  The saved game of 16 Nov was reproduced answer for answer. Python packages: the same 17 locked versions as on Intel.
- **Speed against the Intel machine** (one game a core, not a loaded machine): search games 1.37-1.43 times as long
  (161.5 s against 118.3 s; 193.2 against 135.3; 242.7 against 170.0); Python tests 1.16-1.27 times; fixture replays
  1.25 times (5.0 s against 4.0 s).
- **Machine time:** about 24.5 min (8:51:43 to about 9:16:15 pm ET, the upload plus the few seconds a machine needs to
  power off), at most 25.2 min (to the terminated watch, 9:16:54 pm ET in the ledger). At $0.58 an hour ($0.0097 a
  minute): **about $0.24** (bounds $0.24-0.25). About $0.19 of it is the 19.4 minutes the machine waited for its upload
  links after the job had ended; the job and setup alone were about 5 minutes (about $0.05).
- Disk: 16 GB gp3 for about 25 min: under $0.001. Public address: $0.002. No Duke archive read.
- S3: `inputs.tar` (4,370,944 bytes, STANDARD) for under an hour, the two 37-byte placeholders, the outputs and log
  (2,548 bytes), and the relay's tags object (deleted at once): well under $0.001.
- **The Arm test in all: about $0.25.** Within its most ($0.29 at the hard stop), but above the $0.06 expected, because
  of the wait for the upload links.
- Recorded in the shared ledger (`aws_pkg/ledger/ledger.tsv`) at 9:19 pm ET (upper bound to the terminated watch):
  arm-test-1 $0.2483; A2 $1.1520 in all (run 1 $0.1703, run 1b $0.1315, run 1c $0.1458, run 2 $0.4562, the Arm test
  $0.2483); A3b $1.6345; test $0.0809; **$2.8674 in all of the $15**.

**Sum under the $15 so far, by the ledger's upper bounds: $2.87** (A2 $1.15, A3b $1.63, the 8 Dec test $0.08).

**Clean-up after the Arm test (Tue 8 Dec 2026, about 9:17-9:21 pm ET).** The machine is terminated; no project machine is
alive, no project disk is left, and no `bcb*` tag key is on any EC2 resource (names only were read). The outputs are in
`arm-test-1/` (`out.tar.gz` SHA-256 equal to the READY line's `afb62745...b004`; the archive was checked before
unpacking: 39 entries, all under `out/`, no absolute path, no `..`) and on Drive with `aws-test-1/` (`rclone check
--one-way`: 0 differences, 37 files each). Then the 5 object versions under `work/2026-12-08/arm-test-1/` (`inputs.tar`,
`out.tar.gz` and `log.txt` with their two 37-byte placeholders) were deleted by version id, with no error; `work/` is
empty (no version, no delete marker). c7g.4xlarge is offered in us-east-1b, 1c, 1d and 1f, so run 3 can avoid us-east-1a.

## Run 3: ran (Tue 8 Dec 2026, 9:29-9:45 pm ET)

A2's pass 2 on Arm (plan Amendment 1). Launched by the main session at 9:29:15 pm ET (02:29:15 UTC 9 Dec; the author's
"Yes, Arm" and their request to launch from the main session): i-004d7d94446fd7e3e, c7g.4xlarge (arm64, AWS Graviton3),
us-east-1b (runs 1 and 2 ran in us-east-1a), 40 GB disk, hard stop 90 minutes, job `job_run3.sh` with limit 72 minutes,
upload window 10 minutes, inputs of run 1c (commit d8372a5, `inputs.tar` SHA-256 `9067c936...`). Its outputs are in
`run3/` (`log.txt` holds the machine's BCB lines up to the upload; `out/job.log` the job's lines;
`console_bcb_lines.txt` what each watch saw).
- **Times (ET).** START line 9:29:26 pm; setup done and job started 9:30:28 pm (inputs 3 s, packages 45 s, Node 2 s, venv
  12 s); the Duke archive checked (size and MD5) and unpacked 9:30:32-9:31:26 pm; the code check (28 codes, PASS: every
  engine bundle built on Arm byte for byte the laptop's build of the same commit, as Amendment 1 requires) and the Duke
  count (4,321 logs, 0 problems) again; pass 2 9:31:50-9:41:48 pm (598 s). The job ended at 9:41:50 pm (682 s) with
  **VERDICT PASS** (pass 2: 10,116 of 10,116 replays, 0 errors, 0 checkpoint differences, 0 checkpoints not compared, 0
  logs with bytes not as listed; see `run3/out/job/`) and printed READY-FOR-UPLOAD (`out.tar.gz` 1,075,031 bytes,
  SHA-256 `37a8b049...5c12`). A watch saw the READY line at about 9:43:10 pm. Upload links made at 9:43:23 pm, each
  tested with a 49-byte placeholder (HTTP 200 each), and handed over through the tags at about 9:44:05 pm (13 tags; the
  relay saw `out.tar.gz` in S3 at the READY size after 12 s and deleted every tag; none left). The machine read them and
  uploaded at 9:44:21 pm ET. The first watch that showed it `terminated` (state reason "User initiated", no volume
  left) ran at about 9:45:25 pm ET.
- **Speed.** Pass 2 on Arm took 598 s for 10,116 replays; pass 1 on Intel took 757 s for the same games (run 1c's sample,
  14 s, and run 2's rest, 743 s), so the loaded Arm machine was about 0.79 times as long. The Arm test measured 1.2-1.4
  times as long with one game a core; with every core busy, c7g.4xlarge's 16 physical cores beat c7i.4xlarge's 8
  physical cores with two threads each.
- **Not done here:** the comparison of the two passes (criterion 4: every game's whole state the same on Intel and on Arm)
  and the rest of the report. They are laptop steps (`tools/compare_runs.py --pass1` with both pass 1 files).
- **Machine time:** about 15.3 min (9:29:15 to about 9:44:30 pm ET, the upload plus the few seconds a machine needs to
  power off), at most 16.5 min (to the clock just after the terminated watch, 9:45:42 pm ET in the ledger). At $0.58 an
  hour ($0.0097 a minute): **about $0.15** (bounds $0.15-0.16).
- Disk: 40 GB gp3 for about 16 min: $0.001. Public address: $0.001.
- The Duke archive, read once in full from Glacier Instant Retrieval (the job checked its size and MD5): **$0.065**.
- S3: `inputs.tar` (247,500,800 bytes, STANDARD) for under 20 minutes, the two 49-byte placeholders, the outputs
  (1,075,031 bytes) and log (3,096 bytes), and the relay's tags object (deleted by the relay at once): well under $0.001.
- **Run 3 in all: about $0.22** (bounds $0.22-0.23). The 90-minute timer's full cost (about $0.87 for the machine) was
  not reached.
- Recorded in the shared ledger (`aws_pkg/ledger/ledger.tsv`) at about 9:47 pm ET (upper bound to the terminated watch):
  run 3 $0.2286; A2 $1.3806 in all (run 1 $0.1703, run 1b $0.1315, run 1c $0.1458, run 2 $0.4562, the Arm test $0.2483,
  run 3 $0.2286); A3b $1.6345; test $0.0809; **$3.0960 in all of the $15**.

**Sum under the $15 so far, by the ledger's upper bounds: $3.10** (A2 $1.38, A3b $1.63, the 8 Dec test $0.08).

**Clean-up after run 3 (Tue 8 Dec 2026, about 9:45-9:48 pm ET).** The machine is terminated; no project machine is
alive, no project disk, key pair or security group is left, and no `bcb*` tag key is on any EC2 resource (names only
were read). The outputs are in `run3/` (`out.tar.gz` SHA-256 equal to the READY line's `37a8b049...5c12`; the archive
was checked before unpacking: 24 entries, all under `out/`, no absolute path, no `..`, no link) and on Drive (`rclone
check --one-way`: 0 differences). Then the 5 object versions under `work/2026-12-08/a2-run3/` (`inputs.tar`,
`out.tar.gz` and `log.txt` with their two 49-byte placeholders) were deleted by version id, with no error; `work/` is
empty (no version, no delete marker).
