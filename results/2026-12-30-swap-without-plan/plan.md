# Another match's messages, without the tank's own plan: fixed before any answer (Wed 30 Dec 2026, 9:21 pm PT)

**Why.** The paper's second finding says that most of Haiku's extra standing still remains when its teammate's messages come from another match (November: A - D +12.2 points, C - D +10.1). Every re-asked tank then still read the plan it
wrote while talking, and that plan may carry the teammate's earlier words. The December check removed the plan, but only for the real messages (A), content-free ones (N) and no channel (D). A fresh reader of the whole paper named the missing
version (C without the plan) as its weakest point. The author's yes: Wed 30 Dec 2026, about 9:20 pm PT, to 1,155 answers on their Claude subscription (nothing billed; about $1 at API prices; about 12 million tokens, mostly cached).

**What is asked.** The 385 saved moments of the November and December re-asks. Claude Haiku 5.5, medium effort, through Claude Code on the author's subscription, every API-key variable removed, the November tool's settings. Three versions, all
answered in this run, each with the line "YOUR PLAN FROM LAST TURN: ..." replaced by "(none yet)":
- **A0:** the real messages. **C0:** the tank's own messages, and the teammate's from the same turns of another match on another map (November's version C). **D0:** no channel.

**Measure.** Standing still (the move is "stop"), as before. Paired at the same moments; 95% intervals from 10,000 resamples of the 35 maps; exact sign-flip p by map; Holm over the two tests.

**Planned tests.**
- **T1, most of the increase remains:** C0 lies above the midpoint of A0 and D0, that is, the share (C0 - D0) / (A0 - D0) is above one half.
- **T2, the teammate's real words add something:** A0 - C0 > 0.

**Predictions.** T1 holds, with a share between 60% and 95%. A0 - C0 is positive, between 0 and +12 points; whether it is detectable is open.

**What the paper will say.**
- Share, whole interval above 50%: most of the increase remains without the plan too. The numbers go into Section 5 and Appendix C, and the limitation about the plan is rewritten.
- Whole interval below 50%: without the plan, most of the increase comes from the teammate's real words. The second finding, the introduction and the abstract change; the author decides on the new wording.
- Interval on both sides of 50%: inconclusive, and the paper says so with the estimate.
- T2 is reported whatever it shows. If its interval excludes zero, the paper says that the teammate's own words add that many points.

**Drift check.** A0 and D0 against December's 59.7% and 29.1% (another version of Claude Code). Not a test.

**What it cannot show.** The tank's own messages stay in C0, so the teammate's earlier words may still act through them. One model, single answers.

**Steps.** Check of the texts and a dry run with the stand-in (no model called); the 22-moment sample (66 answers), read; then batches b1, b2 and b3, each checked before the next. 4 calls at once at low priority. Any error, a model name other than
claude-haiku-5-5, or a version that shows the wrong text stops the run.
