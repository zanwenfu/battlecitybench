# One Haiku controlling both tanks, against the Haiku pair (plan, 17 Nov 2026, about 4:20 AM ET, before any call)

## Why

- **The question every reviewer asked:** does an LLM team coordinate? Today the paper can only say that team wins
  cannot tell. The paper's own check (one planner deciding for both tanks against the same planner split in two) was
  run for the search, not for an LLM.
- **This test** applies that check to an LLM at a fixed model: does one Claude Haiku 5.5 that decides for both tanks win
  more often than two Haikus deciding apart, on the same games?
- **The author's yes:** to the experiment (X2 in `research_notes/experiments_plan_2026-11-17.md`, 17 Nov) and to the
  wording (17 Nov, about 3:35 AM ET: "b and yes"). As promised, the full text goes to the author before any call
  (`results/2026-11-17-joint-control/text/`); no call is made before their OK.

## The two teams

- **One Haiku (new, prompt 1.2-joint):**
  - each turn, one call reads both tanks' turn texts, each word for word as the pair's two tanks read it, without its
    plan line and closing line, under the headings "P1'S PART" and "P2'S PART";
  - then the team's plan from last turn, and "Choose an action for each tank for the next turn.";
  - it answers with one plan for the team and an order for each tank, in the one-tank form (a JSON schema; an answer
    with either order unusable is unusable for both tanks, which then stand still, as with one tank);
  - the rules are the pair's P1 rules with the changes in `results/2026-11-17-joint-control/text/changes.md` and
    nothing else.
- **The Haiku pair (played):** the 105 games of `results/2026-11-15-haiku-team-power`: variation 6 is the talk test's
  no-talk arm, variations 7-8 the power test's games.
- **The same for both:**
  - Claude Haiku 5.5 at medium effort, default sampling;
  - the Claude Code command line 2.1.325 in safe mode, no tools, every API-key variable removed, on the author's
    subscription;
  - turn mode, 30 frames an answer, 180 s a stage;
  - maps 1-35 x variations 6-8;
  - the game code: the 32 files of the engine and the harness that the pair's games ran on are identical to today's
    (checked against the talk test's frozen copy on the cluster); the new mode only adds code.
- **What differs:** one call a turn that reads both texts and answers both orders, against two calls a turn that each
  read one tank's text; and the rules changes above.

## Order (each step read before the next)

1. **Free dry run** on the cluster with a stand-in (no model, no token): maps 1-2, variation 6, through the batch tool,
   from a frozen copy of the code. Check: the logs replay exactly, the rules are as built, each tank follows its own
   order.
2. **Sample:** map 1, variations 6 and 7 (2 games), read in full: replay, rules, the model, errors and retries, unusable
   answers, usage, and the answers themselves (do the two orders match the plan, are P1 and P2 kept apart).
3. **Batch A:** maps 2-35, variation 6 (34 games). **Batch B:** maps 2-35, variation 7 (34). **Batch C:** maps 1-35,
   variation 8 (35). Each read before the next.
4. **Stop rules:** a replay problem; unusable answers above 2% of a batch's calls; an answer from another model; a
   usage-limit wait that does not clear; the list-price usage of a batch above twice its estimate. Stop and report.

## Measures

The one Haiku minus the Haiku pair, paired by map and variation (105 pairs). 95% intervals from 10,000 resamples of
the maps with their variations (seed 1); exact sign-flip p by map (each map's sum over its variations).

- **Primary:** wins (points).
- **Planned:** hits on the teammate a game; same target above chance; staying put (the share of orders that stay put
  while the tank is on the field).
- **Descriptive:** the win ratio; team kills; base lost; both tanks out; lives lost; seconds to clear; wins by
  variation.
- **Computation:** calls a turn; tokens read and written a turn (the pair's two calls together against the one call);
  unusable answers.

All measures as computed for the pair in `results/2026-11-15-haiku-team-power/tools/haiku_power.py` (the same
functions, imported).

## Predictions (fixed before any call)

- **PJ1, wins:** within 10 points of the pair's, the interval including 0. No direction guessed: the coordinating
  search gained no more than its extra computation bought, and Haiku must read twice the text.
- **PJ2, hits on the teammate:** fewer than the pair's 0.88 a game, the interval below 0 (guess -0.2 to -0.6): one model
  knows both orders.
- **PJ3, same target above chance:** below the pair's +3.7 points, the interval below 0 (guess -3 to -10): one model
  gives each tank its own target.
- **PJ4, staying put:** above the pair's 45.2%, the interval above 0 (guess +3 to +12 points): each answer reads more
  text, which raised staying put in the talk test.
- **PJ5, computation:** tokens written a turn below the pair's two calls together; tokens read a turn below the pair's
  (the rules are read once).
- **PJ6:** unusable answers below 1% of calls.
- Holm over PJ1-PJ4, the planned tests. Every prediction is reported, held or failed.

## What it changes in the paper

- **If the one Haiku wins clearly more:** an LLM team can gain from coordination at a fixed model, and the pair leaves
  that gain unused; team wins can then see LLM coordination when it exists.
- **If not:** giving one model both tanks does not turn into wins at this level; the measures of play show whether it
  coordinates at all (targets, hits on the teammate).
- **Either way:** the teams section answers the workshop's question at fixed resources for an LLM, not only for the
  search.

## Limits stated in advance

- A longer text is a harder task: a loss could come from the reading load as well as from coordination. Tokens read and
  written are reported.
- One model at one effort level.
- The pair's games were played on 14-15 Nov; the model id and the Claude Code version are the same.

## Cost and time

- **$0:** the author's Claude subscription. About 12,000 calls (one a turn), each reading about twice a tank's text but
  the rules once. List-price equivalent about $0.13-0.20 a game, about $14-21 in all, not billed.
- **Time:** about 1.5-2.5 hours on the Duke cluster, 12 games at once, after the talk replication's batches.
