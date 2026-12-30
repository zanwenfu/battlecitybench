# A game where coordination should pay: plan (18 Nov 2026, written before any game that counts)

**Reviewer point.** Fourth and fifth blind senior reviews, M1: no positive control at the level of the game, so "the
team scores cannot see coordination" is not separated from "this game has little coordination to see". The fifth: a
variant where coordination pays by construction, played by the search and script teams, plus the talk rewording (done),
would make it a 5. **Paper sentence it changes:** the limitation "since this game rewards our planner little, we have not
shown that the team checks detect a large gain where one exists", and Section 4's conclusion. **If skipped:** the
limitation stays, and the appendix reports the practice games below as a pilot.

**The author's yes so far:** to the experiment ("yes to both", 18 Nov about 1:35 AM ET). Each run below needs its own yes
(one run, one yes), with its cost.

## What is built (free; `results/2026-11-18-coordination-control/README.md`)

Two rules, each tested, copy-safe for the search players and replayable: **armor needs both tanks** (an armor tank dies
only when both tanks hit it within a window; a lone hit does nothing) and **the eagle's wall open** on chosen sides (the
shovel leaves the gaps). Practice games on the laptop (variation 9, a handful a team) found no edge for the teams that
coordinate: under the armor rule, teams that never plan together pair their hits as often, because both tanks already go
for the same nearby enemy; with the wall open, the guard script does not cover the gap. The joint search under the open
wall is untested (too heavy for the laptop).

## Step 1, the screen (practice games, not counted; needs its own yes)

- **Rules:** armor needs both tanks within 1 s (pair=60) and within 3 s (pair=180); the eagle's wall open on top
  (open=top) and on top and left (open=top,left).
- **Teams (no model):** the search teams holding fire: separate (3 futures an answer), joint (3 futures, pairs of each
  tank's 8 best), stronger separate (5 futures; about the joint team's computation); the script teams heed, focus,
  guard (P1 never leaves the eagle) and guard2 (neither does).
- **Games:** variation 9 (not used by any counted game) on 8 maps with armor: 2, 4, 12, 13, 17, 21, 26, 33. That is 96
  search games and 128 script games. Every search game is played again through the normal harness: as predicted, replay
  exact.
- **Decision rule (fixed now, in `tools/calibration_report.py`):** a rule qualifies when the joint search wins at least 2
  more of its 8 games than the stronger separate search and destroys more enemies a game; the qualifying rule with the
  largest gap in wins is chosen (ties: the larger gap in enemies destroyed). If none qualifies, or any game fails the
  replay check, there is no counted run: the paper reports the screen as an exploratory pilot (the rules, the numbers,
  and that planning together did not pay in them), and the limitation stays.
- **Where and cost:** the Duke cluster is full (82 jobs waiting, 4 idle cores of about 1,680 at 3:00 AM ET), so one Amazon
  c7a.16xlarge (64 cores, about $3.30 an hour at list price) on the AWS credit, no key of any kind on it, shutting itself
  down 150 minutes after boot whatever happens, terminated as soon as the results are copied. About 45 minutes in all,
  about $2.50; stop at $5.

## Step 2, the counted run (only if step 1 chooses a rule; needs its own yes)

The chosen rule on maps 1-35, variations 6-8 (105 games a team): the three search teams and the four script teams, about
735 games, and the base game for the script teams that lack it (focus, guard and guard2 on variations 7 and 8; the
search teams' base-game games exist: `results/2026-11-17-holdfire-control`). Predictions written after step 1, before
step 2. **Planned comparisons:** joint minus stronger separate in wins under the rule (paired by map and variation, maps
resampled, 95% interval), and the same difference under the rule minus in the base game. About 75 minutes on the same
kind of machine, about $5; stop at $10.

## Step 1 result (the screen, 18 Nov, 2:44-3:24 PM ET; the author's yes: "B", about 2:40 PM ET)

One Amazon c7a.16xlarge on the AWS credit, 40 minutes, about $2.20 at list price, terminated, key and firewall rule
deleted. Variation 9 on maps 2, 4, 12, 13, 17, 21, 26 and 33: 96 search games and 128 script games, every one replayed
exactly (search games also as predicted). The decision rule chose **armor needs both tanks within 3 s (pair=180)**: the
joint search won 4 of 8, the stronger separate search 1 of 8 (+3), destroying 1.00 more enemies a game; pair=60 -2,
open=top 0, open=top,left +1. The whole gap came from maps 2, 4, 12 and 13 (the joint team lost all four of the others),
and it is the best of four rules on 8 games each, so it is likely an overestimate. Report:
`results/2026-11-18-coordination-control/outputs/screen/screen_report.txt`.

## Step 2 predictions (written after step 1 and before step 2; pushed before any counted game)

Rule pair=180 on maps 1-35, variations 6-8 (105 games a team); the base game is the hold-fire control's games of the same
three teams on the same maps and variations (`results/2026-11-17-holdfire-control`, joint 54, stronger separate 72,
separate 47 wins). Report: `tools/cc_report.py` (checked on the base game against itself: it gives the published -17.1
points, -30.5 to -4.8, p = 0.021, and a difference of exactly 0). Judged by the paper's rule: confirmed, contradicted or
inconclusive by the whole 95% interval (maps resampled), a direction and a range judged separately.

- **CC2 (planned; the positive control):** wins, (joint minus stronger separate under the rule) minus (the same in the base
  game): above zero, its interval above zero; guess +15 to +40 points.
- **CC1 (planned):** wins, joint minus stronger separate under the rule: above zero; guess +5 to +25 points. Its interval may
  well include zero: maps 1 and 7 have no armor tank and several have one or two, so on those maps the rule changes
  little and the base game's 17-point lead of the stronger separate search remains.
- **Mechanism (descriptive):** armor tanks destroyed by a pair of hits, a game: joint above stronger separate.
- **Secondary:** joint minus separate under the rule, and the same minus the base game's (+6.7): both above zero, intervals
  not predicted.
- **Script teams:** reported only, as in step 1.

**What the paper says either way.** If CC2 is confirmed: in a variant built so that coordination pays, the same team check
finds the joint planner's gain, so the base game's null is about the game, not the measure; the limitation sentence and
Section 4's conclusion change. If CC2 is inconclusive or contradicted: the variant and both steps go in the appendix as a
control that did not separate the two explanations, and the limitation stays.

**Checks before the first counted game, on the machine:** the full environment and Python test suites pass; the search
tool with no rule plays three saved base-game games (one a team) with exactly their saved answers (so the base game and
the rule games come from the same planner). **Batches:** variation 6 first (105 search games, read before going on), then
variations 7 and 8. Script teams under the rule alongside; the base game for the script teams that lack it (focus and guard
on variations 7-8, guard2 on 6-8). **Cost:** the screen's measured times give about 45 minutes on one c7a.16xlarge, about
$2.50 on the AWS credit; the machine shuts itself down 120 minutes after boot whatever happens (at most about $6.60).
**Needs its own yes.**

## Step 2 result (18 Nov, 4:21-5:10 PM ET; the author's "yes")

CC2 +12.4 points (-1.9 to +26.7), p = 0.13: **inconclusive** (direction and range). CC1 -4.8 (-14.3 to +4.8): direction
inconclusive, range contradicted. Paired armor kills a game: joint 2.77, stronger separate 2.66 (held, barely). Joint minus
separate under the rule +12.4 (+2.9 to +21.9): confirmed in direction; minus the base game's, +5.7: inconclusive. As fixed
above: the variant and both steps go in the appendix as a control that did not separate the two explanations, and the
limitation stays. Details: `results/2026-11-18-coordination-control/README.md`.
