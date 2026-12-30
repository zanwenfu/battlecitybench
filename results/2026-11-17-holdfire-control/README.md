# The search teams with the heeding scripts' hold-fire rule (17 Nov 2026; free of model calls, one rented machine)

> **Correction, 7 Dec 2026:** PH3's "below 1 a game held for the joint team (0.98)" is re-judged as inconclusive, because its interval (0.73 to 1.23) spans 1, while the separate team's 1.36 (1.04 to 1.70) contradicts the prediction; the other results here stand; see paper/draft.md VI.75 and results/2026-11-18-review4-checks/README.md.

**Plan, fixed and pushed before any game:** `research_notes/holdfire_control_plan_2026-11-17.md` (PH1-PH3, amended once
before the counted batches, below). **The author's yes:** to the experiment ("yes to all", 17 Nov about 8:45 PM ET, step 3
of the senior reviewer's plan) and to running it on Amazon when the Duke queue estimated a start after the deadline
("yes to aws", about 8:52 PM ET; AWS credit, about $3-5, stop at $10). **Why:** the senior reviewer
(`research_notes/blind_review_2026-11-17-paper3/review_senior.md`, M1): the joint search team hits its own teammate about
3 times a game, so "planning together gains no more than extra computation" might only say that this coordinator plays
badly.

## What was built (free)

- `tools/team_search_hold.ts`: a copy of the positive control's two-tank search team with one setting, `hold`. With
  hold=0 it plays the original's answers exactly (checked on map 1, seed 6, 6 turns, both teams, before and after the fix
  below). With hold=1 every answer of both tanks, in the real game and in every simulated future, keeps the heeding
  scripts' rule: no shot when the teammate is the first thing the bullet would hit (no brick before it), in any way it
  could leave (the way the tank faces, turns to or drives), read from the same lane view as the text's LINES OF FIRE.
  The answers recorded are the ones played, after the rule.
- `jobs/hf.sbatch` (the Duke job, not run: the queue's estimate was after the deadline) and the same commands without
  Slurm on the rented machine.
- `tools/holdfire_report.py`: the plan's comparisons, with the paper's team measures (hits on the teammate from each
  answer's outcome line).

## Where it ran

One Amazon c7a.16xlarge (64 cores, us-east-1), launched 8:55 PM ET, the code copied from the commit (checksums equal to
the laptop's), Node 22 and Python 3.11, no key of any kind on it; it shuts itself down (and is terminated) 150 minutes
after boot whatever happens. Each game is searched, then played again through the normal harness and checked: as
predicted, replay exact.

## Checks

- **Sample (map 16, seed 6, separate and joint; 8:56-8:58 PM ET):** both games won; replay exact; all 16 held shots fall on
  turns where the logged text names YOUR TEAMMATE first in a way the bullet could leave, with fire off.
- **Batch 1, first run (seed 6, three teams; 9:00-9:09 PM ET): kept as a record, not a result** (`outputs/
  batch1_first_run.tar.xz`). Every game replayed exactly, but 16% of held shots fell where bricks stood between the tank
  and its teammate ("brick ...; behind it YOUR TEAMMATE"), which the heeding scripts do not hold. The player was fixed
  (the teammate must be the first thing hit), the plan amended, and the batch run again.
- **Batch 1 (seed 6, three teams; 9:12-9:20 PM ET):** 105 games, all as predicted, replay exact, no errors; every held shot
  (747) on a turn where the text names the teammate first, with fire off.
- **Counting hits on the teammate:** from each answer's outcome line ("YOUR BULLET HIT YOUR TEAMMATE"), as the paper's
  team table does; counting mentions in the turn texts gives about four times as many, because the texts repeat it.
- **Batch 2 (seeds 7-8, three teams; 9:20-9:34 PM ET):** 210 games, all as predicted, replay exact, no errors; every held
  shot (1,542) on a turn where the text names the teammate first, with fire off.
- **Machine:** terminated at 9:37 PM ET (about 42 minutes, about $2.30 at list price on the AWS credit); its key pair and
  firewall rule deleted, no disk left; the local key deleted. The archives copied with equal SHA-256.

## Results (`outputs/holdfire_report.txt`; 105 games each, paired by map and variation)

| Team | Wins | Base lost | Both out | Hits on the teammate a game |
|---|---|---|---|---|
| Separate search, hold | 47 | 29 | 29 | 1.36 |
| Joint search, hold | 54 | 26 | 25 | 0.98 |
| Stronger separate search (5 futures), hold | 72 | 17 | 16 | 1.50 |
| Separate search (original) | 44 | 32 | 29 | 3.16 |
| Joint search (original) | 57 | 20 | 28 | 2.90 |
| Stronger separate search (original) | 69 | 26 | 10 | 3.54 |
| Heeding scripts | 59 | 17 | 29 | 0.85 |

- **PH1 (planned), joint minus separate, both holding fire:** +6.7 points (-1.9 to +15.2), p = 0.23. Held as written (point
  estimate between 0 and +15), but no longer clear: the original joint gain was +12.4 (+3.8 to +21.0).
- **PH2 (planned), what the rule is worth to the separate team:** +2.9 points (-6.7 to +13.3), p = 0.71. Held as written
  (point estimate above 0), not clear.
- **PH3 (mechanism check):** hits on the teammate fall by 1.80 a game for the separate team (-2.41 to -1.25) and 1.92 for
  the joint team (-2.52 to -1.35). The prediction "below 1 a game" held for the joint team (0.98) and failed for the
  separate team (1.36): the rule cannot stop a teammate driving into the line after the shot.
- **Exploratory:** the stronger separate search, holding fire, beats the joint team holding fire by **+17.1 points (+4.8
  to +30.5), p = 0.021**, at about the joint team's computation; the separate search holding fire still wins 11.4 points
  fewer than the heeding scripts (-23.8 to +1.0), p = 0.11.

## Plain conclusion

- With friendly fire handled the way the heeding scripts handle it, teammate hits fall from about 3 a game to about 1, and
  planning both tanks together still gains no more than the same computation spent on more simulated futures: the joint
  gain shrinks to +6.7 points (not clear) while more futures win 17 points more than joint planning (clear).
- The heeding scripts' lead over the search team is not mainly their hold-fire rule: with the rule, the search still
  trails them by about 11 points.
- So the paper's teams finding does not rest on a coordinator that shoots its teammate.

## Files

- `tools/team_search_hold.ts` and its bundle `team_search_hold.mjs`; `tools/holdfire_report.py`.
- `outputs/holdfire_runs.tar.xz`: the 315 counted games (sep/, joint/, strong/); `outputs/holdfire_plans_games.tar.xz`:
  plans, harness checks, logs and the sample's two games; `outputs/batch1_first_run.tar.xz`: the record of the first
  batch-1 run before the fix; `outputs/holdfire_report.txt`.
