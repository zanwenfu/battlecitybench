# Checks for the fourth blind review (18 Nov 2026; free; saved records only)

**Why:** the fourth blind review of the workshop paper (`research_notes/blind_review_2026-11-18-paper4/review_senior.md`)
asked for analyses of existing data: the hold-fire teams' hits on the teammate as levels with intervals (m3), whether
standing still goes with winning or losing (M3, point d), and the number of games the team and talk comparisons need
(M4). **The author's yes:** "yes do the free fixes" (18 Nov, about 12:45 AM ET). **Cost:** none; no game is played and no
model is called. **Tool and output:** `tools/review4_checks.py`, `outputs/review4_checks.txt` (34 s on the laptop).

## Results

**1. Hits on the teammate a game, search teams holding fire** (levels; 95% intervals, maps resampled):

| Team | Hits a game | Prediction "below 1 a game" |
|---|---|---|
| Separate, holding fire | 1.36 (1.04 to 1.70) | contradicted (the whole interval is above 1) |
| Joint, holding fire | 0.98 (0.73 to 1.23) | inconclusive (the interval spans 1) |
| Stronger separate, holding fire | 1.50 (1.18 to 1.81) | (no prediction) |

**2. Talk and outcomes, 105 paired games** (talk minus no talk; maps resampled; exploratory):

| Outcome | Talk | No talk | Difference (points) |
|---|---|---|---|
| Wins | 53 | 59 | -5.7 (-14.3 to +2.9) |
| Base lost | 25 | 15 | **+9.5 (+1.0 to +19.0)** |
| Both tanks out | 27 | 31 | -3.8 (-14.3 to +5.7) |

Standing still: 62.7% of answers with talk, 45.3% without (mean of games). Across games of the same map and condition
(each game's share and outcome minus its map-and-arm mean; 210 games), 10 more points of standing still go with -0.1
points of wins (-9.8 to +9.8), +6.0 of base losses (-0.8 to +14.1) and -5.9 of games with both tanks out (-14.4 to
+1.7). So standing still does not win games, and talking teams, which stand still more and guard closer, lose their base
more often.

**3. Games each comparison of wins needs** (80% power, two-sided 5%; normal approximation from each 95% interval over
105 paired games):

| Comparison | Difference | Detects at 105 games | Games to detect it |
|---|---|---|---|
| Joint - separate search | +12.4 | 12.3 | about 100 |
| Stronger separate - joint (equal computation) | +11.4 | 14.9 | about 180 |
| Joint - separate, both holding fire | +6.7 | 12.2 | about 350 |
| Stronger separate - joint, both holding fire | +17.1 | 18.4 | about 120 |
| Heeding scripts - separate search | +14.3 | 17.7 | about 160 |
| Haiku pair - heeding scripts | 0.0 | 15.6 | -- |
| One Haiku - Haiku pair | -1.0 | 14.9 | about 23,000 |
| Luna pair - heeding scripts | +1.9 | 15.6 | about 7,100 |
| Talk - no talk, wins | -5.7 | 12.3 | about 490 |

Percentile intervals over 35 maps run a little narrow, so these counts are if anything low.

## The other review points, checked on the records

- **The example turn's enemy counts sum to 19 (m8): true.** THE STAGE SO FAR counts "destroyed" as the kills credited to
  the tanks, and the game credits no one when a bullet kills an enemy after its shooter's tank was destroyed
  (`battle-city/src/engine/BattleScene.ts`, killBot). On map 16's talk game an enemy vanished that way at turn 90. Over the
  35 first-seed talk games (P1's texts), the four counts sum below 20 on 8.6% of turns (10 games) and above 20 on 2.8%
  (for a turn while an enemy appears). The text is locked; the paper now discloses this in its appendix.
- **The two 14.3s (m9): a coincidence.** Talk's standing-still gap on the first seed is 14.3 on maps 5-35 (+10.5 to
  +17.9; the tuning-map check, `results/2026-11-16-quick-checks`) and 14.3 on the held-out maps 13-35 (+9.5 to +19.0).
- **Populations (m9):** the 385 re-asked moments are 11 a map from the first seed's 35 talk games (moments with the tank
  on the field from turn 2 on); the 1,213 requests are among the 8,416 messages of the same games; the silent half of the
  70 new games is the Haiku pair's games of 14-15 Nov (same route, model and Claude Code version).
- **Jev (m4):** TypeSafe's hosted decision model (jev-1.14.0): it writes no text and answers typed questions by choosing
  among named options (`python/battle_city_bench/llm/typesafe.py`); it read the same rules without the JSON answer format
  and the same turn text.
- **Predictions (m3):** all 32 re-judged by one rule on the whole 95% interval before correction: confirmed, contradicted
  or inconclusive (16, 3 and 13).

## Files

- `tools/review4_checks.py`; `outputs/review4_checks.txt`.
