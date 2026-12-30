# Misreading the board: how often each model's plan states something false about the enemies, and does it matter? The plan, fixed before the run (14 Nov 2026, 3:57 AM ET)

Free: the saved classic games re-read (turn tables of `results/2026-11-10-moments`); no model. The author's yes (13 Nov)
to my proposal: "misreading the board, how often each model's plan states something false about the map, and whether
that explains part of the weaker models' gap". The commit that adds this file holds the code
(`results/2026-11-14-misreads/tools/misreads.py`) and no result.

## What had been seen

- A hand label of 150 shots at an empty line (25 a model; moments section 22B): GLM's plan said an enemy was in the line
  when none was in 19 of 25, Haiku 4, Luna 4, Sonnet 2, Opus and Sol 0.
- To write the rules below I read 25 plans of Sonnet's that mention a row and a capital letter (no rate computed).
- Never: a count over all answers of every model.

## The checkable claims

Each answer's plan is set against the text the model read at the start of that answer (ENEMIES ON THE FIELD gives
every enemy's letter, type, hit points, row, column and facing). A claim is checked only when the plan ties a letter
to an enemy word, so "A" as an article is not read as an enemy:
- **Letter:** "enemy L", "tank L", "basic L", "fast L", "power L", "armor L" (with or without "tank"): wrong if no enemy
  L is on the field.
- **Type:** "basic L", "fast L", "power L", "armor L" (with or without "tank"): wrong if L is on the field with another
  type.
- **Facing:** "L faces / is facing / facing / heading up|down|left|right", the verb right after the letter (a bracket
  or "is", "which is", "now", "still" allowed between): wrong if L faces another way.
- The letter I counts only when an enemy I is on the field (otherwise it is the pronoun).
- **Position:** "L (is) at row R(,) col C" or "L at (row R, col C)": wrong if R or C is more than 1.5 cells from L's.

## Measures (base games, 105 a model; six LLMs; 95% intervals with the 35 maps resampled, 10,000 draws, seed 1)

- **R1.** Per model: checkable claims per 1,000 answers, and the share of them that are wrong; by kind of claim.
- **R2.** Per model: wrong claims per 1,000 answers.
- **R3.** Within each model: the share of answers in which the tank is destroyed during that answer or the next, after
  answers with a wrong claim against answers whose checkable claims are all right; the six differences averaged.
- **Check of the rules:** a blind reader (a fresh AI agent) judges 40 claims flagged wrong and 20 judged right, from the
  plan and the ENEMIES lines only; the share it agrees with.

## My guesses, written now

- Q1. GLM has the highest share of wrong claims; Opus and Sol the two lowest.
- Q2. The four's share of wrong claims is at least twice the top two's.
- Q3. Within models, a wrong claim goes with more lost tanks in that answer or the next (the averaged difference above
  zero).

## How it will be read

Q1 and Q2 right: the weaker models misread the board more, a part of the gap that has nothing to do with thinking
ahead. Q3 right: misreads cost lives. Whatever comes out is reported; the measures are not changed after this commit;
a bug is fixed and both results are reported.

## Limits known now

Only claims tied to a letter are checked; a plan can misread the board without naming a letter. Plans are one or two
sentences and may compress; "heading" can mean moving, not facing. An enemy that left the field during the answer can
still be named honestly.
