# Does the main finding depend on how I sorted the kills? The plan, fixed before the run (12 Nov 2026, about 6:45 pm ET)

Free: a re-analysis of saved games; no model, no replay. Item 1 of the fixed list agreed with the author on 12 Nov
(the conference paper's claim: three of six models play no better than a script that follows the hints; the two
strongest do better by reasoning out shots the hints never show). The commit that adds this file holds the code
(`results/2026-11-12-sorting-check/tools/sorting_variants.py`) and no result.

## The finding under test

Base game, 105 games a model, per game (`results/2026-11-12-numbers`): Opus and Sol make 3.41 more "other" kills a
game than Sonnet, Haiku, Luna and GLM (95% interval +2.85 to +3.99), which is 61% of their lead in kills. "Other"
means the kill was not at a target the hints pointed to. That sorting is mine. Both top-venue reviews named it as the
weak point.

## The sorting as used, and five other ways to sort

Each kill is traced to the bullet that made it and set against the turn text at the start of the answer that fired
it. As used (V0): **hinted** = the text named that enemy as the first hit in the bullet's direction (shown), or the
answer drove to the spot the text listed for it, within half a cell, and faced the listed way (offered). **Other** =
everything else with a traced shot.

- **V1, strict.** Other = only kills where the enemy was not in the bullet's path when it was fired (it drove or
  appeared into it). Every kill of an enemy already in the path counts as hinted, whatever the text said.
- **V2, loose match.** A drive within 1.5 cells of a listed spot counts as offered, with any facing.
- **V3, tight match.** Only a drive within a quarter of a cell counts as offered.
- **V4, named at all.** Hinted if the text, at the start of the answer, named the killed enemy as a first hit in any
  direction or listed any shooting spot for it. This holds for every kill whose enemy was on the field when the
  answer began, in the path or not.
- **V5, one answer earlier too.** Hinted also if the text of the answer before had shown or offered the same shot.

## What is reported, and what counts as holding

For each way of sorting: each model's other kills a game; the top two minus the four (the mean of Opus and Sol minus
the mean of Sonnet, Haiku, Luna and GLM) with a 95% interval (the 35 maps resampled, 10,000 draws, seed 1); and that
difference as a share of the lead in kills.

Stated now: the finding **holds** under a way of sorting if the top two's lead in other kills a game is above zero
with the interval excluding zero. I expect it to shrink most under V1 and V4. If it fails under V1, the finding is
restated as depending on the text's wording, and the paper says so. All six results are reported.

## Not covered

Whether a label matches what a person sees in the replay. That is item 2 of the list (a sample for the author to check).
