# A10: a positive control for team wins (pre-registration)

Written Sun 13 Dec 2026, about 2:20 am ET, after the practice games and before any counted game. Revised about 11 am
ET after the first independent check (section 13) and about 5 pm ET after the second (section 14). **Registered.** A
third independent check (Sun 13 Dec, about 5:18 pm ET) found the second check's three blocking problems fixed and
nothing blocking; two sentences were then corrected (section 3.2's practice ordering; section 6's line for C1 minus H
reversed). The registered version is the commit that adds this paragraph, made before any counted game; the counted
run is pinned to it (section 9). After that commit this file is not edited; changes go into dated amendments at the end.

**What it serves.** S4 (team wins) in `docs/paper_plan.md`, and addition A10 there: "a scripted or search team built so
that coordination must pay, against the same players without it, to show that team wins can catch coordination when it
exists". Both WMAC reviewers raised it first: one asked for a planner that assigns roles over several steps, as a check that
the benchmark detects coordination when it exists; the other could not tell whether team wins miss coordination in
general or whether this planner has little coordination to offer. (Reviewer quotes reworded for the public release.)

**What it changes nothing in.** The game is the base game: no rule is changed, so this is not one of the
"coordination-reward variants" the paper plan's "What not to do" rules out. The need for coordination is built into the
players, not into the game. No prompt changes (the scripts read prompt v1.2's turn text), `battle-city/` is untouched,
and every game is deterministic and replays exactly.

**Cost.** No model is called and no key is used. Every game runs on the laptop at `nice -n 10`, one game at a time,
in steps under 2 minutes: $0 (section 10).

## 1. What a positive control must show here

S4 says that a gap in team wins cannot be credited to coordination without a reference team that does not coordinate.
Its evidence is null: the joint search gains nothing at equal computation, the Haiku pair ties two scripts that never
plan together, and the armor variant built to reward coordination was inconclusive. A reader cannot tell "team wins
cannot see coordination" from "these teams coordinated too little to show".

A positive control answers the first half of that question. It needs a team **built so that coordination should
pay**: in its reference, half the enemies are nobody's job. That mechanism exists by construction; whether it changes
how often the team wins is what the control measures (practice: +11.4 points, from the best of five splits, so
exploratory). It also needs a reference made of **the same players** (the same individual skill and the same
computation) that lacks only the coordination, and enough games that wins can show a gain if they can. If wins catch
it, the paper can say that team wins, with a reference team of the same players, catch the gain of such a split, at
that size. The S4 nulls then bound how much those teams' coordination added to wins; they do not show that there was
none. If wins do not catch it, the paper says so.

## 2. Words used here

- **Map, variation, pair:** as in A3b. A map is one of the 35 stages; a variation is the game's seed; the map is the
  unit of analysis. **Points:** percentage points of games won.
- **Arm:** the games one side of a contrast pools. At 210 games a pairing, C1's matched arm is the 420 games of AB and
  BA, and its doubled arm the 420 games of AA and BB.
- **Heeding team (heed):** November's two heeding scripts (`results/2026-11-14-team-fixes/tools/team_pairs.py`,
  `Script("heed")`): the careful hint follower, holding fire when LINES OF FIRE names its teammate first in a way its
  bullet could leave. Both tanks cover the whole board. Every team below is built on this script.
- **The two sets of enemies:** the turn text letters the enemies A, B, C ... in the order they first appear in a turn
  text, and a letter always means the same tank (`python/battle_city_bench/llm/prompt.py`, `Labels`; both teammates
  read the same letters, `run.py` line 386). **Set A** is the enemies lettered A, C, E, ..., **set B** those lettered B,
  D, F, .... An enemy destroyed before any turn text listed it gets no letter and is in neither set, and each enemy
  after it gets the letter one place earlier, so the sets are not exactly the 1st, 3rd, 5th ... enemies to enter. This
  is rare: 9 of the 2,201 enemies that entered the 140 strict games of practice variation 26 (0.4%, in 7 games). So a
  stage's 20 enemies split into sets of about 10, not always exactly 10.
- **Strict letter specialist** (`tools/pc_teams.py`, team code `sp`): the heeding script with two changes. Its reader
  hides the other set's clear shots and firing spots (November's splitting reader, keyed on the letter instead of the
  half of the board), and it never fires when LINES OF FIRE names an enemy of the other set first in a way its bullet
  could leave (November's heeding rule, applied to those enemies as well as to the teammate; the log's plan says
  "Held: not mine."). Dodges and RIGHT NOW orders are read as before, but the fire rule still applies to them. So a
  specialist never fires when an enemy of the other set is first in its line. It still destroys enemies of the other
  set that drive into its fire (a bullet fired at its own set, or one already in flight), and with a grenade. This is
  common: on practice variation 26 the doubled pairings destroyed 4.17 enemies a game of the set nobody hunts, against
  5.69 of the hunted set (section 4, the description).
- **Pairings** (P1's set first): **matched** pairings AB and BA (the tanks cover different sets); **doubled**
  pairings AA and BB (both cover the same set, and the other set is nobody's job).
- **Soft-split team** (team code `half`): November's splitting players unchanged (`Script("split", 0)` covers the left
  half of the board, columns under 13, and `Script("split", 1)` the right half). Each hides the clear shots and firing
  spots of enemies on the other half (dodges and RIGHT NOW orders are not hidden), but has no rule against hitting
  them: unlike a strict specialist, it never holds fire because an enemy of the other half is in its line. Matched
  pairings half-LR (November's splitting team exactly) and half-RL; doubled pairings half-LL and half-RR; P1's half
  first. It differs from the strict letter specialists in two ways: it divides the board by halves instead of the
  enemies by letters, and it has no rule against firing at the other half's enemies. A difference between the two
  splits' gains is not credited to either one alone (H and C1 minus H, section 4).
- **Harmful-teammate team (ff):** the heeding team, except that a tank whose answer is not a dodge or a RIGHT NOW order
  turns to its teammate and fires whenever LINES OF FIRE names the teammate first. A hit freezes the teammate for 1 s.
- **Realized teams** (section 4): the teams a benchmark would field, each playing one pairing per game, chosen by fair
  coins fixed now: **COORD** (tank 2 takes the set tank 1 did not), **DOUBLED** (tank 2 takes the same set) and
  **INDEP** (tank 2 picks by its own coin).

## 3. The candidates: what the repo already has, and what practice showed

### 3.1 Already in the repo (not proposed again)

| Candidate | Where | What it showed |
|---|---|---|
| Role assignment: one tank guards the eagle, one hunts, against two hunters | `2026-11-15-team-control` (35 games); base-game rows in `2026-11-18-coordination-control/outputs/counted/games` (105) | Guard and hunt 51 wins of 105, the heeding team (two hunters) 59, two guards 48. On variation 6: 15 against 18; base lost 4 against 9, both tanks out 16 against 8. No gain: guarding changes how the team loses, not how often. |
| Dividing the board by halves (soft) | `2026-11-14-team-fixes` | 15 against 18 of 35 for the heeding team. |
| Focus fire (both go for the same enemy) | `2026-11-15-team-control`, `2026-11-18-coordination-control` | 15 against 18 of 35; 56 against 59 of 105. Same target 9.1 points above chance; 1.83 fewer kills. |
| Teammates that ignore the warning about each other | `2026-11-14-team-fixes`, VI.58, VI.78 | 6.0 freezes of the teammate a game against 1.1; 17 against 18 wins of 35. |
| One-step joint search against the same search planning each tank alone | `2026-11-15-positive-control`, `2026-11-16-strong-control`, `2026-12-08-team-gap-repeat` | Weaker search +12.4 (Nov) and +10.5 (Dec); stronger search +0.0 and +8.6 (-2.9 to +20.0, inconclusive); at about equal computation the separate search wins more (+11.4 Nov, +3.8 Dec). With both holding fire, +6.7 (-1.9 to +15.2). |
| A rule that rewards coordination (armor tanks need both tanks' hits) | `2026-11-18-coordination-control` | +12.4 points relative to the base game (-1.9 to +26.7), inconclusive; paired hits 2.77 against 2.66 a game. |
| Partial view with shared sightings | `2026-12-08-partial-view-test` | Share 35, share nothing 43 of 105: "Ruled out". |
| A multi-step joint planner | none | Not built (section 3.3). |
| A team that harms itself on purpose | none | New (practice below). |

### 3.2 Practice games (variations 26-28; never counted; exploratory)

Played on the laptop on Sun 13 Dec, 1:13-1:47 am ET, one game at a time at `nice -n 10`, in 18 calls of under 2
minutes each: 2,310 practice games plus 70 identity games (section 8), all replayed exactly (0 problems). Two timing
games before them (map 1, variation 6, 1:10 am) are not used. Each of five candidate splits was played under all four
pairings on maps 1-35 x variations 26-28 (105 games a pairing). Rows: `practice/rows.jsonl`; summary:
`practice/summary.txt`; logs (no turn texts): `practice/runs_practice.tar.xz`.

**Built-in gain** = matched minus doubled pairings, per game (W_XY + W_YX - W_XX - W_YY) / 2, so each tank covers each
set (or half) equally often on both sides. Interval and exact sign-flip p by map, as in A3b.

| Split | Wins of 105: XY, YX, XX, YY | Built-in gain, points (95% interval) | Exact p | Chance a counted run finds it (C1 alone; `practice/power.txt`), 105 / 210 games a pairing: fixed maps; maps redrawn too |
|---|---|---|---|---|
| Soft halves (`half`, November's splitting script in each seat) | 44, 29, 35, 31 | +3.3 (-2.9 to +10.0) | 0.41 | 2% / 1%; 8% / 12% |
| Soft letters (`par`) | 26, 36, 19, 23 | +9.5 (+4.8 to +14.3) | 0.0006 | 56% / 83%; 57% / 78% |
| Strict halves (`sh`) | 38, 11, 21, 12 | +7.6 (+2.4 to +12.9) | 0.014 | 45% / 68%; 48% / 59% |
| **Strict letters (`sp`)** | **21, 12, 5, 4** | **+11.4 (+4.8 to +18.6)** | **0.003** | **92% / 99%; 79% / 87%** |
| Strict letters that still fire on dodges and RIGHT NOW (`sdp`) | 24, 21, 13, 15 | +8.1 (+2.4 to +14.3) | 0.019 | 40% / 64%; 43% / 56% |

**Harmful teammate:** heed 61 wins of 105, ff 32: **-27.6 points (-38.1 to -17.1), p 0.00002**. The ff tanks freeze
their teammate about 10 times a game (the heeding team 1.1).

**What practice suggests (exploratory, not a result).** The five splits were compared after looking at them, so their
gains are leads, not findings. Their gains ranged from 3.3 points (soft halves; -2.9 to +10.0) to 11.4 (strict
letters). Among the four pure splits, letters gained more than halves at both strictness levels (11.4 against 7.6; 9.5
against 3.3), and strict gained more than soft for both ways of dividing (11.4 against 9.5; 7.6 against 3.3); but
neither difference alone explains the whole ranking (soft letters, +9.5, gained more than strict halves, +7.6), and
these are best-of-five practice leads. So practice does not say why one split gains more than another. The counted run tests the soft halves
again on new games (H, section 4) and compares the strict letters with them on the same games (C1 minus H), instead of
quoting the practice figures. Every specialist team is far weaker than the
heeding team (the strict matched pairings won 16% against the heeding team's 58%); the control measures a difference
between two kinds of team, not a level of play. In the paper, the five splits' practice gains go to an appendix,
labelled exploratory.

### 3.3 Judged and not chosen

- **Guard and hunt against two hunters:** no gain exists (51 and 48 against 59 of 105); not a positive control.
- **Soft halves and soft letters as the positive control:** gains of 3.3 and 9.5 points; a counted run finds them 2%
  and 56% of the time at 105 games a pairing, 1% and 83% at 210 (with the maps redrawn too: 8% and 57%, 12% and 78%).
  The soft halves come back as the secondary test H.
- **A deeper joint planner against the same planner apart, at matched computation:** the one-step version gained 0 to
  9 points at the stronger level and lost to more futures at equal computation (+11.4 and +3.8 for the separate
  search), so no built-in gain is expected. It needs new search code, AWS machines and about 6 machine-hours an arm,
  and its practice spread cannot be measured on the laptop in steps under 2 minutes. Not chosen.
- **A rule that makes splitting pay:** the paper plan rules out new coordination-reward variants, and the armor variant
  was inconclusive.
- **The harmful teammate alone:** a large, certain effect, but a team that shoots its teammate is sabotage, not a lack
  of coordination. It is kept as the negative-direction control beside the chosen design (C2), not as the positive
  control.

### 3.4 The choice, and its known bias

**Chosen: strict letter specialists, matched against doubled pairings, with the harmful-teammate control beside it and
the soft split as a secondary test.** The strict letters have the largest built-in gain, the most consistent one
(+15.7, +5.7 and +12.9 points on the three practice variations) and the highest chance of a clear answer. The design is
fair by construction: in the matched and the doubled pairings every tank runs the same code, covers set A half the time
and set B half the time, and computes nothing extra. Only how the two tanks' sets fit together differs. It is also what
the reviewers asked for in its simplest form: a team that assigns roles, against the same players without the
assignment.

It was picked as the best of five splits on the same practice games, so its practice gain probably overstates the true
one. Section 5 gives the chances under smaller gains too; this is why the counted run plays 210 games a pairing.

## 4. Predictions and tests (fixed now)

All counted games: maps 1-35 x variations 29-34, **210 games a team**, every team on every game (section 7).

**The family** (Holm over the two):
- **C1, the positive control:** matched minus doubled strict-letter pairings: **420 matched games (AB and BA) against
  420 doubled games (AA and BB)**, on the same 210 map-variation games. Per game (W_AB + W_BA - W_AA - W_BB) / 2, a
  whole number of half games. **Prediction: above 0.** (Guess, not part of the test: +5 to +15 points.)
- **C2, the negative-direction control:** ff minus heed, **210 games against 210**, paired by game. Per game
  W_ff - W_heed. **Prediction: below 0.** (Guess: -15 to -35 points.)

**Secondary, outside the family: H, the soft split** (unadjusted p; read on its own and with C1). Written before any
counted game, with its prediction, reading and power:
- **H:** matched minus doubled soft-split pairings, **420 games (half-LR and half-RL) against 420 (half-LL and
  half-RR)**, on the same 210 games. Per game (W_LR + W_RL - W_LL - W_RR) / 2. H's players differ from C1's in two
  ways (halves instead of letters, and no rule against firing at the other half's enemies), so H is read on its own
  and beside C1, never as the effect of one of the two.
- **Prediction: small:** H's interval's upper end below C1's margin, +12.38 points (13 games of 105; 26 games of 210).
  Practice, exploratory: +3.3 points (-2.9 to +10.0), p 0.41, at 105 games a pairing. (Guess: 0 to +6 points.)
- **H is read in this order; the first reading that applies is the result:** (a) **small, as predicted:** the upper end
  below +12.38 points (if its exact p is also below 0.05, the sign is reported beside it); (b) **found, and not small:**
  exact p below 0.05, the estimate above 0, and the upper end not below the margin; (c) **inconclusive.**
- **C1 read with H** (`pc_report.read_dose`), the first that applies: **not shown** if C1 is not (a); **shown** if C1
  is (a) and H is (a): wins catch the strict letter split, and a gain of the margin's size is ruled out for the soft
  half split; **not shown, both found** if H is (b); **not shown, the soft split's size left open** if H is (c).
  **Prediction: shown.** "Shown" compares each split with the margin, not the two splits with each other, and the
  splits differ in two ways, so it does not say which difference matters. Only C1 minus H compares the two splits.

**Secondary, outside the family: C1 minus H, the two splits compared** (unadjusted p). Written before any counted game,
with its prediction, reading and power:
- **C1 minus H:** on each of the 210 games, C1's statistic minus H's, (W_AB + W_BA - W_AA - W_BB) / 2 - (W_LR + W_RL -
  W_LL - W_RR) / 2, in half games, so the two splits are compared on the same games. The test and the interval are
  C1's (each map's sum times 2; a fresh `random.Random(20261213)`).
- **Prediction: above 0.** Practice, exploratory: +8.1 points (8.5 games of 105; -1.9 to +18.1), exact p 0.16; the
  strict letters were the best of five splits, so this probably overstates it.
- **Read in this order; the first reading that applies is the result:** (a) **found:** exact p below 0.05 and the
  estimate above 0: the strict letter split gains more in wins than the soft half split. The two differ in how the
  enemies are divided and in the hold-fire rule, so the gap is not credited to either one. (b) **reversed:** exact p
  below 0.05 and the estimate below 0. (c) **not found:** the two splits' gains are not told apart; this does not show
  that they are equal.
- **Power** (section 5): low. If both practice gains hold, a counted run finds it in 5% of runs with fixed maps and 27%
  with the maps redrawn. The likely result is (c), and the paper then does not say which split gains more.

**Planned, outside the family** (unadjusted p; each read on its own): the realized teams on the first 105 games
(variations 29-31), as a benchmark would field them, with their win rates. The coins are fixed now
(`tools/pc_draws.py`, `random.Random(20261213)`, maps 1-35 within variations 29, 30, 31; table SHA-256
`5320f14ca1c3f23552f77c946a4a36e055246fc2c181cf32f0db8d7dd89d1e33`; the independent team doubles up in 47 games). The
draws only pick which already-played strict pairing each team uses; they cannot change a game. Tank 1 plays set A in
66 of the 105 games. This is harmless: on each game the three teams share tank 1's set, so each contrast compares
pairings with the same tank 1 (AB against AA, or BA against BB); the imbalance only weights the A-led comparison more,
in every team alike.
- **R1:** COORD minus DOUBLED, 105 games against 105. Prediction: above 0.
- **R2:** COORD minus INDEP, 105 games against 105. Prediction: above 0. (INDEP plays the same pairing as COORD except
  in the 47 games where it doubles up, so R2 counts only those games. Its expected size is about 45% of R1's if every
  game gains alike (47 of 105), and 50% and 46% in the two power models of section 5, not half by construction.)
- **Each is a single run** of 105 paired games: one draw of what a benchmark would see. The number that answers "how
  often is this split's gain caught at 105 games" is its power (section 5: R1 64% with fixed maps and 65% with the
  maps redrawn, R2 23% and 35%, if the practice gain holds, which the selection probably overstates); the run shows one
  outcome beside it. The report prints each team's wins of 105 (from practice, about 18 for COORD,
  5 for DOUBLED and 11 for INDEP).

**Described, not tested (fixed now):**
- **Enemies of each set destroyed a game**, by team, and pooled for the matched and the doubled strict pairings, read
  from the turn texts (`pc_report.destroyed_by_set`: an enemy counts as destroyed when its letter was on the field in
  some turn text and is not in the game's last one; in a won game, every enemy seen). **Expected:** the doubled
  pairings destroy fewer enemies of the unhunted set than of the hunted set; the matched pairings destroy the two sets
  about equally (set A enters first, so it may be a little higher). The report prints both differences. Practice
  variation 26 (the four strict pairings replayed with turn texts, 140 games, each equal to its practice game): doubled
  4.17 of the unhunted set against 5.69 of the hunted set; matched 6.86 of set A and 6.36 of set B
  (`tools/practice_replay.py sets`; `practice/sets_v26.txt`). This describes whether the specialists hunt as designed;
  it is not a test.
- Each team's wins, base lost, both tanks out, team kills, teammate freezes, answers held for the teammate and held as
  "not mine".
- How long each set's enemies stay on the field (from the turn texts): kept as a description only. It does not
  separate the arms and is not read as a check of the mechanism, because an enemy's time on the field also depends on
  how long its game lasts.

**The test:** the exact two-sided sign-flip test by map of A3b (`tools/pc_stats.py`, `exact_p`): each map's statistic
is the sum over its variations, times 2 for C1 and H so that every statistic is a whole number; the p value is the
share of all 2^35 sign flips whose total is at least as far from 0 as the observed total, by convolution.

**The interval:** A3b's rule, unchanged (`pc_stats.interval`, checked against A3b's own `interval_games` by a test):
10,000 resamples of the 35 maps with replacement, each map with its variations; a fresh `random.Random(20261213)` per
contrast; the totals sorted and numbered from 0; the ends are the totals at positions 250 and 9,749.

**When a prediction holds:** the Holm-adjusted p (C1, C2) or the unadjusted p (H, C1 minus H, R1, R2) is below 0.05 and
the estimate has the predicted sign; for H's "small", the upper end is below the margin. Every rule compares whole (or
half) games, never rounded points.

**The margin.** The joint search's 15 Nov gain at the weaker level: 13 games of 105, +12.38 points (the same margin A3b
used for the tie). At 210 games a pairing a gain that large is ruled out only when the interval's upper end is
strictly below 26 games of 210 (25.5 counts; 26 does not).

**C1 is read in this order; the first reading that applies is the result:**
- (a) **found:** Holm p below 0.05 and the estimate above 0;
- (b) **reversed:** Holm p below 0.05 and the estimate below 0; the result is held until the players are checked
  (section 6);
- (c) **not found, and a gain of the margin's size ruled out for this team:** the interval's upper end below +12.38
  points;
- (d) **inconclusive.**

**C2:** (a) found (Holm p below 0.05, below 0); (b) reversed; (c) not found. **R1, R2:** found, reversed, or not found
in this one run of 105 paired games.

## 5. How often these come out (computed now, from practice)

`tools/pc_power.py`, 2,000 simulated counted runs each (`practice/power.txt`; rerun about 10:47 am ET with the same
output, and about 4:50 pm ET with C1 minus H and the candidates' redrawn-map figures added, every earlier figure the
same). The main model keeps maps 1-35, as the counted run does, and draws each map's new games from its three
practice games with replacement; A3b's model also redraws the maps. "Gain" is the true C1 gain as a share of the
practice estimate (+11.4 points); a smaller gain is simulated by letting matched and doubled trade places on some games,
which keeps the noise.

| Games a pairing (C1: games an arm) | True C1 gain | C1 found, fixed maps | C1 found, A3b's model | C2 found |
|---|---|---|---|---|
| **210** (variations 29-34; 420 against 420) | as in practice | 99% | 88% | 99-100% |
| 210 | three quarters | 89% | 79% | 99-100% |
| 210 | half | 52% | 55% | 99-100% |
| 105, for comparison (variations 29-31; 210 against 210) | as in practice | 91% | 79% | 97-100% |
| 105 | three quarters | 61% | 59% | 97-100% |
| 105 | half | 29% | 31% | 97-100% |

**H at 210 games a pairing**, at its practice gain (+3.3 points): its upper end falls below the margin (the prediction
holds) in 71% of runs with fixed maps and 64% in A3b's model; it is found above 0 in 1% and 12%; C1 read with H is
"shown" (C1 found and H small in the same run; "dose" in `practice/power.txt`) in 71% and 57%. At 105 games: H small
56% and 54%, "shown" 51% and 44%.

**C1 minus H**, at both practice gains: found in 5% of runs with fixed maps and 27% with the maps redrawn at 210 games a
pairing (7% and 21% at 105); at three quarters of C1's practice gain, 1% and 14%. The test is by map, and in practice
the gap between the two splits changes sign from map to map (map 1 +5 half games over its three games, map 23 -3).
With fixed maps every map keeps its practice gap in every simulated run, so more games a map do not make the maps
agree, and the found rate even falls from 105 to 210 games.

**R1 and R2**, each one run of 105 paired games, if the practice gain holds: R1 found 64% (fixed maps) and 65% (A3b's
model), R2 23% and 35%. Expected wins of 105: COORD about 18, DOUBLED about 5, INDEP about 11.

So at 210 games a pairing, a gain the size practice showed is found almost always (99% with fixed maps, 88% with the
maps redrawn), three quarters of it about 4 times in 5 (89% and 79%), and half of it about half the time (52% and
55%). Because the split was the best of five, a smaller true gain is likely
(section 3.4).

## 6. What each result means for S4 and the paper (written before the data)

**C1 (a), found, with C2 (a):** S4 gains its positive control. **The reading, fixed now:** "With a reference team of
the same players, team wins catch the gain of a split built so that coordination should pay: X points (Y games an arm).
The S4 nulls bound how much those teams' coordination added to wins; they do not show that there was none." Proposed
wording for the draft: "Team wins can catch coordination when the reference team is made of the same players: two tanks
that each hold fire whenever an enemy of the other tank's set is first in line win X points more when their sets differ
than when they overlap (planned; 420 games against 420), and a team whose tanks shoot each other loses Y points (210
games against 210)." With H (a), add: "Two tanks that divide the board by halves, with no rule against firing at the
other half's enemies, gain Z points, and a gain of +12.4 points is ruled out for them." The two splits differ in two
ways, so this does not say which difference matters. Only if C1 minus H is (a) may the paper add that the strict letter
split gains W points more than the soft half split, again without crediting either difference. The main claim's
conditional clause (paper plan section 3, "Only if P works, add ...") could then read, as a proposal for the author, "and
that when the tanks' roles must fit together, the same checks detect the gain of a split built so that coordination
should pay". The claim keeps "in one tank game".

**C1 (b), reversed:** the result is held until the players are checked. The doubled pairings cannot hunt half the
enemies, so a reversal is a validity surprise: before anything is reported as a result, the logs are read for what
the players did (held "not mine" answers, the enemies of each set destroyed). The result is reported either way.

**C1 (c), not found and the margin ruled out:** this one built-in split gains less than +12.4 points in wins. It is
not read as "built-in coordination is worth little", in general or in this game: it is one team, whose gain depends on
how its roles are drawn. S4 keeps its limitation as it stands, and the control goes into T2 as a row: a split built so
that coordination should pay (practice +11.4 points, best of five, exploratory), whose gain in wins was not found at
420 games an arm, with a gain as large as the joint search's 15 Nov gain ruled out.

**C1 (d), inconclusive:** S4 keeps its limitation. The paper reports the control as inconclusive and uses it as a T2
row: a split built so that coordination should pay (practice +11.4 points, best of five, exploratory) was not told
apart from its doubled reference at 420 games an arm (with the chance section 5 gave it).

**C2 (a):** one sentence in S4 and an appendix line: wins catch a large change in how teammates treat each other, so
the score is not blind to teammates. **C2 (b) or (c):** a validity surprise (practice gave -27.6 points with p
0.00002); stop and check the ff player before reading anything else.

**H, C1 read with H, and C1 minus H:** all secondary; they go into the appendix and one clause of S4 whatever they
show. Shown: the clause in C1 (a) above. Not shown because H is found too: wins catch both splits, and the paper says
so. H inconclusive: the soft split's size is left open, in half a sentence. C1 minus H found: half a sentence that the
strict letter split gained more, naming both differences. C1 minus H reversed: half a sentence that the soft halves
gained more on these games, naming both differences. C1 minus H not found (the likely result, section 5): the
paper does not compare the two splits' sizes. No reading credits a difference between the splits to the hold-fire rule
or to dividing by letters, and none says that the S4 teams had nothing to coordinate.

**R1 and R2** become T2 rows whatever they show: how often the gain of a split built so that coordination should pay
(practice +11.4 points, best of five, exploratory) is caught at the usual 105 paired games, against a team that doubles
up (R1) and against a team that picks its set by its own coin (R2). The row's number is the power from section 5 in
both models, at the practice gain, which the selection probably overstates (section 3.4); the single run is reported
beside it with the teams' win rates.

**The practice splits** (section 3.2) go to an appendix, labelled exploratory.

Whatever comes out is reported; no result is dropped. A null goes in as half a sentence plus an appendix line.

## 7. The games and the variations

- **Teams:** sp-AB, sp-BA, sp-AA, sp-BB (C1, R1, R2), half-LR, half-RL, half-LL, half-RR (H), heed and ff (C2): 10
  teams. Two tanks, turn mode, 30 frames an answer, at most 180 s, hints on: November's team settings, through the same
  `run_episode` call. Turn texts are logged.
- **Games:** maps 1-35 x variations **29-34**: 210 games a team, **2,100 games**. Games an arm: C1 and H 420 against
  420, C2 210 against 210; R1 and R2 use variations 29-31 only (105 against 105, drawn from the strict games).
- **Variations.** The paper plan reserves **26-34 for A10** (26-28 practice, 29-34 counted) and sends every later
  design in our engine to variations 35 and above, except 91 (`docs/paper_plan.md`, amended Sun 13 Dec). This plan
  used 26-28 for practice (2,310 games, archived here). The variation check (`tools/variation_check.py`: A3b's check,
  unchanged, with the reserved set replaced, plus every December results folder in the working copy) found no
  recorded game on 26-40 on Sun 13 Dec, about 1:14 am ET, before any practice game, and none on 29-34 at about 2:10 am
  and again at about 10:57 am ET (section 11; `practice/variation_check_29-34.txt`). Its positive control (variations
  17-19) found A3b's games (401 records). Since the second independent check it leaves out only this folder's
  `practice/` (before, the whole A10 folder), so an earlier counted attempt anywhere else is found; and when the job
  runs from a pinned clone (section 9) it reads the clone's history at the commit and the main working copy's files
  (the laptop's `runs/`, uncommitted results). Run that way at about 4:44 pm and 5 pm ET: no game on 29-34.
- **Checked again at the start of the counted run** (the job's `check` step); if a game on 29-34 is found, nothing
  is played. A later attempt finds any game an earlier attempt played on 29-34 and so is refused; going on then needs
  a dated amendment and the author's word.

## 8. Code, the commit and the identity gate

**The commit.** The counted run plays at one commit holding this plan, `tools/` and `jobs/`. The job's `check` step
refuses to start unless it runs from a pinned clone (section 9), the plan is in that commit and every code path the
games use has no uncommitted change (python/, env/src, battle-city/, the November team tools, A3b's tools, this
folder's tools, jobs and this plan). Then it runs every check: that the game code and the engine load from the clone
itself, the variation check on 29-34, the draw table's SHA-256, and the tests. **Only when all of them pass** does it
write `COMMIT.txt` (the commit, the engine bundle's SHA-256 and "counted"; a "check passed" line; the clone's folder)
and `SIZE.txt` (210). A failed check writes neither. Every later step (`gate`, `batch`, `report`, `pack`) refuses a
folder whose `COMMIT.txt` is missing, lacks the "check passed" line or was made by a dry run, and refuses if it runs
from another folder than the check did, or if HEAD, the engine bundle or any code path changed since the check. The
report refuses rows from any other commit.

**Identity gate, before any counted game.** The heeding team and November's splitting team (half-LR: `Script("split",
0)` and `Script("split", 1)`) play maps 1-35 on variation 6 again, at the commit and engine bundle the check recorded.
Each log must equal November's saved log line for line after removing the wall-clock fields (A3b's comparison,
`results/2026-12-08-team-gap-repeat/tools/a3b_gate.py`, unchanged), against
`results/2026-11-14-team-fixes/outputs/team_runs_new.tar.xz`. Then a copy of one heeding log with one fire press
flipped must be reported as different. The job writes `gate/PASSED` last, only when both passed, and `batch`, `report`
and `pack gate` require it. (Before the second independent check they read only the comparison's "GATE PASS" line,
which is written before the broken copy is tried, so a broken copy that was not caught would not have stopped the
batches.) A pass shows that this engine bundle plays November's games exactly with heed
(the base of every team) and with half-LR, whose players are the counted half teams' players unchanged (November's
model names) and whose reader the strict specialists build on. This gate passed on Sun 13 Dec, about 1:13 am ET: 70
of 70 games the same (`practice/identity_check_1-35.txt`), and the broken copy was caught.

**The new players are checked by tests** (`tools/test_pc.py`, 27 tests): the set of each letter; the reader hiding
exactly the other set's shots and firing spots and never the enemy list; each team code's players, the half teams'
seats included; the strict rule holding fire on every way a bullet could leave; the ff player turning on its teammate
but still dodging; and the report (every contrast, Holm, each reading at its edges, C1 read with H, C1 minus H with its
own p, interval and readings, the realized teams and their wins, the enemies of each set destroyed, the refusals, and
210 games a pairing as the default). The
practice games were played again with the final code: 30 of 30 in the dry run and all 140 strict games of practice
variation 26 the same, answer for answer, as the practice games of the same team, map and variation
(`tools/practice_replay.py same`; `practice/dry_run/same_as_practice.txt`, `practice/sets_v26.txt`).

**Checks on every game** (`pc_teams.py` and the report): each game replays exactly (`replay.verify_log`, 0 problems);
each has an ended result; each log's settings are the plan's, with each strict tank's own set in its player name
(`script-strict-parity-A` or `-B`; the half teams keep November's `script-split`, and a test checks which half each
seat covers); every team has every game exactly once. **A game that fails a check stops the run.** A fix replays every
affected game from the start, and the report gives the results from before the fix beside those after it, with equal
weight. Runs are never picked between. Any other change is a new design on new variations.

**The report** (`tools/pc_report.py`) was written and tested before any counted game. 59 faults planted on purpose in
the tools (a swapped pairing, a dropped Holm, an off-by-one interval end, a margin of the wrong size, a missing or
doubled game, a replay problem, a wrong variation, a wrong setting, a wrong commit, swapped draws, H's pairings
swapped, the reading of C1 with H loosened, C1 minus H's sign, pairings, maps and readings, the enemies of each set
miscounted, the realized wins read from the wrong team, the default size, and others) are all caught by the tests, and
an unchanged copy passes (`tools/planted_faults.py`, `practice/planted_faults.txt`). A fault whose text is no longer in
its file counts as missed.

## 9. Batches and reading

All steps go through `jobs/job_a10.sh`, one call a step, each under 2 minutes, one game at a time at `nice -n 10`.

**Where it runs.** The counted run is played from a clone pinned at the registered commit, outside the repo's working
copy, so that a commit by another session (which moves HEAD) or an edit in `python/` cannot stop it partway; the job's
`check` refuses to run from the working copy itself. The run folder is
`results/2026-12-13-team-positive-control/outputs/attempt1` in the main working copy; a later attempt takes `attempt2`,
and so on. Every attempt is kept and reported, a failed check included. The commands (the main session runs them;
`SHA` is the registered commit):

```bash
MAIN=${BCB_REPO}
SHA=...                                   # the registered commit
CODE=$HOME/a10-counted/code-$SHA          # outside the working copy; not /private/tmp, which a restart may clear
git clone --quiet --no-checkout "$MAIN" "$CODE"
git -C "$CODE" sparse-checkout set python env battle-city results/2026-11-04-baselines/tools \
    results/2026-11-14-team-fixes results/2026-12-08-team-gap-repeat/tools results/2026-12-13-team-positive-control
git -C "$CODE" checkout --quiet --detach "$SHA"                                 # about 400 files, 20 MB
ln -s "$MAIN/.venv" "$CODE/.venv"                                               # the same Python
mkdir -p "$CODE/env/dist" && cp "$MAIN/env/dist/server.mjs" "$CODE/env/dist/"   # the engine bundle (git-ignored)
JOB=$CODE/results/2026-12-13-team-positive-control/jobs/job_a10.sh
OUT=$MAIN/results/2026-12-13-team-positive-control/outputs/attempt1
A10_WORKTREE=$MAIN bash "$JOB" check "$OUT"
bash "$JOB" gate "$OUT"
bash "$JOB" batch "$OUT" 29 sp            # then 29 half, 29 ref, 30 sp, ... 34 ref: 18 batches, each read first
bash "$JOB" report "$OUT"
bash "$JOB" pack "$OUT" gate              # then pack "$OUT" V KIND for each of the 18 batches
```

The engine bundle's SHA-256 should be practice's (`e5e82c08c3c4...`); the check records it and the gate tests it
against November's games. The `.venv` link shares the Python and its packages; the check verifies that the game code
and the engine load from the clone, not from the working copy. These commands were rehearsed on Sun 13 Dec, about 5 pm
ET, in a scratch clone at a scratch commit holding these fixes (section 11).

**Timeouts and killed calls.** A batch takes about 75-85 s (sp, half) or about 40 s (ref) and the gate about 40-50 s,
so give each call a timeout well above 2 minutes (5 minutes, say). A call killed partway (a timeout, the laptop
sleeping) is run again into the same folder. Rows are written only after every game of a call has ended, so the job
moves the killed call's logs to `counted/killed/` (or `gate/killed_*`), plays every game of the call again from the
first, and checks that each moved log equals its new game line for line (the games are deterministic). The moved logs
are kept and reported; nothing is picked between. A batch whose rows were written, or a gate that reached its
comparison, is never played again in the same folder.

The steps:

1. `check OUT`: the commit, where the game code loads from, the variation check on 29-34, the draw table's hash, the
   tests; the size is fixed at 210 games a pairing (the step takes no size).
2. `gate OUT`: the identity gate (70 games, about 40-50 s); `gate/PASSED` only when both of its checks pass.
3. For each counted variation V from 29 to 34 in order: `batch OUT V sp` (140 games, about 75-85 s), `batch OUT V
   half` (140 games, about 75-85 s), then `batch OUT V ref` (70 games, about 40 s). **After each batch, Claude reads
   the results themselves, not only the counts:** every row, the replay checks, a few turn texts of each team (that
   held "not mine" answers name an enemy of the other set; that ff answers turn on the teammate; that a soft splitter's
   hidden shots are on the other half), and that every map appears once. **Stop at the first validity surprise:** a
   crash, a replay problem, a missing or doubled game, a variation outside the plan, a player not doing what its rule
   says. Who wins is never a surprise, and no test is run until every batch is in.
4. `report OUT`: the tests of section 4, run once.
5. `pack OUT gate`, then `pack OUT V KIND` for each of the 18 batches: the logs into archives, each archive's list
   checked against the folder.

## 10. Where it runs, time, cost and data

- **The laptop.** A game takes about 0.5-0.6 s with its replay check (140 strict games with turn texts took about 72 s
  on Sun 13 Dec), so the 2,100 counted games and the 70 gate games take about 20-22 minutes of one core plus the engine
  (about 2 cores), in 18 batches plus the gate, each under 2 minutes. The check takes about 40 s (the variation check
  31 s, the tests 5 s), the report well under a minute, and each pack about 13 s (140 logs with turn texts packed in
  12 s and listed back in 1 s), so 19 packs about 4 minutes: about 25 minutes of laptop time in all, and about 1-1.5
  hours with the reading between batches. Duke and AWS are not needed: setup there would take longer than the games.
  The pinned clone takes about 20 MB beside the working copy (its history is hard-linked to the repo's).
- **Cost:** $0. No model, no key, no machine.
- **Disk:** the loose logs with turn texts take about 1 MB a game (about 2.1 GB), in the run folder's git-ignored
  `runs/`; packed, about 26 KB a game (about 55 MB). The loose logs are deleted only after the Drive copy is checked.
- **Saved** (as A3b): this plan, `tools/`, `jobs/`, `practice/`; per attempt folder (`outputs/attempt1` and any later
  one) `COMMIT.txt`, `SIZE.txt`, the variation check, the test output, the gate's comparisons and `gate/PASSED`, each
  batch's play output and rows, any killed call's logs with their comparison, `a10_report.txt` and `.json`, the
  archives with their SHA-256. Then the README with the results, the row in `docs/results_catalog.md`,
  the block in `paper/draft.md` Part VI, and a Drive copy checked with `rclone check --one-way` (0 differences).

## 11. The free dry run

`jobs/job_a10.sh dry` on the laptop with the code of the time (uncommitted, which the dry mode records), Sun 13 Dec
about 11:03-11:04 am ET, 64 s: output in a scratch folder. That run is described here; earlier runs (from about 2:00
am) found the faults listed at the end of this section. It was run again after the second independent check (below);
`practice/dry_run/` now holds that run's copies (`job_output.txt` is its whole output, with the scratch folder written
DRY). The repo's `runs/` held 3,282 files before and after.
- **Refusals first.** A failed check: the check's steps run on A3b's variations 17-19, so the variation check must
  fail; it did, and no `COMMIT.txt` was written; `gate`, `batch`, `report`, `pack gate` and `pack 29 sp` each refused
  that folder ("no COMMIT.txt"). A `COMMIT.txt` without its "check passed" line: each of the five refused ("no 'check
  passed' line"). The counted teams on counted variation 29 with only 26 allowed: the player stopped before any game.
  The dry folder itself: `gate`, `batch`, `report` and `pack` each refused ("made by a dry run").
- **Gate, small:** heed and half-LR on maps 3 and 7, variation 6: 4 of 4 the same as November; the broken copy caught.
- **Counted part on practice variation 26, maps 3, 7 and 33:** all ten teams, 30 games, 0 replay problems; every game
  the same, answer for answer, as the practice game of the same team, map and variation (a step of the dry run itself:
  `tools/practice_replay.py same`; `practice/dry_run/same_as_practice.txt`).
- **Report, dry mode:** ran through every part (C1, C2, Holm, H, the dose reading, the readings, every descriptive
  count); its numbers are practice games and mean nothing.
- **Pack:** the gate's 4 logs and variation 26's three batches (12, 12 and 6 logs) packed and listed back.
- **Also on Sun 13 Dec, about 10:57 am ET:** the variation check on 29-34 alone, at HEAD with this plan uncommitted:
  "CLEAR: NO GAME ON 29-34 (outside this folder)", in 31 s (`practice/variation_check_29-34.txt`). The tests: 26 of 26
  pass. The planted faults: section 8.
- **Not covered then:** the counted `check` step end to end (it needs the commit) and the full 70-game gate inside the
  job (run by hand at 1:13 am, PASS). Both are covered since: the second reviewer ran them in a throwaway repository,
  and the pinned-clone rehearsal below ran them with the final code. Still covered only by the tests: the report on
  the counted variations' draws.
- **Found and fixed by the dry runs:** the report refused the first dry run because the job did not hand the commit to
  the counted folder (fixed); a dry folder could have fed counted steps (now refused).

**Run again after the second independent check** (Sun 13 Dec, about 4:56 pm ET, and with the final code at about
5:07-5:08 pm ET, 69 s, uncommitted; `practice/dry_run/` holds the second). Every refusal above fired again, the failed
check now also showing where the game code loads from. Two refusals are new: a folder whose gate games equal November's
("GATE PASS") but whose broken copy was not caught, so it has no `gate/PASSED`, refused by `batch`, `report` and `pack
gate` ("the identity gate has not passed"); and the same batch played twice. A stand-in for a call killed partway (one
game in `runs/` with no row) was moved aside and played again, and the moved log equalled its new game. The gate on
maps 3 and 7: 4 of 4 the same as November, the broken copy caught, `gate/PASSED` written. The 30 counted-team games:
all the same as practice, answer for answer. The report ran through every part, C1 minus H included. The packs were
listed back with Python's tarfile: no "._" members. The repo's `runs/` held 3,282 files before and after. Tests 27 of
27; planted faults 59 of 59 caught, and the unchanged copy passes (`practice/planted_faults.txt`).

**The pinned clone, rehearsed** (Sun 13 Dec, about 4:58-5:05 pm ET; `practice/clone_rehearsal.txt`). The section 9
commands, with a scratch clone of the repo standing in for the history; its one extra commit holds these fixes. The
counted `check` was refused from the working copy itself, and from the clone without `A10_WORKTREE`. From the clone:
`check` passed in 39 s (the code loads from the clone; the variation check read the clone's history and the main
working copy's files and found no game on 29-34; 27 tests pass). After a stand-in for a killed gate call (moved aside;
1 of 1 the same), the full 70-game gate inside the job passed in 45 s: heed 18 and half-LR 15 wins of 35, as in
November, and `gate/PASSED` written. Then `batch` on variation 26 was refused only as "not counted" (the gate was
accepted), `gate` again was refused, `pack gate` given a relative folder packed 70 logs with no "._" members, and the
working copy's job given the clone's folder was refused. A second scratch commit whose broken-copy check never
catches: `check` passed; `gate` failed ("the broken copy was not caught") with "GATE PASS" in its comparison and no
`gate/PASSED`; `batch`, `report` and `pack gate` were each refused ("the identity gate has not passed"). The job from
before this fix, given the same folder, passed its gate check and stopped only because variation 26 is not counted; on
29 it would have played. No game on 29-34 was played anywhere, and the repo's `runs/` held 3,282 files throughout.

## 12. The author's decisions

1. **The size: 210 games a pairing** (variations 29-34; 420 games an arm in C1), as Claude and both independent checks
   advise. The design was the best of five on practice, so its true gain is likely smaller than +11.4 points; at three
   quarters of it, 105 games a pairing find it 61% of the time and 210 games 89% with fixed maps (59% and 79% with the
   maps redrawn too). Both are free; 210 takes about 12 more minutes of laptop time (1,050 more games and 9 more
   packs). R1 and R2 stay on the first 105 games. The job fixes the size at 210; choosing 105 would change the job, the
   report's default and this section before the commit.
2. **The yes to run it** (free, laptop): given Sun 13 Dec, about 4:40 pm ET ("yes to both", recorded in
   `docs/paper_plan.md`): play the counted games, about 1-1.5 hours on the laptop (the plan's 210 games a pairing), once
   the second independent check's fixes are confirmed.

## 13. What changed after the independent check (Sun 13 Dec, about 3 am and 11 am ET)

- The job writes `COMMIT.txt` and its "check passed" line only after every check passes; every later step, `pack`
  included, requires that line; the dry run shows a failed check refused (section 11). The plan is one of the job's
  committed code paths.
- The strict specialists are described as they behave: they never fire when an enemy of the other set is first in
  their line, and still destroy such enemies that drive into their fire. The enemies of each set destroyed are now a
  pre-registered description with an expected direction; the time each enemy stays on the field is kept as a
  description only.
- C1's reading (a) now says what a found gain shows and what it does not ("the S4 nulls bound the coordination those
  teams showed and do not show there was none"); reading (b) holds the result until the players are checked; reading
  (c) is not read as "built-in coordination is worth little". The practice "3 points from dividing the board" is
  labelled exploratory, and the counted run tests it again as H.
- New: H, the soft split, a secondary test outside the Holm family, with C1 a dose-response; its prediction, reading
  and power are written above (section 4 and 5).
- Games an arm everywhere; R1 and R2 as single runs whose power is the reported number, with win rates; tank 1's 66 of
  105 games on set A noted as harmless; the size set at 210 games a pairing on variations 29-34.
- Checks added: the dry run compares each of its games with the practice game, answer for answer
  (`tools/practice_replay.py`); a planted fault whose text is gone counts as missed; a fault that the tests first
  missed (H's reading (b) without its sign) led to one more test assertion; 52 planted faults, all caught.

## 14. What changed after the second independent check (Sun 13 Dec, about 5 pm ET)

- **The gate's pass mark.** The gate wrote "GATE PASS" before trying the broken copy, and `batch` and `pack gate` read
  only that line, so a broken copy that was not caught would not have stopped the batches. The gate now writes
  `gate/PASSED` last, only after both checks; `batch`, `report` and `pack gate` require it; the dry run refuses such a
  folder, and the pinned-clone rehearsal showed it on a real failed gate (section 11).
- **H and C1 are read neutrally.** H differs from C1 in two ways (halves instead of letters, and no hold-fire rule), so
  no reading credits a difference to strictness: "dividing the board gains less", "pay in wins mostly when they are
  strict" and "cover for each other" are gone (sections 2, 3.2, 4 and 6). New: **C1 minus H**, the two splits
  compared on the same 210 games, outside the Holm family, with its prediction, reading and power written first
  (section 4; power 5% with fixed maps and 27% with the maps redrawn, so the likely result is "not found").
- **No null reading says the gain is known to exist.** What exists by construction is the mechanism (in the doubled
  pairings half the enemies are nobody's job); its gain in wins is what is measured, with practice's +11.4 points
  labelled exploratory (sections 1 and 6, the R1 and R2 rows).
- **Smaller fixes.** C1 (a) now says the S4 nulls "bound how much those teams' coordination added to wins". Power is
  given in both models wherever it is quoted (sections 3.2, 3.3, 4, 5, 6 and 12). R2's expected size is about 45% of
  R1's on these draws (47 of 105 games; 46-50% in the power models), not half. Enemy letters follow each enemy's first
  appearance in a turn text, and an enemy destroyed before any turn text has no letter (0.4% of enemies in practice;
  section 2 and the report's docstring). The job makes its folder argument absolute, packs without "._" members and
  lists archives with Python's tarfile, and runs again a call killed partway (section 9). The counted run is played
  from a clone pinned at the registered commit, with its run folder in `outputs/attemptN` and every attempt kept
  (sections 7-10). The variation check leaves out only `practice/`, and prints its own exclusion instead of A3b's.
- **Checks rerun:** tests 27 of 27; planted faults 59 of 59 caught; the dry run and the pinned-clone rehearsal pass
  (section 11).

## Practice record

| Time (ET, Sun 13 Dec) | Games | What |
|---|---|---|
| 1:13-1:14 am | 70 | Identity: heed and half-LR, maps 1-35, variation 6, against November: 70 the same |
| 1:15-1:19 am | 350 | half (4 pairings), par (4), heed, ff on variation 26 |
| 1:21-1:27 am | 420 | sp, sh, sdp (4 pairings each) on variation 26 |
| 1:27-1:31 am | 280 | sp on variations 27 and 28 |
| 1:31-1:37 am | 420 | heed and ff on 27-28; half on 27 and 28 |
| 1:39-1:47 am | 840 | par, sh, sdp on 27 and 28 |
| about 2:00-2:20 am | 22 a run | dry runs of the job (practice variation 26 and the gate's variation 6) |
| about 2:54-2:56 am | 140 | sp (4 pairings) on variation 26 again, with turn texts, in a scratch folder: all 140 equal to the practice games; used only for the enemies of each set destroyed (section 4) |
| about 2:54 am and 11 am | 34 a run | dry runs of the job with the fixes (ten teams) |
| about 4:56 and 5:07 pm | 35 a run | dry runs with the second check's fixes (gate maps 3 and 7; a killed-call stand-in; ten teams on maps 3, 7 and 33 of variation 26): `practice/dry_run/` |
| about 4:59-5:01 pm | 71 and 70 | pinned-clone rehearsal in scratch folders: a killed-gate stand-in and two full gates (heed and half-LR, maps 1-35, variation 6); no other game (`practice/clone_rehearsal.txt`) |

Every practice game replayed exactly. The batches after the first were added to compare the splits on the same 105
games before choosing; the choice rule was "the split with the best chance of finding its own gain at 105 games",
applied once, after all five splits had 105 games. The practice logs carry the players' earlier names (`script-parity`
and `script-strict-parity`, without the set; the set is in each log's file name). Naming the set in the player name
changed no answer: the dry runs' games and the 140 strict games of variation 26 equal the practice games of the same
team, map and variation, answer for answer.
