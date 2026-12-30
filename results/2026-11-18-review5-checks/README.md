# Checks for the fifth blind review (18 Nov 2026; free; saved records only)

**Why:** the fifth blind review (`research_notes/blind_review_2026-11-18-paper5/review_senior.md`) asked whether dropping
the turns with the enemy miscount changes any result (m6), and for games needed as functions of an assumed effect instead
of post-hoc counts (M3). **The author's yes:** "yes to both" (18 Nov, about 1:35 AM ET; the free fixes and the positive
control). **Cost:** none; no game is played and no model is called. **Tool and output:** `tools/review5_checks.py`,
`outputs/review5_checks.txt`.

## Results

**1. The miscount at the re-asked moments.** 47 of the 385 moments (12.2%) show enemy counts that do not sum to 20.
Leaving them out moves no re-ask contrast by more than 0.6 points (points of staying put; maps resampled):

| Contrast | All 385 moments | Without the 47 |
|---|---|---|
| A - D, the channel | +12.2 | +12.1 |
| A - F, messages over the empty channel | +7.5 | +7.4 |
| F - D, the rules text | +4.7 | +4.7 |
| A - N, real words over content-free text | +7.8 | +7.4 |
| N - F, content-free text over the empty channel | -0.3 | +0.0 |
| A - S, holding language | +3.6 | +3.3 |
| A - C, real words over another game's | +2.1 | +2.7 |
| C - L, Haiku's words over Luna's | 0.0 | -0.6 |

**2. Games needed for an assumed effect** (normal approximation):
- Team comparisons of wins (standard errors over 105 paired games 4.4 to 6.6 points): the smallest difference detected
  with 80% power is 21 to 32 points at 35 games, 12 to 18 at 105 and 9 to 13 at 210; a true difference of 5 points needs
  640 to 1,430 paired games, 10 points 160 to 360, 15 points 70 to 160.
- Head-to-head pairs: the two games of a map share a winner 63% of the time in the close pairs against 54% if
  independent, a correlation of 0.20 (design effect 1.20). For two arenas to agree on the leader 95% of the time, a true
  edge of 70% of games needs about 24 games a pair, 65% about 45, 60% about 110 and 55% about 450; a pair with no true edge
  never reaches agreement.

## Also checked for the review (web, 18 Nov)

- Zhang and Emu (2026, arXiv 2607.26773) audit hidden-state (latent) messages between LLM agents on reasoning benchmarks
  (Qwen3 models; GSM8K, ARC-C, MATH-500) with controlled replacements, among them a message from another example: the
  paper's description is corrected.
- Gong et al. (2026, arXiv 2609.36855), "When Upstream Messages Override Correct Answers", compares no message, the
  original message and one with the opposite conclusion: added as a precedent for the planted orders.

## Files

- `tools/review5_checks.py`; `outputs/review5_checks.txt`.

## Correction, 18 Nov evening (a number check of the paper)

The miscount check above covers eight contrasts (A-D, A-F, F-D, A-N, N-F, A-S, A-C, C-L); its largest move, 0.6 points, is
right for those. Leaving the same 47 moments out of the other planned contrasts moves them up to 1.0 point (H-F +5.5 to
+4.4; A-H +2.1 to +3.0; A-B, G-F 0.6; B-D, B-F 0.5), recounted by the paper's number check. The paper now says "by more
than about 1 point".
