# Plan: does the channel's effect come from any text, or from what the messages say? (17 Nov 2026, about 9:05 PM ET)

**Why:** the senior reviewer (`research_notes/blind_review_2026-11-17-paper3/review_senior.md`, M2): every version that raises
standing still shows Haiku's own talk, and most of it is about holding or guarding (75% of the messages in the re-asked
windows hold a holding word, against 47% of Luna's messages), so "message text shown at all" cannot be told from "talk
about holding makes it hold". **The author's yes:** 17 Nov, about 8:45 PM ET ("yes to all", to step 2: re-ask the 385
saved moments with neutral text, with the holding language removed, and with Luna's messages; the exact texts shown to
the author before any call).

## Design

- **Moments:** the first re-ask's 385 saved talk moments (`results/2026-11-16-talk-probes`), as in every re-ask since.
- **Tool:** `results/2026-11-17-content-probes/tools/probe4.py` (build, run, report); texts in `outputs/prompts4.jsonl.xz`.
- **New versions** (everything outside TEAM TALK is version A's text byte for byte; checked at all 385 moments):
  - **N, neutral text:** A's six lines, with the same turns and authors, each message replaced by content-free sentences
    of about the same length ("Message received.", "Thanks for the update." ...; 12 sentences, no position, enemy,
    direction, plan, holding or moving word). Total length 99.4% of A's.
  - **S, holding language removed:** A's lines, each sentence with a holding word (hold, guard, stay, wait, defend,
    protect, cover, camp, sit, anchor, park, stand still, stand by) replaced by content-free sentences of about its
    length; every other sentence as written. 2,167 sentences replaced; 75.6% of the 2,290 messages touched. Total length
    99.3% of A's.
  - **L, Luna's words:** version C (the teammate's lines swapped for those of another map's game, same turns), with the
    swapped lines taken from GPT-6 Luna's talk game on the same donor map instead of Haiku's (349 moments; 36 from
    another Luna map whose game lasted long enough). The tank's own lines as in A.
- **Calls:** 3 x 385 = 1,155, Claude Haiku 5.5 at medium effort through the command line on the author's subscription,
  as every earlier re-ask (no API cost); a dry run with a stand-in first, then the 12-moment sample read in full, then
  batches b1-b3.
- **Comparisons** (points of staying put at the same moments; 95% intervals, maps resampled; exact sign-flip p by map;
  Holm over PC1-PC4, and the four join the paper's planned family):
  - **PC1:** N - F, content-free text over the empty channel (does any text raise standing still?);
  - **PC2:** A - N, the real words over content-free text (does content add to it?);
  - **PC3:** A - S, holding language (does talk about holding add to it?);
  - **PC4:** C - L, Haiku's words over Luna's from the same donor game (does the author's style matter?).

## Predictions (fixed before any call)

- **PC1:** positive, smaller than A - F (+7.5); guess +2 to +6.
- **PC2:** positive; guess +2 to +6.
- **PC3:** positive; guess +2 to +6.
- **PC4:** positive or near 0; guess 0 to +4.
- Reading: PC1 clear and PC2 near 0 means any text drives it; PC1 near 0 and PC2 clear means content drives it; PC3 clear
  means talk about holding drives it in particular.

## What it changes in the paper

- The talk section's claim about what in the channel matters, and the abstract's "whenever messages are shown, whoever
  wrote them", are rewritten to whichever reading the results support, with this check named; the share of holding
  language (Haiku 75%, Luna 47%) is reported either way.
