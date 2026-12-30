# Do talking teammates act on what they read? A listening check on the saved talk games (15 Nov 2026, free)

- **Plan:** fixed and pushed before any count (`research_notes/listening_check_plan_2026-11-15.md`, 11:40 pm ET), after
  the author's "yes".
- **What it addresses:** the blind reviewers' main objection to the talk finding. The talk arm changes three things at
  once (reading messages, writing them, being told a channel exists), so the change in play could come from any of
  them.
- **Cost and checks:** no game, no model, nothing spent. The message patterns were checked on hand-made messages before
  any count.

## The design (`tools/listening.py`)

- **What a tank has and has not read:** at turn t a tank has read its teammate's messages up to turn t-1. Both tanks
  answer turn t at once, so the teammate's turn-t message, written in the same situation, is unread.
- **Requests:** a message asks the reader to hold (you / the reader's name, then hold, stay, guard, defend, cover...) or
  to move (push, go, take, hunt...).
- **Lift:** the share of turns the reader stays put after a request, minus after a neutral message. It is computed for
  the message read and for the unread one (the placebo).
- **Listening:** the difference between those two lifts.

## Results (`outputs/listening.txt`)

7,961 tank-turns on the field, 35 maps; 95% intervals with the maps resampled.

- **Requests are rare.** Of the messages read, 333 ask the reader to hold, 851 ask it to move and 6,774 are neutral.
- **A hold request changes nothing beyond the situation.**
  - After one it has read, a tank stays put 59.5% of the time; after a neutral message, 62.0%.
  - Listening is -2.7 points (-6.9 to +1.3).
  - Within the tank's own previous choice it is +3.9 (-1.9 to +10.0).
  - On maps 13-35 alone: -4.5 (-9.9 to +0.4).
- **A move request changes nothing beyond the situation either.** The tank stays put less (57.7%), but just as much
  after the unread request: listening -0.2 (-3.9 to +3.2).
- **Plans almost never mention the messages.** 0.3% of the talking tanks' plans contain a reference word, the same as in
  the no-talk arm (0.3%), so it is noise from the word list ("as planned"). One example of a real reference: "Leave the
  star to P1, as they asked".
- **What the messages say** (exploratory, `outputs/exploratory.txt`):
  - 74% give a position;
  - 43% name an enemy;
  - 23% say the sender itself holds or guards;
  - 14% ask the reader to hold or move.

## The predictions

- **LP1 wrong:** no lift of 5 points after a hold request read.
- **LP2 wrong:** no listening beyond the placebo.
- **LP3 half held:** a move request goes with less staying put, but no more than the placebo.
- **LP4 wrong:** plans referring to messages 0.3%, not at least 10%.

## What it means for the paper

The plan's second branch applies: we find no sign that tanks act on what they read.
- The talking teammates write a message in almost every answer, mostly reports of their own position and of enemies.
- The talk arm stands still more overall (61% against 46%) and keeps nearer the base, but not in response to requests.
- Together with the earlier result that claims ("I'll take E") were not respected on new maps, the change in play comes
  with the channel, not through what is said in it.
- Whether it comes from writing messages or from being told a teammate is listening is not tested. A placebo arm
  (messages written but never delivered) would tell.
- **Finding 2, to be worded when writing:** letting teammates talk changes how they play, not their score, and not
  through listening.

## Limits

- One model.
- Crude text patterns; requests are rare (4% hold, 11% move).
- Only staying put is tested as a response. Other responses, such as targeting a reported enemy, are not.
- The placebo removes shared situations only as far as one turn allows.
