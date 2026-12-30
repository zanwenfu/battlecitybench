# Analysis plan for the board-reading test, fixed before any paid question (8 Nov 2026, about 11:40 pm ET)

The third run of the final list (the author's yes, 8 Nov about 11:07 pm ET: "yes to this final list"; at most $5). Written
and committed before the first paid question; nothing here changes afterwards except to fix a plain mistake, marked as a
change with its reason. Code: `python/battle_city_bench/llm/reading.py`, tests `python/tests/test_reading.py`.

## Why

Question 1 asks whether models play from their own reading of the board or lean on the engine's hints. The hints-off
games measure play; nothing measures reading. An NLP reviewer's first question (blind review of 6 Nov): does a weak model
misread the text, or read it and choose badly? This test asks each model, shown the board exactly as in the hints-off
games, two things the hints would have told it, with the engine's own view as the answer key.

## The questions (fixed: `reading.py make --first 50 --drive 50 --seed 1`, the same 100 for every model)

- **States:** random play (a seeded random driver, no model) on the 12 test maps, variations 6-8, stopped at a random turn
  from 8 to 150; kept only if the player's tank is on the field, has fewer than 3 stars (no steel-breaking bullets) and at
  least one enemy is on the field. One question a state.
- **What the model sees:** the system prompt of prompt `1.2-nohints` and that state's turn text exactly as a hints-off
  game renders it (the map, every tank, bullet and power-up, the last 5 turns), with the turn's last line ("Choose your
  action for the next turn.") replaced by the question.
- **First hit (50):** "If your tank faced <way> now and fired, what would its bullet hit first?" Options: each enemy on the
  field by letter, brick, steel, the map edge. The answer is the engine's `sight` for that way (what LINES OF FIRE is
  written from: the turn's snap, the 3-px bullet path, brick before the target). A third each: an enemy, brick, and
  steel or the edge (17, 17, 16). Ways where the eagle or its wall would be hit are left out. Chance: about 17% (1 over
  6.4 options on average).
- **Drive (50):** "If your tank drove <way> from where it is now (turning first if needed), could it go at least N cells
  before brick, steel, water, the eagle or the map edge stops it? Don't count other tanks." yes/no. The answer is the
  engine's `drives` free distance (what DRIVING is written from); N is 1 to 2 cells from the true distance, rounded to a
  half cell, and never within 0.75 cells of it. Exactly 25 yes and 25 no. Chance: 50%.

## Models and settings

All 7, each with its game settings (effort medium where the games used it, the same output caps, JSON schema; Jev a typed
choice), Claude through Amazon Bedrock's Anthropic route. The answer is forced to one of the options by the schema; an
answer outside them, a refusal or an API failure counts as wrong and is reported as unusable.

## Measures and tests

- **R1 (planned):** each model's accuracy on each question type, with a 95% range resampling the questions (10,000 draws,
  seed 1), against chance. A model "reads" a type if its range lies above chance.
- **R2 (exploratory, 7 models, no test claimed):** the order of the models by first-hit and by drive accuracy, set beside
  the order by kills lost without hints (Question 1's table after Run A). Reported as a description.
- **R3 (exploratory):** first-hit accuracy split by the answer's kind (enemy, brick, steel or edge) and by whether the way
  needs a turn (44 of 50 do).

## What the paper says

- If the models that lose clearly without hints read clearly worse than Opus and Sol (their ranges apart): "for the
  weaker models the hints stand in for reading the board".
- If they read about as well (ranges overlapping, all above chance): "the weaker models read the board; the hints help
  them with something else (choosing, timing)".
- A model whose range includes chance on a type: "it can't work out <that> from the text".
- Either way the test is one reading task of two kinds, 100 questions, on states from random play, not from the models'
  own games; the paper says so.

## How it runs (the gold rule)

1. Free: the tests, the question list built on the cluster and checked against this plan (counts, balance, the
   checksum of the list committed with the results), every model's questions answered by the stand-in.
2. A paid sample: the first 5 questions for each model (35 calls). Read by hand: answers parse, no unusable answers
   beyond a model's own slip, the rules cached where the games cached them, and the cost a question.
3. The rest (95 a model), each model's spend capped. From the sample's cost a question: if the projected total passes
   $5, every model answers the same smaller set (the first N questions, N at least 60), said in the results.

**Money:** about $3 at the cost a game answer has (Opus about $1.50, GLM about $0.80 billed, Sonnet and Sol about $0.35
each, the rest under $0.10), at most $5: the AWS credit (Claude, Sol, Luna, GLM) and TypeSafe (Jev).

## Amendment, 8 Nov about 11:45 pm ET, after the paid sample and before the rest

The sample (the first 5 questions for each model, $0.24 logged, every answer usable) showed that the answer schema, which
lists the question's options, is part of the cached prefix: a new set of options writes the rules to the cache again.
The 100 questions have 12 sets of options, so the rest are sent by set, each set's first question alone and the rest
after it. Nothing a model sees changes; only the order of the calls. The question list built on the cluster is identical
to the one built on the laptop (md5 1d56d58cee723f1fde1c957932e06161).

## What happened in the rest, 8 Nov about 11:40 pm ET (recorded as it happened; no test or measure changed)

Six models answered all 100 questions with no unusable answer. Sonnet answered its 48 remaining drive questions first
(the largest option set), and on 7 of them it reasoned until the 16,000-token output cap with no answer (stop reason
max_tokens, about $0.16 each; its other answers had a median of 15 output tokens). Its spend passed its emergency stop
($0.90) within that set, so none of its 47 remaining first-hit questions were sent. Its games through the same route are
not affected: 5,614 answers in this evening's games, none at the cap, 1 unusable (as on the Anthropic key). The 7 count as
wrong, as planned. The 47 first-hit questions were then sent to Sonnet alone with the same settings and a stop of $1.10,
so the whole test stays within the $5 approved; any question the stop leaves unasked is reported as not asked.
