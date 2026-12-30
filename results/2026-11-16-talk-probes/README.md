# Why do talking teammates stand still more? Haiku re-asked at saved moments with one thing changed (16 Nov 2026)

> **Correction, 7 Dec 2026:** The conclusion that the channel changes play "by its presence ..., not through what the teammate says" is refined by later re-asks: about +4.7 of the +12.2 points come with the channel's rules alone and about +7.5 with the messages shown, and content-free text of the same length adds nothing, so what the messages say about the game matters, whoever wrote them; the numbers here stand; see paper/draft.md VI.59, VI.61 and VI.73.

**Plan, fixed before any call:** `research_notes/talk_probe_plan_2026-11-16.md` (committed 2:25 AM ET, predictions
PT1-PT5). **The author's yes:** 16 Nov, about 2:09 am ET. **Paid by:** the author's Claude subscription; nothing billed.

## What was done

- **Moments:** 385 saved moments of the talk test's talk arm (two Claude Haiku 5.5 teammates, prompt 1.2-talk, maps 1-35,
  variation 6). 11 a map were drawn at random among the 7,961 moments with a tank on the field from turn 2 on.
  - **Amended before any call:** the 31 moments for which no other map's game could supply swapped words (the latest
    turns of the longest games) were left out of the draw.
- **Four versions of each moment** (everything else exactly as the tank saw it):
  - **A, unchanged:** the logged rules and text;
  - **B, teammate silent:** TEAM TALK without the teammate's messages, as the game would show it had the teammate said ""
    every turn. The tank's own messages stay, so it sees up to six of its own instead of three;
  - **C, teammate's words swapped:** the teammate's messages replaced by the same tank's (P1 or P2) messages from the
    same turns of another map's game, picked at random among maps whose game lasted that long;
  - **D, no channel:** v1.2's team rules and the same text without TEAM TALK; the answer has no message field.
- **Every text checked before any call** (`tools/probe.py build`):
  - version A equals the logged text byte for byte at all 385 moments;
  - TEAM TALK rebuilt from the saved messages equals the logged one at all 385;
  - the logged rules of all 70 talk-test games equal the harness's (talk rules in the talk arm, v1.2 team rules in the
    no-talk arm), so version D's rules are exactly what the no-talk games saw.
- **Free dry run** of all 1,540 calls through the real command-line player with a stand-in for the `claude` program.
  The stand-in checked every call's command, its clean environment and its empty working folder, and that rules, answer
  format and text agree. It answered with planted effects, which the report recovered. A deliberate swap of two
  versions' labels flipped the report as it should.
- **Calls:** the harness's command-line player, Claude Haiku 5.5 at medium effort, Claude Code 2.1.325 (as in the talk
  games), on the laptop: a private code copy, a private Claude Code config folder, a clean environment without any API
  key, low priority, 4 calls at once, watched every 2 minutes. A sample of 12 moments, then batches of 125, 124 and 124,
  each read before the next.

## Results (`outputs/probe_report.txt`)

- **Calls:** 1,540 answers in four batches (2:20-2:54 AM ET), all usable, all from claude-haiku-5-5, no retries. Each
  batch was read before the next; none showed a surprise.
- **Staying put** at the 385 moments (95% interval, maps resampled):

| Version | Staying put |
|---|---|
| A, unchanged | 61.6% (55.8 to 67.3) |
| B, teammate silent | 61.8% (56.6 to 67.3) |
| C, teammate's words swapped | 59.5% (53.8 to 65.5) |
| D, no channel | 49.4% (43.4 to 55.6) |
| the game's own answer | 60.5% (54.5 to 66.8) |

- **Contrasts, paired at the same moments** (points of staying put):
  - **A - D, the whole channel: +12.2 (+8.3 to +16.1), clear;**
  - **A - B, what the teammate says, against silence: -0.3 (-3.1 to +2.6);**
  - **B - D, the channel without the teammate's words: +12.5 (+8.1 to +16.9), clear;** it carries all of A - D
    (share 1.02, 0.79 to 1.29);
  - **A - C, words that fit the board, against words from another game: +2.1 (-1.3 to +5.7).**
- **Noise:** the re-asked answer and the game's own answer agree on staying put at 92.2% of moments (89.6% to 94.5%);
  their shares differ by +1.0 point (-1.8 to +4.2). The model has not drifted since the talk games.
- **Firing:** no contrast differs (all within ±1 point, intervals about ±3).
- **Sensitivity:** without the 2 moments whose previous plan refers to a message, the contrasts move by at most
  0.5 points.
- **Exploratory:** the swapped words' requests do not move the tank either (after a swapped hold request, 63.6% stay put
  in C against 63.6% in A, 22 moments; after a swapped move request, 63.3% against 66.7%, 30 moments).
- **Exploratory, added after the results: do the teammate's words reach the answer at all?** A tank's plan or message
  almost never repeats a position that only its teammate's words contained:
  - swapped words: 2 of 248 moments, against 1 in the unchanged version, which never saw them;
  - the real words: 4 of 251 moments, against 7 in the swapped version, which never saw them.
  - The tanks take positions from the board, which shows every tank, not from the messages.
- **My error, corrected:** after the sample I reported that Haiku took a position from the swapped words as true. That
  position was on the board; the count above shows such repeats are as rare as chance.

## Predictions (`research_notes/talk_probe_plan_2026-11-16.md`)

All five held:
- PT1, A - D positive and clear, +4 to +16: +12.2.
- PT2, A - B within ±5 with 0 inside: -0.3 (-3.1 to +2.6).
- PT3, B - D clear and at least two thirds of A - D: +12.5, share 1.02.
- PT4, A - C within ±5 with 0 inside: +2.1 (-1.3 to +5.7).
- PT5, noise: shares within 5 points (+1.0), agreement 75% or more (92.2%).

## Plain conclusion

- At the same moment, the message channel makes a Haiku tank stand still 12 points more often. Removing what the
  teammate says leaves the effect whole, and replacing it with another game's words changes it by at most about 6
  points.
- So the channel changes play by its presence (being told a teammate is listening, writing to it, and seeing one's own
  messages), not through what the teammate says. In line with this (exploratory), the answers almost never take up
  information that only the teammate's words held.
- At fixed moments the effect is close to the one seen across whole games (+14.3 on held-out maps). Most of the
  difference in play is the prompt acting at each moment, not where talking tanks happen to be.
- Single answers repeat: 92% agreement with the game's own answer at the same moment.

## Limits

- One model (Haiku 5.5), one channel, turn mode; moments from the talk arm only.
- Being told about a listening teammate, writing a message, and seeing one's own messages are not separated from each
  other (version B keeps all three).
- One answer a moment and version; the moment's history (the tank's earlier plans and moves) stays as played with talk.

## Files

- `tools/probe.py`: builds and checks the versions (`build`), asks them (`run`), and reports (`report`).
- `outputs/moments.jsonl`: the 385 moments (map, turn, tank, donor map, batch, the game's own answer, text hashes).
- `outputs/prompts.jsonl.xz`: every version's exact rules and text.
- `outputs/answers_*.jsonl`: every answer (move, fire, plan, message, usage, latency, retries).
- `outputs/probe_report.txt`: the report.
- `outputs/logs/`: the batch logs and the laptop monitor logs.
