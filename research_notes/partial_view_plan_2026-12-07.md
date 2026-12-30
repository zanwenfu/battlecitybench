# The partial-view game with scripted teams (A3a): pre-registered design

Written Mon 7 Dec 2026, about 8:30 pm ET. Revised about 9:00 pm ET after two read-only reviews: one of the code and the
project rules, one of the statistics and the logic. The list "Changes after review" at the end says what changed. Free:
no model was called, nothing was run, nothing was spent.

**Status.** A design, not yet committed. It must be committed to git before any counted game is played or read
(rule 2 of `docs/paper_plan.md` section 8). The author approved building this game with free scripted teams first (7 Dec,
5:37 pm ET). Before the test games, the author sees the chosen window size with viewer pictures and says yes (section 2,
step 7). No LLM plays it until the author approves the prompt wording in section 11 (TO CONFIRM item 6 of the paper
plan). Section 11 is a draft only. Until that OK, the code refuses any player that is not a script (section 3).

**Words used here.**
- *View* or *window:* the square around a tank inside which it sees enemies, bullets and power-ups.
- *Partial view:* a window smaller than the map. *Full view:* the same code with a window that covers the whole map.
- *Sighting:* one enemy in a message: its letter, its cell and the way it faces.
- *Reader:* the scripted tank's rule for using its teammate's sightings (section 5).
- *Reference team:* the share-nothing team. It runs the same scripts, but its channel carries nothing.
- *Exploring step:* a step all three teams share. When enemies are on the field but none is in view, the tank drives
  toward an enemy entry point (section 5).
- *Map* and *variation:* as in the paper. One of the 35 built-in stages, and the game's seed. A *pair* is the same
  map and variation played by two arms.
- *Points:* percentage points of games won.

**What I read for this design.** `docs/paper_plan.md` sections 3, 6 and 8; `env/src/env.ts`, `perception.ts`,
`rules.ts`, `armorpair.ts`, `arena.ts` (`arenaView`), `facts.ts`, `server.ts`; `python/battle_city_bench/env.py`;
`python/battle_city_bench/llm/prompt.py` (`build_rules`, `talk_edits`, `talk_block`, `render_turn`, `_right_now`,
`_stage_so_far`, `_render_map`, `describe_outcome`, `Labels`), `run.py` (`run_episode`, `message_of`,
`TalkingIdlePlayer`), `seats.py` (`state_of`), `replay.py`, `players.py`, `config.py` (`PROMPT_VERSIONS`); the tests
`test_talk.py`, `test_new_rules.py`, `test_llm.py` (`EngineConstantsTest`), `env/test/viewer-replay.test.ts`; the
heeding scripts (`results/2026-11-14-team-fixes/tools/team_pairs.py`, built on the careful hint follower "hint-safe" in
`results/2026-11-04-baselines/tools/play_baselines.py`, and rerun on variations 7-8 by
`results/2026-11-15-haiku-team-power/tools/heed_pairs.py`); the bootstrap helper `boot()` of
`results/2026-11-15-haiku-team-power/tools/haiku_power.py` and the exact sign-flip helper `signflip()` of
`results/2026-11-04-statistics/tools/stats.py`; the engine's `BattleScene.ts` (`spawnBot`, `killBot`, the grenade,
`snapshot`) and `constants.ts` (`BOT_SPAWN_X`, `botSpawnInterval`); and the 70 script-team logs (heeding and
splitting) in `results/2026-11-14-team-fixes/outputs/team_runs_new.tar.xz` for timings.

---

## 1. Purpose, the claims it serves, and the reviewer argument it answers

**The problem it solves.** In every team game so far, each tank sees the whole board. So a teammate's message can
only repeat what the reader already sees. The team and talk results (S4, S5) found no gain in wins. A reviewer can say
the checks would miss a real gain, or that this game offers nothing to share. The reject-hunter's argument 1 says exactly
this: "no positive control (every tank sees the whole board)". The full-view controls gave no clear answer:
- A planner for both tanks won 57 games against 44 (+12.4 points; +3.8 to +21.0; 15 Nov). That conclusion was
  withdrawn on 17 Nov, because the joint planner used more computing.
- With the same stronger search for both teams, joint and separate planning tied (69 and 69; +0.0; -10.5 to +10.5;
  16 Nov).
- A game variant built so that coordination should pay gave +12.4 points (-1.9 to +26.7; p 0.13; 18 Nov). It was
  inconclusive.

**What this design does.** It makes a version of Battle City where each tank sees enemies, bullets and power-ups only
in a window around itself. A message can then carry facts the reader lacks. Three scripted teams play it: one shares
its sightings, one shares nothing, and one passes on sightings from another game. The scripts are built to use the
messages. Whether that raises wins, and by how much, is measured on fresh games. The question is whether our checks
find the gain, and whether changing the messages removes it. A secondary pair of arms uses a reader that trusts every
sighting, so that the interaction test of A3c also gets a positive control (section 5).

**The claims it serves** (`docs/paper_plan.md` section 3):
- **P (partial view):** "When teammates hold private information, the same checks find a known gain." Here "known"
  means a gain from information that the scripts are built to use, measured on fresh games. Its size is not known in
  advance. This design is P's scripted half. P is claimed only if it works.
- **S4 (team wins):** the share-nothing team is a reference team that cannot coordinate. It moves and explores like the
  share team. The share team differs from it only in what the channel carries.
- **S5 (talk effect):** the scrambled team checks that the gain comes from true content, not from any message that
  sends a tank somewhere. This is the same logic as the content-free and other-game messages of S5.
- **T2 (games needed):** the spread of the scripted results gives the smallest difference 105 games can detect here.
  If the scripted gain is too small, that becomes a T2 row.

**What it changes in the paper.** The scripted control checks two things: the reference-team check (P1) and the
content check (P2). If both hold, the paper can say the nulls in S4 and S5 are not a blind spot of the checks: when
information is private, the same checks see a gain. P3 and P4 are pipeline checks for the main reader, not results
(section 8). If P1 fails, the meaning is fixed in advance (section 8), and A3c and A7b are dropped (paper plan
section 6).

---

## 2. What "partial view" means, exactly

**The window.** A square centred on the tank's 2 x 2 cells. It reaches `R` cells beyond the tank on each side, so it
is `2R + 2` cells wide. In px (1 cell = 8 px), for a tank whose top-left corner is at (x, y):
`x0 = x - 8R`, `x1 = x + 16 + 8R`, `y0 = y - 8R`, `y1 = y + 16 + 8R`.
- Whether a thing is in view is tested on this box as it is. The box is cut to the map (0 to 208 px) only for the
  YOUR VIEW line of the text. So a bullet whose middle is briefly off the map stays in view when the box covers it.
- Positions are the observation's own, as rounded there: the same numbers the text and the log show. The engine's
  unrounded positions are not used, so the text and the tests agree at the edge.
- The window moves with the tank every turn. It uses positions as of the moment the state is captured.

**While the tank is destroyed.** The window is centred on its start position, where it will reappear (P1 row 24,
col 8; P2 row 24, col 16; `prompt.SPAWNS`). The same holds when it has no lives left.

**The full view.** The same code with `R = 26`. From any position this window covers the whole 26 x 26 cell map. So the
full and partial views differ only in R.

**What is hidden outside the window** (and shown inside it):

| Thing | Rule |
|---|---|
| Enemy tanks | In view if any part of the enemy's 16 x 16 px box overlaps the window (touching an edge does not count). Then it is shown in full: position, facing, type, hp, power-up carrier. |
| Enemies appearing (spawn animation) | In view by the same box rule. |
| Player tanks appearing or reappearing (own or teammate's) | Always shown. The engine's `spawning` entries carry only side and position, so the filter keeps every entry whose side is the player's. |
| Enemy bullets | In view if the bullet's centre is inside the window. |
| The teammate's bullets | Same rule as enemy bullets. |
| Power-ups | In view if the power-up's 16 x 16 px box overlaps the window. |

**What is always visible.**
- **The terrain:** the whole map, brick, steel, water, ice and forest. A brick wall that a hidden bullet breaks is seen
  to change. This leaks a little about hidden enemies; we accept it, because hiding terrain would change the hints'
  routes and the game's look.
- **The eagle and its wall** (the own base). They are terrain. Threats to the eagle are seen only when the enemy or the
  bullet is in a tank's window. There is no separate camera on the base.
- **The tank's own bullets.** The tank knows what it fired; the gun line ("bullets in flight 1 of 1") needs them.
- **The teammate's tank:** position, facing, moving or not, stars, shield, lives, score. *This is Claude's choice,
  for the author to confirm with the wording.* Reasons: LINES OF FIRE's teammate warning stays exact, and the heeding
  rule depends on it, so friendly fire does not change for reasons other than enemy information. And the channel then
  carries facts about enemies only, which is what P is about. The other choice (teammate hidden outside the window)
  would add a second kind of private information.
- **Counts from the score panel:** enemies destroyed, on the field, appearing and still to come, and which ones carry
  power-ups. These stay global. "Appearing" counts enemies only (in v1.2 it also counts a player tank that is
  reappearing; see section 11, T12). The turn adds "you see M of them". A tank thus knows that enemies are missing from
  its view, which is a reason to ask.
- **The timer:** whether all enemies are frozen by a timer power-up. THE STAGE SO FAR says so, as in v1.2.
- **Enemy spawn points:** the rules state them (cols 0, 12 and 24 at the top; the engine's `BOT_SPAWN_X` is 96, 192 and
  0 px). Whether an enemy is appearing there is seen only by the window rule.

**At the window edge.**
- An enemy that overlaps by 1 px is fully listed. An enemy that leaves the window drops out of the text. There is no
  memory of it beyond the tank's own plan and last turns.
- A bullet leaves the view when its centre leaves the window. A fast enemy bullet flies up to 15 cells in one 30-frame
  turn (0.24 px/ms), so a bullet fired from outside a small window can hit within the turn with no DANGER warning. This
  is part of what the partial view costs, the same in every arm.
- What the tank learns about hidden things through its own experience stays true and stays in: "destroyed 1 enemy"
  for a kill beyond the window, "YOU WERE DESTROYED" by an unseen bullet, and the global counts. An enemy close enough
  to block the tank is always in view (R is at least 4), so "blocked by a tank" never names a hidden tank.

**Enemy letters.** In the new version, letters follow the order in which enemies are created: A is the first enemy
of the stage, T the twentieth. An enemy is created when its spawn animation starts. That is the moment the stage's
"still to come" count drops, and the order is the same as the order in which enemies enter the field. This holds
whether or not a tank has seen the enemy. So both teammates use the same letter for the same tank, and a message can
name it. (In v1.2, letters follow the order the reader first sees each enemy. That is unchanged when the switch is off.)

**The rule for choosing R, fixed now** (on practice variations 1-3, then frozen):
1. **Candidates:** R = 4, 6, 8 and 10 cells (windows 10, 14, 18 and 22 cells wide; the map is 26). They are the
   constant `VIEW_CELLS_CANDIDATES = (4, 6, 8, 10)` at the top of `prompt.py`, beside `FULL_VIEW_CELLS = 26`.
2. **Practice games:** for each R, the share team and the share-nothing team (section 5) play maps 1-35 x variations 1-3
   in the partial view: 4 x 2 x 105 = 840 games. Also the share team in the full view on the same 105 games (they
   give the full-view donors of section 5). Variations 1-3 are practice seeds; no partial-view game has used them.
3. **Eligible sizes.** R is eligible only if both hold:
   - (a) **Private information exists.** Over turns where a tank is on the field and at least two enemies are on the
     field, a tank sees all of them on at most 20% of turns (share-nothing arm, both tanks pooled). The counts come from
     the logged `on_field` and `seen` fields, so no prompts are needed.
   - (b) **No floor and no ceiling.** The share-nothing team wins at least 10 of the 105 practice games, and the share
     team at most 95.
4. **Choice.** Among eligible sizes, find the largest share minus share-nothing difference in wins (point estimate over
   the 105 practice pairs). Take the largest R whose difference is within 2 points of that best one: a larger window
   is closer to the game as players know it.
5. **If no size is eligible,** stop. Report to the author. No test game is played until a changed design is written and
   committed.
6. **Checks at the chosen R, all on practice seeds, before anything is frozen:**
   - The scrambled team plays the 105 practice games, and the three scramble checks of section 5 are applied.
   - The identity check (test 28): the full-view share games equal the heeding scripts with the switch off, action for
     action.
   - The gate's thresholds (section 8) are computed from the practice pairs.
   - **A power statement.** The best of four sizes was picked, so the practice gain overstates the test gain, by up to
     about one standard error (about 5 points). The statement gives the expected test gain (the practice gain minus one
     standard error) and the chance that P1, P2a and the gate pass. If that chance is low, it says so before any test
     game.
7. **Freeze.** The chosen R goes into `prompt.py` as `VIEW_CELLS` (it must be one of the candidates). A dated amendment
   to this file records it with the practice report and every result of step 6. Both are committed before any test
   game. Then the author is shown R, the visibility choices of this section and viewer pictures of each tank's window,
   and says yes before the test games. A different R after the test would need a second test on new seeds, so R is
   settled first. The prompt wording itself is approved later, before any LLM game. The results at every size go to
   the appendix.

Why this rule: the purpose is a positive control, so we want the size at which information matters most, while the
game stays a game (both teams can still win and lose) and each tank truly lacks information. Picking it on practice
seeds keeps the test estimate free of the choice.

---

## 3. The code changes

**One switch, off by default.** A new reset option `viewWindow` (R in cells). When it is absent, the engine, the
observation, every prompt and every log are byte-for-byte as now. The kill recorder and the list of created enemies
are installed only when the switch is on. Section 4 pins this (tests 1-4).

**Engine (TypeScript, `env/`; `battle-city/` is never edited).**
- **New file `env/src/partialview.ts`:**
  - `windowBox(center, cells)`: the window in px, not cut. `cutBox(box)`: the same, cut to the map, for the text only.
  - `inWindow(box, window)`: the overlap test for tanks and power-ups; `bulletInWindow(bullet, window)`: the centre
    test. Both use the observation's positions.
  - `windowView(obs, scene, slot, cells, stepMs, entered)`: one player's view. It filters `tanks`, `bullets`,
    `powerUps` and `spawning` by section 2, recomputes every hint from the filtered lists (table below), and adds a
    `view` field: `{ window, cells, onField, appearing, entered }`. `onField` and `appearing` are the global counts of
    enemies; `entered` lists the ids of every enemy created so far, in order (so letters follow creation order).
  - `windowView` also removes every field that was built from all tanks. These are the teammate's start-position hints
    in `players[]` (`spawn.sight`, `aimedBy`), the teammate tank's own hint fields and each enemy's `intent`. Each is
    dropped, or recomputed from the view where the text uses it. The view's `views` field is undefined. None of these
    reach the text today, but test 6 checks they are gone, so later code cannot print them.
  - `recordKills(scene)`: wraps the scene's `killBot` (as `armorpair.ts` wraps `applyHit`) to record
    `{ id, by, how: 'bullet' }` and call the engine's own method unchanged.
    - `killBot` also runs when the shooter's tank is already gone. The engine then gives no credit: `killInfo` and the
      score do not rise. Such kills are recorded with `by: null`.
    - Grenade kills do not pass through `killBot` (BattleScene, `case 'grenade'`). So the recorder compares the living
      enemies before and after each frame and records the rest as `how: 'grenade'`. Each slot's grenade kills in a
      frame are the rise in its `killInfo` minus its credited bullet kills in that frame.
    - Nothing here is random.
- **`env/src/env.ts`:**
  - `ResetOptions.viewWindow?: number`: a positive integer. Classic game only (error with `versus` or `arena`). Every
    player must be an agent.
  - `reset()` installs `recordKills` before the scene's first frame, like the other rule hooks, only when the switch
    is on.
  - `tick()` appends each new enemy id to `entered`, only when the switch is on. An id is added when the enemy first
    appears among the scene's spawn animations (`scene.flickers`, side `bot`). `spawnBot` creates the tank there, before
    its animation. This is the same moment THE STAGE SO FAR uses for "entered" (`TOTAL_ENEMIES - remainingBots`).
  - `observe()`: when the switch is on, the global observation carries `viewWindow: R` and no per-tank hints (as in
    versus and arena, where "the hints are in the views"), and `observation.views` holds one `windowView` per player.
    This avoids computing each hint twice. The `viewWindow` field lets the prompt code tell a partial-view observation
    from a normal one.
  - `StepInfo.killed?`: the kills of the step, only when the switch is on.
- **`env/src/server.ts`:** no change (options pass through).
- **`env/viewer/replay.ts`:** passes `viewWindow` from the log's config to `reset`, and draws each tank's window as an
  outline. The author judges game moments from pictures, not text (their note of 13 Nov), so this is how they will see
  what each tank sees before approving R and the wording.

**How each hint is recomputed from the tank's own view.** The inputs are the view's tanks (own tank, teammate, enemies
in the window), the view's bullets (own, plus those in the window) and the view's power-ups. Terrain is the whole map.

| Hint | Where it is computed | What the view changes |
|---|---|---|
| LINES OF FIRE | engine `playerSight(map, viewTanks, me)` | A hidden enemy does not stop the lane. The lane can name a wall or the map edge as the first hit when a hidden enemy stands in front of it. |
| DANGER: bullets coming at you | engine `threatsTo(map, viewTanks, viewBullets, me)` | Only bullets in view. |
| DANGER: enemies facing you or your teammate, with dodges and shoot-first windows | engine `enemyAim(map, viewTanks, bot, stepMs, viewBullets)` for each enemy in view | Only enemies in view. The aim itself is exact: enemy bullets pass through other enemies, so only player tanks (always visible) block it. The bullets it reads are those of the tank the enemy aims at (`fireIn`, when that tank's gun is free): the reader's own, always visible, or the teammate's, which are filtered by the window. The text does not show the teammate's number, so nothing visible changes. |
| DANGER while destroyed: enemies aimed at your start | engine `aimsAtSpawn`, `spawnSight` with the tanks in the window around the start | Only enemies in that window. |
| DRIVING | engine `driveViews(map, viewTanks, me)` | Only lines of fire of enemies in view. |
| WHERE TO SHOOT FROM | engine `shotSpots(map, viewTanks, me, stepMs)` | Only enemies in view. |
| Power-up routes | engine `pickupRoutes(map, me, viewPowerUps, stepMs)` | Only power-ups in view. |
| RIGHT NOW: a bullet will hit the eagle | Python `_bullet_at_eagle` over the view's bullets | Only bullets in view. |
| RIGHT NOW: an enemy faces the eagle or its wall; an OPEN side and the nearest enemy beyond it | Python `_right_now` over the view's enemies and their `aim` | Only enemies in view. |
| RIGHT NOW: the eagle look-ahead ("THE EAGLE COULD BE SHOT BEFORE YOUR NEXT ANSWER") | Python `could_shoot` over the view's enemies | Only enemies in view. |
| The eagle's wall report | Python, from terrain | None. |
| Guard posts (v1.3 only; not shown in v1.2) | engine `guardPosts`, terrain only | None. |

A teammate's sighting never enters a hint. So any gain from talk must come from reading the message. With `R = 26`,
every view's hints equal the hints the engine gives now with the switch off (pinned in section 4).

**Python.**
- **`python/battle_city_bench/env.py`:** `reset(..., view_window: int | None = None)`, sent as `viewWindow`.
- **`python/battle_city_bench/llm/prompt.py`:**
  - Constants at the top: `VIEW_CELLS_CANDIDATES = (4, 6, 8, 10)`, `FULL_VIEW_CELLS = 26`, `VIEW_CELLS` (the frozen R,
    one of the candidates, set by the amendment after practice), `PV_PROMPT_VERSION = "1.2-pv"` (silent) and
    `PV_TALK_PROMPT_VERSION = "1.2-pv-talk"` (talking). Every window size the text can state comes from these
    constants, and each is pinned by an engine test (test 15).
  - `pv_edits(cells)`: the rules-text edits of section 11. `build_rules_pv(decision_ticks, slot, cells, talk)`:
    v1.2's team rules with `pv_edits`, plus `talk_edits` when talking, applied with the existing `_apply_edits`
    (which fails if an old text is not found exactly once).
  - `render_turn`: new branches keyed on `obs.get("view") is not None`, which only partial-view observations have. They
    add the YOUR VIEW line, use the global counts in THE STAGE SO FAR (with "appearing" counting enemies only), and
    change the headings and the "nothing here" sentences listed in section 11. Without a `view` field, the function
    runs exactly as now.
  - **No silent fallback.** If `render_turn` gets an observation that has `viewWindow` but no `view` (the global
    observation of a partial-view game), it raises an error. Otherwise that game would silently get the v1.2 text with
    every hidden enemy in it.
- **`python/battle_city_bench/llm/run.py`:** `run_episode(..., view_window: int | None = None)`.
  - Guards, like the other versions: two agent players, turn mode, v1.2 team rules or 1.2-talk, and no other change
    (no v1.3, look-ahead, no-hints, bullets rule, standing-still rule, joint play or versus).
  - **Scripts only.** It raises an error unless both players are marked `scripted`, as the armor-pair and open-wall
    rules already do. This stays until the author approves the wording; lifting it is its own commit after that OK.
    "1.2-pv" and "1.2-pv-talk" stay out of `config.PROMPT_VERSIONS`, so neither the sweep nor the launcher can pick
    them.
  - `view_window` must be one of `VIEW_CELLS_CANDIDATES` or `FULL_VIEW_CELLS`.
  - It passes the window to `env.reset`. Each seat's text is rendered from `obs["views"][slot]`, and its outcome by
    `describe_outcome` on the two views.
  - Before rendering, the shared `Labels` object is given `view["entered"]` in order, so letters follow creation order.
  - The rules come from `build_rules_pv`.
- **`python/battle_city_bench/llm/replay.py`:**
  - `_reset` passes `view_window=config.get("view_window")`. The window does not change the game, so states verify
    either way. Passing it lets a replay re-render the turn texts (A2, A4).
  - For partial-view logs, `verify_log` also recomputes `killed` and each seat's `seen` from the replay and compares
    them with the log. The main measures (section 7) depend on these two fields, and `state_of` checks only the two
    player tanks' positions and scores.
  - The docstring gets the new format.
- **No change** to `seats.py` (`state_of` reads the global observation), `players.py`, `sweep.py` or the launcher.
  `sweep.py --view-window` comes only with A3c, after the wording is approved.

**How the message channel carries sightings for scripts.** It is the 1.2-talk channel unchanged: each answer's
`message` reaches the teammate at the next pause, one turn (30 frames, 500 ms of game time) later, in TEAM TALK.
Messages are cut to 300 characters (`TALK_MAX_CHARS`).
- The existing heeding script (`team_pairs.Script`) cannot be used as it is. It has no `schema`, so `run_episode` with
  talk on raises an error. Its answers have `raw=""`, so `message_of` would return "" and a share team would silently
  send nothing.
- So the teams use a subclass. It sets `schema` and `scripted = True`, and returns its answer as JSON in `raw`, with
  the `message` in it, as `TalkingIdlePlayer` does.
- Test 27 checks end to end that a share message reaches the teammate's TEAM TALK. Section 5 gives the format and the
  reader.

**Log fields added** (all other fields as in 1.2-talk logs):
- **Config record:** `"view_window": R`, `"prompt_version": "1.2-pv"` or `"1.2-pv-talk"`. Scripted runs also pass, via
  the existing `config` argument, `"team": "share" | "none" | "scrambled" | "share-trusting"` and, for scrambled,
  `"donor": "<log name>"`, `"donor_sha256": "<SHA-256 of the donor log>"` and `"scramble": {"offset": 10, "shift": 1}`
  (section 5).
- **Each seat's turn part:** `"seen"`: the letters of the enemies in that seat's view this turn.
- **Each turn record:** `"killed"`: `[{"id", "letter", "by", "how"}]` for the step, and `"on_field"`: the global count of
  enemies on the field. Practice logs keep no prompts, so window rule (a) reads these fields.
- **Summary:** `"view_window"`.
- The `"after"` checkpoint is not changed, so `same_state` and every older log are untouched.
- **Kept apart from the talk results.** Partial-view logs carry `"talk": true`, like the logs of S5. So every analysis
  filter uses the exact `prompt_version` and `view_window`, and these logs stay in their own results folder.

**New fixtures.**
- `python/tests/fixtures/logs/v4_turn_partial_view_talk.jsonl`: two share scripts, R = 6, prompts logged. A free search
  picks the game: the first (map, variation) in order whose game has at least one non-empty message and one kill
  within 60 turns. (On map 1, variation 1, enemies start at row 0 and drive about 1.9 cells a turn, while the start
  windows begin at row 18, so 8 turns would not show both.) The fixture runs from the start to the first turn by which
  both have happened. Prompts are about 3-4 KB per seat per turn, so it stays under about 0.5 MB, about the size of
  the existing `v4_turn_collect.jsonl`.
- `v4_turn_partial_view.jsonl`: the silent version, 1.2-pv, 5 turns.
- `test_logs.py` and `env/test/viewer-replay.test.ts` already replay every file in that folder. The header text of
  `test_logs.py` gets a line for the new format.

**Run tools** (in the results folder, not in the package): `tools/pv_teams.py` (the three teams, the trusting reader
and the game runner, in the style of `team_pairs.py`), `tools/pv_window.py` (the practice report, the choice of R by
section 2, the scramble checks and the power statement), `tools/pv_report.py` (measures and tests, sections 7-8) and
`tools/pv_gate.py` (the gate: thresholds from practice data, then one comparison after the test).

---

## 4. Tests

Each test is written before the code it checks, and each check is also broken on purpose once to see it fail.

**The switch off changes nothing.**
1. **Rules text.** Pin the SHA-256 (first 16 hex digits) of `build_rules_talk(30, 0)` and `build_rules_talk(30, 1)`
   taken before any change, beside the v1.2 pins already in `NewRulesTextTest` ("1.2 two players p1" `8f110d423b782bb4`,
   "p2" `4d660a40e01beb65`). All must stay equal.
2. **Turn texts.** Replay the fixtures `v4_turn_two_models.jsonl` and `v4_turn_talk.jsonl`, re-render every turn with
   the current code, and compare with the logged prompts word for word. (Where an older fixture was written before a
   later hint, the test covers only fixtures whose prompts the current code reproduces today; that list is recorded
   first.)
3. **Old fixtures still verify** (`test_logs.py`, `viewer-replay.test.ts`, unchanged).
4. **Whole-state identity.** For maps 1, 12 and 33 at variation 1, play a full game with a fixed random policy with the
   switch off and with `viewWindow` 6. Tank and bullet positions, scores, terrain, enemy queue and result must be
   identical at every step. The window and the kill recorder only observe. With the switch off, the scene's `killBot`
   is the engine's own method, and the observation has no `view`, `views`, `viewWindow` or `killed` field.

**What is hidden** (`env/test/partialview.test.ts`).
5. **Geometry.** For a tank at a known spot and R, the window equals the px box of section 2. An enemy whose box is R
   cells minus 1 px from the tank's box overlaps by 1 px and is in view. An enemy exactly R cells away only touches the
   edge and is out, and so is one R + 0.25 cells away. A bullet is in by its centre. The test uses the observation's
   rounded positions, as the text does.
6. **Nothing hidden leaks.** Over 300 steps on three maps, each view's tanks are exactly: its own tank, the teammate,
   and enemies overlapping its window. Its bullets are its own plus those with centres inside. Its power-ups and
   appearing enemies follow the same rules, and player tanks that are appearing are always kept. Nothing else is in
   the view: no `spawn.sight` or `aimedBy` built from hidden tanks in `players[]`, no hint fields on the teammate's
   tank, no `intent` on enemies, and no `views` field.
7. **Hints use the view only.** In each view, `sight`, `threats`, `drives`, `shots`, `pickups` and each enemy's `aim`
   equal the perception functions called with the view's lists. A pinned scene: a hidden enemy stands in a lane in
   front of a wall; LINES OF FIRE names the wall, and the global hint names the enemy.
8. **The full window equals today's hints.** With `viewWindow` 26, every view's hints equal the switch-off hints for
   that tank, over 200 steps of 3 maps. Because membership uses the uncut box, a bullet briefly off the map stays in
   view, as it is in the switch-off observation.
9. **While destroyed,** the window is centred on the start position.
10. **Creation order.** `entered` lists enemy ids in creation order. Its length is 20 minus the enemies still in the
    queue (`remainingBots`). No player tank id is ever in it.
11. **Kill recorder.** For whole games, per slot and type, the credited bullet kills (`by` not null) plus the grenade
    kills equal the step-by-step rise in `killInfo`. Kills with `by: null` are those whose shooter's tank was already
    gone; the engine credits nobody for them, and they are checked to give no rise. Grenade kills are marked as such.
    No id is recorded twice.
12. **Guards.** `viewWindow` with versus, arena or an autopilot seat raises an error.

**The turn text** (`python/tests/test_partial_view.py`).
13. **No hidden enemy in the text.** Render both seats' texts for 300 turns of three games. No hidden enemy's letter
    or position appears anywhere except in TEAM TALK. The map draws no hidden tank, no power-up out of view, and no
    bullet out of view other than the tank's own.
14. **The rules text** of 1.2-pv and 1.2-pv-talk differs from v1.2's team rules (and 1.2-talk) only by the listed edits
    (the method of `TalkRulesTest`), and each edit's old text occurs exactly once.
15. **Facts stated are engine facts** (the `EngineConstantsTest` rule). The text's "within R cells" comes from
    `VIEW_CELLS_CANDIDATES` or `FULL_VIEW_CELLS`. For each of these values, the test places an enemy in the engine R
    cells minus 1 px from the tank's box (in view), exactly R cells away (out of view) and R + 0.25 cells away (out of
    view). "You see M of the N enemies on the field" matches the view's counts.
16. **Letters** follow creation order and are the same in both seats' texts.
17. **Guards** in `run_episode`: two agents, turn mode, no other version change, a window size from the constants
    only.

**Replay of new logs.**
18. The two new fixtures verify. Their logged prompts re-render word for word from a replay with the window from the
    config.

**The scripts.**
19. The share sender's message lists exactly the enemies in its view, in the format of section 5.
20. The reader acts only on sightings whose letter is not in its own ENEMIES IN YOUR VIEW list, only when steps 1-4 of
    the hint follower give nothing, and never while its tank is destroyed or reappearing.
21. The heeding script's section parsers find every section in partial-view texts: RIGHT NOW, LINES OF FIRE, DRIVING,
    WHERE TO SHOOT FROM, DANGER, POWER-UPS IN YOUR VIEW, ENEMIES IN YOUR VIEW and the YOUR VIEW line.
22. **Full view, identical games.** In the full view the main reader never acts on a message (every reported enemy is
    in its own list), and the exploring step never acts (every enemy on the field is in view). So the three full-view
    arms FS, FN and FX must give identical actions, turn by turn, on every pair. The run checks this on all 105 pairs.
    Broken on purpose: one changed action must be caught.
23. **Scrambled relay.** The message delivered to a seat at turn t + 1 equals the donor game's same-slot message
    written at turn t + 10, with every letter moved one place on (section 5), or "" if the donor game had ended by then.
    The config's `donor_sha256` matches the donor log. Broken on purpose: a donor shifted by one more turn, and a
    message with its letters not moved, must each be caught.

**New tests after the reviews.**
24. **Not playable by a model.** `run_episode` with `view_window` and any player not marked `scripted` raises an error.
    "1.2-pv" and "1.2-pv-talk" are not in `config.PROMPT_VERSIONS`.
25. **No silent fallback.** `render_turn` given an observation with `viewWindow` but no `view` raises an error.
26. **The new log fields are checked.** `verify_log` recomputes `killed` and each seat's `seen` from the replay. A log
    with one changed `seen` letter, and a log with one changed `killed` entry, must each fail.
27. **Messages arrive.** In a short game of two share scripts, the message one tank writes at turn t appears word for
    word in the other tank's TEAM TALK at turn t + 1.
28. **The full view plays the base game, for scripts.** The full-view share team at R = 26 plays the same games as the
    heeding scripts with the switch off, action for action: on practice variations 1-3 before any test game (section 2,
    step 6), and on test variations 14-16 with the test. This shows that the renamed headings and the new letters did
    not change what the scripts read. Test 21 only checks that the sections are found.
29. **The exploring step.** It acts only while the tank is on the field, at least one enemy is on the field, none is in
    its view, and steps 1-6 gave nothing. Pinned on hand-made turn texts. In the full view it never acts (tests 22
    and 28).
30. **The reader's map parsing.** On hand-made turn texts: a sighting whose letter is in the reader's own ENEMIES IN
    YOUR VIEW list is skipped; `E` blocks a path only at the eagle's cells, so enemy E's cells do not block; `*` and `o`
    count as blocked.

**Where tests run.** Light unit tests on the laptop, one process at low priority. Anything over about 5 minutes (the
whole-game identity tests, the full suites) runs on the Duke cluster as a Slurm job.

---

## 5. The three scripted teams

All three are built on the heeding scripts: the careful hint follower that never fires when LINES OF FIRE names its
teammate first in a way its bullet could leave. They run as the subclass of section 3, which carries the message. Both
tanks of every team run the same code. **The teams differ only in what the channel carries.**

**The sender** (what each tank writes each turn, from its own turn text only):
- *Share:* every enemy listed in its own view this turn, as
  `seen: C row 3.0 col 12.5 down; F row 10.0 col 4.0 left`
  Letters as in the text; positions as the text gives them (top-left corner, one decimal); the way it faces. Enemies
  only, no bullets or power-ups. When it sees no enemy, the message is "" (TEAM TALK then shows nothing new). Six
  enemies at most are on the field, so a message stays under about 170 characters, below the 300-character cut.
- *Share nothing:* always "".
- *Scrambled:* a real share message from another game, moved in time and with its letters changed.
  - **The rule.** The message delivered at turn t + 1 is the one the share team's same-slot tank wrote at turn
    **t + 10** in a donor game, with every letter moved **one place on** (A becomes B, ..., S becomes T, T becomes A).
    If the donor game had ended by turn t + 10, the message is "". The number of such turns is reported.
  - **The donor game** is a share game on the **same map** with another seed, in the same view and at the same R. For
    a test game at variation v (14-16), it is the practice game at variation v - 13 (1-3). For a practice scrambled
    game at variation v (1-3), it is the practice game at the next practice variation (1 takes 2, 2 takes 3, 3 takes
    1). In the full view, the donor is the full-view practice share game.
  - **Why the same map.** The cells named are real open ground on this map, so the message is plausible.
  - **Why the offset and the letter shift.** On a given map, enemies are created in a fixed order. They enter at the
    three entry points in a fixed cycle (enemy k at col 12, 24 or 0, by k mod 3; `BattleScene.spawnBot`). The first
    one enters at once, and the next ones follow on a fixed timer while fewer than six are on the field. The seed
    changes only their later moves. So a same-turn message from another seed would often name the right letter near
    the right cell, and a donor from another map would not help, since the cycle is the same on every map. The 10-turn
    offset moves the sightings to another moment of the game. The letter shift breaks the link between a letter and
    its entry point, since a shift of one is never a multiple of 3.
  - **Three checks on the practice games, with bounds fixed now.** The scrambled team plays the 105 practice games at
    the chosen R (section 2, step 6). The reference turn of a delivered message is the turn before it arrives, as for
    a real message. True positions come from replaying the log.
    - (i) At most 10% of the scrambled sightings the reader acts on have any real enemy within 1.0 cell (in both row
      and col) of the reported cell at the reference turn.
    - (ii) At most 10% of all scrambled sightings are within 1.0 cell of where the enemy with that letter really is at
      the reference turn.
    - (iii) The scrambled team acts on a sighting on between half and twice the share of turns on which the share team
      does.
    - The share team's own rates for (i) and (ii), and the difference PX - PN on practice, are reported beside them.
  - **If any bound fails,** the fallback rule, fixed now, is used instead: an offset of 20 turns and letters moved two
    places on (A becomes C). It is checked the same way on the same practice games. If it fails too, stop and report to
    the author. No test game is played until a changed rule is written and committed. Either way, the choice is made
    on practice games, before any test game.
  - Why practice donors: they exist before any test game, so each test batch is complete on its own.

**The reader** (how a tank uses its teammate's message). The careful hint follower's steps stay in their order, with
two steps added:
1. A way out of an incoming bullet (DANGER).
2. The first RIGHT NOW item that says what to do.
3. A clear shot now (LINES OF FIRE).
4. The quickest firing spot (WHERE TO SHOOT FROM).
5. **New: a sighting outside its view.** It applies only when the follower's answer for steps 1-4 would be the
   power-up answer ("Power-up.") or the turret answer ("Turret."), and only while the YOU line shows the tank on the
   field. The follower also answers "Turret." while the tank is destroyed; this step never acts then.
   - It takes the teammate's message sent at the previous turn (TEAM TALK line `turn t-1, teammate: "seen: ..."`).
     Older messages are not used.
   - It skips every sighting whose letter is in its own ENEMIES IN YOUR VIEW list. Where it can look for itself, it
     trusts its own view. The list is exact, unlike the YOUR VIEW line, which is rounded to 0.1 cell.
   - For each remaining sighting, it searches the turn text's MAP for the shortest path of 1-cell steps for a 2 x 2
     tank.
     - Blocked: `# + @ ~ X`, the eagle's cells (from the EAGLE line) and the map edge. `E` blocks only at the eagle's
       cells; elsewhere it is enemy E, which stands on open ground.
     - `*` (a bullet) and `o` (a tank appearing) also count as blocked, because they can be drawn over water.
     - Tank letters and power-up marks do not block, as for the engine's power-up routes.
     - The goal is any position from which the sighting's box would overlap its window.
   - It picks the sighting with the shortest path (ties: the earlier letter).
   - It drives the path's first straight leg: `move` that way, `cells` = the leg, `fire` false. The leg is capped at
     DRIVING's free distance that way. If DRIVING says the drive enters a line of fire before the leg ends ("DANGER
     after X cells"), it stops 0.1 cells short of X, or skips this sighting if that is under 0.5 cells (the careful
     rule). The plan text says `Sighting C.`, so these turns can be counted.
6. The first leg of a power-up route.
7. **New, the same for all three teams: exploring.** It applies when the answer so far is the turret answer, the YOU
   line shows the tank on the field, THE STAGE SO FAR shows at least one enemy on the field, and the YOUR VIEW line
   shows that the tank sees none of them. The tank drives the first leg of the shortest path toward the nearest enemy
   entry point (row 0; col 0, 12 or 24) whose 2 x 2 box is outside its window. The goal, the path rule, the cap and
   the careful rule are those of step 5. The plan text says `Exploring.`
   - Why: without this step, every step of the hint follower needs something in view. A tank that sees nothing would
     give the turret answer (face up and fire) and never move. In the partial view that happens on many turns; rule
     (a) of section 2 makes sure of it. The share-nothing team would then be mostly a still turret, while the share
     team drives toward enemies. A gain over a still turret would mix information with movement. A reviewer would call
     that reference team a straw man, and it would repeat the lesson of 15 Nov, when a side difference (more
     computing), not coordination, explained a gain.
   - In the full view this step never acts: when enemies are on the field, the tank sees them.
8. The turret answer (face up and fire), as before.

The sighting step comes before power-ups so that, at a moment with no enemy in view and no danger, a reader with a
fresh sighting always goes toward it. That is the known answer the A4 re-ask needs from the scripts.

**The secondary pair: share, with a trusting reader** (arms PT and FT; Claude's addition after the review; free, 210
games; it can be dropped before the commit without touching P1 or P2).
- The sender is the share sender. The reader is the same, except in step 5. There it acts on every sighting, also on
  enemies it sees itself, and its goal is any position from which the sighting's box would overlap a 4-cell window
  around it (the smallest candidate size).
- In the full view, it then drives toward enemies its teammate names, which it also sees. So its full-view effect is
  not zero by construction. The interaction (PT - PN) - (FT - FN) then becomes a real check: the positive control for
  the interaction test of A3c.

**What follows by construction.**
- *Share nothing* plays the heeding scripts plus the exploring step on the partial-view text.
- In the **full view**, every reported enemy is in the main reader's own list, so step 5 never acts, and step 7 never
  acts either. The three full-view teams with the main reader play identical games (test 22), the same games as the
  heeding scripts with the switch off (test 28). So for scripts, P3 and P4 are checks of the pipeline, not findings
  (section 8).
- Risk taken on purpose: a reader that leaves the base to hunt or explore may lose the base more often. Lost bases are
  reported.

---

## 6. The arms and the pairing

**Games:** maps 1-35 x variations **14, 15 and 16** = 105 games an arm. A check of every seed recorded in `results/`
(7 Dec) found variations 0-13, 20-25 and 91 only; 14-19 and 26 and above appear in no recorded game. Before the run,
the job checks 14-16 again against the A2 list of every logged game, if that list exists by then. A3b, if it runs,
should take 17-19 so the two never share games.

| Arm | View | Channel carries | Role |
|---|---|---|---|
| PS | partial (frozen R) | share | main |
| PN | partial | share nothing | main (reference team) |
| PX | partial | scrambled | main |
| FS | full (R = 26) | share | pipeline check |
| FN | full | share nothing | pipeline check |
| FX | full | scrambled | pipeline check |
| PT | partial | share, trusting reader | secondary |
| FT | full | share, trusting reader | secondary |

8 x 105 = 840 test games (630 in the six main and check arms, 210 in the secondary pair). Turn mode, 30 frames an
answer, 180 s (the team games' settings), prompt 1.2-pv-talk (the draft text; scripts read only the turn text). Also,
for test 28, the heeding scripts with the switch off on the same 105 games.

**Pairing.** Every arm plays the same 105 (map, variation) games. A pair is one (map, variation) in two arms. The map
fixes the terrain, the enemy order, the entry points and the entry timer. The variation (the seed) fixes the enemies'
random choices. The games then differ by what the tanks do. All contrasts are paired.

**Batches.** Variation 14 first (8 x 35 = 280 games). Read the results themselves, not only the counts: a few games'
turn texts, messages, sighting and exploring turns, scrambled deliveries, and the viewer pictures. Then variations 15
and 16.
- **Stop at the first surprise.** A surprise is a validity failure only: a crash, a replay failure, a failure of test
  22, 23 or 28, or a parse failure. An outcome is never a surprise. On 15 Nov, variation 6 alone was level (17 against
  17), while all 105 games gave +12.4 points.

---

## 7. Measures

Per game, from the summary and the log:
- **Win (main):** `result == "won"`: all 20 enemies destroyed within 180 s with the eagle intact.
- **Team kills:** both players' kills, as the engine counts them in `killInfo` (grenade kills count, as on the game's
  results screen). Kills the engine credits to nobody (`by: null`: the shooter's tank was already gone) are reported
  separately.
- **Lost base:** `result == "eagle"`.
- **Both tanks out:** `result == "dead"` (secondary).
- **Share of kills on enemies first learned of from a message.**
  - *Numerator:* bullet kills credited to tank i (from `killed`, `how == "bullet"`, `by == i`) of an enemy e such that,
    before e first appeared in i's view (`seen`), a message delivered to i named e's letter at a cell within 1.0 cell
    (in both row and col) of where e really was at the turn the message was written (for a scrambled message: the turn
    before it arrived). True positions come from replaying the log (free and exact).
  - *Denominator:* all credited bullet kills by both tanks in that arm. Grenade kills are left out of both and reported
    separately.
  - It is 0 for share nothing by definition. For scrambled it counts only chance matches.
- **Descriptive, labelled as such:** turns acting on a sighting (`Sighting` in the plan); exploring turns
  (`Exploring`); turns a tank sees no enemy; turns where a tank sees all enemies on the field; scrambled turns with an
  empty donor message; the scramble checks (i)-(iii) of section 5 on the test games.

---

## 8. Predictions, tests and the gate for any LLM game

**Method for every contrast.**
- Per-pair difference (arm A minus arm B, wins as 0 or 100).
- **The test:** the exact two-sided sign-flip test with the map as the unit, as in the paper's 42 planned tests and the
  talk and coordination reports. Each map's summed difference over its three variations flips sign at random under
  the null; the exact null distribution comes from convolving the maps (the house helper `signflip()` in
  `results/2026-11-04-statistics/tools/stats.py`). The relative P2b is doubled per pair, so its values are whole
  numbers.
- **The size:** bootstrap over maps. Resample the 35 maps with replacement, keeping a map's three variations together;
  10,000 resamples, `random.Random(1)`, as the house helper `boot()` in `haiku_power.py`. 95% percentile intervals,
  two-sided. The intervals give the size only; they do not decide whether a prediction holds.
- **When a prediction holds (one rule):** its Holm-adjusted exact p is below 0.05 within the family below, and its
  estimate is on the predicted side.
- "Detectable" = k x the bootstrap standard error, with k = 2.8 for a single two-sided test at 5% with 80% power, as in
  the earlier reports.

**Predictions, committed before any test game:**

| | Prediction | Per-pair value | Holds if |
|---|---|---|---|
| P1 | In the partial view, share beats share nothing in wins. | PS - PN | Holm-adjusted exact p < 0.05, and the estimate > 0 |
| P2a | Scrambled scores below share. | PS - PX | the same, estimate > 0 |
| P2b | Scrambled messages recover less than half of the sharing gain. | (PX - PN) - 0.5 x (PS - PN) | the same, estimate < 0 |
| P3 | In the full view, the three arms with the main reader play identical games. | FS, FN, FX game by game | identical in all 105 pairs (test 22). A pipeline check, not a test and not a result. |
| P4 | The partial-view gain minus the full-view gain is above 0. | (PS - PN) - (FS - FN) | Equals P1 pair by pair, because FS - FN is 0 by construction. Not a separate result and never counted as a second confirmation. |

- **What the scripted control validates.** Only the reference-team check (P1) and the content check (P2a, P2b). The
  interaction that A3c will test (P4) has no positive control in the main arms; the secondary pair gives it one.
- **The family.** P1, P2a and P2b, corrected by Holm's method. This is the scripted control's own family.
  - For comparison only, each test's Holm-adjusted p is also given as if the three joined the paper's 42 planned tests
    (a family of 45), as the paper did when its family grew from 22 to 42. The 42 tests' own verdicts are not
    restated, and the 42 are not regrouped.
- **Why P2b is relative.** The first draft asked for the upper end of PX - PN below +10 points. On the earlier scripted
  controls the spread of a 105-pair win difference is 4.5 to 5.5 points. So even with no effect at all, that bound
  would pass only 44-60% of the time. The paper's own best tie (+0.0; -10.5 to +10.5) would fail it. With a sharing
  gain of +25, the relative value has an expected size of -12.5, which 105 pairs show easily.
- **Reported beside the family, two-sided:** PX - PN with its interval and exact p, and whether its upper end is below
  +10 points (the first draft's bound). Above 0, plausible but false sightings help. Below 0, false sightings cost wins
  (the cost of false sightings). PS - PX is read as "true against false content", not as the value of true content,
  because it includes that cost.
- **Checks that the scripts used the messages** (outside the family; without them a null P1 cannot be read):
  - M1. The share team acts on a sighting in at least half of its games.
  - M2. The scrambled team acts on a sighting on between half and twice the share of turns of the share team (also
    check (iii) of section 5 on practice).
  - M3. The share of kills on enemies first learned of from a message is higher in PS than in PX (point estimate, with
    its bootstrap interval).
- **Secondary, two-sided, labelled:** the same contrasts in team kills and lost bases; the message-first share in PS
  against PX. The secondary pair: FT - FN (the full-view effect of a reader that trusts every sighting) and the
  interaction (PT - PN) - (FT - FN), predicted above 0, with exact p, outside the family.
- **Claude's guesses** (not tests; written so they can be checked): at the chosen R, P1 +10 to +30 points (lower than
  the first guess, because the reference team now explores); PX - PN between -10 and +10; PS loses the base more often
  than PN; the message-first share in PS 30-60%, in PX under 5%.

**Power, from the earlier scripted controls** (their spread; the partial view may spread more, because readers act
often and pairs separate early; the practice games will tell). For P1, 105 pairs detect a true gain of about 13-16
points, or about 15-18 at Holm's strictest step. At +10 the chance of detecting it is only about 40-50%. 105 stays the
main count, because "the same checks at the usual number of games" is the point of the control. The power statement
of section 2 (step 6) redoes this on the practice spread before any test game.

**What a result means, written now.**
- **P1 fails.** One of three readings, fixed now. In each, A3c and A7b are dropped (paper plan section 6); A4 still
  runs.
  - *Inconclusive* (the interval includes 0 and reaches +10 points or more): a T2 row with the games it would need.
  - *Ruled out* (the upper end is below +10 points): "in this game, even a script that acts on every sighting gains
    little in wins".
  - *Wins miss it* (P1 fails, but team kills, message-first kills or sighting turns clearly rise): S4's point that
    measures of how the tanks play see what wins miss.
  - If M1 or M2 fails, a null P1 is reported as "the scripts rarely used the messages", not as a blind spot of the
    checks.
- **P2a holds, and scrambled also gains** (PX - PN above 0): a finding, written now: "plausible messages alone help;
  true ones help more". It is not a design failure.
- **P2a fails:** the checks did not tell true from false content. The content claim is not made, and the gate fails.
- **P2b fails** (scrambled recovers half the gain or more): the content claim is weakened to "much of the gain comes
  from moving toward plausible places", and reported so.
- **Any change of design after the test** is a new plan, committed first and tested on new variations (26 and above).
  Both results are reported. The changed design never replaces the first result.

**The gate for any LLM game in the partial view (A3c, A7b).** Question: is the scripted gain at least as large as what
105 Haiku games a view could detect? If even a script built to use messages gains less than that, a Haiku test would be
unlikely to be informative at that number of games.

The thresholds are computed from practice data, before any test game, and committed in the window-size amendment
(section 2, step 6):
- `SE_S`: the bootstrap standard error of the PS - PN win difference over the 105 practice pairs at the chosen R.
- `SE_H`: the same for Haiku talk minus silent in the full view, v1.2, on the 105 pairs of S5 (53 against 59 wins;
  `results/2026-11-14-talk-test`, `2026-11-17-talk-replication`, `2026-11-15-haiku-team-power`). It stands in for the
  spread of Haiku's own paired differences; the max() below covers Haiku's own randomness.
- `k`: the A3c interaction test sits in a Holm family of four (the four A3c predictions of the paper plan). At Holm's
  strictest step that test needs two-sided p < 0.05/4, so with 80% power k = 2.50 + 0.84 = 3.34, not 2.8.
- The A3c interaction is a difference of two paired differences, one per view. So
  `MDE_105 = k x sqrt(max(SE_S, SE_H)^2 + SE_H^2)`.
- `MDE_210 = MDE_105 / sqrt(2)`. On the 15 and 16 Nov scripted games, doubling the games per map cut the spread by
  1.34 to 1.41. The amendment checks the same on the Haiku talk pairs (the spread with one, two and three variations a
  map). If doubling cuts it by less than sqrt(2), the measured ratio is used.
- Expected from S5's published interval (-14.3 to +2.9, so `SE_H` about 4.4): `MDE_105` at least about 21 points,
  `MDE_210` about 15.

After the test, one comparison:
- **Pass at 105 a view:** P1 and P2a hold (Holm), M1-M3 hold, and the P1 estimate (which equals P4 for the main
  reader) is at least `MDE_105`.
- **Pass only at 210 a view:** the same, with `MDE_210` <= the P1 estimate < `MDE_105`. 210 games a view need the
  author's decision.
- **Fail:** anything else. A Haiku team test in the partial view is then unlikely to be informative, and none is
  proposed.
- P2b is not a condition of the gate. It is reported in the family and carries the content claim.
- The secondary interaction (PT - PN) - (FT - FN) is reported beside the gate. If it is below `MDE_105`, the report
  says that A3c's interaction test may be weak even if the gate passes.
- **Limits of the gate.** The script is not an upper bound for Haiku: it ignores bullets and eagle threats a teammate
  could report, and Haiku may use messages in other ways. The scripted gain is measured over a reference team that
  explores, so it is not inflated by a still turret.
- **Passing the gate is not permission.** Any LLM game still needs the author's OK on the wording (section 11) and its
  own yes as a run.

**For A3c's own plan, written now so it cannot be chosen after the data.**
- The LLM claim needs both results: talk raises wins in the partial view, and the interaction (the partial-view talk
  effect minus the full-view one) is above 0. The full-view talk effect was negative (-5.7 points), so the interaction
  could come out positive with no partial-view gain at all.
- If the partial-view effect holds but the interaction does not, the paper says: "talk raised wins in the partial
  view, but the gain was not shown to depend on private information", plus a T2 row with the games the interaction
  would need. P is not added to the main claim.

---

## 9. Compute, where it runs, and the Drive copy

**Measured.** The 70 script-team games of 14 Nov (35 heeding, 35 splitting; Duke, 4 workers, variation 6) took 4.7 s
of wall time each on average (most 7.0 s), for 119 turns on average (from the logs' own `wall_seconds`). That is about
0.04 s a turn.

**Estimated.**
- Partial-view games may last longer, because fewer kills means more games run to the 180 s limit (360 turns). The
  bound is about 14 s a game. With the switch on, each hint is computed once, in the views, so the cost per turn
  should stay about the same.
- **Games:**
  - a dry run of about 12 games;
  - practice: 840 (four sizes, two teams) + 105 (full-view share) + 105 (scrambled at the chosen R; 105 more if the
    fallback scramble is needed) + 105 (heeding scripts with the switch off, test 28) = 1,155 to 1,260;
  - test: 840 (eight arms) + 105 (heeding scripts with the switch off, test 28) = 945;
  - in all, about 2,100 to 2,220 games.
- **Total:** at most about 9 CPU hours to play, and about as much to replay every log for the check. So about 17 CPU
  hours at most; I expect about 7.
- **Disk:** logs with prompts for the 840 test games (about 1 MB a game raw, about 40 MB as tar.xz, scaled from the 70
  script-team logs: 74 MB raw, 2 MB packed). Practice games are logged without prompts; they can be re-rendered.

**Where.**
- **The Duke cluster, while access lasts.** Partition `PARTITION`, `sbatch` jobs of 8 cores and 6 GB, never on the login
  node.
  - The project's scratch folder was deleted on 24 Nov. So the first job sets the code up again from the committed
    revision (`npm ci` and `npm run build` in `env/`, a Python venv), on a compute node.
  - The job cancels only its own job ids.
  - If the queue will not start a job within minutes, tell the author at once, with the options (laptop, an AWS
    machine, wait).
- **The laptop:** only the code, the light tests and the dry run (one process, `nice -n 10`, after checking `uptime`
  and `memory_pressure`).
- **Fallback if Duke is gone: one AWS machine, which needs the author's yes first.**
  - For example, a 16-core c7i.4xlarge in us-east-1 for about 3-4 hours, setup included.
  - At about $0.71 an hour (on-demand list price as I recall it, not checked; checked on the AWS price page before
    asking), that is about $3-5 of the AWS credit, with storage and margin.
  - The paper plan's $5-15 was a looser earlier estimate.
  - A spend stop at the estimate.

**Results to Drive** (the author's rule: cluster disks are not storage).
- Into `battle-city-bench-archive-2026-11/results/<date>-partial-view/`.
- Always with `rclone --config ~/.config/rclone/rclone.conf ... remote:`, never plain
  `remote:`. Re-check the login with a small `lsf` first.
- Large archives stream from Duke straight to Drive, never stored on the laptop:
  `ssh ... 'tar cJf - X | tee >(md5sum >&2)' | rclone ... rcat remote:...`, then compare with `rclone md5sum`.
- Small files: `rclone check --one-way`, 0 differences.
- Copied: all logs, the per-game rows, the job scripts, the exact code revision, the practice and test reports, the
  scramble checks and the gate's thresholds and comparison.
- No Drive login and no key goes on the cluster.
- The run is done only after the copy is verified.

**In the same commit as each result** (project rule): the results folder with its README, its row in
`docs/results_catalog.md`, and its block in `paper/draft.md` Part VI. Then `python3 -I paper/tools/draft_coverage.py`
must print "all covered".

---

## 10. Risks, and what each would change

| Risk | What it would change |
|---|---|
| **The scripted gain is small.** Share nothing still kills the enemies that come to the base, because enemies head for the eagle more and more, and it now also explores. In the full view, a "drive at the nearest enemy" rule gave no gain on 210 fresh games (11.02 against 11.10 kills, `results/2026-11-05-why-top-models`). | The window rule picks the size where information matters most, and the power statement says before the test how likely P1 is to pass. If P1 still fails, its meaning is fixed in section 8, and A3c and A7b are dropped. |
| **The reference team is a straw man** (a still turret whenever it sees no enemy). | Fixed in the design: all three teams share the exploring step (section 5, step 7). |
| **Scrambled messages are partly true** (enemies enter in a fixed order at fixed entry points on every map). | The 10-turn offset and the letter shift, three checks with bounds fixed now on practice games, and a fallback rule fixed now. All before any test game. |
| **Scrambled messages help** (they send tanks toward places where enemies often are). | P2b is relative, so this does not fail it unless they recover half the gain. If P2a holds and PX - PN is above 0, it is a finding written now (section 8), not a design failure. |
| **A hint states something false** about a hidden thing (for example, "no enemy's line of fire"). | The rules and the turn text say the hints use only what the tank sees (section 11), and tests 7 and 13 pin it. Any sentence found false is reworded before any LLM sees it. |
| **A model plays the unapproved wording by mistake.** | `run_episode` refuses any player not marked `scripted`, and the two versions are not in `config.PROMPT_VERSIONS` (test 24). |
| **A partial-view game gets the full-board text by mistake.** | `render_turn` raises an error on a global partial-view observation (test 25). |
| **The chosen R is so small that the game looks artificial.** | The eligibility rules keep both teams able to win and lose. The author sees R with pictures before the test. The results at all four sizes go to the appendix. |
| **Showing the teammate's tank** is questioned. | It is stated as a design choice with its reasons (section 2), and the author confirms it with R and the wording. |
| **The full-view script arms are identical,** so P3 and P4 look like results. | Said plainly: for the main reader they are pipeline checks, never counted as results. The secondary pair gives the interaction a real check. The full-view LLM arms (A3c) are where the full-view effect is tested. |
| **The kill recorder or the views change the game.** | Test 4 (whole-state identity) and test 11 must pass before any game. |
| **The author changes the wording later,** which the scripts parse. | The scripted arms and their donors are rerun (free) on the approved text before any LLM game, so scripts and LLMs read the same text. The rerun must reproduce the counted games action for action. It is a check of the parsers, never a second count. |
| **Duke access ends, or the queue is full.** | The author is told at once. The AWS fallback needs the author's yes and its cost. |
| **Seeds 14-16 get used by another study first.** | Section 6's check before the run; A3b takes 17-19. |
| **A bug found after counted games.** | A bug is a departure from the rules written in section 5, shown by a test written against that text. Stop, fix, and replay every affected game with the fixed code. Report the fix. Never pick between runs. Any other change is a change of design: a new plan, committed first, on new seeds. |
| **The gate passes only at 210 games a view.** | The author decides. Nothing runs until then. |

---

## 11. DRAFT of the prompt wording (for the author's later OK; scripts read the turn text, but no model sees any of this until then)

Every change is relative to v1.2's team rules (silent arm, prompt 1.2-pv) or to 1.2-talk (talking arm, prompt
1.2-pv-talk, whose four talk edits stay word for word). The full view uses the same text with R = 26, so the two views
differ only in what each tank sees. The engine-computed hints stay in full. They are computed from what the tank
itself sees (TO CONFIRM item 6 of the paper plan).

**Rules text.**

- **E1, the forest line.**
  - Old: `- forest: tanks and bullets pass through. It would hide tanks, but you are always told where every tank is.`
  - New: `- forest: tanks and bullets pass through. It hides nothing: what you see depends only on your view (YOUR VIEW, below).`
- **E2, the letters.**
  - Old: `Enemies are lettered A, B, C... in the order they appear; a letter always means the same tank.`
  - New: `Enemies are lettered A, B, C... in the order they enter the field, whether you see them or not, so a letter means the same tank for you and your teammate.`
- **E3, a new section before YOUR ACTION.** Partial view:

  ```
  YOUR VIEW
  - You see enemy tanks, bullets and power-ups only inside your view: everything within {R} cells of your tank on each side, a square {2R+2} cells wide with your tank in the middle, cut off at the map's edges. An enemy or a power-up is in your view if any part of it is inside; a bullet, if its middle is.
  - While you are destroyed, your view is around your start position.
  - You always see the whole map (brick, steel, water, ice, forest), the eagle and its wall, your own bullets, and your teammate's tank. You see your teammate's bullets only inside your view.
  - Your teammate has its own view, around its tank. It may see enemies you don't, and you may see enemies it doesn't.
  - Enemies outside your view are still there: they move, fire, and can hit you or the eagle. Each turn says how many enemies are on the field and how many of them you see.
  ```

  Full view, the same section:

  ```
  YOUR VIEW
  - Your view is the whole map: you see every enemy tank, every bullet and every power-up, and so does your teammate.
  ```

- **E4, at the start of WHAT YOU ARE TOLD EACH TURN** (partial view only; the TEAM TALK clause only in 1.2-pv-talk):

  ```
  Everything below covers only what is in your view, with these exceptions. The map, the eagle and its wall, your own bullets and your teammate's tank are always shown. THE STAGE SO FAR counts every enemy, seen or not, and says when all enemies are frozen. YOUR LAST TURNS tell you what happened to you, even beyond your view. [1.2-pv-talk only:] TEAM TALK can tell you about things outside your view. RIGHT NOW, LINES OF FIRE, DRIVING, WHERE TO SHOOT FROM, DANGER and the power-up routes are computed from what you can see: they never take an enemy or bullet outside your view into account. So LINES OF FIRE can name a wall as your first hit when an enemy you can't see stands in front of it.
  ```

- **E5.** In `- Your tank, the eagle and its wall side by side (...), every enemy, bullet and power-up, with positions`
  the words `every enemy, bullet and power-up` become
  `every enemy and power-up in your view, your own bullets and the other bullets in your view`.
- **E6.** In the THE STAGE SO FAR line, `on the field and still to come` becomes
  `on the field (and how many of those you see) and still to come`.
- **E7, a new line after it:** `- YOUR VIEW: the rows and columns your view covers this turn.`
- **E8, TEAM PLAY.** `whether it is driving, and its bullets.` becomes
  `whether it is driving, and its bullets that are in your view.` (The sentence starts differently in 1.2-talk, but
  this part is the same in both.)
- **E9, what you are told about your teammate.** `DANGER also lists enemies facing your teammate.` becomes
  `DANGER also lists enemies in your view that face your teammate.`
- **E10, HOW TO PLAY WELL, rule 1.** `(RIGHT NOW and DANGER list these)` becomes
  `(RIGHT NOW and DANGER list those in your view)`.
- E8-E10 were found by the code review: these sentences sit above the YOUR VIEW section and were not yet limited to
  the view. Each old text of E1, E2 and E5-E10, and the anchors of E3 and E4, occurs exactly once in v1.2's team
  rules and in 1.2-talk, for both players (counted locally, free, at about 9 pm on 7 Dec; test 14 keeps checking it).
- **Not added, Claude's recommendation.** No sentence urging the tanks to share sightings, such as "messages are the
  only way to learn about enemies outside your view". The silent arm could not have it, so it would add a nudge beyond
  the channel itself. 1.2-talk already says "say what you see and what you plan".

**Turn text** (each change applies only when the observation has a view; both views use it).

- **T1, a new line after the YOU line.**
  - Partial (P1 at row 24, col 8, R = 6): `YOUR VIEW: rows 18.0-26.0, cols 2.0-16.0 (everything within 6 cells of your tank). You see 1 of the 3 enemies on the field.`
  - Full: `YOUR VIEW: the whole map. You see all 3 enemies on the field.`
- **T2, THE STAGE SO FAR.** `3 on the field` becomes `3 on the field (you see 1)`. The counts stay global.
- **T3, RIGHT NOW when nothing is urgent.** `RIGHT NOW: nothing urgent. No bullet is about to hit you or the eagle, ...`
  becomes `RIGHT NOW: nothing urgent in your view. No bullet in your view is about to hit you or the eagle, the eagle's
  wall is closed, no enemy in your view faces the eagle or its wall with nothing else in between, and none close by in
  your view has a clear shot at you. Before you drive, check DRIVING.`
  - Why "close by in your view". The check covers enemies within 12 cells (`ENEMY_FIRE_RANGE_PX` = 96 px). Every
    candidate window (4 to 10 cells) is smaller, so v1.2's "none close by" would be false for a hidden enemy 11 cells
    away. In the partial view, every enemy in view with a clear shot is within R cells, so this equals "none in your
    view". In the full view, enemies more than 12 cells away are not checked, so "close by" must stay.
- **T4, the enemies heading.** `ENEMIES ON THE FIELD:` becomes `ENEMIES IN YOUR VIEW:`, and its `none` becomes
  `none in your view`.
- **T5, the bullets heading.** `BULLETS:` becomes `BULLETS (yours, and the others in your view):`.
- **T6, the power-ups heading.** `POWER-UPS:` becomes `POWER-UPS IN YOUR VIEW:`.
- **T7, LINES OF FIRE's heading.** `(what your bullet hits first if you face each way)` becomes
  `(what your bullet hits first, of what you can see, if you face each way)`.
- **T8, DRIVING, per direction.** `no enemy's line of fire` becomes `no line of fire you can see`.
- **T9, WHERE TO SHOOT FROM.** `No enemy can be shot from a spot one straight drive away.` becomes
  `No enemy in your view can be shot from a spot one straight drive away.`
- **T10, DANGER.** `none right now` becomes `none in your view right now`.
- **T11, the MAP heading** adds `; enemies, power-ups and other tanks' bullets are drawn only inside your view`. (Your
  own bullets are drawn everywhere.)
- **T12, the "appearing" count** in THE STAGE SO FAR counts enemies only. v1.2 counts every tank that is appearing
  (`len(obs["spawning"])`), so it can say "3 on the field and 1 appearing" when the one appearing is a player tank
  coming back. v1.2 is locked, so it stays as it is. In the new version, the full-view text therefore differs from
  v1.2 here too.
- **Letters** follow creation order (E2).
- TEAM TALK, the plan line and the closing line are unchanged.

**For the author's decision with this wording:** the window size R (shown with pictures before the test games, section 2,
step 7); showing the teammate's tank at all times; global counts with "you see M"; hints computed from the tank's own
view; letters by creation order; "appearing" counting enemies only. A picture of each tank's window from the viewer goes
with the wording, so the author can see what each tank sees.

**To tell the author (no decision needed):** v1.2 has the small error of T12 ("appearing" can count a player tank). v1.2
is locked, so it is left as it is, and every past result stands.

---

## 12. What this design does NOT do

- No LLM game, no model call and no paid run. A3c, A4's Haiku re-ask and A7b each need the gate, the author's OK on the
  wording and their own yes. Until the wording is approved, the code refuses any player that is not a script.
- No change to prompt v1.2, 1.2-talk or any earlier version. The switch is off by default. Every past log still verifies.
- No new kind of hint, and no hint removed. The hints are only recomputed from what the tank sees.
- No real-time partial view, and no partial view for one player, versus, the free-for-all or one against two.
- No search players. They copy the whole engine state, hidden enemies included, so they would see through the window.
- No tuning of the reader or the exploring step after practice. The only exception is a bug fix, as defined in
  section 10: each one recorded and followed by a replay of every affected game.
- No claim about LLM coordination from scripted results. The scripts show only that the checks detect a gain from
  information the scripts are built to use.
- P3 and P4 are never counted as results for the scripts.
- No regrouping of the 42 planned tests. The scripted control is its own family; the family-of-45 p-values are given
  for comparison only.
- Not A3b (the repeat of the 14.3-point gap and the tie) and not A4 (the re-ask). Each has its own plan. A3a's test
  logs keep their prompts, so A4 can choose its moments from them.
- No Azure, and no Duke AI Gateway.

---

## Changes after review (7 Dec 2026, about 9:00 pm ET)

Two read-only reviews checked this design: one of the code and the project rules (26 problems), one of the statistics
and the logic (11 problems, answers to seven questions, one factual error). Every valid problem is fixed above. Where
the two reviews overlapped (the scrambled messages), one fix covers both.

**Design changes (statistics review, must fix before practice).**
1. **P2b is now relative:** scrambled messages recover less than half of the sharing gain, per pair
   (PX - PN) - 0.5 x (PS - PN) < 0. The old bound (upper end of PX - PN below +10) would fail about half the time with
   no effect at all. The +10 bound is still reported. P2b is no longer a condition of the gate. (Section 8.)
2. **All three teams share a new exploring step:** when enemies are on the field but none is in view, the tank drives
   toward the nearest entry point outside its window. Without it, the share-nothing team was a still turret whenever it
   saw no enemy, so P1 would mix information with movement. The step never acts in the full view. (Section 5.)
3. **P3 and P4 are pipeline checks, not results,** for the main reader, and are never counted as a second
   confirmation. The scripted control validates only P1 and P2. A secondary pair of arms (PT, FT; a reader that trusts
   every sighting; free, 210 games) gives A3c's interaction test a positive control. It is Claude's addition and can
   be dropped before the commit without touching P1 or P2. (Sections 5, 6, 8.)

**Statistics: method and forking paths.**
4. P-values now come from the exact sign-flip test by map, as in the paper's 42 tests, not from the bootstrap. The
   bootstrap gives the intervals for size. (Section 8.)
5. One rule decides whether a prediction holds: Holm-adjusted exact p < 0.05 within the family of three, with the
   estimate on the predicted side. P-values within all 45 tests are given for comparison only. (Section 8.)
6. The gate's thresholds are computed from practice data and committed before any test game; after the test there is a
   single comparison. The multiplier is 3.34 (A3c's Holm family of four), not 2.8, so `MDE_105` is about 21 points, not
   17. The sqrt(2) shortcut for 210 games is checked on the Haiku talk pairs. A failed gate means "unlikely to be
   informative". The gate's limits are stated. (Section 8.)
7. The scrambled team also plays the 105 practice games, with three checks and bounds fixed now; see item 12.
8. A power statement goes into the window-size amendment, before any test game. (Section 2, step 6; section 8.)
9. Forking paths closed: the tie rule is now "the largest R within 2 points of the best"; a bug is defined as a
   departure from the written section 5 rules, shown by a test; a batch "surprise" is a validity failure only, never an
   outcome; a rerun on the approved wording must reproduce the counted games action for action and is never a second
   count; the author approves R, with pictures, before the test games. (Sections 2, 6, 10, 12.)
10. A new identity check: the full-view share team equals the heeding scripts with the switch off, action for action,
    on the practice and the test seeds (test 28).
11. New checks that the scripts used the messages (M1-M3, outside the family). The three meanings of a P1 failure, the
    reading of PS - PX as true against false content, PX - PN as a two-sided secondary result, the finding written in
    advance if scrambled also gains, and the two results the A3c claim will need are all written now. "Known size" is
    replaced by "a gain from information the scripts are built to use, measured on fresh games". (Sections 1, 8.)

**Code review, must fix before building.**
12. **Scrambled messages were partly true by construction** (fixed entry order and entry points on every map). The
    rule is now a 10-turn offset plus a one-place letter shift, with three practice checks and bounds fixed now: at
    most 10% of acted-on sightings near any real enemy, at most 10% of sightings near the enemy with that letter, and
    an acting rate between half and twice the share team's. A fallback rule (20 turns, two places) is fixed too.
    Failing both stops the work before any test game. (Section 5.)
13. `run_episode` refuses any player not marked `scripted` until the author approves the wording, and the two versions
    stay out of `config.PROMPT_VERSIONS` (test 24).
14. The global observation of a partial-view game carries `viewWindow`; `render_turn` raises an error if it gets one
    without a `view` (test 25).
15. The quiet RIGHT NOW line (T3) said "none close by has a clear shot at you", which would be false for a hidden enemy
    11 cells away. It now says "none close by in your view". This keeps it true in the full view as well, where the
    reviewer's "none in your view" would be false for enemies more than 12 cells away.
16. E4 named too few exceptions. It now names THE STAGE SO FAR (global counts and the timer), YOUR LAST TURNS and
    TEAM TALK. The timer was added to the "always visible" list.
17. E5 and T11 were false about the tank's own bullets, which are shown everywhere. Both are reworded.

**Code review, medium.**
18. The edge tests now agree with the window rule: in view at R cells minus 1 px, out at exactly R cells and at
    R + 0.25 cells (tests 5 and 15).
19. Kills whose shooter's tank was already gone are recorded with `by: null`, because the engine credits nobody.
    Grenade kills per slot are the rise in `killInfo` minus that slot's credited bullet kills in the frame (section 3,
    test 11, section 7).
20. Window sizes in the text come only from the constants `VIEW_CELLS_CANDIDATES` and `FULL_VIEW_CELLS`, each pinned by
    an engine test; `run_episode` accepts no other value.
21. `verify_log` now recomputes `killed` and `seen` for partial-view logs, with a tamper test (test 26).
22. The talking fixture is found by a free search over the first 60 turns, since 8 turns of map 1 could not show a
    message and a kill.
23. The heeding script is used through a subclass with `schema`, `scripted = True` and a JSON answer with the message.
    The sighting step acts on the "Power-up." and "Turret." answers, never while the tank is destroyed. An end-to-end
    test checks that a message reaches TEAM TALK (test 27).
24. The reader's map parsing: sightings of enemies in its own list are skipped; `*` and `o` count as blocked; `E` blocks
    only at the eagle's cells. Test 21 now covers ENEMIES IN YOUR VIEW and the YOUR VIEW line; test 30 is new.
25. Each view drops, or recomputes, every field built from all tanks (`spawn.sight`, `aimedBy`, the teammate's hint
    fields, enemies' `intent`) and sets `views` to undefined; test 6 checks it.
26. Player tanks that are appearing or reappearing are always kept in the view.
27. The new version counts "appearing" for enemies only (T12). v1.2's small error (it can count a player tank) is left
    as it is, since v1.2 is locked, and is listed for the author in section 11.
28. The kill recorder and the list of created enemies are installed only when the switch is on; test 4 checks the
    switch-off state.
29. Three rules sentences above YOUR VIEW are now limited to the view (E8-E10).
30. The hint table's DANGER row now says that the enemy aim reads the bullets of the tank it aims at, which for the
    teammate are filtered by the window.

**Code review, minor.**
31. The T1 example now reads cols 2.0-16.0, not 2.0-18.0.
32. Window membership uses the uncut box, so the full view hides nothing at the map edge (test 8).
33. Test 23's timing is fixed (written at t, delivered at t + 1), and each donor log's SHA-256 goes in the config.
    Donors are rerun with the scripts if the wording changes.
34. Letters follow creation order (the start of the spawn animation, the same moment THE STAGE SO FAR uses); test 10
    asserts that no player tank id is in the list.
35. Each turn record logs `on_field`, so window rule (a) needs no prompts.
36. The window uses the observation's rounded positions, as the text does.
37. Partial-view logs carry `"talk": true`, so analyses filter on the exact prompt version and `view_window`, and the
    logs stay in their own results folder.

**Factual error fixed.** Section 1 gave the 18 Nov variant's numbers (+12.4; -1.9 to +26.7; p 0.13) as the 15-16 Nov
planner control. Section 1 now gives all three: the 15 Nov planner (+12.4; +3.8 to +21.0; withdrawn 17 Nov), the 16 Nov
tie (+0.0; -10.5 to +10.5) and the 18 Nov variant. Section 6 also said the seed fixes the enemy order; the map fixes
it, and the seed fixes the enemies' random choices.

**Also changed as a result:** the compute estimate (about 2,100-2,220 games, at most about 17 CPU hours; the AWS
fallback about $3-5), Claude's guesses (P1 +10 to +30 points, since the reference team now explores), and the risk
table.

**Not changed here, and owed elsewhere.** `docs/paper_plan.md` (section 6, the A3a paragraph) still describes P2 as
"scrambled shows no gain", lists P3 as a prediction and gives the gate as 17-26 points. It needs the same changes. This
revision edited only this file.

**Not checked by either review:** the seed inventory (variations 14-19 unused), the spread of the partial view (it may
be larger than the earlier controls'), and the spread and clustering of the Haiku talk data. The practice games and the
amendment check the last two.

---

## Amendment 1 (Mon 7 Dec 2026: answers of 9:40 pm, written about 10:15 pm, before any game)

Written about 10:15 pm ET. It records the author's answers of about 9:40 pm ET to the design questions Claude put after
the review, and the questions still open. Updated about 10:25 pm ET with the author's answers of about 10:15 pm ET. By
then no practice or test game had been played, and no model was called. **No pre-registered text above is changed.**
The window-size amendment of section 2, step 7, comes later and takes the next number.

The author's words (about 9:40 pm ET): "we don't have to worry about the shortlist, just do everything that has highest
ROI right now. what is this "Play our free scripted teams on BattleAgentBench's own Battle City"? isn't they are the
same game, why do we need run on there again? 2.a, yes, and they should be able to see what each other can see as well
i think. 2.b what is the hint here? yes to the rest"

The author's words (about 10:15 pm ET), answering Claude's three questions: "1c yes only if you think it is important,
but why is this important? 2a follow your suggestion, and no shared version yet, we can keep it open and decide this
later 2b yes". Here 2a is the shared-vision question and 2b the hints question; 1c is outside this design (paper plan
section 9 item 14).

**Confirmed by the author.**
1. **The teammate's tank is always visible** (9:40 pm, 2a: "2.a, yes"). Section 2 marked this as Claude's choice, for
   the author to confirm; it is now the author's decision. The design does not change.
2. **The trusting-reader arms PT and FT stay** (9:40 pm, 2c, under "yes to the rest"). Section 5 allowed dropping them
   before the commit. They are now part of the design: 8 arms and 840 test games, as in section 6.
3. **Hints from each tank's own view** (10:15 pm, 2b: "2b yes"; sections 3 and 11; paper plan section 9 item 15). At
   9:40 pm the author asked "2.b what is the hint here?", and Claude explained: the hints are the engine-computed lines of
   every turn (RIGHT NOW, DANGER, LINES OF FIRE, DRIVING, WHERE TO SHOOT FROM, power-up routes), and this design
   computes them only from what the tank itself sees. The author said yes. This is the rule already registered, so the
   design does not change and no practice game needs a rerun. The prompt wording still needs the author's OK before any
   LLM plays (section 11).

**Still open.** Until the author answers, the design as registered applies, and no LLM plays.
4. **Shared vision: open, not built** (9:40 pm: "they should be able to see what each other can see as well i think";
   10:15 pm, 2a: "follow your suggestion, and no shared version yet, we can keep it open and decide this later"; paper
   plan section 9 item 16). If each tank also saw everything in its teammate's window, the two tanks would hold no
   private information. A message would then carry nothing the reader lacks, the share and share-nothing teams would
   see the same enemies, and P1 would have no gap to detect, so the positive control of section 1 would be lost.
   Claude's suggestion, now followed: the design as registered stays the main test (each tank sees its own window,
   plus its teammate's tank). A shared-vision arm in the partial view, played by scripts (free), is only a possible
   later comparison: both tanks see both windows, the hints use both, and the channel carries nothing. It would be
   described as a reference: what the scripts gain when each tank sees both windows at once. It is not built now. If
   the author later wants it, it needs its own switch, tests and predictions, written in a further amendment committed
   before any test game. (In the full view, shared vision is the same game as share nothing, so no full-view arm
   would be needed.) Using shared vision instead of the partial view would no longer test P; Claude advises against
   it.

**Related plan changes of 9:40 pm** (paper plan section 6; no change to this design). The Sol team games (A7b) are
dropped. Sections 1, 8, 10 and 12 still name A7b (section 8 under the gate for any LLM game); A7b no longer exists.
The Sol partial-view re-ask is now its own item (A7c). Which gate A7c needs is not yet set. Section 12 puts A4's Haiku
re-ask behind this gate, while the paper plan's A4 needs only the scripted re-ask to pass. Until the author decides, A7c
meets the same conditions as A4's Haiku re-ask under section 12 (paper plan section 9 item 17).

## Amendment 2 (Tue 8 Dec 2026: the practice results, R frozen at 8, and the author's yes of about 1:25 am; written about 1:50 am, before any test game)

Written about 1:50 am ET. It records the practice step of section 2 (steps 2-6), freezes R (step 7), and records the
author's decision. By then no test game (variations 14-16) and no A3b game (17-19) had been played, and no model had been
called. **No pre-registered text above is changed.** The practice report is
`results/2026-12-08-partial-view-practice/README.md`.

**Where and how the games were played.** Section 9 planned the Duke cluster. Its queue was full, so by the author's yes of
about 12:20 am ET on 8 Dec the practice games ran on the laptop, and the test games will run there too: one process at
`nice -n 10`, the load and the memory checked before each batch, each batch under 2 minutes. The practice games ran from
about 12:42 to 1:01 am ET, in 34 batches of at most 35 games (each under 16 s): the share and share-nothing teams at
R = 4, 6, 8 and 10 (840 games), the full-view share team (105), the heeding scripts with the switch off (105) and, at
the chosen R, the scrambled team (105). They used maps 1-35 x practice variations 1-3 and the settings of section 6. The
SHA-256 of the 33 files that played or scored the games (the engine bundle, the Python package and the registered
tools) was the same before the first game and after the last. All 1,155 games ended as won, eagle or dead. A second
agent, started during an account switch, played the three scrambled batches a second time. Its games were identical,
game by game, and one copy is kept.

**Games on the practice variations outside this step.** Section 2, step 2, says that no partial-view game had used
variations 1-3. Before the practice step, the dry run of 7 Dec (about 11:14 pm ET, in scratch) did play 12 partial-view
games on them (map 1 at variations 1 and 2, map 17 at variation 3; R = 6 and the full view), and its play tool printed
their wins. At 1:07 am on 8 Dec, after every practice game, 15 share-nothing games at R = 6 (maps 1-5 x variations
1-3) were played again in scratch, outside the batch log; their results equal the practice games' results. None of these
games feeds any rule, and none used variations 14-19.

**1. The window size: R = 8** (section 2, steps 3-5).

| R | Rule (a): a tank sees all enemies on the field | Rule (b): share / share-nothing wins of 105 | Share minus share nothing (points) | Eligible |
|---|---|---|---|---|
| 4 | 0.9% of 13,410 turns | 12 / 13 | -1.0 | yes |
| 6 | 3.5% of 13,856 | 31 / 34 | -2.9 | yes |
| 8 | 10.6% of 13,699 | 47 / 44 | +2.9 | yes |
| 10 | 20.005% of 14,741 (the bound is 20%) | 46 / 57 | -10.5 | no |

The best eligible difference is +2.9 points, at R = 8. No other eligible size lies within 2 points of it, so R = 8.
R = 10 misses rule (a) by one turn: 2,949 turns, when at most 2,948 are allowed. Had it been eligible, the choice would
be the same. **R is frozen at 8** (a window 18 cells wide): `VIEW_CELLS = 8` in `prompt.py`, committed with this
amendment.

**2. Test 28 on the practice seeds: holds.** The full-view share games equal the heeding scripts with the switch off,
action for action, on all 105 practice pairs.

**3. The scrambled messages: the first rule stands** (10 turns later, letters moved one place on; section 5). On the
105 practice games at R = 8:
- (i) 3.2% of the acted-on sightings had a real enemy within 1.0 cell (111 of 3,502; bound 10%).
- (ii) 0.2% of the sightings were within 1.0 cell of the enemy with that letter (44 of 19,500; bound 10%).
- (iii) The scrambled team acted on a sighting in 14.2% of its answers, and the share team in 13.3%: a ratio of 1.07
  (bounds 0.5 to 2). The tool counts answers, one per tank per turn. Counted by team turns (a turn counts if either
  tank acts on a sighting), the rates are 24.6% and 25.5%, a ratio of 0.96. Both counts pass.
- All three checks hold, so the fallback rule was not played.
- The donor game had ended by turn t + 10, so the message was "", on 2,214 of the 12,312 scrambled turns (18%), in 69
  of the 105 games.
- Beside the checks: the share team's own rates for (i) and (ii) were 100%, and PX - PN on practice was -1.9 points
  (-13.3 to +8.6).
- For the test, the scrambled team uses this rule with the practice donors of section 5.
- **The unit of M2 and check (iii) on the test:** answers (one per tank per turn), as the registered tool
  `pv_report.py` counts them. The count by team turns is reported beside it, as on practice.

**4. The gate's thresholds** (section 8), fixed now for the one comparison after the test.
- SE_S = 4.79 points (PS - PN, 105 practice pairs at R = 8). SE_H = 4.40 points (Haiku talk minus silent, S5's 105
  pairs; -5.7 points, -14.3 to +2.9, as published). k = 3.34.
- **MDE_105 = 3.34 x sqrt(4.79^2 + 4.40^2) = 21.7 points.**
- The square-root-of-2 check: on the Haiku pairs, the spread with one, two and three variations a map is 9.59, 6.06 and
  4.40 points, so doubling the games cuts it by 1.58, more than sqrt(2). **MDE_210 = 21.7 / sqrt(2) = 15.4 points.**

**5. The power statement** (section 2, step 6).
- At R = 8 the practice values are P1 +2.9, P2a +4.8 and P2b -3.3 points, with standard errors 4.79, 6.37 and 5.45.
- The best of four sizes was picked, so the expected test gain is the practice gain minus one standard error:
  **P1 -1.9 points.**
- With 105 pairs at this spread, a true gain of 13.4 points is detected with 80% power (15.5 at Holm's strictest step).
- Simulated for the test, no game played (normal approximation with the practice covariance, 20,000 draws, Holm over
  the family, M1-M3 assumed to hold): P1 holds with a chance of 0.3%; P1 and P2a, 0.1%; the gate passes at 105 games
  a view, 0%; only at 210, 0.01%.
- **So the chance that P1, P2a and the gate pass is very low.** This was told to the author before any test game
  (item 7 below).

**6. Exploratory, outside this design.** A "full-use" reader, which also aims at and sidesteps the enemies its teammate
reports, was tried on practice games only (945 games, 1:13 to 1:32 am ET, after every result above). It gained nothing
(share minus share nothing at R = 8: 0.0 points; chance that P1 holds, 0.035%), so it is not tested. Its record is
`results/2026-12-08-partial-view-practice/exploratory/`; nothing above uses it.

**7. The author's decision** (section 2, step 7).
- At about 1:10 am ET on Tue 8 Dec 2026, Claude sent the author two pictures of each tank's window
  (`results/2026-12-08-partial-view-practice/pictures/windows_by_size.png`, one moment at R = 4, 6, 8 and 10, and
  `window_chosen.png`, the same moment at R = 8) and the power statement: P1 about +3 points on practice, a chance of
  about 0.3% that P1 holds, and about 0% that the gate passes. Claude asked two things: (1) run the registered test at
  R = 8 as written, on variations 14-16; (2) take the full-use reader forward as a separate design.
- At about 1:25 am ET the author replied: "yes to both".
- (1) stands: the test is played as registered, at R = 8, on the laptop. (2) is not taken further: the practice games of
  item 6 showed that the full-use reader gains nothing, so it is not tested. Claude tells the author before any test game.
- The order differs from step 7, which puts this commit before the author's yes. Here the author saw R and the pictures
  first. R and every result of step 6 (items 1-5) were in the registered tools' saved outputs before the author was shown
  anything (the last at about 1:08 am ET), and none has changed since. The team-turn rates and the empty donor messages
  of item 3 were counted later from the same games, and item 6 came later; none of them feeds a rule. This amendment is
  committed before any test game.
- The pictures come from a separate drawing tool (the engine's replayed state drawn with matplotlib), not from the
  replay viewer that step 7 names. The larger picture's caption says that the terrain, the eagle and the teammate's
  tank are always visible; the teammate's tank was already the author's decision (Amendment 1). The white dot near the
  top is P2's bullet, which the pictures do not label.

**Unchanged.** The test (section 6: 8 arms x 105 games on variations 14-16, variation 14 first), the predictions, the
family and the meanings fixed in section 8, and the readings of a P1 failure. The results at all four sizes go to the
appendix (section 2, step 7).

## Amendment 3 (Sun 13 Dec 2026): variations for a later design

Variations 26-34 are now A10's (`docs/paper_plan.md`; 26-28 practice, 29-34 counted), so a design change after this test is tested on new variations from 35 and above, except 91, not "26 and above" (section 8 of this file, "Any change of design after the test").
