# Codebase tour: `battle-city/`

How the game we vendored is put together, and what it already gives an AI agent.

`battle-city/` is [feichao93/battle-city](https://github.com/feichao93/battle-city) 0.4.0
(MIT), commit `86c41c8`. All paths below are relative to the repository root.

## 1. Four layers

| Folder | What it does | Runs where |
| --- | --- | --- |
| `battle-city/src/engine` | The whole game: rules, physics, enemy AI, autopilot AI. No screen, no keyboard, no real clock. | Anywhere JavaScript runs (browser or Node) |
| `battle-city/src/render` | Draws the engine's state with PixiJS | Browser only |
| `battle-city/src/ui` | Menus, level editor, HUD, options (React) | Browser only |
| `battle-city/src/lan` | Two players over a local network | Browser, plus a small relay in `battle-city/bin/` |

The engine never reads the screen or the clock. It moves forward only when outside code calls
`session.step(STEP_MS, input)`, which advances the world by one **tick** of 1/60 s
([`Game.ts:5`](../battle-city/src/engine/Game.ts#L5)). In the browser,
[`Game.ts`](../battle-city/src/engine/Game.ts) calls it about 60 times a second from
`requestAnimationFrame`. The tests call it in a plain loop, as fast as the CPU allows.
This split is what makes the game usable by an agent.

## 2. The objects that matter

| Object | What it is | File |
| --- | --- | --- |
| `GameSession` | One whole game: lives, scores, the list of stages, and the phase (`enter` → `playing` → `statistics` → next stage, or `gameover` → `ended`) | [`GameSession.ts`](../battle-city/src/engine/GameSession.ts) |
| `BattleScene` | One stage: map, tanks, bullets, power-ups, enemy spawning, win/lose check | [`BattleScene.ts`](../battle-city/src/engine/BattleScene.ts) |
| `InputManager` | Which keys count as pressed. The browser feeds real key events; headless code calls `keyDown('KeyW')` directly ([`InputManager.ts:40`](../battle-city/src/input/InputManager.ts#L40)) | [`InputManager.ts`](../battle-city/src/input/InputManager.ts) |
| `TankController` | The "driver" interface. Each tick, `move()` returns turn / forward / stop and `fire()` returns true / false | [`controller.ts:38`](../battle-city/src/engine/ai/controller.ts#L38) |
| `snapshot()` | The full game state as plain JSON | [`GameSession.ts:138`](../battle-city/src/engine/GameSession.ts#L138), [`snapshot.ts`](../battle-city/src/engine/snapshot.ts) |
| `textView()` | The state drawn as a 26×26 text grid with a header | [`textView.ts:15`](../battle-city/src/engine/textView.ts#L15) |
| `seededRandom(seed)` | The only source of randomness the engine uses | [`random.ts:2`](../battle-city/src/engine/random.ts#L2) |

## 3. What happens in one tick

`BattleScene.step()` ([`BattleScene.ts:447`](../battle-city/src/engine/BattleScene.ts#L447)), in order:

1. **Player tanks.** Each one asks its driver for a move and a fire decision.
2. **Enemy tanks.** Each one asks its own `BotBrain`. All enemies skip their turn while a
   *timer* power-up is active.
3. **Bullets.** They move, and hits are resolved: score, deaths, power-up drops.
4. **Power-ups.** Pickups are applied, and the *shovel* (steel walls around the eagle) timer runs.
5. **Spawning.** Enemies arrive one at a time and players respawn after dying.
6. **Win/lose check.** The stage is lost if the eagle is destroyed or every player is out of lives.
   It is won when all of the stage's enemies are dead.

Every tank, whether yours, an enemy or the autopilot, goes through the same `drive()` function
([`BattleScene.ts:424`](../battle-city/src/engine/BattleScene.ts#L424)). Only the driver differs.

## 4. Who drives a tank

| Driver | Drives | File |
| --- | --- | --- |
| Keyboard | A human player | [`systems/input.ts:34`](../battle-city/src/engine/systems/input.ts#L34) |
| `BotBrain` | Every enemy tank | [`ai/bot-brain.ts`](../battle-city/src/engine/ai/bot-brain.ts) |
| `TeammateBrain` | A player tank while the autopilot is on | [`ai/teammate-brain.ts`](../battle-city/src/engine/ai/teammate-brain.ts) |

How the keyboard driver turns keys into moves:
- **Facing direction:** pressing the direction the tank already faces drives forward.
- **Other direction:** pressing a different direction turns the tank. A turn never drives forward;
  a 90° turn also snaps the tank onto the 8-pixel grid
  ([`movement.ts:50`](../battle-city/src/engine/systems/movement.ts#L50)).
- **No direction:** the tank stops.
- **Several directions held:** the most recently pressed one wins.
- **Fire:** holding fire keeps firing, limited by the tank's cooldown and bullet limit.

For a player tank, the choice of driver is hard-coded
([`BattleScene.ts:437`](../battle-city/src/engine/BattleScene.ts#L437)):

```ts
if (slot.state.pilot === 'human') return keyboardController(input, slot.state.control)
slot.brain ??= new TeammateBrain()
```

There is no option for an outside agent. How the two AIs work is in [builtin-ai.md](builtin-ai.md).

## 5. Players and teams

**Supported: 1 or 2 players, always on the same team, against computer-controlled enemies.**
There is no player-vs-player mode.

| Question | Answer | Where |
| --- | --- | --- |
| How many human/agent players? | 1 or 2. The UI, HUD, results screen, options and LAN mode are all built for exactly two (labels `Ⅰ`/`Ⅱ`, `?multi-players` in the URL). | [`ui/router.ts:4`](../battle-city/src/ui/router.ts#L4), [`BattleOverlay.tsx:101`](../battle-city/src/ui/BattleOverlay.tsx#L101) |
| Is the number arbitrary in the engine? | The engine takes a list of players and has no hard maximum, but only two spawn positions and two key layouts are defined. See "Three or more players" below. | [`constants.ts:65`](../battle-city/src/engine/constants.ts#L65), [`input/bindings.ts`](../battle-city/src/input/bindings.ts) |
| Can players hurt each other? | No. A player's bullet hitting the other player freezes them for 1 s (they can turn but not move). It never kills. | [`BattleScene.ts:395`](../battle-city/src/engine/BattleScene.ts#L395), [`:66`](../battle-city/src/engine/BattleScene.ts#L66) |
| How many enemies? | Each stage has a fixed list of 20 (for example stage 1 is 18 basic + 2 fast). At most 4 are on the field at once with 1 player, 6 with 2 or more. | [`constants.ts:80`](../battle-city/src/engine/constants.ts#L80), `src/stages/stage-*.json` |
| How fast do enemies arrive? | Every `190 − 4 × stage` frames, 20 frames sooner with 2+ players, and no faster after stage 35. Stage 1 solo: 186 frames ≈ 3.1 s. | [`constants.ts:83`](../battle-city/src/engine/constants.ts#L83) |
| Lives | 3 at the start, +1 every 10,000 points. With 2 players, a player with no lives left can press fire to borrow one from the other. | [`constants.ts`](../battle-city/src/engine/constants.ts), `BattleScene.borrowLives()` |

**Three or more players** is not supported. We haven't tested it, but reading the code, it would
run without crashing only if you supply the missing pieces yourself:

- **Spawn spot:** `PLAYER_SPAWN_POS` only defines `player1` and `player2`. A third player needs an
  explicit `spawnPos`, and nothing checks that it's free.
- **Colors:** tank colors are `yellow`, `green`, `silver` and `red`. Enemies use silver (and red
  while flashing), so a third player would look like an enemy.
- **Enemy pressure:** the enemy cap and spawn speed only check "more than one player". Three
  players face the same 6 enemies as two.
- **Autopilot teamwork:** the autopilot assumes two players.
  - Player 1 covers the left half and *every other* player covers the right
    ([`teammate-brain.ts:423`](../battle-city/src/engine/ai/teammate-brain.ts#L423)).
  - Power-up sharing only compares against the first teammate it finds.
- **UI:** the browser UI would only show two players.

For multi-agent work, the realistic setup is **two agents cooperating** (two autopilots,
two LLMs, or one of each).

## 6. What already exists for an AI agent

| Need | What exists |
| --- | --- |
| Run without a screen, faster than real time | A loop calling `session.step(STEP_MS, input)`, as in [`test/arena.test.ts`](../battle-city/test/arena.test.ts) |
| Repeatable games | `seededRandom(seed)`. The engine never calls `Math.random` itself. [`test/trace.test.ts`](../battle-city/test/trace.test.ts) checks that 60 s of every tank and bullet position stays identical, for stage 1 (1 player, seed 1) and stage 5 (2 players, seed 2). |
| State an agent can read | `snapshot()`: JSON with the terrain at 4-pixel detail (52×52 characters), every tank ([`TankSnapshot`, `snapshot.ts:60`](../battle-city/src/engine/snapshot.ts#L60): id, side, type, color, x, y, facing, HP, shield time, freeze time, slide, carries power-up, this tick's move), bullets, power-ups, lives, scores, phase. `textView()`: a 26×26 text picture (`#` brick, `@` steel, `~` water, `:` ice, `%` forest, `E` eagle, `1^` player 1 facing up, `b f p a` enemy types, `*` bullet, `?` power-up). |
| A way to send actions | `InputManager.keyDown/keyUp`. LAN mode already packs one tick's action into one byte (direction 0–4, fire held, fire pressed; [`lan/input.ts:17`](../battle-city/src/lan/input.ts#L17)) and feeds it in as virtual key presses (`HostInput.applyRemote`, [`lan/input.ts:54`](../battle-city/src/lan/input.ts#L54)). |
| Levels | 35 stage files in `battle-city/src/stages/`, each a 13×13 grid of block codes plus an enemy list, and a level editor in the browser |
| Baselines | `TeammateBrain`, the autopilot. "Do nothing" and random play are trivial to add. |
| Evaluation runner | `pnpm arena`: every stage × `ARENA_SEEDS` seeds (default 3), reporting win / eagle lost / all dead / timeout |

## 7. What's missing

- **No outside interface.** A Python program or an LLM loop can't drive a tank: there's no
  command-line, HTTP or socket interface, and `playerController()` only knows the keyboard and the
  autopilot.
- **No reward definition.** The game tracks score, kills, lives and the eagle. We decide what
  "doing well" means.
- **No replays in the browser.** The browser seeds nothing
  ([`GameCanvas.tsx:182`](../battle-city/src/ui/GameCanvas.tsx#L182) passes `Math.random`). To
  watch an agent's game we'd pass the seed and replay a log of its actions.
- **The autopilot can take over an agent's tank.** It does this if no key is pressed or held for
  2 s after spawning, or 5 s after the first key press. Benchmark runs need `autopilot: false`.
- **The browser defaults the autopilot to on** ([`ui/store.ts:70`](../battle-city/src/ui/store.ts#L70)).
- **IDs come from module-wide counters.** Call `resetTankIds()` and `resetBulletIds()` before each
  game so snapshots line up, as the tests do.
- **The game ends after stage 35.** The NES original keeps going with stages 36–70.
- **`pnpm arena` is not a good base for a benchmark runner.**
  - The whole arena is one long blocking test. Vitest's worker misses a progress check and the
    command exits with code 1, even though the test passes and prints its results.
  - The test has a 10-minute cap. On a 4-vCPU cloud machine, 3 seeds took 263 s, so
    `ARENA_SEEDS=12` (about 4× longer) would hit that cap.
  - It runs on a single core.

  Our own runner should call the engine directly and spread games across cores.

## Running it

`battle-city/.npmrc` points to `registry.npmmirror.com`, a China-based npm mirror. Install from
the official registry instead:

```bash
cd battle-city
pnpm install --frozen-lockfile --registry https://registry.npmjs.org
pnpm test    # 141 tests, about 10 s
pnpm arena   # 210 headless games, about 4.5 min on 4 vCPUs
```

On 2026-10-31:
- **Install:** 174 packages in about 14 s. pnpm switched itself to the pinned version 11.6.0, and
  the only install script that ran was esbuild's.
- **`pnpm test`:** all 141 tests passed.
- **`pnpm arena`:** results are in [builtin-ai.md §4.5](builtin-ai.md#45-how-strong-it-is).

## 8. Timing scale

All of these numbers come straight from constants in the code:

- **One tick:** 1000/60 ≈ 16.7 ms.
- **Player speed:** 0.045 px/ms for every player tank type
  ([`values.ts:9`](../battle-city/src/engine/values.ts#L9)). That's 0.75 px per tick, or about
  21 ticks (0.36 s) to cross one 16-px block.
- **Field size:** 13×13 blocks of 16 px, so 208×208 px.
- **Stage 1 length:** enemies arrive every ~3.1 s, so the 20th can't appear before ~59 s. A stage
  lasts at least about 1 minute, which is over 3,600 ticks.

An agent that decides every 12 ticks (200 ms) therefore makes 300+ decisions per stage. That
matters for the cost of LLM agents.

## 9. How close to the NES original

The author keeps a list of differences from the 1985 NES ROM in
[`battle-city/resources/nes-values/README.md`](../battle-city/resources/nes-values/README.md).

**Matches the NES:** the 35 maps, each stage's enemy list, spawn rules, the six power-ups, and
most tank stats.

**Differs most, as listed by the author:**
- **Enemy movement:** enemies use pathfinding and deliberately attack the eagle. The NES makes
  mostly random choices at grid points.
- **Enemy firing:** enemies fire based on what's in front of them. The NES fires at random.
- **Bullet speeds:** some are a little different.
- **Holding fire:** auto-repeats here. The NES fires once per press.
- **Extra lives:** one every 10,000 points here. The NES gives a single extra life at 20,000.

These differences are fine for a benchmark, but results shouldn't be described as scores in the
original NES game.
