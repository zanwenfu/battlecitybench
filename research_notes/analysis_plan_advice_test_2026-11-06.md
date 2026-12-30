# Analysis plan for the real-time advice test, written before any game (2026-11-06)

**The author's yes (6 Nov) covers the wording of the changed prompt only.** Each paid batch below still needs its own yes.

Rewritten on 6 Nov, before any game, after an independent review and a frame-by-frame replay of the past games (`results/2026-11-06-advice-test/true-play`, `what-if`).

## 1. The question

In real time, does the locked prompt's advice against standing still and against firing without a target lower the models' scores? The author's reason for tuning the prompt was that "any bad performance is not because of our prompt". All seven models score below a tank that stands and fires, and these lines speak against doing that. They were written for turn mode on 31 Oct and have never been tested in real time.

## 2. What the past games already say (free, exploratory)

Replaying all 385 model games frame by frame, as a check on what the test can change:

- **Moving.** Tanks really move only 5-27% of the game, except Jev (54%), because a drive order soon runs out and the tank waits for the next answer. Order counts said 32-89%, which was wrong as a measure of driving. So there's little room for "don't stand still" to matter by frames. It may still change where they stand: Sol, GLM and Jev average 6-7 cells from the start, the others 2-3.
- **Firing.** The gun is off for 62% of Haiku's game, 40% of Sonnet's, 53% of GLM's, 83% of Jev's, and 14-17% of Opus's, Sol's and Luna's. So rule 5 has room for Haiku and little for Luna and Sol.
- **Same answers, changed by rule.** Gun on: Haiku +3.51 kills, Sonnet +2.40; Opus, Sol, Luna, GLM and Jev no clear change. No driving: no clear gain for any model, and Jev falls. These replays keep orders written for a different game, so they only price the habits.

**Predictions, written before any game:** under no advice, Haiku's gun is off less and it gets more kills; Sol ends up closer to the start; Luna changes little. Across models, the pooled change in kills is small.

## 3. The two versions

Real time, one player. Everything else is the same, including every hint.

- **Current:** locked v1.2, the text Table 6's games read.
- **No advice (`1.2-noadvice`):** three lines changed; nothing added.

| Line | Current | No advice |
|---|---|---|
| Opening of HOW TO PLAY WELL | ...reach the eagle, so play like a hunter who never forgets the base. | ...reach the eagle. |
| Rule 2 | 2. Hunt; don't wait. The stage is won only when all 20 enemies are destroyed before the time limit, and every enemy left alive will sooner or later go for the eagle. Standing still until an enemy happens to line up with you wastes the stage. Go to a spot from which your first hit is an enemy (WHERE TO SHOOT FROM lists the nearest ones) and fire. | 2. Destroy them all. The stage is won only when all 20 enemies are destroyed before the time limit, and every enemy left alive will sooner or later go for the eagle. WHERE TO SHOOT FROM lists the nearest spots from which your first hit is an enemy. |
| Rule 5 | 5. Keep your gun ready. You have one bullet at a time (two with 2 stars). Fire when your first hit is an enemy, or a brick in your way. A shot at a far wall or the map edge keeps your gun busy until it lands, often just when an enemy steps into your line. | 5. Your gun. You have one bullet at a time (two with 2 stars), and a bullet in flight keeps your gun busy until it lands. |

Not changed on purpose: rule 3 (attack from the side) and the hints. The hints stay by the author's decision. Removing the whole strategy section would be a different test.

## 4. Games

- **Models:** Haiku and Luna first, at medium effort with Table 6's other settings. Sol only after reading them, with its own yes. Sol would stand in for the top tier at a fraction of Opus's cost; Opus isn't played, and the paper says so.
- **Maps:** all 35 x variation 6, Table 6's games, each played once under each version: 70 games a model.
- **Map split, fixed:** the sample plays maps 1 and 15, and those games count. The rest: odd maps and even maps.
- **Balance:** each batch has two rounds. Round 1: current on one set of maps and no advice on the other, at once. Round 2: the other way round. So each model plays about 35 games at once at most, as in Table 6, the two versions share the same moment and load, and neither always goes first on a map.
- **Caching:** Luna and Sol have their rules cached, as in Table 6b, which Table 6 didn't. It applies to both versions, so the comparison is fair; the repeat in section 7 carries that caveat.
- **A game with no result** (error, stopped, spend limit, or unusable answers): replayed once under a new batch name with the same settings, and listed. Nothing is dropped silently, and a finished game is never replaced.

## 5. Batches

| Batch | Games | Projected | Emergency stop | Who pays |
|---|---|---|---|---|
| 1. Sample: Haiku and Luna, maps 1 and 15, both versions | 8 | about $0.10 | $0.80 | Haiku: Anthropic API, project key. Luna: AWS credits |
| 2. Haiku and Luna, the other 33 maps, both versions | 132 | about $0.80 | $2.80 | As above |
| 3. Sol, all 35 maps, both versions; only if 1 and 2 justify it, own yes | 70 | about $3-4 | $8 | AWS credits |

Each model's batch is four sweeps, and the stop applies per sweep. Every game plays to its end unless the stop fires.

## 6. Measures, fixed now

**Main:** kills per game, no advice minus current, pooled over the models played with equal weight, paired by map. 95% range by resampling maps (10,000 resamples, seed 0) and an exact sign-flip test on per-map sums.

**Per model:** the same, with Holm over the models played.

**Did the edit change behaviour?** From replaying each log frame by frame, pooled over models, paired by map:
- **Gun:** the share of the game under no fire order falls by at least 5 points, with the 95% range below 0.
- **Position:** mean cells from the start falls by at least 0.5, with the 95% range below 0.

Behaviour moved if either holds. Moving in the other direction doesn't count. Also reported per model, without a test: moving, still with the gun on, still with the gun off, shots a minute.

**Secondary, exploratory, no test claimed:** wins, eagle lost, lives lost, game seconds, seconds an answer, answers a game, cost a game.

## 7. How the result will be read, fixed now

| Pooled 95% range for kills | Behaviour moved? | Reading |
|---|---|---|
| All above 0 | Yes | The advice hurt. Keep the locked results and report both. A follow-up on Haiku and Luna, under $1 with its own yes, to see which edit mattered |
| All above 0 | No | Can't tell: the rise can't be put down to the advice |
| All below 0 | Either | The advice helped: removing it clearly lowered kills |
| Includes 0, upper end below +2 | Yes | The advice isn't a main cause of the gap to the tank. +2 is about half the smallest gap (3.9), though on these models' 3.8 kills it would still be a large rise |
| Includes 0, upper end +2 or more | Yes | Can't tell |
| Includes 0 | No | The edit didn't take: the kills say nothing about the advice |

Pooling covers only the models played. If Sol isn't played, the reading covers Haiku and Luna and says so. Hiding is a known risk: an early prompt that said to stay out of lines of fire made Haiku hide. About 2-3 kills can be detected for one model and about 1.4 pooled over three, from Tables 6 and 6b, so small effects can be missed.

**A first repeat of model games (no extra cost):** the current version repeats Table 6's games on the same maps, so it gives the first numbers on how much a model's real-time score moves when replayed: mean difference and map-by-map agreement of kills. It's only partial: a different day, rules cached for Luna and Sol, and Haiku on a different account's key. It doesn't replace the repeat run.

## 8. What it doesn't test

Rule 3, the hints, other wording, other models, turn mode, or whether models could ever beat the tank. It says nothing about why any single model plays as it does.

## 9. Checks before money

1. Tests: the changed text differs from v1.2 only in those three lines; a change to v1.2's text stops the build; the locked prompt is unchanged; a game logs its version and replays. Full suite on the cluster.
2. The current version's text matches the text of all Table 6 games checked (Opus, Sol, Luna and Haiku, 35 of 35 each).
3. A free dry run of the whole design on the cluster, with no key: the job script, the text and version check, the replay check and this plan's analysis tool. The check must find the versions when swapped on purpose. A rerun of a batch must be refused, and missing games must fail the check.
4. An independent review of the plan, job and tools, done on 6 Nov; every finding fixed or written here.
5. The first paid batch is a small sample, read by hand: prompts, plans, cache reads and answer times.

## 10. Changes

Any change after the first game is written here, with its date and reason.
