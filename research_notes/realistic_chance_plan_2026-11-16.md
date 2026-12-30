# Plan, fixed before any number: same target against a chance level that accounts for distance, and noise at a few games an arm (16 Nov 2026)

**The author's yes:** 16 Nov, about 2:00 pm ET, to "three more free checks the reviewers named". **Cost:** none; saved game
records only, no model, no replay. **Reviewers' requests:** `research_notes/blind_review_2026-11-16/review_statistics.md`
7(b) items 7 and 9; `review_evaluation.md` 4.4 and 7(b) items 4 and 9.

## Dropped: the tiered contest

- The simulation the reviewers asked for (a solo screen, then head-to-head games within tiers, against a full round
  robin, on disjoint maps) was already run on 15 Nov: `results/2026-11-15-games-planning`, draft VI.41, exploratory.
  - At 177 duels an arena, two arenas on different maps agree on the order 47% of the time; spreading the games evenly
    needs about 560 duels for that.
  - Counting a solo game as half a duel (one model answering instead of two), the tiers use about a third fewer model
    games.
- Running it again on the same data adds nothing. The account the reviewers read lacked this figure. The paper gives it,
  still marked exploratory (chosen after the planned scheme failed).

## Part A: same target with a realistic chance level

**Question.** The paper reports how often both teammates go for the same enemy, above what chance gives. The chance
level so far assumes each tank picks at random among the enemies its own text offers. But players go for the nearest
target (86.8% in the free-for-all), so two tanks near each other share targets without coordinating. Does the measure
still detect the designed rules, and where do Haiku and talk stand, against a chance level that accounts for distance?

**Data** (maps 1-35; one game a map and variation; the same archives as the published values):
- the Haiku pair through the command line, 105 games (variations 6-8; variation 6 is the talk test's no-talk arm);
- the heeding script team, 105 games;
- the Haiku pair through the API, 35 games (variation 6, 2 Nov);
- the careful, splitting, guard-and-hunt and focus-fire script teams, 35 games each (variation 6);
- the talk test's talk arm, 35 games (variation 6).

**Unchanged definitions** (`results/2026-11-14-group-additions/tools/group_text.py`, `results/2026-11-14-team-fixes/
tools/team_more.py`):
- *goes for:* the enemy a tank fires at in place through a clear line of fire, or the enemy whose firing spot it drives
  to;
- *offered:* the enemies with a clear shot in the tank's LINES OF FIRE, or with a spot in WHERE TO SHOOT FROM;
- *turns counted:* turns where both teammates go for an enemy; *same:* the two enemies are the same.

**Nearness** (as in the free-for-all study, `results/2026-11-13-ffa-targets`): a clear shot now comes before any spot,
ordered by the shot's distance; spots come next, ordered by the time to get there that the text states. Ties keep the
order of the text.

**Chance levels:**
- **Old (uniform):** each tank picks at random among its offered enemies. Recomputed to reproduce the published values.
- **New, primary (each tank's own habits, independent):** for each team, the share of picks at each nearness rank (1st,
  2nd, 3rd, 4th or later) given the number offered (1, 2, 3, 4 or more), pooled over the two tanks and fitted on the
  counted turns. A turn's chance is the sum, over enemies offered to both, of the two tanks' probabilities of picking that
  enemy. The "4th or later" share is split evenly among the enemies it covers. The fit is redone in every resample.
- **New, literal (nearest first):** each tank picks its nearest offered enemy; a turn's chance is 1 if the two nearest
  are the same, else 0. This is the reviewers' wording; it treats a team that often skips its nearest as anti-coordinated,
  so it is secondary.
- **Not used: a time shift.** Enemies move every turn, so pairing one tank's choice with its teammate's a few turns later
  removes exactly the shared geometry the new level must keep; two independent scripts would look coordinated.

**Reported for each team:** same target, the three chance levels, above chance under each with a 95% interval (maps
resampled with their variations, 10,000 draws, seed 1), counted turns, and the share of picks that are the nearest.
**Paired:** Haiku pair minus heeding scripts (105 games), talk minus no talk (35), each under each level.

**Checks before reading any result:**
- the old level reproduces the published values: Haiku pair (105) +3.7, heeding (105) +2.5, their difference +1.2 (-2.0
  to +4.3); the 35-game values of the team-control report (Haiku API +6.5, no talk +2.6, talk +0.3, careful +1.5,
  heeding +2.5, splitting -7.8, guard +3.9, focus +9.1); talk minus no talk -2.3 (-7.7 to +2.8). Any mismatch stops the
  analysis until explained;
- broken on purpose, on the heeding team's texts: (a) both tanks' picks redrawn independently from the fitted habits must
  give about 0 above the primary level (within ±1.5 points over 20 redraws); (b) the second tank copying the first's
  pick on half of the turns where both are offered it must give a clear positive excess.

**Predictions:**
- **PA1 (decides whether the measure stays):** under the primary level, the splitting team is below chance and the
  focus team above, each interval excluding 0.
- **PA2:** under the primary level, the heeding (105) and careful (35) teams are within ±3 points of chance, with 0
  inside the interval.
- **PA3:** under the primary level, the Haiku pair (105) is within ±4 points of chance, and Haiku minus heeding has 0
  inside the interval.
- **PA4:** under the primary level, talk minus no talk has 0 inside the interval.
- **PA5:** the literal level gives the same signs as the primary for splitting (below) and focus (above).

**What each outcome changes:**
- PA1 and PA2 hold: the paper reports same target against the primary level (old level in the appendix), and states
  that it still detects both designed rules and puts non-coordinating scripts at chance.
- PA1 holds, PA2 fails: the habits model is not a calibrated chance level; the paper keeps team-against-script
  comparisons (Haiku minus heeding) as the measure and reports both levels.
- PA1 fails: the measure cannot detect designed coordination once distance is accounted for; the paper drops "above
  chance" and keeps same target only as a description.
- PA3 and PA4 set the wording of the Haiku and talk sentences.

## Part B: noise at the sample sizes of the closest earlier work

**Question.** BattleAgentBench (Wang et al., 2024; the same game) removed its message channel and reported single
averages: API models play each stage 3 times, open models 5 times (p11), so a Level 3 average rests on 9 or 15 games, if
the ablation used the same counts (the paper does not say). Changes it reports (Tables 4 and 5, checked in the PDF on 15
Nov): Claude 3.5 Sonnet 7.2 to 4.9 (-32%), GPT-4o-mini 4.1 to 3.8 (-7%), Llama3-8B 1.0 to 0.7 (-30%), GLM-4-flash 1.0 to
3.0 (+200%). How large are differences between two arms with no real difference at such sizes, in our game?

**Data:** the only games played twice under the same rules: the Haiku pair on maps 1-35, variation 6, through the API (2
Nov) and the command line (14-15 Nov). The route differs, so this bounds the noise from above.

**Draws** (100,000 for each size, seed 1): k maps at random, k = 3, 5, 9, 15.
- **Same maps** (primary; BattleAgentBench plays both arms on the same stage layouts): the mean over the k maps in one arm
  minus the mean over the same k maps in the other.
- **Different maps:** 2k distinct maps, k for each arm.

**Measures:** team kills a game (the closest to their score) and wins. For kills: the middle 95% of the difference, in
kills and as a share of the mean; the share of draws differing by 7% or more and by 30% or more. For wins: the share of
draws whose win counts differ.

**Predictions:**
- **PB1:** at 3 games an arm on the same maps, the two arms' kills differ by 7% or more in at least 40% of draws.
- **PB2:** at 9 games an arm on the same maps, a difference of 30% or more appears in under 5% of draws.
- **PB3:** at 3 games an arm on the same maps, the win counts differ in at least 40% of draws.

**What it changes:** one sentence where the paper discusses BattleAgentBench, saying which of its changes are within the
noise of our game at its sample sizes. Their score is not our team kills, so the comparison is loose and the paper says
so. If their large changes (about 30%) lie outside our noise at 9 games, the paper says that, and claims noise only for the
small ones.

## Output

- `results/2026-11-16-realistic-chance/tools/realistic_chance.py`, `outputs/realistic_chance.txt`, `README.md`.
- The draft's Part VI gets a block in the same commit; the plan for the workshop paper gets the wording change if any.
