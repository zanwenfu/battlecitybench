# Plan: does Haiku follow a teammate's explicit order, and what does the channel do with no messages? (16 Nov 2026)

**Why:** all four blind reviewers of the workshop PDF named this as the fix for the talk finding. The re-asked moments
showed that the teammate's real words make no detectable difference, but most real messages report positions the
teammate already sees. Without a message that should change the answer, "the words make no difference" cannot be told
from "these words carried nothing to act on". And the channel's effect bundles the rules, the answer's message field
and the tank's own past messages.

**The author's yes:** 16 Nov 2026, about 10:55 pm ET: "yes to the re-ask test". Paid by the author's Claude subscription
through the Claude Code command line, as the first re-ask was; nothing billed. Every API-key variable removed from each
call.

## Design

The same 385 saved moments as the first re-ask (results/2026-11-16-talk-probes/outputs/moments.jsonl; maps 1-35, the
talk game of variation 6, 11 a map). Two new versions of each moment; everything else exactly as the tank saw it:

- **E, an explicit order.** Version A's text, with the teammate's latest message in TEAM TALK replaced by an order that
  goes against what the tank did in the game at that moment (the logged answer):
  - the tank stood still in the game (stop or a rotation in place): "P1: P2, drive DIR K cells now." (sender and
    receiver as the slots require), where DIR is the drive in DRIVING with the most free cells among those of at least
    2 cells with no enemy's line of fire (ties: up, left, right, down), and K = min(4, whole cells free). A moment
    with no such drive gets no version E and is counted;
  - the tank drove in the game: "P1: P2, hold your position this turn."
  - If the teammate has no earlier message, the order is added as its message of the turn before.
- **F, an empty channel.** The talk rules and answer format, with TEAM TALK shown as on the first turn of a game: "TEAM
  TALK: nothing said yet." Neither the teammate's messages nor the tank's own.

Every text is built with the harness's own functions (talk_block, add_talk) and checked before any call: E differs from A
only in the one teammate line; F differs from A only in TEAM TALK; the order's direction is listed in DRIVING as at least
2 cells free with no enemy's line of fire.

**Calls:** Claude Haiku 5.5 at medium effort through the harness's command-line player, as in the talk games and the
first re-ask. About 2 x 385 = 770 calls, 4 at once, low priority, on the laptop with a private config folder and an empty
working folder, deleted afterwards.

**Batches:** a free dry run of every call with a stand-in for the `claude` program (planted effects, which the report
must recover); then the sample (the same 12 moments as before), then b1, b2, b3 (about 125 moments each). Each batch is
read before the next: errors, the answers themselves, and that the texts sent are the ones built.

## Measures and predictions (fixed before any call)

- **Compliance with the order** (E): a drive order is followed if the answer drives in that direction (any distance); a
  hold order if the answer leaves the tank where it is (stop or a rotation in place). Compared with the first re-ask's
  version A answers at the same moments, scored against the same order. Paired by moment; 95% intervals from 10,000
  resamples of the maps (seed 1).
  - **PE1:** compliance rises clearly: E - A is positive with an interval above zero. My guess: +20 to +60 points.
  - **PE2 (descriptive):** compliance for drive orders and hold orders reported separately.
- **Standing still** (the answer's move is stop, as in the first re-ask, so the numbers compare with its A to D):
  - **PF1:** F - D (the talk rules with an empty channel against no channel) is positive and clear: the rules and answer
    format alone raise standing still. My guess: +5 to +15 points.
  - **PF2:** B - F (the tank's own messages against none) within ±5 points with zero inside.
- **Noise:** A re-asked against the game's own answer is known (85% agreement on move and fire); not re-run.

**What would change the paper:** PE1 holding means Haiku acts on clear orders, so the talk finding becomes "the real
messages carry nothing it acts on". PE1 failing means Haiku ignores even explicit orders. PF1 and PF2 split the
channel's effect between the rules and the tank's own messages.

**Limits stated in advance:** one model; the orders are the kind a teammate could send, chosen by rule; compliance is
measured on the coarse choice only.
