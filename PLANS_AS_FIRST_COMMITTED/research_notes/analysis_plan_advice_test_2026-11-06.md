# Analysis plan for the real-time advice test, written before any game (2026-11-06)

**The author's yes (6 Nov) covers the wording of the changed prompt only.** Each paid batch below still needs its own yes.

## 1. The question

In real time, does the locked prompt's advice against standing still and against firing without a target lower the models' scores? The author's reason for tuning the prompt was that "any bad performance is not because of our prompt". All seven models score below a tank that stands and fires, and these lines tell them not to do that. They were written for turn mode on 31 Oct and have never been tested in real time.

## 2. The two versions

Real time, one player. Everything else is the same, including every hint.

- **Current:** locked v1.2, the text Table 6's games read.
- **No advice (`1.2-noadvice`):** three lines changed; nothing added.

| Line | Current | No advice |
|---|---|---|
| Opening of HOW TO PLAY WELL | ...reach the eagle, so play like a hunter who never forgets the base. | ...reach the eagle. |
| Rule 2 | 2. Hunt; don't wait. The stage is won only when all 20 enemies are destroyed before the time limit, and every enemy left alive will sooner or later go for the eagle. Standing still until an enemy happens to line up with you wastes the stage. Go to a spot from which your first hit is an enemy (WHERE TO SHOOT FROM lists the nearest ones) and fire. | 2. Destroy them all. The stage is won only when all 20 enemies are destroyed before the time limit, and every enemy left alive will sooner or later go for the eagle. WHERE TO SHOOT FROM lists the nearest spots from which your first hit is an enemy. |
| Rule 5 | 5. Keep your gun ready. You have one bullet at a time (two with 2 stars). Fire when your first hit is an enemy, or a brick in your way. A shot at a far wall or the map edge keeps your gun busy until it lands, often just when an enemy steps into your line. | 5. Your gun. You have one bullet at a time (two with 2 stars), and a bullet in flight keeps your gun busy until it lands. |

Not changed on purpose: rule 3 (attack from the side) and the hints. The hints stay by the author's decision. Removing the whole strategy section would be a different test.

## 3. Games

- **Models:** Haiku, Luna and Sol at medium effort, with Table 6's other settings. Sol stands in for the top tier at a fraction of Opus's cost; Opus isn't played, and the paper says so.
- **Maps:** all 35 x variation 6, Table 6's games, each played once under each version: 210 games.
- **Balance:** each model plays two rounds. Round 1: current on one half of the maps and no advice on the other half, at once. Round 2: the other way round. So each round is about 35 games at once, as in Table 6, the two versions share the same moment and load, and neither always goes first on a map.
- **Caching:** Sol and Luna have their rules cached, as in Table 6b, which Table 6 didn't. It applies to both versions, so the comparison is fair; the repeat against Table 6 in section 6 carries that caveat.

## 4. Measures, fixed now

**Main:** kills per game, no advice minus current, pooled over the three models with equal weight, paired by map. 95% range by resampling maps (10,000 resamples, seed 0) and an exact sign-flip test on per-map sums.

**Per model:** the same, with Holm over the three.

**Did the edit change behaviour?** Share of frames after the first answer under an order that stands and fires, stands without firing, drives and fires, or drives without firing; share under any fire order. This decides whether a null means anything.

**Secondary:** wins, eagle lost, lives lost, seconds an answer, answers a game, cost a game. Exploratory, with no test claimed.

## 5. How the result will be read, fixed now

| Result on the main measure | Reading |
|---|---|
| Upper end of the pooled 95% range is below +2 kills, and behaviour moved | The advice isn't a main cause of real-time scores. +2 is about half the smallest gap to the tank (3.9) |
| Lower end of the pooled 95% range is above 0 | The advice hurt. Keep the locked results and report both. Then a follow-up on Haiku and Luna, under $1, with its own yes, to see which edit mattered |
| Upper end is +2 or more, and lower end is 0 or below | Can't tell. Say so |
| Behaviour didn't move | The edit didn't take, so the kills say nothing about the advice |

A lower score under no advice would mean the advice helped. Hiding is the known risk: an early prompt that said to stay out of lines of fire made Haiku hide. Models are noisy on one play: about 2-3 kills can be detected for one model and about 1.4 pooled, from Table 6 and Table 6b. Small effects can be missed, and "can't tell" is an allowed result.

## 6. A free extra: a first repeat of model games

The current version repeats Table 6's games on the same maps, so it gives the first numbers on how much a model's real-time score moves when replayed: mean difference and the map-by-map agreement of kills. It's only a partial repeat: different day, and rules cached for Sol and Luna. It doesn't replace the repeat run.

## 7. What it doesn't test

Rule 3, the hints, other wording, other models, turn mode, or whether models could ever beat the tank. It says nothing about why any single model plays as it does.

## 8. Checks before money

1. Tests: the changed text differs from v1.2 only in those three lines; a change to v1.2's text stops the build; the locked prompt is unchanged; a game logs its version and replays.
2. The current version's text matches the text of all Table 6 games checked (Opus, Sol, Luna and Haiku, 35 of 35 each).
3. A free dry run of the whole design on the cluster, with no key: all 210 games, the job script, the text and arm check, the replay check, this plan's analysis tool. The arm check must fail when the arms are swapped on purpose.
4. The first paid batch is a small sample, read by hand: prompts, plans, cache reads and answer times.

## 9. Changes

Any change after the first game is written here, with its date and reason.
