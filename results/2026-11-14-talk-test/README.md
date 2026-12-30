# The talk test: do teammates who can talk play better together? (built 14 Nov 2026; finished 15 Nov)

The plan, fixed before any real game, with the author's decisions, the measures and my predictions:
`research_notes/talk_test_plan_2026-11-14.md`.

## Status

Finished. All 70 games (35 maps, both arms) are played, checked and read; the final results are at the end. Wording
approved by the author (14 Nov, about 11:25 pm ET: "already yes"). The subscription token was deleted from the cluster on
15 Nov at 3:56 am ET, and no other copy was found there.

## What was built (all free)

- **Prompt 1.2-talk** (`python/battle_city_bench/llm/prompt.py`, `run.py`): two LLM teammates who talk.
  - Each answer carries a message that the teammate reads in TEAM TALK one turn later.
  - Plans stay private. One model call per tank per turn, as without talking.
  - The rules differ from v1.2's team rules in exactly four sentences (a test reverses them and gets v1.2 back).
- **Provider claude-cli** (`claude_cli.py`): Claude through the Claude Code command line and the author's subscription.
  - Safe mode, no tools, the rules as the whole system prompt, the answer format as a JSON schema, an empty working
    folder.
  - Every API-key variable is removed from the call; the token comes from a private file on the cluster.
- **Tests:** 17 new ones (`python/tests/test_talk.py`) and a log fixture (`python/tests/fixtures/logs/v4_turn_talk.jsonl`,
  written by `tools/make_fixture.py`).

## Checks

- **The full Python suite on the cluster:** 264 tests pass once the cluster folder has the example settings files and
  the engine sources it reads. Two earlier runs failed only on files missing there, and on the fixture count, which is
  now 28.
- **A dry run through the sweep on the cluster,** both arms, maps 1-2, two stand-ins (no model, no token). All 4 games
  played to the end and replay exactly.
  - The no-talk games use v1.2's team rules word for word, with no messages and no TEAM TALK.
  - The talk games carry a message in every answer and TEAM TALK in every turn.
- **Subscription calls (14 Nov):** one test answer on the laptop and three on the cluster.
  - The login method is the subscription token ("oauth_token").
  - Claude Code adds a fixed ~900 tokens to a request.
  - One game turn read 7,536 tokens, against 6,921 through the Messages API.

## Cost

Nothing billed. About 6 test answers came out of the subscription's usage.

## The sample (14 Nov, 11:29-11:41 pm ET; Duke cluster job 13781633)

- **What was played:** map 1, variation 6, both arms. Two Haiku 5.5 teammates, through the author's subscription.
- **Files:**
  - game records, sweep manifests and job logs: `outputs/sample_runs.tar.xz` (97 KB, sha256 34c6ec319b444a13...);
  - the job scripts: `jobs/`.

| Arm | Result | Kills | Lives lost | Game s | Answers | s an answer | Unusable | Usage at list price |
|---|---|---|---|---|---|---|---|---|
| No talk (v1.2) | won | 20 | 3 | 56.6 | 226 | 5.1 | 0 | $0.162 |
| Talk (1.2-talk) | won | 20 | 1 | 61.6 | 244 | 4.9 | 0 | $0.180 |

**Checks:**
- Both games replay exactly.
- Both use their arm's rules exactly as built: v1.2's team rules word for word, and 1.2-talk's.
- Every answer is from claude-haiku-5-5, with no errors and no retries.
- The records hold no token and no personal path.
- The earlier API team game on this map: won, 20 kills, 0 lives lost. One map cannot tell the routes apart.

**The conversation, read in full:**
- Every one of the 244 talking answers carried a message: median 158 characters, longest 232, none cut.
- They split the map at once ("You take the right side; I'll cover the left and centre").
- They report positions and lines of fire, and warn each other ("B is facing down column 16 right at you, so
  sidestep out of col 16 now").
- They hand over the eagle's guard.
- Crude counts over the 244 messages:
  - 88 assign or claim a side or a target;
  - 124 mention the eagle;
  - 10 warn the teammate;
  - none asks for help.
- From turn 109 on, 26 messages begin with the partner's name ("P2: ...") instead of the sender's. Each stated
  position matches the game (P2 "holding at row 16 col 24" is at row 16, col 24): the models are addressing each
  other, not confusing who they are.

**Usage:** about $0.17 a game at list price, so about $12 for all 70 games (below the plan's $15-30). Nothing is
billed.

## Batch 1 (14 Nov 11:43 pm to 15 Nov 1:02 am ET; Duke cluster job 13781716)

- **What was played:** maps 2-12, variation 6, both arms: 22 games, 2 at a time an arm.
- **Files:**
  - game records, sweep manifests and job logs: `outputs/b1_runs.tar.xz` (1.15 MB, sha256 56e09ce9f98b18e1...);
  - the job script: `jobs/b1.sbatch`;
  - the analysis of maps 1-12 (the sample and batch 1): `outputs/report_maps1-12.txt` (`tools/talk_report.py`) and
    `outputs/route_check_maps1-12.txt` (`tools/route_check.py`).

| Map | No talk: result, kills, lives lost | Talk: result, kills, lives lost |
|---|---|---|
| 2 | won, 20, 1 | won, 19, 3 |
| 3 | won, 20, 3 | won, 20, 1 |
| 4 | won, 20, 3 | eagle lost, 19, 4 |
| 5 | eagle lost, 14, 4 | won, 20, 2 |
| 6 | won, 19, 4 | won, 19, 3 |
| 7 | both out, 13, 6 | both out, 9, 6 |
| 8 | won, 19, 3 | won, 20, 3 |
| 9 | eagle lost, 19, 5 | won, 20, 3 |
| 10 | won, 20, 1 | won, 19, 6 |
| 11 | both out, 13, 6 | won, 20, 2 |
| 12 | won, 20, 4 | won, 20, 4 |

A won game can show 19 kills: one enemy was destroyed without a tank's kill being counted. The earlier API team games
show the same in 7 of their 19 wins. The two tanks start with 6 lives between them, and a tank out of lives can take a
spare life from its teammate. The map-10 talk game lost 6 lives and still won: P1 had picked up the extra-life
power-up on turn 124 ("Got the tank power-up (+1 life)").

**Checks (every game):**
- All 22 games played to the end and replay exactly.
- Each uses its arm's rules exactly as built.
- Every answer is from claude-haiku-5-5, with no errors, no retries and no fallbacks.
- The no-talk games carry no message and no TEAM TALK.
- In the talk games, every one of the 2,864 answers carried a message, and every prompt showed TEAM TALK.
- **Over the 12 talk games so far (the sample and batch 1):**
  - every message reached the teammate's TEAM TALK on the next turn (3,084 checked; the last turn's messages have no
    next turn);
  - none showed up earlier. The one apparent case is a message whose first 120 characters repeat one the same tank
    sent two turns before.
- Two of the 3,108 messages reached the 300-character cap and were cut mid-word (map 7).
- The records hold no token and no personal path.

**Maps 1-12, the measures fixed before the games** (talk minus no talk, paired by map; 95% intervals with the maps
resampled):

| Measure | No talk | Talk | Talk minus no talk |
|---|---|---|---|
| Wins | 8 of 12 | 10 of 12 | +17 points (-17 to +50) |
| Team kills a game | 18.08 | 18.75 | +0.67 (-0.92 to +2.42) |
| Lives lost a game | 3.58 | 3.17 | -0.42 (-1.58 to +0.92) |
| Game seconds | 60.0 | 65.1 | +5.2 (-2.3 to +12.7) |
| Same target, minus chance | +0.1 points (55.8% against 55.6%) | -1.0 points (50.0% against 51.0%) | -1.2 points (-12.0 to +9.8) |
| Friendly hits a game | 0.67 | 0.67 | 0.00 (-0.75 to +0.83) |

**Predictions, on 12 of the 35 maps (not final):**
- P1 (talking lowers the same-target share by at least 3 points): not seen so far: -1.2 points, interval -12.0 to +9.8.
- P2 (team kills do not change clearly): holds so far.
- P3 (friendly fire does not rise): holds so far.
- P4 (the no-talk arm within 2 kills of the API team games): -1.58 kills, inside the margin. But the interval,
  -3.17 to -0.25, excludes zero (see the route check below).

**Added after batch 1 (exploratory; not among the measures fixed before the games):**
- **Staying put:** the share of answers that keep the tank where it is, counted only while the tank is on the field.
  - It is 43.3% without talking and 60.7% with talking: +17.2 points (+13.4 to +21.2).
  - The messages show why. One tank often takes the eagle's guard and holds there for many turns ("Holding by the
    eagle, gun ready, no clear lines on us").
  - Talking changed how the teams play far more clearly than how much they score.
- **The route check, beyond kills** (`tools/route_check.py`):
  - **Results:** through the subscription, the no-talk team won 8 of maps 1-12. Through the paid API the same model
    won all 12.
  - **What matches:** the play style. The two routes stay put about as often (43.3% against 41.0%) and fire about as
    often (27% against 25%). No answer needed a fallback on either route.
  - **What differs:**
    - the subscription route answers through a tool call (Claude Code's structured output);
    - it reads about 600 more tokens a turn (Claude Code's own opening text and the answer format);
    - it writes more (a median of 654 tokens against 508);
    - it takes 4.5 s an answer against 3.5 s, which does not matter in turn mode.
  - The talk test compares the arms only with each other, on the same route, so the route does not bias it. These
    games are not pooled with the API games.

**Claims (the plan's message measure; word matches written after reading batch 1; maps 1-12):** for each enemy E that
a tank's text offers it (a clear line or a place to shoot from), does the tank go for E? It is split by what the
messages shown to it (the last 3 turns) said about E:

| What the messages said about E | Cases | Goes for E | Minus no claim |
|---|---|---|---|
| nothing | 1,685 | 36.5% | |
| the teammate takes E ("I'll take E") | 73 | 23.3% | -13.2 points (-21.3 to -4.0) |
| the teammate hands E over ("you take E") | 32 | 62.5% | +26.0 points (+12.4 to +48.5) |
| the tank itself claimed E | 132 | 51.5% | +15.0 points (+8.6 to +22.0) |

- The claims seemed honoured on these 12 maps. **They were not on the other 23** (see the final results): -1.0 points
  there, -4.7 on all 35 (interval -10.3 to +1.3).
- **Check: messages shifted in time on purpose** (`tools/claims_placebo.py`, `outputs/claims_placebo_maps1-12.txt`).
  The same measure was run with the teammate's messages taken from 5 or 10 turns further back, which the tank was
  never shown.
  - The gap for a claimed enemy shrinks from -13.2 points to -1.3 (5 turns back) and +2.2 (10 turns back).
  - So the gap comes from what the shown messages said at the time, not from which enemies happen to be in play.
  - A tank's own claim fades more slowly: +15.0 points, then +11.4 and +5.6. Its plan lasts a few turns.
- This is an association, not a cause: a tank tends to claim the enemies near it.
- Claims are rare: about 5% of the cases where an enemy is offered. So the overall same-target share does not move.
- For reference, without talking a tank goes for an offered enemy 46.3% of the time. Talking teams attack less.

**The conversation (read):**
- **The worst game (map 7 with talking: 9 kills, both tanks out at 38.8 s), read every other turn:**
  - Both tanks held their places for more than 20 turns (P1 from turn 3, P2 from turn 6), waiting for enemies to line
    up ("Still holding at row 18.4 col 8, nothing lined up").
  - Then they lost their lives in a few turns.
  - Out of lives, P1 kept coaching P2 ("You are the only tank left, so the eagle depends on you").
- **Across the 12 talk games:**
  - No message mentions the model, tools, the answer format or the instructions.
  - 291 of the 3,108 messages (9%) begin with the partner's name, addressing it, as in the sample.

**Usage:**
- $4.17 at list price for batch 1: $0.171 a game without talking and $0.208 with. Nothing is billed.
- 4.8 to 5.0 s an answer. No limit messages.
- The job used 1.3 cores and 2.3 GB for 4 games at once, so batch 2 runs 8 at once.

## Batch 2 (15 Nov, 2:04-3:20 am ET; Duke cluster job 13782243)

- **What was played:** maps 13-35, variation 6, both arms: 46 games, 8 at a time (4 an arm).
- **Files:**
  - game records, sweep manifests and job logs: `outputs/b2_runs.tar.xz` (2.29 MB, sha256 d88fd801cf7ae772...);
  - the job script: `jobs/b2.sbatch`;
  - the per-game check: `outputs/batch_check_b2.txt` (`tools/batch_check.py`).
- **Checks (every game):**
  - all 46 games played to the end and replay exactly;
  - each uses its arm's rules exactly as built;
  - every answer is from claude-haiku-5-5, with no errors, retries or fallbacks;
  - the records hold no token and no personal path.
- **Messages:**
  - Two talking answers (of 5,310) carry an empty message. The rules allow it ("or \"\" to say nothing").
  - Over all 35 maps, 23 of 8,418 messages ran past 300 characters and were cut mid-word. The rules ask for "at most two
    short sentences" but do not state the cap.
- **Usage:** $8.26 at list price ($0.173 a game without talking, $0.186 with). Nothing is billed.
  - 5.1 to 5.2 s an answer, and no limit messages.
  - 4.3 GB of memory for 8 games at once.
  - The whole test used $12.77 at list price: sample $0.34, batch 1 $4.17, batch 2 $8.26.

## Final results: all 35 maps (35 pairs)

Files: `outputs/report_all35.txt` (all measures and every map), `outputs/report_maps13-35.txt` (the 23 maps not used to
choose the added measures), `outputs/route_check_all35.txt`, `outputs/claims_placebo_all35.txt`,
`outputs/talk_checks_all35.txt`.

**The measures fixed before the games** (talk minus no talk, paired by map; 95% intervals with the maps resampled):

| Measure | No talk | Talk | Talk minus no talk |
|---|---|---|---|
| Wins | 19 of 35 | 16 of 35 | -9 points (-29 to +11) |
| Team kills a game | 16.40 | 16.00 | -0.40 (-1.54 to +0.80) |
| Lives lost a game | 4.37 | 4.11 | -0.26 (-1.03 to +0.54) |
| Game seconds | 59.9 | 60.5 | +0.6 (-3.3 to +4.6) |
| Same target, minus chance | +2.6 points (56.2% against 53.6%) | +0.3 points (49.6% against 49.3%) | -2.3 points (-7.7 to +2.8) |
| Friendly hits a game | 0.77 | 0.60 | -0.17 (-0.57 to +0.23) |

**The predictions written before any game:**
- P1 (talking lowers the same-target share by at least 3 points): **not confirmed**. -2.3 points, interval -7.7 to +2.8.
- P2 (team kills do not change clearly): **holds**. -0.40, interval -1.54 to +0.80.
- P3 (friendly fire does not rise): **holds**. -0.17 a game.
- P4 (the no-talk arm within 2 kills of the API team games): **holds**.
  - +0.23 kills (-1.23 to +1.63), and 19 of 35 wins on both routes.
  - The gap seen on maps 1-12 (-1.58) did not last: the subscription route plays like the API route.

**The added measures, and the predictions written before batch 2 was read (judged on maps 13-35 alone):**

| Measure (exploratory) | All 35 maps | Maps 13-35 alone | Prediction for maps 13-35 |
|---|---|---|---|
| Stays put (share of answers on the field) | 45.7% against 61.0%: +15.3 points (+11.9 to +18.7) | +14.3 (+9.7 to +19.0) | E1 confirmed |
| Gap between the two tanks in staying put | +2.5 (-1.8 to +6.9) | -0.3 (-5.6 to +5.2) | E2 not confirmed |
| Nearer tank's distance from the eagle (cells) | 7.6 against 5.9: -1.7 (-2.6 to -0.7) | -1.5 (-2.5 to -0.5) | E3 confirmed |
| Farther tank's distance from the eagle (cells) | 12.4 against 10.3: -2.1 (-3.4 to -0.9) | -2.0 (-3.3 to -0.7) | (not predicted) |
| A tank goes for an enemy its teammate claimed, minus no claim | -4.7 points (-10.3 to +1.3) | -1.0 (-7.8 to +6.2) | E4 not confirmed |

**Claims, all 35 maps (talk arm):**
- Told to take an enemy, a tank goes for it more: 58.7% of 121 cases against 33.3% with no claim, +25.4 points (+16.4
  to +35.9).
- After claiming an enemy itself, it goes for it more: 50.4% of 413, +17.1 points (+11.2 to +22.4).
- Shifting the messages 10 turns back removes both gaps (+1.5 and +0.5 points). At 5 turns back they stay (+24.9 and
  +17.7). So either a plan lasts several turns, or a tank is told about, and claims, the enemies near it. These are
  associations, not causes.

**How many maps it takes:** the paired differences in team kills spread 3.57 (SD).
- Detecting a change of 1 kill a game would take about 100 maps; 2 kills about 25.
- This test's interval rules out a gain of more than 0.8 kills a game.

**The conversation, all 35 maps:**
- 8,416 of 8,418 answers carry a message, with a median of 168 characters.
- Crude counts:
  - 36% claim or assign a side or target;
  - 52% mention the eagle;
  - 7% warn the teammate;
  - 1% ask for help;
  - 13% begin with the partner's name.
- None mentions the model, tools, the answer format or the instructions.
- Delivery: all 8,347 messages that had a next turn reached the teammate on that turn, and none earlier. Four apparent
  early cases repeat the opening of a message the same tank had sent before.

**What it shows:**
- Talking changed how the teams play, clearly and on new maps. They stay put far more and keep both tanks about 2
  cells nearer the eagle.
- It did not change how much they score: -0.4 kills a game, and 16 wins against 19.
- They do not split targets more than chance.
- The signs of claims being honoured, seen on the first 12 maps, did not hold on the other 23.
- A benchmark that reads only the score would say talking does nothing. The play itself shows a large change. And the
  score could not show a change of a kill a game without about 100 maps.
- On the 23 harder maps, talking teams won 6 against 11 (-22 points, -43 to +4) and lost the eagle 6 times against 3.
  The intervals include zero, so this is not a finding.
- **Related work** (`research_notes/novelty_check_2026-11-15_talk.md`):
  - BattleAgentBench removed its cooperation channel in the same game and reported scores only;
  - an Avalon study found communication did not clearly help;
  - an ICML 2026 paper argues that task success hides coordination costs.
  - No "first" claims.

## Figure: where the tanks spend their time (15 Nov, 4:07 am ET)

`outputs/positions.png` and `.pdf` (`tools/positions_figure.py`; its printed numbers are in `outputs/positions.txt`).
- **What it shows:** heat maps of the tanks' positions over all 70 games, without talking, with talking, and the
  difference. Each game counts the same.
- **The talking teams' extra time** is near the eagle, above all P1 on its own starting square: 16.0% of P1's answers
  are on or beside it, against 7.7% without talking (P2: 12.3% against 10.2%). These are pooled shares, given as
  description.
- **Less time** is spent roaming the upper field.
- **The earlier picture of three moments is withdrawn.** Two of its three panels illustrated patterns that did not hold
  on maps 13-35: a claimed enemy left to the teammate, and one tank holding while the other moves. Its tool
  (`tools/moments.py`) stays for later pictures.

**Decision (the author, 15 Nov about 4 am ET, "yes"):** the talk test goes into the workshop paper's team part as a
finding about measurement, framed against BattleAgentBench and the ICML 2026 paper, with no claim about collaboration
skill (`research_notes/wmac_paper_plan_2026-11-14.md`, C10).
