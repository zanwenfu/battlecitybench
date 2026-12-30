# Three search players: what a program that tries moves on a copy of the game can do (2026-11-06)

The author's yes, 2026-11-06: finish the free list. The biggest gap there was the lack of any strong player without a model; every script so far was a hand-written lower bound. No model was called, no key was used and no credit was spent. Everything ran on the Duke cluster: 9,237 games in the end (the first 2,474 took 175 CPU hours; the rest added the curve, the limited-thinking players, the rules-text players and the models' own delays).

**A correction on the name.** I first called one of these "fair" and said it "sees only what's on the screen". Both are wrong (the 6 Nov blind review; I checked the code and it's right). It runs the real engine and the real enemy code as a perfect simulator, and keeps spawn timers and gun cooldowns the text never shows. Only the enemies' current plans and the game's dice are taken away. `search-fair` survives only in file names.

**Turn mode.** On Table 1's maps and seeds, the search without enemy plans, trying 50 answers against 20 random futures and looking 6 answers ahead, scores 15.3 kills and 46 wins. That can't be told from Opus (15.7, 54 wins) or Sol (15.4, 49 wins), but that says little, since more computing keeps helping. It's well above the best hand-written script (11.1, 12 wins). One that also knows the enemies' current plans gets 17.5 kills and 71 wins. One that sees the future wins all 105 games, losing 3 lives in all. So these games can be won at this pace, with hindsight.

**Real time, final (6 Nov evening; every number below comes from `comparison.md`).** Against the tank that never moves, at the same delay, 105 games a cell:

| Player | 0.25 s | 0.5 s | 1 s | 2 s | 4 s | 8 s | 16 s |
|---|---|---|---|---|---|---|---|
| Never-moving tank, kills / game | 9.97 | 10.10 | 10.20 | 10.24 | 10.21 | 9.93 | 8.44 |
| Search that knows the enemies' plans, free thinking, minus tank (added 7 Nov) | **+5.96** | **+6.61** | **+6.05** | +2.00 | -2.08 | -1.51 | **-2.17** |
| Search, no enemy plans, free thinking, minus tank | +2.56 | **+4.36** | +2.10 | -0.41 | -0.81 | -1.87 | +0.23 |
| Search, no enemy plans, limited, minus tank | **-3.44** | -1.25 | +1.57 | -1.97 | -2.63 | -1.54 | -1.53 |
| Aim script (stands, faces the nearest enemy, fires) minus tank | +0.59 | +0.22 | -1.18 | **-2.14** | **-2.00** | **-2.66** | **-1.74** |
| Search, rules text only, limited, minus tank | **-4.43** | **-3.73** | **-3.86** | **-5.51** | **-4.89** | **-4.61** | **-2.81** |
| Careful script minus tank | **-2.49** | **-4.03** | **-4.94** | **-6.13** | **-5.15** | **-4.41** | **-1.69** |

Bold: clear after Holm over that player's seven delays. Since 7 Nov every cell has 105 games (the free search's 2-16 s cells were repeated on variations 7-8, and the plan-knowing search played at every delay, 5 futures and 8 answers ahead as in turn mode: 1,015 more games, all replaying exactly), so the free search's +2.56 at 0.25 s (Holm 0.073) no longer counts as clear.

So from 2 s on, none of the six players in this table clearly has more kills than the tank that never moves and keeps firing, each on 105 games a cell. That includes the search that knows the enemies' plans: +2.00 at 2 s (-0.03 to +4.03, Holm 0.136), below the tank from 4 s on and clearly at 16 s (-2.17). Only the one that sees the future was never played in real time. Below 2 s the two free-thinking searches are clearly above the tank (the plan-knowing one at 0.25, 0.5 and 1 s, the other at 0.5 s); limited thinking at 1 s is +1.57 (-0.23 to +3.33), above on all three variations but not clear. For a model slower than 2 s, being under the tank isn't by itself proof of bad play. But 9 of 11 model settings are also clearly below the aim script, a one-rule player, at the nearest fixed delay (-2.86 to -6.03; Opus at medium +0.06 and Luna at medium -2.74 are not clear; the aim script wasn't played on the models' own delays).

Held to each model's own delays, answer by answer, over the eleven model settings: models 4.14 kills; rules-text search 4.53 limited, 5.55 free; search without enemy plans 6.59 limited, 8.15 free. Nine of the eleven can't be told from the rules-text search with limited thinking, which isn't equality (90% ranges reach 1.1 to 3.1 kills on a level of about 4.5); GLM and Luna at low effort are clearly below it, none clearly above. Seven of the eleven are clearly below the limited search without enemy plans (Opus, Sol and Luna at medium, and Jev, are not). In turn mode Opus and Sol lead the rules-text search by about 3 kills. In real time, against the limited search on their own delays, Sol's lead is clearly gone (-0.43; change -3.20, -4.93 to -1.50); Opus's is about halved and can't be told from either zero or its turn-mode size (+1.54, -0.37 to +3.37; change -1.47, -3.63 to +0.70). Seconds an answer show no clear link with kills (rank correlation +0.07 over eleven settings; only about 0.62 or more would be clear). The earlier reading, that real time is "mostly what delay does to any player that moves", leaned on a weak script and is withdrawn: `research_notes/claims_2026-11-05.md`, claim 4.

## The players

All three give the same kind of answer as a model (a move, whether to fire, how far to drive; 50 choices) at the same pace: one answer per 30 frames in turn mode. They read the game state directly, not the text. A deep copy of the whole game lets them try answers on the side.

| Player | What it knows | How it chooses | Locked setting | CPU an answer on the test games |
|---|---|---|---|---|
| **Sees the future** | Everything, including the random stream | Beam search on exact copies, so its predictions are exact | width 30 | 1.2 s |
| **Knows the enemies' plans** | The real enemy brains, with their hidden routes; its own random futures | Scores each answer on random futures, then plays on with a simple hunting policy | 5 futures, 8 answers ahead | 1.1 s |
| **No enemy plans** (`search-fair` in file names) | The real enemy code, spawn timers, gun cooldowns and sub-cell brick state. Each enemy brain is replaced by a new one in the copy, so current routes are gone | Same | 20 futures, 6 answers ahead | 3.6 s |

The scoring is one formula with hand-set weights: 1000 a kill, -400 a life, +60 a level, -6 a cell to the nearest enemy, a penalty for an enemy within 10 cells of the eagle, and ±20000 at a game's end (`tools/game.ts`).

**None of them is fair to a model.** They have the engine as a perfect simulator, 180,000 simulated frames an answer for the one above, and thinking that costs no game time. They're also limited to 50 answers, where a model can give more. Its 3.6 s of CPU an answer is about the same as the models' answer times (Opus 6.0 s, Sol 3.4 s), which is an analogy between a CPU core and a remote service, not a claim of equal computing. Its fresh brains make every enemy replan at once, where real enemies keep their goal, so it may under-predict attacks already under way; that could be why it loses the eagle so often, though that wasn't checked.

## Practice and test were kept apart

Settings were chosen only on variations 1-3 (105 practice games a setting, 14 settings, plus 3 real-time practice sets and 3 small first trials). Then each locked player played the test games once: Table 1's 105 games (variations 6-8), with the search without plans also on 210 games nothing had seen (variations 20-25, where the careful script has 11.10 kills, 30 wins, eagle lost 42). `comparison.md` lists every setting tried and its result. A 50-future run came after the lock, as a curve point only. **The separation is by seed, not by map:** practice and test use the same 35 maps. "Tuning" was mostly picking the most computing tried.

Before the lock, I saw 16.6 kills from a player I took for fair. It was reading the enemies' hidden plans. With a new brain in the copy, the same setting fell to 11.2 kills. That player became "knows the enemies' plans".

## Results

### Turn mode: Table 1's 105 games

| Player | Kills / game (95% by map) | Wins | Eagle lost | Lives lost / game |
|---|---|---|---|---|
| Sees the future | 20.0 | 105 | 0 | 0.03 |
| Knows the enemies' plans | 17.5 (16.2-18.5) | 71 | 16 | 1.32 |
| Opus | 15.7 (14.3-17.0) | 54 | 5 | 2.04 |
| Sol | 15.4 (14.2-16.7) | 49 | 5 | 2.09 |
| **No enemy plans** | **15.3 (13.7-16.8)** | **46** | **32** | **1.69** |
| Built-in AI, every frame | 15.1 (13.9-16.2) | 41 | 11 | 2.27 |
| Careful script | 11.1 (9.7-12.4) | 12 | 20 | 2.57 |

- **Opus and Sol against it:** kills +0.36 (-0.62 to +1.55) and +0.12 (-1.16 to +1.46); wins a game +0.08 and +0.03. Neither can be told from zero. That isn't equality, and it's set by the computing given.
- **They get there differently.** Opus and Sol lose the eagle far less: 5 against 32 of 105 (p 0.0001 and under). The search loses fewer lives. Raising its guard weight on practice games changed little (31 against 35), so its eagle losses may be a weakness of the scoring formula or of looking only 6 answers ahead; that wasn't investigated further.
- **The middle tier and Jev are 4.8-10.7 kills below it,** each p under 0.0001.
- **Fresh games agree.** On 210 unseen games it has 15.01 kills, 90 wins, eagle lost 49, against the careful script's 11.10, 30, 42: +3.91 kills (+2.72 to +5.18), +0.286 wins a game (+0.200 to +0.376), both p under 0.0001.
- **Maps 5-35** (the prompt was developed on maps 1-4): the search 14.7, Opus 15.3, Sol 15.2.
- **Hard maps are shared.** Rank correlation of kills by map: the search with Opus +0.73, with Sol +0.50, with the careful script +0.64. The future-seeing search has none (-0.24 to -0.08), which is expected, since it gets nearly 20 everywhere.
- **It's a scale.** On practice games, more futures keep helping: 3 futures 11.2 kills, 5 futures 11.8, 12 futures 13.7, 20 futures (6 ahead) 14.0, 50 futures (6 ahead) 15.8. Where a model sits is a point on that scale, not a level with search in general. On the test games: 14.22 kills at 100 futures for the rules-text search (20 futures 12.68, 50 futures 13.53).

### Real time: the same 35 games as Table 6, every map x variation 6

The first run, kept for the record. The summary at the top, with three variations and limited thinking, replaces its reading. Thinking here is free.

| Delay on each answer | 0.25 s | 0.5 s | 1 s | 2 s | 4 s | 8 s | 16 s |
|---|---|---|---|---|---|---|---|
| The search, kills / game | 12.54 | 15.11 | 12.86 | 9.83 | 8.06 | 7.66 | 8.63 |
| The search, wins of 35 | 10 | 16 | 8 | 2 | 1 | 3 | 1 |
| The search, eagle lost of 35 | 15 | 7 | 10 | 12 | 19 | 17 | 25 |
| Never-moving tank, kills / game | 9.86 | 9.49 | 10.14 | 10.80 | 10.40 | 10.20 | 8.37 |
| Careful script, kills / game | 7.31 | 6.54 | 4.89 | 4.06 | 5.66 | 5.63 | 5.97 |
| Search minus tank, 95% by map | +0.3 to +5.1 | +3.0 to +8.2 | +0.5 to +5.0 | -3.3 to +1.3 | -4.3 to -0.4 | -4.3 to -0.7 | -1.3 to +1.8 |
| Holm p over these seven | 0.12 | 0.002 | 0.12 | 0.87 | 0.12 | 0.064 | 0.87 |
| Its CPU an answer, times the delay | 16.6 | 8.3 | 3.8 | 4.3 | 4.2 | 3.8 | 3.0 |

(The search has 15.09 kills and 14 wins in turn mode on these 35 games.)

- **Delay costs a planner too.** Even knowing its delay exactly, the search falls about 5-7.5 kills at 2 s or more, to about the tank's level. So a model that takes 2 s or more being below the never-moving tank isn't evidence by itself that it plays badly in real time. The tank is simply very hard to beat from there.
- **Short delays may not have to hurt as much.** At 0.5 s the search is firmly above the tank. At 0.25 s and 1 s it's above too, but that doesn't survive correction. All of this uses 4-17 times the thinking those delays allow; with thinking limited to the delay, it is level at 0.5 s and 1 s and below at 0.25 s (top of this file).
- **Delay doesn't force the models' fall.** All seven are below the tank at about their own delay by 3.9-8.5 kills, each firm after correction: staying put keeps about 10 kills at any delay.
- **The curve isn't smooth.** 0.25 s scores below 0.5 s. The settings were chosen at the 30-frame pace, so 0.25 s may be a poor fit; it isn't a real gain from waiting.

Against the nearest fixed delay, thinking free (the runs on each model's own delays, with limited and free thinking, are in `comparison.md` and replace this table's reading):

| Model and effort | Seconds an answer | Search's delay | Model's kills | Search's kills | Difference (95% by map) | Holm p |
|---|---|---|---|---|---|---|
| Opus, medium | 7.5 | 8 s | 6.17 | 7.66 | -1.49 (-4.06 to +1.00) | 0.28 |
| Sol, medium | 3.8 | 4 s | 3.74 | 8.06 | -4.31 (-5.86 to -2.83) | under 0.001 |
| Luna, medium | 15.5 | 16 s | 4.43 | 8.63 | -4.20 (-6.34 to -1.94) | 0.002 |
| Haiku, medium | 3.4 | 4 s | 3.17 | 8.06 | -4.89 (-6.60 to -3.26) | under 0.001 |
| Sonnet, medium | 1.7 | 2 s | 5.06 | 9.83 | -4.77 (-6.29 to -3.20) | under 0.001 |
| GLM 5, none set | 1.6 | 2 s | 2.26 | 9.83 | -7.57 (-9.46 to -5.77) | under 0.001 |
| Jev, none | 0.2 | 0.25 s | 5.43 | 12.54 | -7.11 (-9.14 to -5.03) | under 0.001 |
| Opus, low | 2.3 | 2 s | 4.23 | 9.83 | -5.60 (-7.29 to -3.91) | under 0.001 |
| Sol, low | 3.1 | 4 s | 4.74 | 8.06 | -3.31 (-5.06 to -1.63) | 0.002 |
| Luna, low | 3.5 | 4 s | 2.74 | 8.06 | -5.31 (-6.83 to -3.83) | under 0.001 |
| Haiku, low | 1.1 | 1 s | 3.54 | 12.86 | -9.31 (-11.46 to -7.14) | under 0.001 |

**The fall from turn mode depends on the scale, so it isn't a finding.** I first wrote that most models fall about what delay costs anyone. That holds only in kills: five of seven can't be told from the search's fall. As a share of their own kills, Sol (0.45 of the search's share kept, 0.33-0.58), GLM (0.42, 0.28-0.61), Haiku (0.57, 0.39-0.80) and Sonnet (0.75, 0.58-0.97) keep less. The search's fall also has a floor, from standing and firing. Turn-mode rank barely predicts real-time rank: rank correlation +0.27 across the seven. `comparison.md` has both scales.

### The answer judge

Exploratory, and it doesn't work as a measure: `judge/answer_judge.md`. It isn't quoted as a finding.

## Checks

- **Exact copies.** Stepping a game through a copy at every step gives the same game as stepping it directly: 0 of 60 steps differ. After side trips on copies, only id numbers differ, and those are only used as keys (`tools/probe.ts`, `tools/probe2.ts`).
- **The check can fail.** The same probe finds a difference when the copy is broken on purpose.
- **Every game went through the normal harness.** Each search's answers were played in the normal environment and logged in the normal format, and read by the normal replay check: 9,237 games, 0 problems. Every game ended exactly as the search predicted: same result, kills, lives and turns.
- **Same code.** Rebuilding the bundle from `tools/` with the engine at the code version that played (b52a08c) gives the file that played the later sets, byte for byte (md5 d9f19170dfc4f2ef1edae023d78f9ea3; rebuilt 6 Nov evening). The first test games used an earlier build (37798afe33ca64d391c49317bccff893), whose answers the later builds reproduce (`comparison.md`, code checks: 15.25 kills on all of them, 8 of 8 games).
- **Whole-state replay.** All 9,237 games reproduce the whole game state, identically on two machines, with 1,050,035 steps hashed: 0 different, 0 errors, 0 differences from a logged checkpoint (`replay/compare-search56.md`; `replay/compare.md` is the first 2,474; the tool and its broken-on-purpose check are in `results/2026-11-05-replay-full`). With the 4,664 earlier games, that's 13,901 in all.
- **Tables.** Each search row in `results/paper/tables.md` was built by the normal table builder, from these archives.

## What this doesn't show

- **That models think like a search, or that the top models are "as good as" search in general.** The scores are level at one setting, and more computing helps the search.
- **That this is the best such player.** The weights were set by hand and only lightly tried. It is a lower bound, like every other reference here.
- **That a human could do the same.** Nobody has played through this interface.
- **That real-time games match exactly.** The search's real-time games ran on a game clock, and its thinking rate (50,000 simulated frames a second of delay) is what one cluster core delivers, an analogy to a model's thinking and no more. On the models' own delays it isn't told the next delay, as a model isn't. The scripts' games ran on the wall clock; both scripts repeat almost exactly.
- **Why the top models protect the eagle better,** or why the search loses it.
- **Repeatability of any model.** It says nothing about re-running a model.

## Files

- `comparison.md`: everything above and more, made by `tools/compare.py` from the per-game files.
- `per-game/`: one line a game for each set. `tune-*` and `t-*` are the practice games, the others the test games. `careful-fresh.jsonl` is the careful script on the 210 fresh games (from the why-top-models work).
- `logs/`, `plans/`, `sweeps/`, `validation.json`: the game logs, the search's answers and settings, and the manifests, in the usual form.
- `tools/`: the game copy (`clone.ts`, `clonable_random.ts`, `build.mjs`), the players (`game.ts`, `search.ts`), the harness link (`plans_to_logs.py`), `package.py`, `compare.py`, the judge (`regret.ts`, `regret_all.py`, `judge_report.py`).
- `jobs/`: the exact cluster jobs.
- `replay/`: the two whole-state runs and their comparison.
- `judge/`: the answer judge's per-game file and its report.

## Reproducing

```
node tools/build.mjs env tools/search.ts search.mjs                   # needs env/node_modules
sbatch jobs/search.sbatch search-fair fair 1-35 6-8 k=20 h=6 blind=1  # no keys anywhere; paths are at the top of the job
sbatch jobs/search.sbatch search-plans fair 1-35 6-8 k=5 h=8
sbatch jobs/search.sbatch search-ahead ahead 1-35 6-8 width=30
sbatch jobs/search.sbatch search-fair-delay-60 fair 1-35 6 k=20 h=6 blind=1 delay=60   # also 15, 30, 120, 240, 480, 960
# The later sets: jobs/driver.sbatch and jobs/search2-7.sbatch; jobs/pack-all.txt lists every set; the engine for them is the code at b52a08c
python results/2026-11-06-search-players/tools/compare.py results/2026-11-06-search-players/comparison.md
```

The search's random futures come from a seed built from the map and variation, so the same settings give the same games.
