# The eagle duel's power-up asymmetry, checked by exact replay (10 Nov 2026)

**The question** (the second round-2 outside review, W14): the engine serves the first player first when both tanks
touch a power-up in the same frame. The correction (`fair_pickups`) was made after the first 700 model duels, and all
1,470 model duels were played with it off. The paper's check was a scan of the logged text over 43 games with a
power-up taken, which does not replay the games.

**The answer.** The event never happened in a model duel. Every one of the 1,470 duels (Table V1c's games, the same
selection as `results/paper/make_versus_tables.py`) was replayed twice from its logged answers:

- as played (fair pickups off): 1,470 of 1,470 match every logged checkpoint and give the logged result;
- with fair pickups on: 0 of 1,470 differ at any step (29,679 answers compared, the whole observation after each).

So every duel result stands exactly as played. No model was called; nothing was spent.

**Controls (both must pass before the main loop runs):**
- broken on purpose: one answer changed at mid-game in the second replay is detected in 3 of 3 games;
- the real event: the engine test's scripted tank playing itself on maps 15 and 11, variation 6
  (`python/tests/test_versus.py`, FairPickupsTest), played with fair pickups off, differs under fair pickups from turn
  159, where both tanks take a pair of power-ups in the same frame.

**Where it ran.** Duke cluster, job 13492045 (partition PARTITION, 8 cores, 5 min 40 s), on a clone of the repository at
commit 7e6fefd with the engine build `env/dist/server.mjs` of sha256 4596c5ac... (identical to the laptop's build).
`jobs/` holds the job script and its log; `outputs/` the result (`duel_fair_check.csv` has one row per duel).

```bash
python3 results/2026-11-10-duel-replay/tools/duel_fair_check.py 8      # from the repo root; about 10 minutes on one core
```

## Head-on standoffs (the author's question, 10 Nov, after watching a duel)

`tools/standoffs.py` (free; reads the logged turn text and answers, no replay; `outputs/standoffs.txt`). No rule forces a
tank to move in the duel; the duel rules (versus-4, HOW TO PLAY WELL, point 3) advise: when exactly lined up, the
bullets cancel, so "Don't wait in such a standoff: step out of its line". On the turns where a player's own turn text
says its bullet will meet the opponent's, Opus keeps firing in line in 98% of 1,092 turns and Sol in 91% of 956; Sonnet,
Haiku, Luna, GLM and Jev step sideways in 74-85%. 250 of the 1,470 duels have at least one turn of mutual standoff, 10
have 4 or more in a row (2 s), and the three longest are Sol against Opus on maps 8, 31 and 35 (88, 76 and 72 turns),
two of them draws on time.
