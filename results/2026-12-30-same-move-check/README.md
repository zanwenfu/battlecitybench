# Does the teammate's message change which move Haiku makes? (30 Dec 2026, 7:27 pm PT)

**Question.** The paper measures how often Haiku stands still. A fresh reader asked whether the teammate's words change *which* moments it stands still at, even if the share stays the same.
**Data.** The 385 re-asked moments of `results/2026-11-16-talk-probes` (saved answers; no new model call, no cost).
**Method.** Haiku answered each moment twice with the real messages: in the game and in the re-ask (A). The share of moments where these two answers agree is the noise of asking twice. The share where version B, C or D agrees with them is averaged over both answers. Not planned: chosen after the data were known.
**Result.** `outputs/same_move.txt`. Same move: 89.4% for the same text asked twice; 86.8% with the teammate's messages from another match (C; -2.6 points, -5.8 to +0.5, not detectable); 79.1% without the channel (D; -10.3 points, detectable).
**Reading.** The teammate's latest words change fewer moves than the channel as a whole, and we do not detect that they change any. It fits the paper's claim, and it goes into Section 5.
**Correction the same evening.** The first version compared C only with the re-asked answer (A) and found a detectable 3.9 points. The fact checker showed that against the game's own answer the difference is 1.3 points, so the choice of answer made the result. The average of both is used now.
**Limits.** One model, one answer a moment and version, the tank's own plan and messages kept.
