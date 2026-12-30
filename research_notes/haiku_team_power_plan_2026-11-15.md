# The Haiku team test with enough games: 105 paired games against the script team (plan, 15 Nov 2026, 7:20 PM ET, before any game)

## Why

- **The team built to coordinate** (`results/2026-11-15-positive-control`) showed that coordination can pay in this
  game, and that team outcomes see it with about 105 paired games: one search planning both tanks won 12.4 points more
  often. On 35 games, the gain shows only about one time in five.
- **The Haiku team test used 35 games,** so it cannot rule out a gain of that size.
- **The author's "yes"** (15 Nov evening) is to:
  - 70 more Haiku-pair games, variations 7-8, on the author's Claude subscription;
  - the script team on the same games (free);
  - small batches, each checked before the next;
  - the token on the cluster only for the runs.

## Games

- **The Haiku pair:**
  - exactly the talk test's no-talk arm (`results/2026-11-14-talk-test`): two Claude Haiku 5.5 teammates, prompt v1.2
    team rules, turn mode, 30 frames an answer, 180 s, medium effort;
  - the provider claude-cli (Claude Code in safe mode, no tools, every API-key variable removed);
  - the same code folder on the cluster.
  - Variation 6 is the talk test's no-talk arm (35 games, played). Variations 7-8 are new: 70 games.
  - **Cost:** about $0.16 a game at list price, about $11 in all. Nothing is billed.
  - **Stop rule:** if a batch's usage at list price passes 1.5 times its estimate, stop and report.
- **The heeding script team** (`results/2026-11-14-team-fixes`): the careful hint follower that holds fire when its
  teammate is named first in its line.
  - Variation 6: the 14 Nov games.
  - Variations 7-8: new, the same tool with the variation passed in, in the same cluster code folder. No model.
- **Order:**
  1. The script team's 70 games, then a check that they replay exactly.
  2. Haiku: a sample of 2 games (maps 1-2, variation 7), read in full, checking:
     - replay;
     - the v1.2 team rules word for word (the same system text as the talk test's no-talk games);
     - every answer from claude-haiku-5-5, with no errors or retries;
     - no token or personal path in the records;
     - usage.
  3. Batch A: maps 3-35, variation 7 (33 games), read.
  4. Batch B: maps 1-35, variation 8 (35 games), read.
- **The token:** copied from the author's laptop file to a private folder on the cluster (folder 700, file 600) just
  before the sample. It is never printed, and it is deleted when the last batch ends, with the deletion checked.

## Measures

The Haiku pair minus the heeding team, paired by map and variation: 105 pairs. The maps are resampled with their
variations (10,000 draws, seed 1).
- **Primary:**
  - wins (points);
  - the win ratio (a win beats a loss; two wins, the faster; two losses, more kills, then the later end).
- **Secondary:**
  - team kills;
  - gain over alone in kills: (Haiku pair - Haiku alone) - (script team - careful script alone), using each map and
    variation's solo game;
  - the same gain in wins;
  - seconds to clear;
  - base lost;
  - both tanks out;
  - lives lost;
  - hits on the teammate;
  - same target above chance;
  - staying put.
- **The yardstick:** the coordinated planner's gain over its own separate version, +12.4 points of wins and +0.30 on the
  win ratio.

## Predictions (mine, before any game)

- PH1. Wins, Haiku pair minus the heeding team: within 10 points either way, with an interval including 0.
- PH2. The upper end of that interval is below +12.4. The data rule out a gain as large as the planner's.
- PH3. The win ratio's interval includes 0, and its upper end is below +0.30.
- PH4. The gain over alone in kills: within 1.5 kills either way, with an interval including 0 and an upper end below
  +2.5.
- PH5. The Haiku pair loses its base less often than the heeding team, with an interval excluding 0, and both its tanks
  run out of lives more often.
- PH6. On variations 7-8, each team wins 40-60% of its games.

## What it changes in the paper (decided now)

- **If the upper end of the wins interval is below +12.4:** a second Haiku shows no coordination gain over a script that
  cannot coordinate, and the data rule out a gain as large as a planner built to coordinate achieves.
- **If the interval reaches +12.4:** even 105 games cannot rule out a gain of that size for Haiku. The paper says so.
- **If the Haiku pair is clearly better on wins:** the paper reports it, and the gain over alone tells skill from
  teamwork.

## Limits

- One model.
- The Haiku pair ran through the subscription route, and Haiku alone through the API. On variation 6 the two routes
  matched on score and on play.
- One game a map and variation.

## Changes and outcomes after this point

- **7:21-7:22 pm ET: the script team on variations 7-8** (70 games, the same code folder as its variation-6 games).
  - Every game replays exactly.
  - Wins 20 and 21 of 35; team kills 17.46 and 16.69.
- **7:21 pm ET: the token was copied** to a private folder on the cluster (folder 700, file 600, 108 bytes), never
  printed.
- **7:22-7:35 pm ET: the Haiku sample** (maps 1-2, variation 7). Both games were won with 20 kills, at $0.178 a game at
  list price; nothing is billed. The talk test's own checker found:
  - v1.2 team rules word for word for both tanks;
  - provider claude-cli and model claude-haiku-5-5 throughout;
  - no errors, no retries, no messages;
  - both games replay exactly;
  - 0 copies of the token text and 0 personal paths in the records (counted, never printed).
- **Read in full:** on map 2 one tank had 19 kills and the other 1. The second held a sheltered spot above the base in
  71 of 123 answers, with plans that explain it ("hold position out of every line of fire"). This is Haiku's cautious
  style, not a fault.
- **The subscription player waits out rate limits itself** (in turn mode a wait changes no result). So batch A runs 11
  games at once, against 8 in the talk test.
- **7:36 pm ET: batch A started** (maps 3-35, variation 7, 33 games). Estimate $6.00 at list price; a watcher stops it
  above $9.00.
- **7:36-8:19 pm ET: batch A** (maps 3-35, variation 7). 33 of 33 games played to the end with no unusable replies,
  costing $5.48 at list price (estimate $6.00; nothing billed). 17 of 33 won; base lost 7; both tanks out 9.
- **The check:**
  - The cluster was nearly full (1,610 of 1,680 cores in use). The checker's job waited 25 minutes in the queue and was
    cancelled unrun.
  - So the talk test's checker ran on the laptop on copies of the 33 records instead: under 30 s, low priority.
  - Results: rules word for word, one model, no errors or retries, every game replays exactly.
  - On the cluster: 0 copies of the token text and 0 personal paths (counted).
  - The laptop's package builds the v1.2 rules the same way; a difference would show as a failure, never as a pass.
- **8:46 pm ET: batch B submitted** (maps 1-35, variation 8, 35 games, 12 at once; estimate $6.00, stop above $9.00).
  It is waiting in the queue behind other users' jobs.
- **8:50 pm ET: the cluster was full.** Batch B waited in the queue with no start time (1,662 of 1,680 cores in use).
  The author was asked to choose between waiting and the laptop, and answered: "B is fine as long as you respect the CPU
  and memory and don't overheat my laptop".
- **9:00 pm ET: the cluster side was closed.**
  - The queued job was cancelled before it ran.
  - The token file and its folder were deleted from the cluster.
  - A search of the cluster home and the talk folder found no other copy.
- **Laptop setup,** each part checked before any game:
  - **The same code:** all 22 harness files are identical to the cluster's; the game server is byte-identical; Claude
    Code is the same version (2.1.325).
  - **One difference:** the engine runs under Node 24 here, against Node 22 there. The laptop replays all 33 of batch
    A's cluster games exactly, so the game is the same.
  - **A private copy of the code** outside the repository, so no key file is read: the repository's key file would
    otherwise be loaded by each game's program.
  - **A clean environment:** each call gets only the token, a private Claude Code config folder, HOME, PATH and
    LC_CTYPE. No API keys of any kind.
  - **A private Claude Code config folder,** so the author's shared Claude Code config is never touched. A test showed
    the command line writes there, and that backups do not pile up.
  - 4 games at once, at low priority.
  - **A monitor every 2 minutes:** heat warnings, free memory, load and usage. It alerts on a thermal warning, under
    15% free memory, a load over 12, or usage over $9.00.
  - The sweep's own emergency stop is also set at $9.00.
  - 3 test calls cost about $0.001 at list price.
- **9:04 pm ET: the first start failed (my mistake).** Node was not on the clean path, so no game could start. The 35
  records it wrote hold 0 turns, so no model call was made; they are set aside.
- **9:05 pm ET: restarted.** After 90 s, 68 turns had been played with no errors. The laptop's load was 3.85 against
  about 3.5 before, with 38% of memory free; the game processes use about 190 MB.
- **9:05-11:05 pm ET: batch B on the laptop.**
  - 35 of 35 games played to the end, with no unusable replies.
  - $6.20 at list price: just over the $6.00 estimate, well under the $9.00 stop. Nothing billed.
  - The talk test's checker passed: rules word for word, one model, no errors or retries, every game replays exactly.
    No token and no local path in the records.
- **The laptop during the batch:**
  - Load was 3-6, except one spike to 25.8 at 10:27 pm ET. The spike came from a macOS system service and other
    sessions after an apparent sleep; the batch itself used about a third of a core then.
  - Memory was 36-44% free, with no heat warning. The batch's peak use was about 1.2 cores.
  - Afterwards the batch's 144 temporary folders and the private Claude Code config folder were deleted.
- **11:08 PM ET: outcomes** (`results/2026-11-15-haiku-team-power/README.md`).
  - **Results:**
    - wins 59 against 59, +0.0 points (-11.4 to +10.5);
    - win ratio +0.09 (-0.12 to +0.28);
    - gain over alone in kills -0.04 (-1.66 to +1.59);
    - gain over alone in wins +0.95 (-12.38 to +14.29);
    - base lost 15 against 17;
    - staying put 45% against 9%.
  - **Predictions:** PH1-PH4 and PH6 held; PH5 was wrong.
  - **The plan's first branch applies:** on the planned measures the data rule out a gain as large as the coordinated
    planner's. The margin is thin, and the skill-adjusted gain does not rule it out.

