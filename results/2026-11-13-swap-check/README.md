# Does the one-answer swap test favour the original winner? Checked on players whose true answer is known (13 Nov 2026, 7:35 PM ET)

Free: 840 scripted duels replayed and played again on the Duke cluster (9 minutes, 16 cores); no model. The author's
choice of free check. Plan, measures and two guesses fixed and pushed first (`research_notes/swap_check_plan_2026-11-13.md`,
commit c8a43cb). Outputs: `outputs/swap_check.jsonl` (one row a duel), `outputs/swap_report.txt`; tools:
`tools/swap_check.py`, `tools/swap_report.py`, `tools/swap.sbatch`. Two setup slips on the cluster (the log archive
not copied there, then the output folder missing) stopped the first two jobs before any game; nothing was read from
them.

**The question.** The duel finding ("change the loser's first different answer to the winner's and the winner still
wins 80.6% of the time, so sustained play decides a duel, not one move") comes from an "open loop" replay: after the
swapped answer, both sides keep their logged later answers, which were chosen for the game as it really went. Does
that favour the original winner? With models the true answer needs new, paid model calls. With scripted players it
is free: a script can simply answer the new position.

**What was done.** The two duel scripts of `results/2026-11-05-duel-habit` (both follow the duel hints; one stands and
fires at the eagle, the other drives on while firing; each answers at random on 10% or 30% of its turns from its own
seeded stream), all 840 of their out-of-step games. For each: the swap test exactly as used on the models (open loop),
and the truth (closed loop: the game played again with the same swapped answer, the scripts then answering the
position they are really in). Checks: every game replays exactly; with no swap the closed loop gives the logged game
exactly in 840 of 840; with the swap, the closed loop plays the same actions as the open loop up to and including the
swapped answer in 1,644 of 1,644 replays.

## The answer

**The test used for the finding is about fair; its mirror image is not.** Decided duels with a first difference, 822:

| Test | Original winner still wins: open loop (the test) | Closed loop (the truth) | Open minus closed (95%) |
|---|---|---|---|
| A. The loser plays the winner's answer (the one behind the 80.6%) | 73.8% | 70.7% | **+3.2 points (-4.1 to +10.2)** |
| B. The winner plays the loser's answer | 27.7% | 66.9% | **-39.2 points (-48.0 to -29.7)** |

- **A is about right on average:** it may overstate "still wins" by about 3 points (at most about 10). For the model
  duels that puts the 80.6% at roughly 70-80%: one answer is enough to change the result in roughly one duel in five
  to one in four, and **"sustained play decides a duel, not one move" stands.**
- **But A is not reliable for a single duel:** open and closed loop agree on 620 of 822 (75%). The average comes out
  right partly because two errors cancel: 172 open-loop replays end "unresolved" (the logged answers run out first),
  where the truth is often a win for the original winner, while in 114 the test says "still wins" and the truth says
  not. So no single duel's swap result should be shown as a fact (the workshop dump's worked example is one).
- **B is badly biased** against the original winner: its moved tank's logged answers no longer land, so 450 of 822
  end "unresolved". The model write-ups show B "without a prediction" (`results/2026-11-12-duels-unseen`: the winner
  still wins 262 of 739, 429 unresolved). **That figure must not be used.**
- By noise level, A's bias is +8.7 points at 10% random answers (-1.0 to +18.3) and -2.1 at 30% (-12.1 to +7.6); by
  pairing +1.9 to +5.0. None is clearly above zero.

## My two guesses: one right, one wrong

| Guess | Outcome |
|---|---|
| S1. In A the open loop says "still wins" at least 10 points more often than the truth | Wrong: +3.2 (-4.1 to +10.2) |
| S2. In B the open loop says "still wins" less often than the truth | Right: -39.2 |

## How far to trust it

- Scripts are not models. Their mistakes are random answers; a model's later answers may depend on the position in
  other ways, so the bias for models can differ. This bounds the method; it does not measure the model result.
- Only the one-answer swap was checked. The median number of answers the loser must copy (6) uses the same open loop
  with more answers swapped, and was not checked here.
- 822 decided duels, two scripts, 35 maps x 3 variations.
