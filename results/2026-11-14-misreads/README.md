# Misreading the board: the models almost never misstate what they are shown (14 Nov 2026, 4:03 AM ET)

Free: the saved classic games re-read on the laptop (half a minute); no model. The author's yes to my proposal. Plan,
rules, measures and three guesses fixed and pushed first (`research_notes/misreads_plan_2026-11-14.md`, commit
17b0b5e). Two runs stopped on bugs before any result was printed (a number pattern that swallowed a full stop; a
resampling step that failed when a draw held no wrong claim for a model); a third printed R3's point estimate wrongly
(kept as `outputs/misreads_first_print.txt`); all fixed as the code's header records. Outputs: `outputs/misreads.txt`,
`outputs/claims.jsonl` (every checked claim), `outputs/blind_reader/`, `outputs/blind_score.txt`; tools:
`tools/misreads.py`, `tools/score_blind.py`.

**What was done.** Every plan of the six models' classic games (105 each, about 65,000 plans) was checked against
the list of enemies the model was shown at that moment: when a plan names an enemy by its letter, is there such an
enemy, is its type right, which way does it face, and where is it.

## The answer: misstated facts are too rare to matter

| Model | Claims checked per 1,000 answers | Flagged wrong | Flagged per 1,000 answers |
|---|---|---|---|
| Opus | 495 | 0.1% | 0.7 |
| Sol | 28 | 0.0% | 0.0 |
| Sonnet | 479 | 0.1% | 0.4 |
| Haiku | 938 | 0.0% | 0.3 |
| Luna | 13 | 0.0% | 0.0 |
| GLM | 876 | 0.4% | 3.2 |

- **Even the flagged ones are mostly not errors.** A blind AI reader judged 40 flagged claims and 20 passed ones from
  the plan and the enemy list alone: it confirmed only 5 of the 40 as real contradictions (2 of 25 "no such enemy",
  3 of 14 "wrong facing"); 25 were unclear, mostly a plan naming the letter an enemy about to appear will get, or
  "facing" describing the model's own tank; 10 were in fact consistent. All 20 passed claims it judged consistent.
- So real misstatements are about one in ten thousand claims for every model. **The models copy what they are shown
  correctly; the weaker models' gap does not come from misreading the listed facts.**
- No link to lost tanks within a model (four models with both kinds of answer: -2.4 points, -6.2 to +4.0), as expected
  with so few cases.
- This narrows an earlier hand label (moments section 22B): GLM's plan said an enemy was in its line when none was in
  19 of 25 of its shots at an empty line. That is a wrong inference about lines of fire, not a misstated fact; it is
  not measured here.

## My three guesses: all three wrong

| Guess | Outcome |
|---|---|
| Q1. GLM highest share wrong; Opus and Sol the two lowest | Wrong: GLM highest (0.4%), but Sol, Luna and Haiku lowest; and most flags are not real errors |
| Q2. The four at least twice the top two | Wrong: 0.2% against 0.1% |
| Q3. Wrong claims go with more lost tanks | Wrong: no link (-6.2 to +4.0) |

## How far to trust it

- Only claims tied to a letter are checked; how often a model draws a wrong conclusion about lines of fire or timing
  is not measured here.
- Sol and Luna write few such claims (28 and 13 per 1,000 answers), so their rate rests on few claims.
- The blind reader is an AI with the same text, judging 60 sampled claims.
