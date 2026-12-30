# Is the agreement between playing alone and head to head just the duel being a short race? (14 Nov 2026, 10:45 pm ET)

Free: two saved files re-read on the laptop in seconds; no model, no replay. Asked because a reviewer of the workshop
paper is likely to object that a one-on-one game that usually ends within seconds can only re-measure solo skill.
Tool: `tools/duel_length.py`; output: `outputs/duel_length.txt`.

**What was done.**
- Every decided one-on-one game (1,413 of 1,470) is split by its length.
- In each part, we count how often the player with more kills a game alone won. Kills alone come from the classic game:
  the same 105 games for every player, with hints.
- Intervals: 95%, the 35 maps resampled 10,000 times, seed 1.

| Decided games | Games | Better solo player won (95%) |
|---|---|---|
| All | 1,413 | 81.2% (78.8 to 83.6) |
| At or under the median length (7.8 s) | 710 | 82.5% (79.6 to 85.8) |
| Over the median length | 703 | 79.9% (75.6 to 84.0) |
| Over 15 s | 209 | 72.7% (65.6 to 81.9) |
| Over 30 s | 30 | 90.0% (83.3 to 100) |

**In words.** The agreement is not confined to short races.
- In the longer half of the games, the better solo player still wins four games in five.
- In games over 15 s it wins about three in four.

**How far to trust it.**
- Exploratory: the split was chosen after the main result was known.
- A game's length depends on who plays it. Long games may come more often from closely matched pairs, which by
  themselves agree less. So the lower share over 15 s is not evidence that longer play adds information.
- Over 30 s there are only 30 games.

**Two corrected counts for the papers.** Over all 1,413 decided games:
- the median length is 7.8 s;
- 94.0% end with a base hit (630 of 674 in the first set, 698 of 739 in the second).

The "median 7 s" and "93%" in the plans were for the first 674 games only.
