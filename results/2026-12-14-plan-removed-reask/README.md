# The re-ask without the tank's own plan (answers both WMAC reviewers' "kept plan" point)

**Question.** Do the November re-ask's talk effects (the channel raises staying put; the real words add over
content-free text) still hold when the re-asked tank does not see the plan it wrote while talking?

**Plan, fixed before any answer:** `research_notes/plan_removed_reask_plan_2026-12-14.md` (committed with
`tools/probe5.py` before the first real call). **The author's yes:** Mon 14 Dec 2026, about 5:47 pm ET. **Paid by:** the
author's Claude subscription; nothing billed.

**Run:** Mon 14 Dec 2026, 5:55-6:45 pm ET: a sample of 22 moments, then batches b1-b3; 2,310 answers, 0 errors, 0 retries,
all from claude-haiku-5-5 through Claude Code 2.1.347 on the subscription (15.1 million tokens read from the cache, 6.5
million written to it, 2.1 million out; nothing billed). Each batch was checked before the next. Tool `tools/probe5.py`
(its dry run first caught a wrong answer format for the no-channel versions, fixed before any real call). Answers
`outputs/answers_*.jsonl`; report `outputs/report.txt`.

## Results (385 moments; staying put, move "stop")

| Version | With the tank's plan | Plan removed ("(none yet)") |
|---|---|---|
| A, as played | 60.5% | 59.7% |
| N, content-free text | 51.9% | 38.2% |
| D, no channel | 46.5% | 29.1% |

| Contrast (paired by moment; 95% interval, maps resampled; exact sign-flip p by map) | Points |
|---|---|
| **Q1, the channel without the plan (A0 - D0), planned** | **+30.6 (+25.2 to +36.6), p < 0.0001, Holm < 0.001** |
| **Q2, the real words without the plan (A0 - N0), planned** | **+21.6 (+15.3 to +28.1), p < 0.0001, Holm < 0.001** |
| The channel with the plan, this run (A - D) | +14.0 (+9.4 to +19.0) |
| The real words with the plan, this run (A - N) | +8.6 (+4.7 to +12.5) |
| Removing the plan: as played / no channel / content-free | +0.8 (-2.3 to +3.9) / +17.4 (+11.7 to +22.9) / +13.8 (+8.8 to +19.0) |

- **Both planned tests hold.** The prediction that both would be positive held; the prediction that each would be
  smaller without the plan failed: both are about twice as large (the channel +30.6 against +14.0; the real words +21.6
  against +8.6).
- **Why:** the kept plan carried holding into the versions without real talk. Removing it lowers staying put by 17.4
  points with no channel and 13.8 with content-free text, but changes nothing when the real messages are shown (+0.8).
  So the reviewers were right that the kept plan made "no channel" an unclean baseline, but it pushed the November
  effects toward zero, not up. The talk effect does not need the plan; the text of the messages shown (the tank's own
  lines and its teammate's; their authors matter little, +1.0 in November) keeps the tank holding as often as its own
  plan does.
- **Drift check:** with the plan, this run reproduces November on a newer Claude Code (A 60.5% against 61.6%, N 51.9%
  against 53.8%, D 46.5% against 49.4%; the channel +14.0 against +12.2, the real words +8.6 against +7.8).

## Sol sample (Mon 14 Dec 2026, 9:42-9:43 pm ET; the author's yes 9:41 pm ET)

66 answers (A0, N0, D0 at the 22 sample moments), 0 errors, 0 retries, all from `global.openai.gpt-6.1-sol` on Bedrock
with the short-lived key from the author's sign-in (renewed every 3 minutes; the renewal was stopped after the sample).
**Cost $0.378 on the AWS credit** (price table; $0.0057 an answer, the most $0.0168); 70% of input tokens read from the
cache. Answers `outputs/answers_sol_sample.jsonl`.

Sol almost never stays put: 1 of 66 answers (A0 1 of 22, N0 0, D0 0). Its plans drive to flank or intercept enemies
("Move up one cell and shoot G from its flank before it damages the eagle's wall."). So on this measure Sol shows no
pull toward holding from the teammate's messages in the sample; the planned tests need the full 385 moments.

## Sol, full run (Mon 14 Dec 2026, 9:51-10:13 pm ET; the author's yes about 9:50 pm ET)

Batches b1-b3 (1,089 answers) after the sample, each checked before the next; with the sample, 1,155 answers at all 385
moments, 0 errors, 0 retries, all from `global.openai.gpt-6.1-sol`. **Sol's cost: $5.95 on the AWS credit** (price table;
4.90 million input tokens read from the cache, 1.72 million uncached, 0.02 million written, 0.20 million out). The key
renewal was stopped and the key file deleted after the run. Report `outputs/report_sol.txt`.

| Version (plan removed) | Sol staying put | Haiku staying put |
|---|---|---|
| A0, as played | 3.9% (1.8 to 6.2) | 59.7% |
| N0, content-free text | 3.4% (1.6 to 5.5) | 38.2% |
| D0, no channel | 3.1% (1.3 to 5.2) | 29.1% |

- **S1, the channel (A0 - D0): +0.8 points (-0.3 to +2.3), p 0.50, Holm 1.0: not detectable.** Haiku: +30.6.
- **S2, the real words (A0 - N0): +0.5 points (0.0 to +1.3), p 0.50, Holm 1.0: not detectable.** Haiku: +21.6.
- The prediction (both positive and detectable) failed. By the addendum's rule, **the talk effect on staying put
  differs by model**: Sol almost never stays put, and the teammate's messages do not change that; the intervals rule out
  an effect larger than about 2 points. The same messages raise Haiku's staying put by 22-31 points.
- What this does not show: whether Sol uses the messages in other ways (where it drives, whom it shoots). Staying put is
  the one planned measure.

## Exploratory, after the planned tests: other uses of the messages (Mon 14 Dec 2026, about 10:45 pm ET)

The author asked (about 10:43 pm ET) whether Sol uses its teammate's messages in ways other than staying put. From the
saved answers only, no model call (`tools/sol_plans.py`, output `outputs/sol_plans.txt`); not planned, so exploratory:

| At the same 385 moments, plan removed | Sol | Haiku |
|---|---|---|
| Plans that mention the teammate or its messages: real messages / content-free / no channel | 0.3% / 0.5% / 2.3% | 14.0% / 13.2% / 9.9% |
| Chosen action differs from the no-channel answer: real messages | 27.0% | 43.9% |
| ... with content-free text instead | 22.9% | 33.0% |
| What the real words add (exact McNemar p) | +4.2 points (p 0.064) | +10.9 points (p < 0.001) |

Sol almost never writes about its teammate or the messages, and the real words change its action only slightly more
than content-free text does (+4.2 points, not clear at p 0.064). Haiku's actions follow the real words clearly (+10.9).
So, on these two simple measures as well, Sol shows little use of the messages. What Sol would do with messages that
carry information it lacks (as in the partial-view game) was not tested.

## Added Mon 14 Dec 2026, about 11:05 pm ET (blind review; `results/2026-12-14-review-fixes`)

Sol's S1 and S2 rest on very few changed moments: staying put rose with the messages at 4 and fell at 1 of 385 moments
(the channel), and rose at 2 and fell at 0 (the real words). The map-resampling intervals above (-0.3 to +2.3; 0.0 to
+1.3) and intervals from inverting the exact test are both too narrow for so few changes. A bound that needs no such
assumption (the exact 97.5% upper limit of the moments where staying put rose) gives at most +2.7 and +1.9 points. So
"the intervals rule out an effect larger than about 2 points" reads: **an effect larger than about 3 points is ruled
out.** Haiku's Q1 and Q2 intervals from the exact test (+24.6 to +36.8; +15.0 to +28.0) change nothing.
