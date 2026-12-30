# Analysis plan for the rule variants, written before any of them exists (2026-11-06)

**A draft.** The author's rules haven't arrived. Their prompts haven't been written, no game has been played under any rule, and nothing here has been approved. Each rule gets its own short sheet (section 8) before its first paid game. The blind review asked for a written plan before any new run; this is it.

## 1. The question

When the rules of a game a model knows change, and the model is told the new rules truthfully, does it change its play to suit them? The test is a change in behaviour that the new rule rewards and that hints alone don't produce.

It is not a test of whether scores fall. A score can fall because the new game is harder for everyone, and that says nothing about adapting.

## 2. Each rule must pass these before any paid game

1. **True in the engine.** The rule is implemented in `env/` (never `battle-city/`), stays deterministic, and every statement about it in the prompt is pinned by a test.
2. **Hints stay on and tell the truth.** They describe the world as it now is. They don't apply the rule for the model: they may show where things are, not "because of the new rule, do this".
3. **Whole-game replay still holds,** with a broken-on-purpose game failing the check.
4. **The rule makes a difference, on scripts alone (free).** At the same pace, on all 35 maps × variations 1-3, kept apart from the games the models play:
   - **Never moves:** the floor.
   - **Ignores the rule:** the careful script, and the fair search player told to value the old game.
   - **Uses the rule:** a script written for it, and the fair search player told to value the new game.
5. **Pass mark.** The player that uses the rule beats the one that ignores it, on the rule's own measure, with the 95% range by map clear of zero. If it doesn't, the rule doesn't reward adapting, and it's changed or dropped without spending anything.
6. **The original game's habit must give the wrong move** (added 6 Nov, from the blind review and `research_notes/prior_work_table_2026-11-06.md`). A rule that only adds something can pass the mark above and still say nothing about whether the stated text beats memory. Atomic Chess found that without this filter the gap became model-dependent.
7. **The hints can't do the adapting.** If a hint already carries the changed rule, a model can score by following it without reading the rule. Hints stay on (the author's decision), so the careful script, which only follows hints, plays each rule with them. If it gains under the rule, the gain belongs to the hints, and the measure or the hint text has to change first.

## 3. Games and players

- **Games:** the 12 core maps (1, 10, 12, 13, 15, 17, 20, 25, 28, 29, 30, 34) × variations 6-8 is 36 games a rule. **That isn't affordable with Sol:** $99-128 for 5 rules, $59-77 for 3 (the blind review, from logged costs). The blind review's choice is 3 rules at 12 games on Sol, Luna and Haiku, $20-25, with a main measure counted on every answer, since 12 games can only detect about 6 kills. The author hasn't decided: see section 6.
- **Baseline for each model:** its Table 1 games on the same maps and variations, already played, no new cost.
- **Models:** those the author approves. Haiku, Luna and Sol fit the budget; Opus would take the total over the limit and needs the author's decision. If Opus is left out, the paper says so.
- **Floors and ceiling:** every rule also gets the never-moving tank, the careful script and the three search players at the settings locked on 6 Nov (fair, knows the enemies' plans, sees the future; `results/2026-11-06-search-players`), at no cost. Each must be able to value the new game, so its value function is named on the rule's sheet before it plays.

## 4. Measures, fixed in advance

- **Main, one per rule:** named on the rule's sheet before any model plays it. It must count something only the rule rewards (for example, points from what the rule adds), not kills in general.
- **Secondary, always:** kills, wins, eagle lost, lives lost, and cost per game, reported the same way as Table 1.
- **Reading the rule:** a short quiz on the new rule, played before the games, so a model that didn't adapt can be told apart from one that didn't understand. Free for scripts; a few cents for each model, covered in that rule's plan. Reasoning or Reciting? pairs each altered world with such a check.
- **Told and not told:** where it's cheap, a model also plays the rule without being told, so "the new rule costs everyone" can be split from "the text was ignored" (Atomic Chess's no-rules arm). If it isn't cheap enough, the plan says so.
- **Surface or incentive:** each rule's sheet says which it changes (the counterfactual repeated games found these fail differently).

## 5. Statistics

- **Unit:** the map. 95% ranges resample maps; exact sign-flip tests on per-map sums, as in Tables 1d and 2b.
- **Main comparison:** each model's main measure under the rule, against the same model's Table 1 games, and against the "ignores the rule" script on the same games.
- **Adaptation score:** where the model falls between "ignores the rule" (0) and "uses the rule" (1) on the main measure. It's a description, with its range. It isn't a test.
- **Many tests:** Holm correction across models within a rule, and across rules for any claim about rules in general.
- **Rule order:** nothing carries over between games, since each game is a fresh conversation. So order can't matter within a game, but rule sets are played close in time to limit model drift, and the dates are logged.
- **Exploratory work** is labelled exploratory. Anything noticed after seeing the games needs fresh games or a free script test before it's called a finding, as the hunting script's 12.1 kills showed.

## 6. What the study can and can't detect

Before each plan goes to the author, the free runs give the spread between maps, and from it the smallest difference that 12 or 36 games can detect at 80% power. For kills on 12 maps that's about 2.3-2.8, known from the hint study. If a rule's script difference is smaller than that, the plan says so and either adds games or drops the rule. Small samples are not to be read as "no adaptation".

## 7. Order of work and stops

1. Rule sheet, code, tests, and the scripts' test: free.
2. Plan to the author: for each batch, what it is, its cost, who pays and its emergency stop. Nothing runs without their yes for that run.
3. One game a model: read the prompts, the answers and the plans themselves.
4. Three maps a model, checked. Stop at the first surprise.
5. The rest in small batches, each read before the next. Every game plays to its end.
6. Replay check, then copy to Drive and verify, before anything is called done.

## 8. The sheet for each rule (one page, before its first paid game)

| Item | What goes here |
|---|---|
| The rule | One sentence, in the author's words |
| Engine change | What changed, and the tests that pin it |
| What the prompt says | The exact new text, and what stayed the same |
| What the hints say | How they stay true without applying the rule |
| Main measure | One, fixed now |
| Free test result | The scripts' numbers, and whether it passed |
| Smallest difference detectable | From the free runs |
| What each outcome would mean | Adapts; understands but doesn't adapt; doesn't understand; can't tell |
| Cost | By model, with payer and emergency stop |

## 9. What would change this plan

The author's rules, once they arrive. Any change made after a model has played a rule is written down here, with the date and the reason.

## 10. The author's first two rules (6 Nov: built and tested free; no model has played them)

The author's words: "1. the first rule can be something like, the duel version, but it becomes 1 strong model vs 2 weak models, and we see are the strong models still winning? 2. second rule: we put all 7 models starting from randomly chosen places in the map, and each tank has 2 or 3 lives probably, each tank is on their own, and they need to survive to the end, kill other tanks, when a tank is killed once they will restart from their original starting point. maybe still like 1 mins time limit, and we rank based on the number of kills for each model 3. let's discuss these 2 new rules first, what do you think". Then: "for the rule 2 i think when a tank is killed, it should restart again from any randomly chosen place in the map instead of where it previously started. what do you think? and yes we can build them then, and do dry run and testing to make sure the environments and games are set up correctly".

**What was built.** `env/src/arena.ts` (the game), `python/battle_city_bench/llm/arena.py` (rules text, turn text, game loops), `arena_sweep.py` (grid and spending guard), replay and viewer support, two new log fixtures, tests. A restart is random, on open ground, away from other tanks and out of their straight lines when the map has room (`safeSpot`). The rules text is prompt `arena-1`: the locked prompt's own sections on time, the map and the action, with exact-once edits, and no HOW TO PLAY WELL section. It needs the author's OK before any model reads it.

**Design decided from the free tests.**

- **No eagles in one against two.** With eagles a raider ended the game in a median 9 s against weak scripts, and the model duels were already a race (median 7.2 s). That measures the race, not whether strength beats numbers.
- **Players turn along the tank numbers from game to game,** rather than keeping a number and turning the starts. It cancels any effect of a number's restart sequence or place in the engine's order. (The large seat effect first seen, 2.77 against 1.94 kills among seven identical hunters, was mostly a bug: tanks were looked up by colour, with 4 colours for 7 tanks, found by an independent review. On the fixed code it is 1.99-2.20, and dodgers 2.25-2.93.)
- **More maps rather than all rotations on each map.** All tanks share a map in a game, so a game is its own block, and a model's start is random on each map anyway. 21 games on 21 maps with the players turned one place each game give each model each number three times, on three times as many maps as 7 rotations of 3 maps.
- **Answer speed decides much of a real-time game.** The same hunting script at the models' typical answer times (0.2, 1.6, 1.7, 3.4, 3.8, 7.5, 15.5 s), each time taking each tank number, scores 6.42, 3.40, 3.21, 2.04, 1.63, 1.04 and 0.61 kills; a dodging script 6.27, 3.11, 3.30, 2.46, 2.00, 0.76, 0.45. A real-time ranking would largely be a speed ranking. That's why a slower turn pace was tested: the game waits for every answer and then plays a fixed time. Scripts keep their order at 0.5, 1, 2 and 4 s a turn (hunter 3.63, 3.73, 4.15, 3.83; aimer 1.67, 1.95, 1.88, 1.82).

**Gates of section 2.** 1 (true in the engine): passed, each fact pinned by a test. 2 (hints): passed by reading and tests; independent review pending. 3 (replay): passed, tampered logs fail. 4-5 (the rule makes a difference): better scripts score more in the free-for-all, and a clearly better lone script beats two weak ones; run on the 12 core maps, not yet all 35. 6 (the habit gives the wrong move): **not met by either rule, by design.** They are new games, not tests of stated text against memory; a third rule should fill that gap. 7 (the hints can't do the adapting): **not met.** The best free-for-all script mostly follows WHERE TO SHOOT FROM, so a model can do well by following hints. So these two rules can't carry the adaptation claim. What they can say: rule 1, whether strength beats numbers; rule 2, how the models rank when the opponents also think, and whether that matches their ranking alone.

**Measures, fixed before any model plays.**

- **Rule 1 main measure:** the lone model's share of games won (its side has no tanks left against it, or more kills at the time limit); draws count half. Secondary: lone kills minus pair kills a game, by map; friendly freezes a game.
- **Rule 2 main measure:** kills a game per model, with a bootstrap by map, ties broken by fewer deaths for the ranking only. Secondary: lives lost, games with top kills, rank correlation with Table 1 and with the real-time table.
- **How small a gap they can see:** in the script games at a 2 s pace one paired difference between two tanks has an SD of about 3.2 kills, so 21 games give a 95% range of about ±1.4 kills and 14 games about ±1.7.
- **Faults, fixed in advance.** A passing API error costs that seat one answer, and the game plays on. A seat whose API calls fail 3 times running ends that game at once: it's reported and left out of the ranking, and costs no more. If that is the first game, or the third such game, the sweep stops. A seat that gives 5 unusable replies running gets no more questions and its tank stands still; the others play on and the game counts: that's its own play.

**Pace.** The author, 7 Nov, first: "lets just run 2 games, use the 2 second for rule 2", then, after watching: "i think 2 seconds is a bit too long, let's rerun the games just now using 0.5 second". So 0.5 s a turn, the classic game's pace, which also makes these games comparable with Table 1. The scripts keep their order at every pace tried. Real time would largely rank by speed.

**The two games at 0.5 s, 7 Nov.** Rule 1 $0.204, ended at 19.2 s. Rule 2 $1.724, ended at 35.4 s (Opus $0.82 of it). At those costs: Rule 1, 24 games about $5; Rule 2, 21 games about $36, 14 games about $24, and 6 models without Opus about $0.90 a game. In the script games at this pace, one paired difference between two tanks has an SD of about 2.6 kills: a 95% range of about ±1.1 kills with 21 games, ±1.4 with 14. The cost table below is for the 2 s pace and is kept for the record.

**After the first round, 7 Nov.** Rule 2 cost $1.25-2.18 a game, mean $1.69, over 7 games. Rule 1 cost $0.20-0.26, mean $0.23, over 4. Left to play, at those means: Rule 1, 20 games about $4.60; Rule 2, 7 more games (14 in all) about $11.80, or 14 more (21 in all) about $23.60. Nothing unusable in 3,019 answers at this pace; no game ended on a fault.

**First real games, 7 Nov (one of each, map 1, `results/2026-11-06-new-rules/logs-paid-sample`).** Rule 1 $0.092, ended at 25.6 s. Rule 2 $0.557, ended at 31.2 s. Games end sooner than the scripts' did, so the cost table below is the upper end if they keep doing so: Rule 1 about $2-5 for 24 games, Rule 2 about $12-25 for 21. That rests on one game of each.

**Cost and who pays (estimates, not yet approved).** From each model's cost per answer in Table 1's games: Opus $0.0165, Sol $0.0111, Sonnet $0.0054, GLM $0.0051, Luna $0.0008, Haiku $0.0005, Jev $0.0002. Claude models bill to the Anthropic key, Sol, Luna and GLM to AWS credits, Jev to the TypeSafe key. The system prompt is shorter than the classic one and the turn text about the same size (4.7k characters on average with 7 tanks), so these should hold, but nothing has confirmed it; the first sample has to.

| Run | Games | Answers a game, each model | Cost a game | Total | Emergency stop |
|---|---|---|---|---|---|
| One against two (Sol alone, Haiku and Luna), 2 s pace | 24 | 30 | $0.37 | about $9 | $14 |
| Free-for-all, all 7, 2 s pace | 21 | 30 | $1.19 | about $25 | $33 |
| Free-for-all, all 7, 4 s pace | 21 | 15 | $0.59 | about $12.50 | $17 |
| Free-for-all, all 7, real time | 21 | by speed | about $0.89 | about $19 | $26 |
| Free-for-all, 6 models without Opus, 2 s pace | 18 | 30 | $0.69 | about $12.50 | $17 |

**Order, each step needing its own yes:** a sample of one game of each (about $2.20, stop $5: free-for-all at 2 s and at 4 s on the same map, one against two at 2 s); read every answer, the cached-token counts and the replay; then the rest in small batches, each read before the next.

**What was finally played (7-8 Nov; `results/2026-11-06-new-rules/README.md`, `tables.md`).** 50 paid games, $34.52 logged, each batch with the author's yes and a free practice run of its exact games first. Departures from this plan, all at the author's word and all to be stated: Rule 1's pair changed after 12 games from Haiku and Luna (mid-table in Table 1) to GLM and Jev (the two lowest), and from 4 games a map to 2 (both ends, the pair's order turning between maps), giving 24 games on the 12 core maps plus the 12 Haiku-and-Luna games on maps 1, 10 and 12; Rule 2 stopped at 12 games, one on each core map, not 14 or 21, so each model took each tank number once or twice. The main measures were kept. Rule 1: Sol won 14 of 24 against GLM and Jev (95% by map 38-79%) and 3 of 12 against Haiku and Luna (0-50%). Rule 2: kills a game Sol 3.83, Opus 3.42, Sonnet 3.33, Luna 3.25, GLM 2.42, Haiku 1.67, Jev 1.08; rank correlation with Table 1 +0.86.

**The paper decision each result changes.** Rule 1: whether "does strength beat numbers?" is a section of the paper, and whether it depends on the size of the gap. Rule 2: whether the models' ranking alone (Table 1) holds when the opponents think; if not, that is a main result. Both count toward the 4-5 adapted versions the author wants, but neither toward the adaptation claim.
