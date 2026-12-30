# One definition for each number, and which results were planned (12 Nov 2026; free, no model)

The reviews of results/2026-11-12-top-venue-review listed numbers that appear under two or three definitions in
different write-ups, and intervals built on three different units. This folder fixes one convention for the
tentative plan (`research_notes/paper_plan_2026-11-12.md`) and recomputes its headline numbers under it:

    nice -n 10 python3 -I results/2026-11-12-numbers/tools/numbers.py TABLEDIR      # about a minute; outputs/numbers.txt

(TABLEDIR holds the turn tables of results/2026-11-10-moments, which are derived and kept out of the repository.)

## The convention

- **Per game** (kills a game, lives lost a game). A rate per answer only where the claim is about answers, written
  "per 1,000 answers".
- **The map is the unit of every interval:** 95%, the 35 maps resampled with all their games, 10,000 draws, seed 1.
  Two stated exceptions: the effort games (four maps, so the 32 games are the unit) and the free-for-all (one game a
  map, so game and map coincide).
- **Kills are the game's credited kills** (Table 1). The split of kills by kind is the traced one, which can exceed
  the credited count by 0.01 to 0.05 a game (a bullet that lands after its tank was destroyed is traced, not credited).

## One definition each

| Quantity | The definition used from now on | Retired versions, and where they stand |
|---|---|---|
| Kills a minute | All credited kills over all game time, pooled over the games. Opus 14.87 (14.07 to 15.59), Sol 16.19 (15.64 to 16.71) | Table 1e of results/paper (Opus 14.5, Sol 15.7: another averaging); moments section 18 (15.5, 17.0: time with the tank on the field, used only for the author's games) |
| Following the help | On the answers where the help-only script follows a hint, the share of the model's answers that go the same way and fire the same: 39-62%, chance 8-11% (results/2026-11-09-adaptation, section 3) | "Takes any hinted option", 53-90% (results/2026-11-08-hint-following); "the same move as the script on every turn", 26-40% (results/2026-11-05-why-top-models). Both stay as named appendix variants |
| Kills not pointed to by the help ("other kills") | Kills whose shot the hints neither showed nor offered: own line, led, at a spawn (kill_report.classify) | The older name "beyond the text" |
| Kills per answer that asks to fire | Kills over answers whose decision asks to fire | "Kills per firing answer" with firing read from the outcome text (results/2026-11-08-final-runs, results/2026-11-09-full-package: Opus 0.333 and 0.428) |
| What the help-off condition costs | Kills a game, the same games with and without the help, by map | The per-1,000-answers version of moments section 16 ("GLM loses half", "Luna 2%") |
| Lost lives by kind | death_report.classify: warned (drove into a named line; named as facing you), foreseeable but not named, not foreseeable; per game | The text-pattern version (results/2026-11-09-adaptation, section 4: 0.30 against 0.66-0.92 a game); the per-1,000-answers version (moments section 13). The free-for-all uses its own simpler rule, stated there |
| A reasoned answer | At least 100 output tokens (reproduces Opus's reasoning-text flag: results/2026-11-12-effort, part 4) | The reasoning-text flag alone, which only the Claude route returns |

Dropped from the main text: the rank correlation of board reading with the loss without help (+0.68 in one file,
-0.77 in another: different signs and model sets); the rank correlation of turn-mode with real-time order (+0.27 and
+0.29: different game sets); both are six- or seven-point correlations of the kind withdrawn on 9 Nov. Plans that name
the bullets rule: one word list (the STOCK list of results/2026-11-09-adaptation, section 5), appendix only.

## The headline numbers under the convention (`outputs/numbers.txt`)

Base game, per game:

| Player | Kills | Hinted | Other | Lives lost | Warned | Not foreseeable | Kills, minus the script |
|---|---|---|---|---|---|---|---|
| Opus | 15.69 | 10.27 | 5.00 | 2.04 | 0.96 | 1.03 | +4.63 (+3.55 to +5.68) |
| Sol | 15.45 | 10.02 | 4.75 | 2.09 | 1.02 | 0.95 | +4.39 (+2.86 to +5.95) |
| Sonnet | 10.53 | 8.58 | 1.68 | 2.61 | 1.65 | 0.86 | -0.52 (-1.61 to +0.54) |
| Haiku | 10.43 | 8.89 | 1.33 | 2.62 | 1.47 | 1.00 | -0.63 (-1.79 to +0.50) |
| Luna | 10.24 | 8.54 | 1.48 | 2.65 | 1.65 | 0.75 | -0.82 (-2.13 to +0.38) |
| GLM | 8.67 | 7.04 | 1.37 | 2.58 | 1.50 | 0.82 | -2.39 (-3.40 to -1.35) |
| Help-only script | 11.06 | 7.77 | 3.07 | 2.57 | 1.50 | 0.97 | |

- Top two minus the four: kills +5.60 (+4.65 to +6.59); other kills +3.41 (+2.85 to +3.99); hinted kills +1.88 (+0.87
  to +2.85); lives lost -0.55 (-0.76 to -0.35), of which warned -0.58 (-0.76 to -0.38); not foreseeable +0.13 (-0.02
  to +0.29). Other kills are **61% (49 to 76)** of the lead in kills. (Earlier write-ups said "two thirds", against
  the middle three.)
- Inside Opus and Sol, reasoned against not (maps resampled): other kills per 1,000 answers +24.4 (+16.3 to +32.3) and
  +40.1 (+31.7 to +48.8); shooting-ahead moments fired +16.7 points (+12.9 to +20.0) and +4.5 (+1.7 to +7.2).
- Limited bullets, kills per answer that asks to fire, base to rule: Opus +0.13 (+0.07 to +0.18), Sol +0.14 (+0.09 to
  +0.19), Haiku +0.05 (+0.01 to +0.08), Luna +0.04 (-0.01 to +0.08), Sonnet +0.01, GLM -0.03. (Earlier: "only the top
  two"; Haiku's small rise also clears zero.)
- Help off, kills a game: Opus -0.35 (-1.34 to +0.69), Sol -0.29 (-1.48 to +0.93), Luna -0.94 (-2.30 to +0.40), Haiku
  -2.08 (-3.44 to -0.63), Sonnet -3.03 (-4.14 to -1.95), GLM -6.67 (-8.72 to -4.81; 36 games). Share reasoned: Opus
  +15.3 points, Sol +24.9, Sonnet +9.8, Haiku +3.5, Luna and GLM 0.

## Which results were planned

| Status | What | Outcome |
|---|---|---|
| **Planned before its games were played** (8 Nov) | Help off: the weaker models lose more than the top two | Passed |
| | Limited bullets: each model fires less on the fresh maps | 3 of 6 clear (4 of 7 with Opus, added later) |
| | Limited bullets: the cut grows with need, beyond chance | Failed (passes only with Opus added afterwards) |
| | Board-reading test | Run as planned |
| **Fixed in a commit before the data were looked at** (12 Nov; the games already existed) | Free-for-all: five predictions | Three hold, one missed by a point, one not met |
| | The script with the habits built in, on the Table 1 games | No lift, as expected from practice games |
| | Sonnet and Haiku, medium against high effort: four measures | Sonnet: the shots appear; Haiku: no |
| | Reasoning in each condition: four readings | Help off: holds; answer-level link fails for Sol with the help off |
| **Found after looking** (exploratory) | The models set against the help-only script (the script dates from 4 Nov; the comparison was not planned) | |
| | The sorting of every kill and lost life; the per-game account | |
| | Reasoned against unreasoned answers inside Opus and Sol | |
| | The same moment replayed with another answer | |
| | Kills per answer that asks to fire under the rule; the habits of results/2026-11-12-effort, part 3 | |

## What this does not settle

The sorting rules themselves (thresholds; a person's check of a sample) are the next item. The older write-ups keep
their numbers as written; this folder is the reference for the plan.
