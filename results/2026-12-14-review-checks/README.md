# Two free checks for the WMAC reviews (Mon 14 Dec 2026, about 5:55 pm ET)

Items 3 and 4 of `research_notes/review_response_plan_2026-12-14.md` (the author's yes, about 5:47 pm ET). Existing games
only; nothing played, nothing billed.

## Item 3: are the close-pair reversals also found in games played after the close pairs were defined? (a reviewer's question)

**Answer: this cannot be tested on existing games.** The close pairs were named by the solo screen on 15 Nov
(`results/2026-11-15-games-planning`), after every duel had been played (3-12 Nov). Splitting each close pair's decided
duels by the batch they were played in (`tools/close_pairs_by_batch.py`, output `close_pairs_by_batch.txt`) shows that
every close pair was played in one batch only:

| Pair | Batch | Decided duels | Exact two-sided p |
|---|---|---|---|
| Sol against Opus | the first 700 games | Sol 47, Opus 21 | 0.002 |
| Luna against Haiku | the first 700 games | Luna 41, Haiku 24 | 0.046 |
| Luna against Sonnet | the later 770 games | Luna 40, Sonnet 25 | 0.082 |
| Sonnet against Haiku | the later 770 games | Sonnet 35, Haiku 26 | 0.306 |

So no close pair has games on both sides of any cut. The one reversal that holds after correction in the paper
(Sol over Opus) rests on one batch of 68 decided duels. A held-out test needs new duels (paid; not proposed). The paper
should label the close-pair reversals exploratory and say that they were not re-tested on new games.

## Item 4: does any comparison mix the API route with the command-line route? (reviewer 1)

**Answer: no main comparison does; one descriptive row does.** From the folders' own notes:
- Talk against no talk (`2026-11-14-talk-test`, `2026-11-17-talk-replication`): both arms through the Claude Code
  command line on the subscription ("the same route, model and Claude Code version", talk replication README).
- The Haiku pair, the one-Haiku team (`2026-11-17-joint-control`) and every re-ask (`2026-11-16-talk-probes` and the
  later probes): the command line.
- Solo and one-on-one Haiku games: the API, compared only with other API games.
- **The exception:** `2026-11-15-haiku-team-power` notes that "the gain-over-alone rows mix" the routes (the pair on the
  command line, Haiku alone on the API). Any pair-over-alone number the paper quotes must carry that note, or use the
  35 API pair games of variation 6 (`2026-11-16-polish`).
- The route check itself (`2026-11-16-polish`): the same pair on both routes won 19 of 35 games both times, and 25 of
  35 games ended the same way (71%).
