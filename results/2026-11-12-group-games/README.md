# The group games: both statements I made in advance were wrong, and the reason an extra opponent matters is not the one I gave (12 Nov 2026, about 6:30 pm ET)

Free: no model was called. Part 1 is 2,592 new games played by scripts on the Duke cluster (two minutes, 16 cores).
Part 2 is a re-analysis of the 54 saved model games of one against two. The plan and every measure were fixed and
pushed first (`research_notes/group_games_plan_2026-11-12.md`, commit 4a570b8). Full numbers:
`outputs/group_report.txt`.

## Part 1. Scripts: an extra scripted opponent costs little

The lone script at full strength, against one and against two opponents that answer at random with probability e,
under the rules of the model games (72 games a cell).

| | Statement made in advance | Outcome |
|---|---|---|
| S1 | Wherever the lone script wins 60% to 99% against one, it wins at least 25 points fewer against two | **Does not hold.** In those 11 cells the drop is 3 to 31 points, and under 25 in 9 of them |
| S2 | At some level the lone script wins at least 90% against one and at most 60% against two | **Does not hold.** The ladder never reaches 90% against one (86% and 88% at e = 0.8) |

- Two equal scripts mostly stand off: dodger against dodger ends level in 54 of 72 games, hunter against hunter in
  all 72.
- Against two weakened opponents the lone script makes **more** kills for each life it loses than against one (in
  15 of 16 weakened cells), because there are more targets. It wins less often only because it then has to use up
  six lives with three.
- Facing two scripted opponents, the lone script loses lives 0.9 to 1.6 times as fast as in a real one-on-one game
  against one of them, not twice as fast. Measured inside the two-opponent games, the way the model games are
  measured below, it is 0.4 to 1.3 times.
- **Why scripted pairs are weak:** they get in each other's way. A scripted teammate's bullet stops a tank 19 times
  a game (dodgers) and 67 times a game (hunters), and the two never stand on opposite sides of the lone tank (0 of
  873 turns with both near).

## Part 2. The model games: two models are about twice as dangerous as one

| Measure | Sol against Haiku and Luna (30 games) | Sol against GLM and Jev (24) | Scripted pairs, e = 0 |
|---|---|---|---|
| Sol wins | 27% | 58% | 0% and 21% |
| M1. Lives Sol loses a minute, facing two / facing one left | 6.65 / 3.00 = **2.2 times** (0.9 to 9.8) | 4.97 / 2.49 = **2.0 times** (0.9 to 4.8) | no faster facing two than one (0.4 to 1.3 times across the ladder) |
| Sol's kills for each life lost, facing two / facing one left | 1.33 / 2.14 | 2.21 / 2.27 | |
| M2. Both opponents near Sol at once, above chance | +2 points | +5 points | +12 and +1 |
| M3. The other opponent near when Sol loses a life | 26% of 66 | 51% of 35 | 21% and 27% |
| M4. The two opponents on opposite sides of Sol, when both are near | 42% of 74 turns | 37% of 87 | **0%** and **0%** |
| M5. Hits on the teammate, a game | 0.23 | 0.50 | **18.7** and **67.0** |
| M6. Plans that name the teammate | Haiku 20%, Luna 9% | GLM 13% (Jev writes no plan) | |

**By the reading fixed in advance,** both model teams are above the scripted range on M1 and on M4, which I had
labelled "more than add up". That label rested on an assumption the data refute: I took scripted pairs to be two
players that simply add up. They do less than that; they hinder each other. So the honest statement is:

- **Two models together are about twice as dangerous to Sol as one of them** (it loses lives 2.0 to 2.2 times as
  fast). That is what two separate, effective opponents would give. It does not by itself show teamwork.
- **Model teammates stay out of each other's way, and scripted teammates do not.** Models hit their teammate less
  than once a game and are on opposite sides of Sol about two times in five; scripts hit each other 19 to 67 times a
  game and are never on opposite sides.
- **The plans say little about acting jointly.** The word rule matched 5% to 8% of plans, but most matches are about
  taking cover or a tank's own flanking move; of the ten examples drawn at random about four are about the teammate.

**The comparison under one set of rules, which the draft lacked.** Inside the same games, against one opponent left,
Sol makes about 2.1 to 2.3 kills for each life it loses, the same against either team. Against Haiku and Luna
together this falls to 1.33, and to win on lives it needs more than 2. Against GLM and Jev together it stays at 2.21.
So the two teams differ when both members are in play, not one on one.

## What this changes

- **Withdrawn:** "Sol does about as well as a script against two copies of itself, so the extra opponent is what
  takes its advantage away." Equal scripts stand off, and an extra scripted opponent costs little.
- **Withdrawn:** the 94% in duels as the one-on-one reference. It is another game. Under these rules Sol's
  one-on-one edge is about 2.2 kills for each life lost.
- **New:** a pair of models adds up to about two opponents; a pair of scripts does not, because its members obstruct
  each other. Haiku and Luna together cut Sol's kills for each life lost by more than a third; GLM and Jev do not.

## How far to trust it

- **Few events.** Sol faces one opponent for 140 s (Haiku and Luna) and 265 s (GLM and Jev) in all, about 7 and 11
  lost lives. The intervals on M1 are wide and both include 1.
- **The "one opponent left" periods are a selected part of the games:** late, and in games Sol is winning. On the
  scripts, where the truth is known from real one-on-one games, the same estimate overstates how fast lives are lost
  and kills made (by 1.3 to 2 times), and gives kills for each life lost within about a third of the truth.
- One lone player, two teams, the second chosen after the first was played. Teammates cannot talk to each other.
- A weaker script answers at random some of the time; a weaker model is weaker in other ways.
- The word rule for joint action over-counts. No plan was read by a person.

## Checks

- The copied scripts reproduce the earlier scripted run game by game: 72 of 72 on the laptop, 72 of 72 on the
  cluster, and the same 72 inside the full run.
- All 54 model games: the traced kills and lost lives equal each game's own summary.
- Before the plan was committed, a smoke test of 72 scripted games on one map was run to check the code; its numbers
  were two games a cell and were not used.

## Files

`tools/ladder_play.py`, `tools/model_games.py`, `tools/group_report.py`, `tools/ladder.sbatch`;
`outputs/ladder.jsonl` (2,592 games), `outputs/ladder_check.jsonl`, `outputs/model_games.jsonl` (54 games),
`outputs/group_report.txt`, `outputs/ladder_run.log`.
