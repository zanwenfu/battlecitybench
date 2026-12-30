import { createHash } from 'node:crypto'
import { describe, expect, it } from 'vitest'
import { BattleCityEnv, type Observation, type PlayerAction, type ResetOptions, type StepResult } from '../src/env'
import BattleScene from '../../battle-city/src/engine/BattleScene'
import Bullet from '../../battle-city/src/engine/entities/Bullet'
import PowerUp from '../../battle-city/src/engine/entities/PowerUp'
import { BULLET_SIZE, FIELD_SIZE, PLAYER_SPAWN_POS } from '../../battle-city/src/engine/constants'
import { fireTank } from '../../battle-city/src/engine/systems/fire'
import type { TankLevel } from '../../battle-city/src/engine/types'
import { aimsAtSpawn, driveViews, enemyAim, pickupRoutes, playerSight, shotSpots, spawnSight, threatsTo } from '../src/perception'
import { bulletInWindow, cutBox, inWindow, MAP_CELLS, VIEW_CELL_PX, windowBox, type KillRecord } from '../src/partialview'

// The partial view (src/partialview.ts; research_notes/partial_view_plan_2026-12-07.md, section 4, the engine's tests).
// Numbers in the test names are the design's test numbers.

type Scene = any // eslint-disable-line @typescript-eslint/no-explicit-any
const stepMs = 1000 / 60
const quiet = { play: () => {} } as never
const STOP: PlayerAction = { move: 'stop' }
const SPAWNS = [PLAYER_SPAWN_POS.player1, PLAYER_SPAWN_POS.player2]
/** The window sizes the prompt may state (prompt.py VIEW_CELLS_CANDIDATES), and the full view (FULL_VIEW_CELLS). */
const CANDIDATES = [4, 6, 8, 10]
const FULL = 26
/** The team games' settings: two agents, an answer every 30 frames, 180 s. */
const TEAM: ResetOptions = { players: ['agent', 'agent'], ticksPerStep: 30, maxTicks: 10_800, text: false }
const HINT_KEYS = ['sight', 'threats', 'shots', 'pickups', 'guards', 'drives', 'aim'] as const
/** A tank's gun state, which counts its bullets in flight: only the reader's own tank keeps it in a view. */
const GUN_KEYS = ['cooldown', 'fireReady'] as const

/** A small seeded random generator (mulberry32). */
function mulberry(seed: number): () => number {
  let a = seed >>> 0
  return () => {
    a = (a + 0x6d2b79f5) >>> 0
    let t = a
    t = Math.imul(t ^ (t >>> 15), t | 1)
    t ^= t + Math.imul(t ^ (t >>> 7), t | 61)
    return ((t ^ (t >>> 14)) >>> 0) / 4294967296
  }
}

/**
 * A fixed random policy that never shoots its own eagle: it fires only up, or sideways once its tank is well above the
 * eagle's row. It reads only positions, which are the same with the switch on or off.
 */
function randomAction(rand: () => number, obs: Observation, slot: number): PlayerAction {
  const r = rand()
  const move = r < 0.4 ? 'up' : r < 0.6 ? 'left' : r < 0.8 ? 'right' : r < 0.9 ? 'down' : 'stop'
  const me = obs.tanks.find((t) => t.player === slot)
  const high = me != null && me.y <= 160
  return { move, fire: move === 'up' || (high && (move === 'left' || move === 'right')) }
}

/** SHA-256 (first 16 hex digits) of every reset and step result of one game under the random policy. */
function streamHash(options: ResetOptions, steps: number, policySeed: number): string {
  const env = new BattleCityEnv()
  const rand = mulberry(policySeed)
  const hash = createHash('sha256')
  const first = env.reset(options)
  let obs = first.observation
  hash.update(JSON.stringify(first))
  const n = (options.players ?? ['agent']).filter((p) => p === 'agent').length
  for (let i = 0; i < steps; i += 1) {
    const result = env.step(Array.from({ length: n }, (_, k) => randomAction(rand, obs, k)))
    obs = result.observation
    hash.update(JSON.stringify(result))
    if (result.terminated || result.truncated) break
  }
  return hash.digest('hex').slice(0, 16)
}

/**
 * Play games of the random policy on one map, seed after seed, until `steps` steps have been played; `each` sees every
 * observation (the reset's with a null result) with the scene at that moment.
 */
function playSteps(
  stage: string,
  options: ResetOptions,
  steps: number,
  each: (obs: Observation, result: StepResult | null, env: BattleCityEnv) => void,
): number {
  let played = 0
  let games = 0
  for (let seed = 1; played < steps; seed += 1) {
    const env = new BattleCityEnv()
    const rand = mulberry(seed * 7919)
    let obs = env.reset({ ...TEAM, ...options, stage, seed }).observation
    games += 1
    each(obs, null, env)
    while (played < steps) {
      const result = env.step([0, 1].map((k) => randomAction(rand, obs, k)))
      obs = result.observation
      played += 1
      each(obs, result, env)
      if (result.terminated || result.truncated) break
    }
  }
  return games
}

/**
 * Two games with the same actions, chosen on the first game's observations: the first is played to its end (or
 * maxSteps), then the second, step by step beside the first's record. One after the other, because tank and bullet ids
 * are module-wide counters (env.ts: one environment per process), so two games stepped in turn would number each other's
 * bullets.
 */
function lockstep(
  a: ResetOptions,
  b: ResetOptions,
  policySeed: number,
  each: (oa: Observation, ob: Observation, ra: StepResult | null, rb: StepResult | null) => void,
  maxSteps = Infinity,
): number {
  const rand = mulberry(policySeed)
  const envA = new BattleCityEnv()
  let oa = envA.reset(a).observation
  const first = oa
  const record: { actions: PlayerAction[]; result: StepResult }[] = []
  while (record.length < maxSteps) {
    const actions = [0, 1].map((k) => randomAction(rand, oa, k))
    const result = envA.step(actions)
    record.push({ actions, result })
    oa = result.observation
    if (result.terminated || result.truncated) break
  }
  const envB = new BattleCityEnv()
  each(first, envB.reset(b).observation, null, null)
  for (const { actions, result } of record) {
    const rb = envB.step(actions)
    each(result.observation, rb.observation, result, rb)
  }
  return record.length
}

function omit<T extends object>(o: T, keys: readonly string[]): Partial<T> {
  const copy = { ...o } as Record<string, unknown>
  for (const k of keys) delete copy[k]
  return copy as Partial<T>
}

/** The game itself: everything in the observation but the hints and the partial view's own fields. */
function gameState(obs: Observation): unknown {
  const { views: _v, viewWindow: _w, view: _view, text: _t, ...rest } = obs
  return { ...rest, tanks: obs.tanks.map((t) => omit(t, HINT_KEYS)) }
}

function stepOutcome(r: StepResult): unknown {
  return { reward: r.reward, terminated: r.terminated, truncated: r.truncated, ticks: r.info.ticks, events: r.info.events, result: r.info.result }
}

// Independent statements of the window rule (not the module's own functions), for checking views against.
const overlaps = (t: { x: number; y: number }, size: number, w: { x0: number; y0: number; x1: number; y1: number }) =>
  t.x < w.x1 && t.x + size > w.x0 && t.y < w.y1 && t.y + size > w.y0
const centreInside = (b: { x: number; y: number }, w: { x0: number; y0: number; x1: number; y1: number }) =>
  b.x + 1.5 > w.x0 && b.x + 1.5 < w.x1 && b.y + 1.5 > w.y0 && b.y + 1.5 < w.y1
const expectedWindow = (obs: Observation, slot: number, cells: number) => {
  const me = obs.tanks.find((t) => t.player === slot)
  const c = me ?? SPAWNS[slot]
  return { x0: c.x - 8 * cells, y0: c.y - 8 * cells, x1: c.x + 16 + 8 * cells, y1: c.y + 16 + 8 * cells }
}

/**
 * Stage 1 with two agent players and a partial view of `cells` (or the switch off), no brick, steel or water, `bots`
 * enemies on the field, all frozen by the timer (they neither move nor fire), none to come, and no shields. Tanks are
 * then placed by hand; one STOP step (one frame) gives the observation.
 */
function field(cells: number | null, bots = 1) {
  const env = new BattleCityEnv()
  env.reset({ stage: '1', seed: 1, players: ['agent', 'agent'], ticksPerStep: 1, text: false, ...(cells == null ? {} : { viewWindow: cells }) })
  const scene = env.scene as Scene
  const enemies = () => scene.tanks.filter((t: Scene) => t.side === 'bot')
  // Frozen first, so nothing is shot while more enemies arrive (they keep arriving while frozen, and arrive frozen).
  scene.botFreezeTicks = 1e9
  while (enemies().length < bots) env.step([STOP, STOP], 30)
  for (const terrain of [scene.map.bricks, scene.map.steels, scene.map.rivers]) terrain.fill(false)
  scene.map.version += 1
  scene.botFlickers.length = 0
  scene.botSpawnTimer = 1e12
  scene.bullets.length = 0
  const p1 = scene.players[0].tank
  const p2 = scene.players[1].tank
  for (const p of [p1, p2]) Object.assign(p, { helmetDuration: 0, cooldown: 0 })
  // Every enemy parked in the top row, out of the way, until a test places it.
  enemies().forEach((b: Scene, i: number) => place(b, 192 - 16 * i, 0, 'down'))
  place(p2, 0, 192, 'up')
  return { env, scene, p1, p2, bots: enemies() }
}

function place(tank: Scene, x: number, y: number, direction?: string): void {
  Object.assign(tank, { x, y, rx: Math.round(x / 8) * 8, ry: Math.round(y / 8) * 8, ...(direction ? { direction } : {}) })
}

const look = (env: BattleCityEnv) => env.step([STOP, STOP]).observation
const ids = (list: { id: number }[]) => list.map((t) => t.id).sort((a, b) => a - b)

describe('the partial view: the switch off changes nothing', () => {
  it('(3, 4) observations and step results are byte for byte what they were before the partial view existed', () => {
    // Pinned on 7 Dec 2026 with the code before env/src/partialview.ts was added (the same policy and games).
    expect(streamHash({ stage: '1', seed: 0 }, 150, 1)).toBe('0f52e31e96714800')
    expect(streamHash({ stage: '12', seed: 3, players: ['agent', 'agent'], ticksPerStep: 30, text: false }, 120, 2)).toBe('3a0f1c00e60dbee5')
    expect(streamHash({ stage: '33', seed: 1, players: ['agent', 'agent'], ticksPerStep: 30, maxTicks: 10800 }, 400, 3)).toBe('708ca50ad1a98563')
  })

  it('(4) whole games are the same game with the switch off and with a window of 6: the window and the kill recorder only observe', () => {
    for (const stage of ['1', '12', '33']) {
      let checked = 0
      const steps = lockstep({ ...TEAM, stage, seed: 1 }, { ...TEAM, stage, seed: 1, viewWindow: 6 }, 11, (oa, ob, ra, rb) => {
        expect(JSON.stringify(gameState(ob)), `stage ${stage}`).toBe(JSON.stringify(gameState(oa)))
        if (ra != null && rb != null) expect(JSON.stringify(stepOutcome(rb))).toBe(JSON.stringify(stepOutcome(ra)))
        // Switch off: none of the partial view's fields.
        for (const key of ['view', 'views', 'viewWindow']) expect(key in oa).toBe(false)
        if (ra != null) expect('killed' in ra.info).toBe(false)
        // Switch on: the global observation has the window, the views, and no per-tank hints.
        expect(ob.viewWindow).toBe(6)
        expect(ob.views).toHaveLength(2)
        for (const t of ob.tanks) for (const key of HINT_KEYS) expect(key in t).toBe(false)
        if (rb != null) expect(Array.isArray(rb.info.killed)).toBe(true)
        checked += 1
      })
      expect(checked).toBe(steps + 1)
      expect(steps, `stage ${stage}: a whole game`).toBeGreaterThan(20)
    }
  }, 120_000)

  it('(4) with the switch off the scene runs the engine\'s own killBot and step', () => {
    const off = new BattleCityEnv()
    off.reset({ ...TEAM, stage: '1', seed: 1 })
    const scene = off.scene as Scene
    expect(Object.prototype.hasOwnProperty.call(scene, 'killBot')).toBe(false)
    expect(Object.prototype.hasOwnProperty.call(scene, 'step')).toBe(false)
    expect(scene.killBot).toBe((BattleScene.prototype as Scene).killBot)
    expect(scene.step).toBe(BattleScene.prototype.step)
    expect('killLog' in scene).toBe(false)
    const on = new BattleCityEnv()
    on.reset({ ...TEAM, stage: '1', seed: 1, viewWindow: 6 })
    expect(Object.prototype.hasOwnProperty.call(on.scene, 'killBot')).toBe(true)
    expect(Object.prototype.hasOwnProperty.call(on.scene, 'step')).toBe(true)
  })
})

describe('the partial view: what is hidden', () => {
  it('(5) the window is the box of the design, and the edge rules hold for every size the text may state', () => {
    // A tank at (40, 96) with R = 6: 48 px beyond its 16-px box on each side; cut to the map for the text only.
    expect(windowBox({ x: 40, y: 96 }, 6)).toEqual({ x0: -8, y0: 48, x1: 104, y1: 160 })
    expect(cutBox(windowBox({ x: 40, y: 96 }, 6))).toEqual({ x0: 0, y0: 48, x1: 104, y1: 160 })
    expect(VIEW_CELL_PX).toBe(8)
    expect(MAP_CELLS).toBe(FULL)
    for (const cells of [...CANDIDATES, FULL]) {
      const at = { x: 96, y: 96 }
      const w = windowBox(at, cells)
      expect(w.x1 - w.x0, `${cells}`).toBe((2 * cells + 2) * 8)
      const gap = (px: number) => [
        { x: at.x + 16 + px, y: at.y }, // right
        { x: at.x - 16 - px, y: at.y }, // left
        { x: at.x, y: at.y + 16 + px }, // below
        { x: at.x, y: at.y - 16 - px }, // above
      ]
      const box = (p: { x: number; y: number }) => ({ ...p, width: 16, height: 16 })
      // R cells minus 1 px from the tank's box: overlaps by 1 px, in view. Exactly R cells: touches, out. R + 0.25: out.
      for (const p of gap(8 * cells - 1)) expect(inWindow(box(p), w), `${cells} ${JSON.stringify(p)}`).toBe(true)
      for (const p of gap(8 * cells)) expect(inWindow(box(p), w), `${cells} ${JSON.stringify(p)}`).toBe(false)
      for (const p of gap(8 * cells + 2)) expect(inWindow(box(p), w), `${cells} ${JSON.stringify(p)}`).toBe(false)
      // A bullet by its middle: just inside the edge is in, on the edge or past it is out.
      const half = BULLET_SIZE / 2
      expect(bulletInWindow({ x: w.x1 - half - 0.5, y: at.y }, w)).toBe(true)
      expect(bulletInWindow({ x: w.x1 - half, y: at.y }, w)).toBe(false)
      expect(bulletInWindow({ x: w.x0 - half + 0.5, y: at.y }, w)).toBe(true)
      expect(bulletInWindow({ x: w.x0 - half, y: at.y }, w)).toBe(false)
      expect(bulletInWindow({ x: at.x, y: w.y1 - half - 0.5 }, w)).toBe(true)
      expect(bulletInWindow({ x: at.x, y: w.y0 - half }, w)).toBe(false)
    }
    // R = 26 covers the whole map, and a little beyond it, from any position on it.
    for (const at of [{ x: 0, y: 0 }, { x: 192, y: 192 }, { x: 0, y: 192 }, { x: 96, y: 96 }]) {
      const w = windowBox(at, FULL)
      expect(w.x0).toBeLessThanOrEqual(-16)
      expect(w.y0).toBeLessThanOrEqual(-16)
      expect(w.x1).toBeGreaterThanOrEqual(FIELD_SIZE + 16)
      expect(w.y1).toBeGreaterThanOrEqual(FIELD_SIZE + 16)
      expect(cutBox(w)).toEqual({ x0: 0, y0: 0, x1: FIELD_SIZE, y1: FIELD_SIZE })
    }
  })

  it('(5, 15) in the engine: an enemy R cells minus 1 px from the tank is in its view, one R cells away or R + 0.25 is not', () => {
    for (const cells of CANDIDATES) {
      const f = field(cells)
      const enemy = f.bots[0]
      // P1 at four spots, an enemy on the far side of each edge of its window: [P1, enemy at the gap].
      const sides: [{ x: number; y: number }, (gap: number) => { x: number; y: number }][] = [
        [{ x: 16, y: 96 }, (g) => ({ x: 32 + g, y: 96 })], // right
        [{ x: 176, y: 96 }, (g) => ({ x: 176 - 16 - g, y: 96 })], // left
        [{ x: 96, y: 16 }, (g) => ({ x: 96, y: 32 + g })], // below
        [{ x: 96, y: 176 }, (g) => ({ x: 96, y: 176 - 16 - g })], // above
      ]
      for (const [me, at] of sides) {
        place(f.p1, me.x, me.y, 'up')
        for (const [gap, seen] of [[8 * cells - 1, true], [8 * cells, false], [8 * cells + 2, false]] as const) {
          const p = at(gap)
          place(enemy, p.x, p.y, 'down')
          const view = look(f.env).views![0]
          const where = `R ${cells}, P1 at ${JSON.stringify(me)}, enemy at ${JSON.stringify(p)}`
          expect(view.tanks.some((t) => t.id === enemy.tankId), where).toBe(seen)
          expect(view.view!.onField, where).toBe(1)
          expect(view.view!.window, where).toEqual(windowBox(me, cells))
        }
        // Positions are the observation's own, rounded to 0.001 px: an overlap of 0.0004 px rounds to a touch, out of view.
        const p = at(8 * cells)
        const along = p.x === at(0).x ? 'y' : 'x'
        const sign = (along === 'x' ? p.x > me.x : p.y > me.y) ? -1 : 1
        place(enemy, along === 'x' ? p.x + sign * 0.0004 : p.x, along === 'y' ? p.y + sign * 0.0004 : p.y, 'down')
        const obs = look(f.env)
        expect(obs.tanks.find((t) => t.id === enemy.tankId)![along]).toBe(p[along])
        expect(obs.views![0].tanks.some((t) => t.id === enemy.tankId)).toBe(false)
      }
    }
    // The full view: an enemy in the far corner of the map is in view.
    const f = field(FULL)
    place(f.p1, 0, 0, 'right')
    place(f.bots[0], 192, 192, 'down')
    place(f.p2, 0, 192, 'up')
    expect(look(f.env).views![0].tanks.some((t) => t.id === f.bots[0].tankId)).toBe(true)
  }, 60_000)

  it('(5, 6) bullets by their middle, power-ups and appearing enemies by their box, in the engine', () => {
    const f = field(6, 1)
    place(f.p1, 64, 96, 'up') // window x 16..128, y 48..160
    const enemy = f.bots[0]
    const bullet = (x: number, y: number) => {
      const b = new Bullet({ side: 'bot', tankId: enemy.tankId, direction: 'down', speed: 0.12, power: 1, x, y })
      f.scene.bullets.push(b)
      return b
    }
    // Bullets flying down along the right edge (x unchanged): middle 0.5 px inside (in), on the edge (out), past it (out).
    const inside = bullet(128 - 2, 60)
    const onEdge = bullet(128 - 1.5, 60)
    const past = bullet(128 - 1, 60)
    // Power-ups (16 x 16): overlapping by 1 px (in), touching (out).
    f.scene.powerUps.push(new PowerUp('star', 16 - 15, 120), new PowerUp('helmet', 16 - 16, 120))
    const obs = look(f.env)
    const view = obs.views![0]
    const seen = new Set(view.bullets.map((b) => b.id))
    expect(seen.has(inside.bulletId)).toBe(true)
    expect(seen.has(onEdge.bulletId)).toBe(false)
    expect(seen.has(past.bulletId)).toBe(false)
    expect(obs.bullets).toHaveLength(3)
    expect(view.powerUps.map((p) => p.name)).toEqual(['star'])
    expect(obs.powerUps).toHaveLength(2)
    // The power-up routes go only to the power-up in view.
    expect(view.tanks.find((t) => t.player === 0)!.pickups!.map((r) => [r.x, r.y])).toEqual([[1, 120]])
    // P1's own bullets are always in its view, wherever they are.
    place(f.p1, 64, 96, 'up')
    f.p1.cooldown = 0
    fireTank(f.p1, true, stepMs, f.scene.bullets, quiet)
    const own = f.scene.bullets[f.scene.bullets.length - 1]
    Object.assign(own, { x: 200, y: 40, lastX: 200, lastY: 40 })
    const later = look(f.env)
    expect(later.views![0].bullets.some((b) => b.id === own.bulletId)).toBe(true)
    expect(later.views![1].bullets.some((b) => b.id === own.bulletId)).toBe(false)
    // ... also once its tank is destroyed (the window is then around the start position) and after it has reappeared as a
    // new tank: the bullet is still the player's own (the design's section 2; the rules' "You always see ... your own
    // bullets"). The bullet is held still, far from both windows, for the check.
    own.speed = 0
    const firstTank = f.p1.tankId
    f.scene.players[0].state.lives = 1
    f.scene.killPlayer(f.scene.players[0])
    const states = new Set<string>()
    let back: Observation | null = null
    for (let i = 0; i < 300; i += 1) {
      const obs = look(f.env)
      const state = obs.players[0].state
      states.add(state)
      const mine = obs.views![0].bullets.find((b) => b.id === own.bulletId)
      expect(mine, state).toBeDefined()
      expect(mine!.tankId, state).toBe(firstTank)
      expect(obs.views![1].bullets.some((b) => b.id === own.bulletId), state).toBe(false)
      if (state === 'alive') {
        back = obs
        break
      }
    }
    expect([...states].sort()).toEqual(['alive', 'respawning', 'spawning'])
    expect(back!.tanks.find((t) => t.player === 0)!.id).not.toBe(firstTank)
    expect(bulletInWindow(own, windowBox(SPAWNS[0], 6))).toBe(false)
  })

  it('(6) nothing hidden leaks into a view, over 300 steps on three maps', () => {
    const counts = {
      hiddenEnemy: 0, shownEnemy: 0, hiddenBullet: 0, shownBullet: 0, hiddenAppearing: 0, playerAppearing: 0, mateSpawn: 0,
      ownSpawn: 0, shooterUnnamed: 0, shooterNamed: 0, earlierOwn: 0,
    }
    // The player slot of every player tank seen in the game, from the observations (a new game starts it again).
    const slotOf = new Map<number, number>()
    for (const stage of ['1', '12', '33']) {
      playSteps(stage, { viewWindow: 6 }, 300, (obs, result) => {
        if (result == null) slotOf.clear()
        for (const t of obs.tanks) if (t.player != null) slotOf.set(t.id, t.player)
        expect(obs.viewWindow).toBe(6)
        for (const t of obs.tanks) for (const key of HINT_KEYS) expect(key in t).toBe(false)
        expect(obs.views).toHaveLength(2)
        obs.views!.forEach((view, slot) => {
          const w = expectedWindow(obs, slot, 6)
          expect(view.view!.window).toEqual(w)
          expect(view.view!.cells).toBe(6)
          const me = obs.tanks.find((t) => t.player === slot)
          // Tanks: its own, the teammate's, and enemies overlapping the window; nothing else.
          const tanks = obs.tanks.filter((t) => t.side === 'player' || overlaps(t, 16, w))
          expect(ids(view.tanks)).toEqual(ids(tanks))
          const enemies = obs.tanks.filter((t) => t.side === 'bot')
          counts.hiddenEnemy += enemies.length - tanks.filter((t) => t.side === 'bot').length
          counts.shownEnemy += tanks.filter((t) => t.side === 'bot').length
          // Bullets: its own (any tank of its slot, also one already gone), and those whose middle is inside.
          const bullets = obs.bullets.filter((b) => slotOf.get(b.tankId) === slot || centreInside(b, w))
          expect(ids(view.bullets)).toEqual(ids(bullets))
          counts.hiddenBullet += obs.bullets.length - bullets.length
          counts.shownBullet += bullets.length
          counts.earlierOwn += bullets.filter((b) => slotOf.get(b.tankId) === slot && b.tankId !== me?.id).length
          // A bullet names its shooter only if the reader sees that tank, or it is a player's; otherwise null. Nothing else
          // in a bullet changes.
          const inView = new Set(view.tanks.map((t) => t.id))
          for (const b of view.bullets) {
            const global = obs.bullets.find((g) => g.id === b.id)!
            const named = inView.has(global.tankId) || slotOf.has(global.tankId)
            expect(b).toEqual(named ? global : { ...global, tankId: null })
            if (named) counts.shooterNamed += 1
            else counts.shooterUnnamed += 1
          }
          expect(view.powerUps).toEqual(obs.powerUps.filter((p) => overlaps(p, 16, w)))
          expect(view.spawning).toEqual(obs.spawning.filter((s) => s.side === 'player' || overlaps(s, 16, w)))
          counts.hiddenAppearing += obs.spawning.filter((s) => s.side === 'bot' && !overlaps(s, 16, w)).length
          counts.playerAppearing += view.spawning.filter((s) => s.side === 'player').length
          // The global counts.
          expect(view.view!.onField).toBe(enemies.length)
          expect(view.view!.appearing).toBe(obs.spawning.filter((s) => s.side === 'bot').length)
          expect(view.view!.entered).toEqual(obs.views![1 - slot].view!.entered)
          // Hint fields: only on its own tank (and each enemy's aim); no intent on enemies. Gun state: its own tank only (a
          // tank's gun state counts its bullets in flight, which may be out of view).
          for (const t of view.tanks) {
            if (t.side === 'bot') {
              expect('intent' in t).toBe(false)
              expect(t.aim).toBeDefined()
              for (const key of HINT_KEYS.filter((k) => k !== 'aim')) expect(key in t).toBe(false)
              for (const key of GUN_KEYS) expect(key in t, `enemy ${key}`).toBe(false)
            } else if (t.player !== slot) {
              for (const key of HINT_KEYS) expect(key in t, `teammate ${key}`).toBe(false)
              for (const key of GUN_KEYS) expect(key in t, `teammate ${key}`).toBe(false)
              expect('intent' in t).toBe(true)
            } else {
              for (const key of ['sight', 'threats', 'shots', 'drives', 'pickups']) expect(key in t, key).toBe(true)
              for (const key of GUN_KEYS) expect(key in t, key).toBe(true)
              expect('aim' in t).toBe(false)
            }
            // Apart from the dropped fields, a tank in view is the global observation's.
            const global = obs.tanks.find((g) => g.id === t.id)!
            expect(omit(t, [...HINT_KEYS, ...GUN_KEYS, 'intent'])).toEqual(omit(global, [...HINT_KEYS, ...GUN_KEYS, 'intent']))
          }
          // Start-position hints: the reader's own only.
          view.players.forEach((p, i) => {
            if (p.spawn == null) return
            if (i === slot) {
              expect(p.spawn.sight).toBeDefined()
              expect(p.spawn.aimedBy).toBeDefined()
              counts.ownSpawn += 1
            } else {
              expect(Object.keys(p.spawn).sort()).toEqual(['reappearIn', 'x', 'y'])
              counts.mateSpawn += 1
            }
          })
          for (const key of ['views', 'text']) expect(key in view, key).toBe(false)
          // Everything else is the global observation's.
          for (const key of ['tick', 'status', 'remainingBots', 'nextBots', 'botsFrozen', 'terrain', 'eagle', 'stage', 'viewWindow'] as const) {
            expect(view[key]).toEqual(obs[key])
          }
        })
      })
    }
    // The games did hide and show enemies and bullets, saw a tank destroyed and appearing, bullets whose shooter is out of
    // view, and a player's bullet that outlived its tank (5 such bullet-views on 7 Dec 2026).
    for (const [name, n] of Object.entries(counts)) expect(n, name).toBeGreaterThan(0)
  }, 120_000)

  it('(7) every hint in a view is the engine\'s own perception, called with the view\'s tanks, bullets and power-ups', () => {
    let compared = 0
    for (const stage of ['1', '12', '33']) {
      playSteps(stage, { viewWindow: 6 }, 150, (obs, _r, env) => {
        const scene = env.scene as Scene
        obs.views!.forEach((view, slot) => {
          const tankIds = new Set(view.tanks.map((t) => t.id))
          const bulletIds = new Set(view.bullets.map((b) => b.id))
          const tanks = scene.tanks.filter((t: Scene) => tankIds.has(t.tankId))
          const bullets = scene.bullets.filter((b: Scene) => bulletIds.has(b.bulletId))
          const powerUps = scene.powerUps.filter((p: Scene) => view.powerUps.some((q) => q.x === p.x && q.y === p.y && q.name === p.name))
          const meObs = view.tanks.find((t) => t.player === slot)
          if (meObs != null) {
            const me = scene.tanks.find((t: Scene) => t.tankId === meObs.id)
            expect(meObs.sight).toEqual(playerSight(scene.map, tanks, me))
            expect(meObs.threats).toEqual(threatsTo(scene.map, tanks, bullets, me, stepMs))
            expect(meObs.shots).toEqual(shotSpots(scene.map, tanks, me, stepMs))
            expect(meObs.drives).toEqual(driveViews(scene.map, tanks, me))
            expect(meObs.pickups).toEqual(pickupRoutes(scene.map, me, powerUps, stepMs))
            compared += 1
          } else {
            const spawn = view.players[slot].spawn!
            expect(spawn.sight).toEqual(spawnSight(scene.map, tanks, SPAWNS[slot]))
            expect(spawn.aimedBy).toEqual(aimsAtSpawn(scene.map, tanks, SPAWNS[slot]))
          }
          for (const t of view.tanks.filter((t) => t.side === 'bot')) {
            const bot = scene.tanks.find((b: Scene) => b.tankId === t.id)
            expect(t.aim).toEqual(enemyAim(scene.map, tanks, bot, stepMs, bullets))
          }
        })
      })
    }
    expect(compared).toBeGreaterThan(300)
  }, 120_000)

  it('(7) a hidden enemy in the lane does not stop LINES OF FIRE: the view names the wall behind it, the full board names the enemy', () => {
    for (const [cells, hidden] of [[4, true], [FULL, false]] as const) {
      const f = field(cells)
      // Steel across col 12-13 at row 5 (y 40-48), the enemy at (96, 64) below it, P1 at (96, 160) facing up: 10 cells apart.
      f.scene.map.steels[5 * 26 + 12] = true
      f.scene.map.steels[5 * 26 + 13] = true
      f.scene.map.version += 1
      place(f.p1, 96, 160, 'up')
      place(f.bots[0], 96, 64, 'left')
      const obs = look(f.env)
      const view = obs.views![0]
      const mine = view.tanks.find((t) => t.player === 0)!
      expect(view.tanks.some((t) => t.id === f.bots[0].tankId)).toBe(!hidden)
      const full = playerSight(f.scene.map, f.scene.tanks, f.p1)
      expect(full.up).toMatchObject({ kind: 'bot', tankId: f.bots[0].tankId })
      if (hidden) expect(mine.sight!.up).toMatchObject({ kind: 'steel', tankId: null })
      else expect(mine.sight!.up).toEqual(full.up)
      // DRIVING: the enemy at (0, 160) facing right, 10 cells from P1, has P1's row in its close line of fire (96 px).
      // The full board's drives list it; a view that can't see it leaves it out.
      place(f.bots[0], 0, 160, 'right')
      const drives = look(f.env).views![0].tanks.find((t) => t.player === 0)!.drives!
      const all = driveViews(f.scene.map, f.scene.tanks, f.p1)
      expect(all.up.lines.map((l) => l.tankId)).toContain(f.bots[0].tankId)
      if (hidden) {
        for (const d of ['up', 'down', 'left', 'right'] as const) {
          expect(drives[d].lines.map((l) => l.tankId)).not.toContain(f.bots[0].tankId)
          expect(drives[d].near.map((l) => l.tankId)).not.toContain(f.bots[0].tankId)
        }
      } else {
        expect(drives).toEqual(all)
      }
    }
  })

  it('(8) the full window (26) gives every view exactly the switch-off hints for that tank, over 200 steps of three maps', () => {
    let compared = 0
    for (const stage of ['1', '12', '33']) {
      let played = 0
      for (let seed = 1; played < 200; seed += 1) {
        played += lockstep({ ...TEAM, stage, seed }, { ...TEAM, stage, seed, viewWindow: FULL }, seed * 31, (off, on) => {
          on.views!.forEach((view, slot) => {
            expect(view.view!.window).toEqual(expectedWindow(on, slot, FULL))
            expect(cutBox(view.view!.window)).toEqual({ x0: 0, y0: 0, x1: FIELD_SIZE, y1: FIELD_SIZE })
            // Every tank, bullet, power-up and appearing tank is in view, exactly as with the switch off.
            expect(view.tanks.length).toBe(off.tanks.length)
            view.tanks.forEach((t, i) => {
              const o = off.tanks[i]
              if (t.side === 'bot') expect(t).toEqual(omit(o, ['intent', ...GUN_KEYS]))
              else if (t.player === slot) expect(JSON.stringify(t)).toBe(JSON.stringify(o))
              else expect(t).toEqual(omit(o, [...HINT_KEYS, ...GUN_KEYS]))
            })
            // Every bullet, each naming its shooter unless that is an enemy already destroyed (not in view).
            const live = new Set(off.tanks.map((t) => t.id))
            const enemyGone = (b: { tankId: number; side: string }) => b.side === 'bot' && !live.has(b.tankId)
            expect(view.bullets).toEqual(off.bullets.map((b) => (enemyGone(b) ? { ...b, tankId: null } : b)))
            expect(view.powerUps).toEqual(off.powerUps)
            expect(view.spawning).toEqual(off.spawning)
            expect(JSON.stringify(view.players[slot])).toBe(JSON.stringify(off.players[slot]))
            compared += 1
          })
        }, 200 - played)
      }
    }
    expect(compared).toBeGreaterThanOrEqual(2 * 3 * 200)
  }, 120_000)

  it('(9) while its tank is destroyed, appearing or out of lives, a tank\'s window is centred on its start position', () => {
    const f = field(6)
    place(f.p1, 64, 96, 'up')
    place(f.p2, 160, 96, 'up')
    const states = new Set<string>()
    const check = (obs: Observation) => {
      const state = obs.players[0].state
      states.add(state)
      const me = obs.tanks.find((t) => t.player === 0)
      expect(obs.views![0].view!.window, state).toEqual(windowBox(state === 'alive' ? me! : SPAWNS[0], 6))
      // The teammate's window stays around the teammate's tank.
      expect(obs.views![1].view!.window).toEqual(windowBox({ x: 160, y: 96 }, 6))
      return state
    }
    // Destroyed with one spare life: it waits, appears at its start, and is back.
    f.scene.players[0].state.lives = 1
    f.scene.killPlayer(f.scene.players[0])
    for (let i = 0; i < 300 && check(look(f.env)) !== 'alive'; i += 1);
    expect(f.scene.players[0].state.lives).toBe(0)
    // Destroyed again with none left: out for good, still seeing around its start.
    f.scene.killPlayer(f.scene.players[0])
    for (let i = 0; i < 300 && check(look(f.env)) !== 'out'; i += 1);
    for (let i = 0; i < 5; i += 1) expect(check(look(f.env))).toBe('out')
    expect([...states].sort()).toEqual(['alive', 'out', 'respawning', 'spawning'])
  }, 60_000)

  it('(10) entered lists the enemies in the order they are created, 20 minus those still to come, and no player tank', () => {
    for (const stage of ['1', '12', '33']) {
      let before: number[] = []
      const players = new Set<number>()
      playSteps(stage, { viewWindow: 6 }, 200, (obs, result) => {
        if (result == null) {
          // A new game: tank ids start again.
          before = []
          players.clear()
        }
        const entered = obs.views![0].view!.entered
        expect(entered).toEqual(obs.views![1].view!.entered)
        expect(entered.length).toBe(20 - obs.remainingBots)
        // Tank ids grow as tanks are created: increasing ids are the creation order.
        for (let k = 1; k < entered.length; k += 1) expect(entered[k]).toBeGreaterThan(entered[k - 1])
        // It only grows.
        expect(entered.slice(0, before.length)).toEqual(before)
        before = entered
        for (const t of obs.tanks) {
          if (t.side === 'bot') expect(entered).toContain(t.id)
          else players.add(t.id)
        }
        for (const id of players) expect(entered).not.toContain(id)
      })
      expect(before.length).toBeGreaterThan(3)
    }
  }, 120_000)
})

describe('the partial view: the kill recorder', () => {
  it('(11) over whole games, per slot and type, credited bullet kills plus grenade kills are exactly the rise in killInfo', () => {
    let kills = 0
    let byNobody = 0
    for (const stage of ['1', '12', '33', '7', '20']) {
      for (let seed = 1; seed <= 2; seed += 1) {
        const env = new BattleCityEnv()
        const rand = mulberry(seed * 104729)
        let obs = env.reset({ ...TEAM, stage, seed, viewWindow: 6 }).observation
        const scene = env.scene as Scene
        const level = new Map<number, TankLevel>()
        const recorded = new Set<number>()
        const note = () => {
          for (const t of scene.tanks) if (t.side === 'bot') level.set(t.tankId, t.level)
        }
        note()
        for (let i = 0; i < 400; i += 1) {
          // One frame at a time, so every enemy's type is known before it can be destroyed.
          env.beginStep([0, 1].map((k) => randomAction(rand, obs, k)))
          do note()
          while (!env.advance())
          const result = env.finishStep()
          obs = result.observation
          const killed: KillRecord[] = result.info.killed!
          for (const k of killed) {
            expect(recorded.has(k.id), `enemy ${k.id} recorded twice`).toBe(false)
            recorded.add(k.id)
            expect(level.has(k.id)).toBe(true)
            expect(obs.tanks.some((t) => t.id === k.id)).toBe(false)
            if (k.by == null) {
              expect(k.how).toBe('bullet')
              byNobody += 1
            }
          }
          for (const slot of [0, 1]) {
            for (const type of ['basic', 'fast', 'power', 'armor'] as const) {
              const counted = killed.filter((k) => k.by === slot && level.get(k.id) === type).length
              expect(counted, `${stage}/${seed} step ${i} P${slot + 1} ${type}`).toBe(result.info.events[slot].kills[type])
            }
          }
          kills += killed.length
          if (result.terminated || result.truncated) break
        }
      }
    }
    expect(kills).toBeGreaterThan(5)
    expect(byNobody).toBeGreaterThanOrEqual(0)
  }, 120_000)

  it('(11) a kill by a bullet whose tank is gone is recorded with by null and credits nobody; a live shooter is credited', () => {
    for (const shooterGone of [true, false]) {
      const f = field(6)
      const enemy = f.bots[0]
      place(enemy, 96, 32, 'down')
      place(f.p1, 96, 112, 'up')
      fireTank(f.p1, true, stepMs, f.scene.bullets, quiet)
      if (shooterGone) {
        f.scene.players[0].state.lives = 0
        f.scene.killPlayer(f.scene.players[0])
      }
      let killed: KillRecord[] = []
      let events = [0, 0]
      for (let i = 0; i < 120 && killed.length === 0; i += 1) {
        const r = f.env.step([STOP, STOP])
        killed = r.info.killed!
        events = r.info.events.map((e) => Object.values(e.kills).reduce((a, b) => a + b, 0))
      }
      expect(killed).toEqual([{ id: enemy.tankId, by: shooterGone ? null : 0, how: 'bullet' }])
      expect(events).toEqual(shooterGone ? [0, 0] : [1, 0])
      expect(f.scene.killInfo[0].basic + f.scene.killInfo[0].fast + f.scene.killInfo[0].power + f.scene.killInfo[0].armor).toBe(shooterGone ? 0 : 1)
    }
  })

  it('(11) the grenade\'s kills are recorded as grenade kills, credited to the tank that took it', () => {
    const f = field(6, 3)
    expect(f.bots.length).toBeGreaterThanOrEqual(3)
    f.bots.forEach((b: Scene, i: number) => place(b, 32 + 48 * i, 32, 'down'))
    place(f.p2, 160, 160, 'up')
    f.scene.powerUps.push(new PowerUp('grenade', 160, 160))
    const r = f.env.step([STOP, STOP])
    expect(r.info.killed).toEqual(f.bots.map((b: Scene) => ({ id: b.tankId, by: 1, how: 'grenade' })))
    expect(Object.values(r.info.events[1].kills).reduce((a, b) => a + b, 0)).toBe(f.bots.length)
    expect(r.observation.tanks.filter((t) => t.side === 'bot')).toHaveLength(0)
    expect(r.observation.views![0].view!.onField).toBe(0)
  })
})

describe('the partial view: guards and determinism', () => {
  it('(12) is refused with versus, arena, an autopilot seat, or a window that is not a positive whole number of cells', () => {
    const env = new BattleCityEnv()
    expect(() => env.reset({ players: ['agent', 'agent'], versus: true, viewWindow: 6 })).toThrow(/classic game/)
    expect(() => env.reset({ players: ['agent', 'agent'], arena: { teams: [0, 1] } as never, viewWindow: 6 })).toThrow(/classic game/)
    expect(() => env.reset({ players: ['agent', 'autopilot'], viewWindow: 6 })).toThrow(/agent players only/)
    for (const bad of [0, -1, 2.5, '6']) {
      expect(() => env.reset({ players: ['agent', 'agent'], viewWindow: bad as number }), String(bad)).toThrow(/viewWindow/)
    }
    expect(env.reset({ players: ['agent', 'agent'], viewWindow: 6 }).observation.views).toHaveLength(2)
    // A reset with the switch off after one with it on is the plain game again.
    const plain = env.reset({ players: ['agent', 'agent'] })
    expect('views' in plain.observation || 'viewWindow' in plain.observation).toBe(false)
    expect('killed' in env.step([STOP, STOP]).info).toBe(false)
  })

  it('is deterministic: the same stage, seed and actions give byte-identical results, views and kills included', () => {
    const run = () => {
      const hash = createHash('sha256')
      playSteps('7', { viewWindow: 6 }, 200, (obs, r) => hash.update(JSON.stringify(r ?? obs)))
      return hash.digest('hex')
    }
    expect(run()).toBe(run())
  }, 60_000)

  it('splitting a step into shorter ones gives the same game and the same kills, in the same order', () => {
    for (const stage of ['1', '33']) {
      // The whole steps first, then the split ones (one environment at a time: ids are module-wide counters).
      const options = { ...TEAM, stage, seed: 2, viewWindow: 6 }
      const whole = new BattleCityEnv()
      let a = whole.reset(options).observation
      const rand = mulberry(5)
      const record: { actions: PlayerAction[]; result: StepResult }[] = []
      for (let i = 0; i < 300; i += 1) {
        const actions = [0, 1].map((k) => randomAction(rand, a, k))
        const result = whole.step(actions)
        record.push({ actions, result })
        a = result.observation
        if (result.terminated || result.truncated) break
      }
      const killsA = record.flatMap((r) => r.result.info.killed!)
      const split = new BattleCityEnv()
      split.reset(options)
      const killsB: KillRecord[] = []
      for (const { actions, result } of record) {
        const rb1 = split.step(actions, 10)
        killsB.push(...rb1.info.killed!)
        if (rb1.terminated || rb1.truncated) break
        const rb2 = split.step([null, null], 20)
        killsB.push(...rb2.info.killed!)
        expect(JSON.stringify(rb2.observation)).toBe(JSON.stringify(result.observation))
      }
      expect(killsB).toEqual(killsA)
      expect(killsA.length).toBeGreaterThan(0)
    }
  }, 60_000)
})
