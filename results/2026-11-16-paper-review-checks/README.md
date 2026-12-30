# Checks asked for by the blind reviews of the workshop paper (16 Nov 2026, night; free, saved results only)

**Why:** four blind reviewers read the exact workshop PDF (research_notes/blind_review_2026-11-16-paper/). Each factual
point they raised was checked against the saved data before any text changed. No game was played and no model called.

## 1. Head-to-head shares, with the ceiling (`tools/h2h_checks.py`, `outputs/h2h_checks.txt`)

From the round robin's pair records (results/paper/versus_tables.md, Table V1c) and the solo scores (results/paper/
per_game.csv):

- Of the 1,413 decided games, the agent with more solo kills won 1,148 (81.2%), the agent with more solo wins 1,171
  (82.9%). The best any single order can do is 1,206 (85.4%): each pair's own leader, which is the head-to-head order.
- Within the four close pairs (Sol-Opus and the three pairs among Luna, Sonnet and Haiku; 259 decided games), the
  solo-kills leader won 105 (40.5%), the solo-wins leader 128 (49.4%), each pair's own leader 163 (62.9%).
- The solo-kills order is reversed in three of the four close pairs: Sol-Opus (47-21), Luna-Sonnet (40-25) and
  Luna-Haiku (41-24). Sonnet-Haiku (35-26) follows solo kills.
- **Plain conclusion:** solo kills explain most of the head-to-head results across tiers (81.2% against a ceiling of
  85.4%), and none of them within the close pairs, where head-to-head play adds what solo play cannot.

## 2. The hold-fire rule within one player (saved team games, 35 games of variation 6)

- The plain hint-follower team (results/2026-11-14-group-additions/outputs/team_script_games.jsonl) won 17 of 35; the
  heeding team, the same scripts with the hold-fire rule (results/2026-11-14-team-fixes/outputs/team_pairs_heed.jsonl),
  won 18 of the same 35. Maps the heeding team won and the plain team lost: 7; the reverse: 6.
- **Plain conclusion:** the rule adds about one game in 35, no detectable gain. The paper's sentence "a simple rule ...
  is worth as much as planning together" compared different base players (the reviewers were right) and is withdrawn.
  The 14.3-point gap between the heeding scripts and the separate search team comes from the base player.

## 3. Do the teammate's words change any part of the answer? (`tools/full_action.py`, `outputs/full_action.txt`)

The talk probes' saved answers (results/2026-11-16-talk-probes), 373 moments with four error-free answers on 35 maps
(of 385 drawn). Full action: move, cells (to 0.1), facing after the drive, fire. Noise ceiling: the re-asked answer in
version A (the logged text, unchanged) against the game's own answer at that moment, read from the talk games' logs
(results/2026-11-14-talk-test/outputs/*_runs.tar.xz). Intervals: 10,000 resamples of the maps, seed 1.

| Agreement | Move and fire | Full action |
|---|---|---|
| A against the game's own answer (noise ceiling) | 85.0% (81.2 to 88.7) | 78.3% (73.3 to 82.9) |
| A against B (real words against silence) | 83.4% | 78.8% |
| A against C (real words against another game's) | 80.4% | 75.1% |
| A against D (channel against none) | 75.9% | 70.0% |

Differences from the noise ceiling, full action: A-B +0.5 (-3.5 to +4.8); A-C -3.2 (-7.2 to +0.5); A-D -8.3 (-12.4
to -4.3). Move and fire: A-B -1.6 (-5.9 to +2.7); A-C -4.6 (-8.8 to +0.0); A-D -9.1 (-13.4 to -4.8).

- **Plain conclusion:** removing the teammate's words changes the whole answer no more than asking the same text again
  does; removing the channel changes it clearly. Swapping in another game's words leans toward a small change (upper
  bound at zero on move and fire), not detectable. Exploratory: chosen after the review.

## 4. The same-target base rate (results/2026-11-16-realistic-chance, Part A)

On turns where both tanks go for an enemy, the Haiku pair goes for the same one on 57.0% and the heeding scripts on
53.4% (105 games). The paper's +0.8 points is the difference of these shares above each team's own chance level.

## Limits

- Section 2 rests on 35 games; the plain team was not played on the other 70.
- Section 3 measures agreement, not direction; the noise ceiling compares a re-ask with a game answer given at another
  time through the same route.

## 5. Coordination or more search? Equal compute from saved games (`tools/compute_matched.py`, `outputs/compute_matched.txt`)

The joint team (3 imagined futures plus 64 joint pair tries a turn: 492 rollouts) and the separate team with 5 futures
(500 rollouts) were both played on the same 105 games. Search time a turn, from the games' own records: separate 3
futures 1.41 s, joint 3 futures 1.94 s, separate 5 futures 2.16 s, joint 5 futures 3.03 s.

- Joint minus separate at 3 futures: +12.4 points (+3.8 to +21.0) (the paper's planned contrast).
- **Separate with 5 futures minus joint with 3 futures: +11.4 points (+1.0 to +21.9)**: 69 wins against 57, at about the
  same compute (2.16 against 1.94 s a turn, 500 against 492 rollouts).
- Separate 5 minus separate 3: +23.8 (+14.3 to +33.3); joint minus separate at 5 futures: 0.0 (-11.4 to +10.5).
- **Plain conclusion:** spending the joint team's extra compute on looking further ahead pays more than spending it on
  planning together. The joint team's gain is real against the same search, but in this game coordination is worth less
  than individual foresight at equal compute. Exploratory (chosen after the review); both arms were planned runs.

## Correction (17 Nov 2026, after the second blind review of the PDF)

- Section 5's "looking further ahead" was wrong: both searches look six answers ahead; the stronger samples five futures
  of each answer instead of three. By an exact sign-flip test by map the +11.4 points has p = 0.064, so "pays more" is
  not clear; read it as "no less" (`results/2026-11-16-review2-checks`).
