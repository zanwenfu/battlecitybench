# What is left to answer the two WMAC reviews: costs and value (Mon 14 Dec 2026, about 5:00 pm ET)

Claude's proposal for the author, not decided. The reviews and the first mapping are in
`research_notes/wmac_reviews_2026-12-10.md`. Since then: A10 (the positive control for team wins) found the built-in
gain (+10.2 points); A5 is final; A6 stages 1 and 2 passed (the published Hanabi ranking sentence does not stand on its
own records); A7a (the Sol re-ask) was dropped this morning on Claude's advice, given before the reviews were checked.

## Already answered, nothing to run

| Review point | Answer we have |
|---|---|
| A test that team wins can catch coordination (both) | A10: team wins catch a teamwork gain built in on purpose, +10.2 points, and a harmful teammate, -25.7. |
| Other-game messages may carry the same "hold / guard" cue (R2) | Version S of the content re-ask (2026-11-17-content-probes): every sentence about holding made content-free. Removing the holding language lowers standing still by 3.6 points (+0.8 to +6.5; not significant after Holm), and the talk without it still raises standing still over an empty channel by 3.9 (+0.5 to +7.3). So holding words explain part of the effect, not all. |
| Teamwork may matter little in this game (both) | The partial-view test (sharing sightings does not raise wins), A5 (published claims), A6 stage 2 (Hanabi); stage 3 (Codenames) still to run. |

## To do, ranked by value for money

| # | Item | Money | Other cost | What it answers | Value |
|---|---|---|---|---|---|
| 1 | A6 stage 3, Codenames | at most $0.17 AWS credit (expect about $0.01-0.02) | 10 minutes | finishes the outside evidence (both reviewers' first point) | High |
| 2 | Haiku re-ask without the tank's own earlier plans: versions A (as played), N (content-free) and D (no channel), each with the plans removed, at the 385 saved moments | $0 (subscription; 1,155 answers, about 25-30 min at 4 at once) | a small change to the re-ask tool, a dated plan with predictions, a dry run and a 12-moment sample first | whether the talk result (channel +12.2; real words over content-free +7.8) survives the confound both reviewers named; if it does not, the talk claim must change before ICML | High |
| 3 | Close-pair reversals on games played after the criterion was fixed | $0 (existing duels, laptop script) | under an hour | reviewer 2's question; supports the games-needed claim | Medium-high |
| 4 | Check that every comparison uses one model route (API or command line) | $0 | minutes | reviewer 1's API/command-line point, closed by one checked sentence | Medium |
| 5 | Sol re-ask, lean: A, N, D with Haiku's plans kept and removed, plus a fresh answer for Sol's own noise (7 x 385 = 2,695 answers) | about $14 AWS credit through Bedrock at the measured $0.0044 an answer with cached rules, plus about 20% (Bedrock's logged costs read low); up to about $30 if caching fails (Sol's uncached $0.0111). A 20-moment sample first (140 answers, about $1) measures the real price. Spend stop $20. | half a day: a Bedrock route in the re-ask tool, caching, a dry run with stand-ins, an independent review | "would a top model use the channel better?" (both reviewers) | Medium: the plan says neither result changes the main claim, but both reviewers asked |
| 6 | One-Haiku team games without the guard-and-hunter example | $0 money, but many subscription calls | a day | reviewer 1's example-plan point | Low: scope it in the limitations instead |
| 7 | "Ruled out" against "not detected" in the abstract; equivalence readings of the nulls | $0 | writing time | reviewer 2's question | Needed, at writing time |

Claude's recommendation: 1 to 4 now (all free or under $0.20). Then 5 only if the author wants a top-model answer in the
paper: run it after item 2, so its versions match whatever item 2 shows. Item 6 becomes a limitation; item 7 waits for
writing.

## Status (Mon 14 Dec, about 6:45 pm ET)

Items 1-4 done (the author's yes, about 5:47 pm ET). 1: A6 stage 3 passed (`results/2026-12-08-outside-logs/outputs/stage3/`). 2: the re-ask without the plan: both talk effects hold and grow without the plan (`results/2026-12-14-plan-removed-reask/`). 3 and 4: `results/2026-12-14-review-checks/`. Item 5 (Sol) waits for the author.

Item 5 done (Mon 14 Dec, 9:42-10:13 pm ET; the author's yes for the sample 9:41 pm and the full run about 9:50 pm): Sol, 1,155 answers, $5.95 AWS credit; the talk effect on staying put differs by model (Sol +0.8 and +0.5, not detectable; Haiku +30.6 and +21.6).
