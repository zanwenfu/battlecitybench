# One-on-one games as a second test of the main idea: do the winners depart from the hints? (13 Nov 2026, 8:30 PM ET)

Free: the 1,470 saved duels re-read on the Duke cluster (a few seconds); no replay, no model. My proposal, after the
author asked whether the existing data can give more findings. Plan, measures and three guesses fixed and pushed first
(`research_notes/duel_hints_plan_2026-11-13.md`, commit d9c7ebf). Outputs: `outputs/duel_hints.txt`,
`outputs/duel_hints_rows.jsonl` (one row a duel), `outputs/within_pair.txt`; tools: `tools/duel_hints.py`,
`tools/within_pair.py`.

**The question.** In the classic game the two strongest models win by shots the hints never pointed to. In a duel each
side gets its own hints, and a script that follows them literally exists. Do the duel winners depart from the hints?

## The answer: not in a way this test can see. All three guesses were wrong.

**D1. How often each player's answer is the hint script's answer** (same move; all versus-4, none left out):
Sol 41.5%, Haiku 42.1%, Opus 38.4%, Sonnet 28.2%, Luna 23.0%, GLM 22.4%, Jev 11.2%. Following the hints does not line
up with strength: Haiku follows them most, and the weakest players least. At the eagle line, Opus and Haiku stand and
fire as the hint says (87%), Sol does so on 48%.

**D2. At the first difference of a decided duel, where exactly one side follows the hints** (602 duels): the side that
departed won only 38.7% (31.2 to 46.5); 31.8% leaving out the eagle line (515 duels). But that mixes players: Sol's
departures won 87 of 90, Opus's 46 of 60, while Luna's won 40 of 101, Sonnet's 22 of 74, GLM's 14 of 95, Jev's 11 of 136.

**Is that departing, or just the stronger player winning?** (`within_pair.py`, chosen after D2 was seen.) Each player
against itself, same opponents: its win share when it departed and the opponent followed, against when it followed
and the opponent departed, changes by only -6 to +5 points (Sol +5, Opus +3, Luna -5, Sonnet -6, Haiku -1, GLM +4, Jev
+2). **Whoever is stronger wins either way.** Departing from the hints at the first difference neither helps nor hurts.

## What this means

- **The main idea is not confirmed in one-on-one games by this test.** It stays a finding of the classic game, where it
  was also held on the unseen free-for-all games (`results/2026-11-12-heldout`, P1). The paper must not say the duels
  show the same thing.
- It fits the earlier duel finding that a single move rarely decides a duel (`results/2026-11-13-swap-check`):
  the first difference is one move, and what decides a duel is sustained play.
- "Follows the hints" is a weak sign of strength in duels: the strongest and a middle model follow them about equally.

## My three guesses

| Guess | Outcome |
|---|---|
| G1. Sol and Opus follow the hints less often than each of the four | Wrong: Haiku follows most (42.1%), Sol 41.5%, Opus 38.4%, the others 22-28% |
| G2. At the first difference the departing side wins at least 60% | Wrong: 38.7% |
| G3. The same outside the eagle line, more than half | Wrong: 31.8% |

## How far to trust it

- "Follows the hints" means the same move as one literal script; a model can follow a hint's sense with another move.
- The first difference is one turn, often early; the test says nothing about the rest of the game.
- Association only. The within-player comparison uses each player's own opponents, which differ between players.
