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
