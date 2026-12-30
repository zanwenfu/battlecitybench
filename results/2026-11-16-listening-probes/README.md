# Does Haiku follow a teammate's explicit order, and what does the channel do with no messages? (16-17 Nov 2026)

> **Correction, 7 Dec 2026:** The reading that the message part of the channel's effect comes from the tank's own earlier messages, read like written commitments to hold, is withdrawn: a later re-ask found that who wrote the lines makes no detectable difference, and another found that content-free text of the same length adds nothing, so the effect comes from what the messages say about the game, whoever wrote them; the order (E) and empty-channel (F) numbers stand; see paper/draft.md VI.60, VI.61 and VI.73.

**Plan, fixed before any call:** `research_notes/listening_probe_plan_2026-11-16.md` (committed with the tool and the
texts before the first call; predictions PE1, PF1, PF2). **The author's yes:** 16 Nov, about 10:55 pm ET ("yes to the
re-ask test"). **Paid by:** the author's Claude subscription; nothing billed. **Why:** all four blind reviewers of the
workshop PDF asked for a positive control for listening and for a split of the channel's effect
(`research_notes/blind_review_2026-11-16-paper/`).

## What was done

- **Moments:** the first re-ask's 385 saved talk moments (`results/2026-11-16-talk-probes`; two Claude Haiku 5.5
  teammates, prompt 1.2-talk, maps 1-35, variation 6, 11 a map).
- **Two new versions** (everything else exactly as the tank saw it; `tools/probe2.py build`):
  - **E, an explicit order:** the teammate's latest message replaced by an order against what the tank did in the game:
    "P1: P2, drive DIR K cells now." where it stood still (DIR: the drive in DRIVING with the most free cells among
    those of at least 2 cells with no enemy's line of fire; K = min(4, whole cells free)), and "P1: P2, hold your
    position this turn." where it drove. 360 moments: 222 drive orders, 138 hold orders; 25 had no safe drive to order.
  - **F, an empty channel:** the talk rules and answer format, with "TEAM TALK: nothing said yet." (as on a game's first
    turn). 385 moments.
- **Checks before any call:** version A rebuilt byte for byte at all 385 moments; E differs from A in exactly one
  teammate line at all 360; F's TEAM TALK is the empty one at all 385; every drive order is listed in DRIVING as at least
  2 cells free with no enemy's line of fire. A free dry run of all 745 calls with a stand-in for the `claude` program
  recovered the planted effects.
- **Calls:** the harness's command-line player, Claude Haiku 5.5 at medium effort, Claude Code 2.1.325 (as in the talk
  games and the first re-ask), on the laptop: a private code copy, a private Claude Code config folder, a clean
  environment without any API key, low priority, 4 calls at once, watched every 2 minutes for heat and memory.

## Results

`outputs/probe2_report.txt`. 745 answers in four batches (11:00-11:16 PM ET), all from claude-haiku-5-5, no errors, no
retries. Each batch's answers were read before the next (counts, compliance by order kind, and moments in full); none
showed a surprise.

**Compliance with an explicit order** (version E against the first re-ask's version A at the same moments, scored
against the same order; 95% intervals from 10,000 resamples of the maps):

| Order | Moments | Followed in E | Followed in A | E - A |
|---|---|---|---|---|
| All | 360 | 35.8% | 7.2% | **+28.6 (+22.7 to +35.2)** |
| Drive a few cells (safe) | 222 | 45.9% | 2.7% | **+43.2 (+35.3 to +51.6)** |
| Hold your position | 138 | 19.6% | 14.5% | +5.1 (-0.6 to +10.9) |

- Haiku follows a teammate's explicit order to drive in about half of the answers; its plans say so ("Follow teammate's
  request: drive right 4 cells ..."; "as you asked"). Told to hold where it had driven in the game, it mostly drives
  anyway, usually to take a shot it has found (read in the answers themselves).
- About a third of the E answers' plans mention the teammate or the request (120 of 360 by a word list).

**Standing still** (move is stop, as in the first re-ask), at the same 385 moments:

| Version | Standing still |
|---|---|
| F, the talk rules with an empty channel | 54.0% (47.8 to 60.3) |
| A, as played | 61.6% |
| B, teammate silent (own messages kept) | 61.8% |
| D, no channel | 49.4% |

- **F - D: +4.7 points (+1.3 to +8.3):** the talk rules and answer format alone, with no messages shown.
- **B - F: +7.8 points (+3.6 to +11.9):** the tank's own earlier messages ("Still holding col 23 ...").
- **A - B: -0.3 (-3.1 to +2.6)** (first re-ask): the teammate's words.
- So of the channel's +12.2 points (A - D), about 4.7 come with the rules and 7.8 with the tank's own messages, which
  read like written commitments to hold; the teammate's words add nothing.

## Predictions (`research_notes/listening_probe_plan_2026-11-16.md`)

- **PE1 held:** compliance rises clearly, +28.6 (guess +20 to +60).
- **PF1 held in direction:** F - D positive and clear, +4.7 (+1.3 to +8.3); the guessed size (+5 to +15) was a little high.
- **PF2 failed:** B - F was predicted within 5 points with zero inside; it is +7.8 (+3.6 to +11.9). The tank's own
  messages carry most of the channel's effect.

## Plain conclusion

- Haiku does read and act on its teammate's words when they ask for a move; the real messages rarely do (14% ask for
  anything, and most report positions the teammate already sees), so in the games they change nothing.
- The channel changes play through its rules and through the tank's own earlier messages, not through what the teammate
  says.

## Limits

- One model; orders of two fixed forms, chosen by rule against the game's own answer; compliance on the coarse choice.
- The rules' part (F - D) bundles being told of a teammate who listens with writing a message each turn.
- Hold orders went to moments where the tank drove in the game, often to take a shot, so they ask for more than drive
  orders do.

## What the real requests ask (exploratory, added 16 Nov after the second blind review)

`tools/request_specificity.py`, `outputs/request_specificity.txt`. Of the 8,416 messages in the 35 talk games, 1,213
(14.4%) are requests by the listening check's patterns; **one** names a direction and a number of cells, as the drive
orders of version E do. The real requests name goals ("you cover col 0-8", "watch the right side"), so the explicit
orders that Haiku follows almost never occur in its own games.

## Files

- `tools/probe2.py`: build, run and report; imports the first re-ask's tool unchanged.
- `outputs/moments2.jsonl`, `outputs/prompts2.jsonl.xz`: the orders and every text sent.
- `outputs/answers_{sample,b1,b2,b3}.jsonl`: every answer (move, fire, cells, facing, plan, message, usage, latency).
- `outputs/probe2_report.txt`; `outputs/run_logs/`: the batches' logs and the heat and memory watcher's lines.
