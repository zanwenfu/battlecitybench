# Fair references and missing numbers for the team part (14 Nov 2026)

> **Correction, 7 Dec 2026:** The summary "no sign of coordination, and in this game coordination of the simplest kind would not pay" is superseded: 35-game team tests are too small to see a coordination gain of about 12 points, team outcomes cannot tell whether Haiku coordinates, "little room for coordination" was withdrawn, and "above chance" on same target does not show coordination, since scripts that never plan together are also above a chance level that counts each tank's habits; the measured numbers here stand; see paper/draft.md VI.45, VI.48, VI.53 and VI.60.

Free: no model was called. The author's yes (14 Nov, about 6:25 pm ET) to the free fixes the third workshop reading
asked for (`research_notes/blind_review_2026-11-14c_workshop.md`). The plan and four guesses were pushed before the
data (`research_notes/team_fixes_plan_2026-11-14.md`, commit f4da711). Two new script teams (35 games each) and their
friendly-fire replays ran on the Duke cluster (10 minutes); the measures ran on the laptop (seconds).

## In one paragraph

Four results:
- **Friendly fire.** A script team that holds fire when the text names its teammate in the line freezes its teammate
  1.1 times a game, like the Haiku team (1.3). Friendly fire here is a matter of heeding the warning, for a script as
  for a model.
- **Dividing targets is worth nothing here.** A script team that splits the enemies by half of the map scores no more
  than one that does not (-0.7 kills a game, -2.1 to +0.6).
- **The models do not split targets.** They pick the same enemy a little more often than chance: Haiku +6.5 points,
  Jev +15.5. The scripts are at chance.
- **The team gain is what a team of scripts gets.** Two Haiku kill 5.8 more than one Haiku, but 2.3 fewer per tank;
  script teams gain 4.6 to 5.3. The game's own AI as a pair gains 3.7, held down because the AI alone already kills 15
  of the 20 enemies.

So the team results read: no sign of coordination, and in this game coordination of the simplest kind would not pay.

## The two new script teams (`tools/team_pairs.py`)

- **Heeding:** the careful hint follower, but it never fires when LINES OF FIRE names YOUR TEAMMATE first in a way its
  bullet could leave: the way it faces, turns to, drives, or faces after the drive.
- **Splitting:** the heeding script, but each teammate goes only for enemies on its own half of the map. Shots and
  firing spots for enemies on the other half are hidden from its text reader; dodges and RIGHT NOW are not.

Both played the team games' 35 maps (variation 6). The heeding team won 18 games, the splitting team 15.

## Friendly fire (`ff_trace.py` of results/2026-11-14-group-additions; `outputs/ff_trace_*.jsonl`)

| Team | Freezes of the teammate a game | Warned | Behind brick | Not named |
|---|---|---|---|---|
| Two careful scripts (ignore the warning) | 6.03 | 171 | 3 | 31 |
| **Two heeding scripts** | **1.14** | 0 | 2 | 33 |
| Two splitting scripts | 0.71 | 0 | 4 | 20 |
| Haiku x2 | 1.29 | 8 | 3 | 33 |
| Jev x2 | 0.40 | 3 | 0 | 11 |

All games replay exactly. The heeding rule removes every warned freeze. What is left is the same kind of hit the models
make: a teammate that drives into the line after the shot.

## Targets, double shots, positions (`tools/team_more.py`, `outputs/team_more.txt`)

On turns where both teammates go for an enemy:
- "same" is the share where it is the same one;
- "chance" is the share if each picked at random among the enemies its own text offered (often there is only one);
- "double shots" counts turns where both fire in place at the same enemy;
- positions come from P1's text when both tanks are on the field.

| Team | Same | Chance | Above chance (95%) | Turns | Double shots a game | Cells apart | Within 4 cells | Same half |
|---|---|---|---|---|---|---|---|---|
| Haiku x2 | 63.0% | 56.5% | +6.5 (+2.8 to +10.3) | 300 | 0.20 | 13.5 | 5% | 30% |
| Jev x2 | 66.7% | 51.2% | +15.5 (+6.4 to +25.6) | 63 | 0.00 | 11.9 | 6% | 25% |
| Careful scripts | 53.9% | 52.4% | +1.5 (-1.7 to +5.2) | 670 | 1.03 | 11.7 | 6% | 30% |
| Heeding scripts | 55.2% | 52.7% | +2.5 (-1.7 to +7.1) | 678 | 1.11 | 11.7 | 8% | 28% |
| Splitting scripts | 23.4% | 31.1% | -7.8 (-12.2 to -2.4) | 278 | 0.06 | 12.7 | 3% | 20% |

- **The models converge on the same enemy more than chance; they do not split.** The scripts sit at chance, and the
  splitting rule pushes its team below chance, as it should.
- **The models rarely fire at the same enemy in the same turn** (0.2 and 0 a game; scripts about 1). Few of their
  shared-target turns are both firing at once.
- **They keep apart:** within 4 cells on 5-6% of turns, on the same half on 25-30%, like the scripts.

## The team gain (`tools/team_gain.py`, `outputs/team_gain.txt`)

Maps 1-35, variation 6. Alone: the same player alone on the same games.

| Team | Team kills | Won | Per tank | Alone | Team minus alone (95%) | Per tank minus alone (95%) |
|---|---|---|---|---|---|---|
| Haiku x2 | 16.17 | 54% | 8.09 | 10.34 | +5.83 (+3.77 to +7.94) | -2.26 (-3.97 to -0.51) |
| Jev x2 | 8.80 | 9% | 4.40 | 5.40 | +3.40 (+2.03 to +4.80) | -1.00 (-2.27 to +0.20) |
| Game AI x2 | 18.86 | 80% | 9.43 | 15.11 | +3.74 (+2.06 to +5.63) | -5.69 (-7.24 to -3.94) |
| Careful scripts | 16.71 | 49% | 8.36 | 11.49 | +5.23 (+3.31 to +7.20) | -3.13 (-4.96 to -1.23) |
| Heeding scripts | 16.80 | 51% | 8.40 | 11.49 | +5.31 (+3.23 to +7.49) | -3.09 (-4.96 to -1.13) |
| Splitting scripts | 16.11 | 43% | 8.06 | 11.49 | +4.63 (+2.83 to +6.51) | -3.43 (-5.16 to -1.64) |

- **Haiku's team gain is a script team's gain:** +5.8 against +4.6 to +5.3.
- **Against the game AI pair:** the Haiku team's gain minus the AI pair's is +2.09 (-0.51 to +4.54), not clear. The AI's
  gain is capped: alone it already kills 15.1 of the 20 enemies, and as a pair it wins 80% of games.
- **Splitting minus heeding:** -0.69 kills a game (-2.06 to +0.63).

## One against two, the numbers behind "about twice as fast" (`results/2026-11-12-group-games`, unchanged)

Sol loses lives 2.2 times as fast facing two opponents as facing one (0.9 to 9.8) against Haiku and Luna, and 2.0 times
(0.9 to 4.8) against GLM and Jev. Scripted pairs: 0.4 to 1.3 times across strength levels. The intervals are wide; both
include 1.

## The guesses

| Guess | Outcome |
|---|---|
| T1. The heeding script team freezes its teammate at most 2.0 times a game | **Holds** (1.14) |
| T2. The splitting team picks the same target under 25% of the time, and scores within 1.5 kills of the heeding team | **Holds** (23.4%; -0.69) |
| T3. Both model teams pick the same target at least 10 points above chance | **Wrong for Haiku** (+6.5); holds for Jev (+15.5) |
| T4. Haiku's team gain is not clearly different from the game AI pair's | **Holds** (+2.09, -0.51 to +4.54), but the AI's gain is capped by the 20-enemy limit |

## What this changes in the summary

- Friendly fire: compare with the heeding script team (1.1 a game), not the careful one; the models and a heeding
  script are alike.
- Targets: "no splitting; the models converge on the same enemy a little more than chance; a fixed division of targets
  does not pay in this game".
- Team gain: "+5.8 kills for a second Haiku (-2.3 per tank), like a script team (+4.6 to +5.3)".
- One against two: the factor of about 2 with its wide intervals.

## Files

`tools/`: `team_pairs.py`, `team_more.py`, `team_gain.py`. `outputs/`: `team_pairs_heed.jsonl`,
`team_pairs_split.jsonl`, `ff_trace_heed.jsonl`, `ff_trace_split.jsonl`, `team_more.txt`, `team_gain.txt`,
`team_runs_new.tar.xz` (both new teams' 70 game logs with turn texts; sha256
b41ce63cffec2fbf8c26b109fc9ec954235f958e08377b14ae9dd83e7da23007), `cluster_logs/`. The careful script team's logs are in
results/2026-11-14-group-additions/outputs/team_script_runs.tar.xz.
