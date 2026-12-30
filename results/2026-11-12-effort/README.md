# More reasoning inside one model: Sonnet and Haiku at medium and at high effort, traced (12 Nov 2026; free, no model)

A re-analysis of saved games (Table 3 of results/paper: prompt v1.2, maps 1-4 x variations 6-13, 32 games a setting).
Both reviews of results/2026-11-12-top-venue-review raised it: Sonnet at medium effort returns reasoning text on 0.2%
of its answers, GLM has no effort setting, Opus reasons on 80%. So "Opus and Sol against the rest" could partly be
"models that reason against models that don't". These games let one model be compared with itself.

## Part 1. Fixed before the high-effort games were traced (this commit; no result of theirs in it)

**What had been seen of these games:** Table 3 (wins: Sonnet 11 and 18 of 32, Haiku 17 and 20; kills a game 15.7 and
17.1, 15.6 and 16.4; lives lost; answer time and length). The medium games on variations 6-8 (12 a model) are part of
the base analysis. The tracer (`tools/effort_trace.py`) was run on Sonnet's 12 of those and gives the base analysis's
counts game for game (kills by kind, answers, shots at an empty line, lost lives by kind: no game differs). No
high-effort game has been traced, and no kill or lost life of the other medium games sorted.

**Measures** (all with the base analysis's own code and definitions; `tools/effort_report.py`; high minus medium,
paired by game, 95% intervals from 10,000 resamples of the 32 games):
- E1. Other kills a game (own line, led, at a spawn: the hints did not point to the target).
- E2. The share of shooting-ahead moments at which the answer fires ahead.
- E3. Shots at an empty line a game, and the share that destroy an enemy.
- E4. Lives lost a game: warned, foreseeable but not named, not foreseeable.

**How it will be read:**
- "More reasoning brings the shots" if, for Sonnet (the model that goes from almost no returned reasoning to
  reasoning), E1's interval is above zero, or E2's share at least doubles with its interval above zero. Then every
  claim about "the top two" needs "at the settings used", and the contrast is partly a setting.
- If neither: "not detected on 32 games of four easy maps". Never "no effect".
- Haiku already reasons at medium (89% of answers), so its contrast is more reasoning against some, a weaker test.

**Limits known now:** maps 1-4 are the four easiest (kills 15.6 to 17.1 of a possible 20, so little room); 32 games;
one maker's models; high effort also changes answer length and time, not reasoning alone.

## Part 2. The result (traced after the commit above, 43d04be, 2:36 am ET)

`outputs/effort_trace.jsonl` (one line a game), `outputs/effort_report.txt`. All 128 games replay exactly; every kill
is traced (2,074 of 2,071 logged) and every lost life (263 of 263, none failing the replay check).
Share of answers that returned reasoning text: Sonnet 0.2% at medium and 92.4% at high; Haiku 89.9% and 99.8%.

Per game, the same 32 games at both settings (high minus medium, 95% interval):

| | Sonnet, medium | Sonnet, high | High minus medium | Haiku, medium | Haiku, high | High minus medium |
|---|---|---|---|---|---|---|
| Kills | 15.66 | 17.06 | +1.41 (-0.66 to +3.50) | 15.56 | 16.44 | +0.88 (-1.19 to +2.94) |
| Hinted kills | 13.22 | 11.81 | -1.41 (-3.38 to +0.62) | 13.81 | 14.34 | +0.53 (-1.34 to +2.44) |
| **Other kills (E1)** | 2.19 | 5.06 | **+2.88 (+2.03 to +3.72)** | 1.53 | 1.78 | +0.25 (-0.31 to +0.84) |
| own line / led / at a spawn | 1.16 / 0.91 / 0.12 | 1.84 / 2.38 / 0.84 | each interval above zero | 0.62 / 0.81 / 0.09 | 0.62 / 0.81 / 0.34 | only "at a spawn" (+0.25) |
| **Shooting-ahead moments fired (E2)** | 1.6% | 9.5% | **+7.9 points (+5.0 to +11.1)** | 0.5% | 2.2% | +1.7 (-0.0 to +3.5) |
| Shots at an empty line (E3) | 1.66 | 10.78 | +9.12 (+5.28 to +13.44) | 0.78 | 1.44 | +0.66 (-0.12 to +1.56) |
| their hit share | 15% | 19% | +4 points (-6 to +16) | 0% | 20% | +20 (+9 to +29; 25 and 46 shots) |
| Shown targets turned into a kill | 36.0% | 36.6% | +0.6 (-4.5 to +5.5) | 31.5% | 34.4% | +2.9 (-1.4 to +7.2) |
| Lives lost (E4) | 2.25 | 2.12 | -0.12 (-0.59 to +0.31) | 1.97 | 1.88 | -0.09 (-0.47 to +0.28) |
| warned | 1.38 | 0.72 | **-0.66 (-1.09 to -0.22)** | 0.91 | 1.28 | +0.38 (+0.00 to +0.78) |
| not foreseeable | 0.78 | 1.38 | +0.59 (+0.22 to +0.97) | 0.97 | 0.56 | -0.41 (-0.75 to -0.06) |
| Won | 11 | 18 | | 17 | 20 | |

For scale, the base games on these four maps (variations 6-8, 12 games a model, the same counters): other kills a game
Opus 6.58 and Sol 6.42 (36% and 37% of their kills), Sonnet 2.00, Haiku 1.33, Luna 2.25, GLM 1.67 (9-13%); moments fired
ahead Opus 18%, Sol 8%, the others 0-1%; lives lost in warned situations Opus 0.42, Sol 0.58, the others 0.83-1.67.

## What it says

By the rule fixed in part 1: **more reasoning brings the shots, for Sonnet.**
- With reasoning on (0.2% to 92% of answers), the same model on the same games more than doubles its kills from shots
  the hints did not point to (2.2 to 5.1 a game; Opus and Sol 6.4 to 6.6 on these maps), starts shooting ahead (2% to
  10% of the moments; Sol 8%, Opus 18%), fires at an empty line six times as often, and halves the lives it loses in
  situations the text had warned of (1.38 to 0.72; Opus and Sol 0.42 and 0.58). Other kills go from 14% to 30% of
  its kills (Opus and Sol 36-37%).
- What does not move: its hinted kills (13.2 and 11.8), how often it turns a shown target into a kill (36% and 37%),
  and its lives lost in all (it now loses more to what the text could not show).
- **Haiku, which already reasons at medium, shows almost none of this** at high effort (other kills 1.5 and 1.8). So
  reasoning is not enough by itself; Sonnet with reasoning plays in the top two's way, Haiku with reasoning does not.
- So "Opus and Sol against the other four" is partly a setting. At the settings of Table 1, Sonnet answers without
  reasoning and plays like the hint follower; with reasoning it plays in kind like the top two. Every claim about
  "the top two" must say "at the settings used", and Sonnet's medium row should be read as "Sonnet without reasoning".
- Read with the script ladder (results/2026-11-12-script-ladder): a fixed rule that fires ahead does not lift the
  hint follower, but reasoning switched on inside one model produces the whole pattern: the extra shots, and fewer
  losses where warned.

## What this doesn't show

- Four maps, the four easiest, 32 games a setting; kills are near the cap of 20, so the score moves little (Sonnet
  +1.41, interval includes zero) while the kind of play changes clearly.
- High effort changes more than reasoning (longer answers, 1.4 s to 5.4 s an answer in a game that waits).
- One model shows it and one does not; both from one maker. Nothing here says what Opus or Sol would do with their
  reasoning turned down, or GLM with any.
- The measures were fixed before the high-effort games were traced, but chosen after the base analysis; the question
  itself came from the reviews.

## Part 3. The other habits of the base analysis, on the same games (added after part 2's result was seen: exploratory)

Part 2 showed that Sonnet with reasoning on takes up the top two's extra shots. The base analysis credits the top
two with other habits too. `tools/effort_habits.py` measures them on the effort games with the base analysis's own
code and definitions (no replay): the line below an appearing enemy, back-and-forth driving and plans that talk about
what comes next (`more_habits.py`, unchanged); firing spots the enemy faces against free ones (section 1); lining up
exactly head-on (section 7). The measures were listed here and committed before the tool was run.

`outputs/effort_more_habits.txt`, `outputs/effort_habits.txt`. For scale, the base analysis's values for Opus and Sol
on all 35 maps (moments README, sections 1, 7, 14).

| Habit | Sonnet, medium | Sonnet, high | Opus / Sol (base) | Haiku, medium | Haiku, high |
|---|---|---|---|---|---|
| In the line below an appearing enemy: shoots up | 25% of 8 | 71% of 28 | 72% / 73% | 0% of 6 | 33% of 6 |
| ... and loses a life within 1.5 s | 38% | 0% | 5% / 6% | 0% | 0% |
| Firing spots the enemy faces, taken (calm answers) | 13.7% | 7.0% (-6.7 points; -9.7 to -3.8) | 6.7% / 7.9% | 11.7% | 13.3% |
| Free firing spots taken | 32.4% | 26.3% | 38.7% / 27.3% | 44.1% | 49.2% |
| Plans that talk about what comes next | 18% | 31% | 33% / 38% | 10% | 13% |
| ... among shots at an empty line | 20% of 173 | 55% of 117 | 49% / 63% | 7% of 75 | 29% of 49 |
| Straightness of the path over 3 s | 0.67 | 0.74 | 0.76 / 0.70 | 0.67 | 0.67 |
| Calm back-and-forth drives per 1,000 answers | 30.5 | 28.7 | 18 / 29 | 37.3 | 37.7 |
| Head-on beside the lane: drives to the exact lane | 0 of 58 | 1 of 20 | 20% / 13% | 0 of 50 | 0 of 62 |

- **With reasoning on, Sonnet's numbers land on the top two's for most of these habits:** shooting up at an appearing
  enemy (71%), holding back from spots the enemy faces (7.0%), plans that state what comes next (31%; 55% for shots
  at an empty line), a straighter path (0.74). With part 2 (other kills 30% of its kills against 36-37%; warned
  losses 0.72 against 0.42-0.58), a whole way of playing switches on, not one habit.
- Not taken up, or too few cases to say: lining up exactly head-on (1 of 20), back-and-forth driving (no change),
  the accuracy of shots at an empty line (19% against 31% and 51%, part 2).
- Haiku at high effort moves on none of them clearly.
- Exploratory: these measures were added after part 2 was seen; the appearing-enemy rows rest on 6 to 28 moments.

## Part 4. Inside one model's base games: answers given with reasoning against answers given without (exploratory)

`tools/thinking_within.py`, `outputs/thinking_within.txt`. The 105 base games of each model (Table 1; medium effort).
Opus returns its reasoning text and answers without any on 18% of its answers. Sol's route returns no reasoning text;
an answer of Sol's counts as reasoned when it used at least 100 output tokens (an answer alone is 45-65 tokens; GLM,
which does not reason, never passes 100; about half of Sol's answers do). The token rule applied to Opus gives the same
table as its text flag (82.1% against 81.7% of answers; every row within 3 points), so the rule works where it can be
checked. The model decides when to reason, so this is not an experiment; the first row holds the kind of moment fixed.

| | Opus, with reasoning | Opus, without | Sol, with | Sol, without |
|---|---|---|---|---|
| Answers | 10,404 | 2,335 | 5,936 | 5,522 |
| Shooting-ahead moments at which it fires ahead | 19.8% of 1,463 | 3.0% of 166 | 10.3% of 883 | 5.8% of 585 |
| difference (95%, games resampled) | +16.8 points (+13.7 to +19.6) | | +4.5 (+1.9 to +6.9) | |
| Kills from shots the hints did not point to, per 1,000 answers (by the answer that fired) | 44.6 | 20.6 | 62.3 | 22.3 |
| difference | +24.0 (+16.5 to +30.9) | | +40.1 (+32.4 to +47.7) | |
| Shots at an empty line per 1,000 answers | 63.3 | 32.1 | 20.6 | 15.8 |
| Firing spots the enemy faces, taken (calm answers) | 9.7% | 13.0% | 13.3% | 6.7% |

- **In both top models the extra kills come from the answers in which the model reasoned.** Answering without
  reasoning, Opus and Sol make 21 and 22 such kills per 1,000 answers, close to what the other four make overall
  (12 to 17); reasoning, they make 45 and 62. At the same kind of moment, Opus fires ahead 20% of the time when it
  has reasoned and 3% when it has not.
- Haiku (reasons on 90% of answers) shows no such gap: 11.6 against 8.7 such kills per 1,000 answers, and it fires
  ahead at 0.5% of moments either way. Reasoning goes with these shots for Opus, Sol and Sonnet (part 2), not for Haiku.
- Three looks now agree: reasoning switched on in one model (part 2, the nearest thing here to an experiment);
  answer by answer inside Opus; answer by answer inside Sol.
- Limits: observational (a model may reason more exactly when such a shot is on offer; only the first row holds the
  moment fixed); Sol's flag is inferred from answer length; nothing here for Luna (reasons on nearly every answer),
  GLM or Sonnet at medium (never).

## Part 5. How much each model reasons in each condition (set out before it was computed)

`tools/reasoning_by_condition.py`: every answer of every model in the base game, with the help off, under the two new
rules and in real time (medium and low effort), flagged reasoned by part 4's rule (at least 100 output tokens).
What is known already: the paper notes that Opus and Sol write 38-50% more with the help off and Luna 61% more
(answer length, not this flag). Not looked at before: the share of answers reasoned per condition, anything under the
rules or in real time, and what the reasoned answers do in the help-off and limited-bullets games.

What would connect the conditions, stated now:
- R1. With the help off, the models that lose no kills (Opus, Sol, Luna) reason on a larger share of answers or longer;
  the models that answer without reasoning (Sonnet at medium, GLM) do not start to.
- R2. In the help-off games of Opus and Sol, the kills from shots the hints would not have pointed to still come from
  the reasoned answers, as in the base game (part 4).
- R3. Under limited bullets and standing still: descriptive (does a new rule make a model reason more?).
- R4. Real time: descriptive (share reasoned and seconds an answer, at medium and at low effort).
If R1 and R2 hold, "help off costs the top two nothing" reads as "they reason in its place". If not, the conditions
stay separate results, and the write-up says so.

### Part 5, the result (computed after commit 9085125, 3:15 am ET)

`outputs/reasoning_by_condition.txt` (every model and condition), `outputs/reasoning_by_condition.jsonl` (one line a
game). Share of answers reasoned (at least 100 output tokens), and what happens to the score:

| Model | Base game | Help off | Change, points (95%, maps) | Kills lost without the help (paper, per game) |
|---|---|---|---|---|
| GLM | 0% | 0% | 0 | -6.7 (two thirds; 36 games) |
| Sonnet | 3% | 12% | +9.8 (+8.6 to +11.0) | -3.0 (29%) |
| Haiku | 92% | 96% | +3.5; answers 92 tokens longer | -2.1 (20%) |
| Luna | 100% | 100% | answers 367 tokens longer (606 to 973) | -0.9 (not clear) |
| Sol | 50% | 75% | **+24.9 (+22.6 to +27.3)** | -0.3 (none measurable) |
| Opus | 81% | 96% | **+15.3 (+14.0 to +16.8)**; answers 211 tokens longer | -0.4 (none measurable) |

- **R1 holds.** With the help off, the models that keep their kills reason more: Opus on 96% of its answers (from
  81%), Sol on 75% (from 50%), Luna half again as long. GLM, which never reasons, loses most; Sonnet, which almost
  never does at this setting, loses the next most. Haiku reasons throughout and still loses a fifth: reasoning that
  does not deliver (parts 2 and 4 found the same of it).
- **R2 holds in the base game and under limited bullets, not with the help off.** Kills from shots the hints did not
  point to, per 1,000 answers, reasoned against not: base game Opus 45 and 20, Sol 62 and 22 (part 4); limited
  bullets Opus 19.1 and 4.6 (+14.5; +7.7 to +20.5), Sol 23.8 and 0.0 (none of its 1,187 unreasoned answers fired such
  a kill). With the help off: Opus 58.8 and 41.7 (only 288 unreasoned answers; interval includes zero), **Sol 69.3 and
  70.3: no gap.** A check made afterwards (an answer that repeats the previous answer's action inherits its flag) does
  not explain it (66.4 and 85.7). So with the help off the link is not seen answer by answer for Sol; it is seen in how
  much more it reasons (R1).
- **R3, new rules.** Under limited bullets Sol reasons on more of its answers (50% to 66%; +15.6 points, +10.6 to
  +20.7), the one model whose gain from adapting stays above zero at the lower bound (results/2026-11-09-adaptation).
  Opus's share does not move (81%); its answers are a little longer. Standing still: Opus +5 to +7 points; no other
  model changes under either rule.
- **R4, real time.** At medium effort an answer of Opus takes 7.5 s and it gives 6.4 a game; at low effort it reasons
  on 10% of its answers (from 88%), answers every 2.3 s, 17 times a game, and kills less (4.2 against 6.2 a game;
  -1.94, -3.46 to -0.49: Table 6b). Luna the same way (15.5 s to 3.5 s an answer; 4.4 to 2.7 kills, not clear). Sol
  (58% to 18% reasoned) and Haiku (78% to 33%) change little. Every one of these is below the tank that never moves
  (about 10): the seconds reasoning takes are the delay, and dropping the reasoning does not win them back.

## What parts 2 to 5 say together (my reading, exploratory)

Reasoning is the thread through the conditions. A capable model that reasons adds the shots the hints do not point to
(Sonnet with reasoning switched on; Opus and Sol answer by answer). Take the help away and the top models reason
more and lose nothing, while the models that do not reason lose the most. Give a new rule and the model that reasons
more under it (Sol) is the one whose adapting is worth something. Make the game stop waiting and reasoning costs the
seconds that sink every model. Haiku is the standing exception: it reasons and gains little from it.
Limits: answer-level contrasts are observational, and one of them fails (Sol with the help off); Sol's flag is
inferred from answer length; the only switch-like contrast is Sonnet's 32 games.
