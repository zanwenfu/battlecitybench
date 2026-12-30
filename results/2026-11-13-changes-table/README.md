# One table for every changed game: where the top two's edge holds and where it fails (13 Nov 2026, 6:47 PM ET)

Free: a re-analysis of saved games and saved script games; 4 seconds on the laptop; no model. The author's yes to my
proposal. Plan, measures and two guesses fixed and pushed first (`research_notes/changes_table_plan_2026-11-13.md`,
commit eb4a5de). Output: `outputs/changes_table.txt`; tool: `tools/changes_table.py`. The first run stopped on 3 of
Luna's real-time games whose log has no answer (each ended before Luna's first answer came; 0 kills); they now count
as games with no answers. Nothing past the stop had been read.

Per game; 95% intervals with the maps resampled (10,000 draws); each change set against the same model's classic
games on the same maps and variations (low effort against its own real-time games at medium effort). "The four" are
Sonnet, Haiku, Luna and GLM.

## The edge: top two minus the four, kills a game

| Change | Before, on the same games | Under the change | What happened to the edge |
|---|---|---|---|
| Help off (no hints) | +5.29 (+4.20 to +6.33) | **+8.15 (+7.09 to +9.18)** | grows by 2.86 (+1.63 to +4.10) |
| 30 bullets | +5.46 (+4.04 to +6.85) | +3.63 (+2.63 to +4.64) | shrinks by 1.83 (-3.30 to -0.35) |
| Standing still costs a life | +5.17 (+3.21 to +7.23) | +3.31 (+1.58 to +4.96) | shrinks by 1.85 (-3.31 to -0.52) |
| The same, count-only wording | +5.17 | +4.04 (+2.29 to +5.77) | not clear (-1.12; -3.90 to +1.23) |
| Real time (the game does not wait) | +5.46 (+4.04 to +6.85) | **+1.23 (+0.11 to +2.44)** | shrinks by 4.23 (-6.13 to -2.33) |
| Real time, low effort (Opus, Sol against Haiku, Luna) | +1.16 (-0.27 to +2.61) | +1.34 (+0.71 to +1.97) | no change |

**In one line: the edge grows when the help is taken away, shrinks by about a third under new rules, and almost
vanishes when the game stops waiting.**

## Does each model change how it plays, and does it pay?

**Help off.** The top two reason on more of their answers (Opus 81% to 96%, Sol 50% to 75%) and keep their kills
(-0.35 and -0.29, both not clear). Without the help they still beat the script that has it by about 4 kills a game
(+4.28 and +4.10). The four lose 9% to 67% of their kills (Luna -0.94 not clear; Haiku -2.08, Sonnet -3.03, GLM -6.67)
and fall below the script that has the help (-1.76 to -9.89); Sonnet and GLM fall below a tank that never moves.
**The help props up the weaker four; the top two do not need it.**

**Standing still costs a life.** Every model stands far less (Opus 41% to 13% of answers, Sonnet 36% to 11%, Haiku
35% to 10%) and keeps its kills (every change within its interval of zero). All are far above the hint follower,
which does not adapt (3.33 kills; +7.9 to +12.3) and level with a script that moves after 4 answers in place (13.00),
except Opus, which is above it (+2.58, +0.42 to +4.83). **Every model adapts fully to this rule.**

**30 bullets** (the full account: `results/2026-11-12-bullets-why`). Every model fires less (Opus 48% to 25% of
answers, Sol 46% to 25%, the four by 6 to 11 points). Only Sol is clearly above the one-rule thrifty script (+2.34);
Opus +1.43 (not clear), Haiku level, Luna, Sonnet and GLM below. **Every model obeys; only the strongest adapt their
play, and only Sol clearly beats a one-rule script.**

**Real time.** The change asks for speed, and no model gets faster at its usual setting (Opus 5.9 s to 7.5 s an
answer, Sol 3.4 s to 3.8 s). Every model loses most of its kills (keeps 24% to 51%; Jev, which answers in 0.2 s, keeps
all). **Every model falls below a tank that never moves** held back by the same delay (by 4.0 to 7.2 kills), and no
model is clearly above the hint follower at its own delay (Opus +0.54 and Sonnet +1.00 not clear; Sol and Haiku
below). Answering faster at low effort does not pay (Opus -1.94; the others not clear).

## My two guesses: both wrong by the letter

| Guess | Outcome |
|---|---|
| G1. The edge stays above zero under help off, 30 bullets and both standing-still wordings; in real time its interval includes zero | The first part holds; in real time the edge is small but its interval just excludes zero (+0.11 to +2.44) |
| G2. Under help off and standing still, Opus and Sol are each above the fixed players | Help off: right for both. Standing still: right against the hint follower; against the mover, Opus is above it, Sol is not clearly (+1.58, -2.17 to +4.58; count-only +2.67, +0.00 to +5.25) |

## How far to trust it

- Each change was played once a game; standing still has 12 games a model, help off 36 for GLM (12 maps), low effort
  four models.
- The fixed players were written by us, one way each. In real time the delay is matched to the model's mean answer
  time, though a model's answer time varies and a script's does not.
- "Play moved" is one measure a change, the one the change asks for; it does not show that the move caused the score.
- Mostly a gathering of known pieces in one convention; new here: the edge under each change with an interval, and
  each model against a fixed player under the same change side by side.
