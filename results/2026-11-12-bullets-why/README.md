# Why most models play the 30-bullet game no better than a one-rule script (12 Nov 2026, 7:04 pm ET)

Free: no model was called. Part 1 re-analyses the saved games; Part 2 is 210 new games played by scripts on the Duke
cluster. Asked by the author on 12 Nov ("we can claim that models are not good adapting to new rules from their old
assumptions, and we can analyze why, right?"). Plan, measures and four guesses fixed and pushed first
(`research_notes/bullets_why_plan_2026-11-12.md`, commit 7585c8b). Outputs: `outputs/bullets_why.txt`,
`outputs/scripts_vs_models.txt`.

## The claim, checked on the same 35 games

Kills a game, the 35 maps, variation 6. The thrifty script follows the hints and fires only at a target they point to.

| Player | Classic | 30 bullets | Keeps | Against the thrifty script under the rule (95%) |
|---|---|---|---|---|
| Thrifty script | 10.63 | 9.23 | 87% | |
| Sol | 15.57 | 11.57 | 74% | above it by 2.34 (1.00 to 3.69) |
| Opus | 15.71 | 10.66 | 68% | above by 1.43, not clear (-0.29 to 3.11) |
| Haiku | 10.34 | 9.26 | 90% | level (0.03) |
| Luna | 11.74 | 8.00 | 68% | below it by 1.23 (0.03 to 2.43) |
| Sonnet | 10.34 | 7.20 | 70% | below by 2.03 (0.63 to 3.34) |
| GLM | 8.31 | 5.49 | 66% | below by 3.74 (2.11 to 5.43) |

**Only Sol clearly beats a script that knows one thing about the rule. Opus and Haiku are level with it. Sonnet, Luna
and GLM are below it.** The careful hint follower and the turret, which fire freely, fall to 3.8 and 3.5.

## Why: three different stories

**1. Sonnet, Luna and GLM keep shooting as before.**
- A third to a half of their 30 bullets go to shots the hints did not point to (Sonnet 32%, Luna 34%, GLM 52%), and
  those almost never kill (under one in ten). Sonnet still puts 29% of its bullets into brick walls, more than in the
  classic game (24%).
- Their kills for each bullet do not improve: 0.31, 0.32 and 0.28 under the rule, against 0.32, 0.28 and 0.30 in the
  classic game.
- They spend their first ten bullets at half the kill rate of their last ten (about 0.2 a bullet against 0.4). They
  aim only once few bullets are left: the share of bullets the hints pointed to rises from 49% to 94% (Sonnet), 52%
  to 82% (Luna), 41% to 57% (GLM) between the first ten and the last ten.

**2. Opus and Sol change their shooting a great deal, and pay for it elsewhere.**
- Bullets the hints pointed to rise from 57% to 83% (Opus) and from 42% to 72% (Sol). Kills for each bullet rise from
  0.32 to 0.44 and from 0.34 to 0.48.
- The shots they still take without a hint (17% and 29% of their bullets) kill about one time in three, as often as
  anyone's aimed shot. This is the same thinking-ahead shot as in the classic game, kept only where it is sure.
- But they almost stop winning (18 wins of 35 to 2; 17 to 3), Sol's tank is destroyed in 27 of 35 games against 16,
  and both end with about 6 bullets unused.

**3. Haiku was already a careful shooter.** In the classic game 84% of its bullets were ones the hints pointed to, so
the rule changes little for it, and it keeps 90% of its kills.

**So the author's guess is right for three of the six models** (they carry the old way of shooting into the new game),
and wrong as a general statement: every model does get more careful as its bullets run down, and Opus, Sol and Haiku
aim nearly every bullet.

## My four guesses, written in advance: all four wrong

| Guess | Outcome |
|---|---|
| G1. At least four of six still fire a fifth or more of their bullets, in place, at brick or at nothing | Only Sonnet (30%). Wrong |
| G2. At least four are no more careful late than early | Only Haiku, which is careful throughout. Wrong: five of six aim more as the bullets run down |
| G3. At least four pass up shown shots more often under the rule | Only Opus (77% to 68%) and Sol (54% to 49%). Wrong: there is no general over-saving |
| G4. The thrifty script scores at least as much as four of six | Three (Sonnet, Luna, GLM); Haiku is level, 0.03 above. Wrong by the letter |

## What went wrong on the way

The plan took a driving answer's bullet to leave at the start, in the drive direction. The first run's own check
showed that wrong for a third to a half of the bullets that killed. A driving answer fires after the drive, facing
"then face" if it gave one (this matches 100% of the traced killing bullets). The sorting was corrected: bullets
fired in place are sorted by LINES OF FIRE (a named enemy, brick, nothing), bullets fired after a drive by whether the
drive went to a spot WHERE TO SHOOT FROM listed. `outputs/bullets_why_first_run.txt` keeps the first run; its shares
for brick and "nothing" are wrong and should not be used. G1 to G3 are read on the corrected run.

## How far to trust it

- "Shots the hints did not point to that almost never kill" (story 1) is a grouping I made after seeing the result.
- Bullets are counted from the outcome text, which misses 3 to 17 of a model's 700 to 860 bullets.
- The first-ten against last-ten comparison is not like for like: early in a game few enemies are on the field, and
  only longer games reach a 21st bullet. The contrast that holds up is between models under the same rule: Opus, Sol
  and Haiku kill about 0.45 a bullet with their first ten, the other three about 0.2.
- One rule, 35 maps, one game a map. Under the other new rule (standing still costs a life) every model copes.
- The rule is stated in the turn text every turn, with the count of bullets left.
- No ceiling: no program was built to find the best play under the rule.

## Files

`tools/bullets_why.py`, `tools/scripts_vs_models.py`, `tools/scripts35.sbatch`; `outputs/bullets_why.txt`,
`outputs/bullets_why_first_run.txt`, `outputs/scripts_vs_models.txt`, `outputs/scripts35_*.jsonl` (the 210 script
games), `outputs/scripts35_run.log`.

---

# Part 2. Why Opus and Sol stop winning under the rule (12 Nov 2026, 7:17 pm ET)

Free: a re-analysis of the same saved games and scripted games; 5 seconds on the laptop. The author's yes to this step.
Plan, measures and four guesses fixed and pushed first (`research_notes/bullets_wins_plan_2026-11-12.md`, commit
48a44ee). Output: `outputs/wins_why.txt`; tool: `tools/wins_why.py`.

## The answer: three things

**1. A win needs two kills from every three bullets, and almost nobody shoots that well.** 20 enemies from 30 bullets
is 0.67 kills a bullet. Opus averages 0.44 and Sol 0.48. They reach 0.67 in 4 and 3 of their 35 games, and their
5 wins are among those 7 games. The thrifty script reaches it in 3 games and wins 1. Firing all 30 bullets at their
own rate they would average 13.5 and 14.6 kills. **So fewer wins is mostly the rule, not a failure of play: under
this rule kills are the measure, not wins.**

**2. They leave about 6 of their 30 bullets unused, worth about 3 kills a game.** The tank is destroyed first: Opus's
18 games that end that way leave 9.6 bullets, Sol's 27 leave 7.7.

| | Classic kills | Under the rule | Bullets unused | Kills not collected (unused x its own rate) | All 30 fired at its own rate |
|---|---|---|---|---|---|
| Opus | 15.71 | 10.66 | 6.4 | 2.79 | 13.45 |
| Sol | 15.57 | 11.57 | 6.4 | 3.07 | 14.64 |
| Haiku | 10.34 | 9.26 | 8.8 | 3.74 | 13.00 |
| Sonnet | 10.34 | 7.20 | 7.5 | 2.39 | 9.59 |
| Luna | 11.74 | 8.00 | 5.3 | 1.67 | 9.67 |
| GLM | 8.31 | 5.49 | 9.9 | 2.70 | 8.18 |

For Sol about three quarters of what the rule costs (3.1 of 4.0 kills) is bullets it never fired.

**Corrected by Part 3 below:** the count in point 3 is right, but the replay shows that taking those shots would not have saved the tank. Read point 3 as a description, not a cause.

**3. They hold their fire, and lose the tank to the enemy they did not shoot.** "Held fire on its killer": at the
start of the fatal answer or the one before, the gun was ready, LINES OF FIRE named the enemy that then destroyed the
tank as the first hit in some direction, and the answer did not fire in place that way.

| | Lost lives where it held fire on its killer: classic | Under the rule | Change (95%) | Such lost lives a game | Lives lost a minute: classic to rule (95%) |
|---|---|---|---|---|---|
| Opus | 6% of 68 | 19% of 74 | +13.0 points (+1.1 to +23.9) | 0.11 to 0.40 | 1.82 to 2.23: +0.41 (-0.14 to +0.97) |
| Sol | 7% of 73 | 32% of 97 | +25.1 (+13.4 to +36.5) | 0.14 to 0.89 | 2.15 to 3.02: +0.87 (+0.15 to +1.58) |
| GLM | 12% of 88 | 29% of 83 | +16.4 (+3.9 to +29.7) | 0.31 to 0.69 | 3.35 to 3.52: +0.16 (-0.63 to +0.98) |
| Haiku | 18% | 24% | +6.2 (-3.6 to +16.1) | 0.46 to 0.60 | 2.73 to 2.72 |
| Luna | 16% | 19% | +2.9 (-7.9 to +14.8) | 0.43 to 0.37 | 2.75 to 2.69 |
| Sonnet | 21% | 23% | +1.8 (-9.5 to +13.6) | 0.54 to 0.54 | 3.16 to 3.11 |

Sol loses 0.68 more lives a game under the rule (2.09 to 2.77); lives lost after holding fire on its killer rise by
0.75 a game. Its fatal answer asked to fire in 78% of lost lives in the classic game and in 46% under the rule.

**What is not the reason: a longer game.** Games are not longer under the rule. Opus's are 7 seconds shorter (64.0 to
56.9; -13.2 to -1.5), Sol's about the same (58.2 to 55.0; -10.7 to +4.6).

## My four guesses: two right, two wrong

| Guess | Outcome |
|---|---|
| H1. At most 5 of the 70 Opus and Sol games reach 0.67 kills a bullet | 7. Wrong by the letter; 5 of the 7 are their wins |
| H2. Games last longer under the rule for both | Wrong: shorter for Opus, unchanged for Sol |
| H3. Lives lost a minute higher for Sol, not clear for Opus | Right |
| H4. Held fire on its killer at least 5 points more often under the rule, both | Right: +13.0 and +25.1 |

## How far to trust it

- **"Held fire on its killer" is a count, not proof that firing would have saved the tank.** The model may have
  stepped out of the line instead; one bullet does not stop an armor tank. A replay of those moments with the shot
  taken is the test, and is not done here.
- "Could have shot its killer" rises for every model (for example Opus 24% to 43% of lost lives), partly because a
  model that fires less has its gun ready more often.
- Small counts: 14 such lost lives for Opus under the rule and 31 for Sol.
- "Kills not collected" assumes the unused bullets would have killed at the model's average rate.
- One rule, 35 maps, one game a map.

---

# Part 3. The shots they were shown and did not take, replayed with the shot taken (12 Nov 2026, 7:31 pm ET)

Free: saved games replayed exactly on the Duke cluster (3 minutes, 16 cores); no model. Plan, measures and three
guesses fixed and pushed first (`research_notes/held_shots_plan_2026-11-12.md`, commit e39fb62). Outputs:
`outputs/held_report.txt`, `outputs/held_ordinary.txt`, `outputs/held_whatif_*.jsonl` (1,812 moments);
tools: `tools/held_whatif.py`, `tools/held_report.py`, `tools/held.sbatch`.

**The moment:** the gun is ready, the hints name an enemy as the first hit in some direction, and the answer does not
fire in place that way. Each is replayed three ways over one second: as played; the logged answer, then stay; turn to
the target and fire, then stay.

## The answer

**1. Holding fire is not what loses the tank.** Taking the shot does not save lives. Over all such moments under the
rule the tank is lost as often with the shot as without for Sol (21% and 21%; +0.0 points, -4.5 to +4.3) and more
often for Opus (26% against 18%; +8.4, +0.6 to +15.8). So Part 2's count (more lost lives follow a held shot) is a
description, not a cause.

**Narrowed by Part 4 below:** passing up an armor tank is right for that one second. Over a whole game a player that never spends a bullet on them does worse.

**2. About half of what they pass up are armor tanks, and passing those up is right.** One bullet almost never
destroys an armor tank (0% and 2% for Opus and Sol under the rule), and standing to shoot it loses the tank more
often (33% against 20% for Opus). The rules text says so, and the top two follow it: under the rule 82 of Opus's 154
passed-up shots and 193 of Sol's 326 are at armor tanks.

**3. The other half are good shots, and under the rule the top two pass up twice as many of them as before.**
Ordinary (not armor) tanks:

| | Such moments a game: classic / rule | Target destroyed within 1 s: shot taken / as played (rule) | Tank lost: shot taken / as played (rule) | Kills forgone a game: classic / rule |
|---|---|---|---|---|
| Opus | 0.9 / 2.1 | 60% / 19% | 18% / 6% | 0.29 / 0.83 |
| Sol | 1.9 / 3.8 | 58% / 33% | 15% / 14% | 0.23 / 0.94 |
| Sonnet | 2.0 / 1.7 | 77% / 28% | 41% / 26% | 0.83 / 0.86 |
| Haiku | 2.3 / 2.3 | 75% / 34% | 28% / 15% | 0.74 / 0.91 |
| Luna | 2.5 / 2.5 | 56% / 24% | 17% / 13% | 0.83 / 0.83 |
| GLM | 2.7 / 3.2 | 57% / 32% | 16% / 23% | 0.97 / 0.80 |

- A bullet spent on one of these destroys its target about 6 times in 10, more than the top two's average of 0.44
  and 0.48 kills a bullet, and they end with about 6 bullets unused. **So under the rule Opus and Sol save too much:
  it costs each about 0.8 to 0.9 kills a game, against 0.2 to 0.3 in the classic game.** That is a small part of the
  4 to 5 kills a game the rule costs them.
- **The four weaker models pass up just as many good shots in the classic game as under the rule** (0.7 to 1.0 kills
  a game either way). They do not start saving; they were already leaving these kills.

## Why Opus and Sol stop winning, all three parts together

1. A win needs two kills from every three bullets; they make about one from every two. This is most of it.
2. Their tank is destroyed with about 6 bullets unused, worth about 3 kills a game at their own rate.
3. They save too much: about 0.8 to 0.9 kills a game go on good shots not taken (0.6 more than in the classic game).
4. Not the reason: a longer game, or losing the tank for holding fire.
5. **Still open:** why Sol loses lives faster under the rule (2.15 to 3.02 a minute). The replay rules out held
   shots. A guess of mine, untested: in the classic game constant fire also covers the tank (bullets meet incoming
   bullets and enemies die on the way in), and under the rule that cover is gone.

## My three guesses: one right, two wrong

| Guess | Outcome |
|---|---|
| K1. Under the rule the shot destroys the target at least 20 points more often, both | Opus +26.0 (+15.4 to +37.0); Sol +17.5 (+10.1 to +26.3). Wrong by the letter for Sol |
| K2. The shot loses the tank less often for Sol | Wrong: +0.0 (-4.5 to +4.3); for Opus the shot loses it more often |
| K3. The passed-up shots are their weaker ones (under 0.44 and 0.48) | Right over all moments (0.28 and 0.25), because half are armor tanks; for ordinary tanks it is the opposite (0.60 and 0.58) |

## What went wrong on the way

The first run (`outputs/held_first_run/`) re-used a rule that credits a kill to the player by a bullet seen vanishing
next to the tank. It misses bullets that land within one frame (point blank) and many that hit off-centre: it gave
"target destroyed" in 10% of Opus's replayed shots where the target in fact left the field in 28%. The rerun adds
"the target is no longer on the field", the same rule for every replay. Checked against the logs: where the target
left the field in an as-played replay, the log itself reports a kill in those two answers in 375 of 388 cases. The
guesses are read on the rerun; both outputs are kept.

## How far to trust it

- One second, and "then stay" is a stand-in: a model that fires may step away next, so the tank-lost figures for the
  shot are on the high side. "As played" uses the model's own next answer.
- "Kills forgone" counts the second after the moment; some of those targets are destroyed later anyway.
- Each replay is one draw of the game's random stream; only totals mean anything.
- The split into ordinary and armor tanks was planned as a split, with no guess attached.
- One rule, 35 maps, one game a map. 72 and 133 ordinary-tank moments for Opus and Sol under the rule.

---

# Part 4. A scripted player that knows the rule, and the rule's arithmetic (12 Nov 2026, 8:04 pm ET)

Free: 420 games played by scripts on the Duke cluster (under a minute); no model. The author's yes to my proposal: build
what the replay of Part 3 suggested (take shown shots at ordinary tanks; never spend a bullet on an armor tank) into a
scripted player, as a yardstick for good play under the rule. Plan and code pushed first
(`research_notes/aware_script_plan_2026-11-12.md`, commit 642420f); practice games, then my expectation in a commit
(7907d45), then the models' 35 games once. Outputs: `outputs/aware_practice.txt`, `outputs/aware_test.txt`,
`outputs/ceiling.txt`.

## The answer: the rule made the script worse, not better

The 35 maps, variation 6, 30 bullets:

| Player | Kills a game | Bullets unused | Kills a bullet fired | Against the thrifty script (95%) |
|---|---|---|---|---|
| Thrifty script (shoots any tank the hints show) | 9.23 | 7.9 | 0.42 | |
| Aware: never a bullet at an armor tank that needs more than one hit | 7.86 | 15.2 | 0.53 | -1.37 (-2.37 to -0.60); worse on 14 maps, better on 1 |
| Aware-last: shoots such tanks only when nothing else is on the field | 8.46 | 11.4 | 0.46 | -0.77 (-1.80 to +0.00) |

- Each bullet counts for more, but half the bullets go unused and the tank is destroyed more often (21 games against
  15; the eagle lost in 11 against 8). Armor tanks that are not shot stay on the field.
- The practice games (variations 1 to 3, 105 a script) said the same: 8.43, 7.73 and 8.16. My expectation, written
  before the test games, was right (below the thrifty script; neither above Opus or Sol).
- Both new scripts are below Sol (by 3.71 and 3.11), Opus and Haiku.
- **So the section has no scripted yardstick above the thrifty script.** The one-second view of Part 3 does not carry
  over to a whole game: what is right for one shot is not a way to play.

## What does give a yardstick: counting (found after these games were seen; not planned)

An armor tank takes 4 hits and every other enemy 1; each bullet that hits removes one (checked in the engine code).
So clearing a map with a armor tanks needs at least 20 + 3a bullets.

- **22 of the 35 maps have four or more armor tanks. On those a win is out of reach with 30 bullets even if every
  bullet hits** (short of a grenade pick-up, which destroys every enemy on the field). Clearing a map needs 34.5
  bullets on average.
- All 7 wins by models, and the thrifty script's one, are on maps with no armor tanks or two (maps 1, 7, 10, 16).
- **The most 30 bullets can destroy if every one hits is 18.3 enemies a game on average** (15 to 20 by map). No player
  passes it on any map.

| Player | Kills a game | Share of that ceiling |
|---|---|---|
| Sol | 11.57 | 63% |
| Opus | 10.66 | 58% |
| Haiku | 9.26 | 51% |
| Thrifty script | 9.23 | 50% |
| Luna | 8.00 | 44% |
| Sonnet | 7.20 | 39% |
| GLM | 5.49 | 30% |

By armor tanks on the map, kills a game: with 1 to 3 (11 maps, ceiling 20.0) Opus 15.3, Sol 13.4, thrifty 12.4, Haiku
11.0; with 4 or more (22 maps, ceiling 17.3) Sol 9.9, Haiku 8.0, Opus 7.8, thrifty 7.1.

This sharpens point 1 of Part 2: "a win needs 0.67 kills a bullet" is the easiest case (no armor tanks); on most
maps a win is impossible by counting.

## How far to trust it

- The ceiling assumes every bullet hits and none is spent on brick: no player could reach it. It is a bound, not a
  target. A program that searches for the best play under the rule would give a reachable figure; none was built.
- Two scripts, written one way each by me. A better rule for when to shoot an armor tank may exist.
- The arithmetic was worked out after the games were seen; it uses only the engine's rules and the maps.
- One rule, 35 maps, one game a map.
