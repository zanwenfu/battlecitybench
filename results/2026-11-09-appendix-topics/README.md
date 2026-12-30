# Appendix topics: team mode, the development of the prompt, play in the new games (9 Nov 2026; free)

The paper's appendix lacked three topics that the study already had results for. This folder holds the one tool that
produces every number the appendix states about them, its output, and the logs of the first single games. Section 4
adds a fourth topic with its own tool: the standing-still rule against each player's own base games. No model was
called and no key was used; the first tool reads result files only, and the second replays logged games on the engine. Everything here is exploratory.

    nice -n 10 python3 results/2026-11-09-appendix-topics/tools/appendix_topics.py      # from the repo root

It writes `outputs/appendix_topics.txt`, `paper/acl/tables/tab_team.tex` and `paper/acl/tables/tab_newgames.tex`.

## 1. Team mode (70 games of two models; outside the paper's Table 2)

Two copies of one player on every map with variation 6, against the same player alone on the same 35 games.
Source: `results/2026-11-04-statistics/outputs/games.json` (`team35`, `common105`) and
`results/2026-11-02-team/team-analysis.jsonl` (the frame-by-frame replay of the 70 games). 95% ranges resample the 35
maps (10,000 draws, seed 0).

| Player | Alone: won, kills | Pair: won, kills (a tank) | Kills, pair minus alone | Frozen by teammate a game | Lives taken |
|---|---|---|---|---|---|
| Haiku | 4/35, 10.34 | 19/35, 16.17 (8.09) | +5.83 (+3.80 to +7.94) | 1.29, in 19 games | 17, in 16 games |
| Jev | 1/35, 5.40 | 3/35, 8.80 (4.40) | +3.40 (+2.06 to +4.77) | 0.40, in 11 games | 21, in 16 games |
| The game's own AI | 13/35, 15.11 | 28/35, 18.86 (9.43) | +3.74 (+2.03 to +5.57) | not replayed | not replayed |

- Wins gained by a second tank: Haiku 15, the game's own AI 15, Jev 2. Haiku's gain minus the game's own AI's gain:
  0.00 wins a game (-0.20 to +0.20; the statistics report, section 4).
- Haiku pair: 8 of its 19 wins had a taken life; within 4 cells of each other on 11% of turns, same half 26%; the tank
  with fewer kills made 36% of the kills; the eagle fell to an enemy twice and to the pair's own bullet once.
- Jev pair: 1 of 3 wins had a taken life; 14% and 21%; 27%; the eagle fell to an enemy 5 times.
- What is claimed: a pair scores more, each tank of a pair scores less than the model alone, and a second tank gives
  the game's own AI as many extra wins as it gives Haiku. What is not claimed: that two copies work together. Only
  Haiku and Jev played team mode.

## 2. The development of the prompt

Sources: `results/2026-11-01/README.md` and `reports/compare-v1.1--v1.2.txt` there (the three versions on maps 1-4 with
variations 3-5; the paired ranges resample the 12 games, not maps), `docs/handoff.md` (the first games and what each
change answered), and the names of the saved logs (section 5 of the tool).

- First version (the DRIVING prompt): Haiku 1 of 12 wins, 12.25 kills a game. Second: Haiku 0 of 12, 11.25; Sonnet 3
  of 12, 13.75. Third (frozen as prompt v1.2): Haiku 6 of 12, 16.25; against the second on the same games +5.00 kills
  a game (+1.75 to +8.50), lives lost 36 to 25. Lives lost while turning in place to shoot: 4, 13 and 1.
- The prompt was frozen on 1 Nov 2026 at 6:32 pm ET, after the third version's 12 games. The confirmation games
  (maps 1-4, variations 6-13) started at 8:50 pm ET, after the freeze; their variations 6-8 at medium effort are base
  games.
- **Games before the freeze: 103, all on maps 1 to 4: Haiku 85, Sonnet 17, Opus 1.** Six batches (12, 12, 12, 12, 10,
  10 games; logs in `results/2026-11-01/logs/`) and 35 single games played through the launcher (26 Haiku turn-mode,
  3 Haiku real-time, 2 Sonnet turn-mode, 3 Sonnet real-time, 1 Opus real-time; logs in
  `logs/first-single-games.tar.xz` here, 35 files, each identical to the log in `runs/`, no key in any).
- **A correction.** The paper said Opus and Sol were not used in the development of the prompt. Opus played one game
  before the freeze: a real-time game on map 1, variation 0, on 31 Oct 2026 about 10:07 pm ET, one of the five first
  real-time games whose lost lives were replayed and after which the text was changed. Sol, Luna, GLM and Jev played
  nothing before the freeze. The paper now says so (Experimental Setup, the appendix and the limits).
- **Starts of base games played before the freeze: 3 of 105**, map 1 with variations 6, 7 and 8, by Haiku only (4, 4
  and 2 games under earlier versions of the text).
- **The 31 maps outside development (my own check, not asked for by a reviewer).** Kills a game in the base games, on
  maps 1-4 and on maps 5-35: Opus 18.50 and 15.32, Sol 17.17 and 15.23, Sonnet 15.33 and 9.91, Haiku 15.58 and 9.76,
  Luna 16.75 and 9.40, GLM 12.50 and 8.17, Jev 6.08 and 4.48, the game's own AI 18.67 and 14.60. The order of the six
  LLMs on the 31 maps is the order on all 35. The four maps are easier for every player and close to the ceiling of 20,
  so the size of each model's gain on them is not compared.
- Later versions (after the freeze, Haiku, 24 base games on 16 maps): frozen 9 wins and the eagle lost once; v1.3a 11
  and 2; v1.3 4 and 9; v1.3b 9 and 5. The 24 comparison games are Haiku's base games themselves (checked: 24 of 24
  identical). Paired statistics: the statistics report, section 3 (after Holm over six comparisons none is clear;
  smallest p = 0.19).
- Higher effort (maps 1-4, variations 6-13, 32 games): Haiku 20 wins against 17 at medium, Sonnet 18 against 11; kills
  +0.9 and +1.4 a game. With four maps no test over maps can give p below 0.125.

## 3. Play in the new games against the base game

The table is copied, not recomputed, from `results/2026-11-09-blind-review-2/opponent-behaviour.md` (written by
`tools/opponent_behaviour.py` there): for each player, the share of answers that ask to fire and the share that ask to
stay in place, in the new game and in the same player's base game on the same map and variation, cut to as many answers
from its start as the new game has. The tool checks that it read 22 rows (7 duel, 3 race, 7 free-for-all, 5 one against
two). The appendix text also uses that file's second comparison (the whole base game) and its output-token counts.

- A new game changes the opponents, the goal and the length of a game at once, so the table shows that play changes
  and by how much, not which of these causes it.
- Staying in place in the duel depends on which base-game answers are compared, so the paper draws no conclusion on
  it.

## 4. Standing still costs a life: each player's own base games as the baseline (my own check; free; exploratory)

    nice -n 10 python3 results/2026-11-09-appendix-topics/tools/still_baseline.py      # from the repo root; about 20 s

No player lost a life to the rule in its 168 games (`results/2026-11-08-new-rules-2`). This asks what that shows for
each player: would the player's own base game on the same map and variation, played exactly as it was, have lost a
life to the rule? The tool replays each of the 84 base games from its logged answers on the engine with the rule on
(3 s, 180 frames). Until the rule first destroys the tank the replay is the base game itself, and the logged frame,
position and score after every turn before that must match. It replays each base game again with the count on and a
limit never reached, to read the count at the start of every turn (every turn matches the log, so the count alone
changes nothing), and replays the 168 games under the rule with their own settings (every turn matches; lives lost to
the rule equal the logs' summaries). It writes `outputs/still_baseline.txt` and `paper/acl/tables/tab_still.tex`.

| Player | Base games in which the rule would have taken a life (of 12) | Longest time without moving, base games (s) | Lives lost to the rule, 24 games under it | Longest time without moving, under the rule (s) |
|---|---|---|---|---|
| Opus | 8 (maps 1, 10, 12, 13, 15, 25, 28, 34) | 22.6 | 0 | 2.5 |
| Sol | 2 (maps 10, 30) | 4.8 | 0 | 1.8 |
| Sonnet | 7 (maps 10, 13, 15, 17, 25, 30, 34) | 11.6 | 0 | 1.9 |
| Haiku | 6 (maps 1, 13, 17, 29, 30, 34) | 6.1 | 0 | 2.4 |
| Luna | 0 | 2.9 | 0 | 1.5 |
| GLM | 1 (map 10) | 3.0 | 0 | 2.0 |
| Jev | 7 (maps 1, 10, 12, 13, 15, 30, 34) | 10.8 | 0 | 1.3 |

- **31 of 84 base games (the six LLMs: 24 of 72) would have lost a life to the rule; none was lost in the 168 games
  under it.** The time without moving is read at the start of each turn.
- **This replaces the paper's "30 of 84".** That count (`results/2026-11-08-q2-adjusted`) took six answers in a row
  whose outcome line says the tank stayed or only turned, which are the answers that choose to stay. The rule's own
  count also counts a tank that drives against something blocking it. The one game that differs is Sonnet's on map 15
  (longest stretch by choice: 5 answers). The tool recomputes the earlier count and checks it against
  `still-games.csv` and `still2-games.csv` there (all 168 rows equal).
- **The limit this exposes.** For Sol, GLM and Luna "no life lost" shows little: their base games already kept to the
  rule or nearly did. Their evidence is the smaller share of answers in place, and Luna's cut (-5.5 points in the
  count-only version) is not clear after Holm over the 49 tests (p = 0.56; GLM 0.051;
  `results/2026-11-08-q2-adjusted/README.md`, section 4). The paper's main text now says so.
- What is not claimed: what a player would have done after losing a life in a base game (only the first life is
  counted, since the game after it is no longer the base game).

## Files

- `tools/appendix_topics.py`: the tool.
- `outputs/appendix_topics.txt`: its output (five sections).
- `logs/first-single-games.tar.xz`: the 35 single games from before the freeze (15 MB unpacked).
- `tools/still_baseline.py`: the replay tool of section 4.
- `outputs/still_baseline.txt`: its output (every player, every map).
