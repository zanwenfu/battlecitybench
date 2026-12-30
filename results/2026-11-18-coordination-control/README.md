# A game where coordination should pay (18 Nov 2026; done: the planned control is inconclusive)

**Why:** the fourth and fifth blind senior reviews (`research_notes/blind_review_2026-11-18-paper4/review_senior.md`,
`research_notes/blind_review_2026-11-18-paper5/review_senior.md`, M1) both say the paper has no positive control at the
level of the game: every test of planning together within one player is null at equal resources, so "the scores cannot
see coordination" is not separated from "this game has little coordination to see". The fifth names a variant where
coordination pays by construction, played by the search and script teams, as half of its path to a 5. **The author's yes:**
"yes to both" (18 Nov, about 1:35 AM ET), to the free writing fixes and to this experiment, after I said that I would show
the plan and predictions before any game and that the first design might not create a clear payoff. **Paper sentence it
would change:** the limitation "since this game rewards our planner little, we have not shown that the team checks
detect a large gain where one exists", and Section 4's conclusion.

## What was built (free; no model, no key)

- **Armor needs both tanks** (`env/src/armorpair.ts`, reset option `armorPair`, frames): an enemy armor tank (a quarter
  of the enemies: 169 of 700 on the 35 maps; none on maps 1 and 7) is destroyed only when both player tanks hit it within
  the window; a lone hit does no damage (it still makes a carrier drop its power-up); the hit that pairs destroys it,
  credited to that shooter as the engine does; a bullet whose tank has left the field neither damages nor pairs; the
  grenade still destroys armor. The scene counts paired kills apart from the grenade's (`armorPairKills`).
- **The eagle's wall open** (`env/src/eagleopen.ts`, reset option `eagleOpen`: top, left, right): the strip of wall next to
  the eagle on those sides has no brick or steel for the whole game; the shovel walls in the rest and leaves the gaps.
- Both are plain functions on the scene or map that read `this`, with their state as data, so the search players'
  copies carry them. Tests: `env/test/armorpair.test.ts` (10), `env/test/eagleopen.test.ts` (6),
  `python/tests/test_armor_pair.py` (4), each passing, with the log and viewer tests. **The full suites have not been rerun
  since the open-wall rule was added** (a laptop run of the Python suite on 18 Nov finished, but its summary line was cut off
  by mistake, so it is not counted); they run on the counted run's machine before its first game. The harness plays these rules only with two players marked as scripted (the v1.2 rules text would be false for a
  model), logs them in the config, and replay and the viewer pass them on; a new log fixture,
  `python/tests/fixtures/logs/v4_turn_armor_pair.jsonl` (`tools/make_fixture.py`), replays exactly, and replayed without its
  rule it is caught.
- **Copies stay exact under the armor rule** (`tools/probe_pair.ts`, `outputs/practice/copy_check_armor.txt`): on stages
  2, 12, 15 and 20, stepping through a fresh copy each step differs from stepping directly in 0 steps; after side trips on
  copies only id numbers differ (a field-by-field look found nothing else, with or without the rule); taking the rule
  off a copy, or playing without it, changes the game wherever an armor tank was hit.
- **Tools:** `tools/team_search_pair.ts` (the hold-fire search teams with `pair=` and, to come, `open=`; with neither it
  plays the hold-fire tool's answers exactly, checked on map 2, variation 9, 4 turns, both teams),
  `tools/pair_plans_to_logs.py` (plays the search's answers through the normal harness under the rule and checks them:
  as predicted, replay exact), `tools/pair_scripts.py` (the script teams heed, split, focus, guard and guard2, under
  any of the rules), `jobs/run_cc.sh` (one rented machine), `tools/calibration_report.py`.

## Practice games (free, on the laptop, variation 9; tests of the design, not results)

- **Armor needs both tanks does not reward planning together.** Paired kills happen, but teams that never plan together
  pair as often as those that do: the heeding scripts 4 paired armor kills on map 12 against 2 for focus fire (3 s window;
  maps 4, 12 and 26, 3 games each, every game lost); the separate search 4 against the joint search's 3 in 110 turns of
  map 12 (3 s window); the joint search 0 of 8 armor tanks in 90 turns of map 15 (1 s window). Both tanks already go for
  the same nearby enemy, so their hits pair without planning; the rule mostly makes the game harder for every team.
- **The open wall, with the existing scripts, does not reward a guard.** Top open: two hunters (heed) and guard and hunt
  each won 1 of 3 games and lost the base in 1; top and left open: guard and hunt lost the base in all 3, two hunters in 2.
  The guard script stays by its start square instead of covering the gap.
- **Wins barely see a known coordination failure in the base game either:** two plain hint followers that ignore the
  warning about their teammate freeze each other 6.0 times a game yet won 49% of 35 games, against 51% for the heeding
  scripts (`results/2026-11-14-team-fixes`).

## The screen (step 1 of the plan; practice games, not counted; the author's yes: "B", 18 Nov about 2:40 PM ET)

**Where:** one Amazon c7a.16xlarge (64 cores, us-east-1) on the AWS credit, launched 2:44 PM ET and terminated 3:24 PM ET
(40 minutes, about $2.20 at list price); set to shut itself down 90 minutes after boot so it could not pass the $5 stop;
code copied from the commit (checksums equal to the laptop's), Node 22 and Python 3.11, no key of any kind on it; its key
pair and firewall rule deleted, no disk left, the local key deleted.

**Checks before it:** the open-wall rule's copy check (`tools/probe_open.ts`, `outputs/practice/copy_check_open.txt`): on
maps 12, 2 and 21, stepping through a fresh copy each step differs in 0 steps and side trips change only id numbers; the
shovel started in a copy keeps the gaps open through its whole cycle, plays as the same shovel in a game replayed to that
point, and leaves the original untouched; a copy without the shovel's wrapper walls the gaps in, and the game without the
rule differs, so the check can see both faults. The search bundle rebuilt from the source is identical to the committed one.

**Two bugs found by the test batches on the machine, fixed before any game that counts in the screen:**
- The job script gathered a rule's plan files with `open-top-*`, which also took `open-top-left`'s: the test batch showed 2
  games under open=top. Fixed (the map and variation must follow the tag), and `calibration_report.py` now refuses any game
  filed under a rule it was not played under (it said STOP on the mixed test files).
- With no test setting, every search job line ended in a blank, and `xargs -L` joins such a line to the next: the first half
  of the screen stopped in its first second, before any search game (its script games set aside, not used). Fixed by
  trimming the lines, and tested with a setting that ends in a blank.
- Not a bug in the games: my watcher reported the first half 14 minutes after it finished, about $0.75 of idle machine.

**Results** (`outputs/screen/screen_report.txt`; 8 games a team and rule; every game replayed exactly, search games also as
predicted; wins of 8):

| Rule | Joint | Stronger separate | Separate | Heed | Focus | Guard | Guard2 |
|---|---|---|---|---|---|---|---|
| armor needs both tanks within 1 s | 1 | 3 | 2 | 0 | 0 | 1 | 0 |
| armor needs both tanks within 3 s | 4 | 1 | 2 | 0 | 0 | 1 | 0 |
| the eagle's wall open on top | 4 | 4 | 1 | 3 | 2 | 3 | 2 |
| the eagle's wall open on top and left | 4 | 3 | 4 | 2 | 3 | 0 | 1 |

- **The decision rule chose armor needs both tanks within 3 s:** the joint search won 4 of 8 against 1 of 8 for the stronger
  separate search (+3), destroyed 1.00 more enemies a game, and destroyed 3.75 armor tanks a game by a pair of hits against
  2.50. The gap came from maps 2, 4, 12 and 13; on 17, 21, 26 and 33 the joint team lost every game. It is the best of four
  rules on 8 games each, so it is likely an overestimate: the counted run decides.
- The open wall did not reward planning together, and the guard scripts did not defend better (guard and hunt lost the base
  in 6 of 8 games with top and left open, two hunters in 6 of 8).
- So the practice games' reading of the armor rule was wrong for the search teams: the scripts that never plan together
  pair their hits about as often as focus fire, but the joint search pairs more than the separate searches.

## The counted run (step 2; the author's yes: "yes", 18 Nov before 4:20 PM ET; predictions pushed before it)

**Where:** one Amazon c7a.16xlarge on the AWS credit, launched 4:21 PM ET, terminated 5:10 PM ET (49 minutes, about
$2.70 at list price; with the screen, about $4.90 for the experiment); set to shut itself down 120 minutes after boot;
code from the commit (checksums equal), no key of any kind on it; key pair and firewall rule deleted, no disk left, the
local key deleted.

**Checks before the first counted game, all passed:** the full environment suite (168 tests, after one of the new armor
tests was given a longer time limit: it took 6.5 s against vitest's 5 s default) and type check; the full Python suite (287
tests, after installing git on the machine: the sweep tests record the commit with it); the game server rebuilt on the
machine is identical to the copied one; the search tool with no rule reproduced three saved base-game games (one a team)
answer for answer. **After the run:** every one of the 315 search games played as predicted and replayed exactly, and the
420 script games under the rule and 280 base-game script games replayed exactly; on maps 1 and 7, which send no armor tank,
all 18 search games are the base game's answer for answer (`outputs/counted/cc_no_armor_check.txt`); the heeding scripts'
base game played again gives the saved games' results and kills in 35 of 35. Variation 6 was checked (validity only, not
results) before variations 7 and 8 ran.

**Results** (`outputs/counted/cc_report.txt`; 105 games a team, paired by map and variation, maps resampled):

| Team | Wins, rule | Wins, base game | Base lost, rule | Armor tanks destroyed a game, rule (by a pair of hits) |
|---|---|---|---|---|
| Joint search | 48 | 54 | 42 | 2.83 (2.77) |
| Stronger separate search (equal computation) | 53 | 72 | 31 | 2.72 (2.66) |
| Separate search | 35 | 47 | 41 | 2.12 (2.06) |

- **CC2 (planned; the positive control): inconclusive.** Joint minus stronger separate under the rule, minus the same in the
  base game: **+12.4 points (-1.9 to +26.7), p = 0.13**. The predicted direction, but the interval includes zero; the
  guessed range (+15 to +40) inconclusive.
- **CC1 (planned): inconclusive in direction, range contradicted.** Joint minus stronger separate under the rule: -4.8 points
  (-14.3 to +4.8), p = 0.45 (guess +5 to +25).
- **Mechanism (descriptive): held only barely.** Armor tanks destroyed by a pair of hits: joint 2.77 a game, stronger separate
  2.66. Planning together does not pair hits much more than planning each tank alone with its teammate assumed to hunt,
  as the practice games suggested: both tanks already go for the same nearby enemy.
- **Secondary:** joint minus separate (three futures) under the rule +12.4 (+2.9 to +21.9), p = 0.023, confirmed in direction;
  the same minus the base game's +5.7 (-3.8 to +16.2), inconclusive. Exploratory: the rule costs the stronger separate
  search 18.1 points of wins (-29.5 to -7.6), p = 0.005, and the joint search 5.7 (-14.3 to +2.9); the joint search loses its
  base more often under the rule than the stronger separate search (+10.5 points, +2.9 to +18.1).
- **The screen's gap did not hold:** 4 wins against 1 on 8 practice games, the best of four rules; on 105 fresh games the
  stronger separate search still wins more under the rule (53 against 48).
- **Script teams (reported only; `outputs/counted/cc_scripts_report.txt`):** the rule costs every script team 31 to 36 wins
  (heed 59 to 24, focus 56 to 20, guard 51 to 20, guard2 48 to 17); paired kills a game heed 1.93, focus 1.56, guard 1.52,
  guard2 1.22.

**Plain conclusion:** in a variant built so that an armor tank needs both tanks, the planned check does not show a gain for
planning together: the joint team's standing against the equally strong separate team improves by about 12 points relative
to the base game, but 105 games cannot tell that from zero, and the joint team pairs its hits barely more often (2.77
against 2.66 a game). So the variant did not create coordination that our planner exploits, and it does not separate
"the checks cannot see coordination" from "there is little for these players to coordinate". As the plan fixed, the
variant and both steps go in the appendix as a control that did not separate the two explanations, and the paper's
limitation stays.

## Files

- `tools/`, `jobs/`; `outputs/practice/` (the practice games' summary rows and the copy checks).
- `outputs/screen/`: `screen_report.txt`, `games/` (one row a game), `cc_screen_runs.tar.xz` (the screen's game logs),
  `cc_screen_plans_games.tar.xz` (plans, harness checks and the job logs), `cc_screen_tests.tar.xz` (the test batches and the
  stopped first half, kept as a record), `SHA256SUMS`.
- `outputs/counted/`: `cc_report.txt` (the planned comparisons), `cc_scripts_report.txt`, `cc_mechanism.txt`,
  `cc_no_armor_check.txt`, `games/` (one row a game), `cc_runs.tar.xz` (the 315 search games' logs: joint/, strong/, sep/),
  `cc_script_runs.tar.xz` (the script games' logs), `cc_plans_games.tar.xz` (plans, job logs, the test suites' logs and the
  same-planner check), `SHA256SUMS`.
- `tools/cc_report.py`, `tools/cc_scripts_report.py`, `tools/cc_no_armor_check.py`.
