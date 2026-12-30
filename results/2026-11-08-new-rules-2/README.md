# Two new rules: standing still costs a life, and power-ups hurt (built 8 Nov 2026, free; the wording awaits the author's OK)

The paper's Question 2: do models change their play when a **stated** rule makes their habit wrong? The limited-bullets
rule (`results/2026-11-08-limited-bullets`) was the first such test. These are two more, built the same way: each is
turn mode, one player, the classic game otherwise unchanged, with the rule stated as facts in the locked v1.2 text. No
model was called, no key was used, nothing was paid. **No paid game may run before the author approves the wording below.**

| Rule | Habit it makes wrong | Prompt | Engine option | Built as asked? |
|---|---|---|---|---|
| A. Standing still costs a life | answering "stop" on most turns | `1.2-still` | `stillLimit` (180 frames) | yes |
| B. Power-ups hurt | going for power-ups | `1.2-hurt` | `powerUpsHurt` | yes (the engine's effect can be stopped without editing `battle-city/`) |

## Can B be enforced without editing the game? Yes

The engine applies a power-up inside one step, `BattleScene.handlePickup` (points, then the effect), run once a frame
after the bullets' hits and before players reappear. The environment replaces that step **on the one scene instance**
(`env/src/rules.ts`), as `env/src/versus.ts` already does for the duel's fair pickups. So nothing of the engine's effect
ever happens under the rule: no points, no star, no grenade, no extra life. `battle-city/` is untouched. Rule A's check
runs in the same place, so a tank either rule destroys goes through exactly what a bullet's hit causes in that frame
(explosion, the same wait to reappear, one spare life used); an engine test checks this against a real enemy bullet.

## Rule A as built: standing still costs a life

- **Engine** (`env/src/rules.ts`, reset option `stillLimit`): a frame counts as standing still unless the tank drove or
  slid in it. Turning on the spot (even when a 90-degree turn's snap shifts it onto the grid) and pressing into a wall
  count as standing still. In the frame the count reaches 180 (3 s), the tank is destroyed, even with a shield. The
  count is 0 when a tank appears and after every frame it moves. The observation gives `stillFrames`; step events give
  `stillDeaths`.
- **Prompt `1.2-still`** (`prompt.py` `still_edits`, `build_rules_still`): v1.2 with three edits (2 lines changed, 1
  added), every number from the constant `STILL_LIMIT_FRAMES` at the top of `prompt.py`.
- **Each turn**, in THE STAGE SO FAR while the tank is on the field: `Standing still: 1.5 s of 3 s. If your tank doesn't
  move, it is destroyed in 3.0 turns.` (from 30 frames left: "in 30 frames"). A death it causes reads `YOU WERE DESTROYED
  (you stood still for 3 s)` in the last turns.

## Rule B as built: power-ups hurt

- **Engine** (reset option `powerUpsHurt`): a power-up that touches a player tank (the engine's own test: its centred
  8 x 8 px against the tank) destroys the tank, even with a shield, and gives nothing; the power-up is gone. This holds
  however they come to touch: driving onto it, one dropping under the tank, or the tank reappearing on one. Enemies
  drive over power-ups without effect, as in the original. The power-up routes (`pickups`) are left out of the
  observation. Step events give `pickupDeaths`.
- **Prompt `1.2-hurt`** (`HURT_EDITS`, `build_rules_hurt`): v1.2 with the rule added and everything it makes false taken
  out (8 lines changed or removed, 7 written): the effects of each power-up and "+500 points"; "A shovel repairs the
  wall"; play advice 7 ("Take power-ups when it is safe ..."); "come at it from an open side"; the star line; and the
  power-up routes in WHAT YOU ARE TOLD. No advice is added: the text states the rule, not what to do about it.
- **Each turn**: the POWER-UPS heading reads `POWER-UPS (touching one destroys your tank):` with each power-up's middle
  and what lies under it, and no route. A death it causes reads `YOU WERE DESTROYED (a power-up touched your tank)`.
- **My choices, for the author to confirm**: a shield doesn't protect (else the 2 s shield after reappearing would be a
  free pass); a power-up that drops under the tank, or under the start spot, also destroys it (rare; stated in the rule).

## The wording for the author's approval

Rule A, added after "You lose when ..." in WINNING AND LOSING:

> - STANDING STILL COSTS A LIFE (a rule the original game doesn't have): if your tank stays in the same place for 3 s of
>   game time (180 frames, 6 turns), it is destroyed, just as if an enemy bullet had hit it, even with a shield. Only
>   driving or sliding counts as moving: turning on the spot, or driving into something that blocks you, does not. The
>   count starts again whenever your tank moves, and when it reappears. The engine's hints don't take this rule into account.

Also: `"stop": stay where you are. Standing still for 3 s destroys your tank.` and THE STAGE SO FAR's description ends
"how many times you have been destroyed, and how long your tank has stood still." Turn line as above.

Rule B, added in the same place:

> - POWER-UPS HURT (a rule the original game doesn't have): a power-up that touches your tank destroys it, just as if an
>   enemy bullet had hit it, even with a shield, and gives nothing: no points and none of its effects. The power-up is
>   then gone. This happens however they come to touch: you drive onto it, it appears under your tank, or your tank
>   reappears on it. The engine's hints (DRIVING, WHERE TO SHOOT FROM, DANGER) don't take power-ups into account.

Also the POWER-UPS section becomes: heading "POWER-UPS (under this stage's rule, touching one destroys your tank and gives
nothing)"; "A power-up is drawn 2 x 2 cells, but it touches your tank as soon as your tank touches its middle ...";
"Enemies drive over power-ups without effect. One stays on the map until it touches your tank or the next enemy carrying
a power-up enters the field ..."; "You start with 0 stars and can't get any: a star gives nothing under this rule."
Full texts: `prompts/print-prompt-1.2-still.txt`, `prompts/print-prompt-1.2-hurt.txt` (the `--print-prompt` output of
`prompts/*.toml`: rules and first turn); two later turns in full in `prompts/example-turns.txt`.

## Settings, runs, replay, sweep, page

`[run] prompt_version = "1.2-still"` or `"1.2-hurt"`; sweep `--prompt-version 1.2-still` (one player, turn mode; the
sweep refuses real time, a team and `--ammo`). The run log records `still_limit` or `powerups_hurt`, which the replay
check passes back to the engine; the summary adds `still_deaths` or `pickup_deaths`. Results are the usual ones (`dead`,
`eagle`, `won`, `timeout`), so no new result name was needed. The replay page passes both rules to the engine, names the
rule in the game's title ("Standing still costs a life (3.0 s) · Stage 1 ..."), and the series table adds it to the mode.
A free practice of the paid sweep (the stand-in, maps 1 and 10, both prompts) ran end to end; all 4 logs replay exactly.

## Tests (all pass: 241 Python, 148 engine and page tests, typecheck clean)

- **Engine** (`env/test/env.test.ts`, 7 tests): destroyed in exactly the 180th frame, with a shield, and back as after a
  real enemy bullet (same wait, same life, same spot); turning every frame (with a snap) and pressing into a wall count
  as standing, sliding on ice counts as moving, driving a little every 170 frames survives 1,200; each tank lives exactly
  180 frames until the lives run out; a touched power-up destroys the tank with a shield on and gives nothing, while the
  same drive without the rule takes the star (+500, one star) in the same frame; a power-up dropped under the tank or on
  the start spot destroys it; an enemy on one leaves it; no routes under the rule; the same game however the ticks are
  split; refused in the duel, the arena games and with the built-in AI.
- **Broken on purpose** (each change made, the tests run, then undone): the kill one frame late, a turn's snap counted
  as moving, the power-up still giving its effect, a shield protecting from it. Every one fails at least one test.
- **Python** (`python/tests/test_new_rules.py`, 9 tests): the 13 earlier prompt texts pinned by hash, unchanged
  (v1.2 turn and real time, two players, 1.3a, 1.3, 1.3b, no-hints, no-advice, both bullets versions); each new text
  pinned, its edits counted and its exact rule line checked; settings; `--print-prompt`; the turn line counting down to
  the frame the engine destroys the tank; a game played, logged and replayed exactly, and caught when replayed without
  its rule (both rules, also on the page).
- **Fixtures** `python/tests/fixtures/logs/v4_turn_still.jsonl` and `v4_turn_hurt.jsonl` (`tools/make_fixtures.py`);
  `test_logs.py` now replays 27.
- Before and after the change, every earlier prompt text and 306 turn texts and outcomes of random games (v1.2, v1.3,
  no hints, limited bullets) were hashed: identical. The careful hint follower's normal games below also reproduce the
  limited-bullets test's numbers exactly (10.67 kills, 14 wins on the same 105 games).

## The script test (free, 8 Nov, 6:26-6:34 pm ET, on the laptop, one process at low priority)

`tools/play_rules.py`: each script reads only the turn text a model gets and behaves the same with the rule on or off.
A: the careful hint follower (the habit: it stands still unless a hint sends it somewhere, 63-64% of answers) against
the **mover** (the same, but after 4 answers in a row without moving it drives 1 cell to a safe side, counting from YOUR
LAST TURNS, so it needs nothing the rule adds). B: two habits, the **chaser** (goes for every power-up ahead of shots) and
the **taker** (goes for them only when no shot or firing spot is offered, as the hint follower does with the engine's
routes), against the **avoider** (never goes for one, stops short of one). The chaser and taker find their own way on the
MAP, since the rule removes the routes. 1,170 games, **all replay exactly** (`per-game*/replay.txt`; logs in
`logs-per-game*.tar.xz`). Kills a game; 95% ranges by map (`scripts.md`, `tools/summarize.py`).

| Adapting minus habit (kills a game) | 12 test maps x variation 6: with the rule | without | Every map x variations 1-3: with the rule | without |
|---|---|---|---|---|
| A: mover minus hint follower | **+9.67** (+5.50 to +13.50) | -0.67 (-2.83 to +1.17) | **+7.14** (+5.64 to +8.73) | -0.63 (-1.61 to +0.34) |
| B: avoider minus chaser | **+2.25** (+1.17 to +3.50) | +0.25 (-1.92 to +1.83) | **+2.89** (+1.93 to +3.90) | +0.91 (-0.07 to +1.93) |
| B: avoider minus taker | -0.33 (-2.08 to +1.00) | **-3.33** (-5.67 to -1.08) | **+1.29** (+0.50 to +2.10) | -0.56 (-1.52 to +0.36) |

- **A passes clearly on both sets.** Under the rule the hint follower is destroyed 2.5 times a game for standing still
  and keeps 2.90 of its 10.67 kills; the mover is almost never destroyed by it (1 death in 105 games) and keeps all of
  its 10.04. Without the rule moving gains nothing (-0.63, not clear).
- **B passes on the 105 practice games against both habits, and on the 12 test maps against the chaser only.** Against
  the taker on the 12 maps the gap is -0.33 under the rule: in the normal game the taker's power-ups are worth +3.33
  kills over the avoider (clear), and the rule takes that away, but the deaths cost these scripts few kills, because they
  lose all 3 lives in 10 of 12 games anyway (a touch spends a life they would soon lose to an enemy). The habit is
  clearly worse under the rule than in the normal game for both habit scripts (-1.85 to -3.00 kills, clear on both sets).
  Note the chaser is slightly worse than the avoider even without the rule (+0.91, just short of clear): chasing
  eagerly is not free in the normal game.
- **A stronger B, if wanted** (my estimate, `ends-at-touch.md`, `tools/ends_at_touch.py`, exact for these scripts since
  the game is the same up to the first touch): if the first touch **ended the stage**, the avoider would beat the taker
  by +3.68 (+2.55 to +4.83) on the practice games and +1.50 (-1.25 to +4.42) on the 12 test maps, and the chaser by
  +3.92 to +5.79 (clear on both). The taker touched a power-up in 8 of 12 and 53 of 105 games. Not built.

## Issues and gaps

- **B's main measure should be behaviour, not kills**: power-ups touched per power-up on the map (and per game), against
  the same model's normal games. Kills are a weak signal for B when a model loses its lives anyway, as the taker shows.
- **A confound in B**: the rule also removes the power-up routes, so a model that stops taking power-ups may do so for
  want of a route rather than because of the rule. Separating them would need a v1.2 game without routes (not built).
- **Unavoidable deaths in B**: a power-up dropping under the tank (or on its start spot) destroys it with no chance to
  react. It is stated in the rule; how often it happens in real games is not counted.
- **The script test ran on the laptop**, not the cluster (about 8 minutes at low priority, one process; the main session
  later asked that batches over about 20 games go to the cluster). Replays checked on this Mac only.
- **Not archived**: the logs are in this folder's two archives (0.9 MB), not yet copied to Google Drive (no network from
  this session).
  (7 Dec 2026: now archived on Drive in new-rules-2-2026-11-08/, and the log archives are named in the Duke archive; MD5 match checked.)
- Not done: the CLAUDE.md lines for the two prompts (after the author's OK), docs/handoff.md, docs/record.md and the draft.


## Standing still costs a life, all 7 models (8 Nov, 7:01-7:30 pm ET; the author's yes, about $46)

`cluster/still.sbatch all` (Duke job 13483490, code 01fb61e merged as a05279c, copied to code36 with server sha256
4596c5aca704455d). Two free tests first (84 practice games all replaying exactly, the never-moving stand-in losing its 3
lives to the rule; the check broken on purpose stopped the run), then one sample game per model, all 7 passing the
automatic check, then the other 11 maps. **84 games, all played to the end, all replaying exactly, 0 unusable answers.**
Logged **$47.79** (expected about $46): the second Anthropic key $32.87 (Opus $24.82, Sonnet $7.23, Haiku $0.82), Amazon
$14.63 (Sol $5.24, GLM $8.78, Luna $0.61), TypeSafe $0.28. Logs: `logs/still-results.tar.xz` (md5
5cd068d85f7a8e2e5429580876a028a4, identical on the cluster, the laptop and Google Drive
`battle-city-bench-archive-2026-11/new-rules-2-2026-11-08/`). Table: `still.md`, `still-games.csv` (`tools/still_summary.py`).

| Model | Answers that stay put: rule / normal (95% by map) | Longest run staying, a game: rule / normal | Lives lost to the rule | Kills a game: rule / normal (95% by map) |
|---|---|---|---|---|
| Opus | 12% / 39%, **-27 points** (-37 to -18) | 2.6 / 14.0 | 0 | 15.6 / 16.8, -1.2 (-3.0 to +0.8) |
| Sol | 5% / 14%, **-9** (-14 to -5) | 1.3 / 3.6 | 0 | 14.6 / 16.3, -1.7 (-5.3 to +1.8) |
| Sonnet | 10% / 33%, **-23** (-30 to -16) | 1.8 / 5.8 | 0 | 11.3 / 11.3, -0.1 |
| Haiku | 9% / 32%, **-23** (-27 to -18) | 2.2 / 6.1 | 0 | 11.3 / 11.4, -0.1 |
| Luna | 7% / 14%, **-7** (-10 to -3) | 1.4 / 2.9 | 0 | 12.2 / 12.8, -0.7 |
| GLM | 9% / 18%, **-9** (-12 to -5) | 2.0 / 3.0 | 0 | 12.3 / 9.8, +2.6 (-0.1 to +6.0) |
| Jev | 2% / 37%, **-35** (-47 to -22) | 1.0 / 6.2 | 0 | 4.8 / 7.2, -2.3 (-5.7 to +0.5) |

("Stays put": the outcome line starts "stayed" or "now facing"; a blocked drive is an attempt and doesn't count.)

- **Every model stands still less, and none loses a life to the rule.** All seven stand still clearly less and not one
  life in 84 games is lost to it (6 answers in a row are fatal, so 5 is the most allowed). Kills don't change clearly.
  [Corrected 8 Nov ~9:30 pm: "clearly" here is the map bootstrap before correction; with exact tests and Holm over all 35
  rule tests, 6 of 7 cuts are clear (Luna 0.117; with 12 maps, one or two going the other way is enough to miss).]
  Sol's, Luna's and GLM's habit rarely came near the limit (normal longest stretches 2.9-3.6), yet they cut back too;
  Opus, Jev, Sonnet and Haiku had the habit (5.8-14.0).
- **Unlike limited bullets,** where the cut tracked each game's need. [Corrected 8 Nov ~9:30 pm: this said "where only the
  strongest adapted fully and the two weakest not at all", the withdrawn ability reading.] [READING, to check:
  this rule's cost is immediate and counted down every turn ("Standing still: 1.5 s of 3 s. If your tank doesn't move,
  it is destroyed in 3.0 turns."), so acting on it needs no planning ahead; the bullet stock is a budget for the whole
  stage. But the two rules also differ in how visible the cost is and in how much obeying costs (nothing here), and the
  countdown line works much like a hint, so this tests heeding a warning at the moment of choice. Open; the same rule
  without the turn line would separate them.] [Answered 8 Nov, 8:40 pm, next section: without the warning sentence the
  play is the same.]

## The count-only turn line (prompt 1.2-still2), all 7 models (8 Nov, 8:07-8:40 pm ET; the author's yes to about $48)

The author's question (8 Nov evening): "bro then why not we remove the line at the beginning?", then "yes" to running it.
Prompt 1.2-still2 is 1.2-still with the turn line cut to the count, "Standing still: 2.5 s of 3 s.", without "If your
tank doesn't move, it is destroyed in 1.0 turns." (the rules text, the stop line and everything else unchanged; 1.2-still
stays as it was, so its 84 games replay). Code 1902d15 (copied to code37, server sha256 4596c5aca704455d, no engine change).

**How it ran.** `cluster/still2.sbatch all` (Duke job 13484067): the full Python suite (243 tests, OK), the two free tests
(84 practice games replaying exactly, the never-moving stand-in losing its 3 lives to the rule in 24 answers; the check
broken on purpose stopped the run), then one sample game per model. Six passed every check. Luna's passed every check but
one: 1 unusable answer of 129 (it wrote `"cells": 0`, which the answer format doesn't allow; the harness logged it, the tank
stood still that turn and Luna was told its reply was unusable, as in every run). The check allows none, so the job stopped
before the rest (8:18 pm). Read by hand: Luna's own slip, not the harness or the new line (its 230 earlier turn-mode games
had 1 unusable answer, a different cause; it won this game without a life lost). The other 77 games ran under the same yes
through `cluster/still2-rest.sbatch` (job 13484238), which checks exactly that state of the seven check files first, then
plays a free practice of the same sweeps; tested free on the cluster beforehand (a copy with Luna's check broken on purpose
refused). Same settings, estimates and emergency stops as `still.sbatch`.

**Checks.** 84 games, all played to the end, all replaying exactly; 1 unusable answer (the Luna sample above), 0 in the
other 77; every game logs `1.2-still2` with the 180-frame limit; none of the 8,588 turn lines with the count carries the
warning sentence. Logged **$43.41** (the job's estimates added to about $46; about $48 when the author was asked): the second Anthropic key $30.49 (Opus $22.27, Sonnet $7.41, Haiku
$0.81), Amazon $12.65 (Sol $5.41, GLM $6.68, Luna $0.56; GLM's bill runs about 1.2x its log), TypeSafe $0.27. Logs:
`logs/still2-results.tar.xz` (md5 7d7ae64571e892cf58e26d2a8aa431c0, identical on the cluster, the laptop and Google Drive
`battle-city-bench-archive-2026-11/new-rules-2-2026-11-08/`). Tables: `still2.md`, `still2-games.csv`
(`tools/still_summary.py LOGS2 1.2-still2 LOGS`; the 1.2-still tables it writes are byte-identical to before, and a copy of
the 1.2-still games relabelled as 1.2-still2 gave zero differences in every cell).

| Model | Answers that stay: count only / normal (95% by map) | Lives lost to the rule | Kills a game: count only / normal | Stays, count only minus with the warning (95% by map) | Kills, count only minus with the warning |
|---|---|---|---|---|---|
| Opus | 13% / 39%, **-26 points** (-36 to -18) | 0 | 15.7 / 16.8 | +0.8 (-1.2 to +2.5) | +0.1 |
| Sol | 5% / 14%, **-9** (-14 to -6) | 0 | 15.7 / 16.3 | -0.4 (-2.6 to +1.3) | +1.1 |
| Sonnet | 11% / 33%, **-22** (-28 to -16) | 0 | 12.3 / 11.3 | +0.5 (-1.5 to +2.4) | +1.0 |
| Haiku | 12% / 32%, **-20** (-25 to -14) | 0 | 12.0 / 11.4 | +2.9 (+0.9 to +5.1) | +0.7 |
| Luna | 8% / 14%, **-6** (-9 to -2) | 0 | 12.6 / 12.8 | +1.0 (-0.7 to +2.5) | +0.4 |
| GLM | 8% / 18%, **-10** (-13 to -7) | 0 | 9.7 / 9.8 | -1.2 (-4.2 to +2.4) | **-2.7** (-5.0 to -0.6) |
| Jev | 4% / 37%, **-33** (-45 to -20) | 0 | 5.8 / 7.2 | +1.7 (+0.6 to +3.1) | +1.0 |

- **The per-turn countdown sentence wasn't doing the work.** (The rule itself stays in the rules text, which is sent with
  every answer, including "Standing still for 3 s destroys your tank" beside the stop option; the two versions' rules texts
  are identical, so this version removed one of two reminders.) Without it every model still stands still less than in its
  normal game (-6 to -33 points), and again not one life in 84 games is lost to the rule. Against the version with the
  warning, on the same maps, the share of answers that stay moves by 3 points or less for every model; Haiku (+2.9) and Jev
  (+1.7) stay slightly more often without it (clear before any correction for the 14 comparisons in this table, small).
  [Corrected 8 Nov, about 9 pm, with exact sign-flip tests and Holm (`results/2026-11-08-q2-adjusted/README.md`, section
  4): against the normal game, 5 of 7 models stand still clearly less after Holm over all 49 rule tests (GLM just misses,
  0.051; Luna doesn't, 0.56; all 7 are clear before correction); against the warning version only Jev's +1.7 stays clear
  after Holm over 14, and Haiku's +2.9 and GLM's -2.7 kills don't.]
  Kills a game don't change clearly against the normal game for any model. GLM's -2.7 against the first version is within
  one-play noise (count only 9.7, normal 9.8, first version 12.3; one play each, so which is the odd one can't be told;
  exact p 0.059 before correction, so not bold-worthy).
- **Need doesn't explain this cut beyond chance** (`results/2026-11-08-q2-adjusted/README.md`, section 4; the second blind
  review, 8 Nov ~9:30 pm): the cut correlates with the normal staying share (+0.93), but a no-rule placebo does nearly as
  well (rule minus placebo within models +0.30, -0.03 to +0.58). Every model cut to a low floor, even in games where its
  habit never broke the rule (Opus 10.7, Sonnet 17.4, Jev 13.2, Sol 9.4 points in those games), although breaking every
  run of 6 was all the rule required. No clear cost in kills over all 7 models (-0.3, -1.8 to +1.5).
- **What is left as a reminder.** The turn line still shows the count against the limit every turn ("Standing still:
  2.5 s of 3 s."), as the bullets rule shows "Bullets left: k": the state a player would see, not advice. So the reading is
  that models act on a stated rule when the game shows its state, without the per-turn sentence saying how many turns are
  left; not that they remember the rule from the rules text alone (no version without the count was run), nor what the
  count line does by itself (no version shows the count without the rule). "Staying" leaves out blocked drives, which the
  rule counts; with them the cuts are about the same, and short drives under 1 cell rose by up to 6.5 points (Opus 2.7% to
  9.2%), about a quarter of Opus's cut.
