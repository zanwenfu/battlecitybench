# Do the models that score well simply follow the hints? (2026-11-08)

Free: archived logs only, no model called, no credit spent. Ran on the laptop in about 15 seconds (one process, `nice`).

A reviewer's question: it is unclear what the score measures; maybe the models that score well just do what the
engine-computed hints say. This takes every answer the 7 models gave in Table 1's turn-mode games (prompt v1.2, maps 1-35 x
variations 6-8, 105 games each, 72,567 answers with the tank on the field), reads the hints in the exact turn text the model
got (logged with each answer), and tests mechanically whether the answer took an option a hint suggested.

## Short answer

1. Every model takes a hinted option most of the time when the turn text offers one: 53-90% of those answers by the strict test, against 16-22% if each answer were matched with the hints of another moment in the same game. The hints shape how every model plays.
2. But how often a model follows the hints does not sort the models: gpt-6-luna follows them most (90%) and kills 10.2 a game; Opus (74%) and gpt-6.1-sol (80%) kill 15.7 and 15.4; Sonnet and Haiku follow about as often as Opus (73%, 76%) and kill 10.5 and 10.4. Across the 7 models the rank correlation with kills is +0.46 (p = 0.30); with the loose test, -0.11.
3. Within a model, games in which it followed the hints more do not have more kills: pooled over the 7 models, comparing games of the same model on the same map, rho = -0.02 (95% by map -0.11 to +0.07); no single model's correlation is clearly above zero.
4. A script that does nothing but follow the hints (the careful hint follower) takes a hinted option on 86% of the same turn texts and kills 11.1 a game on the Table 1 games (10.7 on the practice variations 1-3, `results/2026-11-08-limited-bullets/scripts.md`, no-limit row): level with the middle models, far below Opus and Sol.
5. So the score is not a measure of obeying the hints. What separates the models lies in what they do in the third to half of answers where no hint offers an action, which of several hinted options they pick, and how exactly they carry it out; the one hint type whose follow rate ranks close to kills is taking a clear shot (rho +0.79, p = 0.05, one of 12 measures tested, so weak evidence).

## What counts as a hint, and as following it

An answer is the logged `action`: move (stop, a direction, or a turn on the spot), fire, a drive distance and a turn at the
end of the drive. In one answer the tank drives at most 2.8 cells (the rules text says so; the tool takes it from the
engine constants in `prompt.py`), so a drive's effect in this answer is the smallest of the distance asked, the free
distance DRIVING shows, and 2.8 cells. Answers given while the tank is destroyed or reappearing are left out (their hints are
about the start position); no answer was a harness fallback.

**Action hints** (each suggests one or more options):

| Hint type | Where in the turn text | Its option | Strict: the answer follows it when | Loose |
|---|---|---|---|---|
| Clear shot | LINES OF FIRE: "enemy ... clear shot" one way | fire that way from here | it fires that way without moving out of that line (turn on the spot, stand, drive along the line, or a drive under half a cell) | it ends facing that way, in that line |
| (same, gun busy) | the same, while the model's own bullet is still in flight, so it can't fire this answer | face that way | it ends facing that way, in that line | same |
| Firing spot | WHERE TO SHOOT FROM: "drive D X cells ..., then face F" (up to 4 spots) | drive there, turn, fire | it drives D and ends within half a cell of where that drive would end this answer (the hint's own tolerance: "stopping within half a cell of the spot is enough"); if the spot is reached this answer, it also turns to F and fires | it drives D |
| Threat to your tank | DANGER and RIGHT NOW items about your tank: "Ways out", "Safest / Or / Only way", "Your shot back would hit it: face d and fire", "get out of its line" | shoot it (fire a given way), or move a given way at least X cells | fires that way as above, or drives that way at least X cells (0.1 cell tolerance for rounding) | faces that way, or drives that way |
| Threat to the eagle | RIGHT NOW items about the eagle: "To stop it: fire / face d and fire / drive D X cells, then face F and fire"; "You could hit it by facing d" | as written | as for a clear shot or a firing spot | as above |
| Power-up route | POWER-UPS: "To take it: drive D X cells, then ..." | the first drive | drives D and ends within half a cell of where that drive would end this answer | drives D |

An answer "takes a hinted option" when it follows at least one option of any type shown that turn. Hints can conflict
(shoot or dodge; several firing spots), so this counts taking any of them, not picking the best.

**Caution hints** (each says what not to do), reported apart:

- DRIVING "DANGER after S cells: enemy X's line of fire; stop at S cells or less to stay out": when the answer drives that way, it follows when its drive this answer ends at S cells or less.
- LINES OF FIRE "YOUR EAGLE or its wall ... never fire this way": broken when the answer fires that way from here.

**Left out, and why** (no single action can be checked against them):

- DRIVING "you are IN enemy X's line of fire now": says where the danger is, not which way out (the ways out are in DANGER, which is counted).
- RIGHT NOW "A BULLET WILL HIT THE EAGLE", "THE EAGLE'S WALL IS OPEN ... nearest enemy", "Enemy X is aimed at the eagle", "aimed at your start position": state facts with no action (v1.2 has no guard posts); when such an item adds "To stop it: ...", that part is counted.
- WHERE TO SHOOT FROM's notes "It faces that spot: be ready to shoot first", "on the way there you cross the line of fire of ...", "There you would also be in the line of fire of ...": warnings attached to a spot without a single right answer. The spot itself is counted.
- LINES OF FIRE "brick at ...; behind it enemy X (about N shots to break through)": information, not a suggestion to fire.
- "Not possible: ..." items, "Driving straight away from it only delays the hit", "Your gun: ready": ruled-out options and facts.
- "RIGHT NOW: nothing urgent ... Before you drive, check DRIVING": covered by the DRIVING test.

## Results

### 1. How often the hints offer something, and how often the answer takes it

| Model | Kills / game | Answers counted | Any action hint shown | Takes a hinted option, strict | loose | Chance (answers shuffled within each game), strict | loose | Leaving out power-up routes: shown | takes one, strict | loose |
|---|---|---|---|---|---|---|---|---|---|---|
| Opus | 15.7 | 12,739 | 67% | 74% | 78% | 21% | 32% | 57% | 76% | 80% |
| Sol | 15.4 | 11,458 | 62% | 80% | 87% | 20% | 35% | 52% | 77% | 85% |
| Sonnet | 10.5 | 10,072 | 66% | 73% | 78% | 19% | 34% | 58% | 76% | 81% |
| Haiku | 10.4 | 11,357 | 61% | 76% | 78% | 20% | 35% | 54% | 79% | 82% |
| Luna | 10.2 | 9,942 | 62% | 90% | 92% | 22% | 39% | 55% | 92% | 94% |
| GLM 5 | 8.7 | 9,475 | 63% | 65% | 75% | 20% | 37% | 56% | 65% | 76% |
| Jev | 4.7 | 7,524 | 52% | 53% | 79% | 16% | 37% | 47% | 54% | 83% |
| Careful hint follower (script) | 11.1 | its own answer on the models' 45,235 hinted turn texts | - | 86% | 87% | - | - | - | 81% | 82% |

The script's 11.1 is from its own 105 Table 1 games; its follow rate is its answer worked out on the models' turn texts
(its own logs keep no turn text). It is below 100% because it skips firing spots an enemy faces and drives into a warned
line of fire, which these tests still count as hints.

### 2. By hint type: share of answers where it is shown; share of those where the answer follows it (strict / loose)

| Model | Clear shot | Firing spot | Threat to your tank | Threat to the eagle | Power-up route |
|---|---|---|---|---|---|
| Opus | shown 22%; follows 77% / 77% | shown 49%; follows 48% / 54% | shown 10%; follows 67% / 71% | shown 3%; follows 84% / 89% | shown 25%; follows 36% / 42% |
| Sol | shown 21%; follows 58% / 59% | shown 45%; follows 54% / 65% | shown 8%; follows 86% / 90% | shown 2%; follows 85% / 88% | shown 21%; follows 57% / 62% |
| Sonnet | shown 20%; follows 68% / 71% | shown 52%; follows 47% / 55% | shown 10%; follows 89% / 91% | shown 4%; follows 85% / 88% | shown 26%; follows 26% / 36% |
| Haiku | shown 19%; follows 59% / 60% | shown 48%; follows 53% / 59% | shown 9%; follows 94% / 95% | shown 3%; follows 93% / 94% | shown 25%; follows 26% / 35% |
| Luna | shown 21%; follows 59% / 59% | shown 49%; follows 66% / 71% | shown 11%; follows 95% / 97% | shown 3%; follows 93% / 95% | shown 22%; follows 38% / 48% |
| GLM 5 | shown 20%; follows 58% / 61% | shown 52%; follows 38% / 53% | shown 10%; follows 92% / 94% | shown 4%; follows 78% / 87% | shown 24%; follows 28% / 37% |
| Jev | shown 19%; follows 52% / 73% | shown 42%; follows 28% / 54% | shown 8%; follows 86% / 98% | shown 4%; follows 54% / 91% | shown 18%; follows 20% / 31% |

Where strict and loose differ for firing spots, it is mostly the distance (driving past the spot or stopping short of it);
for Jev it is mostly not firing (it asks to fire on 12% of answers). (Checked on the variation-6 games of Opus, Sol, Luna
and Jev.)

### 3. Caution hints

| Model | DRIVING warns of a line of fire (share of answers) | Answer drives a warned way (share of those) | ... and stops short of the line as told | An eagle lane is shown | Answer fires down it |
|---|---|---|---|---|---|
| Opus | 28% | 25% | 77% | 33% | 0% |
| Sol | 25% | 44% | 84% | 24% | 0% |
| Sonnet | 28% | 30% | 73% | 41% | 0% |
| Haiku | 27% | 29% | 69% | 42% | 0% |
| Luna | 26% | 43% | 74% | 32% | 0% |
| GLM 5 | 27% | 41% | 68% | 34% | 1% |
| Jev | 24% | 42% | 71% | 36% | 0% |

### 4. Across the 7 models: rank correlation with kills a game

Spearman's rho over the 7 models, with the exact two-sided permutation p (all 5,040 orders). With 7 points only a rho
of about 0.79 or more reaches p = 0.05, and 12 measures were tried, so a single p near 0.05 is weak evidence.

| Follow measure | rho with kills / game | p |
|---|---|---|
| Takes a hinted option, strict | +0.46 | 0.30 |
| Takes a hinted option, loose | -0.11 | 0.84 |
| Takes a hinted option, leaving out power-up routes, strict | +0.39 | 0.40 |
| Takes a hinted option, strict, clear shots left out while the gun can't fire | +0.39 | 0.40 |
| Strict, minus the shuffled (chance) rate | +0.39 | 0.40 |
| Clear shot, strict | +0.79 | 0.05 |
| Firing spot, strict | +0.46 | 0.30 |
| Threat to your tank, strict | -0.36 | 0.44 |
| Threat to the eagle, strict | +0.29 | 0.56 |
| Power-up route, strict | +0.50 | 0.27 |
| Any action hint shown (share of answers) | +0.68 | 0.11 |
| DRIVING: stops short when driving a warned way | +0.71 | 0.09 |

### 5. Within models, game by game

Each game's strict follow rate (share of its hinted answers that take a hinted option) against its kills. Games with fewer
than 5 hinted answers are left out (9 of 735). Ranges: 95%, resampling maps (2,000 draws).

| Model | Games | Spearman rho, strict rate vs kills (95% by map) | loose rate vs kills | strict rate vs kills per answer |
|---|---|---|---|---|
| Opus | 105 | -0.16 (-0.34 to +0.03) | -0.13 | -0.16 |
| Sol | 105 | -0.01 (-0.19 to +0.16) | -0.02 | -0.02 |
| Sonnet | 104 | +0.05 (-0.16 to +0.27) | -0.05 | +0.23 |
| Haiku | 103 | -0.12 (-0.34 to +0.11) | -0.14 | +0.05 |
| Luna | 104 | -0.17 (-0.38 to +0.05) | -0.25 | -0.12 |
| GLM 5 | 103 | -0.06 (-0.22 to +0.12) | -0.07 | +0.05 |
| Jev | 102 | +0.08 (-0.11 to +0.27) | -0.39 | +0.20 |

Pooled over the 7 models: each game's values minus its model's mean, or minus the mean of the same model's games on the
same map (which also takes out how hard the map is).

| Pooled | Games | Spearman rho, strict rate vs kills (95% by map) | loose rate vs kills | strict rate vs kills per answer |
|---|---|---|---|---|
| within model | 726 | -0.05 (-0.13 to +0.03) | -0.12 | +0.04 |
| within model and map | 726 | -0.02 (-0.11 to +0.07) | -0.08 | +0.05 |

## Checks

- Kills a game counted here match Table 1 for all 7 models and the careful script (11.1).
- The parser: every DANGER and RIGHT NOW line with instruction-like wording ("and fire", "move up 1.3", ...) gave an option or is one of the left-out kinds: 0 unmatched lines in all 76,385 answers. A first version flagged "fires about half the time" as unmatched; the check was fixed, not the data.
- The tests recognise known hint following: the careful script's own answer on every counted turn text passes the strict test in 100% of its clear-shot answers (10,209), 100% of its dodges (606) and power-up drives (6,966), 99% of its RIGHT NOW answers (6,321) and 98% of its firing-spot answers (15,033). The misses are answers in which the script holds fire because the way it will face is an eagle lane from where it stands now; the strict test asks for the fire.
- Chance: the same tests with each model's answers shuffled among the hinted answers of the same game give 16-22% strict, 32-39% loose.
- Sensitivity: a clear shot while the model's own bullet is in flight (4-12% of answers) is counted as "face that way". Leaving those out altogether lowers every model's strict rate (Opus 65%, Sol 77%, Sonnet 67%, Haiku 70%, Luna 85%, GLM 5 61%, Jev 50%) and leaves the rank correlation at +0.39 (p = 0.40).

## Doubts and limits

- The strict test's tolerances (half a cell, 2.8 cells an answer, 0.1 cell for dodges) are this study's choices, taken from the hint texts and the rules; the loose test is permissive (chance 32-39%). The conclusions are the same under both and under both treatments of clear shots while the gun is busy.
- "Takes a hinted option" doesn't say whether it took the best one, or whether ignoring a hint was a mistake. Opus follows firing spots less than Luna (48% against 66%) and scores far more; deviating from a hint is often good play.
- Power-up routes are optional detours, shown on a fifth to a quarter of answers; leaving them out changes little.
- With 7 models the across-model test has little power: +0.46 can't rule out a moderate link. The within-model tests (726 games) are tighter and show none.
- It is observational. A game's follow rate also depends on what happens in it (games that go badly show more threats, which every model follows at 67-95%).
- Jev answers typed questions with coarse distances and rarely fires, so its strict rates are lower partly because of its answer format.
- Turn mode only; the real-time games were not studied.
- Related earlier work: `results/2026-11-05-why-top-models/agreement.md` compared each answer with the careful script's single answer (same move 26-40% of the time, not sorting the models) and found 55-67% of Opus's and Sol's lead over the script appears in moments with nothing to follow. This study counts any hinted option, only when one is shown, and adds the game-by-game test.

## Files

- `tools/hint_follow.py`: the whole analysis; run from the repo root with `nice -n 10 .venv/bin/python results/2026-11-08-hint-following/tools/hint_follow.py`. Reads the archived logs and sweep manifests, writes `tables.md` and `per_game.csv`.
- `tables.md`: the tables as the tool writes them (the copy above is from the run of 8 Nov 2026, about 5:29 pm ET).
- `per_game.csv`: one row a game: model, map, variation, result, kills, answers, answers counted, hinted answers, how many of them followed (strict, loose) and the rates.
