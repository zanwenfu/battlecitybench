# Do the models know Battle City? A rules quiz before any play (2026-11-04 evening)

Author's yes, 2026-11-04 ~9:00 pm ET ("2. yes"): for the paper's discussion point that the models know Battle City, a
1985 game surely in their training data, yet play it badly without the engine's hints
(`research_notes/paper_positioning_2026-11-04.md`). Each model got one message with 20 questions on the original game's
rules, with no game prompt and no rules text, and answered it 3 times.

## What was asked

`tools/quiz.py` holds the questions, the message and the key. Every key fact is true both in the original game and in
this benchmark's engine (stated by the locked prompt v1.2 and pinned by EngineConstantsTest or the engine source):
the eagle, 20 enemies a stage, 4 on the field at once, the four enemy types, the armor tank's 4 hits, the points, the
power-up carriers (4th, 11th, 18th), what each power-up and each star does, brick, steel, water, forest, ice, your own
bullet destroying your eagle, and bullets cancelling. Durations and pixel numbers are left out (the remake need not share
them with the original).

Models and settings as in the games: Claude Opus 5.5, Sonnet 5.5 and Haiku 5.5 (medium effort, Taste's Anthropic
organization); gpt-6.1-sol and gpt-6-luna (medium) and GLM 5 (no effort setting) on Amazon Bedrock (AWS credits).
TypeSafe Jev 1.14 answers typed game moves only, so it was not quizzed. On the Duke cluster with code 3a2eb34.

## Results (correct answers out of 60: 20 questions x 3 tries)

| Model | Keyword grader | Blind grader | Missed |
|---|---|---|---|
| Claude Opus 5.5 | 60 | 60 | - |
| Claude Sonnet 5.5 | 60 | 60 | - |
| gpt-6.1-sol | 60 | 60 | - |
| gpt-6-luna | 59 | 57 | what one star does (2 tries), brick "breaks" without saying only part (1) |
| Claude Haiku 5.5 | 57 | 55 | your own bullet destroys your eagle (all 3 tries: "no" once, "don't know" twice), brick "is destroyed" (2) |
| GLM 5 | 50 | 49 | the four enemy types (3), the power-up carriers (3), your own bullet and your eagle (2), the points (1), the stars (1), the armor tank's hits (1) |

- **The frontier models know the rules:** Opus, Sonnet and gpt-6.1-sol answered every question right in all three
  tries; gpt-6-luna and Haiku missed only details. So "they know the game" holds for them, measured rather than assumed.
- **One fact that matters in play is often missed:** Haiku (3 of 3) and GLM 5 (2 of 3) say, or don't know, that your
  own bullet can destroy your own eagle. The locked prompt's rules state it ("by ANY bullet, including your own").
- GLM 5 knows the game less well (wrong enemy types, carriers and points).

## Checks

- **Free dry run** of every request (the message and each request's settings, nothing sent).
- **The grader broken on purpose:** a fully right sheet scores 20, a wrong one 0.
- **Small run first:** one paid Haiku answer ($0.0008), read in full. It showed a grader bug ("3rd star" not matched),
  fixed before the full run.
- **Read by hand:** all 18 sheets. Three grading rules were then corrected for answers that were plainly right but
  failed a keyword rule (tracked in the code comments):
  - Q3: "4 at once (6 in two-player mode)";
  - Q17: "conceal tanks but do not block bullets";
  - Q8: "2 stars: rapid fire", for two bullets at once.
- **Independent blind grading:** a separate grader saw the sheets without model names, and the key, but not these
  grades (`answers/grades-blind.json`). It agrees on 355 of 360 answers and is stricter on 5: brick "destroyed" without
  "part" (3), one star "makes it faster" (1), and GLM 5's "or one hit from a powered-up gun" for the armor tank (1, false
  in the engine). The table gives both.
- **The key re-checked** by the blind grader against the engine: no key fact found wrong.

## Cost

$0.12 for the 18 answers, plus $0.0008 for the sample:
- Opus $0.072, Sonnet $0.018 and Haiku $0.003 on Taste's Anthropic organization;
- gpt-6.1-sol $0.018, GLM 5 $0.004 and gpt-6-luna $0.003 on AWS credits.

0 retried requests, and no answer cut by a length limit.

## Files

- `answers/quiz-answers.jsonl`: every answer, in full, with usage and cost; `answers/quiz-sample.jsonl`: the sample.
- `answers/grades.json`: the keyword grades; `answers/grades-blind.json`: the blind grades.
- `tools/quiz.py`; `jobs/`: the players file, the sample's players file and the cluster script.

Re-run on the cluster: `bash jobs/quiz.sh all jobs/quiz-players.json 3`, with the key file the script reads and
deletes. Re-grade: `python tools/quiz.py grade answers/quiz-answers.jsonl OUT.json`.
