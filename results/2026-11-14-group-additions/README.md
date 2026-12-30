# Cheap additions for the group-play part: price, shared targets, friendly fire, and nearest or first listed (14 Nov 2026)

Free: no model was called. The author's yes (14 Nov, about 6:05 pm ET) to the workshop reader's cheap additions
(`research_notes/blind_review_2026-11-14b_workshop.md`). The plan and five guesses were pushed before the data
(`research_notes/group_additions_plan_2026-11-14.md`, commit 708d8c6).
- One addition is not done: putting the script into the one-on-one and free-for-all games needs the models to play new
  games. That costs money and is the author's call.
- Price and the text checks ran on the laptop (seconds). A team of two scripts (35 games) and the friendly-fire replays
  (105 team games, frame by frame) ran on the Duke cluster (8 minutes).
- After the first run I changed only cosmetic things: two chart labels moved; per-dollar figures shown only for gains;
  number formatting in part D.

## In one paragraph

- **Price.** The top two buy 4.4 to 4.6 kills a game over the free hint-following script for $1.26 (Sol) and $2.08
  (Opus) a game. The other four, at $0.06 to $0.55, buy nothing over it.
- **Shared targets.** Teammates who cannot talk do not split their targets. Two Haiku pick the same enemy as often as
  two scripts that cannot coordinate (63% against 54%, a difference that is not clear).
- **Friendly fire.**
  - The models' low rate is mostly the text's warning, heeded. When the lines of fire name the teammate first, Haiku
    never fires that way in place (0 of 376 answers), though it fires at a named enemy 56% of the time.
  - A pair of scripts that reads the same text but ignores the warning freezes its teammate 6.0 times a game, 83% of
    them after the warning; the Haiku pair does so 1.3 times a game.
  - Three quarters of the models' remaining friendly hits come from shots the text could not warn about.
  - So the earlier comparison with scripted pairs that never read the text (19-67 hits a game) was not like for like.
- **Nearest or first listed.** "Every model shoots the nearest target" cannot be told apart from "shoots the first
  target listed": the two coincide in 97% of moments. Where they differ (39 moments), the nearest wins 3 to 1. Where the
  nearest and the one the tank already faces differ (45 moments), it is even.

## A. Price against kills (`tools/price.py`, `outputs/price.txt`, `outputs/price.png`)

Logged price a game (at the prices the harness used when the games were played), classic games, 105 each:

| Model | Price a game | Kills a game | Over the careful script | Kills over it per dollar | Over the turret |
|---|---|---|---|---|---|
| Opus | $2.08 | 15.69 | +4.63 | 2.2 | +6.44 |
| Sol | $1.26 | 15.45 | +4.39 | 3.5 | +6.20 |
| Sonnet | $0.55 | 10.53 | -0.52 | - | +1.29 |
| Haiku | $0.06 | 10.43 | -0.63 | - | +1.18 |
| Luna | $0.08 | 10.24 | -0.82 | - | +0.99 |
| GLM | $0.49 | 8.67 | -2.39 | - | -0.58 |

The careful script and the turret cost nothing: 11.06 and 9.25 kills a game.
- **Sol gives the most kills over the script per dollar**: 3.5, against Opus's 2.2.
- **The cheap models buy nothing over the free script.** Over the turret they buy about one kill a game, and that
  difference is not clear (`results/2026-11-14-stronger-script`).

## B. Do teammates split their targets? (`tools/group_text.py`, `outputs/group_text.txt`)

Team games of two copies, maps 1-35 (variation 6). The new reference is a team of two careful scripts on the same 35
games (`tools/team_script_games.py`; 17 wins). On turns where both teammates go for a target, the share where it is the
same enemy:

| Team | Same target | Turns | Minus the script pair |
|---|---|---|---|
| Haiku x2 | 63.0% (51.0 to 73.4) | 300 | +9.1 points (-3.0 to +19.8) |
| Jev x2 | 66.7% (50.0 to 81.4) | 63 | +12.8 points (-4.1 to +26.7) |
| Two careful scripts | 53.9% (47.2 to 61.6) | 670 | |

**No splitting of targets.** The model pairs pick the same enemy at least as often as two scripts that cannot
coordinate.

## C. Friendly fire: the warning in the text (`tools/group_text.py`, `tools/ff_trace.py`, `outputs/ff_trace.jsonl`)

In both kinds of group game, LINES OF FIRE names the teammate when it is the first thing a bullet would hit that way:
"YOUR TEAMMATE (don't shoot: a hit freezes it for 1 s)" in team games, and "YOUR TEAMMATE (a hit freezes it for 1 s)"
in one against two.

**C(a) Holding fire when warned.** The share of answers that fire in place without turning, by what LINES OF FIRE names
first in the way the tank faces:

| Players | Teammate first | Enemy first | Anything else |
|---|---|---|---|
| Haiku x2 (team games) | **0.0%** of 376 | 56.0% of 696 | 2.2% |
| Jev x2 (team games) | 0.5% of 201 | 20.3% of 531 | 0.5% |
| Two careful scripts (team games) | **39.2%** of 296 | 78.7% of 854 | 56.9% |
| Haiku, one against two | 0.0% of 41 | 77.9% of 172 | 3.6% |
| Luna, one against two | 9.1% of 22 | 45.8% of 155 | 8.5% |
| GLM, one against two | 5.4% of 37 | 50.0% of 120 | 0.8% |
| Jev, one against two | 1.8% of 56 | 13.4% of 119 | 0.4% |

**C(b) Which friendly hits were warned.** Every team game was replayed frame by frame (all 105 replay exactly). The
freeze counts equal the earlier team analysis: Haiku 45, Jev 14. Each freeze was traced to the answer that fired its
bullet:

| Team | Freezes a game | Bullet found | Warned (teammate first that way) | Behind brick | Not named |
|---|---|---|---|---|---|
| Haiku x2 | 1.29 | 44 of 45 | 8 | 3 | **33 (75%)** |
| Jev x2 | 0.40 | 14 of 14 | 3 | 0 | **11 (79%)** |
| Two careful scripts | **6.03** | 205 of 211 | **171 (83%)** | 3 | 31 |

- **The models heed the warning; the script that ignores it does not.** The script pair fires through a named teammate
  on 39% of such answers and freezes it 6 times a game, mostly after a warning.
- **The models' few warned hits are drive-and-fire answers.** All 8 of Haiku's warned hits came from answers that drove
  and fired; the bullet left the way the tank faced when the text named the teammate.
- **The rest could not have been warned.** Three quarters of the models' friendly hits come from shots fired when the
  text did not name the teammate that way; usually the teammate drove into the line within the next answer.
- **What this changes.** The draft's line "pairs of scripts get in each other's way (19-67 hits a game); models less
  than once" compares models that were warned with scripts that never read the warning. The fair statement: the text
  warns about the teammate, the models heed the warning, and a script that reads the same text but ignores the warning
  freezes its teammate about 6 times a game.

## D. The nearest target, or the first one listed? (`tools/group_text.py`)

The 1,215 free-for-all moments of `results/2026-11-13-ffa-targets` (two or more targets offered, one chosen):
- **The nearest target is also the first one listed in 1,176 (96.8%).** Where they differ (39 moments), the nearest is
  chosen 74.4% (60.7 to 87.5) and the first listed 25.6%.
- **Where the nearest and the target the tank already faces differ (45 moments), it is even:** 48.9% against 51.1%.
- **So "every model goes for the nearest" should read:** "the nearest target, which is almost always also the first
  one listed and often the one already faced". The data cannot separate these. The finding that no model singles out
  the leader or a nearly eliminated tank is unchanged.

## The guesses

| Guess | Outcome |
|---|---|
| B1. The model pairs pick the same target no less often than the script pair minus 10 points | **Holds** (+9.1, +12.8) |
| C1. Models fire in place at a named teammate on under 5% of such answers, and at a named enemy on at least 30% | **Holds for Haiku** (0%; 56%, 78%). **Wrong in part**: Jev fires at named enemies on only 20% and 13%; GLM (5.4% of 37) and Luna (9.1% of 22) fire at a named teammate a little more than 5%, on few answers |
| C2. At least half of the model pairs' friendly freezes come from shots the text did not warn about | **Holds** (75%, 79%) |
| C3. The script pair freezes its teammate more often than the Haiku pair | **Holds** (6.03 against 1.29 a game) |
| D1. Where they differ, the nearest is chosen more than the first listed (at least 60% against 40%) | **Holds** (74% against 26%), but on only 39 moments: the two coincide 97% of the time |

## Files

`tools/`: `price.py`, `team_script_games.py` (the team of two scripts), `group_text.py` (B, C(a), D), `ff_trace.py`
(C(b)). `outputs/`: `price.txt`, `price.png`, `group_text.txt`, `ff_trace.jsonl` (one line per game and per freeze),
`team_script_games.jsonl`, `team_script_runs.tar.xz` (the script team's 35 game logs with their turn texts; 1.0 MB;
sha256 349f30f5a2b5a0bc936e531376d93c248e106891b1dccfe3b715034f78c81c82), `cluster_logs/`.
