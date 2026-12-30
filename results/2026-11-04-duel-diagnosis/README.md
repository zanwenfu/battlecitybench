# The duel diagnosis: is the duel decided by skill or by one answer? (2026-11-04)

> **Correction, 7 Dec 2026:** Finding 3's reading that the duel ranking partly measures how literally a model follows the hint is qualified by two later tests: between scripts, firing while driving is a real but small edge (about 5 frames; 53-57% of decided games when the two sides are out of step), and on all 1,470 duels departing from the hints neither helps nor hurts within each player (-6 to +5 points); see results/2026-11-05-duel-habit/README.md and paper/draft.md VI.26.

Author's yes, 2026-11-04 ~3:20 pm ET: "yes you can start items 1-3 now" (item 2: the duel diagnosis). No model was
called and nothing was paid: every number here comes from replaying the archived logs in the engine on the laptop
(under `nice`, 4 processes, a few minutes). It answers the blind review's section 2.4
(`research_notes/blind_review_2026-11-04.md`) with our own computation.

**Data:** the 700 games of the duel round robin (Table V1 of `results/paper/make_versus_tables.py`: prompt
versus-4, the mirrored versus rules, variation 6, all 35 maps, every pair of the five models from both sides; the 8
games stopped by spend caps and the API-error games are left out and their re-plays are in; the 8 were re-played from
the start on 2026-11-04 evening, results/2026-11-04-duel-cut8, and every number here was updated to the 700 games then:
none of the findings changed). These games were played
before the fair-pickups rule existed, so they are replayed with it off, as logged.

## Checks

- **Replay:** all 700 games reproduce exactly: every logged checkpoint and the final result (0 problems).
- **Known answer:** the reviewer's case (map 2, Opus as P1 against gpt-6.1-sol): as played P2 wins at frame 326; with
  Opus given gpt-6.1-sol's answer at turn 10 (turned to its side), the game becomes a draw at frame 326. Same as the
  reviewer's.
- **Fairness of the counterfactual machinery:** if the loser copies every remaining answer of the winner, no game is
  won by either side (365 draws; in the other 309 the two mirrored shots or tanks block each other and the game is
  still on when the logged answers run out). After every substituted answer the state is an exact mirror image again.
- The single-answer counterfactual (a) and the first step of the multi-answer one (j = 1) agree on all 674 games.

## Findings

1. **The duel is a short race, as the reviewer says.** 630 of 674 decided games end with an eagle hit, 44 on lives;
   24 games are draws (both eagles hit in the same frame), 2 reached the time limit. Median length 7.2 s (quartiles 6.0-11.2); 67% end within
   10 s and 94% within 20 s, before the first pair of power-ups appears.
2. **But it is not usually decided by one answer.** The two sides' game states stop being mirror images early (median
   turn 2; positions at turn 4, turn 6 for gpt-6.1-sol against Opus), and from there the game lasts a median 13 answers
   (6.4 s), counting that one. Only 1% of decided games end within the answer where they first differ, 5% within 3 answers.
   - If the loser had given the winner's answer at that first difference and everything else had been played as
     logged, it still loses 561 of 674 games (83%); 11 become draws, 4 reverse, 98 are no longer lost by the time
     the logged game ended.
   - The loser has to copy the winner for a median of **6 answers** (3 s) before the loss goes away (j\* below). One
     answer was enough in 113 of 674 games (17%); 29% for gpt-6.1-sol against Opus, the most race-like pairing. The
     reviewer's map-2 case is real but a minority.
3. **There is a consistent difference of style, and the hint's wording sits on one side of it.**
   - When RIGHT NOW says the tank's line of fire reaches the opponent's eagle (the hint's wording: fire, or face and
     fire), Opus stands or turns and fires in 85% of those answers and Haiku 79%; gpt-6.1-sol drives while firing in
     53% (Opus 13%). Over all answers, gpt-6.1-sol stands or turns in place 23% of the time, Opus 46% (14% and 36% on
     the 692 games before the re-plays: two re-played games ran to the time limit, mostly standing).
   - In the 73 decided games whose first difference came with that line in view, the side that drove while firing
     beat a side that stood or turned and fired 30 times; the reverse happened 6 times.
   - gpt-6.1-sol never stood still at its first difference in 278 decided games (5 turns in place).
   - Its 47 wins over Opus do not come from one repeated decisive move: the first differences are varied (the most
     common: 9 where only gpt-6.1-sol fired, 7 where it drove and fired while Opus stood and fired, 7 where both drove
     and fired but different distances; the rest spread), and in 26 of the 47 the loser had to
     copy 4 or more answers.
   - So the edge looks like a habit that pays over several answers (keep moving toward the eagle while firing),
     against models that do what the hint text says. This matches the reviewer's point that the hint's option list
     leaves out firing while driving. It is evidence that the duel's ranking partly measures how literally a model
     follows the hint, not only skill (observational; not tested by changing the hint).
4. **The two side-swapped games of a map and pairing usually agree.** Of 350 map-pairings, 278 have the same winner
   both times, 53 split, 19 have a draw in at least one game. In every
   split the same side won both games, P1 25 times and P2 28 times, so no side bias. As the reviewer says, the
   independent unit is the map-pairing (or the map), not the game.

## Tables

All tables are in `tables.md` (and as numbers in `summary.json`); per game in `per_game.csv`. The main ones:

| Pairing | Decided | (a) same winner | (a) draw | (a) reversed | (a) unresolved | j\* = 1 | j\*: median | Answers after the first difference: median |
|---|---|---|---|---|---|---|---|---|
| All | 674 | 561 | 11 | 4 | 98 | 113 (17%) | 6 | 12 |
| gpt-6.1-sol - Opus | 68 | 48 | 3 | 1 | 16 | 20 (29%) | 6 | 9 |
| gpt-6.1-sol - gpt-6-luna | 70 | 59 | 2 | 0 | 9 | 11 (16%) | 7 | 11 |
| gpt-6.1-sol - Haiku | 70 | 64 | 3 | 1 | 2 | 6 (9%) | 5 | 11 |
| gpt-6.1-sol - Jev | 70 | 64 | 0 | 0 | 6 | 6 (9%) | 6 | 11 |
| Opus - gpt-6-luna | 61 | 55 | 0 | 0 | 6 | 6 (10%) | 8 | 13 |
| Opus - Haiku | 60 | 52 | 0 | 0 | 8 | 8 (13%) | 6 | 13 |
| Opus - Jev | 70 | 60 | 0 | 0 | 10 | 10 (14%) | 5.5 | 12 |
| gpt-6-luna - Haiku | 65 | 54 | 2 | 0 | 9 | 11 (17%) | 8 | 14 |
| gpt-6-luna - Jev | 70 | 57 | 0 | 1 | 12 | 13 (19%) | 5 | 13 |
| Haiku - Jev | 70 | 48 | 1 | 1 | 20 | 22 (31%) | 5 | 13 |

## Definitions

- **First difference (k):** the first turn after which the game state is not an exact mirror image (both players'
  views give the same tanks with facing, cooldowns, shields and motion, the same bullets, terrain, eagles, power-ups
  and lives; ids, colours and the hints worked out from the state are left out). Also reported: the first turn whose
  two answers are not mirror images (median turn 1, mostly different drive distances that change nothing) and the
  first turn whose positions are not (the reviewer's measure, median turn 4).
- **(a) loser copies winner / (b) winner copies loser:** at turn k only, one side plays the other's answer turned to
  its side; every other answer of both sides is replayed as logged.
- **j\*:** the loser plays the winner's answers (turned) on turns k to k+j-1, then its own logged answers again;
  j\* is the smallest j for which the winner no longer wins within the logged answers.
- **Kinds of answer:** stands (move stop), turns (face a way without driving), drives; and fires or holds fire, as
  asked (a drive that ends in a turn fires only after the turn).

## Caveats

- **Open loop.** After a substitution, the later answers are the logged ones, chosen for the game as it really went.
  A real model would have answered the new situation differently. This biases (a) and j\* toward "the loser still
  loses" (its later answers fit a position it is no longer in), and makes (b) mostly "unresolved" (349 of 668: the
  winner's later answers no longer fit), so (b) says little. "Unresolved" means only that the original result did
  not happen within the time the game really lasted.
- The first difference is often trivial: in 36% of games it is turn 1, often one side firing a wasted shot. j\*
  measures from there, so it counts answers that may not matter.
- The kinds of answer are what was asked, not what happened.
- Each pairing has 58-70 decided games; the per-pairing figures are small samples, with no intervals given.
- 14 draws never leave a mirror state (both sides did the same thing to the end).

## Reproducing

From the repository root (no keys, no network; a few minutes with 4 processes):

```bash
T=results/2026-11-04-duel-diagnosis/tools; W=$(mktemp -d)
python $T/unpack.py $W/logs                                   # 793 logs from the archives; Table V1 uses 700
python $T/diagnose.py $W/logs $W/diag.jsonl 4                 # replay check, divergence, counterfactuals (a), (b)
python $T/prefix.py $W/logs $W/diag.jsonl $W/prefix.jsonl 4   # j*: copying 1, 2, ... answers
python $T/analyse.py $W/diag.jsonl $W/prefix.jsonl results/2026-11-04-duel-diagnosis $W/logs   # tables.md, summary.json, per_game.csv
```
