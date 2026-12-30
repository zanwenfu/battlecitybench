# Why lives and bases are lost (prompt v1.2, first pass, 2026-11-02 12:00 am ET)

`deaths-and-base-losses-v1.2.jsonl` has one row per life lost and per base loss in all 314 v1.2 games
(maps 1-4 x variations 6-13: Haiku and Sonnet, medium and high; maps 5-35 x variations 6-8: Haiku and
Sonnet, medium): 802 rows. Made by `../tools/death_analysis.py` on the Duke cluster: each game is replayed
from its log; every fatal turn (and the last turn of every base loss) is run one frame at a time to find
the bullet that did it, who fired it and when, how the two tanks came into line, the distances, and
whether that turn's prompt had named the killer in RIGHT NOW or DANGER. After each such turn the replay
is checked against the logged state, and every turn matched.

Causes are read from the frames, as follows:

- **Already flying:** the killing bullet existed when the turn began.
- **Already faced you:** the enemy was facing the tank with a clear shot when the turn began, and fired during the turn.
- **Drove into its line:** only the tank moved.
- **It turned / drove into line:** only the enemy turned or moved.
- **Both moved:** both the tank and the enemy moved or turned.
- **Point-blank:** no bullet was seen between frames. It was fired and hit within one frame: in 150 of 184 such deaths the enemy was touching the tank, and in all but 4 it was within 2.5 px.

Deaths, medium effort, both models together:

| Maps | Deaths | Threat visible when the AI decided (already flying, already facing, or drove in) | Point-blank (touching) | Threat appeared during the 0.5 s turn |
|---|---|---|---|---|
| 1-4 | 135 | 30% | 24% | 46% |
| 5-35 | 499 | 37% | 23% | 39% |

- Bullets fired during the turn (398 deaths): median distance between the tanks when fired 18.75 px
  (2.3 cells); 179 within 16 px; median 6 frames (0.1 s) from shot to hit.
- Killer types on maps 5-35 (both models): armor 142, fast 117, power 68, basic 46; on maps 1-4 mostly
  basic and fast.
- Base losses: 40 in all. In 39 the wall was already open, and in 39 RIGHT NOW had warned about the eagle within
  the last 4 turns. 4 were the AI's own bullet (it fired toward its own eagle; the
  rule "never fire in a direction whose line of fire hits your eagle or its wall" was broken).

Map features (35 maps, variations 6-8; rank correlation with mean kills, models / built-in AI): armor
count -0.42 / -0.66, ice -0.50 / -0.56, steel -0.40 / -0.24, fast -0.29 / -0.37, basic +0.25 / +0.23. On
the ice maps (17, 24, 28, 32) the models average 5.8, 6.5, 4.8 and 9.3 kills against the built-in AI's
11.7, 14.3, 18.0 and 10.7; DRIVING, routes and shot spots ignore sliding on ice.
