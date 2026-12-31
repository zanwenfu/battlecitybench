# Another match's messages, without the tank's own plan (Wed 30 Dec 2026)

**Question.** The paper says that most of Haiku's extra standing still remains when its teammate's messages come from another match. Every re-asked tank then still read the plan it had written while talking. Does the finding hold without that plan?
A fresh reader of the whole paper named this missing version as the paper's weakest point.

**Answer: yes, it holds.** Without the plan, 94% of the channel's effect remains with another match's messages (24.4 of 26.0 points; the share's 95% interval is 79% to 110%). The teammate's real words add 1.6 points (-2.3 to +5.5), not detectable.

| Version (plan replaced by "(none yet)") | Standing still, 385 moments |
|---|---|
| A0, the real messages | 59.0% (53.2 to 64.4) |
| C0, the teammate's messages from another match | 57.4% (51.7 to 63.1) |
| D0, no channel | 33.0% (28.1 to 38.4) |

| Test (plan.md, fixed before any answer) | Result | Outcome |
|---|---|---|
| T1, more than half of the increase remains | share 94% (79 to 110); twice the distance from the midpoint +22.9 (+14.5 to +30.9), Holm p < 0.001 | confirmed; by the paper's rule (the whole interval), the predicted range of 60 to 95% is inconclusive |
| T2, the teammate's real words add something (A0 - C0 > 0) | +1.6 (-2.3 to +5.5), Holm p 0.53 | not detected; the predicted gain of 0 to +12 is inconclusive |

**Beside November's version with the plan:** the channel +12.2, another match's messages +10.1 (83% of it), the real words +2.1 (-1.3 to +5.7).
**Drift check.** A0 59.0% now, 59.7% on 14 Dec; D0 33.0% now, 29.1% then (another version of Claude Code: 2.1.358, then 2.1.347).

**Run.** The author's yes: 30 Dec, about 9:20 pm PT. Plan and tool committed at 9:21 pm PT, before the first answer. 1,155 answers from claude-haiku-5-5 through Claude Code on the author's subscription, 9:21 to 9:48 pm PT: a 22-moment sample, then three
batches, each checked for validity before the next (`tools/check_batch.py`; no result was computed before the last batch). No error, no retry. 7.5 million tokens read from the cache, 3.2 million written to it, 1.05 million out; nothing billed (about
$1.01 at API prices). Not the fastest way: 4 answers at a time, the November setting, without testing more on the sample.
**Checks.** All 1,155 texts differ from their November sources only in the plan line; own messages equal in A0 and C0; no teammate message in common (`tools/probe6.py check`). The report gives December's numbers when fed December's answers. A second
computation that shares no code (`tools/recheck.py`) gives the same numbers.
**Limits.** The tank's own messages stay in C0, so the teammate's earlier words may still act through them. One model, single answers, one measure.
**Files.** `plan.md`, `tools/`, `outputs/answers_*.jsonl`, `outputs/report.txt`, `outputs/recheck.txt`. In the paper: Section 5, Appendix C and the claims table.
