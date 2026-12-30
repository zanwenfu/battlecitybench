# Three free re-analyses the blind review asked for (Mon 14 Dec 2026, about 11:00 pm ET)

Free: saved data only, no game played, no model called. Asked for by both blind reviewers
(`research_notes/blind_review_2026-12-14.md`); the author's yes to the five free fixes, about 10:52 pm ET. Tool:
`tools/review_stats.py` (run `intervals`, `detection`, `duels`; each takes under 15 seconds). Outputs: `outputs/`.

## 1. Intervals that agree with the exact tests (`outputs/intervals.jsonl`)

**The problem.** Each result below was tested with the exact two-sided sign-flip test by map, but its interval came
from resampling maps. The two can disagree: A10's one realistic run (R1) had an interval of +1.0 to +17.1 points beside
p 0.094. **The fix.** For each result, the 95% interval is now the set of shifts that the same exact test does not
reject: every game's difference is shifted by d points, each map's total by d times its number of games, and d is kept
when the exact p is 0.05 or more (d tried every 0.1 point). Such an interval contains 0 exactly when p is 0.05 or more.
Every original p was re-computed at a shift of 0 and matches, and A10's own resampling intervals were re-computed and
match.

| Result | Estimate, points | Exact p | Interval used so far (maps resampled) | Interval from the exact test | Reading |
|---|---|---|---|---|---|
| A10 C1, strict matched minus doubled (420 games an arm) | +10.2 | 0.00013 | +5.5 to +15.5 | +5.0 to +15.4 | unchanged: found |
| A10 C2, harmful teammate (210 an arm) | -25.7 | below 0.00001 | -34.3 to -17.1 | -35.0 to -16.7 | unchanged: found |
| A10 H, soft halves (420 an arm) | -0.5 | 0.93 | -5.5 to +4.5 | -5.7 to +4.7 | unchanged: +12.4 still ruled out |
| A10 C1 minus H | +10.7 | 0.0052 | +4.0 to +17.9 | +3.5 to +18.0 | unchanged: found |
| **A10 R1, one run of 105 paired games** | +8.6 | 0.094 | **+1.0 to +17.1** | **+0.0 to +17.6** | **the interval now contains 0, as the test says** |
| A10 R2, one run of 105 paired games | +2.9 | 0.69 | -2.9 to +10.5 | -3.5 to +9.5 | unchanged: not found |
| Re-ask, Haiku Q1, the channel without the plan | +30.6 | below 0.0001 | +25.2 to +36.6 | +24.6 to +36.8 | unchanged |
| Re-ask, Haiku Q2, the real words without the plan | +21.6 | below 0.0001 | +15.3 to +28.1 | +15.0 to +28.0 | unchanged |
| Re-ask, Sol S1, the channel | +0.8 | 0.50 | -0.3 to +2.3 | -0.5 to +2.1 (too narrow; see below) | changes slightly: see below |
| Re-ask, Sol S2, the real words | +0.5 | 0.50 | 0.0 to +1.3 | 0.0 to +1.2 (too narrow; see below) | changes slightly: see below |
| Partial view P1, share minus share nothing | -7.6 | 0.22 | -18.1 to +2.9 | -18.5 to +3.1 | unchanged: "Ruled out" (upper end below +10) |
| Partial view P2a, share minus scrambled | +1.0 | 1.00 | -8.6 to +11.4 | -9.5 to +11.6 | unchanged: not found |
| A3b G, the gap | +2.9 | 0.79 | -11.4 to +16.2 | -11.9 to +17.7 | unchanged: not found |
| A3b T, the tie at the stronger search | +8.6 | 0.20 | -2.9 to +20.0 | -3.3 to +20.5 | unchanged: inconclusive; a gain of the weaker level's size (+12.4) is not ruled out |
| A3b E, equal computation | +3.8 | 0.63 | -7.6 to +15.2 | -8.3 to +15.6 | unchanged: not found |

**Where the readings change.**
- **R1.** The old interval left out 0 while the test did not find the gain; the new one, +0.0 to +17.6, contains 0. Its
  lower end sits at exactly 0 because 26 of the 35 maps have no difference at all: any shift below 0 moves all 26 the
  same way, and the exact test then rejects (p 0.027 at -0.1 points, against 0.094 at 0). So the end at 0 is a feature
  of these tied maps; what matters is that 0 is inside. R1 is "not found", and no sentence may quote its interval as
  excluding 0.
- **Sol, S1 and S2.** Sol stayed put more with the messages at only 4 of 385 moments and less at 1 (S1), and more at 2
  and less at 0 (S2). With so few changes, the shifted test's assumption (each map's total, less its shift, as likely
  above as below 0) fails, and its ends are too narrow. A bound that needs no such assumption: the effect is at most the
  share of moments where staying put rose, and the exact 97.5% upper limit of that count gives **at most +2.7 points
  (S1) and +1.9 points (S2)**. So the re-ask README's "the intervals rule out an effect larger than about 2 points"
  becomes **"an effect larger than about 3 points is ruled out"** (S1 sets it). The contrast with Haiku (+22 to +31
  points) is unchanged.
- **Every other reading stands.** The ends move by at most about 1.5 points, and no "found", "ruled out" or "not found"
  reading changes: H's upper end (+4.7) and P1's (+3.1) stay below their fixed margins (+12.4 and +10).

**Not redone here:** the November ties in S4 (the stronger-search tie, -10.5 to +10.5; the Haiku pair, -11.4 to
+10.5; one Haiku for both tanks; the Luna pair). Their intervals also resample maps; if the paper says a tie "rules out"
a size, that size should come from the same kind of inversion (a free computation on their saved rows).

## 2. How often 105 paired games catch A10's built-in gain (`outputs/detection.jsonl`)

**The problem.** "Team wins miss the gain at 105 games" rests on one run (R1: +8.6 points, p 0.094). **The fix.** A10
played all four strict pairings on the same 210 counted games, so new realistic runs can be drawn from them. Each
simulated run keeps maps 1-35, draws each map's 3 games with replacement from its 6 counted games, gives each game its
pairing by the plan's fixed coins, and runs the planned test (exact p below 0.05, estimate above 0). This is the plan's
own power model (A10 plan section 5), on the counted games instead of practice. **A resampling estimate**, not a new
experiment: it treats the 210 games as the population.

| Paired games in one run (COORD against DOUBLED) | Found: plan's model (10,000 runs at 105; 4,000 otherwise) | Maps redrawn too | Fresh coins each run |
|---|---|---|---|
| **105** (the usual size) | **74%** | 66% | 59% |
| 210 | 96% | 86% | 90% |
| 420 | 100% | 95% | 100% |

The average gain in these runs is +10 to +11 points (as in C1). Before the run, the plan gave R1 64-65% from practice.

**Reading.** At the usual 105 paired games, a realistic run finds this built-in gain **about 6 to 7 times in 10** (59%
to 74%, by the model); the one run actually played missed it. At 210 paired games it is found about 9 times in 10. So
the sentence "team wins miss it at 105" is replaced by: "at 105 paired games, a run finds it about two times in three
(a resampling estimate from the games played); the one run played missed it". R2 (COORD against a team whose second
tank picks by its own coin, half the gain): found 23% to 49% at 105 paired games.

## 3. An interval for the 81.7% head-to-head replication (`outputs/duels.json`)

The claim (S3) was stated on the first 674 decided duels (80.7%) and repeated on the 739 later decided duels, the 11
pairs with Sonnet or GLM: the agent with more solo kills won **604 of 739 (81.7%)**, re-counted here from the saved rows.

- **95% interval, the 35 maps resampled** (10,000 draws, seed 1, the duel folders' rule): **78.6% to 84.7%**.
- Beside it, **the 11 pairs resampled**: **70.4% to 90.4%**. This is the more cautious interval, because the claim is
  about pairs of agents and pairs differ much more than maps do. In 10 of the 11 pairs the agent with more solo kills
  won more of the pair's games (the exception: Luna leads Sonnet).
- **Reading:** the replication holds with either interval: both lie well above 50% and both contain the first set's
  80.7%.

## Files

- `tools/review_stats.py`: the code (docstring gives each method).
- `outputs/intervals.jsonl`, `outputs/detection.jsonl`, `outputs/duels.json`: the outputs as run.
- Draft: `paper/draft.md` VI.121 (intervals), VI.122 (detection), VI.123 (duel interval).
