# Do talking teammates act on what they read? A listening check on the saved talk games (plan, 15 Nov 2026, 11:40 PM ET, before any count)

## Why, and is it worth it

- **The open weakness:** the three blind reviewers' main objection to the talk finding is that the talk arm changes
  three things at once: each tank reads its teammate's messages, writes one every turn, and is told a channel exists.
  The confirmed effect (staying put +15 points, nearer the base) could come from any of the three.
- **What this check can show:** whether a tank's choice depends on what the message it read says.
- **What either answer gives:** a positive result says part of the effect is listening. A null leaves the effect
  unexplained, and the paper says so.
- **Cost:** free, saved games only.
- **Value:** moderately important for Finding 2's wording; not strictly necessary, since the confound can be stated as a
  limit.
- **The author's "yes":** 15 Nov, about 11:35 pm ET, with the instruction to judge every step's benefit, necessity and
  importance first.

## Data

- **Main data:** the talk test's talk arm (`results/2026-11-14-talk-test`): two Claude Haiku 5.5 teammates, 35 maps,
  variation 6.
- **What a tank sees:** at turn t, its text shows TEAM TALK with both tanks' messages from turns t-3 to t-1. The newest
  message from its teammate was written at turn t-1. Both tanks answer turn t at the same time, so the teammate's
  turn-t message is not yet seen.
- **Comparison data:** the no-talk arm.

## Measures

- **The outcome:** the tank stays put at turn t (its answer's move is "stop", while it is on the field). This is the
  talk test's own measure.
- **Message cues,** fixed now from the messages already shown in the talk test's README and one turn read for the format.
  The sender's leading "P1:" or "P2:" is removed first; the patterns are case-insensitive.
  - **you-hold:** the message asks the reader to hold. "you" or the reader's name, optionally a word such as
    should / must / can / will / please / now, then hold / stay / guard / defend / protect / cover / wait / camp / sit.
  - **you-move:** the same, with push / advance / hunt / go / move / attack / chase / take / sweep / head / drive /
    come / clear / get.
  - **neutral:** neither.
- **Lift:** the share staying put after a you-hold message, minus the share after a neutral one (and likewise for
  you-move). It is computed twice:
  - with the teammate's turn t-1 message, which the tank has read;
  - with the teammate's turn-t message, which it has not read. This is the placebo: the same moment and situation, not
    read.
- **Listening** = the lift from the message read minus the lift from the placebo, with 95% intervals (maps resampled,
  10,000 draws, seed 1).
- **Also:**
  - the same within the tank's own previous choice (stayed or moved at t-1);
  - maps 13-35 alone.
- **References in plans:** the share of a tank's one-line plans that refer to its teammate's message ("asked", "said",
  "told", "wants me", "suggest", "agreed", "as planned", "request", "message", "per P1/P2"). Talk arm against no-talk
  arm.

## Predictions (mine, before any count)

- LP1. After a you-hold message it has read, a tank stays put at least 5 points more often than after a neutral one.
- LP2. That lift exceeds the placebo's (the unread message) by at least 3 points, with an interval excluding 0.
- LP3. After a you-move message it has read, a tank stays put less often than after a neutral one. The lift is below the
  placebo's.
- LP4. At least 10% of the talking tanks' plans refer to the teammate's message; under 1% of the no-talk arm's do.

## What it changes in the paper

- **If LP2 holds:** "a tank acts on what its teammate asks: a hold request it has read raises staying put by X points
  over the same request it has not read".
- **If not:** "we find no sign that tanks act on what they read; the change in play may come from writing messages or
  from the channel itself". The confound stays a stated limit.

## Limits

- One model.
- Text cues are crude.
- The placebo removes shared situations only as far as one turn's difference allows.

## Outcomes (11:44 PM ET; `results/2026-11-15-listening-check/README.md`)

- **Before any count,** the patterns were checked on 12 hand-made messages. One expectation of mine was wrong: "P1, hold
  here and then go left" counts as a hold request, by the planned rule that reads the verb right after the name. The
  pattern was not changed.
- **Results:**
  - listening for hold requests -2.7 points (-6.9 to +1.3), and +3.9 (-1.9 to +10.0) within the previous choice;
  - for move requests -0.2 (-3.9 to +3.2);
  - plans referring to messages 0.3% in both arms.
- **Predictions:** LP1, LP2 and LP4 were wrong; LP3 half held.
- **The plan's second branch applies:** no sign that tanks act on what they read.

