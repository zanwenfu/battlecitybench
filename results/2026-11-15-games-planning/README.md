# How many games it takes, checked two ways (15 Nov 2026, free)

- **Plan:** fixed first (`research_notes/games_planning_plan_2026-11-15.md`, pushed at 4:16 am ET before any number);
  its list of changes records the tie rule and the exploratory scheme.
- **Tools:**
  - `tools/games_planning.py`: the two planned checks;
  - `tools/tiers_exploratory.py`: one scheme chosen after the planned one failed.
- **Outputs:** `outputs/games_planning.txt` and `outputs/tiers_exploratory.txt`.
- **Cost:** none. No model, no replay; 12 s and 56 s on the laptop.
- **Data:** the 1,470 one-on-one duels (21 pairs, 70 a pair, two on each of 35 maps) and the 105 solo games a player.
- **Check of the code:** the fast fit was checked against a copy of the earlier code on 300 random small tournaments:
  the same order wherever there is no tie, and the same ties.

## Check 1: two arenas on different maps

Each draw shuffles the 35 maps. Two arenas each take n maps, with none shared, and play both duels of every pair on
them. 2,000 draws.

| Maps an arena (duels a pair) | Two arenas name the same order of all seven | One arena's order is the full data's (earlier measure) | Two arenas agree on every pair's leader | One arena right on every pair |
|---|---|---|---|---|
| 1 (2) | 0.3% | 3.6% | 0.0% | 0.0% |
| 2 (4) | 4.9% | 15.2% | 0.1% | 3.0% |
| 3 (6) | 10.4% | 25.7% | 0.8% | 7.5% |
| 5 (10) | 20.4% | 38.7% | 5.3% | 21.0% |
| 8 (16) | 29.3% | 53.6% | 14.6% | 38.0% |
| 12 (24) | 41.9% | 66.3% | 30.0% | 56.8% |
| 17 (34) | 59.4% | 78.3% | 54.6% | 74.2% |

- **Two arenas that each play 34 duels a pair (714 in all) on different maps publish the same order of the seven 59%
  of the time.** With 10 duels a pair they agree 20% of the time.
- **This is about what two independent arenas should show** if each matches the full data as often as the earlier
  measure says: 0.78 squared is 0.61, against 0.59; 0.66 squared is 0.44, against 0.42; 0.39 squared is 0.15,
  against 0.20.
  - So on these maps the earlier counts do not look much too optimistic.
  - All maps come from the same 35, so a quite different set of maps could still vary more.
- **The close pairs at 17 maps:** two arenas agree on Sonnet against Haiku 63% of the time, Luna against Sonnet 92%,
  Luna against Haiku 94%, and Sol against Opus 98%. The clear pairs agree in at least 95% of draws from 2 to 8 maps.
- **Ties:**
  - In small tournaments several agents often tie in fitted strength: 68% of 1-map arenas, 11% of 5-map arenas.
  - The earlier analysis broke these ties by rounding noise. Counted as not right, its "43% of draws at 10 duels a
    pair" is 39% (38.7% here, on different draws).
- **Predictions:**
  - H1 is half confirmed. The whole order at 17 maps agrees 59.4% of the time, under 60%. Sol against Opus at 12 maps
    agrees 92%, which is not under 90%.

## Check 2: planning an arena's games with the solo scores

**The pre-screen (105 solo games a player; the paired solo difference, with its 95% interval):**
- **H2 confirmed: exactly 4 close pairs.** They are the four pairs that are hard head to head: Sonnet-Haiku,
  Luna-Sonnet, Luna-Haiku and Sol-Opus.
- In three of them, the head-to-head leader is the one that scores less alone.
- **For all 17 clear pairs, the agent that scores more alone also leads head to head.**
- **With one variation alone** (35 solo games a player): the screen still flags all four, and adds one to three more
  (pairs with GLM).

**The planned scheme failed (H3 not confirmed).** It gave each clear pair 1 map and the close pairs the rest.
- Two arenas agree on the whole order at most 27% of the time; the scheme uses at most 170 duels an arena.
- Even spreading reaches 59.5% at 714 duels.
- **Why it fails:** 2 duels a clear pair often tie or flip, and one such pair breaks the whole order.
- The two-stage rule reaches 28% at most. H4 is not confirmed: the two rules swap places across budgets.
- Against all 70 duels, the planned scheme beats even spreading at equal budgets (60.5% against 37.9% at 210 duels).
  But that measure favours it by construction.

## Exploratory: tiers from solo play (chosen after H3 failed)

**How it works:** each arena uses only its own 17 maps.
- It screens its solo games.
- It orders each clear pair by the solo scores, with no duels.
- It orders each close pair by its duels.
- It ranks the agents by pairs won.

**Results:**
- **The screen:**
  - each arena flags 5.2 close pairs on average (2 to 7);
  - it misses one of the four true close pairs 0.09 times an arena;
  - a clear pair's solo leader differs from the full data's head-to-head leader in 0.43% of cases.

| Maps of duels a close pair | Duels an arena | Two arenas agree on the order | Order = the full data's |
|---|---|---|---|
| 5 | 52 | 7.5% | 23.4% |
| 8 | 83 | 13.4% | 36.6% |
| 12 | 125 | 25.6% | 52.0% |
| 17 | 177 | 47.0% | 69.5% |

- **The comparison:** at 177 duels an arena, two arenas agree 47% of the time.
  - Even spreading needs about 560 duels for that (Bradley-Terry: 42.0% at 504 duels, 59.5% at 714).
  - Scored by pairs won, as tiers are, even spreading agrees 53.9% at 714 duels.
- **The cost:**
  - tiers also use 357 solo games an arena, each with one model answering where a duel has two;
  - counting a solo game as half a duel, that is about 355 duel-equivalents against about 560: a third fewer;
  - where the solo scores exist anyway, as in most benchmarks, it is about a third of the duels.
- **Limit:** within 17 maps, tiers cannot reach even spreading's 59.5%.
- **Status:** exploratory, chosen after the planned scheme failed, on the same data.

## What it changes in the paper (workshop plan, C2 and C3)

- **C3:** give the out-of-sample statement beside the counts. Two arenas with 34 duels a pair on different maps agree
  on the order of all seven 59% of the time (20% with 10 duels a pair). The earlier "43%" becomes 39% (ties).
- **C2:** add that the solo screen finds exactly the four close pairs, and that every clear pair's head-to-head leader
  is its solo leader.
- **The saving from tiers:** only as exploratory, or left out.

## Limits

- 35 maps, so two arenas on different maps have at most 17 each.
- One game and seven agents.
- The squared-agreement reading assumes the two arenas err independently.
- The tiers scheme was chosen after seeing the data.
