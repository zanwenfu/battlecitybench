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

## Addendum: Sol at the same moments (Mon 14 Dec 2026, about 9:40 pm ET; written before any Sol answer)

**Why.** Both reviewers asked whether a top model would use the channel differently (for example
Opus 5.5 or GPT-6.1 Sol). The author said yes to setting this up (8:56 pm ET) and
to the key route by signing in (9:37 pm ET); the sample and the full run each wait for their own yes.

**What is asked.** GPT-6.1 Sol answers only the three plan-removed versions, A0, N0 and D0, at the 385 moments (1,155
answers), since the Haiku run showed these are the clean comparison, and with the plan kept Sol would continue Haiku's
plan. Sol's settings are the paper's: `global.openai.gpt-6.1-sol` through Bedrock's OpenAI route, medium effort, output
capped at 2,048 tokens, the rules cached (`--cache-rules`), the answer format enforced. The key is a short-lived Bedrock
key made from the author's own `aws login` sign-in, renewed every 3 minutes into a private file, never printed or saved.
Paid by the AWS credit.

**Planned tests, Sol** (as Q1 and Q2 above, Holm over 2): **S1** A0 - D0 > 0 (the channel without the plan); **S2**
A0 - N0 > 0 (the real words without the plan). **Prediction:** both positive and detectable; no prediction of their size
against Haiku's. Beside them, not tested: each Sol effect next to Haiku's (+30.6 and +21.6).

**What changes the paper.** If S1 and S2 hold, the talk effect is not a property of one mid-tier model. If either
fails, the paper says the effect differs by model, with both models' numbers.

**Cost and stops.** A sample of the 22 sample moments first (66 answers; expected about $0.25-0.70, stop $1), read in
full, including the real cost per answer and the cached share; then the rest (1,089 answers) only with the author's yes,
with a hard stop of $10 in all. The tool's dry run (no model called) checks every request's model, effort, output cap,
cache mark and answer format, and its hard stop was tested.
