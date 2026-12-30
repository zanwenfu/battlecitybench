# Why do talking teammates stand still more? Re-asking Haiku at saved moments with one thing changed (plan, 16 Nov 2026, 2:25 AM ET, before any call)

## Why, and is it worth it

- **The open weakness:** the talk arm changes three things at once. Each tank reads its teammate's messages, writes one
  every turn, and is told a teammate is listening. The confirmed effect (staying put +14.3 points on held-out maps,
  nearer the base) could come from any of them, or from where the talking tanks happen to be.
- **What the saved games already show:** the extra standing still is there at turn 1, before any message is read
  (+8.6, +2.9 to +15.7). The observational listening check found no detectable response to requests. Both are indirect.
- **What this test adds:** an intervention. The same moment is asked again with one thing changed, so differences
  are caused by that change, not by where the tanks are.
- **Benefit:** answers all three reviewers' talk objection by experiment, for the part about reading.
- **Necessity:** not strictly necessary; the current wording states what is known.
- **Importance:** moderate.
- **The author's "yes":** 16 Nov, about 2:09 am ET, to this test (about 1,500 calls on the subscription, on the laptop as
  last time) with the free polish alongside.

## Data and moments

- **Source:** the talk test's talk arm (`results/2026-11-14-talk-test`): two Claude Haiku 5.5 teammates, prompt
  1.2-talk, maps 1-35, variation 6.
  - Each turn record holds the exact text each tank was given, its answer and the message it sent.
  - Each game's first record holds both tanks' rules.
- **Eligible moments:** a tank on the field at turn 2 or later, in the talk arm. There are 7,961; every one has at
  least one message from its teammate in TEAM TALK.
- **Sample:** 11 moments a map, drawn at random (seed 2026-11-16) among the eligible ones, both tanks pooled.
  - 385 moments in all.
  - Fixed by the tool before any call; the list is saved with the results.

## The four versions of each moment

Everything not named here stays exactly as the tank saw it: the rules, the board, its last turns, its own plan, and
its own messages.

| Version | What the tank is given | What it isolates |
|---|---|---|
| A, unchanged | the exact rules and text from the game | the baseline at this moment, and noise against the game's own answer |
| B, teammate silent | TEAM TALK without the teammate's messages: as if the teammate had said "" every turn; the tank's own messages stay | what the teammate says |
| C, teammate's words swapped | the teammate's messages replaced by the same tank's (P1 or P2) messages from the same turns of another map's game, picked at random (seed 2026-11-16) among maps whose game lasted that long and whose teammate spoke in the last 3 turns before t | whether the words must fit the board |
| D, no channel | v1.2's team rules (no talk) and the same text without TEAM TALK; the answer has no message field | the whole channel: told of it, writing, reading |

- **How each text is built:** with the harness's own functions (`talk_block`, `add_talk`, `build_rules`), from the saved
  messages. Built in the same way, version A must equal the logged text byte for byte at every moment, and the
  logged TEAM TALK must equal the rebuilt one. That proves the rebuild.
- **Version D's rules** must equal, byte for byte, the rules logged in the no-talk arm's games for the same tank.
- **The answer format** is the harness's: with a message (A, B, C) or without (D).

## Running

- **Player:** the harness's command-line player, Claude Haiku 5.5, medium effort: the talk test's exact settings.
  - Claude Code 2.1.325, as in the talk games (the cluster's and the laptop's).
  - The author's subscription, every API-key variable removed. Nothing is billed.
- **Laptop recipe (as batch B):**
  - a private code copy outside the repository;
  - a private Claude Code config folder, deleted after;
  - a clean environment with no API keys;
  - low priority, at most 4 calls at once, watched every 2 minutes (load, free memory, heat).
- **Order:** each batch holds whole moments (all four versions), asked in random order.
- **Batches:** a sample of 12 moments (48 calls), then batches of 125, 124 and 124 moments. Each batch is read before
  the next: errors, retries, the model named in every answer, stopping shares by version, and about ten answers per
  version read in full.
- **Stop at the first surprise:**
  - more than 2% of answers unusable;
  - any answer from another model;
  - version A's stopping share more than 15 points from the game's own answers at the same moments;
  - a heat warning, or free memory under 15%.
- **Nothing kept that names the token, the laptop's paths or the session.** Each record keeps the moment, version,
  move, fire, plan, message, usage, latency and retries only.

## Measures

- **Outcome:** the tank stays put (its answer's move is "stop"): the talk test's own measure.
- **Contrasts** (each paired at the same moments, in points of the share staying put):
  1. **A − D, the whole channel at fixed moments.**
  2. **A − B, what the teammate says** against a silent teammate.
  3. **B − D, the channel without the teammate's words** (being told, writing, and the tank's own messages).
  4. **A − C, whether the words must fit the board.**
- **Intervals:** 95%, maps resampled with their moments (10,000 draws, seed 1). "Clear" means the interval excludes 0.
  No adjustment for four contrasts. Each contrast answers its own question, and with 385 moments the smallest clear
  effect is about 8 points (my estimate, from about 30% discordant pairs).
- **Also reported:**
  - noise: the share of moments where A and the game's own answer agree on staying put, and their stopping shares;
  - firing, for each contrast;
  - unusable answers by version.
- **Sensitivity:** without moments whose previous plan refers to the teammate's message (0.3% of the talk arm's plans).
  Those plans would carry words into B, C and D.
- **Exploratory, marked so:** in C, staying put by the swapped message's request (the listening check's you-hold /
  you-move patterns). Expect few you-hold messages (about 4%).

## Predictions (mine, before any call)

- **PT1.** A − D is positive and clear, between +4 and +16 points: at the same moment, the channel makes a tank stand
  still more often.
- **PT2.** A − B is small: within ±5 points, interval including 0.
- **PT3.** B − D is positive and clear, and at least two thirds of A − D.
- **PT4.** A − C is small: within ±5 points, interval including 0.
- **PT5.** Noise: A's stopping share is within 5 points of the game's own answers at the same moments, and they agree
  on staying put at 75% or more of moments.

## What each outcome changes in the paper

- **PT1, PT2, PT4 hold:** Finding 2 says, by experiment, that the channel's effect on play comes from its presence
  (being told of a listening teammate and writing to it), not from what the teammate says.
- **A − B clearly positive:** part of the effect is reading. C then tells words that fit the board from any words.
- **A − D near 0:** at later moments the channel does not change the choice directly. The difference in play then lies
  in where talking tanks are, set by early play (turn 1: +8.6).
- **Either way:** this measures listening by intervention. It does not separate writing from being told; that limit
  stays stated.

## Cost and output

- **Calls:** 385 moments x 4 = 1,540 Haiku calls through the subscription.
  - About $1.30 at list price, from the talk arm's $0.0008 an answer. Nothing billed.
  - About an hour of calls at 4 at once.
- **Saved to** `results/2026-11-16-talk-probes/` (tool, moments, answers, report), with a block in `paper/draft.md`.
  Copied to Drive and checked.
