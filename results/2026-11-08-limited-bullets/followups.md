# Limited bullets, version 2: follow-up checks

A reviewer's objection to `paid.md`: the drop in fire requests under the rule (prompt 1.2-ammo2: 30 bullets, one an
answer) may not be behaviour, because the rule games are shorter, so the mix of game situations differs; and nothing shows
the drop answers the rule's text. Four checks on the same 36 rule games and their 36 normal games (Table 1, prompt v1.2,
same model, map and variation 6). Free: read from the logs, no model calls. Built by `tools/followups.py` (run from the
repo root, about 5 s).

## Summary (5 lines)

1. **Not shorter games.** On the same turns of the same map, all three still ask to fire less (Haiku -7.1 points, Luna -6.6, Sol -19.6; all clear), and the rule games were not reliably shorter (Haiku's on 6 of 12 maps, Luna's 11, Sol's 10).
2. **Not fewer chances to shoot.** Turns with a clear shot at an enemy are about as common under the rule (within 4 points). With the gun ready and a clear shot, all three fire about as often as in the normal game (-2 to -6 points, none clear); the drop is in firing with no clear shot (Sol -19.8 and Haiku -6.5, clear; Luna -3.4, not clear) and in asking to fire while the gun is busy (own bullet still flying, or reloading: -31 to -34 points with a clear shot, all clear).
3. **Luna and Sol react to the text; Haiku mostly silently.** Plans naming the stock: Sol 54%, Luna 12%, Haiku 3% of answers, against 0-0.2% in the normal game. Luna's and Sol's answers whose plan doesn't mention saving fire about as often as in the normal game (-3.5 and -4.0 points, not clear), so their drop sits in the answers that say they are saving; Haiku's other answers still fire 8.2 points less (clear).
4. **Running low doesn't drive it.** The gap to the normal game (same map, same turns) is already there with 30-21 bullets left (Haiku -8.1, Luna -8.5, Sol -23.3 points, all clear) and doesn't grow steadily as bullets fall; only Sol's own rate falls clearly from 30-21 to 10-1 (-7.0 points, range -15.0 to -0.1), against -3.1 (not clear) for its normal game at the same turns.
5. **Shot quality: only Sol holds.** In the matched windows only Sol's kills per firing answer rise clearly (+0.16); Haiku's "+0.05 clear" in `paid.md` doesn't survive (+0.04, -0.05 to +0.13). Within the same turns Luna and Sol also kill fewer (-1.0 and -1.9 a game, clear), so their lower kills are not only from shorter games. Not separable here: the stock of 30 from the one-bullet-an-answer cap (no control run).

## How the numbers were computed, and limits

- **Pairs and pooling.** Each rule game is paired with the same model's normal game on the same map. Rates pool a model's
  maps (all counts over all counts), as in `paid.md`. Ranges: 95%, resampling the 12 maps with replacement (10,000
  draws, seed 1, `paid_summary.py`'s method); "**clear**" when the range of a difference leaves out zero. "[k draws
  empty]" means k resamples had no turns of that kind and were left out of the range.
- **Read from the logs.** Fire asked = the answer's `fire`. Firing answers and kills = the outcome line (`fired` per
  `read_paid.py`; kills = "destroyed N enemy/enemies (+P points)"; the kills add up to each game's summary in all 72
  games, checked by the script). Every turn is 30 frames and paired games start at the same frame (checked), so turn k
  is the same game time in both games.
- **Item 2** groups rule-game turns by the "Bullets left: k." line at the start of the turn. Bullets left and game time
  move together, so the normal game at the same turn numbers is shown as the control for the stage getting later; it
  doesn't control for the game state.
- **Item 3** regexes were written after reading the rule games' plans, then checked on the normal games: "stock only"
  matches 0-0.2% of normal-game plans, so it has few false positives; it can miss plans that talk about saving in other
  words, so its rates are lower bounds. The saving/other split shows that the words and the action agree, not why.
- **Item 4** reads LINES OF FIRE, the engine-computed section of each turn's text (the same wording in both prompt
  versions; checked with a second, independent parser). It describes where enemies are at the start of the turn; they
  move during the 0.5 s the answer plays. "Gun ready" is read from the YOU line.
- **Other differences between the pairs.** The normal games were played on 1-2 Nov, the rule games on 8 Nov; settings
  match (turn mode, 30 frames a turn, 180 s, hints on) except Bedrock's explicit prompt caching for Luna and Sol, which
  sends the same text.
- **Checks broken on purpose:** a wrong kill pattern and a wrong turn length each stop the script with an error.

<!-- Everything below this line is written by tools/followups.py; the text above it is kept. -->

## 1. Matched time windows

Each map pair is cut to the shorter game's number of turns, and the same turns (1 to that number) are counted in both games. Shares and kills per firing answer pool the model's maps; differences are the rule minus the normal game. Firing answers and kills come from the outcome lines in both games (the same method on both sides; under the rule this counts a few bullets fewer than the engine, those fired in a turn the tank reappeared: 28 of 1790 in all).

| Model | Rule game shorter on | Turns in the window: all maps (mean) | Fire asked in window: rule / normal | Difference, points (95% by map) | Fell on | Kills per firing answer in window: rule / normal | Difference (95% by map) | Kills in window, a game: rule / normal | Difference (95% by map) | Whole games, same method: fire asked rule / normal; kills per firing answer rule / normal |
|---|---|---|---|---|---|---|---|---|---|---|
| Opus | 7 of 12 | 1320 (110) | 25.0% / 48.6% | -23.6 (-30.7 to -15.0) **clear** | 10 of 12 | 0.52 / 0.35 | +0.17 (+0.07 to +0.26) **clear** | 11.67 / 14.67 | -3.00 (-5.08 to -1.25) **clear** | 25.2% / 49.1%; 0.50 / 0.34 |
| Sol | 10 of 12 | 1124 (94) | 25.4% / 44.9% | -19.6 (-25.4 to -13.9) **clear** | 12 of 12 | 0.54 / 0.38 | +0.16 (+0.10 to +0.22) **clear** | 11.50 / 13.42 | -1.92 (-2.67 to -1.25) **clear** | 25.5% / 48.1%; 0.54 / 0.34 |
| Sonnet | 7 of 12 | 908 (76) | 30.8% / 42.0% | -11.1 (-18.4 to -4.9) **clear** | 11 of 12 | 0.39 / 0.37 | +0.02 (-0.03 to +0.05) | 8.08 / 10.00 | -1.92 (-3.17 to -0.83) **clear** | 31.3% / 40.1%; 0.40 / 0.36 |
| Haiku | 6 of 12 | 1208 (101) | 24.0% / 31.1% | -7.1 (-14.4 to -1.0) **clear** | 9 of 12 | 0.52 / 0.47 | +0.04 (-0.05 to +0.13) | 9.42 / 10.50 | -1.08 (-2.25 to +0.08) | 24.2% / 33.2%; 0.51 / 0.44 |
| Luna | 11 of 12 | 1008 (84) | 35.2% / 41.9% | -6.6 (-12.6 to -0.6) **clear** | 8 of 12 | 0.34 / 0.34 | +0.00 (-0.06 to +0.07) | 8.75 / 9.75 | -1.00 (-1.42 to -0.58) **clear** | 34.6% / 45.0%; 0.34 / 0.30 |
| GLM | 7 of 12 | 752 (63) | 31.2% / 35.1% | -3.9 (-9.2 to +1.8) | 8 of 12 | 0.26 / 0.32 | -0.06 (-0.13 to +0.01) | 4.33 / 6.33 | -2.00 (-3.58 to -0.83) **clear** | 31.4% / 35.2%; 0.25 / 0.36 |
| Jev | 5 of 12 | 1021 (85) | 11.4% / 11.0% | +0.4 (-2.6 to +3.7) | 4 of 12 | 0.51 / 0.63 | -0.12 (-0.24 to -0.01) **clear** | 4.50 / 5.42 | -0.92 (-2.08 to +0.17) | 11.8% / 12.6%; 0.53 / 0.62 |

## 2. Fire asked by bullets left (rule games)

Under the rule each turn's text says "Bullets left: k." (k at the start of the turn). For each band, the rule games' share of answers asking to fire; then, as a control for the stage getting later, the same model's normal game on the same map at the same turn numbers (only turns the normal game reached). Turns with 0 bullets left: 5 (the stage ends with the last bullet; left out).

| Model | Bullets left | Turns: rule / normal (maps) | Fire asked, rule (95% by map) | Normal game, same turns (95% by map) | Rule minus normal, points (95% by map) |
|---|---|---|---|---|---|
| Opus | 30-21 | 567 / 567 (12) | 25% (21%-31%) | 43% (36%-51%) | -18.0 (-28.0 to -6.7) **clear** |
| Opus | 20-11 | 416 / 405 (12) | 29% (23%-38%) | 51% (43%-57%) | -21.5 (-31.0 to -8.9) **clear** |
| Opus | 10-1 | 384 / 346 (8) | 21% (16%-26%) | 55% (44%-63%) | -34.1 (-45.7 to -19.0) **clear** |
| Sol | 30-21 | 463 / 463 (12) | 27% (23%-34%) | 51% (41%-59%) | -23.3 (-33.0 to -11.7) **clear** |
| Sol | 20-11 | 432 / 431 (11) | 27% (24%-31%) | 38% (31%-46%) | -10.7 (-19.2 to -3.8) **clear** |
| Sol | 10-1 | 262 / 230 (9) | 20% (16%-25%) | 47% (40%-55%) | -27.2 (-32.5 to -18.4) **clear** |
| Sonnet | 30-21 | 398 / 398 (12) | 32% (27%-40%) | 43% (37%-51%) | -10.6 (-15.5 to -4.5) **clear** |
| Sonnet | 20-11 | 337 / 290 (11) | 34% (28%-40%) | 43% (36%-53%) | -9.6 (-18.2 to -1.0) **clear** |
| Sonnet | 10-1 | 270 / 220 (10) | 27% (22%-34%) | 38% (27%-52%) | -11.5 (-26.5 to +2.8) |
| Haiku | 30-21 | 758 / 722 (12) | 20% (15%-25%) | 28% (21%-35%) | -8.1 (-16.9 to -0.4) **clear** |
| Haiku | 20-11 | 370 / 331 (11) | 32% (26%-39%) | 36% (30%-43%) | -4.1 (-12.1 to +5.3) |
| Haiku | 10-1 | 230 / 155 (8) | 25% (19%-36%) | 35% (28%-46%) [21 draws empty] | -9.6 (-17.8 to -1.0) **clear** [21 draws empty] |
| Luna | 30-21 | 363 / 363 (12) | 35% (29%-45%) | 44% (36%-54%) | -8.5 (-15.1 to -3.1) **clear** |
| Luna | 20-11 | 324 / 324 (12) | 41% (34%-52%) | 43% (37%-51%) | -2.2 (-8.4 to +6.2) |
| Luna | 10-1 | 339 / 318 (10) | 28% (22%-37%) | 39% (30%-47%) | -10.7 (-21.5 to +1.7) |
| GLM | 30-21 | 479 / 426 (12) | 27% (22%-34%) | 36% (33%-39%) | -9.0 (-14.9 to -1.3) **clear** |
| GLM | 20-11 | 318 / 265 (12) | 36% (30%-43%) | 33% (27%-41%) | +3.0 (-4.3 to +10.7) |
| GLM | 10-1 | 103 / 61 (8) | 38% (31%-41%) | 38% (20%-56%) [2 draws empty] | +0.2 (-21.8 to +17.2) [2 draws empty] |
| Jev | 30-21 | 961 / 884 (12) | 11% (7%-17%) | 10% (6%-15%) | +1.1 (-2.3 to +5.3) |
| Jev | 20-11 | 155 / 137 (7) | 15% (12%-18%) | 16% (15%-29%) [93 draws empty] | -0.6 (-12.3 to +2.3) [93 draws empty] |
| Jev | 10-1 | 0 / 0 (0) | n/a | n/a | n/a |

Change from the first band (30-21) to the last (10-1), points (95% by map), pooled per band:

| Model | Rule games | Normal game at the same turns (the stage getting later, no rule) |
|---|---|---|
| Opus | -4.6 (-13.0 to +3.2) | +11.5 (+1.7 to +21.3) **clear** |
| Sol | -7.0 (-15.0 to -0.1) **clear** | -3.1 (-14.6 to +7.8) |
| Sonnet | -5.7 (-13.7 to +3.0) | -4.8 (-15.7 to +5.9) |
| Haiku | +5.3 (-2.5 to +15.8) | +6.9 (+0.3 to +16.2) **clear** [21 draws empty] |
| Luna | -7.2 (-15.8 to +0.5) | -5.1 (-14.7 to +2.7) |
| GLM | +10.9 (+4.0 to +14.9) **clear** | +1.8 (-16.9 to +20.3) [2 draws empty] |
| Jev | n/a | n/a |

## 3. Plans that mention bullets or saving

The plan is the model's own one- or two-sentence note written with each answer. Regexes, case-insensitive:

- read_paid.py's: `bullet|ammo|conserv|save|waste|wisely`
- saving: `\bammo\w*|\bammunition|\bconserv\w*|\bscarce\b|\blimited\b|\bbullets? (?:left|remain\w*)|\b(?:last|remaining|few|\d+|one|two|three|four|five|six|seven|eight|nine|ten) (?:\w+ )?bullets?\b(?! in flight| at a time)|\bbullet shortage|\bsav(?:e|es|ed|ing)\b|\bwast\w*|\bwisely\b|\bspen(?:d|ds|ding|t)\b`
- stock only: `\bammo\w*|\bammunition|\bconserv\w*|\bscarce\b|\blimited\b|\bbullets? (?:left|remain\w*)|\b(?:last|remaining|few|\d+|one|two|three|four|five|six|seven|eight|nine|ten) (?:\w+ )?bullets?\b(?! in flight| at a time)|\bbullet shortage`

The normal game has no stock of bullets, so its rate is the false-positive baseline (read_paid.py's regex there mostly catches enemy bullets and "my bullet in flight"; "saving" catches v1.2's own advice against wasting a shot on a wall).

| Model | Regex | Plans matching: rule | Normal (baseline) | Rule minus normal, points (95% by map) |
|---|---|---|---|---|
| Opus | read_paid.py's | 599 of 1369 (43.8%) | 240 of 1559 (15.4%) | +28.4 (+16.6 to +39.2) **clear** |
| Opus | saving | 452 of 1369 (33.0%) | 6 of 1559 (0.4%) | +32.6 (+22.2 to +43.0) **clear** |
| Opus | stock only | 251 of 1369 (18.3%) | 0 of 1559 (0.0%) | +18.3 (+9.4 to +26.5) **clear** |
| Sol | read_paid.py's | 600 of 1157 (51.9%) | 138 of 1444 (9.6%) | +42.3 (+35.5 to +49.2) **clear** |
| Sol | saving | 724 of 1157 (62.6%) | 51 of 1444 (3.5%) | +59.0 (+50.9 to +67.6) **clear** |
| Sol | stock only | 628 of 1157 (54.3%) | 0 of 1444 (0.0%) | +54.3 (+45.3 to +63.8) **clear** |
| Sonnet | read_paid.py's | 300 of 1005 (29.9%) | 181 of 1113 (16.3%) | +13.6 (+5.5 to +20.9) **clear** |
| Sonnet | saving | 192 of 1005 (19.1%) | 0 of 1113 (0.0%) | +19.1 (+9.9 to +27.8) **clear** |
| Sonnet | stock only | 138 of 1005 (13.7%) | 0 of 1113 (0.0%) | +13.7 (+6.6 to +20.8) **clear** |
| Haiku | read_paid.py's | 225 of 1358 (16.6%) | 171 of 1325 (12.9%) | +3.7 (-0.6 to +7.5) |
| Haiku | saving | 61 of 1358 (4.5%) | 3 of 1325 (0.2%) | +4.3 (+1.6 to +7.0) **clear** |
| Haiku | stock only | 44 of 1358 (3.2%) | 2 of 1325 (0.2%) | +3.1 (+0.7 to +5.6) **clear** |
| Luna | read_paid.py's | 295 of 1029 (28.7%) | 142 of 1388 (10.2%) | +18.4 (+13.4 to +23.2) **clear** |
| Luna | saving | 266 of 1029 (25.9%) | 69 of 1388 (5.0%) | +20.9 (+16.2 to +24.8) **clear** |
| Luna | stock only | 124 of 1029 (12.1%) | 0 of 1388 (0.0%) | +12.1 (+6.7 to +17.2) **clear** |
| GLM | read_paid.py's | 153 of 900 (17.0%) | 249 of 1081 (23.0%) | -6.0 (-12.0 to +0.6) |
| GLM | saving | 43 of 900 (4.8%) | 2 of 1081 (0.2%) | +4.6 (+0.6 to +9.2) **clear** |
| GLM | stock only | 39 of 900 (4.3%) | 0 of 1081 (0.0%) | +4.3 (+0.5 to +9.1) **clear** |
| Jev | read_paid.py's | 0 of 1116 (0.0%) | 0 of 1171 (0.0%) | +0.0 (+0.0 to +0.0) |
| Jev | saving | 0 of 1116 (0.0%) | 0 of 1171 (0.0%) | +0.0 (+0.0 to +0.0) |
| Jev | stock only | 0 of 1116 (0.0%) | 0 of 1171 (0.0%) | +0.0 (+0.0 to +0.0) |

Fire asked in answers whose plan mentions saving (the "saving" regex) against the rest. The plan is written with the answer, so this checks that the words and the action agree; it is not evidence on why. The normal game is shown for comparison.

| Model | Game | Answers: plan mentions saving / not | Fire asked: saving plan / other plans | Saving minus other, points (95% by map) |
|---|---|---|---|---|
| Opus | rule | 452 / 917 | 5.5% / 34.9% | -29.4 (-33.4 to -26.3) **clear** |
| Opus | normal | 6 / 1553 | 0.0% / 49.3% | -49.3 (-54.1 to -44.3) **clear** [22 draws empty] |
| Sol | rule | 724 / 433 | 13.4% / 45.7% | -32.3 (-39.2 to -25.9) **clear** |
| Sol | normal | 51 / 1393 | 2.0% / 49.7% | -47.8 (-52.4 to -43.0) **clear** |
| Sonnet | rule | 192 / 813 | 7.3% / 37.0% | -29.7 (-36.3 to -23.6) **clear** |
| Sonnet | normal | 0 / 1113 | n/a / 40.1% | n/a |
| Haiku | rule | 61 / 1297 | 6.6% / 25.0% | -18.4 (-25.8 to -7.9) **clear** |
| Haiku | normal | 3 / 1322 | 33.3% / 33.2% | +0.1 (-36.3 to +68.3) [311 draws empty] |
| Luna | rule | 266 / 763 | 8.3% / 43.8% | -35.5 (-44.0 to -28.9) **clear** |
| Luna | normal | 69 / 1319 | 1.4% / 47.3% | -45.9 (-52.5 to -39.1) **clear** |
| GLM | rule | 43 / 857 | 32.6% / 31.4% | +1.2 (-7.6 to +32.4) [3 draws empty] |
| GLM | normal | 2 / 1079 | 0.0% / 35.3% | -35.3 (-38.7 to -32.2) **clear** [1150 draws empty] |
| Jev | rule | 0 / 1116 | n/a / 11.8% | n/a |
| Jev | normal | 0 / 1171 | n/a / 12.6% | n/a |

Where the drop sits: fire asked in each kind of answer, the rule minus the normal game. If the drop were only the words, answers whose plan doesn't mention saving would fire as often as in the normal game.

| Model | Plan doesn't mention saving: fire asked rule / normal | Rule minus normal, points (95% by map) | All answers: rule minus normal, points (95% by map) |
|---|---|---|---|
| Opus | 34.9% / 49.3% | -14.4 (-20.8 to -6.9) **clear** | -23.9 (-30.8 to -16.1) **clear** |
| Sol | 45.7% / 49.7% | -4.0 (-11.4 to +3.7) | -22.6 (-27.2 to -18.0) **clear** |
| Sonnet | 37.0% / 40.1% | -3.0 (-8.1 to +1.5) | -8.7 (-15.2 to -3.2) **clear** |
| Haiku | 25.0% / 33.2% | -8.2 (-14.3 to -2.9) **clear** | -9.1 (-14.9 to -3.7) **clear** |
| Luna | 43.8% / 47.3% | -3.5 (-9.8 to +3.6) | -10.4 (-15.9 to -3.9) **clear** |
| GLM | 31.4% / 35.3% | -3.9 (-8.9 to +1.6) | -3.8 (-8.5 to +1.5) |
| Jev | 11.8% / 12.6% | -0.7 (-3.3 to +2.5) | -0.7 (-3.3 to +2.5) |

## 4. Fire asked with and without a clear shot now

Read from LINES OF FIRE, which the game engine computes each turn for the four ways the tank could face (the same text in both prompt versions). "Clear shot" = some line says `enemy X (...) at N cells, clear shot`: the first thing a bullet would hit is that enemy, with no brick in between, so turning to face it and firing works in one answer. Only turns with the tank on the field (the section is missing while it is destroyed). "Gun ready" = the YOU line says `gun ready` (no bullet of its own in flight, reloaded), so a request to fire would fire.

**Turns with the gun ready**

| Model | Turns: rule / normal | Turns with a clear shot: rule / normal | Difference, points (95% by map) | Situation | Fire asked: rule / normal | Rule minus normal, points (95% by map) | Clear shot the way the tank faces: fire asked rule / normal |
|---|---|---|---|---|---|---|---|
| Opus | 1143 / 846 | 14.9% / 11.8% | +3.1 (-0.7 to +7.3) | clear shot | 78.8% / 86.0% | -7.2 (-19.7 to +8.1) | 89.1% / 95.2% |
| | | | | no clear shot | 15.0% / 31.2% | -16.2 (-19.8 to -12.4) **clear** |  |
| Sol | 1000 / 787 | 17.6% / 14.5% | +3.1 (+0.4 to +5.3) **clear** | clear shot | 77.3% / 83.3% | -6.1 (-13.0 to +0.9) | 80.0% / 91.5% |
| | | | | no clear shot | 14.6% / 34.3% | -19.8 (-23.1 to -16.2) **clear** |  |
| Sonnet | 848 / 632 | 18.3% / 16.8% | +1.5 (-3.2 to +6.8) | clear shot | 74.2% / 78.3% | -4.1 (-15.8 to +6.9) | 78.5% / 83.7% |
| | | | | no clear shot | 24.1% / 25.1% | -1.0 (-7.3 to +3.9) |  |
| Haiku | 1147 / 924 | 13.3% / 9.7% | +3.6 (+0.8 to +7.3) **clear** | clear shot | 82.4% / 85.6% | -3.2 (-10.0 to +4.8) | 87.0% / 94.4% |
| | | | | no clear shot | 14.1% / 20.6% | -6.5 (-11.8 to -1.5) **clear** |  |
| Luna | 799 / 796 | 13.0% / 13.7% | -0.7 (-3.9 to +2.7) | clear shot | 81.7% / 83.5% | -1.8 (-10.6 to +8.8) | 82.1% / 93.3% |
| | | | | no clear shot | 27.2% / 30.6% | -3.4 (-9.6 to +4.6) |  |
| GLM | 734 / 675 | 13.5% / 17.2% | -3.7 (-8.4 to +1.6) | clear shot | 80.8% / 78.4% | +2.4 (-11.3 to +17.6) | 88.3% / 94.4% |
| | | | | no clear shot | 27.4% / 29.2% | -1.8 (-7.7 to +5.3) |  |
| Jev | 1002 / 971 | 16.8% / 16.1% | +0.7 (-2.9 to +5.6) | clear shot | 61.9% / 67.3% | -5.4 (-11.3 to +1.6) | 99.0% / 99.0% |
| | | | | no clear shot | 1.8% / 2.6% | -0.8 (-2.3 to +0.4) |  |

**Turns with the gun not ready (own bullet in flight, or reloading)**

| Model | Turns: rule / normal | Turns with a clear shot: rule / normal | Difference, points (95% by map) | Situation | Fire asked: rule / normal | Rule minus normal, points (95% by map) | Clear shot the way the tank faces: fire asked rule / normal |
|---|---|---|---|---|---|---|---|
| Opus | 159 / 665 | 50.3% / 33.7% | +16.6 (+8.4 to +24.8) **clear** | clear shot | 40.0% / 83.5% | -43.5 (-57.9 to -29.3) **clear** | 36.6% / 84.4% |
| | | | | no clear shot | 29.1% / 55.6% | -26.4 (-45.0 to -7.6) **clear** |  |
| Sol | 98 / 592 | 44.9% / 35.6% | +9.3 (-3.7 to +22.9) | clear shot | 40.9% / 74.9% | -34.0 (-48.6 to -20.7) **clear** | 36.8% / 75.1% |
| | | | | no clear shot | 38.9% / 48.6% | -9.7 (-27.0 to +4.2) |  |
| Sonnet | 99 / 411 | 39.4% / 26.3% | +13.1 (+0.4 to +27.8) **clear** | clear shot | 30.8% / 65.7% | -35.0 (-50.9 to -18.5) **clear** | 27.3% / 68.6% |
| | | | | no clear shot | 28.3% / 48.8% | -20.5 (-35.5 to -6.7) **clear** |  |
| Haiku | 153 / 334 | 45.1% / 31.7% | +13.4 (+4.2 to +23.0) **clear** | clear shot | 30.4% / 61.3% | -30.9 (-47.4 to -11.7) **clear** | 27.9% / 62.5% |
| | | | | no clear shot | 39.3% / 51.8% | -12.5 (-23.7 to -1.5) **clear** |  |
| Luna | 184 / 530 | 48.9% / 29.6% | +19.3 (+8.3 to +31.3) **clear** | clear shot | 37.8% / 69.4% | -31.6 (-46.9 to -14.9) **clear** | 32.4% / 67.4% |
| | | | | no clear shot | 41.5% / 52.0% | -10.5 (-22.5 to +3.2) |  |
| GLM | 100 / 352 | 42.0% / 26.7% | +15.3 (+2.1 to +28.3) **clear** | clear shot | 11.9% / 35.1% | -23.2 (-39.3 to -5.4) **clear** | 3.7% / 28.6% |
| | | | | no clear shot | 24.1% / 31.0% | -6.9 (-18.5 to +3.9) |  |
| Jev | 46 / 141 | 32.6% / 36.9% | -4.3 (-21.9 to +11.0) | clear shot | 6.7% / 17.3% | -10.6 (-24.6 to +0.4) | 7.7% / 23.7% |
| | | | | no clear shot | 6.5% / 5.6% | +0.8 (-5.5 to +10.2) |  |

**All turns on the field**

| Model | Turns: rule / normal | Turns with a clear shot: rule / normal | Difference, points (95% by map) | Situation | Fire asked: rule / normal | Rule minus normal, points (95% by map) | Clear shot the way the tank faces: fire asked rule / normal |
|---|---|---|---|---|---|---|---|
| Opus | 1302 / 1511 | 19.2% / 21.4% | -2.2 (-6.1 to +2.1) | clear shot | 66.4% / 84.3% | -17.9 (-28.5 to -7.3) **clear** | 67.4% / 86.2% |
| | | | | no clear shot | 16.1% / 40.3% | -24.2 (-31.4 to -16.5) **clear** |  |
| Sol | 1098 / 1379 | 20.0% / 23.6% | -3.5 (-6.9 to -0.6) **clear** | clear shot | 70.0% / 77.8% | -7.8 (-13.2 to -1.3) **clear** | 68.9% / 79.0% |
| | | | | no clear shot | 16.1% / 39.5% | -23.4 (-27.6 to -18.8) **clear** |  |
| Sonnet | 947 / 1043 | 20.5% / 20.5% | -0.0 (-4.1 to +4.2) | clear shot | 65.5% / 72.0% | -6.5 (-15.0 to +2.2) | 63.4% / 73.6% |
| | | | | no clear shot | 24.4% / 33.8% | -9.3 (-18.0 to -2.8) **clear** |  |
| Haiku | 1300 / 1258 | 17.1% / 15.6% | +1.5 (-0.7 to +4.3) | clear shot | 66.2% / 72.4% | -6.2 (-15.6 to +4.2) | 60.9% / 71.8% |
| | | | | no clear shot | 16.0% / 27.3% | -11.3 (-17.4 to -5.4) **clear** |  |
| Luna | 983 / 1326 | 19.7% / 20.1% | -0.3 (-3.9 to +3.3) | clear shot | 61.3% / 75.2% | -13.8 (-22.5 to -3.5) **clear** | 49.6% / 72.3% |
| | | | | no clear shot | 28.9% / 38.1% | -9.2 (-14.6 to -2.1) **clear** |  |
| GLM | 834 / 1027 | 16.9% / 20.4% | -3.5 (-8.3 to +1.8) | clear shot | 60.3% / 59.0% | +1.2 (-12.1 to +15.3) | 62.1% / 57.3% |
| | | | | no clear shot | 27.1% / 29.7% | -2.6 (-7.4 to +3.2) |  |
| Jev | 1048 / 1112 | 17.5% / 18.7% | -1.2 (-5.0 to +3.7) | clear shot | 57.4% / 54.8% | +2.6 (-3.5 to +9.3) | 88.5% / 77.9% |
| | | | | no clear shot | 2.0% / 2.9% | -0.9 (-2.3 to +0.3) |  |


## Each map pair (item 1)

| Model | Map | Turns: rule / normal | Window | Fire asked in window: rule / normal | Kills, firing answers in window: rule / normal |
|---|---|---|---|---|---|
| Opus | 1 | 136 / 135 | 135 | 31 / 53 | 19, 27 / 20, 38 |
| Opus | 10 | 149 / 138 | 138 | 25 / 78 | 18, 21 / 20, 62 |
| Opus | 12 | 90 / 141 | 90 | 21 / 43 | 12, 17 / 14, 30 |
| Opus | 13 | 130 / 144 | 130 | 34 / 73 | 16, 30 / 17, 60 |
| Opus | 15 | 149 / 164 | 149 | 35 / 76 | 8, 29 / 19, 70 |
| Opus | 17 | 58 / 47 | 47 | 18 / 17 | 3, 14 / 3, 11 |
| Opus | 20 | 133 / 142 | 133 | 27 / 69 | 12, 25 / 14, 45 |
| Opus | 25 | 72 / 169 | 72 | 17 / 31 | 8, 11 / 10, 29 |
| Opus | 28 | 119 / 135 | 119 | 42 / 38 | 12, 29 / 17, 30 |
| Opus | 29 | 81 / 118 | 81 | 23 / 27 | 9, 17 / 11, 17 |
| Opus | 30 | 106 / 93 | 93 | 28 / 53 | 12, 24 / 11, 38 |
| Opus | 34 | 146 / 133 | 133 | 29 / 84 | 11, 27 / 20, 77 |
| Sol | 1 | 125 / 120 | 120 | 24 / 42 | 19, 23 / 20, 36 |
| Sol | 10 | 120 / 133 | 120 | 30 / 52 | 14, 29 / 18, 42 |
| Sol | 12 | 121 / 150 | 121 | 25 / 58 | 15, 24 / 16, 51 |
| Sol | 13 | 103 / 139 | 103 | 27 / 45 | 13, 24 / 16, 42 |
| Sol | 15 | 64 / 114 | 64 | 18 / 39 | 6, 16 / 9, 32 |
| Sol | 17 | 47 / 89 | 47 | 11 / 25 | 3, 9 / 4, 20 |
| Sol | 20 | 93 / 140 | 93 | 26 / 30 | 12, 23 / 12, 26 |
| Sol | 25 | 79 / 147 | 79 | 16 / 45 | 9, 15 / 11, 37 |
| Sol | 28 | 103 / 75 | 75 | 22 / 34 | 9, 19 / 10, 25 |
| Sol | 29 | 89 / 109 | 89 | 25 / 26 | 12, 21 / 14, 23 |
| Sol | 30 | 129 / 133 | 129 | 34 / 54 | 16, 28 / 17, 44 |
| Sol | 34 | 84 / 95 | 84 | 27 / 55 | 10, 26 / 14, 49 |
| Sonnet | 1 | 122 / 121 | 121 | 31 / 37 | 14, 29 / 20, 35 |
| Sonnet | 10 | 117 / 137 | 117 | 30 / 38 | 15, 30 / 17, 34 |
| Sonnet | 12 | 66 / 53 | 53 | 14 / 22 | 5, 11 / 5, 15 |
| Sonnet | 13 | 83 / 145 | 83 | 22 / 30 | 10, 19 / 12, 28 |
| Sonnet | 15 | 84 / 68 | 68 | 19 / 35 | 6, 19 / 8, 33 |
| Sonnet | 17 | 79 / 54 | 54 | 16 / 24 | 3, 12 / 5, 19 |
| Sonnet | 20 | 89 / 96 | 89 | 36 / 28 | 12, 28 / 12, 19 |
| Sonnet | 25 | 73 / 85 | 73 | 31 / 37 | 10, 29 / 10, 32 |
| Sonnet | 28 | 93 / 51 | 51 | 22 / 26 | 6, 17 / 5, 20 |
| Sonnet | 29 | 47 / 96 | 47 | 8 / 17 | 3, 6 / 5, 13 |
| Sonnet | 30 | 67 / 102 | 67 | 21 / 26 | 7, 21 / 9, 22 |
| Sonnet | 34 | 85 / 105 | 85 | 30 / 61 | 6, 30 / 12, 55 |
| Haiku | 1 | 140 / 134 | 134 | 35 / 48 | 18, 29 / 20, 33 |
| Haiku | 10 | 150 / 171 | 150 | 31 / 26 | 16, 24 / 18, 20 |
| Haiku | 12 | 118 / 74 | 74 | 20 / 31 | 9, 17 / 10, 18 |
| Haiku | 13 | 97 / 155 | 97 | 20 / 23 | 8, 15 / 9, 16 |
| Haiku | 15 | 125 / 89 | 89 | 0 / 37 | 0, 0 / 5, 22 |
| Haiku | 17 | 75 / 90 | 75 | 30 / 27 | 5, 21 / 4, 18 |
| Haiku | 20 | 111 / 118 | 111 | 34 / 35 | 13, 27 / 14, 29 |
| Haiku | 25 | 91 / 71 | 71 | 21 / 22 | 10, 13 / 7, 17 |
| Haiku | 28 | 53 / 58 | 53 | 19 / 20 | 1, 11 / 5, 14 |
| Haiku | 29 | 103 / 114 | 103 | 27 / 30 | 10, 17 / 10, 20 |
| Haiku | 30 | 117 / 87 | 87 | 25 / 22 | 9, 18 / 9, 14 |
| Haiku | 34 | 178 / 164 | 164 | 28 / 55 | 14, 27 / 15, 45 |
| Luna | 1 | 117 / 129 | 117 | 32 / 32 | 14, 30 / 16, 26 |
| Luna | 10 | 144 / 146 | 144 | 25 / 60 | 15, 25 / 16, 52 |
| Luna | 12 | 131 / 164 | 131 | 37 / 38 | 13, 30 / 14, 35 |
| Luna | 13 | 58 / 156 | 58 | 32 / 26 | 8, 26 / 9, 23 |
| Luna | 15 | 57 / 108 | 57 | 26 / 33 | 4, 21 / 6, 27 |
| Luna | 17 | 36 / 51 | 36 | 21 / 17 | 0, 20 / 1, 14 |
| Luna | 20 | 100 / 137 | 100 | 36 / 44 | 11, 28 / 11, 32 |
| Luna | 25 | 85 / 96 | 85 | 32 / 43 | 10, 29 / 10, 35 |
| Luna | 28 | 73 / 81 | 73 | 29 / 35 | 9, 28 / 10, 24 |
| Luna | 29 | 125 / 104 | 104 | 34 / 45 | 12, 29 / 13, 38 |
| Luna | 30 | 48 / 55 | 48 | 21 / 17 | 4, 16 / 4, 13 |
| Luna | 34 | 55 / 161 | 55 | 30 / 32 | 5, 30 / 7, 30 |
| GLM | 1 | 72 / 121 | 72 | 28 / 32 | 9, 18 / 9, 28 |
| GLM | 10 | 65 / 139 | 65 | 16 / 23 | 5, 16 / 7, 22 |
| GLM | 12 | 81 / 95 | 81 | 30 / 33 | 8, 30 / 7, 31 |
| GLM | 13 | 100 / 132 | 100 | 26 / 36 | 6, 19 / 15, 33 |
| GLM | 15 | 109 / 32 | 32 | 4 / 12 | 0, 4 / 2, 9 |
| GLM | 17 | 54 / 50 | 50 | 18 / 22 | 1, 15 / 3, 17 |
| GLM | 20 | 49 / 110 | 49 | 23 / 12 | 4, 20 / 6, 12 |
| GLM | 25 | 38 / 104 | 38 | 15 / 13 | 2, 12 / 3, 13 |
| GLM | 28 | 52 / 51 | 51 | 14 / 20 | 1, 14 / 5, 20 |
| GLM | 29 | 85 / 83 | 83 | 26 / 26 | 6, 20 / 8, 19 |
| GLM | 30 | 92 / 125 | 92 | 29 / 23 | 10, 27 / 11, 20 |
| GLM | 34 | 103 / 39 | 39 | 6 / 12 | 0, 6 / 0, 12 |
| Jev | 1 | 113 / 142 | 113 | 18 / 18 | 12, 17 / 15, 18 |
| Jev | 10 | 117 / 164 | 117 | 15 / 12 | 11, 15 / 11, 12 |
| Jev | 12 | 58 / 50 | 50 | 8 / 3 | 3, 8 / 3, 3 |
| Jev | 13 | 96 / 96 | 96 | 18 / 15 | 8, 18 / 7, 13 |
| Jev | 15 | 125 / 125 | 125 | 0 / 0 | 0, 0 / 0, 0 |
| Jev | 17 | 47 / 51 | 47 | 11 / 8 | 2, 7 / 1, 7 |
| Jev | 20 | 42 / 90 | 42 | 13 / 6 | 3, 10 / 4, 5 |
| Jev | 25 | 95 / 51 | 51 | 4 / 10 | 2, 2 / 5, 8 |
| Jev | 28 | 59 / 51 | 51 | 9 / 7 | 4, 9 / 2, 6 |
| Jev | 29 | 83 / 105 | 83 | 7 / 16 | 4, 7 / 8, 15 |
| Jev | 30 | 102 / 93 | 93 | 9 / 10 | 4, 8 / 8, 9 |
| Jev | 34 | 179 / 153 | 153 | 4 / 7 | 1, 4 / 1, 7 |
