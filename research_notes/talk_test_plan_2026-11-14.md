# The talk test: do teammates who can talk play better together? (plan, 14 Nov 2026, before any real game)

Fixed before any real game; changes after this point are listed at the end with their reason.

## The author's decisions

The author, 14 Nov 2026:
- "they should be able to talk to each other though, if we are making them actually collab, they should collab just
  like real humans, discuss, share thoughts, make plans together and etc. and we can even test both honestly, like
  whether they can discuss or not";
- "we can run a few more haiku using our claude subscriptions but no more api cost";
- "you can keep my subscription token on the cluster and run them there";
- "we can run this extra experiment as long as everything is 'free'".

The wording of the talk version awaits the author's yes before any real game.

## The question

In team games of two copies of Haiku 5.5, does letting the teammates talk change:
- how well the team does;
- how they divide the work?

Measured against the same games without talking, and against references that cannot coordinate:
- two copies of a script;
- the independent-hunters prediction under the 20-enemy cap (`results/2026-11-14-group-checks`).

## Design

- **Two arms on the same games.**
  - (A) No talk: prompt v1.2's team rules, as in the earlier team games.
  - (B) Talk: prompt 1.2-talk.
  - Maps 1-35, variation 6 (seed 6), turn mode, 30 frames an answer, 180 s limit, Haiku 5.5 at medium effort: the
    settings of the earlier team games (`results/2026-11-02-team`).
- **The channel (prompt 1.2-talk; `python/battle_city_bench/llm/prompt.py`, `run.py`).**
  - Each answer carries a message to the teammate. It arrives at the next pause, one turn (500 ms of game time)
    later, for both, so neither waits and both are treated the same.
  - Each turn shows TEAM TALK: the last 6 messages, oldest first, with the turn each was sent.
  - Plans stay private. One model call per tank per turn, as in arm A: the arms differ only in the conversation.
  - The rules say, as fact: "Use the messages as teammates would: say what you see and what you plan, ask for help,
    and agree on who does what."
- **One route for both arms.**
  - The Claude Code command line on the Duke cluster, with the author's subscription token (`claude_cli.py`): safe
    mode, no tools, the rules as the whole system prompt, the answer format as a JSON schema, an empty working folder,
    and every API-key variable removed.
  - It adds a fixed ~900 tokens to every request, the same in both arms (measured 14 Nov).
  - The earlier team games went through the Messages API, so they are not pooled with these; they serve only as a
    check of the route for arm A.

## Measures (fixed now)

1. **Team kills a game:** B minus A, paired by map; 95% interval with the maps resampled (10,000 draws, seed 1).
2. **Same target:** the share of turns on which both teammates go for the same enemy, minus chance, as in
   `results/2026-11-14-team-fixes/tools/team_more.py`.
3. **Friendly fire:** freezes of the teammate a game (`results/2026-11-14-group-additions/tools/ff_trace.py`).
4. **Lives lost a game, and wins.**
5. **The messages (exploratory):**
   - the share of answers with a message;
   - the share naming a role or a target;
   - when one teammate says it takes an enemy, whether the other goes for that enemy less in the next answers.
6. **Route check:** arm A against the API Haiku team games on the same 35 maps: the team-kills difference.

## My predictions, written before any game

- P1. Talking lowers the same-target share (they split targets more), by at least 3 points.
- P2. Team kills do not change clearly: the interval includes zero, and the estimate is within ±2 kills. A fixed
  split of the enemies gained nothing in the script teams (-0.7).
- P3. Friendly fire does not rise.
- P4. Arm A's team kills are within 2 kills of the API team games.

## Steps, each checked before the next

1. **Free (done):**
   - the code;
   - 17 new tests;
   - a log fixture;
   - the full test suite on the cluster;
   - a dry run with two talking stand-ins.
2. The author's yes to the wording.
3. **Sample:** map 1 in both arms (2 games, about 460 answers). Read both games in full: the messages, the answers,
   the replay, the usage, any error.
4. **Batch:** maps 2-12 in both arms (22 games). Check as above.
5. **Batch:** maps 13-35 in both arms (46 games). Check.

## Usage

- Size: about 230 answers a game, so about 16,000 for all 70 games.
- Measured on 14 Nov: about $0.001-0.002 of usage an answer at list price, so about $15-30 in all. Counted against the
  subscription's limits, which all the author's Claude sessions share. Nothing is billed.
- Each batch runs with the sweep's spending cap set from list prices, so a batch that uses more than expected stops.
- Start with 4 games at a time (8 calls at once), and watch for limit messages. The player waits out a limit (turn
  mode waits for every answer, so a pause changes no result).

## What it would change in the paper

- WMAC's team part grows. Now: adding an agent without talking adds what a script that cannot coordinate adds. With
  this test: what talking adds, or that it adds nothing.
- It answers the workshop's own question directly.

## What it cannot show

- One model (Haiku).
- One kind of channel: a message a turn, arriving one turn late.
- Turn mode only.

## Changes after this point

- 14 Nov, about 11:25 pm ET: the author approved the wording ("already yes"). Next: the 2-game sample.
- 14 Nov, 11:41 pm ET: the sample was read and correct (`results/2026-11-14-talk-test/README.md`). Batch 1 (maps 2-12)
  started at 11:43 pm ET, 2 games at a time an arm.
- 15 Nov, 2:04 am ET (batch 2 submitted), after batch 1 was checked and read:
  - Batch 2 (maps 13-35) runs 8 games at once (4 an arm) instead of 4. Batch 1 had no retries and no limit messages,
    and used 1.3 cores.
  - **Added, exploratory** (the measures fixed above are unchanged):
    - "Staying put": the share of answers that keep the tank where it is, counted while it is on the field. Added
      because the talk arm did so far more often on maps 1-12 (60.7% against 43.3%).
    - The route check's wins, and a comparison of what each route reads and writes and how its tanks play
      (`tools/route_check.py`). Added because the no-talk games through the subscription won 8 of maps 1-12, against 12
      of 12 through the API.
- 15 Nov, 2:11 am ET: implemented measure 5's last part, planned before the games. Claims are found by crude word
  matches written after reading batch 1's messages ("I'll take B", "I'm going for D"; "you take B"). The window is the
  3 turns TEAM TALK shows. For each enemy a tank's text offers it: does the tank go for it, given that the teammate
  claimed it, handed it over, or said nothing, or that the tank itself claimed it? An association, not a cause.
- 15 Nov, 2:13 AM ET, **before any game of batch 2 was read** (only its file count and its unusable and retry counts were
  seen): patterns seen on maps 1-12, written down as predictions for maps 13-35 alone (23 pairs; talk minus no talk,
  paired by map, 95% intervals with the maps resampled; `tools/talk_report.py` run on batch 2's games only):
  - E1. Talking teams stay put more: the interval above 0 (maps 1-12: +17.2 points, +13.4 to +21.2).
  - E2. The two talking teammates differ more in how often they stay put (one holds, one moves): the interval above 0
    (maps 1-12: +8.0 points, +1.5 to +14.6).
  - E3. The talking team's nearer tank is nearer the eagle: the interval below 0 (maps 1-12: -2.0 cells, -4.0 to
    -0.1).
  - E4. In the talk arm, when the teammate has claimed an enemy, a tank goes for it less than with no claim: the
    interval below 0 (maps 1-12: -13.2 points, -21.3 to -4.0).
  - A prediction whose interval includes 0 on maps 13-35 is not confirmed. P1-P4 stay as written and are judged on all
    35 maps.
- 15 Nov, 3:20 am ET: batch 2 finished (46 games). 3:55 am ET: every game checked and the analyses run. 3:56 am ET: the
  subscription token was deleted from the cluster. The outcome of P1-P4 and E1-E4 is in
  `results/2026-11-14-talk-test/README.md` (final results): P2, P3, P4, E1 and E3 hold; P1, E2 and E4 do not.

