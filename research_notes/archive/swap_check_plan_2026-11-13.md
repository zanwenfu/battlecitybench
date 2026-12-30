# Does the one-answer swap test favour the original winner? The plan, fixed before the run (13 Nov 2026, 7:23 PM ET)

Free: scripted duels replayed and re-played on the Duke cluster; no model. The author's choice, 13 Nov ("you can run
free check for it"), of the free check I offered: whether the replay test behind the duel finding is biased toward
the original winner. The commit that adds this file holds the code (`results/2026-11-13-swap-check/tools/`) and no
result.

## The finding under test, and the worry

Over all 1,470 model duels: at the first answer after which the two sides stop being mirror images, give the loser
the winner's answer (turned) and keep every later answer as logged; the original winner still wins 1,139 of 1,413
decided duels (80.6%), one answer is enough to change the result in 19.4%, and a median of 6 answers must be copied
(`results/2026-11-12-duels-unseen`, `results/2026-11-12-wmac-numbers`). Reading: "sustained play decides a duel,
not one move".

The worry: after the swap, both sides keep their LOGGED later answers ("open loop"). The winner's later answers still
fit its own position, which the swap did not move; the loser's were chosen for a position it is no longer in. So the
swapped side may be handicapped by its own stale answers, which would push the test toward the original winner. With
models the true answer (each side answering the new position) needs new model calls, which cost money. With scripted
players it is free: a script can be asked again.

## The test of the test

Players whose answers can be recomputed: the two duel scripts of `results/2026-11-05-duel-habit` (both follow the
duel hints; one stands and fires at the eagle, the other drives on while firing), each giving a random answer on 10%
or 30% of its turns from its own seeded stream, so the two sides fall out of step as real players do. Games: their
saved out-of-step games, both pairings and the controls (stand against stand, drive against drive), maps 1-35 x
variations 6-8: 420 games at 10% and 420 at 30% (the mirror-image repeats left out).

For each game:
1. **Open loop**, the test as used on the models, unchanged code (`results/2026-11-04-duel-diagnosis/tools/diagnose.py`):
   the first difference k; the loser plays the winner's answer at k, all else as logged; and the reverse (the winner
   plays the loser's answer at k).
2. **Closed loop**, the truth for these players: the game played again from the start through the harness's own duel
   loop with the same scripts and random streams, the same answer swapped in at k, and from k+1 on both scripts answer
   the position they are really in (their random streams advance turn by turn as in the logged game).
3. **Check:** the closed loop with no swap must give the logged game exactly (every action and the result).

## Measures (decided games with a first difference; 95% intervals, the 35 maps resampled, 10,000 draws, seed 1)

- **A. The loser plays the winner's answer at k:** the share in which the original winner still wins, open loop and
  closed loop, and the difference (open minus closed). Draws, time limits and "unresolved" (open loop: the logged
  answers ran out first) shown apart.
- **B. The winner plays the loser's answer at k:** the same.
- By noise level and by pairing.

## My guesses, written now

- S1. In A, the open loop says the original winner still wins at least 10 points more often than the closed loop.
- S2. In B, the open loop says the original winner still wins less often than the closed loop.

## How it will be read

- S1 and S2 right: the swapped side is handicapped by its own stale answers, whichever side it is. Then the model
  duels' "80.6% still win after one swapped answer" overstates how rarely one answer decides a duel; the paper must
  give the scripts' bias beside it and weaken the reading.
- Open minus closed under 5 points in A: the test is fair for players like these, and the model finding stands as
  worded.
- The size for models can differ from the size for scripts (models' answers depend on the position in other ways);
  the check bounds the method, not the model result.
- Whatever comes out is reported; the measures are not changed after this commit; a bug is fixed and both results are
  reported.
