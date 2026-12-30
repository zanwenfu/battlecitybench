# Agent interface

How an AI agent plays Battle City in this repo: a headless environment with a reset/step API that
works from Python or any other language. Everything runs locally, and the game never touches the
network. If an agent calls a hosted LLM, that call is the agent's own business.

```
your agent (Python, or anything)          env/dist/server.mjs (Node)                 battle-city/src/engine
  env.reset(...) / env.step(...)  ──JSON lines over stdin/stdout──▶  BattleCityEnv (env/src/env.ts)  ──direct calls──▶  GameSession.step()
```

## Why not MCP

MCP is for letting an LLM app (Claude Desktop, Claude Code and similar) discover tools and decide
for itself when to call them. A benchmark needs the opposite:

- **The harness owns the loop.** Every model must get the same prompts, step budget, seeds and
  logging. With MCP, the LLM client decides when to call tools.
- **Non-LLM agents must work too.** Scripted bots and RL policies don't speak MCP.
- **Speed matters.** Every extra layer adds latency to each step.

So the core is plain function calls into the game (`env/src/env.ts`), plus a thin pipe so agents
don't have to be JavaScript. If we later want Claude Desktop to play interactively, an MCP server
can wrap the same `BattleCityEnv` in a few dozen lines.

## Layout

| Path | What it is |
| --- | --- |
| `env/src/env.ts` | `BattleCityEnv`: the environment. It calls the vendored engine directly and never modifies it. |
| `env/src/stages.ts` | Loads the 35 built-in stages. Upstream's loader needs Vite, so we load them ourselves. |
| `env/src/server.ts` | JSON-lines server over stdin/stdout, bundled to `env/dist/server.mjs` |
| `env/test/` | Vitest tests for the environment |
| `python/battle_city_bench/` | Python client. Standard library only; it starts the server as a child process. |
| `python/examples/` | `random_agent.py`, and `autopilot_baseline.py` (the built-in AI run through this interface) |
| `python/tests/` | End-to-end tests of the Python client against the built server |
| `env/viewer/` | Browser replay viewer for LLM runs (`npm run viewer`); see [llm-harness.md](llm-harness.md#watching-a-game) |

From TypeScript, `step()` can also be split up as `beginStep(actions, ticks?)`, then `advance()` once per
tick until it returns true, then `finishStep()`. This gives the same result, and lets a viewer draw
`env.scene` between ticks.

## Quick start

Requirements: Node 20.19+ (or 22.12+) and Python 3.10+.

```bash
cd env && npm install && npm run build && cd ..
python python/examples/random_agent.py --stage 1 --seed 0
python python/examples/autopilot_baseline.py --stages 1-5 --seeds 1-3
```

To run the tests:

```bash
cd env && npm test && npm run typecheck && cd ..
python -m unittest discover -s python/tests
```

## Python API

```python
from battle_city_bench import BattleCityEnv   # add python/ to sys.path, or: pip install -e python

with BattleCityEnv() as env:
    obs, info = env.reset(stage="1", seed=0, players=["agent"], ticks_per_step=4)
    while True:
        obs, reward, terminated, truncated, info = env.step({"move": "up", "fire": True})
        if terminated or truncated:
            break
    print(info["result"])   # "won", "eagle", "dead" or "timeout"
```

### `reset(**options) -> (observation, info)`

| Option | Default | Meaning |
| --- | --- | --- |
| `stage` | `"1"` | A built-in stage `"1"`–`"35"`, or a custom stage dict in the battle-city JSON format (`name`, `difficulty`, `map` as 13 rows of 13 block codes, `bots` like `["18*basic", "2*fast"]`) |
| `seed` | `0` | Seed for every random decision in the game (enemy AI, power-up drops) |
| `players` | `["agent"]` | One entry per player slot (P1, P2). Each is `"agent"` (you send its actions) or `"autopilot"` (the game's built-in AI drives it). Allowed: 1 or 2 entries. |
| `ticks_per_step` | `4` | Game ticks (1/60 s each) per `step()`. 4 ≈ 67 ms, 12 = 200 ms, 60 = 1 s. |
| `max_ticks` | `36000` | Truncate the episode after this many battle ticks (10 minutes) |
| `text` | `True` | Include the text view in observations. Turn it off for speed. |

An episode is one stage. `reset()` skips the stage curtain and the spawn animation, so the first
observation is the first moment your tank can move. That's tick 37 on stage 1.

### `step(actions, ticks=None) -> (observation, reward, terminated, truncated, info)`

`actions` holds one action per **agent** slot, in slot order. With a single agent you can pass the
action dict itself. Autopilot slots take no action, and with no agents you pass `[]`.

- `None` in place of an action keeps that player's keys exactly as they are. Splitting a step this
  way changes nothing: `step(a, ticks=10)` gives the same game as `step(a, ticks=4)` followed by
  `step(None, ticks=6)`. The real-time LLM mode relies on this (it runs the game in small chunks
  while the model thinks).
- `ticks` overrides `ticks_per_step` for this step only.

An action is `{"move": "up" | "down" | "left" | "right" | "stop", "fire": true | false, "face":
"up" | "down" | "left" | "right", "distance": px}`. Every key is optional; the defaults are
`"stop"`, `false`, no turn and no distance. The action is applied like keys held down for the whole step:

| Action | What happens |
| --- | --- |
| `move` matches the facing | The tank drives forward at 0.75 px per tick |
| `move` is another direction | The first tick turns the tank, which doesn't move on that tick. A 90° turn also snaps it onto the 8-px grid. Then it drives forward. |
| `move: "stop"` | The tank stays put. On ice it still slides, as in the game. |
| `move: "stop"` with `face` | Turn in place: the direction key is tapped for one tick, then released. Nothing happens if the tank already faces that way. Firing in the same step shoots the new way. |
| `move` a direction with `distance` and `face` | Drive, then turn (added 2026-11-01): when the drive ends (the distance is reached, or the tank has been blocked for 2 ticks), the `face` key is tapped for one tick, which snaps the tank onto the grid like any 90° turn. With `fire: true`, the fire key is pressed only then, so no bullet is spent on the way. A drive that doesn't end within the step turns when it ends, unless the next action replaces it. Without `distance`, `face` is ignored while driving. |
| `move` a direction with `distance` | Drive only that many px, measured along the direction from where the tank is when the action is applied (or where it reappears): the key is let go once the tank is within half a tick's travel (0.375 px) of the point, and it stays facing that way. A 90° turn first doesn't count, since its snap is sideways. The goal is checked every tick, lasts across `null` actions until reached, and is dropped by the next action. A positive number; anything else is an error. On ice the tank still slides on. |
| `fire: true` | Fire is held. The tank shoots whenever its gun is reloaded and it's under its bullet limit, so it auto-repeats. Each step also counts as a fresh press. In 2-player games, that lets a player with no lives borrow one from their teammate, as in the game. |

The game never advances between calls, so an agent can think as long as it likes. To make the
game run on regardless, drive `step(None, ticks=n)` from a clock and apply actions when they are
ready, as `python/battle_city_bench/llm/realtime.py` does.

## Observation

A JSON-compatible dict. Coordinates are in pixels. The field is 208×208, with (0, 0) at the top
left and y growing downward. A tank's `x`, `y` is its top-left corner, and tanks are 16×16.

| Field | Meaning |
| --- | --- |
| `stage`, `tick` | Stage name, and battle ticks since the stage began |
| `status`, `loseReason` | `"playing"` / `"won"` / `"lost"`, and `"eagle"` / `"dead"` / `null` |
| `players[i]` | `pilot`, `lives`, `score`, `state` (`alive` / `spawning` / `respawning` / `out`), `tankId`, `kills` by enemy type. `lives` counts spare lives. The game takes one when the tank reappears, not when it is destroyed, so it stays the same during `respawning`. While the player has no tank, `spawn` gives the start position (`x`, `y`) and these fields: `reappearIn` (ms, or `null` when it won't reappear), `sight` (lines of fire from there) and `aimedBy` (enemies aimed at it, each with `tankId`, `distance` and `bricks`). |
| `tanks[]` | Every tank on the field. See the next table. |
| `bullets[]` | `id`, `side`, `tankId` (who fired it), `x`, `y`, `direction`, `speed` (px per ms) |
| `powerUps[]` | `name` (`tank`, `star`, `grenade`, `timer`, `helmet`, `shovel`), `x`, `y` |
| `spawning[]` | Tanks still in their spawn animation: `side`, `x`, `y` |
| `eagle` | `x`, `y`, `broken` |
| `remainingBots`, `nextBots`, `botsFrozen` | Enemies not yet on the field, and their types in the order they will enter (the stage file's fixed order); whether a *timer* power-up has frozen the enemies |
| `terrain` | 52 strings of 52 chars, one char per 4×4 px: `#` brick, `@` steel, `~` water, `:` ice, `%` forest, `.` empty |
| `text` | The game's own text view: a header plus the field as 26×26 cells of 8 px each |

Fields of each entry in `tanks[]`:

| Field | Meaning |
| --- | --- |
| `id`, `side`, `player` | Tank id; `"player"` or `"bot"`; the player slot it belongs to, or `null` for enemies |
| `level`, `color`, `hp` | Tank type (`basic`, `fast`, `power`, `armor`), color, and remaining hit points |
| `x`, `y`, `direction` | Top-left corner in pixels, and the way it faces |
| `helmet`, `frozen`, `slide` | Shield time left (ms), friendly-fire freeze time left (ms), and remaining ice slide (px) |
| `withPowerUp` | It drops a power-up when first hit |
| `intent` | What its driver did on the last tick |
| `moving` | Its position changed during the last tick (driving or sliding). `false` when it stands still or is blocked, even with a direction key held. |
| `cooldown`, `fireReady` | Milliseconds until reload, and whether it can fire right now |
| `sight` (player tanks) | What a bullet would hit first if the tank faced each direction. Directions that need a 90° turn are scanned from where the turn's grid snap would put the tank. See the next table. |
| `pickups` (player tanks) | Per power-up, the quickest route of straight drives that brings the tank to touch the power-up's middle (its centred 8×8 px, where pickup is checked): `x`, `y` (the power-up, as in `powerUps`), `legs` (each `direction` and `distance` px; every leg but the last ends on the 8-px grid, where the next turn snaps the tank) and `ticks` (turns included). Found on the game AI's own grid of spots where a tank fits (`ai/spots.ts`), with the eagle as an obstacle; shortest first, each extra leg counted as 16 px. Other tanks and ice slides are not counted. Power-ups that driving can't reach are left out. |
| `guards` (player tanks) | Empty while the eagle's wall is whole (and absent once the eagle is destroyed). Once any 4-px piece of the wall is missing: per side of the eagle (`side` top, bottom, left or right), the guard post right outside it, centred on the eagle (in the wall's place where the wall is gone, else just beyond the wall), `x`, `y` (the tank's top-left corner there), `face` (away from the eagle), and `legs` and `ticks` as in `pickups` (`legs` empty when already there, null with `ticks` null when driving can't reach it). A player tank there takes every bullet fired at the eagle from that side (env.test.ts "guard post"). Sides off the field are left out. |
| `shots` (player tanks) | Per enemy, the quickest spot one straight drive away from which, after a 90° turn, the tank's first hit is that enemy with no brick in between: `tankId`, `drive` (direction), `distance` (px; stopping within 4 px is enough, the turn snaps onto the spot), `ticks` (turn, drive, turn), `face`, `x`, `y` (the spot), `shot` (px from the tank's front to the enemy), `intoLineOf` (enemies whose line of fire covers the spot) and `crosses` (enemies whose close line of fire, as in `drives`, the drive enters). A spot whose drive enters no other enemy's close line beats a quicker one that does. Quickest first. Turning in place is left to `sight`. |
| `drives` (player tanks) | Per direction (`up`, `down`, `left`, `right`): `free` (px the tank can drive before brick, steel, water, the eagle or the map edge stops it; tanks not counted) and `lines` (each `tankId` and `enter`: px of driving until the tank is in that enemy's close line of fire, 0 if it already is; nearest first). A close line is the enemy's bullet lane up to the first wall, at most the engine's often-fire range (96 px) long, cut at the eagle; frozen enemies have none. A direction needing a 90° turn is measured from the turn's snap. Also `ice` (the tank's centre is on ice where the drive starts: it slides on, see `ICE` in perception.ts) and `near` (each `tankId` and `enter`: px of driving until the tank's box comes within `CLOSE_GAP` = 16 px of that enemy's box, 0 if it already is; frozen enemies included). |
| `threats` (player tanks) | Enemy bullets on course to hit this tank if it stays put, nearest first. Each has `bulletId`, `ticks` until impact, `canShootDown` (facing it and firing now would cancel it), `lineUp` (the gun lines up with it once facing it, ready or not), `cancelledBy` (a player bullet already flying the other way in the same lane, or `null`) and `dodges`. |
| `aim` (enemies) | What the enemy's bullet would hit first in the direction it faces. Other enemies don't block it, because enemy bullets pass through them. When it hits a player tank: `dodges` gives that player's ways out of the line (each with a `window`); `replyOffset` is the px between the enemy's bullet path and the path of a shot back from the player after turning to face it (the two bullets meet only when it is at most 3); `shootWindow` is how many frames from now a shot the enemy fires still hits the player even though the player fires first and keeps firing (0: none can), or `null` when the shot back is blocked, the player's gun is busy with a bullet in flight, or the enemy takes more than one hit. Bullets that don't meet pass each other, and a bullet flies on after its tank is destroyed. |

Each entry in `dodges` describes one of the two sideways moves out of a bullet lane:
- `direction`,
- `distance` (px until no part of the tank is in the lane),
- `ticks` needed, including a turn tick,
- `clear` (nothing is in the way),
- `intoLineOf` (enemies whose line of fire covers the spot the move ends on),
- `window` (in `aim` only): a shot the enemy fires within this many frames from now still hits the
  tank while it makes this move.

`shootWindow` and `window` are fitted to engine duels and pinned by the "duel windows" test in
`env/test/env.test.ts` (96 set-ups: offsets 0-8 px, gaps 2-48 px, slow and fast bullets, 0 and 1
stars, gun ready or reloading).

Each `sight` / `aim` entry has these fields:

| Field | Meaning |
| --- | --- |
| `kind` | `bot`, `player`, `eagle` (the eagle or the brick wall right around it), `steel` or `edge`: the first thing that stops the bullet, apart from ordinary bricks |
| `distance` | Pixels from the tank's front edge to that thing's near edge. It is exact: terrain hits are re-measured to the obstacle's edge, not to the engine's 4-px scan step. |
| `bricks` | Brick layers before it, about one shot each. The count is in 4-px steps from the tank's front, so it can be off by one when the tank isn't on the 4-px grid. |
| `brickDistance` | When `bricks > 0`, exact pixels to the first brick, which is what the bullet actually hits first; otherwise `null` |
| `tankId` | The tank it hits, for `bot` / `player` |

`cooldown`, `fireReady`, `moving`, `sight`, `shots`, `drives`, `pickups`, `guards`, `threats` and `aim` are **not** in upstream's `snapshot()`. They
reuse the engine's own line-of-fire scan and the autopilot's shoot-down check
(`battle-city/src/engine/ai/lane.ts`, `ai/self-defense.ts`). They give an agent what the built-in
autopilot already knows (see [builtin-ai.md §2](builtin-ai.md#2-what-the-ai-sees)). The checks
behind them are in [llm-harness.md](llm-harness.md#checking-the-facts-against-the-engine).

Example `text` on stage 1, one step after reset. Player 1 (`1^`) is beside the eagle (`EE`), and
an enemy is spawning (`oo`):

```
stage 1 · playing 0.7s · playing · bots waiting 19
P1 lives 2 score 0 agent · (64,189) up · forward + fire
............oo............
............oo............
..##..##..##..##..##..##..
…
..##..##*..####...##..##..
........1^.#EE#...........
........11.#EE#...........
```

## Reward, events and the end of an episode

- **`reward`** is the score gained this step by agent-controlled players, using the game's own
  scoring:

  | Event | Points |
  | --- | --- |
  | Basic / fast / power / armor enemy destroyed | 100 / 200 / 300 / 400 |
  | Power-up collected | 500 |
  | Star collected while already at the top tank level | +5,000 extra |

  The game's score is a poor training signal on its own. For example, losing the eagle costs
  nothing. Build your own reward from `info` and the observation.
- **`info["events"][i]`** is per player slot, for agents and autopilots alike. It has the `score`
  gained, `kills` by type, `deaths` and `shots` fired this step. `shots` also counts bullets that hit
  something before the step ended.
- **`info["result"]`**: `null` while playing, then `"won"` (all 20 enemies destroyed), `"eagle"`
  (the eagle was destroyed, possibly by your own bullet), `"dead"` (all players out of lives) or
  `"timeout"`.
- **`terminated`** is true on won / eagle / dead. **`truncated`** is true on timeout. The final
  step may advance fewer than `ticks_per_step` ticks; `info["ticks"]` says how many.

## Protocol (other languages)

Start `node env/dist/server.mjs` and exchange one JSON object per line over stdin/stdout:

```
→ {"id": 1, "cmd": "info"}
← {"id": 1, "ok": true, "result": {"version": "0.1.0", "stages": ["1", …, "35"], "stepMs": 16.67, "facts": {…}}}
→ {"id": 2, "cmd": "reset", "args": {"stage": "1", "seed": 0, "players": ["agent"], "ticksPerStep": 4, "maxTicks": 36000, "text": true}}
← {"id": 2, "ok": true, "result": {"observation": {…}, "info": {"stage": "1"}}}
→ {"id": 3, "cmd": "step", "args": {"actions": [{"move": "up", "fire": true}], "ticks": 12}}
← {"id": 3, "ok": true, "result": {"observation": {…}, "reward": 0, "terminated": false, "truncated": false, "info": {…}}}
→ {"id": 4, "cmd": "close"}
```

Errors come back as `{"id": …, "ok": false, "error": "message"}`, and the server keeps running.
Protocol fields are camelCase; the Python client converts its snake_case arguments. One server
process runs one game, so run several processes in parallel.

## Determinism and speed

- **Determinism:** the same `stage`, `seed`, `players`, `ticks_per_step` and action sequence give
  byte-identical results. The TypeScript and Python tests both check this, the Python test across
  separate processes.
- **Speed** (measured on the 4-vCPU cloud machine, one process, Python client):

  | `ticks_per_step` | Text view | Steps/s | Time per step | Speed vs real time |
  | --- | --- | --- | --- | --- |
  | 1 | on | ~1,240 | 0.8 ms | ~21× |
  | 4 | on | ~1,140 | 0.9 ms | ~76× |
  | 4 | off | ~1,690 | 0.6 ms | ~113× |
  | 12 | on | ~1,170 | 0.9 ms | ~234× |

  Most of the per-step cost is building and serializing the observation, not the simulation.
- **Sanity check against upstream:** `autopilot_baseline.py --stages 1-35 --seeds 1-3 --players 1`
  cleared 34 of 105 games (32%), with 57 losses by death and 14 by eagle. It took 72 s. Upstream's
  `pnpm arena` gives 33% on the same stages and seeds. The small gap is expected: there the
  autopilot only takes over after the game's 2-second idle delay, while here it drives from the
  first tick.

## Fairness notes

- **Agents see the whole field.** That includes tanks under forest and exact positions, the same
  information the autopilot has, plus reload state.
- **An agent is never taken over.** The game's idle autopilot is off. An `"autopilot"` slot is
  driven by the built-in AI from the first tick, so unlike in the browser, it doesn't wait 2 s.
- **An autopilot teammate leaves power-ups for agents.** The game treats agent slots as human
  players, so a teammate autopilot lowers its own priority for picking them up, as it does for a
  person.

## Not built yet

- **Numeric arrays for RL:** grid tensors from `terrain` and `tanks`, plus a Gymnasium wrapper.
  The LLM harness is built; see [llm-harness.md](llm-harness.md).
- **Higher-level actions** for LLMs, such as "go to cell" or "attack enemy #3", built on the
  engine's pathfinding.
- **Multi-stage campaigns** where lives and tank level carry over between stages.
