# A3b: the 14.3-point gap and the 69-69 tie, repeated on fresh variations (pre-registration)

Written Tue 8 Dec 2026, about 1:20 am ET, before any A3b game. Revised at about 2:00-2:15 am ET after an independent
check, still before the commit and before any A3b game; the changes are listed at the end. This file is the plan. It is
committed before the first game and is not edited after any A3b game is played; changes go into a dated amendment at
the end.

**What it serves.** S4 (team wins) in `docs/paper_plan.md`, and the reject-hunter's argument 6 (choices made after seeing
the data). The plan's A3b row: "The heeding scripts against the separate search team, and the joint against the
separate search team with the stronger search for both (five futures each; the planned 69-69 tie), 105 games each on
variations no game has used. (Proposal, optional: also repeat the equal-computation result; its prediction would be
'stronger separate minus joint above 0'.)" Success, as the plan wrote it first: "The heeding scripts beat the separate
search team; joint minus separate, both with the stronger search, has an interval inside about ±10.5 points." If it
fails: "If the gap does not repeat, S4 drops it as a main claim. If the tie does not repeat, S4 reports both."

**Cost.** No model is called and no key is used. The games run on rented AWS machines, one at a time, under the author's
yes of Tue 8 Dec about 12:20 am ET: up to $15 of AWS credit with a spend stop, after a 10-minute test. The test ran at
1:23-1:29 am ET, passed, and cost about $0.07. This plan's share is at most about $3.20 (section 10).

**Two decisions wait for the author** before the first counted game: the margin reading of the tie, and the optional arm
JNT3. Section 12 says what happens under each answer.

## 1. Why repeat these three numbers

S4 rests on three results about teams with no model. Two were not planned:

| Result (Nov 2026) | Teams | Wins of 105 | Difference (95% interval) | Exact p | Label now |
|---|---|---|---|---|---|
| The gap (16 Nov) | heeding scripts minus the separate search team, weaker search | 59 against 44 | +14.3 (+1.9 to +26.7) | 0.043 | descriptive: found in a re-tabulation |
| The tie (16 Nov) | joint minus separate search team, both with the stronger search | 69 against 69 | +0.0 (-10.5 to +10.5) | 1 | planned |
| Equal computation (17 Nov) | stronger separate search minus the weaker joint search | 69 against 57 | +11.4 (+1.0 to +21.9) | 0.064 | exploratory |

The gap is the paper's evidence that two teams that never plan together can differ in wins by about as much as a
coordination gain. Because it was picked out after the games were seen, a reviewer can call it chance. The tie is
planned but rests on one set of 105 games. A repeat on games nobody has seen, with the predictions fixed now, either
makes them replicated results or removes them from the main text.

## 2. Words used here

- **Map:** one of the 35 built-in stages. **Variation:** the game's seed; it fixes the enemies' random choices. **Pair:**
  one (map, variation) played by two teams. The map is the unit of analysis.
- **Heeding scripts (HEED):** two hint-following scripts as a team. Each holds fire when its teammate is named first in
  its line of fire. Code: `Script("heed")` in `results/2026-11-14-team-fixes/tools/team_pairs.py` (which loads
  `results/2026-11-04-baselines/tools/play_baselines.py`), played by `play()` in
  `results/2026-11-15-haiku-team-power/tools/heed_pairs.py`. This folder's `tools/heed_games.py` calls that same `play()`
  for any list of maps and variations.
- **Search teams** (`results/2026-11-15-positive-control/tools/team_search.ts`): each tank tries the same 50 answers on
  copies of the game, 6 answers ahead, over k imagined futures, and both tanks hunt after the first answer.
  - **Separate:** each tank picks its best answer, assuming its teammate hunts.
  - **Joint:** each tank's 8 best answers, all 64 pairs tried together; the separate pair is among them and kept on ties.
  - **Weaker search:** k = 3 futures (November's default). **Stronger search:** k = 5 futures (setting A, chosen by the
    calibration rule of 16 Nov). Every other setting is November's (h = 6, m = 8, the solo search's weights, guard 8).
- **The five arms:** HEED; SEP3 and JNT3 (separate and joint, weaker search); SEP5 and JNT5 (separate and joint,
  stronger search). Futures simulated a turn: SEP3 300, JNT3 492, SEP5 500, JNT5 820.
- **Points:** percentage points of games won. A difference of one game in 105 is 0.95 points.
- **Batch:** the games one machine plays, from its start to its shutdown.

## 3. The games

- **Maps 1-35 x variations 17, 18 and 19:** 105 games an arm, every arm on the same 105 games. Two tanks, turn mode,
  30 frames an answer, at most 180 s of game time, hints on: November's team settings.
- **Arms:** HEED, SEP3, SEP5 and JNT5 are required (420 games). JNT3 is optional (105 games; section 12). It runs only
  if the author says yes before the first counted game. The decision is written into this folder before that game; JNT3
  cannot be added after any counted result has been read.
- **Variations 17-19 are unused, and now reserved.** A check on 8 Dec (`results/2026-12-08-replay-second-machine/plan.md`,
  section 3.4) found variations 0-13 and 20-25 in recorded games: git logs, the Duke manifest (every file that existed
  there on 21 Nov, kept or not), the laptop's `runs/`, per-game data rows and scratch dry runs. One 12 Nov stand-in run
  used 91. The partial-view practice uses 1-3, and A3a's test reserves 14-16. Nothing has used 14-19. The independent
  check confirmed this, and that the engine seeds its random generator straight from the variation number, so 17-19
  give new games. `docs/paper_plan.md` now reserves 17-19 for A3b; every later design in our engine takes variations 26
  and above, except 91.
- **Checked again before each launch.** The machine sees only its inputs, so this check runs on the laptop, free: no
  recorded game on 17, 18 or 19 in git at the pinned commit, in the laptop's `runs/`, in the partial-view folders, or in
  A2's list of Duke logs, other than A3b's own earlier batch. If one is found, nothing is launched. On the machine, the
  job refuses to play any variation other than 17, 18 or 19 (tested in the dry run, section 13).

## 4. Predictions and tests (fixed now)

**Contrasts** (first minus second, paired by map and variation):
- **G, the gap:** HEED minus SEP3. Prediction: above 0.
- **T, the tie:** JNT5 minus SEP5. Prediction, as the paper plan wrote it: the 95% interval lies inside -10.5 to +10.5.
- **E, equal computation (only if JNT3 runs):** SEP5 minus JNT3. Prediction: above 0.

**The estimate:** points of wins, 100 x (wins of the first arm minus wins of the second) / 105. Every rule below
compares whole games, never rounded points.

**The test:** an exact two-sided sign-flip test by map, as in `results/2026-11-16-review2-checks`. Each map's statistic
is the sum over its three variations of (first arm won) minus (second arm won), a whole number from -3 to +3. Under the
null hypothesis each map's sign is flipped at random; the p value is the share of all 2^35 flips whose total is at least
as far from 0 as the observed total, computed exactly by convolution.

**The interval, exactly:** 10,000 resamples of the 35 maps with replacement, each map with its three variations. Each
contrast gets a fresh Python `random.Random(20261208)`. Each resample is 35 calls of `randrange(35)` over maps 1-35 in
order, and its total is the sum of the drawn maps' statistics: a whole number of games. The 10,000 totals are sorted
from smallest to largest and numbered from 0. The interval is the totals at positions 250 and 9,749 (the 251st and the
9,750th). The code is `interval_games` in `tools/power_check.py`; the analysis tool uses it unchanged.

**Correction for many tests:** Holm's method over the tests whose prediction is a difference: G alone if JNT3 does not
run; G and E if it runs.

**When a prediction holds:**
- G and E: the Holm-adjusted p is below 0.05 and the estimate is above 0.
- T: read in the fixed order of section 5.

**Inside -10.5 to +10.5** (the paper plan's check): both ends count as inside. In games, each end is within 11 games of
0. Eleven games is 10.48 points; twelve is 11.43.

**The tie's margin (Claude's proposal, waiting for the author; section 12).** The margin is 13 games of 105 (+12.38
points). It is the joint planner's gain over separate planning at the weaker level on 15 Nov (JNT3 minus SEP3, 57
against 44, p 0.018). That gain was the 15 Nov result, and its claim was withdrawn on 17 Nov: it does not survive
correction for many tests, and a separate team given about the same computation wins as often. The margin reading asks
whether the repeat rules out a joint gain that large. It is ruled out only when the interval's upper end is 12 games or
fewer (+11.43 points). An upper end of exactly 13 games does not rule it out.

**For the tie, "a detectable difference" means the unadjusted two-sided p is below 0.05.** Holm would make a difference
harder to find, and so would favour the tie.

**How often these can come out, computed now** (`tools/power_check.py`, 4,000 simulated repeats; each repeat draws 35
maps with replacement from November's games, each map with its three pairs, and uses the same maps for every contrast):

| If the truth is | Reading | Chance |
|---|---|---|
| November's gap, +14.3 | G found, JNT3 not run (no correction) | 55% |
| November's gap, +14.3 | G found, JNT3 run (Holm over G and E) | 47% |
| November's +11.4 for E | E found (Holm over G and E) | 41% |
| Both November values | G or E found, JNT3 run (Holm) | 63% |
| No difference in T, November's spread | (a) a detectable difference | 3% |
| No difference in T | (b) the paper plan's check holds | 13% |
| No difference in T | (c) the margin reading holds | 45% |
| No difference in T | (d) inconclusive | 39% |
| A joint gain equal to the margin | a tie declared, (b) or (c) | 2.7% |

November's gap was picked out after the data, so the true gap is more likely smaller, and G's chance lower. The
reviewer's own script (`a3b_extra.py`, 1,000 repeats, which draws the maps separately for each contrast) gives the same
picture: G found 53% of the time alone and 46% with Holm; the upper end at 12 games or fewer 2.4% of the time if the
truth were the margin; the paper plan's check 14% under a true tie.

The paper plan's check rarely comes out, even when the two teams are equal, because a 95% interval from 105 pairs is
itself about ±10.5 points wide. November's own games, resampled by this rule, give -12 to +11 games (-11.4 to +10.5
points): the check fails there, and the margin reading holds.

**Also reported, with no test (descriptive):** each arm's wins, team kills, base lost, both tanks out, hits on the
teammate and seconds to clear; the share of turns in which the joint pair differs from the separate pair; JNT3 minus
SEP3 if JNT3 runs; and each contrast pooled over November and December (210 pairs, each map with its six variations).

## 5. What each result means for the paper

**G, the gap:**
- **Holds:** the gap between two teams that never plan together repeats on fresh games. S4 may state it as a replicated
  result with the new estimate: team wins differ between kinds of players that do not coordinate by about as much as a
  coordination gain, so a team score needs a reference team that does not coordinate.
- **Not found** (Holm-adjusted p of 0.05 or more): S4 drops the gap as a main claim, by the paper plan's rule. November's
  14.3 stays in the appendix, labelled descriptive, with the repeat beside it.
- **Reversed** (Holm-adjusted p below 0.05, estimate below 0): the paper says the November gap reversed on fresh games,
  and S4 drops it as a main claim.

**T, the tie, read in this order; the first reading that applies is the result.** The readings overlap (every interval
inside ±10.5 also has its upper end at 12 games or fewer), so the order decides.
- **(a) A detectable difference** (unadjusted p below 0.05): the tie does not repeat. S4 reports both runs with the size.
  If the joint team wins more, S4's sentence that joint planning gained nothing at the stronger level is withdrawn. If
  the separate team wins more, S4 says so. If the interval also lies inside ±10.5, the report says the plan's check
  holds as written, but the result is still (a).
- **(b) The paper plan's check holds** (interval inside ±10.5): the tie repeats as stated. S4 keeps its sentence and adds
  the repeat.
- **(c) The margin reading holds** (upper end 12 games or fewer): the tie repeats in the weaker sense. On fresh games the
  joint team gains nothing detectable, and a gain as large as the weaker level's is ruled out. S4 reports both runs.
- **(d) Otherwise: inconclusive.** S4 reports both runs and says a gain of the weaker level's size is not ruled out at the
  stronger level.
- If the author declines the margin, reading (c) is skipped and its cases fall to (d).

**E, equal computation (if run):**
- **Holds:** "at about equal computation, sampling more futures wins more often than planning jointly" becomes a
  replicated result, and the reference team at equal computation (the paper plan's new tool 2) rests on a planned test.
- **Not found:** it stays exploratory in the appendix, with both runs.

Whatever comes out is reported. No result is dropped.

## 6. The code, the commit and the identity gate

**The commit that runs.** The machine runs one pinned commit. It holds this plan, `jobs/job_a3b.sh`, the tools
`heed_games.py`, `a3b_gate.py` and `a3b_check.py`, and the analysis tool (section 9). `COMMIT.txt` in the job folder
names it, and the job checks that name and the two bundle hashes (`expected.env`) before any game; a copy of
`COMMIT.txt` is saved with each batch's outputs. Before that commit, a free laptop
check compares the game code (battle-city, env, python and the five tool folders below) with commit b992566, which the
10-minute test and the dry run used. The code must be the same, or every difference is listed with the reason it cannot
touch these games. One difference is known now: an uncommitted line in `python/battle_city_bench/llm/prompt.py` sets the
partial-view window size (`VIEW_CELLS = 8`). No team game reads that constant. The identity gate checks the games
themselves in any case.

**Inputs.** A git archive of the pinned commit holding: battle-city, env, python and configs; the tool folders
`results/2026-11-06-search-players/tools`, `2026-11-15-positive-control/tools`, `2026-11-14-team-fixes/tools`,
`2026-11-15-haiku-team-power/tools` and `2026-11-04-baselines/tools`; this folder's `jobs/` and `tools/`; and the five
saved records the gate compares with (below). The test package's archive lacked the haiku-team-power and baselines
folders, which the heeding scripts need; A3b's inputs add them. The job folder adds `expected.env`, `COMMIT.txt` and
`a3b.env` (arms, maps, variations, games at once).

**Software on the machine:** Amazon Linux 2023, Python 3.12.16 with `python/requirements-lock.txt`, and Node 22.22.1,
as in the 10-minute test. The engine bundle and the search bundle must equal the laptop's builds of the same commit
(for b992566: `e5e82c08...` and `b433c413...`).

**Identity gate, on every machine, before any counted game.** The machine plays saved November games again with this
code:
- **HEED:** maps 1-35 on variation 6 (35 games), against `team_runs_heed/` in
  `results/2026-11-14-team-fixes/outputs/team_runs_new.tar.xz`.
- **SEP3 and JNT3:** maps 3 and 7 on variation 6 (4 games), against `results/2026-11-15-positive-control/outputs/`
  (`plans.jsonl` and `runs.tar.xz`).
- **SEP5 and JNT5:** maps 3 and 7 on variation 6 (4 games), against `results/2026-11-16-strong-control/outputs/`
  (`plans.jsonl` and `runs.tar.xz`).

The gate passes when all 43 games are identical. Each search plan must equal the saved plan in every field except the
wall time (`wall_s`). Each search game's harness log, and each heeding log, must equal the saved log line for line after
removing the wall-clock fields (`wall_seconds`, `mean_latency_s` and `latency_s`, at any depth). Then the comparison is
broken on purpose: a copy of one heeding log with one fire press flipped, and a copy of one plan with one answer
changed, must both be reported as different. If anything fails, the machine stops before any counted game and the cause
is found. The fallback is the code copy that played the November games, from the Duke archive in S3
(`model-vs-script-2026-11-14` for HEED, `positive-control-2026-11-15` for the search teams), put through the same gate.
If the fallback passes, that arm uses it and the report says so. If neither passes, A3b does not run, and the report
says why.

The identity games are also the dry run on the machine through every stage: the harness check, the replay check, the
completeness check and the analysis tool (section 9) all run on them.

## 7. Checks on every game

- Each search game is played again through the normal harness (`team_plans_to_logs.py`) and must give the search's own
  result (outcome, kills, lives lost, turns), as in November.
- Every game replays exactly by `replay.verify_log`, with 0 problems.
- Every arm has all its games, each one ended (won, base lost, both tanks out, or time), on the right map and variation,
  with November's team settings in its log (`tools/a3b_check.py`).
- **A game that fails a check stops the run.** A bug is play that departs from the November players, shown by the
  identity gate or by a check this plan names (sections 6 and 7). A check written later may also find a bug. Then the
  report gives the results from before the fix beside those after it, with equal weight, and says that the check came
  after the data. A fix replays every affected game from the start. Runs are never picked between. Any other change is
  a new design: a new plan, committed first, on variations no game has used (26 and above, except 91).

## 8. Batches, progress and reading

1. **Batch 1, on one machine:** setup, the identity gate, then variation 17 for every arm (140 games, or 175 with JNT3).
   The machine uploads its outputs at the end and shuts itself down.
2. **Claude reads the results themselves,** not only the counts: every row, the harness checks, a few turn texts of
   each arm, a few search plans, and that every map and variation is present once per arm.
3. **Batch 2, on a new machine:** setup, the identity gate again, then variations 18 and 19 (280 games, or 350 with
   JNT3). It is launched only after the reading finds nothing wrong, and only after the spend check (section 10).

- **No machine waits for a "go".** The machine has no credentials, so it cannot read a file in S3, and a presigned link
  lasts at most 15 minutes. A new machine per batch needs no go signal at all. It costs about 1 minute of setup and
  about 5 minutes of identity gate, about $0.07: less than a machine kept waiting while Claude reads. If a go signal is
  ever needed, it is an instance tag that the machine reads through its metadata.
- **Progress** is read from the machine's serial console (`GetConsoleOutput`), at most every 2 minutes: a heartbeat each
  minute, a line for each job step, and every 2 minutes a line with the games done of each kind. Nothing is uploaded
  before the end.
- **Upload links come at the end,** as in the test. When the console shows `READY-FOR-UPLOAD`, Claude makes two fresh
  links, tests each with a small placeholder, and writes them into the machine's tags. The machine reads them through
  its metadata and uploads. The machine prints `LINKS-READ` as soon as it holds both links, and the relay deletes every
  link tag at that moment (after at most 150 s, whatever happens); `aws/cleanup.py` removes any left in any machine
  state after the machine has ended (the test left them on the terminated machine). Any listing of tags shows tag names only, never values.
- **Stop at the first validity surprise:** a crash, a failed gate, a replay problem, a game not as the search predicted,
  a missing or doubled game, a variation outside 17-19. Who wins is never a surprise. On 15 Nov, variation 6 alone was
  level (17 against 17), while all 105 games gave +12.4.
- **No test is run, and nothing is decided on wins, until all games of every arm are in.** Then the tests run once.

## 9. The analysis tool

`tools/team_gap_report.py` is written and committed before the first counted game. Before it is used, it must:
- **reproduce November** from the saved games, exactly as `tools/power_check.py` prints it: HEED minus SEP3 +15 games
  (+14.3; exact p 0.0426; interval +2 to +28 games), JNT5 minus SEP5 0 games (p 1; -12 to +11 games), SEP5 minus JNT3
  +12 games (+11.4; p 0.0639; +1 to +23 games), JNT3 minus SEP3 +13 games (+12.4; p 0.0176; +4 to +22 games). The
  published intervals of the first, third and fourth are the same numbers. The published tie interval (-10.5 to +10.5)
  came from another random seed;
- **apply Holm and the tie's order** exactly as sections 4 and 5 say, and print which reading applies;
- **catch planted faults:** swapping two arms' labels flips the sign of every estimate and keeps every p value; a
  missing game or a doubled game makes the tool refuse to report; an upper end of exactly 13 games does not rule out the
  margin; an interval end of exactly 11 games counts as inside ±10.5;
- **run on the identity games** as the dry run.

## 10. Machine, cost, spend stop and data

- **Type and rules:** c7i.4xlarge on demand (16 virtual cores on 8 physical cores; an Intel Xeon Platinum 8488C in the
  test), us-east-1, $0.714 an hour (AWS's public on-demand price list of 7 Dec 2026). `InstanceInitiatedShutdownBehavior=
  terminate`; user data whose first line is a hard `shutdown -h +N`, with a forced power-off 3 minutes later; tags
  `Project=battle-city-bench` and `Owner=claude-session`; no SSH key, no instance role, no open inbound port; metadata
  through IMDSv2 only, with tags readable there; a 16 GB gp3 disk deleted with the machine. One machine at a time. A3b
  never shares a machine with A2: setup takes under a minute, so sharing saves nothing and would mix the two jobs'
  timers.
- **Compute, updated after the 10-minute test.** In November on Duke, per 105 games: SEP3 15,624 s, JNT3 22,136 s, SEP5
  25,337 s and JNT5 34,989 s of search; HEED about a minute. The required arms need about 21 Duke core-hours (27 with
  JNT3). In the test, one search game ran about 2 times faster than on Duke, with 3 games at once. With 16 games at once,
  two share each physical core and each runs slower. The whole machine should do about the work of 16-21 Duke cores.
  So the required arms need about 1.0-1.3 hours (1.3-1.7 with JNT3), plus about 1 minute of setup and about 5 minutes of
  gate on each machine. Batch 1 is a third of the games: about 25-35 minutes in all (30-40 with JNT3). Batch 1's
  measured time replaces this estimate for batch 2.
- **Timers and the most each machine can cost.** Batch 1: job limit 70 minutes, upload window 10 minutes, hard stop at 90
  minutes. With the 3-minute backstop that is at most about $1.11, plus under $0.05 for the public address, the disk and
  S3 requests. Batch 2: job limit = 1.5 x 2 x batch 1's counted-game time, plus 10 minutes for setup and the gate; the
  same upload window; hard stop at most 160 minutes (at most about $1.95). If batch 2 would need more, variations 18
  and 19 run on two machines, one after the other, each under the same rules. A3b in all: at most about $3.20; expected
  about $1.10-1.60 ($1.40-2.00 with JNT3).
- **The spend stop across machines.** Every machine under the author's $15 yes (the 10-minute test, A2's machines and
  A3b's) is one row of a shared ledger kept with the AWS package and copied into each job's `outputs/cost.md`: run name,
  launch and end times (ET, with UTC), minutes, and cost at $0.714 an hour plus extras. Before each launch Claude adds up
  the ledger. A machine with no recorded end counts at its full hard stop plus the backstop. Claude then adds the new
  machine's most it can cost. If the sum would pass $15, the machine is not launched, and Claude asks the author. As of
  1:55 am ET on 8 Dec only the test has run, about $0.07. A3b also stops and asks the author before any launch that
  would take its own machines past about $3.20, for example after reruns.
- **If the timer stops the machine** before all games are in: a variation counts only when all its games are complete
  and checked. The rest are played on a new machine with the same code, after the spend check. The games are
  deterministic, so they come out the same, and the identity gate runs again first.
- **Data.** The inputs go up through a presigned link made just before launch; the machine uses it in its first minute.
  The outputs come back through the end-of-job link hand-over (section 8). Bucket `example-bucket`, prefix
  `work/2026-12-08/<run>/`, STANDARD class. No API key, token, Drive login or instance role is on the machine. Links are
  never printed; the local files that hold them are private and deleted right after use. The bucket keeps old versions,
  so clean-up deletes every version and delete marker under the run's prefix by its version id
  (`aws/cleanup_versions.py`). That happens only after the outputs are in the repo and on Drive, with the copy checked.
  Then Claude confirms that the listing is empty and that the machine and its disk are gone (no key pair or security
  group is ever created).

## 11. What gets saved

In this folder, committed with the plan: `plan.md` (this file), `tools/power_check.py`, `tools/heed_games.py`,
`tools/a3b_gate.py`, `tools/a3b_check.py` and `jobs/job_a3b.sh`. Then, before batch 1: `tools/team_gap_report.py`.
Per batch: `jobs/a3b_<batch>.env`, the job folder's `COMMIT.txt`, the user data with the link removed, and in `outputs/`: the
identity gate's comparisons, one rows file and one plans file per arm, the logs (`runs_<arm>.tar.xz`), the harness,
replay and completeness checks, the console lines and the machine log. At the end: `team_gap_report.txt` and `cost.md`
(the ledger rows). Then the README with the results, the row in `docs/results_catalog.md`, the block in `paper/draft.md`
Part VI, and a Drive copy checked with `rclone check --one-way` (0 differences).

The games also go into A2's addendum (`results/2026-12-08-replay-second-machine/plan.md`, section 11), which replays
them on a second machine.

## 12. Two decisions waiting for the author

Both are needed before the first counted game. Neither can change after any counted result has been read.

1. **The tie's margin reading** (Claude's proposal, section 4).
   - **Yes:** the tie is read in the order of section 5, with the margin of 13 games. If the two teams are truly equal,
     the reading is (b) about 13% of the time, (c) 45%, (d) inconclusive 39%, and (a) 3%. If the true joint gain were
     the margin, a tie would be declared only 2.7% of the time.
   - **No:** only (a) and (b) are read. If the teams are truly equal, the result is then inconclusive about 84% of the
     time, because the paper plan's check is met only 13% of the time.
   - **Claude's view:** yes. Without it, the planned check fails most of the time even when the teams are equal, so the
     repeat would say little about the tie.
2. **The optional arm JNT3** (105 more games; about 6 Duke core-hours, about $0.20-0.30 of machine time on the test's
   speed; the first estimate was about $0.45).
   - **Yes:** E is tested, with Holm over G and E. G's chance falls from 55% to 47%. E's chance is 41%. The chance that
     G or E holds is 63%. If E holds, the equal-computation result becomes a replicated, planned result.
   - **No:** G is tested alone, with a 55% chance. The equal-computation result stays exploratory, on November's games
     only.
   - **Claude's view:** a close call. JNT3 costs G some of its chance, and G is the result S4 most needs. It raises the
     chance that at least one of the two repeats from 55% to 63%.

## 13. The free laptop dry run (done, 8 Dec 2026, about 1:57-2:01 am ET)

`jobs/job_a3b.sh` ran in its dry mode on the laptop: one game at a time, at low priority (`nice -n 10`), on the test
package's code archive of b992566 plus the files A3b's inputs add (taken from git), with the A3b tools from the working
copy. All outputs went to a scratch folder. The repo's `runs/` held 3,282 files before and after.

- **Identity gate, small:** the heeding team on map 33, variation 6, gave the 14 Nov log line for line (94 lines). The
  joint search with five futures on the same game gave the 16 Nov plan in every field but the wall time (21 answers a
  tank; 14 s on the laptop against 57 s on Duke), and its harness log matched line for line (23 lines). A flipped fire
  press and a changed answer were both reported as different.
- **Counted part, on practice variation 1:** the heeding team on map 33 (1 game), and the joint search with 1 future on
  map 33 (76 turns, 20 s). The harness game was as the search predicted, with 0 replay problems. The completeness check
  passed, and the heeding log replayed exactly.
- **Verdict:** PASS, in 39 s.
- **Broken on purpose:** asked for variation 17, the dry run stopped at its settings check, before any game. With one
  answer changed in a scratch copy of the saved plans, the gate failed and no counted game was played.
- **Not covered:** `npm ci`, the machine's Python and Node, 16 games at once, the full 43-game gate, the console, the
  link hand-over and the power-off. The 10-minute test covered the machine's setup, console, hand-over and power-off.
  The inputs archive with A3b's extra paths is built at launch time, and the job's settings check refuses to start if
  any of its files is missing.

## Changes after the independent check (8 Dec 2026, before the commit)

The independent check (8 Dec, 1:35-1:44 am ET) listed 12 items for this plan. Each is fixed here, before the commit and
before any A3b game.
1. **The margin is 13 of 105 games, with a strict rule** (section 4). As first written, an upper end of exactly 13 games
   counted as below +12.4 and would have ruled out a gain equal to the margin. Now it must be 12 games or fewer. The
   plan also says the margin is the 15 Nov gain whose claim was withdrawn after correction for many tests.
2. **The test rules are exact** (section 4): the ends of an interval count as inside ±10.5, compared in whole games;
   the interval is the totals at positions 250 and 9,749 of 10,000 sorted resamples, with a fresh random generator per
   contrast (`interval_games` in `tools/power_check.py`).
3. **The tie's readings have a fixed order** (section 5): a detectable difference, then the paper plan's check, then the
   margin reading, then inconclusive. The first that applies is the result.
4. **The chances are restated with Holm** (section 4), by `tools/power_check.py` (now 4,000 repeats, the same maps for
   every contrast), and checked against the reviewer's `a3b_extra.py` (1,000 repeats). G: 55% alone, 47% with Holm when
   JNT3 runs (first stated 57%, from 1,000 repeats without Holm). Under a true tie: (a) 3%, (b) 13%, (c) 45%, (d) 39%
   (first stated: 65% for the margin reading, which counted 13 games as below). If the truth were the margin: a tie is
   declared 2.7% of the time (first stated about 2.5%).
5. **A bug found by a later check** (section 7): the report gives the results from before the fix beside those after it.
6. **No go file in S3** (section 8). Each batch runs on its own machine, so no go signal is needed; any go signal would
   be an instance tag read through metadata. Progress comes from the serial console, and the upload links come
   through tags at the end. The link tags are deleted as soon as the machine has read them, and listings show tag
   names only.
7. **The free laptop dry run of the job script was written and run** (section 13): PASS in 39 s, with two
   broken-on-purpose checks. Writing it found that the heeding scripts need two tool folders that the test package's
   archive did not hold; A3b's inputs add them (section 6).
8. **No machine shared with A2** (section 10).
9. **The commit that runs is pinned** (section 6): `jobs/COMMIT.txt`, checked by the job, and a laptop check of the game
   code against b992566 before that commit. The uncommitted `VIEW_CELLS = 8` line in `prompt.py` is named; no team game
   reads it.
10. **A spend stop across machines** (section 10): before each launch, the ledger of every machine under the $15 yes,
    plus the new machine's most it can cost, must stay at or below $15.
11. **The compute estimate is updated from the test** (section 10), with batch 1's measured time setting batch 2's
    timer. The most A3b can cost is now about $3.20 on two machines (first stated $2.95 on one).
12. **Variations 17-19 are reserved in `docs/paper_plan.md`** (one line under its additions table), and later designs
    take 26 and above, except 91 (sections 3 and 7).

Also fixed while checking: the software line (section 6) now says Python 3.12.16 and Node 22.22.1, what the test ran;
the disk is 16 GB, as in the package (first written 40 GB); and the variation check before each launch runs on the
laptop, because the machine sees only its inputs (section 3).

## Amendment 1 (Tue 8 Dec 2026, written about 3:08 pm ET, before any A3b game): the author's two decisions and the yes

The author answered "Yes, all" in chat at about 3:05 pm ET, after being shown both decisions of section 12 with Claude's
views and the cost (two machines, one after the other; at most about $3.50 of AWS credit with JNT3, under the $15
total stop).
- **The tie's margin reading: yes.** The tie is read in the order of section 5, with the margin of 13 games (the upper
  end must be 12 games or fewer of 105).
- **The optional arm JNT3: yes.** E is tested, with Holm over G and E.
- **The AWS run: yes,** as section 10 describes, one machine at a time, never at the same time as another project
  machine (A2's runs included).
Nothing else changes. No A3b game has been played, and no A3b output exists.

## Amendment 2 (Tue 8 Dec 2026, written about 4:25 pm ET, before any A3b game): fixes after the second independent check

A second independent check (about 3:45-4:00 pm ET) found one fault that could change a verdict, and a few smaller gaps.
All are fixed here, before the commit that runs and before any A3b game. No rule of sections 3 to 5 changes.
1. **Five job steps could not fail.** In `jobs/job_a3b.sh`, five steps always recorded exit 0: the engine build, the
   search build, the analysis tool on the identity games, the counted heeding games, and the last completeness and
   replay check (section 7). Bash read `$?` after the step's timing command had run, so it held the timer's status. A
   heeding game that failed its replay would then have been counted under a PASS verdict, and a refusal by the analysis
   tool at the gate would not have stopped the machine (section 6). Each step's status is now saved right after its
   command. In a free laptop dry run (practice variation 1 only), a fault was planted before each of these steps: a
   heeding log that fails its replay, a search row not as predicted, a crashed heeding play, a refusal by the analysis
   tool at the gate, and both builds failing. Each now gives VERDICT FAIL; the last two stop the job before any counted
   game. The job as it was before the fix, given four of these faults, gave PASS each time, and after the gate's
   refusal it played the counted games. Dry runs A, B and C still pass, and the earlier broken-on-purpose cases still
   stop where they should.
2. **The report checks the commit.** `tools/team_gap_report.py` refuses to report unless every batch folder's
   `COMMIT.txt` names the same commit, and the commit given with `--commit`.
3. **The report's record** (section 11) is made with
   `nice -n 10 python3 -I tools/team_gap_report.py report <batch 1>/out/job/counted <batch 2>/out/job/counted --november <repo> --commit <the pinned commit> --json outputs/team_gap_report.json > outputs/team_gap_report.txt 2>&1`.
4. **Batch 2's timer** (section 10): the job limit is 1.5 x 2 x batch 1's counted-game time, plus batch 1's measured
   time for setup and the identity gate, or 10 minutes if that is larger. The 10 minutes were a guess; the gate's 8
   search games alone took 79 to 328 s each on Duke.
5. **If a timer stops a batch partway** (section 10), each of its variations is checked on its own. For one variation, a
   copy of the batch's counted folder is made that keeps only that variation's rows and plans, with the logs as they
   are and the batch's `COMMIT.txt` beside it; `tools/a3b_check.py` then runs on the copy for that variation alone. The
   variation counts only if this check prints OK. The batch's own folder is never changed. The variations that do not
   count are played on a new machine with the same commit (settings `batch2a` or `batch2b`, or `batch1` again for
   variation 17), after the spend check. The report then takes folders in which each variation appears exactly once;
   it refuses any doubled or missing game.
6. **More tests** in `tools/test_team_gap_report.py` (27, from 24): only a game marked won counts as a win; the real
   report refuses every set of variations other than 17, 18 and 19, shown by its message; the interval's two positions,
   on a statistic whose resample totals all differ; and the commit check. All 28 faults planted by the check, and 4 new
   ones in the commit check, now make a test fail (before: 25 of 28).
7. **The spend ledger** (`ledger/` in the AWS package, section 10) accepts only the projects test, A2 and A3b, so a
   misspelt name cannot escape A3b's limit. It counts 1 minute of boot before the hard-stop timer starts (11-12 s was
   measured twice), so batch 1's most is now about $1.13. The package's run steps now say when to check, open and close
   a row.

## Amendment 3 (Sun 13 Dec 2026, no A3b result changes): variations for later designs

`docs/paper_plan.md` now reserves variations 26-34 for A10, the positive control for team wins (26-28 practice, 29-34 counted; `results/2026-12-13-team-positive-control/plan.md`). Wherever this plan says later designs take "26 and above, except 91" (sections 3 and 7, and the list of fixes), read "35 and above, except 91".
