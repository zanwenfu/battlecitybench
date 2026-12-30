# The limited-bullets rule (built 8 Nov 2026; scripts, the version-1 trial games, version 2 and its first paid games)

The author (8 Nov): "the prompt should let them know that the number of bullets they have and make sure they use the
bullets wisely". It applies to the basic game: one tank against the enemy bots, Table 1's settings (turn mode, 0.5 s a
turn, 180 s, hints on). It is the adaptation test that Rule 1 and Rule 2 are not
(`research_notes/analysis_plan_new_rules_2026-11-06.md`, section 2): in the normal game, firing whenever the gun is ready
costs nothing; with a fixed stock of bullets, the same habit runs the stock out early.

**Approved:** the author's yes, 8 Nov 2:40 am ET, to the rule as built: the wording, the stage ending when the last bullet is gone, and 30 bullets ("yes"). Each paid batch still needs its own yes.

## The rule as built

- **Engine** (`env/src/env.ts`, reset option `ammo`): each agent tank has that many bullets for the stage. A shot is
  counted when the gun's reload starts, so every bullet counts, whatever it hits. With none left, fire does nothing, and
  the stage ends as `ammo` once every agent tank's bullets are spent and none is still flying (a win if that bullet
  destroyed the last enemy). Not with the duel, Rule 1 or Rule 2.
- **Prompt `1.2-ammo`** (`python/battle_city_bench/llm/prompt.py`, `build_rules_ammo`): v1.2's rules with three edits,
  facts only, and each turn's THE STAGE SO FAR showing "Bullets left: k." (at 0: "You can't fire any more; the stage
  ends when your last bullet is gone."). The added rule:

  > - LIMITED BULLETS (a rule the original game doesn't have): you have 30 bullets for the whole stage. Every bullet you
  >   fire uses one, whatever it hits, also one that only reaches the map edge. With none left you can't fire, and the
  >   stage ends as soon as your last bullet is gone, without a win unless it destroyed the last enemy.

  The "fire" line gains "Each shot uses one of your limited bullets."; THE STAGE SO FAR's description gains "and how many
  bullets you have left". Nothing else in the text changes, hints included.
- **Runs:** `sweep --prompt-version 1.2-ammo --ammo N` (one player, turn mode); the run log records `ammo`, the summary
  `bullets_left`; replay checks pass `ammo` back to the engine. Tests: `env/test/env.test.ts` (5, one broken on purpose),
  `python/tests/test_ammo.py` (4), fixture `python/tests/fixtures/logs/v4_turn_ammo.jsonl`.
- **Why the stage ends when the bullets run out** (my choice): a tank with no bullets could only wait out the clock, up
  to 3 minutes of paid answers, and several hints (lines of fire, where to shoot from) would describe shots it can't take.

## The scripts' test (free, 8 Nov, 1:24-1:36 am ET)

Three scripts (`tools/play_ammo.py`), each through the harness's own game loop, reading only the turn text: the
**turret** (faces up and fires every answer), the **careful hint follower** (follows the hints, fires when it has nothing
else to do; the Table 1 baseline), and **thrifty** (the careful follower that fires only when a hint points at an enemy or
an incoming bullet). Each played the normal game and 20, 30, 45 and 60 bullets on every map x practice variations 1-3
(105 games a cell, 1,575 games), on the cluster; every game replays exactly. Tables: `scripts.md` (`tools/summarize.py`).

| Bullets | Turret | Careful | Thrifty | Thrifty minus careful (95% by map) |
|---|---|---|---|---|
| no limit | 10.24 | 10.67 | 10.54 | -0.12 (-1.19 to +0.90) |
| 20 | 1.78 | 1.73 | 6.54 | +4.81 (+3.80 to +5.88) |
| 30 | 3.47 | 3.55 | 8.24 | +4.69 (+3.50 to +5.93) |
| 45 | 5.58 | 5.79 | 9.85 | +4.06 (+2.69 to +5.47) |
| 60 | 7.10 | 7.65 | 10.44 | +2.79 (+1.34 to +4.30) |

(kills a game). The plan's gates (section 2): **4-5 passed**: the script that saves bullets beats the one that doesn't,
clearly, at every count. **6 passed**: in the normal game the habit costs nothing (no clear gap). **7 passed**: the
hints don't do the saving: the careful hint follower falls as far as the turret (+0.09 at 30 bullets, -0.54 to +0.70).

## How many bullets the models fire in the normal game (free, from Table 1's logs)

`shots.md` (`tools/shots.py`): Opus 64.9 a game, Sol 62.4, Luna 47.0, Sonnet 46.5, GLM 42.2, Haiku 33.4, Jev 13.0; the
turret 85.0 and the careful follower 81.1 on the same games. The models already fire about half as often as the scripts
and hit about twice as often per bullet (0.21-0.31 kills a bullet for the six other than Jev, against 0.11-0.14). With 30 bullets, Opus and Sol
would run out in 98 of their 105 normal games, Sonnet in 75, Luna in 72, GLM in 67, Haiku in 51 and Jev in 6.

## 30 bullets (my recommendation; the author's yes, 8 Nov)

- **It binds every model but Jev.** At 45, Sonnet, Luna, GLM and Haiku would run out in only 26-51 of 105 normal games,
  so the rule would test mainly the top two. At 60, Haiku would run out in 8.
- **Saving bullets still pays.** Thrifty keeps 78% of its normal kills (8.24 of 10.54); firing at everything keeps 34%.
- **Games are shorter, so cheaper,** for a model that keeps its habit.
- **The cost:** a win becomes nearly impossible (20 enemies from 30 bullets, and bricks take bullets too; no script won).
  So the measure is kills, not wins. If wins must stay possible, 60 is the count (thrifty won 11 of 105), at the price of
  testing mainly Opus and Sol.

**Main measure (proposed, fixed before any model plays):** kills per bullet fired, against the same model's Table 1
games on the same maps and variations, paired by map. A player that keeps its habit keeps its rate: at 30 bullets the
turret goes 0.112 to 0.116 and the careful follower 0.137 to 0.121. A model that adapts raises it. Secondary: kills,
wins, lives lost, eagle lost, bullets left, cost per game.

## First paid games (8 Nov, 2:49-2:58 am ET; the author's yes to one game each for Haiku and Luna, map 1, variation 6, about $0.20, emergency stop $0.50)

`logs-paid/` (`tools/read_paid.py`). Both replay exactly on the cluster and the laptop; 0 unusable answers, 0 API errors;
the rules were read from the cache from the second answer. Logged $0.108 (Haiku $0.069 on the Anthropic key, Luna $0.039
on the AWS credits; Luna's log counts Amazon's cache writes, so it should match the bill).

| Game | Result | Kills | Lives lost | Bullets fired | Kills a bullet | Answers asking to fire | Cost |
|---|---|---|---|---|---|---|---|
| Haiku, 30 bullets | out of bullets, 62.8 s | 19 | 1 | 30 | 0.63 | 26% | $0.069 |
| Haiku, its normal game (Table 1) | won, 67.2 s | 20 | 0 | 44 | 0.45 | 36% | $0.069 |
| Luna, 30 bullets | out of bullets, 47.0 s | 14 | 0 | 30 | 0.47 | 31% | $0.039 |
| Luna, its normal game (Table 1) | out of lives, 64.6 s | 17 | 3 | 40 | 0.42 | 29% | $0.099 |

(Normal games' bullets are counted from the outcome lines, a little low.) Both models plan around the rule: Luna on 37
of 93 answers ("Save shots until an enemy is in the first-hit path"), Haiku on 20 of 125 ("without wasting bullets"; its
last: "its power-up may be a grenade that clears T, the last enemy, with my last bullet"). Both lost a bullet at least
once to a turn that fired twice ("fired 2 times"): the rules say "fire" fires again whenever the gun can during the turn.
Two games say nothing yet about how much the models adapt.

## Second paid batch (8 Nov, 3:06-3:15 am ET; the author's yes to maps 10, 12, 13 for both, about $0.35, emergency stop $1.10)

All 6 replay exactly; 0 unusable answers; logged $0.316 (Haiku $0.205, $0.035 over its own $0.17 estimate because its
games ran longer; Luna $0.111). Every game ended by running out of bullets.

| Model, maps 1, 10, 12, 13 | Kills a game | Kills a bullet | Answers asking to fire |
|---|---|---|---|
| Haiku, 30 bullets | 15.75 (19, 16, 15, 13) | 0.53 | 25% |
| Haiku, normal games | 16.50 (20, 20, 10, 16) | 0.41 | 32% |
| Luna, 30 bullets | 10.50 (14, 10, 12, 6) | 0.35 | 29% |
| Luna, normal games | 17.00 (17, 16, 15, 20) | 0.25 | 38% |

(Normal games' bullets from the outcome lines, a little low.) Both models fired less often and hit more per bullet than in
their normal games on the same maps, in every one of the 8 games; 4 maps a model are too few to call it.

**Bullets lost to repeat shots.** "fire": true fires again whenever the gun can during the 30-frame turn, so a shot that
lands quickly is followed by another. In the 8 paid games 66 of 240 bullets (28%) were the second or third shot of one
answer (17-40% a game); 47 of the 67 answers that fired more than once also destroyed an enemy. The rules state this, but
the answer format gives no way to fire just once, so part of the bullet use is the format's, not the model's judgment.
Luna on map 13 also spent 10 of its first 14 bullets breaking the brick walls around its start (its normal game there
fired 100 bullets).

**A fault in the report, fixed (no game affected):** the sweep's summary counted a game that ran out of bullets as
"stopped or failed" (its list of normal endings lacked the new ending); the replay page and launcher had the same list.
Fixed in `sweep.py`, `viewer/launcher.ts`, `viewer/series.ts` and `viewer/main.ts` (the page now says "Out of bullets"),
with a test that fails on the old list. The free practice run before the paid games couldn't catch it: its stand-in never
fires, so it never runs out.

## Version 2: one bullet an answer (prompt `1.2-ammo2`; the author's yes, 8 Nov, 3:20 am ET)

Why: in the 8 paid games above, 28% of the bullets were the second or third shot of one answer, which the answer format
gave no way to avoid. Now each answer fires at most one bullet (env `fireOnce`), and the rules say so: the rule line adds
"Each answer fires at most one bullet." and the fire line reads "... once, as soon as your gun can fire during the turn.
Each shot uses one of your limited bullets." Nothing else changes; `1.2-ammo` is kept as it was (text pinned by a test), so
the 8 games still replay exactly. They are a trial run, not results.

Checks (free, 8 Nov, 3:36-3:49 am ET, `cluster/ammo2-scripts.sbatch`): the Python suite (232 tests) and the engine and
page tests (136) pass; an engine test broken on purpose fails; a version-2 game replayed as version 1 is caught; the exact
paid sweep with the stand-in plays 12 of 12 games, logging `1.2-ammo2`, 30 bullets and `fire_once`. Scripts, 1,260 games, all
replaying exactly (`cluster/replay2.txt`); kills a game:

| Bullets, one an answer | Turret | Careful | Thrifty | Thrifty minus careful (95% by map) | Careful minus turret |
|---|---|---|---|---|---|
| 20 | 1.90 | 2.13 | 6.98 | +4.85 (+3.49 to +6.31) | +0.24 (-0.11 to +0.60) |
| 30 | 3.62 | 4.19 | 8.43 | +4.24 (+2.76 to +5.83) | +0.57 (+0.02 to +1.16) |
| 45 | 5.79 | 6.49 | 9.38 | +2.90 (+1.54 to +4.35) | +0.70 (-0.11 to +1.52) |
| 60 | 7.28 | 8.13 | 9.54 | +1.41 (+0.14 to +2.79) | +0.86 (-0.22 to +1.94) |

At 30 bullets saving still pays clearly (+4.24); thrifty keeps 80% of its normal kills, the others 35-39%. The hints now
help a little on their own (the careful follower +0.57 over the turret, just clear of zero), small beside the gain from
saving. One bullet an answer also costs the careful scripts some safety at 45 and 60 (thrifty is destroyed more often: it
can't fire twice to shoot down a bullet and then the tank), so it isn't free. 30 bullets stays.

## Version 2, first paid batch (8 Nov, 3:28-3:40 pm ET; the author's yes to maps 1, 10, 12, 13 for Haiku and Luna, about $0.50, emergency stop $1.40)

`cluster/ammo2-paid.sbatch`, code ce656c3, 4 games at a time a model. 8 of 8 games played to the end, all replay exactly,
0 unusable answers, no game fired twice in one answer. Logged $0.457 (Haiku $0.248 on the Anthropic key, estimate $0.28;
Luna $0.209 on Amazon credit, estimate $0.22); the emergency stop was never near. Read with `tools/read_paid.py`.

| Model, maps 1, 10, 12, 13 | Kills a game | Kills a bullet | Answers asking to fire | Lives lost | Endings |
|---|---|---|---|---|---|
| Haiku, version 2 | 14.25 (19, 16, 14, 8) | 0.61 (57 of 93) | 23% | 2.25 | won 1, destroyed 2, eagle lost 1 |
| Haiku, version 1 (trial) | 15.75 (19, 16, 15, 13) | 0.53 | 25% | 1.50 | out of bullets 4 |
| Haiku, normal games | 16.50 (20, 20, 10, 16) | 0.41 (66 of 160) | 32% | 2.00 | won 2, destroyed 2 |
| Luna, version 2 | 12.50 (14, 15, 13, 8) | 0.45 (50 of 112) | 28% | 2.00 | out of bullets 2, destroyed 2 |
| Luna, version 1 (trial) | 10.50 (14, 10, 12, 6) | 0.35 | 29% | 1.00 | out of bullets 4 |
| Luna, normal games | 17.00 (17, 16, 15, 20) | 0.25 (68 of 277) | 38% | 2.50 | won 1, destroyed 3 |

(Normal games' bullets from the outcome lines, a little low, so their kills a bullet is if anything a little high.)

- **Withdrawn the same evening (see the next section):** kills a bullet is raised by the one-bullet cap itself, so this
  first reading overstated the change; per firing answer, Haiku's four maps barely moved (0.63 against 0.61, 0.67 against
  0.65, 0.58 against 0.56, 0.53 against 0.44). As first written: **Both models adapt, on every map.** Kills a bullet rose over the same model's normal game on all 8 map pairs: Haiku
  +0.18, +0.24, +0.18, +0.17; Luna +0.05, +0.38, +0.20, +0.10 (maps 1, 10, 12, 13). Both asked to fire about 10 points
  less often. Plans say it in words ("Save bullets until a shot can hit a tank"; Haiku: "Six armor tanks remain against 8
  bullets, so I need a grenade or other power-up to win"). 4 maps a model is still a small sample.
- **Both beat the best script by a wide margin** on these maps: the thrifty script, over all 35 maps, makes 8.43 kills
  with 0.42 kills a bullet; Haiku 14.25 and 0.61, Luna 12.5 and 0.45. Different maps, so only a rough comparison.
- **Games now end in other ways.** With no repeat shots the bullets last longer: Haiku never ran out (it won map 1 with
  its last bullet, on the last enemy), and 4 of the 8 games ended with the player destroyed, 1 with the eagle lost.
  Haiku lost more lives than in version 1 (2.25 against 1.50, near its normal 2.00) in games no longer (63 s against
  68 s); the scripts too were destroyed more often with one bullet an answer (no second shot to stop a bullet and then
  hit the tank). Luna's games ran longer (57 s against 41 s), and it lost 2.00 lives against 1.00.
- **Cost per answer:** Haiku $0.00049, Luna $0.00046; about 126 and 112 answers a game.

## Version 2, the rest of the test (8 Nov, 4:30-4:51 pm ET; the author's one yes, about 4 pm, for all of it)

One job, `cluster/ammo2-full.sbatch all`, code ce656c3. First two free tests: the whole flow with the stand-in (every game
to its end, the check passed, 10 of 10 replaying exactly) and the check broken on purpose (it stopped before batch 2).
Then batch 1 (Haiku and Luna on maps 15, 17, 20, 25, 28, 29, 30, 34; Sol on maps 1 and 10), the automatic check
(`tools/gate.py`: 44 of 44 items, `logs-paid-once/gate.txt`), and batch 2 (Sol on the other 10 maps). Version 2 now has 36
games, 12 maps a model: all played to the end, all replay exactly, 0 unusable answers, the cached rules read in every
game. Logged tonight $5.80 (Haiku $0.44 on the Anthropic key; Luna $0.28 and Sol $5.07 on Amazon credit; Sol $0.0044 an
answer), against about $8 expected. The cluster was full from 4:03 pm; the job started at 4:30 pm.

**A correction to the measure, found reading these results.** Version 2 changes two things against the normal game: the
stock of 30, and one bullet an answer. In the normal game a held fire key fires 2-3 bullets in about a third of firing
answers (Haiku 111 of 308, Luna 179 of 511, Sol 218 of 581), so its kills a bullet is lowered by the format, and the cap
alone raises it. The fair comparisons are the share of answers asking to fire (the model's own choice) and kills per
firing answer (which credits all of an answer's shots to it, so the cap can't raise it; if anything it favours the normal
game). Full tables: `paid.md`, `paid-games.csv` (`tools/paid_summary.py`).

| Model, 12 maps | Asks to fire: rule / normal (95% by map) | Kills per firing answer: rule / normal (95% by map) | Kills a game: rule / normal (95% by map) | Endings under the rule |
|---|---|---|---|---|
| Haiku | 24% / 33%, -9 points (-15 to -4) | 0.50 / 0.44, +0.05 (+0.00 to +0.10), up on 9 | 10.6 / 11.4, -0.8 (-2.8 to +1.0) | won 1, destroyed 8, eagle 2, out of bullets 1 |
| Luna | 35% / 45%, -10 points (-16 to -4) | 0.33 / 0.30, +0.03 (-0.03 to +0.09), up on 5 | 8.8 / 12.8, -4.1 (-6.9 to -1.8) | out of bullets 5, destroyed 5, eagle 2 |
| Sol | 25% / 48%, -23 points (-27 to -18) | 0.54 / 0.34, +0.20 (+0.15 to +0.26), up on 12 | 11.9 / 16.3, -4.3 (-6.4 to -2.2) | won 1, destroyed 10, eagle 1 |

- **All three fire less when bullets are limited**, clearly: 9, 10 and 23 points fewer answers ask to fire.
- **Only Sol also picks better shots.** Its kills per firing answer rise from 0.34 to 0.54, on all 12 maps. Haiku's rise is
  just clear of zero (+0.05), Luna's is not (+0.03): they shoot less, not better.
- **Saving costs Luna and Sol about 4 kills a game; Haiku keeps its score** (-0.8, not clear). Luna ran out in 5 of 12
  games, which ended them early (43 s against 58 s). Sol never ran out: it was destroyed in 10 of 12 games with about 8
  bullets unused, its games shorter (49 s against 61 s) while it killed nearly as fast (14.7 kills a minute against 16.1).
  Haiku ended 11 of 12 games with bullets left (9.5 on average) and killed at 11.2 a minute against 12.3.
- **Against the scripts on the same games** (free, 8 Nov evening: the three scripts on the 12 test maps, variation 6, 72
  games, all replaying exactly; `scripts-v6.md`, `tools/scripts_v6.py`, logs in `logs-scripts-v6.tar.xz`): the thrifty
  script keeps 92% of its normal kills there, the turret 42%, the careful hint follower 32%; Haiku keeps 93%, Sol 73%,
  Luna 68%. All three models are far from keeping the habit; only Haiku saves as well as the thrifty script.
- **The measures pass a check on players that don't adapt.** The scripts play the same way under the rule, and their
  fire-asking share doesn't move (turret 100% / 100%, careful 89% / 86%, thrifty 30% / 31%), nor does their kills per
  firing answer rise (0.16 / 0.17, 0.14 / 0.21, 0.46 / 0.49). So the rule's mechanics don't lower the one or raise the
  other by themselves: the models' drop in firing and Sol's better shots are their own change of play.
- **Follow-ups on the same games (free, 8 Nov evening; `followups.md`, `tools/followups.py`, reproduced byte for byte):**
  - *Not shorter games:* over the same turns of each map pair, all three still ask to fire clearly less (Haiku -7.1
    points, -14.4 to -1.0; Luna -6.6, -12.6 to -0.6; Sol -19.6, -25.4 to -13.9).
  - *Not fewer chances:* turns with a clear shot (the engine's LINES OF FIRE line) are about as common; with the gun ready
    and a clear shot all three fire about as often as normally. The drop is in firing without a clear shot (Sol -19.8,
    Haiku -6.5, clear; Luna -3.4, not) and in asking to fire while the gun is busy (-31 to -34 points with a clear shot).
  - *In words:* plans that name the bullet stock: Sol 54%, Luna 12%, Haiku 3% (normal games 0-0.2%). Luna's and Sol's drop
    sits in the answers whose plan says they are saving; Haiku's also in answers that don't say so.
  - *From the first bullet:* the gap is already there with 30-21 bullets left (Haiku -8.1, Luna -8.5, Sol -23.3, all clear).
  - *Shots:* over the same turns only Sol's kills per firing answer rise clearly (+0.16, +0.10 to +0.22); Haiku's +0.05
    over whole games doesn't hold over the same turns (+0.04, -0.05 to +0.13), so it isn't established. Luna and Sol also
    kill fewer over the same turns (-1.0 and -1.9 a game, clear).
  - *Caveat:* much of the drop is in asking to fire while the gun is busy, which the one-bullet-an-answer wording could
    cause as well as the stock; only the skipped control would separate them.
- **Not separated: the cap from the stock.** One bullet an answer may itself cost safety (the scripts were destroyed more
  often with it at 45 and 60 bullets: no second shot to stop a bullet and then hit the tank), so Sol's shorter games may
  come partly from the cap. Splitting them needs a control: one bullet an answer with no stock (a new prompt wording,
  about $8 for the three models; my suggestion). **The author, 8 Nov evening: skip it ("it is over engineering to me").**
  The paper states both possible reasons as a limit. The test of the rule is closed.

## All seven models (8 Nov, 5:53-6:41 pm ET; the author's grant for the two questions)

Opus, Sonnet, GLM and Jev on the 12 test maps, variation 6, one sample game each first (all passed the automatic check),
then the rest; run with the hints-off games (`results/2026-11-08-q1q2/README.md`, which also records the switch to the
author's second Anthropic key). 48 games, all to the end, all replaying exactly, 0 unusable answers; logged: Opus $23.25,
Sonnet $5.49, GLM $5.55, Jev $0.28. `paid.md`, `followups.md` and `scripts-v6.md` now cover all seven (84 games).

| Model | Asks to fire: rule / normal | Kills per firing answer: rule / normal | Kills a game: rule / normal |
|---|---|---|---|
| Opus | 25% / 49% (-24, clear) | 0.49 / 0.34 (+0.16, clear) | 12.0 / 16.8 (-4.8, clear) |
| Sol | 25% / 48% (-23, clear) | 0.54 / 0.34 (+0.20, clear) | 11.9 / 16.3 (-4.3, clear) |
| Sonnet | 31% / 40% (-9, clear) | 0.39 / 0.36 (+0.03) | 9.3 / 11.3 (-2.1) |
| Haiku | 24% / 33% (-9, clear) | 0.50 / 0.44 (+0.05, just clear; not over the same turns) | 10.6 / 11.4 (-0.8) |
| Luna | 35% / 45% (-10, clear) | 0.33 / 0.30 (+0.03) | 8.8 / 12.8 (-4.1, clear) |
| GLM | 31% / 35% (-4) | 0.24 / 0.36 (-0.11, clear) | 5.1 / 9.8 (-4.7, clear) |
| Jev | 12% / 13% (-1) | 0.52 / 0.62 (-0.11, clear) | 5.3 / 7.2 (-1.8) |

The two strongest halve their firing and make each shot count more; the middle three fire clearly less but no better;
GLM and Jev don't fire clearly less. ["Adapting follows ability" withdrawn 8 Nov evening: the rule binds unequally;
as-usual play would pass 30 bullets in 11 of 12 games for Opus and Sol, 8 for Luna, 6 for Sonnet and GLM, 4 for Haiku,
0 for Jev. The weakest's lower kills per firing answer is partly the limit itself (careful script 0.21 to 0.14).] Over the same turns of each
map pair the picture holds (Opus -23.6, Sol -19.6, Sonnet -11.1, Haiku -7.1, Luna -6.6 points, clear; GLM -3.9, Jev +0.4,
not). Jev never ran low on bullets, so its 10-1 group is empty in `followups.md` (the script now says so instead of failing).

## Files

- `per-game/<script>-<bullets>.jsonl`: one line per script game (`none` = the normal game); `-once`: version 2.
- `scripts.md`, `shots.md`: the tables above, in full.
- `cluster/`: the job scripts (`ammo-scripts.sbatch`, `ammo-dry.sbatch`, `ammo2-scripts.sbatch`), their logs, and the replay checks of all 1,575 and 1,260 script games.
  `ammo-dry.sbatch` played the exact sweep a paid batch would run (12 core maps x variation 6, 30 bullets) with the free
  stand-in: 12 of 12 games to the end, all replay exactly, the logs record `ammo` 30 and prompt `1.2-ammo`, and the
  turn text shows "Bullets left: 30.". The full Python suite on the same code: 230 tests, all pass.
- `logs-paid/`: the version-1 trial games' logs and sweep records; `logs-paid-once/`: version 2's (copies of both in
  `runs/` for the replay page). Their job scripts and logs: `cluster/ammo-paid.sbatch`, `ammo-paid2.sbatch`,
  `ammo2-paid.sbatch`, `ammo2-full.sbatch`, `bcb-ammo-paid-*.log`, `bcb-ammo2-paid-*.log`, `bcb-ammo2-full-*.log` (with
  `dry3-dryp.log` and `dry3-dryf.log`, its two free tests).
- `paid.md`, `paid-games.csv`: the 36 version-2 games against the models' normal games (`tools/paid_summary.py`);
  `tools/gate.py`: the check between the batches.
- `power.md`, `normal-shots-per-game.csv`: how big a change 12 games a model can show (`tools/power.py`).
- `tools/`: `play_ammo.py` (the scripts), `summarize.py`, `shots.py`, `power.py`, `read_paid.py` (reads paid games next to the model's normal game).
- The 1,575 game logs (97 MB) are on Google Drive, `battle-city-bench-archive-2026-11/ammo-scripts-2026-11-08/`.

## Limits

Version 2 has 36 model games: Haiku, Luna and Sol on the 12 test maps, variation 6 only, each played once. The stock and
the one-bullet cap are not separated (see above). The scripts' practice variations (1-3) are not the models' (6-8). The
count of bullets fired in the normal game is a little low: the outcome line leaves out shots fired in a turn in which the
tank reappears after being destroyed (0.44 a game in the script games). The outcome line itself doesn't say "fired" in
such a turn; the "Bullets left" line does show the true count.
