# One Haiku controlling both tanks, against the Haiku pair (17 Nov 2026)

**Plan, fixed and pushed before any call:** `research_notes/joint_control_plan_2026-11-17.md` (predictions PJ1-PJ6).
**The author's yes:** to the experiment (X2 of `research_notes/experiments_plan_2026-11-17.md`), to the wording (17 Nov,
about 3:35 AM ET: "b and yes"), and to the full text after seeing it (17 Nov, 2:50 PM ET: "yes to the one-haiku text as
well, make sure you maximize the speed and minimize the cost"). **Paid by:** the author's Claude subscription; nothing
billed. **Why:** the paper's own coordination check (one planner deciding for both tanks against the same planner split
in two) applied to an LLM at a fixed model; the most positive blind reviewer named it as the comparison that would add
most.

## What was built (free; no model called)

- **Prompt 1.2-joint** (`python/battle_city_bench/llm/prompt.py`, `build_rules_joint`, `joint_turn`): one call a turn
  reads both tanks' v1.2 turn texts word for word, each without its plan line and closing line, under "P1'S PART" and
  "P2'S PART", then the team's plan from last turn and "Choose an action for each tank for the next turn."; it answers
  {"plan", "p1": {order}, "p2": {order}} (a JSON schema; an answer with either order unusable is unusable for both tanks,
  which then stand still). The rules are the pair's P1 rules with 19 listed changes (`text/changes.md`; the full rules
  and an example first turn in `text/`).
- **The code only adds:** every changed line of the six harness files is off unless the mode is on (checked line by
  line); 16 tests (`python/tests/test_joint.py`); a log fixture (`python/tests/fixtures/logs/v4_turn_joint.jsonl`, by
  `tools/make_fixture.py`) that the replay checker and the viewer verify; the full Python suite passes.
- **Free dry run on the cluster:** 2 games with a stand-in: replay exact, the rules as built, each tank's action is its
  own order at every turn.

## What was played

- **Settings, as the pair's:** Claude Haiku 5.5 at medium effort through the Claude Code command line 2.1.325 in safe
  mode, no tools, every API-key variable removed, the author's subscription; turn mode, 30 frames an answer, 180 s; maps
  1-35 x variations 6-8 (105 games). The pair's games: `results/2026-11-15-haiku-team-power` (variation 6 is the talk
  test's no-talk arm).
- **Sample (map 1, variations 6-7; 2:50-3:04 PM ET, Duke cluster):** read in full (below).
- **Batch A (maps 2-35, variation 6; 3:06-3:32 PM ET, Duke cluster):** 24 games at once.
- **Batches B (maps 2-35, variation 7) and C (maps 1-35, variation 8): on the author's laptop** (the author's choice, 17 Nov
  about 3:47 PM ET, when the cluster's queue estimated a start the next evening): a private code copy equal to the
  cluster's in every game and harness file but the OpenAI player (not used here); Claude Code 2.1.325 (the same binary
  version); a private Claude Code config folder; a clean environment without API keys; low priority; 8 games at once;
  the laptop's load and free memory logged every 2 minutes. A cluster copy of batch B was queued and cancelled before
  it started.

## Checks

- **Every game** with `tools/joint_check.py`: replay, the rules exactly `build_rules_joint`'s, Haiku only, errors and
  retries, unusable answers, each tank's action against its own order in the answer, the turn text's layout (both parts,
  one plan line, one closing line), P2's part without a text, cost or usage of its own.
- **Sample:** both games won; 237 calls, 0 unusable, no retries; every check passed; about 10,300 tokens read (65%
  cached) and 750 written a call.
- **Batch A:** 34 games; 4,152 calls, 0 unusable, no retries; every check passed.
- **Batch B (laptop, 3:48-4:50 PM ET):** 34 games; 4,455 calls, 0 unusable, no retries; every check passed.
- **Batch C (laptop, 4:52-5:55 PM ET):** 35 games; 4,405 calls, 0 unusable, no retries; every check passed.
- **All 105 games:** 13,249 calls, 0 unusable. The planned analysis (`tools/joint_report.py`, written and pushed before
  the results) recounted by a separate script: the same wins, hits on the teammate, bases lost and both-out games.

## Note on the example plan

The rules' example plan (my wording, flagged to the author before their yes) is "P1: shoot B as it comes down column 12,
then go back to guarding the eagle. P2: hunt C on the left." In the sample the one Haiku split the roles that way (P1
stayed put on 89% and 78% of turns, P2 on 41% and 54%; P2 made 15 and 17 of the 20 kills). In batch A the split appears on some maps the other way round (P2 guarding). Over all 105 games P1 stays put on 67.3% of
its answers and P2 on 72.0%, so the example's "P1 guards" is not what the one Haiku does on the whole; the gap between the
two tanks is larger than the pair's (median 14.5 against 9.4 points; over 30 points in 22 games against 7; exploratory,
added after the results), but most of the rise in staying put is both tanks standing still more.

**Same target against the habits-based independence level (exploratory, added 17 Nov evening; `tools/joint_habits.py`,
`outputs/joint_habits.txt`):** PJ3 was planned and tested against the old chance level (each tank at random among the
enemies offered to it), but the paper's main text calls its baseline the independence level, the habits level of
`results/2026-11-16-realistic-chance`. Against that level, with that study's code and draws: the one Haiku -2.9 points
(-5.5 to +0.1), the pair +3.4 (+1.4 to +5.3), difference -6.2 (-9.8 to -2.5); the old level reproduces PJ3 (-10.2).
Raw shares: 26.8% of counted turns against 57.0%. So the one Haiku's tanks go for the same enemy far less often than the
pair's, clearly so against either level, but mostly because each tank has different enemies within reach (its old,
habits-free level is 33.3% against the pair's 53.3%); against its own independence level it is not clearly below.
**Correction:** the paper had said the one Haiku "went for the same enemy 10.2 points less often above their independence
level" (and, after the 17 Nov rewrite, "less often than their independence level predicts"); both mislabel PJ3's level.
The paper now gives the raw shares and the habits-level difference in Appendix C, and the tables say "above random picks".

**The team plans (exploratory, added 17 Nov evening for the paper; `tools/plan_mentions.py`,
`outputs/plan_mentions.txt`):** 11,214 of the 13,249 plans (84.6%) name both tanks. The paper quotes one as an
illustration, picked from a random sample of 12 as one that gives each tank a job (map 10, seed 6, turn 96): "P1: drive
up 2.2 cells to row 1.0, turn right and fire at power tank N from its side (N faces down, so it cannot hit back along
this line). P2 stays put near the eagle as guard, shielded."

## Results (`outputs/joint_report.txt`)

One Haiku minus the Haiku pair, paired by map and variation (105 pairs); 95% intervals from 10,000 resamples of the maps
with their variations.

| Measure | One Haiku | Haiku pair | Difference | p (Holm over PJ1-PJ4) |
|---|---|---|---|---|
| **PJ1 wins** | 58 | 59 | **-1.0 points (-11.4 to +9.5)** | 1 (1) |
| **PJ2 hits on the teammate a game** | 0.17 | 0.88 | **-0.70 (-0.98 to -0.46)** | <0.0001 (<0.0001) |
| **PJ3 same target above chance** | -6.5 | +3.7 | **-10.2 points (-14.7 to -5.3)** | 0.0003 (0.0005) |
| **PJ4 staying put** | 69.6% | 45.2% | **+24.4 points (+22.5 to +26.4)** | <0.0001 (<0.0001) |
| Win ratio (net share of pairs) | | | -0.13 (-0.33 to +0.07) | |
| Team kills | 16.03 | 16.31 | -0.29 (-1.28 to +0.71) | |
| Base lost | 24 | 15 | +8.6 points (+0.0 to +18.1) | |
| Both tanks out | 23 | 31 | -7.6 points (-18.1 to +2.9) | |
| Lives lost | 3.74 | 3.86 | -0.11 (-0.45 to +0.22) | |

- **Computation (PJ5):** one call a turn reading 10,792 tokens and writing 970, against the pair's two calls reading
  17,289 and writing 1,523 together: the one Haiku reads 38% less and writes 36% less a turn.
- **Unusable answers (PJ6):** 0 of 13,249 calls.
- By variation: wins 17 against 19 (6), 21 against 19 (7), 20 against 21 (8).

## Predictions

- **PJ1 held:** wins within 10 points of the pair's, the interval including 0 (-1.0; -11.4 to +9.5).
- **PJ2 held:** fewer hits on the teammate, the interval below 0 (-0.70, a little beyond the guessed -0.2 to -0.6).
- **PJ3 held:** same target below the pair's, the interval below 0 (-10.2, at the edge of the guessed -3 to -10): the one
  Haiku divides its targets.
- **PJ4 held:** more staying put, the interval above 0 (+24.4, far above the guessed +3 to +12).
- **PJ5 held** (fewer tokens read and written a turn) and **PJ6 held** (no unusable answer).

## Plain conclusion

- Given both tanks, Haiku coordinates in every way the measures of play can see: its tanks almost never hit each other,
  go for different enemies, and play more defensively, one of them often holding back.
- It wins no more often than two Haikus deciding apart (58 against 59), with less computation a turn.
- So with an LLM too, team wins do not show coordination in this game, while the measures of play do.
- Limits: one model at one effort level; the joint text is about twice a tank's, so the extra standing still may come
  partly from reading more text (as with the talk channel); the rules' example plan suggested a guard-and-hunt split.

## Files

- `text/`: the full rules, the 19 changes before and after, an example first turn.
- `jobs/`: the cluster job scripts; the laptop batches ran `joint_batch.sh` (kept in `outputs/`).
- `tools/joint_check.py`, `tools/joint_report.py` (the plan's measures; each record split back into the two tanks'
  texts so the pair's measure functions apply), `tools/make_fixture.py`.
