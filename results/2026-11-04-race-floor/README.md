# The power-up race against scripted players (2026-11-04)

Author's yes, 2026-11-04 ~5:45 pm ET ("2. yes"): a free check of what the race measures, by playing scripts that use only
the race's text on the same games the models played. No model was called and nothing was paid; every game ran on the
laptop under `nice`.

## The games

The race games of Table V4 (`results/paper/versus_tables.md`; archives `race-mirrored` and `race-mirrored-variation-7`
in `results/2026-11-03-versus/`): maps 1, 3, 4, 8, 12, 15, 22 and 34, variations 6 and 7, turn mode, one answer per
30 frames, 60 s, prompt collect-2, a hit sends the tank back to its start, the mirrored versus rules without fair
pickups (fair pickups came the next day, so a power-up both tanks touch in the same frame still goes to P1, as in the
models' games). The race text is unchanged since those games (code 3a2eb34): the commits since then touch only the duel
prompt and the fair-pickups option.

- **Text-following script** (`tools/play_race_floor.py`): drives the first drive of the route to the power-up RIGHT
  NOW names (the soonest one it gets to first, else its best other one), else of the route to the waiting spot, firing
  on FIRING drives; else stands still. It is the race text test's player (python/tests/test_versus.py), except that a
  route drive given as "0.0 cells" is driven as 0.1 cells, since a drive needs cells > 0.
- **Random moves:** run.py's RandomPlayer, seeded per game and side.

64 games: the script against itself (16, one a map and variation), the script against random moves from both sides
(32), random moves against itself (16).

## Results (`comparison.md`, from `tools/compare.py`)

Points are power-ups taken in the 60 s (a mirrored pair every 5 s, so two players who split every pair get about 12
each).

| Player | Against | Games | Points a game | Opponent's | Won-drawn-lost |
|---|---|---|---|---|---|
| Text-following script | itself | 16 | 11.9 | 11.9 | 1 decided, 15 drawn |
| Claude Haiku 5.5 | gpt-6-luna | 32 | 11.8 | 11.8 | 7-21-4 |
| Claude Haiku 5.5 | itself (variation 6) | 8 | 11.9 | 11.9 | 5 decided, 3 drawn |
| gpt-6-luna | itself (variation 6) | 8 | 11.8 | 11.8 | 6 decided, 2 drawn |
| Text-following script | random moves | 32 | 19.1 | 1.5 | 32-0-0 |
| Claude Haiku 5.5 | Jev | 32 | 14.9 | 6.8 | 25-7-0 |
| gpt-6-luna | Jev | 32 | 15.5 | 6.8 | 27-4-1 |
| Random moves | itself | 16 | 2.8 | 2.8 | 14 decided, 2 drawn |

What it shows:
- **Two copies of the script score what two good models score:** 11.9 points each against 11.8 for Haiku against
  gpt-6-luna, and the same against themselves. Both are at the ceiling of an even split: whoever follows the text takes
  the nearer power-up of every pair, and so does the other. Between two players who follow the text well, the race has
  almost nothing left to separate (the script's own games are 15 of 16 draws).
- **The race separates players who follow the text from those who don't:** Jev (6.8 points against the models) and
  random moves (1.5 against the script).
- **Between two text followers the race shows no play beyond the text.** The models against the script (below) test
  whether a model can beat it. Opus, gpt-6.1-sol, Sonnet and GLM 5 have not played the race.

## The models against the script (paid, 2026-11-04 evening)

Author's yes ("2. yes you can run the race against the script"). Haiku 5.5 and gpt-6-luna each played the text-following
script on the same 16 maps-and-variations, from both sides: 64 games, on the Duke cluster with code 3a2eb34 (code22),
the code the models' race games were played with; the rules text and the first turn's text were checked identical to a
logged model game. Haiku billed Taste's Anthropic organization ($1.58), gpt-6-luna the AWS credits ($2.44): $4.02 in
all against a projection of $4.49 (sample $0.28 of $0.26, then 60 games $3.74 of $4.23; emergency stops at twice each,
not reached). Batches: a free dry run of 8 games on a cluster node, a 4-game sample (map 15, variation 6), read, then
the other 60 at once (30 gpt-6-luna seats, Taste told before and after; 0 retried requests). Every game played to its
end, 0 unusable answers, every log replays exactly (on the cluster and again on the laptop with today's code).

| Model | Against the script, 32 games | Points a game | Script's points | Times it sent the script back | Times sent back itself |
|---|---|---|---|---|---|
| Claude Haiku 5.5 | won 10, drew 20, lost 2 | 12.1 | 11.6 | 41 | 0 |
| gpt-6-luna | won 14, drew 14, lost 4 | 12.4 | 11.4 | 47 | 0 |

By map (both variations and sides added, model minus script): Haiku ahead on 5 of 8 maps, level on 2, behind on 1
(exact sign-flip test on the 8 map margins p = 0.125); gpt-6-luna ahead on 6, level on 1, behind on 1 (p = 0.062).

What it shows:
- **Both models beat the script, by a small margin:** +0.5 and +1.0 points a game, about 4% and 8%.
- **The margin comes from shooting:** the models sent the script back to its start 41 and 47 times; the script, which
  never aims at the opponent, never sent them back. 8 of Haiku's 10 wins and 12 of gpt-6-luna's 14 came in games where
  they hit it.
- **That may still be the hints at work:** the race text also says when a model has a clear shot at the opponent and
  what a hit would cost in turns, and this script ignores those lines. The fair floor is a script that also takes the
  shots the text offers (free to build and play against this one).
- Against the script the models score 12.1-12.4, close to what they score against each other (11.8): the race still
  leaves little room between good players.

## The shooting script (free, 2026-11-04 evening)

Author's yes ("yes to both"): the text-following script, but it first takes the shot RIGHT NOW offers ("You have a clear
shot at the opponent: fire" or "face D and fire") unless the opponent has a shield (`tools/play_race_floor.py`, set
`shooter`). It played the text-following script from both sides on the same 16 maps-and-variations (32 games) and itself
(16), on the laptop; every log replays exactly (`validation.json`, "shooter").

| Against the text-following script, 32 games | Won-drawn-lost | Points a game | Text script's | Sent it back | Maps ahead / level / behind (of 8) |
|---|---|---|---|---|---|
| Shooting script | 5-27-0 | 12.2 | 11.7 | 28 | 2 / 6 / 0 |
| Claude Haiku 5.5 | 10-20-2 | 12.1 | 11.6 | 41 | 5 / 2 / 1 |
| gpt-6-luna | 14-14-4 | 12.4 | 11.4 | 47 | 6 / 1 / 1 |

Margin over the text-following script, points a game: shooting script +0.44, Haiku +0.47, gpt-6-luna +0.97.

What it shows:
- **Haiku's points edge is what following the shooting hint gives** (+0.47 against +0.44), though Haiku wins and loses
  more games and gains on more maps (5 against 2): it plays differently, not better on points.
- **gpt-6-luna gains about twice as much,** on 6 of 8 maps: the one sign so far of race play beyond the hints. It is
  small (about 0.5 points a game over the shooting script) and rests on 8 maps (map-level sign-flip p 0.062 against the
  text-following script).
- Two shooting scripts score only 9.1 each (all 16 drawn): shooting each other costs both of them power-ups.

## Checks

- Every log replays exactly in the engine (`validation.json`: 64 games, 0 problems), and the per-game file matches the
  logs one to one.
- Small run first: two games on map 15, read turn by turn (the script drives the routes the text gives and fires on
  FIRING drives) before the 64.
- The models' numbers here are recomputed from their archived logs and agree with Table V4 (Haiku 13.4, gpt-6-luna 13.6,
  Jev 6.8 points a game against other models).

## Files

- `per-game/race-floor.jsonl`: the scripted games, one line per game (map, variation, players, result, power-ups each,
  game seconds, answers, log).
- `per-game/race-vs-script.jsonl`: the models against the script (also times each was sent back, and cost).
- `per-game/race-shooter.jsonl`, `logs/race-shooter.tar.xz`: the shooting script's 48 games (no prompts).
- `logs/race-floor.tar.xz`: the 64 scripted logs (no prompts; actions replay exactly); `logs/race-vs-script.tar.xz`:
  the 64 model logs, with prompts; `sweeps/racevs-*.json`: their manifests; `validation.json` (scripted games);
  `comparison.md`.
- `tools/play_race_floor.py`, `tools/race_vs_script.py`, `tools/compare.py`; `jobs/`: the cluster job script, the
  players file and the job logs.

## Reproducing

```bash
python results/2026-11-04-race-floor/tools/play_race_floor.py $PWD/python RUNS OUT.jsonl 6   # about 25 s
python results/2026-11-04-race-floor/tools/play_race_floor.py $PWD/python RUNS OUT.jsonl 6 shooter   # the shooting script
python results/2026-11-04-race-floor/tools/compare.py                                        # reads per-game/ and the archived model logs
# the paid games (cluster): sbatch jobs/racevs.sbatch sample 15 6 4 0.26; then full 1,3-4,8,12,15,22,34 6-7 60 4.23 --skip 15:6
```
