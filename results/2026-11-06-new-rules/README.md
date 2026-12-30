# The author's two new rules: Rule 1 and Rule 2 (built 6-7 Nov, played 7-8 Nov 2026)

The author's words (6 Nov): "1. the first rule can be something like, the duel version, but it becomes 1 strong model vs 2
weak models, and we see are the strong models still winning? 2. second rule: we put all 7 models starting from randomly
chosen places in the map, and each tank has 2 or 3 lives probably, each tank is on their own, and they need to survive to
the end, kill other tanks, when a tank is killed [...] it should restart again from any randomly chosen place in the map
[...] maybe still like 1 mins time limit, and we rank based on the number of kills for each model". The author calls them
Rule 1 and Rule 2; the code calls them one-against-two and free-for-all (`env/src/arena.ts`,
`python/battle_city_bench/llm/arena.py`, `arena_sweep.py`; prompt version `arena-1`).

**Results: `tables.md`** (built from the logs by `tools/tables.py`). Plan and design: `research_notes/analysis_plan_new_rules_2026-11-06.md`, section 10.

## The rules as played

- **Both:** no enemy bots and no eagle; 3 lives a tank; a tank that's destroyed comes back after a short wait with the usual shield; 60 s limit; turn mode, the game waiting for every answer and then playing 30 frames (0.5 s, the classic pace) with each tank holding its order. Hints stay on and describe the world as it is. Tanks are told apart by number, not colour (4 colours for 7 tanks).
- **Rule 1:** Sol alone (one team) against two models (the other team); the pair wins by destroying Sol 3 times, Sol by destroying the pair 6 times; at the limit, the side with more kills wins.
- **Rule 2:** every tank for itself; a destroyed tank comes back at a random free place (from a fixed random stream per tank, so games replay exactly); ranked by kills, ties to fewer deaths.

## What was played, in order

| Label | Rule | Games | Maps | Pace | Logged cost | Note |
|---|---|---|---|---|---|---|
| paid1-rule1 | 1, Sol vs Haiku + Luna | 1 | 1 | 2 s | $0.09 | first real game |
| paid2-rule2 | 2 | 1 | 1 | 2 s | $0.56 | first real game |
| paid3-rule1-05s | 1, Sol vs Haiku + Luna | 1 | 1 | 0.5 s | $0.20 | rerun at 0.5 s, the author's word |
| paid4-rule2-05s | 2 | 1 | 1 | 0.5 s | $1.72 | rerun at 0.5 s |
| paid5-rule1 | 1, Sol vs Haiku + Luna | 3 | 1 | 0.5 s | $0.71 | |
| paid6-rule2 | 2 | 6 | 10, 12, 13, 15, 17, 20 | 0.5 s | $10.07 | |
| paid7-rule1 | 1, Sol vs Haiku + Luna | 8 | 10, 12 | 0.5 s | $2.33 | |
| paid8-rule1-weak | 1, Sol vs GLM + Jev | 6 | 1, 10, 12 | 0.5 s | $3.07 | the pair changed at the author's word |
| paid9-rule1-weak | 1, Sol vs GLM + Jev | 8 | 13, 15, 17, 20 | 0.5 s | $3.82 | |
| paid10-rule1-weak | 1, Sol vs GLM + Jev | 10 | 25, 28, 29, 30, 34 | 0.5 s | $3.66 | |
| paid11-rule2 | 2 | 5 | 25, 28, 29, 30, 34 | 0.5 s | $8.28 | |

50 paid games, $34.52 logged. Every paid batch had the author's own yes, a projected cost and an emergency stop, and every
batch after the first was preceded by a free practice run of its exact games with stand-ins. All 50 games replay exactly
(on the cluster and on the laptop); 1 unusable answer (Luna, Rule 1) in about 9,600.

## Design changes, and why (state them in any write-up)

1. **Pace: 2 s, then 0.5 s a turn.** The first two games played at 2 s; the author, after watching: "i think 2 seconds is a bit too long, let's rerun the games just now using 0.5 second". All results use 0.5 s.
2. **Rule 1's pair: Haiku and Luna, then GLM and Jev.** After 12 games the author: "i don't think you should play haiku and luna though, their results are pretty strong". In Table 1 they're mid-table (10.4, 10.2 kills); GLM (8.7) and Jev (4.7) are the two lowest. The Haiku-and-Luna games stay as a second pair strength. The second pair was chosen after seeing the first pair's results.
3. **Rule 1: 4 games a map, then 2.** First both ends and both pair orders on each map; then, at the author's word ("i don't think the Pair's order is necessary"), both ends with the pair's order turning from map to map (`arena_sweep --pair-orders alternate`), so the 12 core maps fit the budget.
4. **Rule 2: one game a map on the 12 core maps.** 12 games for 7 models, so each model took each tank number once or twice, not exactly equally.

## Files

- `logs-paid-sample/`: every paid game log and its sweep record (`sweeps/`). Copies are in `runs/` for the replay page.
- `players/`: the model settings used (`one-against-two.json`: Sol, Haiku, Luna; `one-against-two-weak.json`: Sol, GLM, Jev; `free-for-all.json`: all seven).
- `script-tests/`: the free games with scripts that checked the rules before any model played (`brawl.md`: Rule 2 at four paces; `sides.md`: Rule 1; `paced.md`: speed in real time).
- `tools/arena_scripts.py`: the scripts; `tools/tables.py`: the tables.

## Limits

One play of each game. Rule 1's second pair and its 2-games-a-map design were chosen after seeing results. Rule 2's
ranking rule (ties to fewer deaths) may reward hiding on the last life (Sonnet's plans say so). Neither rule tests
adaptation in the paper's sense: hunting and shooting still win in both, so a model can do well without changing its
play (`research_notes/analysis_plan_new_rules_2026-11-06.md`, section 2, item 6).
