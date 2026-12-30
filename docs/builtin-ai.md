# The built-in AI

How the two AIs that ship with `battle-city/` work: the **autopilot** (`TeammateBrain`), which can
drive a player's tank, and the **enemy AI** (`BotBrain`). All paths are relative to the
repository root.

## 1. There is no model

Neither AI uses a neural network, an LLM, training data or a weights file. Both are hand-written
rules combined with classic shortest-path search (BFS and Dijkstra). This is how game AI has been
built since the 1980s.

- **No machine-learning dependency.** `battle-city/package.json` has only React, PixiJS, Vite,
  zustand, `ws` and test tools.
- **The "brains" are ordinary code.** They are plain TypeScript `if`/`else` and loops in
  `battle-city/src/engine/ai/`.
- **"Training" means a person tuning numbers.** The author changes constants such as
  `DANGER_BONUS = 40`, re-runs the headless AI-vs-AI test (`pnpm arena`), and keeps what wins more.
  The comments show this. For example, `SIDE_PENALTY` says the win rate drops noticeably if it's
  raised ([`teammate-brain.ts:45`](../battle-city/src/engine/ai/teammate-brain.ts#L45)). The design
  doc says each self-defense rule was checked against arena results.

A useful analogy is a GPS app. It doesn't understand roads; it runs a shortest-path algorithm on
a map.

## 2. What the AI sees

Every tick, `BattleScene` packs the world into an `AIContext`
([`BattleScene.ts:407`](../battle-city/src/engine/BattleScene.ts#L407),
[`controller.ts:11`](../battle-city/src/engine/ai/controller.ts#L11)). It then calls each AI with
its own tank:

```ts
brain.move(myTank, ctx, 16.67)   // what to do with the tracks this tick
brain.fire(myTank, ctx, 16.67)   // pull the trigger or not
```

| Field | Contents |
| --- | --- |
| `map` | Terrain: bricks (4-px pieces), steel (8-px), water, ice, forest, and the eagle |
| `spots` | A 26×26 grid of 8-px cells, each marked "a tank can stand centered here" or not ([`spots.ts:6`](../battle-city/src/engine/ai/spots.ts#L6)) |
| `tanks` | Every live tank object: exact position (fractions of a pixel), facing, type, HP, shield time, fire cooldown, and more |
| `bullets` | Every bullet: position, direction, speed, who fired it |
| `powerUps` | Each power-up's type and position |
| `players`, `pilots` | Which tank belongs to player 1 / 2, and who is driving each (`human` or `autopilot`) |
| `time`, `stageNumber`, `random` | Stage clock in ms, stage number, and the shared seeded random-number generator |

These are references to the game's own objects, not pixels or text. The AI has **perfect
information**: it sees tanks hidden under forest and the exact speed of every bullet.

**The autopilot knows more than `snapshot()` shows.** It reads enemy fire cooldowns: `canFire()`
checks `bot.cooldown <= 0` and whether that enemy's previous bullet is still flying
([`self-defense.ts:228`](../battle-city/src/engine/ai/self-defense.ts#L228)). The JSON snapshot
has no cooldown field ([`snapshot.ts:60`](../battle-city/src/engine/snapshot.ts#L60)). So the
autopilot can tell when an enemy can't shoot yet, and a human or an outside agent reading the
snapshot can't. A fair benchmark either adds cooldowns to the agent's observation or reports this
edge.

## 3. What the AI outputs

Once per tick, the same kind of thing a human produces
([`types.ts:18`](../battle-city/src/engine/types.ts#L18),
[`controller.ts:29`](../battle-city/src/engine/ai/controller.ts#L29)):

```ts
move: null                                    // stop
    | { type: 'turn', direction: 'left' }     // turn; never drives forward
    | { type: 'forward', maxDistance?: 2.4 }  // drive forward, optionally at most this many px
fire: true | false
```

**AI-only option: `maxDistance`.** It means "drive forward but stop after exactly this many
pixels" ([`movement.ts:50`](../battle-city/src/engine/systems/movement.ts#L50)). The keyboard
driver never sets it. A held key moves 0.75 px per tick, so a human can only stop in 0.75-px
steps, while the AI lands exactly on the grid. It's a small precision edge.

## 4. How the autopilot plays

The autopilot works at two speeds:
- **A slow planner** picks where to go, every 300 ms.
- **Fast reflexes** keep it alive, every tick.

Entry point: `move()` at
[`teammate-brain.ts:142`](../battle-city/src/engine/ai/teammate-brain.ts#L142).

### 4.1 The planner (every 300 ms)

**Step 1: build a cost map.** `digDistances()` runs Dijkstra from the tank's cell to all 676 cells
([`dig-path.ts:89`](../battle-city/src/engine/ai/dig-path.ts#L89)). The costs:
- **Moving one cell costs 1.**
- **Shooting through one layer of bricks costs 2 extra**
  ([`dig-path.ts:11`](../battle-city/src/engine/ai/dig-path.ts#L11)). The author's reasoning: one
  shot takes about 300 ms and moving one cell about 180 ms.
- **Standing in front of an enemy's gun costs extra.** A cell straight ahead of an enemy (along the
  way it currently faces, up to 96 px or the first wall) costs +1 per HP that enemy has left.
  Standing in front of an armored tank with 4 HP costs +4
  ([`self-defense.ts:126`](../battle-city/src/engine/ai/self-defense.ts#L126)).
- **Cells that recently blocked it are skipped** for 2 s.

The result is the cost to reach every cell, plus breadcrumbs to rebuild the route.

**Step 2: score the candidate goals** (`chooseGoal()`,
[`teammate-brain.ts:295`](../battle-city/src/engine/ai/teammate-brain.ts#L295)).

| Candidate | Cost |
| --- | --- |
| **Shooting spot**: a cell plus a facing where its bullet's first hit would be an enemy ([`lane.ts:126`](../battle-city/src/engine/ai/lane.ts#L126)) | travel + 2 per brick in the way; +5 if the cell is on the teammate's half (2 players); **−40** if that enemy could reach a position to shoot the eagle within 4 s ([`eagle-threat.ts:59`](../battle-city/src/engine/ai/eagle-threat.ts#L59)) |
| **Power-up** | travel **−60**, or only −10 if a human is also playing, to leave it for them ([`teammate-brain.ts:41`](../battle-city/src/engine/ai/teammate-brain.ts#L41)). With two autopilots, only the closer one goes. |
| **Clear a defense route** (solo only): bricks around the eagle that make it slow to reach one side from the other | travel to the route's start **−30** |
| **Guard the eagle**, only if nothing above exists | travel + 4 per cell away from the guard post (solo: just above the eagle; 2 players: one on each side) |

**Step 3: take the cheapest goal.** It rebuilds the route and hands it to `PathFollower`
([`path-follower.ts`](../battle-city/src/engine/ai/path-follower.ts)). `PathFollower` merges cells
in a straight line into segments and issues "turn, then drive forward exactly N px" for each one.

If the tank doesn't move for 1.5 s, the AI bans the cells around its goal for 5 s and picks
something else.

**Worked example** (the numbers are illustrative):

| Candidate | Cost |
| --- | --- |
| Enemy A is far away. The best shooting spot is 18 cells off, with 1 brick in between. | 18 + 2 = **20** |
| Enemy B is heading for the eagle. A shooting spot is 25 cells off. | 25 − 40 = **−15** |
| A star power-up is 30 cells off. | 30 − 60 = **−30** ← chosen |

The bonuses act as a hand-made priority list. For instance, −60 versus −40 means "take a power-up
if it's at most 20 cells farther than a shot at an enemy threatening the eagle."

**Why every 300 ms rather than every tick?** The code doesn't say. Our reading is stability:
re-planning every tick would let a tank flip between two goals of almost equal cost and jitter in
place. It does re-plan immediately after getting blocked or after a reflex (below).

### 4.2 The reflexes (every tick, before the plan)

The first rule that applies wins
([`self-defense.ts`](../battle-city/src/engine/ai/self-defense.ts)). Rules 1 and 2 are skipped
while the tank has a shield.

1. **Counter-fire.** An enemy bullet will hit it within 600 ms, nothing blocks the bullet, the gun
   lines up and it can fire now. It turns to face the bullet and shoots; the two bullets cancel
   (`counterFire`, [`:79`](../battle-city/src/engine/ai/self-defense.ts#L79)).
2. **Sidestep** (`avoidAim`, [`:149`](../battle-city/src/engine/ai/self-defense.ts#L149)).
   - An enemy with more than 1 HP aims at it from within 48 px: it moves out of that line.
   - An enemy aims at it from within 96 px but slightly off-center: it moves into alignment so
     the two can trade shots.
3. **Follow the path, carefully:**
   - A brick is directly ahead: it stops and shoots it.
   - An enemy bullet is about to cross its path: it waits
     (`stepsIntoBullet`, [`:97`](../battle-city/src/engine/ai/self-defense.ts#L97)).
   - The next step would put it in front of an enemy within 48 px that is ready to fire: it waits
     up to 1 s (`holdBeforeAim`, [`:237`](../battle-city/src/engine/ai/self-defense.ts#L237)). It
     doesn't wait if the eagle is under threat.

### 4.3 Firing

`fire()` ([`teammate-brain.ts:209`](../battle-city/src/engine/ai/teammate-brain.ts#L209)):
- **Always fires** while digging through bricks or counter-firing.
- **Otherwise fires only** when the first thing straight ahead is an enemy, either with no bricks
  in between or within 96 px.
- **Never fires** when the first thing in line is the teammate or the eagle.

### 4.4 When it takes over and hands back

`updatePilots()` ([`GameSession.ts:187`](../battle-city/src/engine/GameSession.ts#L187)):

- **Takes over** after 2 s with no key pressed once the tank has spawned, or after 5 s of no key
  pressed or held once the player has pressed something this stage (`AUTOPILOT_START`,
  `AUTOPILOT_IDLE` in [`constants.ts`](../battle-city/src/engine/constants.ts)). The timer pauses
  while the tank is dead.
- **Hands back** as soon as the player presses any of their keys; that key press takes effect
  on the same tick.
- **Carries over between stages.** If the autopilot was driving when a stage ended, it keeps
  driving in the next one.
- **The switch:** `SessionOptions.autopilot`. The browser defaults it to on
  ([`ui/store.ts:70`](../battle-city/src/ui/store.ts#L70)). LAN mode always turns it off
  ([`LanBattle.tsx:190`](../battle-city/src/lan/LanBattle.tsx#L190)).
- **It never borrows a life** from the teammate.

### 4.5 How strong it is

| Run | Solo | Two autopilots |
| --- | --- | --- |
| Author's design doc: 35 stages × 12 seeds | ~34% of stages cleared | ~77% |
| **Our run** (2026-10-31): `pnpm arena`, 35 stages × 3 seeds | **33%** (35/105) | **70%** (74/105) |

Our results:

- **Solo losses:** 51 with all lives lost, 19 with the eagle destroyed.
- **Two-player losses:** 27 with all lives lost, 4 with the eagle destroyed.
- **Hardest stages:** the autopilot lost all six games on stages 15, 17 and 19.
- **How solid the numbers are:** with 105 games per mode, one run's rate can easily be about 4
  percentage points off. Our seeds 1–3 are also a subset of the author's 1–12. So the
  two-player gap (70% vs 77%) is within what sampling noise can produce.

## 5. The enemy AI (`BotBrain`)

All four enemy types share one `BotBrain`
([`bot-brain.ts`](../battle-city/src/engine/ai/bot-brain.ts)); only their stats differ. Each
enemy cycles through five steps
([`bot-brain.ts:52`](../battle-city/src/engine/ai/bot-brain.ts#L52)): plan → follow a path →
turn toward the eagle → fire at it → wait.

**Planning** ([`bot-brain.ts:159`](../battle-city/src/engine/ai/bot-brain.ts#L159)):
- **Attack or wander:** each time it plans, it rolls a die. The chance of attacking the eagle
  rises from 0% to 20% over the first 60 s of the stage
  ([`bot-brain.ts:25`](../battle-city/src/engine/ai/bot-brain.ts#L25)).
- **Wandering:** it picks a random reachable cell and walks there (BFS,
  [`pathfinding.ts:8`](../battle-city/src/engine/ai/pathfinding.ts#L8)).
- **Attacking:** it picks a random firing position near the eagle that needs no steel and at most
  8 brick layers shot through. It digs its way there only if the digging route is still shorter
  when each brick layer counts as 6 extra cells. Then it fires 1–2 shots at the eagle.
- **After damaging the eagle or its wall:** for the next 3 s it won't fire at the eagle or attack
  it again.

**Firing** ([`env.ts:56`](../battle-city/src/engine/ai/env.ts#L56),
[`:175`](../battle-city/src/engine/ai/env.ts#L175)): once per fire interval it draws one random
number and fires if any of these rules says so:

| Situation | Chance |
| --- | --- |
| The nearest obstacle ahead is a brick | 0.6 − distance / 300 |
| The eagle is in line, ahead within 96 px | 0.6 (0.1 if behind) |
| The nearest player is in line, ahead within 96 px | 0.5 (0.1 if behind) |
| Otherwise | 0.05 |

It also sometimes turns to shoot a player beside or behind it (up to 5%, ramping over 60 s). It
never dodges.

## 6. Why it can decide so fast

- **The world is tiny.** There are 676 cells, so Dijkstra does about 676 × 4 ≈ 2,700 neighbor
  checks.
- **Cheap checks come before expensive ones.** The line-of-fire scan only runs for cells already
  lined up with an enemy (within 4 px of its row or column). That's roughly 50–100 scans per
  enemy instead of 676 × 4.
- **It's plain arithmetic on numbers already in memory.** No network, no GPU, no text.

**Measured speed:** our arena run simulated about 226 minutes of game time in 263 s on one CPU
core. That's roughly **50× real time**, or **about 0.3 ms per tick**, and it includes every
autopilot and enemy decision plus all the physics. Each tick has a budget of 16.7 ms. We didn't
time a single plan on its own.

For comparison, an LLM does billions of multiplications per generated token on a remote GPU, plus
a network round trip. A rough typical range is 0.5–10 s per decision, which is 30–600 game ticks.
That's why an LLM agent needs the game paused while it thinks. Fast doesn't mean smart, though:
the scripted AI runs one fixed recipe precisely and can't handle anything its author didn't
anticipate.

## 7. Where it runs

There is no separate "inference" step. The AI is a function call inside the game loop, on the same
thread, on the CPU:

```
Browser:  requestAnimationFrame → Game.frame() → session.step() → BattleScene.step()
          → drive(tank, brain) → brain.move() / brain.fire()
Tests:    a plain loop in Node (vitest) → session.step() → … same path
```

- **Browser:** the player's tab, on the main JavaScript thread. There's no server, no GPU and no
  web worker in the codebase.
- **LAN:** only the host's browser runs the game, and the autopilot is off.
- **`pnpm test` / `pnpm arena`:** a Node.js process, as fast as the CPU allows.

**The game always waits for the AI.** `step()` doesn't return until every driver has answered; a
slow driver would make the game stutter. An outside agent can use the same property to make the
game wait for its decision.

## 8. Existing AI interfaces

| Interface | File | Role |
| --- | --- | --- |
| `TankController { move, fire }` | [`controller.ts:38`](../battle-city/src/engine/ai/controller.ts#L38) | The plug every driver implements: keyboard, `BotBrain`, `TeammateBrain` |
| `AIContext` | [`controller.ts:11`](../battle-city/src/engine/ai/controller.ts#L11) | Input bundle (section 2) |
| `Input`, `TankIntent` | [`types.ts:18`](../battle-city/src/engine/types.ts#L18), [`controller.ts:29`](../battle-city/src/engine/ai/controller.ts#L29) | Output (section 3) |
| `pilot` and `updatePilots()` | [`GameSession.ts:187`](../battle-city/src/engine/GameSession.ts#L187) | Hands control between human and autopilot |
| `SessionOptions { autopilot, random }` | [`GameSession.ts:51`](../battle-city/src/engine/GameSession.ts#L51) | The autopilot switch and the random seed |
| Helper toolbox | `battle-city/src/engine/ai/` | `spots` (cell grid), `pathfinding` (BFS), `dig-path` (Dijkstra with digging), `lane` (line of fire), `self-defense`, `eagle-threat`, `defense`, `path-follower` |

What's missing: nothing lets code outside this JavaScript process be a driver, and
`playerController()` ([`BattleScene.ts:437`](../battle-city/src/engine/BattleScene.ts#L437)) only
chooses between the keyboard and `TeammateBrain`.

## 9. Other facts worth knowing

- **No learning and no memory across games.** A new `TeammateBrain` is created when the autopilot
  takes over or the tank respawns, and it's discarded when the human takes back control.
- **The autopilot uses no randomness.** Given the same state it always makes the same move. Only
  `BotBrain` and power-ups (which type drops, and where) draw from the seeded generator.
- **Known limits of the autopilot:**
  - It pursues one goal at a time and doesn't look ahead.
  - It predicts only straight-line bullets, not enemy movement.
  - It dodges only by shooting a bullet down or sidestepping.
  - It never borrows lives.

## 10. What this means for the benchmark

- **The autopilot is a free, deterministic baseline.** It's cheap enough to run thousands of
  games.
- **There are two ways for an LLM to play.** They mirror the autopilot's own planner-plus-reflexes
  design:
  - **Raw controls:** pause every N ticks and ask the LLM for a move and fire decision. This mostly
    tests reaction time and spatial arithmetic.
  - **High-level commands:** the LLM picks a goal such as "go to cell (12, 5)", "attack enemy #3"
    or "guard the eagle". Code built from the existing toolbox then carries it out tick by tick.
    This tests strategy, and it's the more meaningful setting for LLMs.
- **Fairness:** run agents with `autopilot: false`, and decide whether agents get enemy cooldowns
  (section 2).
