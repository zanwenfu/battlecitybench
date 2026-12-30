# Does coordination pay above good independent play? The planner control at the script team's level (plan, 16 Nov 2026, 1:16 AM ET, before any game)

## Why

- **The second-round reviewers' remaining question:** the planner's coordination gain (+12.4 points of wins) mostly
  repairs the separate planner's weak base defence (base lost 32 against 20). The script team and the Haiku pair already
  lose their base less (17 and 15 of 105). So it is not shown that coordination pays where good independent teams play.
- **The statistics reviewer's "one change":** run joint against separate at a level where the separate team matches the
  script team.
- **The author's "yes":** 16 Nov, about 1:14 am ET, to the free package. No model calls; computing time only.

## Calibration on practice games (never used in any result)

- **The data:** variation 1 of maps 1-35, separate team only, 35 games a setting.
- **Three settings:** the same code and objective as the positive control (`results/2026-11-15-positive-control`),
  changing one thing at a time:
  - A: 5 imagined futures (k=5), default weights;
  - B: 3 futures, with the weight on enemies near the base raised from 8 to 40;
  - C: 5 futures, guard weight 40.
- **The target:** the script team's level on the test games, 56% wins (59 of 105) and 16% base lost (17 of 105).
- **Choice rule, fixed now:** take the setting whose practice separate team is closest to the target, by the sum of the
  absolute differences in win share and base-lost share. Ties go to the cheaper setting.

## The run

- **The games:** the chosen setting, both teams (separate and joint, 8 best answers each, 64 pairs), on the test games:
  maps 1-35 x variations 6-8.
- **Batches:** variation 6 first (70 games), read; then variations 7-8 (140).
- **Checks, as in the positive control:** every game played again through the normal harness must give the search's own
  result, and replay exactly.
- **Measures:** as planned for the positive control.
  - Primary: wins and the net benefit (the net share of pairs won; earlier called the "win ratio").
  - Secondary: base lost, both tanks out, team kills, seconds to clear, hits on the teammate, and the share of turns
    where the joint pair differs.

## Predictions (mine, before any game)

- PS1. The chosen separate team wins 50-65% of the test games.
- PS2. The joint team's gain in wins is smaller than at the weaker level: between 0 and +10 points, with an interval
  including 0.
- PS3. Base losses differ by less than 8 points between the two teams.
- PS4. The net benefit's interval includes 0.

## What it changes in the paper (decided now)

- **If the joint team is clearly better on wins or the net benefit:** coordination pays above good independent play in
  this game, and the outcomes see it with about 105 games.
- **If not:** where good independent teams play, coordination of this kind shows no detectable gain. Good independent
  play, helped by the interface, leaves little room. That explains the ties of the Haiku pair, the script team and the
  coordinating planner.

## Limits

- One planner type.
- The joint choice covers one answer at a time.
- The setting is chosen on practice games.
