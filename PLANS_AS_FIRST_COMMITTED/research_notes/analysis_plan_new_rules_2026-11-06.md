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

## 3. Games and players

- **Games:** the 12 core maps (1, 10, 12, 13, 15, 17, 20, 25, 28, 29, 30, 34) × variations 6-8 is 36 games a rule. The earlier estimate of 12 a rule (60 games a model, about $37 without Opus) may be too few: see section 6.
- **Baseline for each model:** its Table 1 games on the same maps and variations, already played, no new cost.
- **Models:** those the author approves. Haiku, Luna and Sol fit the budget; Opus would take the total over the limit and needs the author's decision. If Opus is left out, the paper says so.
- **Floors and ceiling:** every rule also gets the never-moving tank, the careful script and the three search players at the settings locked on 6 Nov (fair, knows the enemies' plans, sees the future; `results/2026-11-06-search-players`), at no cost. Each must be able to value the new game, so its value function is named on the rule's sheet before it plays.

## 4. Measures, fixed in advance

- **Main, one per rule:** named on the rule's sheet before any model plays it. It must count something only the rule rewards (for example, points from what the rule adds), not kills in general.
- **Secondary, always:** kills, wins, eagle lost, lives lost, and cost per game, reported the same way as Table 1.
- **Reading the rule:** a short quiz on the new rule, played before the games, so a model that didn't adapt can be told apart from one that didn't understand. Free for scripts; a few cents for each model, covered in that rule's plan.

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
