# The re-ask without the tank's own plan: plan fixed before any answer (Mon 14 Dec 2026, about 5:51 pm ET)

**Why.** Both WMAC reviewers note that each re-asked tank keeps the plan it wrote
while talking ("YOUR PLAN FROM LAST TURN: ..."), and that plan often already says to hold, so the "no channel" version
is not a clean baseline. The author said yes to this test on Mon 14 Dec, about 5:47 pm ET (item 2 of
`research_notes/review_response_plan_2026-12-14.md`), free on the subscription.

**What is asked.** At the same 385 saved moments as the November re-asks (`results/2026-11-17-content-probes/outputs/
moments4.jsonl`), Claude Haiku 5.5 at medium effort, through the Claude Code command line on the author's subscription
(every API-key variable removed), with the November tool's settings, answers six versions:
- **A, N, D:** byte for byte the stored prompts of the first re-ask (A as played, D no channel;
  `results/2026-11-16-talk-probes/outputs/prompts.jsonl.xz`) and of the content re-ask (N, every message replaced by
  content-free text of the same length; `results/2026-11-17-content-probes/outputs/prompts4.jsonl.xz`).
- **A0, N0, D0:** the same three prompts with the one line `YOUR PLAN FROM LAST TURN: <the tank's plan>` replaced by
  `YOUR PLAN FROM LAST TURN: (none yet)`, which is what every tank sees on its first turn. Nothing else changes.

A, N and D are answered again in this run, not taken from November: Claude Code is now 2.1.347 (2.1.325 then), so all
six versions come from the same program and day. The November answers are used only for a drift check.

**Measure.** Staying put (the move is "stop"), as in November.

**Planned tests** (paired at the same moments; 95% interval with maps resampled; exact sign-flip p by map; Holm over 2):
- **Q1, the channel without the plan:** A0 - D0 > 0.
- **Q2, the real words without the plan:** A0 - N0 > 0.

**Predictions** (written before any answer): both positive and detectable, each smaller than with the plan (November:
A - D +12.2, A - N +7.8).

**Reported beside them, not tested:** A - D and A - N in this run; the change from keeping the plan to removing it
((A - D) - (A0 - D0), (A - N) - (A0 - N0)); A, N and D now against November (drift).

**What changes the paper.** If Q1 holds, the channel effect does not need the kept plan. If Q1 fails, the paper states
the channel effect only "with the tank's plan kept" and says the plan carries part of it; the same for Q2 and the
real-words effect. Either way the result goes into the paper's talk section and answers the reviewers.

**Steps.** A dry run with the November tool's stand-in for the command line (no model called). Then a 22-moment sample (the 10 moments of
November's sample batch plus 12 drawn with a fixed seed; 132 answers), read in full: every version shows what it should, the plan line is replaced exactly once, the answers
parse. Then the rest in the November batches, each read before the next. 4 calls at once at low priority on the
laptop; about 2,310 answers, about an hour in all; nothing billed.
