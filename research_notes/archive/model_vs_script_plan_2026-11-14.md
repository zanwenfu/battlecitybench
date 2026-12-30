# Three questions the blind reviewers of 14 Nov left open: the plan, fixed before the data (14 Nov 2026, about 5:15 pm ET)

Free: no model is called. The author's yes (14 Nov, about 4:55 pm ET) to "the four missing items": a proper test of
"the middle models are no better than the script", "gains X, loses Y" decision by decision, what the rest of the top
two's lead is made of, and fixing numbers that do not match between sections (that last is a correction note, no data).
The commit that adds this file holds the code (`results/2026-11-14-model-vs-script/tools/`) and no result.
No paper text is written.

## Why

The four blind reviews of the consolidated account (`research_notes/blind_review_2026-11-14_*.md`) all named the
help-only script as the study's new part, and three of them found the same two holes in it:
- "Half add nothing" rests on intervals that include zero; that is absence of evidence, not equivalence.
- "Level with the script" is a net figure: a model can gain in some moments and lose in others. Which, and how much?
And two asked what makes up the part of the top two's lead that shooting ahead does not explain.

## What had been seen before this file

- Kills a game minus the script, 95% intervals over maps (`results/2026-11-12-numbers`): Sonnet -0.52 (-1.61 to
  +0.54), Haiku -0.63 (-1.79 to +0.50), Luna -0.82 (-2.13 to +0.38), GLM -2.39, Opus +4.63, Sol +4.39. Wins, lost
  eagles and lives lost a game for every player (`results/2026-11-10-moments`, section 23).
- The top two minus the four, per game: kills +5.60, other kills +3.41, hinted kills +1.88, lives lost -0.55 (warned
  -0.58); answers a game per player (Opus 121, Sol 109, Sonnet 96, Haiku 108, Luna 95, GLM 90, script 108); every
  model turns 25-29% of shown targets into kills (section 23).
- On the turns where the script follows a hint, models go the same way 39-62% of the time
  (`results/2026-11-09-adaptation`, section 3).
- Today, the branch tool's test on 3 answers of one Haiku game (map 1, variation 6), to check that it runs: in that
  game 81 of 134 answers differ from the script's, 50 of them where the script has nothing to follow; the 3 tested
  answers gave the same outcome both ways. No other output of the tool was looked at.
- Never: any model's answers replayed with the script's answer instead; the kinds of other kills per game for the top
  two against the four; hinted kills split into time and rate.

## Part A. How close are the middle models to the script? (`tools/close.py`)

- Per map (its three games together), model minus script: kills a game, lives lost a game, share of games won.
  Interval: the 35 maps resampled, 10,000 draws, seed 1 (the study's convention).
- **The test (two one-sided tests at 5%):** a model is "within m kills of the script" when the 90% interval of its
  difference lies inside (-m, +m). **The margin is m = 1 kill a game**, fixed here: about a tenth of the script's
  11.1, and under a quarter of the top two's lead over it. Reported for every model, with the smallest margin each one
  passes (the larger end of its 90% interval) for kills, lives lost and wins.
- **Guess A1** (made from the 95% intervals above, so it is not a blind guess): at m = 1, none of Sonnet, Haiku and
  Luna passes; the smallest margins they pass are between 1.2 and 2.0 kills a game, under half the top two's lead.
- If A1 holds, the paper says "not distinguishable from the script, and within 2 kills of it", not "level" or "add
  nothing".

## Part B. Decision by decision: where each model departs from the script, and what it gains or loses (`tools/branch_run.py`, `tools/branch_report.py`)

Every answer of every model in its 105 base games is set against the answer the help-only script gives on the same
logged turn text (the same drive direction, or for a turn in place the same final facing, and the same fire; the
distance is not compared). At every answer where they differ, the game is replayed exactly from its log twice: once
with the model's answer, once with the script's, and **both then go on with the script choosing** for 12 more answers.
So the two branches differ in that one answer only. Outcome of a departure = model branch minus script branch: kills,
lives lost and lost eagles.

- **Main window: 3 s** (the departed answer and 5 script answers). Also shown: 6 s. A game that ends inside the window
  is counted at its end.
- Per player: the share of answers that agree with the script, overall and by what the script was doing (a dodge,
  RIGHT NOW, a clear shot, a firing spot, a power-up route, or nothing to follow, when it stands and fires up); then,
  per game, over all its departures: kills gained (sum of the departures that gained kills), kills lost, the net;
  lives saved, lives cost, the net; lost eagles, the net. The same split by what the script was doing. Intervals: maps
  resampled as in Part A.
- **What it means and what it does not.** Each departure is valued as if play had then gone on like the script. A
  departure that sets up the model's own next move is undervalued. The sums over a game do not add up to the game's
  score difference (windows overlap, and later play was not the script's); they say where departures help and where they
  hurt, not by how much in the final score. Each branch is one draw of the enemies' random stream.
- **Checks, reported before any result:** every replayed turn matches the log (a game that fails is dropped and named);
  the script reads the branch's re-rendered text the same as the logged text at the departed answer (fresh enemy
  letters, empty memory; mismatches counted); at up to two agreeing answers a game with identical engine actions, the two
  branches must give identical outcomes.
- **Guesses:**
  - **B1.** Every model departs from the script on at least 40% of its answers.
  - **B2.** Over 3 s, the top two's departures gain kills on net (95% interval above zero), more than each of Sonnet,
    Haiku and Luna's.
  - **B3.** Sonnet, Haiku and Luna's departures do not gain kills on net over 3 s (each interval includes zero or lies
    below it).
  - **B4.** Sonnet, Haiku and Luna's departures cost lives on net over 3 s (each interval above zero); the top two's
    do not (each interval includes zero or lies below it).

## Part C. What the top two's lead over the four is made of (`tools/lead.py`)

The 105 base games of each model, the kills and lost lives already sorted kill by kill (`results/2026-11-10-moments`,
the study's sorting; unchanged).
- **C(a)** Other kills (the hints neither showed nor offered the shot), top two minus four, per game, by kind: own line
  (the enemy was in the path but not named), led (the enemy moved into the bullet's path), at a spawn (it appeared into
  it).
- **C(b)** Hinted kills split exactly into time and rate: hinted kills = answers a game x hinted kills per answer, and
  the difference = (difference in answers) x (mean rate) + (difference in rate) x (mean answers), the means taken over
  the two groups.
- **C(c)** Lives lost per 1,000 answers by kind (warned: drove into a named line or was named as facing it; foreseeable
  but not named; not foreseeable), top two against four; and lost eagles a game.
- Intervals: maps resampled as above; groups pooled as in `results/2026-11-12-numbers` (each group the mean of its
  models).
- **Guesses:**
  - **C1.** Led is the largest of the three kinds in the top two's lead in other kills.
  - **C2.** At least 70% of the top two's lead in hinted kills comes from time (more answers a game), not from rate.
  - **C3.** The top two lose fewer lives per 1,000 answers, and at least half of that gap is warned losses.

## What the outcomes will mean

- A1 holds: the paper's words become "not distinguishable from the script; within about 2 kills of it". A1 fails at
  m = 1 for a model: that model can be called equivalent to the script within 1 kill.
- B2-B4 hold: "the middle models gain as many kills as they lose against the script's choices, and their departures
  cost lives; the top two's departures gain kills". If they fail, the paper says what happened instead.
- C1-C3 hold: the top two's lead = shooting ahead + staying alive longer (not dying where warned), which gives them more
  time to collect the same hinted kills everyone collects at the same rate. That would answer "what is the rest".
- All guesses are reported, met or not. The measures are not changed after this commit. A bug found in the code is
  fixed and both results are reported.

## Files

`results/2026-11-14-model-vs-script/tools/`: `branch_run.py` (Part B's replays, run on the Duke cluster),
`branch_report.py` (Part B's measures), `close.py` (Part A), `lead.py` (Part C); outputs in `outputs/`.
