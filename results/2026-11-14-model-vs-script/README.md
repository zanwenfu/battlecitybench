# The models against the help-only script: how close, decision by decision, and what the top two's lead is made of (14 Nov 2026)

Free: no model was called. The author's yes, 14 Nov about 4:55 pm ET, to the four items left open by the blind reviews
of that morning (`research_notes/blind_review_2026-11-14_*.md`). The plan, its measures and nine guesses were pushed
before any data (`research_notes/model_vs_script_plan_2026-11-14.md`, commit 426f034, 5:01 pm ET). Parts A and C ran
on the laptop (20 s and 2 min); Part B's replays ran on the Duke cluster (42 small jobs, about 15 minutes).

Two changes after the plan's commit, neither to a measure: `branch_run.py` gained `--maps` so the run could be split
into 4-core jobs that the busy cluster would start at once (a 32-core job was queued for two and a half hours), and
`branch_report.py` reads the chunks together and computes the same intervals faster (per-map sums instead of a loop).

## In one paragraph

The three middle models (Sonnet, Haiku, Luna) are within about 2 kills a game of the help-only script, but not within
the 1 kill the test asked for. Their score is close to the script's because gains and losses cancel. Where the hints
have nothing to say, they hunt instead of standing and firing, and gain kills. Where the hints show a shot, they often
do something else, and lose the kill the script would have made. The top two gain in both kinds of moment. Their lead
over the four splits into four parts:
- about a third: shots at where an enemy will be;
- about a quarter: shots they line up themselves, at places the hints did not list;
- about a quarter: the same hinted kills everyone makes, collected over more time alive, because they drive into a
  named line of fire about half as often;
- the rest: small.

## Part A. How close are the middle models to the script? (`tools/close.py`, `outputs/close.txt`)

Per game, model minus script, maps resampled. "Within 1 kill" means the 90% interval lies inside -1 to +1 (two
one-sided tests at 5%).

| Model | Kills, minus the script (95%) | Smallest margin it passes (kills) | Lives lost, minus the script | Games won, minus the script (points) |
|---|---|---|---|---|
| Sonnet | -0.52 (-1.61 to +0.54) | 1.43 | +0.04 (-0.20 to +0.28) | -3.8 (-9.5 to +1.9) |
| Haiku | -0.63 (-1.79 to +0.50) | 1.59 | +0.05 (-0.16 to +0.26) | -1.0 (-7.6 to +5.7) |
| Luna | -0.82 (-2.13 to +0.38) | 1.90 | +0.08 (-0.16 to +0.32) | +5.7 (-2.9 to +14.3) |
| GLM | -2.39 (-3.40 to -1.35) | 3.24 | +0.01 (-0.23 to +0.25) | -7.6 (-14.3 to -1.9) |
| Opus | +4.63 (+3.55 to +5.68) | - | -0.53 (-0.87 to -0.20) | +40.0 (+28.6 to +51.4) |
| Sol | +4.39 (+2.86 to +5.95) | - | -0.49 (-0.76 to -0.20) | +35.2 (+24.8 to +44.8) |

The script: 11.06 kills, 2.57 lives lost, 11% of games won. The top two's lead over it: +4.51 (+3.34 to +5.66).

- **Not within 1 kill.** None of the three passes at 1 kill a game. Each is within 2 kills (smallest margins 1.4 to
  1.9), less than half of the top two's lead over the same script. On lives lost all three are within 0.3 a game.
- **So the paper's words become "no better than the script, and within 2 kills of it",** not "level with it" or "adds
  nothing".

## Part B. Decision by decision (`tools/branch_run.py`, `tools/branch_report.py`, `outputs/branch_report.txt`)

Every answer of every model in its 105 base games was set against the script's answer on the same logged turn text.
At each answer where they differ (a different drive direction or final facing, or a different fire order; 47,191
answers), the game was replayed exactly from its log twice: once with the model's answer, once with the script's. Both
branches then went on with the script choosing. So the two differ in that one answer only.

**Checks.**
- All 630 games replayed exactly to every departed answer; none dropped.
- At every departed answer, the script read the re-rendered turn text (fresh enemy letters, empty memory) the same way
  as the logged text: 0 mismatches.
- 1,247 determinism checks (both branches given the same engine action) gave identical outcomes.

**How often the models agree with the script.** About a third of answers or fewer: Opus 33%, Haiku 31%, Sonnet 30%,
Luna 29%, Sol 27%, GLM 21%.
- Most departures come where the script has nothing to follow (no hint applies, so it stands and fires upward): 46 to
  57 answers a game, with agreement 0 to 6%.
- Where a hint applies, agreement ranges from 23% to 88% by kind.

**What the departures are worth.** Model branch minus script branch over the next 3 s, summed over a game's
departures, per game (95% intervals over maps):

| Model | Departures a game | Kills gained | Kills lost | Net kills | Net lives lost |
|---|---|---|---|---|---|
| Opus | 84.8 | 9.71 | 5.25 | **+4.47 (+3.60 to +5.35)** | -0.28 (-0.70 to +0.11) |
| Sol | 82.6 | 11.07 | 5.45 | **+5.62 (+4.81 to +6.41)** | -0.03 (-0.32 to +0.28) |
| Sonnet | 71.1 | 6.32 | 5.51 | +0.81 (+0.07 to +1.52) | +0.22 (-0.10 to +0.50) |
| Haiku | 78.0 | 6.69 | 7.15 | -0.47 (-1.17 to +0.21) | +0.04 (-0.35 to +0.41) |
| Luna | 70.9 | 7.59 | 6.19 | +1.40 (+0.71 to +2.09) | **+0.76 (+0.41 to +1.09)** |
| GLM | 75.8 | 8.18 | 9.59 | **-1.41 (-2.21 to -0.64)** | **+0.89 (+0.49 to +1.28)** |

Net kills a game, by what the script was doing at the departed answer (3 s):

| Model | Nothing to follow | Firing spot | Clear shot | RIGHT NOW | Power-up |
|---|---|---|---|---|---|
| Opus | +2.70 | +0.47 | +0.09 | +0.56 | +0.52 |
| Sol | +4.10 | +0.50 | +0.44 | +0.21 | +0.33 |
| Sonnet | +0.94 | -0.50 | -0.13 | +0.19 | +0.30 |
| Haiku | +0.41 | -0.23 | -0.45 | +0.06 | -0.27 |
| Luna | +1.31 | +0.10 | -0.38 | +0.24 | +0.08 |
| GLM | +0.56 | -1.27 | -0.76 | +0.05 | +0.00 |

Over 6 s the picture is the same: Opus +4.01, Sol +5.43, Sonnet +0.62, Haiku -0.18, Luna +0.68, GLM -0.97 kills.

- **The middle models' gains and losses roughly cancel.** Sonnet gains 6.3 kills a game and loses 5.5; Haiku gains
  6.7 and loses 7.2; Luna gains 7.6 and loses 6.2, but its departures also cost 0.8 lives a game.
- **Where they lose: when the hints show a shot.** Given a clear shot or a firing spot, the middle models' departures
  lose kills. In the replays read, Haiku drives away from an enemy the text shows in line, and the script's shot would
  have killed it. GLM loses the most there (-2.0 kills a game).
- **Where they gain: when the hints have nothing to say.** All models gain by hunting instead of standing and firing
  upward. The top two gain far more there (+2.7 and +4.1 against +0.4 to +1.3).
- **The top two's departures pay in every kind of moment,** including where the hints show a shot (+0.1 to +0.5), and
  cost no lives.
- **What this does not show.** Each departure is valued as if play then went on like the script. A departure that sets
  up the model's own next move is undervalued. Windows overlap, so the sums do not add up to the game scores. They say
  where the models beat or lose to the script's choice, not by how much in the final score. Each branch is one draw of
  the enemies' random stream.

## Part C. What the top two's lead over the four is made of (`tools/lead.py`, `outputs/lead.txt`)

The top two (mean of Opus and Sol) against the four (mean of Sonnet, Haiku, Luna, GLM), per game, base games, the
study's kill-by-kill sorting:

| Part of the lead | Kills a game (95%) | Share of the lead |
|---|---|---|
| Shots at where an enemy will be (it drove into the bullet's path, or appeared into it) | +1.85 (led +1.09, +0.79 to +1.40; at a spawn +0.76, +0.48 to +1.10) | 33% |
| Shots lined up on their own (the enemy was in the path, but the text neither showed nor offered that shot) | +1.56 (+1.32 to +1.80) | 28% |
| Hinted kills from more time in the game (115 answers a game against 97) | +1.55 (+0.87 to +2.24) | 28% |
| Hinted kills per answer (88 against 85 per 1,000 answers) | +0.33 (-0.41 to +1.06) | 6% |
| Kills with no traced shot of theirs (a grenade, or a bullet fired long before) | +0.31 | 6% |
| **The lead** | **+5.60 (+4.65 to +6.59)** | |

Why they last longer:
- They lose 17.9 lives per 1,000 answers, against 26.9 for the four.
- 84% (69 to 102) of that gap is warned losses: driving into a line of fire the text named, or being named as facing
  an enemy (8.6 against 16.1).
- Lives lost to shots nobody could foresee are the same (8.6 against 8.8).
- They lose the eagle less often (0.05 against 0.15 a game) and win more games (49% against 10%).

## The guesses

| Guess | Outcome |
|---|---|
| A1. At 1 kill none of Sonnet, Haiku, Luna passes; smallest margins 1.2-2.0, under half the top two's lead | **Holds** (1.43, 1.59, 1.90; half the lead is 2.26). Made from known 95% intervals, so not a blind guess |
| B1. Every model departs from the script on at least 40% of its answers | **Holds** (67-79%) |
| B2. The top two's departures gain kills on net over 3 s, more than each middle model's | **Holds** (+4.47, +5.62 against +0.81, -0.47, +1.40) |
| B3. Sonnet, Haiku and Luna's departures do not gain kills on net over 3 s | **Wrong for Sonnet and Luna** (+0.81, +1.40, intervals above zero); holds for Haiku |
| B4. Their departures cost lives on net; the top two's do not | **Holds for Luna only** (+0.76); wrong for Sonnet (+0.22, -0.10 to +0.50) and Haiku (+0.04); the top two's part holds |
| C1. Led is the largest of the three kinds of other kill in the lead | **Wrong**: own line +1.56 is larger than led +1.09; led and at a spawn together (+1.85) are the largest |
| C2. At least 70% of the lead in hinted kills is time, not rate | **Holds on the estimate** (83%), but the interval reaches 54% |
| C3. The top two lose fewer lives per answer, and at least half of that gap is warned losses | **Holds** (84%, 69 to 102) |

## Numbers that differ between sections of the 14 Nov account, explained (no new data)

- **Model minus script, -0.5 to -0.8.** These are differences paired by map (-0.52, -0.63, -0.82). A reader taking
  the rounded means (Sonnet 10.5 against the script's 11.1) gets -0.6; the script's mean is 11.06.
- **The top two's lead: +5.6 in the classic game, +5.2 to +5.5 in the table of changes.** Each change was compared on
  its own games: help off on the 105 games (GLM 36), +5.29; 30 bullets and real time on 35 maps x one variation,
  +5.46; standing still on 12 maps x one variation, +5.17. The classic-game figure, +5.60, is on all 105 games.
- **Shots down an empty lane: 31% (Opus) and 51% (Sol) in one place, 36% in another.** The 31% and 51% are over all
  105 games. The 36% (against 8% for the four) pools both models' shots on the 35 games that have a real-time
  counterpart; Opus fires most of these shots, so the pooled rate sits near Opus's.
- **"Opus 45 against 21 per 1,000 answers."** Kills from shots the hints did not point to, per 1,000 of Opus's own
  answers on which it returned reasoning text (45) and per 1,000 on which it did not (21).
- **"Swapping a single answer changes the result in about one game in five to four."** Meant: in decided one-on-one
  games, when the loser is given the winner's answer at the first moment the two differ, the loss goes away in
  about one game in five (17% of the first 700 games, 22% of the later 739). On scripted duels where the right answer
  is known, this test agrees with the truth to within 3 points (+3.2, -4.1 to +10.2).
- **"62% against 35% at 1,000 answers; level from 4,000."** Two halves of the games, each with 1,000 model answers,
  put the 21 pairs of players in the same order 62% of the time when the games are free-for-alls and 35% when they are
  one-on-one games. From about 4,000 answers both formats agree about 80% of the time.

## Files

`tools/`: `branch_run.py` (the replays), `branch_report.py`, `close.py`, `lead.py`, `common.py`. `outputs/`:
`close.txt`, `lead.txt`, `branch_report.txt`, `branch_outputs.tar.xz` (every replayed departure and every game's
counts, 0.7 MB; sha256 36700748532648fd79ee34b2cdb97d5c61101e644eeaa9c85bbfa2a5c6f447ba), `cluster_logs/` (each
job's log and the job script). Rerun: Parts A and C, `python3 -I results/2026-11-14-model-vs-script/tools/close.py
TABLEDIR` and `lead.py TABLEDIR` (TABLEDIR = the turn tables of results/2026-11-10-moments). Part B, `branch_run.py
WORKERS OUTDIR PLAYER --maps a-b` per chunk, then `branch_report.py OUTDIR`.
