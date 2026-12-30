# The top two's habits built into the hint-following script (12 Nov 2026; free, no model)

Asked for by the top-venue review (results/2026-11-12-top-venue-review, benchmark-track review, analysis 1): if the
habits that results/2026-11-10-moments credits to Opus and Sol explain their lead, adding them to the script that only
follows the hints should lift its score toward theirs. `tools/play_ladder.py` re-implements the careful hint
follower (with no habit added it gives the same 105 practice games as the original tool, all fields equal) and adds:

- **+ahead**: shooting ahead, section 10's own moment and code (an enemy appearing on an open line ahead, or driving
  across it within 6 cells): face that way and fire, before going to a firing spot.
- **+head**: head-on attacks the top two's way (sections 1, 5, 7, 11): take a firing spot the enemy faces when
  shielded for the whole approach, or by driving to the exact lane; never against an armor tank with more than 1 hp.

## Part 1. Practice games (variations 1-3, which no model played): what was tried

| Policy | Kills a game | Won | Lives lost |
|---|---|---|---|
| careful | 10.67 | 14 | 2.35 |
| +ahead, within 6 cells (the section's definition) | 11.26 | 19 | 2.30 |
| +ahead, within 3 cells | 11.35 | 12 | 2.36 |
| +ahead, within 2 cells | 11.77 | 16 | 2.29 |
| +ahead, within 1 cell | 10.95 | 16 | 2.35 |
| +head (shield or exact lane) | 9.02 | 6 | 2.65 |
| +head, shield only | 10.79 | 14 | 2.36 |
| +head, exact lane only | 9.30 | 7 | 2.63 |

Every variant tried is listed. Shooting ahead adds 0.3 to 1.1 kills a game, with no clear best distance; going head-on
in the exact lane costs kills and lives; going only when shielded changes nothing.

## Part 2. Fixed before the Table 1 games are played (this commit; no result of those games in it)

Played once on maps 1-35 x variations 6-8, the games of Table 1: careful; +ahead within 6 cells (primary: the
definition the analysis used); +ahead within 2 cells (the best on practice); +head; +head, shield only; +ahead (6)
+head. Report: `tools/ladder_report.py` (paired by map against careful; the share of the gap to the mean of Opus and
Sol that each policy closes).

Expected from the practice games: +ahead adds about half a kill to one kill a game; +head adds nothing or costs kills;
no policy comes near the top two (15.5). What each outcome will mean:
- If +ahead adds at least 2 kills a game: the habit, as a fixed rule, carries a large part of the lead.
- If it adds under 1 (as on practice): the habit as a fixed rule does not carry the lead in kills a game. The paper
  then cannot say the lead "is" these shots; it can say where the lead shows up when kills are sorted, and that the
  same shot pays at the same moment for any player (the replays of section 10).
- Whatever comes out is reported, with every variant.

## Part 3. The Table 1 games (maps 1-35 x variations 6-8; played once, after the commit above, bd760bc, 2:25 am ET)

`outputs/games_*.jsonl` (one line a game), `outputs/ladder_report.txt`. Paired by map against careful; 95% intervals,
the 35 maps resampled. The game logs themselves are not kept: `play_ladder.py` plays the same games again exactly.

| Player | Kills a game | Won | Base lost | All lives lost | Kills, minus careful | Share of the gap to the top two closed |
|---|---|---|---|---|---|---|
| careful | 11.06 | 12 | 20 | 73 | | |
| +ahead, within 6 cells (primary) | 11.23 | 18 | 16 | 71 | +0.17 (-0.65 to +0.98) | 4% (-15 to 22) |
| +ahead, within 2 cells | 11.35 | 18 | 19 | 68 | +0.30 (-0.25 to +0.84) | 7% (-6 to 19) |
| +head (shield or exact lane) | 9.50 | 8 | 23 | 74 | -1.56 (-2.53 to -0.58) | -35% |
| +head, shield only | 11.21 | 14 | 20 | 71 | +0.15 (-0.21 to +0.50) | 3% |
| +ahead (6) +head | 10.48 | 11 | 21 | 73 | -0.58 (-1.57 to +0.43) | -13% |
| Opus | 15.69 | 54 | 5 | 46 | +4.63 (+3.55 to +5.68) | |
| Sol | 15.45 | 49 | 5 | 51 | +4.39 (+2.86 to +5.95) | |

**As expected from the practice games: no habit, added as a fixed rule, lifts the script.** Shooting ahead adds 0.2
to 0.3 kills a game (interval includes zero); head-on attacks in the exact lane cost 1.6.

**Why shooting ahead adds nothing to the total** (`tools/kill_sources.py`, `outputs/kill_sources.txt`; every kill of
both scripts traced to the answer that fired it):

| Reason of the answer that fired | careful: kills a game | +ahead: kills a game |
|---|---|---|
| Clear shot | 4.91 | 4.75 |
| Firing spot | 2.73 | 2.35 |
| Turret (nothing else to do: face up and fire) | 1.86 | 1.42 |
| Right now | 1.26 | 1.14 |
| Ahead | | **1.39** (5.0 such answers a game; 28 kills per 100) |
| All (traced) | 11.11 | 11.26 |

- The shots work for the script as they do for the models: 28 kills per 100 answers that fire ahead (Opus's shots ahead
  destroyed the target 32% of the time within 1 s, Sol's 35%: moments README, section 10).
- But the 1.39 kills a game they bring are taken from the script's other kills (-1.24): enemies it would have destroyed
  a little later by a clear shot, from a firing spot, or by its idle fire. Kills a minute do not move either (11.60
  and 11.55; Sol 16.2, Opus 14.9), nor does the length of its games (57 and 58 s; Sol 57 s).

## What it says (my reading)

- The habit is real and pays at the moment (the replays of section 10; the script's 28%), and sorted by kind the top
  two's extra kills are such shots (section 23; held on unseen games, results/2026-11-12-heldout).
- **But the habit is not what makes their score.** A player that follows the hints and also shoots ahead still scores
  what the hint follower scores. So the paper cannot say the top two's lead "is" these shots or is "explained" by
  them. The extra kills of that kind mark better play; they are not a recipe for it.
- Sol plays games as long as the script's (57 s) and kills 40% faster. What produces that is not captured by one or
  two fixed rules.

## What this doesn't show

- Two habits, written one way each by me. A better-written rule (when to shoot ahead, when to go head-on) might do
  more: the models choose their moments, the script takes every one.
- Nothing about staying alive, which the script does worse than the top two (73 games with all lives lost against
  46 and 51) and which no rule here addresses.
