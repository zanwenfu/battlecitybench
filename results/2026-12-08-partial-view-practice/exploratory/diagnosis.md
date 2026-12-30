# Why a smaller view loses games, and could a teammate have warned in time

**Exploratory, practice games only.** This is not a registered measure and feeds no registered rule. It reads the
registered practice logs and replays them through the engine; no game was played, no model was called, and no test
variation (14 to 19) was read. Made Tue 8 Dec 2026, from about 1:38 to 1:55 am ET. Numbers: `diagnosis.json`.

## The short answer

- **A smaller view loses games because the tanks die more often until both run out of lives.** Games lost that way rise
  from 33 in the full view to 44, 57 and 77 at R = 8, 6 and 4. Eagle losses barely change (12 to 17, 14 and 15). No
  game ran out of time.
- **The extra deaths are shots from enemies outside the dying tank's own window.** In the full view the tank had its
  killer in view in 426 of 427 deaths. With share nothing, the killer was outside the tank's window for all of its last
  4 turns (2 s of game time) in 62 of 474 deaths at R = 8, 148 of 515 at R = 6 and 286 of 567 at R = 4. That is more
  than the rise in deaths over the full view (47, 88 and 140).
- **Most of those killers were outside the teammate's window too.** Neither tank saw the killer in 50 of the 62 at
  R = 8 (81%), 114 of 148 at R = 6 (77%) and 262 of 286 at R = 4 (92%). The teammate saw it early enough for a
  sighting, sent one turn late, to arrive before the death in only 12, 34 and 24 deaths.
- **So a sighting message can recover little.** At R = 8, at most 7 of the 105 games could have been won through such
  a warning, even if every warning saved its game; the gap to the full view is 16 wins and the gate needs 21.7 points.
- **Sharing at R = 8 changed neither the death rate nor its causes.** In all 9 deaths where the teammate's sighting of
  the killer could arrive in time, it did arrive, and the tank died anyway.

## Method

- **Games:** the registered practice logs, 105 games for each team (maps 1-35 x practice variations 1-3, turn mode,
  30 frames an answer): share nothing at R = 4, 6 and 8; share in the full view (R = 26, a window that covers the map);
  share at R = 8.
- **Finding the killer.** The logs record which enemies each tank destroys, but not who destroyed a player tank. So
  each game was replayed with its logged actions through a copy of the environment server built in the scratch folder
  from the same source. A plain rebuild of that source is byte-identical to the bundle that played the games (SHA-256
  e5e82c08...). The copy adds two read-only wrappers on the game scene, each calling the engine's own code unchanged:
  one on the hit handler notes the shooter of every enemy bullet that destroys a player tank; one on the eagle notes
  the bullet that breaks it.
- **What each tank saw:** the logged `seen` letters, which list the enemies inside each tank's window at each state the
  players read. The killer's letter comes from creation order, as in the turn text.
- **Timing.** Call T the last decision turn before the event: the event happens within the 30 frames after the state
  read at T. "Within the last W turns" means at T, T-1, ..., T-W+1, for W = 1, 2 and 4. A sighting reaches the
  teammate one turn after it is written, so a message that arrives within the last W turns was written at T-1 ... T-W.
- **Death classes.** *Own view:* the killer was in the dead tank's own window within its last W turns. *Teammate in
  time:* not in its own window, but in the teammate's window early enough for a message to arrive within those turns.
  *Neither:* otherwise.
- **Checks, all passed.** All 525 replays matched every logged checkpoint. The deaths found equal each log's summary,
  for each tank in each game. Every game lost by the eagle had exactly one eagle hit, each with exactly one candidate
  bullet. The window rule recomputed from positions agreed with the logged `seen` in all 30,438 checks (each tank, at
  each of the 6 turns kept before each event).
- **Load:** one process at nice 10, 15 batches of 35 games of about 7 s each, with 10 to 15 s pauses, from 1:41 to
  1:47 am ET (load 5 to 8 on 14 cores).

## 1. How the games ended (105 games each)

| Team | Won | Eagle lost to an enemy | Eagle lost to a player's own bullet | Both tanks out of lives | Time ran out |
|---|---|---|---|---|---|
| Full view, share | 60 | 9 | 3 | 33 | 0 |
| Share nothing, R = 8 | 44 | 13 | 4 | 44 | 0 |
| Share nothing, R = 6 | 34 | 14 | 0 | 57 | 0 |
| Share nothing, R = 4 | 13 | 15 | 0 | 77 | 0 |
| Share, R = 8 | 47 | 7 | 2 | 49 | 0 |

## 2. Every player-tank death: where was the killer?

Counts of deaths. Each cell gives own view / teammate in time / neither.

| Team | Deaths (per game) | Within the last turn | Within the last 2 turns | Within the last 4 turns |
|---|---|---|---|---|
| Full view, share | 427 (4.07) | 413 / 13 / 1 | 426 / 0 / 1 | 426 / 0 / 1 |
| Share nothing, R = 8 | 474 (4.51) | 401 / 12 / 61 | 408 / 10 / 56 | 412 / 12 / 50 |
| Share nothing, R = 6 | 515 (4.90) | 353 / 23 / 139 | 361 / 26 / 128 | 367 / 34 / 114 |
| Share nothing, R = 4 | 567 (5.40) | 263 / 15 / 289 | 271 / 20 / 276 | 281 / 24 / 262 |
| Share, R = 8 | 496 (4.72) | 424 / 15 / 57 | 436 / 10 / 50 | 441 / 9 / 46 |

- In the full view, the 13 "teammate in time" deaths within the last turn are killers destroyed just before their
  bullet landed (seen one turn earlier, gone at the last turn).
- The unseen killers were mostly just past the window's edge. At R = 8 the dead tank's window shows enemies up to 10
  cells away; the median unseen killer was 11.4 cells away at the last turn.
- A teammate's message could also have come *earlier* than the tank's own first sight of its killer (within 4 turns)
  in 29 deaths at R = 8, 27 at R = 6, 15 at R = 4 and 35 for share at R = 8.

## 3. Every eagle lost to an enemy: was the shooter in either tank's window?

Each cell gives seen by a tank / seen by neither.

| Team | Eagles lost to an enemy | Within the last turn | Within the last 2 turns | Within the last 4 turns | A tank saw it 1-4 turns before T, so it could have told the other |
|---|---|---|---|---|---|
| Full view, share | 9 | 9 / 0 | 9 / 0 | 9 / 0 | 9 |
| Share nothing, R = 8 | 13 | 7 / 6 | 9 / 4 | 10 / 3 | 9 |
| Share nothing, R = 6 | 14 | 7 / 7 | 7 / 7 | 8 / 6 | 8 |
| Share nothing, R = 4 | 15 | 6 / 9 | 6 / 9 | 7 / 8 | 6 |
| Share, R = 8 | 7 | 6 / 1 | 6 / 1 | 6 / 1 | 6 |

The full view lost all 9 of its eagles to enemies both tanks could see. Seeing the shooter did not save the eagle.

## 4. The share team at R = 8: did sharing change the cause?

No. Deaths per game were 4.72 against share nothing's 4.51. The killer was outside the dying tank's window for its
last 4 turns in 55 deaths (share nothing: 62); of those, the teammate had it in time in 9 (share nothing: 12). In all 9,
a message naming the killer reached the dead tank within its last 4 turns, and the tank died anyway.

## 5. The extra losses against the full view, and the bound on a sighting message

Games are paired by map and variation. A game counts toward the **strict** bound if it holds a "teammate in time"
death (last 4 turns) or an eagle loss whose shooter a tank saw 1-4 turns before T. The **generous** bound also counts
deaths where the teammate saw the killer at least one turn before the dead tank first did.

| Team | Full view won, this team lost | The reverse | Net gap | Of the first column: strict | Generous | All losses of this team: strict | Generous |
|---|---|---|---|---|---|---|---|
| Share nothing, R = 8 | 30 | 14 | 16 | 7 | 15 | 17 of 61 | 32 of 61 |
| Share nothing, R = 6 | 35 | 9 | 26 | 13 | 18 | 27 of 71 | 37 of 71 |
| Share nothing, R = 4 | 51 | 4 | 47 | 7 | 12 | 22 of 92 | 29 of 92 |
| Share, R = 8 | 21 | 8 | 13 | 3 | 10 | 10 of 58 | 26 of 58 |

Of the 30 games that share nothing lost at R = 8 and the full view won, 23 hold no death whose killer only the
teammate saw in time, and no eagle loss whose shooter a tank saw a turn ahead.

## What this means

- **Why a smaller view loses.** The tanks are shot by enemies just outside their own window, so they die more often
  until both run out of lives. The smaller the window, the larger this share: 13% of deaths at R = 8, 29% at R = 6 and
  50% at R = 4, against 0.2% in the full view.
- **Could the teammate have reported it in time?** Rarely. In 4 of every 5 such deaths at R = 8 (and 11 of 12 at
  R = 4), the killer was outside the teammate's window too. A one-turn-late message can only pass on what the
  teammate sees, so these deaths are out of its reach.
- **Upper bound at R = 8.** A sighting message could win at most 7 of the 105 games (6.7 points) if every warning saved
  its game, or 15 (14.3 points) with the generous count. The gap to the full view is 16 games, and the gate needs 21.7
  points. Only the loosest count, every lost game including those the full view lost too, reaches 32 (30 points).
- **The real recovery is far below the bound.** With perfect, instant sight, the same scripts still died 4.07 times a
  game, and in 426 of 427 of those deaths the killer was in view. They also lost 9 eagles to shooters in plain sight.
  Knowing where an enemy is does not stop most deaths for these scripts. The share team's 9 warned deaths, all with the
  warning delivered, show the same. Its observed gain over share nothing is +2.9 points.

## Caveats

- **Practice games, descriptive counts.** No interval or test.
- **Checked only at decision turns.** Positions are read every 30 frames (0.5 s). A killer can enter a window and fire
  between two reads.
- **A killer seen earlier but not lately.** When only the last turn counts, 12 deaths at R = 8 (22 at R = 6, 23 at
  R = 4) had the killer in the tank's own window at an earlier turn (up to 5 turns back) but not at the last one. With
  the last 4 turns, only 1, 8 and 5 such deaths remain.
- **Teammate saw it too late.** In 2, 5 and 7 deaths (R = 8, 6, 4), the teammate saw the killer only at the last turn,
  so its message would have arrived after the death. These count as "neither".
- **The bullet, not the shooter.** In 19 of the 50 "neither" deaths at R = 8 (37 of 114 at R = 6, 48 of 262 at R = 4),
  the killing bullet itself was inside the dead tank's window at its last turn. Sightings carry no bullets, and the
  bullet was already in view.
- **Killer already gone.** In 13, 7 and 14 deaths (R = 8, 6, 4; 14 in the full view), the killer had been destroyed
  before the last turn while its bullet was still flying.
- **A teammate off the field.** A destroyed tank's window sits at its start position (the design's rule). In 2 of the
  12 "teammate in time" deaths at R = 8, the teammate was off the field at the last turn. They are counted anyway,
  which only loosens the bound.
- **Only the direct route is bounded.** The bound counts warnings about the threat that cost a life or the eagle. A
  message can also change a game in other ways: a tank that drives toward a reported enemy changes everything after.
  No count of this kind bounds that route. The full-view team, which sees everything at once, is the practical
  ceiling: it won 60.
- **Own goals.** 3, 4 and 2 eagles (full view, share nothing at R = 8, share at R = 8) were broken by a player's own
  bullet. Sight does not explain those.

## Files

- `diagnosis.json`: every count above, the definitions, and the checks for each team.
- The replay and analysis scripts (the diagnosis server's source, `extract.py`, `analyze.py`, `lead.py`, `bound.py`,
  `assemble.py`) and the per-game event files are in this session's scratch folder, not in the repository. Copy them
  into `exploratory/tools/` with the commit if they are to be kept.
