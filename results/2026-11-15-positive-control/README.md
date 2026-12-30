# A team built to coordinate: one search planning both tanks against two searches planning apart (15 Nov 2026, free)

> **Correction, 7 Dec 2026:** The main conclusion below, that the team's outcomes see coordination, was withdrawn on 17 Nov: the +12.4 points (p 0.018) does not survive correction for many tests, and a separate team given about the same computing wins 69 games; the full note is the Correction section at the end of this README, and the game numbers stand; see paper/draft.md VI.58 and VI.60.

- **Plan:** fixed and pushed before any game (`research_notes/positive_control_plan_2026-11-15.md`, 6:40 pm ET), after
  the author's "yes".
- **Why:** all three blind reviewers named the same main weakness. No team whose coordination is known to help had been
  played, so "the team outcome cannot see coordination" could not be told from "coordination does not pay here".
- **Cost:** no model was called and nothing was spent. 210 games ran on the Duke cluster, 6:50-7:10 pm ET, after a
  2-map check.

## The two teams (`tools/team_search.ts`)

**Both teams** use the same search, which plays with no model by trying answers on copies of the game. It is set at
Haiku's level: 3 imagined futures, 6 answers ahead; alone it has 11.1 kills a game, against Haiku's 10.4 and the
careful script's 11.1. They also share:
- the same 50 answers;
- the same futures;
- the same team value (the solo search's weights summed over both tanks);
- the same play after the first answer: both tanks hunt.

**What differs:**
- **Separate:** each tank picks its best answer, assuming its teammate hunts.
- **Joint:** the same step gives each tank's 8 best answers, then all 64 pairs are tried together. The separate pair is
  always among them, and is kept on ties.
- The joint pair differed from the separate one in 32% of turns.

## Checks

- **Games:** maps 1-35 x variations 6-8, two tanks, turn mode, 30 frames an answer, 180 s; 105 games a team.
- **Every game was checked:** each was played again through the normal harness and gave exactly the search's own result
  (outcome, kills and lives of each tank, turns), and replays exactly. That held for 210 of 210 games, and for 4 of 4 in
  the 2-map check.
- **The search and the harness use the same code:** both were built from one source, and the game server is
  byte-identical to the existing build.

## Results (`outputs/positive_control.txt`)

Paired by map and variation, 105 pairs. 95% intervals with the maps resampled along with their variations.

| | Separate | Joint | Joint minus separate |
|---|---|---|---|
| Wins | 44 | **57** | **+12.4 points (+3.8 to +21.0)** |
| Win ratio (better / worse maps) | | | **+0.30 (+0.11 to +0.49)**, 68 / 36 |
| Team kills a game | 14.92 | 16.10 | **+1.18 (+0.29 to +2.10)** |
| Seconds to clear* | 130.6 | 115.9 | **-14.6 (-24.8 to -4.5)** |
| Base lost | 32 | 20 | **-11.4 points (-20.0 to -3.8)** |
| Both tanks out | 29 | 28 | -1.0 points (-9.5 to +8.6) |
| Lives lost a game | 3.71 | 3.47 | -0.25 (-0.62 to +0.11) |
| Hits on the teammate a game | 3.16 | 2.90 | -0.26 (-0.99 to +0.50) |

\* The game's seconds if won, else 180.

- **Detectable with 105 pairs:** about 12.6 points of wins, or 0.27 on the win ratio.
- **"Same target above chance" does not apply.** It infers each tank's target from its text, and the search's answers
  matched the text's offers in only 15-17 turns a team.
- **How the joint team gains** (exploratory, `outputs/exploratory.txt`):
  - it loses its base less, 20 games against 32;
  - when both teams lost, it had more kills (26 maps against 11);
  - when both won, it was only slightly faster (60.6 s against 61.8 s).
- **By variation:** 17 against 17, 24 against 16, 16 against 11.
- **With 35 games** (one a map, the variation drawn at random), the wins difference is clear in only 22% of 400 draws.
  On variation 6 alone, the one every earlier team game used, wins were level.

## The predictions

- **Held:**
  - PP1: the joint pair differs in at least 20% of turns (32%);
  - PP2: at least 8 points more wins (+12.4);
  - PP3: the win ratio is clear (+0.30);
  - PP5: team kills within 1.5 (+1.18).
- **Wrong:** PP4. Hits on the teammate are 8% lower, not at least 30% lower.
- **Half held:** PP6. The separate team won 42% (in range) with 14.9 team kills (just below the predicted 15).

## What it means for the paper

The plan's rule, fixed before any game, applies: the joint team is clearly better on wins and on the win ratio.
- **Coordination can pay in this game, and the team's outcomes see it.**
  - The planner that chooses both tanks' answers together wins 12 points more often, loses its base less and clears
    sooner than the same planner split in two.
  - Even the capped kill count moves (+1.2).
- **It takes enough games.**
  - About 105 paired games show it.
  - 35 games show it about one time in five.
  - On the 35 games every earlier team used, wins were level.
- **So the earlier team tests were too small to detect a gain of this size.** That covers the Haiku pair against the
  script team and the three scripted rules, all on those 35 games. Their results are inconclusive about coordination of
  this size, not evidence that it is absent.
- **The earlier wording, "the team score cannot see coordination", is withdrawn.** It is replaced by: "the outcomes can
  see coordination that pays, but only with about three times the games of a typical study".

## Limits

- One level of play (Haiku's).
- The joint choice covers one answer at a time.
- The joint team computes more (64 pair tries a turn), which is what choosing together costs.
- One game a map and variation.

## Files

- **`tools/`:**
  - `team_search.ts`: the two teams, bundled with `../2026-11-06-search-players/tools/build.mjs`;
  - `team_plans_to_logs.py`: the harness and replay check;
  - `positive_control.py`: the planned analysis.
- **`outputs/`:**
  - `positive_control.txt` and `exploratory.txt`;
  - `games.jsonl`: 210 checked rows;
  - `plans.jsonl`: the search's answers;
  - `runs.tar.xz`: 210 game records with turn texts, 5.7 MB;
  - `check_games_and_plans.jsonl` and `runs_check.tar.xz`: the 2-map check;
  - `cluster_logs/`.
- **`jobs/pc.sbatch`.**

## Correction (17 Nov 2026, after the second blind review of the PDF)

- By an exact sign-flip test by map, the joint team's +12.4 points has p = 0.018; it does not survive Holm's correction
  across the paper's 18 planned tests (it does under Benjamini-Hochberg). The joint team also simulates 492 futures a
  turn against the separate team's 300, and a separate team sampling five futures (500 a turn) wins 69 games, so "the
  team's outcomes see coordination" is withdrawn: at about equal computing, planning jointly gained nothing that sampling
  did not (`results/2026-11-16-review2-checks`).
