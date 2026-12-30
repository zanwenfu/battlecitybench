import { createHash } from 'node:crypto'
import { describe, expect, it } from 'vitest'
import { BattleCityEnv, type Observation, type PlayerAction } from '../src/env'
import { STAGE_COUNT, STAGES } from '../src/stages'
import PowerUp from '../../battle-city/src/engine/entities/PowerUp'
import { validPowerUpPositions } from '../../battle-city/src/engine/systems/powerup'
import * as spots from '../../battle-city/src/engine/ai/spots'
import { fireTank } from '../../battle-city/src/engine/systems/fire'
import { CLOSE_GAP, driveViews, enemyAim, guardPosts, ICE, shotSpots } from '../src/perception'

const P1 = (env: ReturnType<BattleCityEnv['reset']>['observation']) =>
  env.tanks.find((t) => t.player === 0)!

/** A fixed but varied action sequence, so determinism is checked with real movement and firing. */
/** A small seeded random generator for test cases (mulberry32). */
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

function scriptedAction(i: number): PlayerAction {
  const moves = ['up', 'left', 'up', 'right', 'stop', 'down'] as const
  return { move: moves[Math.floor(i / 10) % moves.length], fire: i % 3 === 0 }
}

function playHash(seed: number, steps: number): string {
  const env = new BattleCityEnv()
  const hash = createHash('sha1')
  hash.update(JSON.stringify(env.reset({ seed }).observation))
  for (let i = 0; i < steps; i += 1) {
    const result = env.step([scriptedAction(i)])
    hash.update(JSON.stringify(result))
    if (result.terminated || result.truncated) break
  }
  return hash.digest('hex')
}

describe('stages', () => {
  it('loads all 35 built-in stages, each with 20 enemies on a 13×13 map', () => {
    expect(STAGES).toHaveLength(STAGE_COUNT)
    STAGES.forEach((stage, i) => {
      expect(String(stage.name)).toBe(String(i + 1))
      expect(stage.map).toHaveLength(13)
      const enemies = stage.bots.reduce((n, group) => n + Number(group.split('*')[0]), 0)
      expect(enemies).toBe(20)
    })
  })
})

describe('reset', () => {
  it('returns the first moment the agent can act', () => {
    const env = new BattleCityEnv()
    const { observation, info } = env.reset({ stage: '1', seed: 1 })
    expect(info.stage).toBe('1')
    expect(observation.status).toBe('playing')
    expect(observation.players).toHaveLength(1)
    expect(observation.players[0]).toMatchObject({ pilot: 'agent', state: 'alive', score: 0 })
    expect(P1(observation)).toMatchObject({ x: 64, y: 192, direction: 'up', fireReady: true })
    expect(observation.terrain).toHaveLength(52)
    expect(observation.terrain.every((row) => row.length === 52)).toBe(true)
    expect(observation.text).toContain('P1 lives')
  })

  it('omits the text view when asked', () => {
    const env = new BattleCityEnv()
    expect(env.reset({ text: false }).observation.text).toBeUndefined()
  })

  it('accepts a custom stage in the battle-city JSON format', () => {
    const env = new BattleCityEnv()
    const custom = { ...STAGES[0], name: 'my-test', bots: ['1*basic'] }
    const { observation } = env.reset({ stage: custom })
    expect(observation.stage).toBe('my-test')
    expect(observation.remainingBots).toBeLessThanOrEqual(1)
  })

  it('rejects bad options with a clear message', () => {
    const env = new BattleCityEnv()
    expect(() => env.reset({ stage: '99' })).toThrow(/unknown stage/)
    expect(() => env.reset({ players: ['agent', 'agent', 'agent'] })).toThrow(/1 or 2/)
    expect(() => env.reset({ players: ['human' as never] })).toThrow(/unknown pilot/)
    expect(() => env.reset({ ticksPerStep: 0 })).toThrow(/positive integer/)
  })
})

describe('step', () => {
  it('drives the tank like held keys: forward when facing the move, turn first otherwise', () => {
    const env = new BattleCityEnv()
    env.reset({ seed: 1, ticksPerStep: 4 })
    let obs = env.step([{ move: 'up' }]).observation
    expect(P1(obs).y).toBe(189) // 4 ticks × 0.75 px
    obs = env.step([{ move: 'left' }]).observation
    expect(P1(obs).direction).toBe('left')
    expect(P1(obs).x).toBe(61.75) // 1 tick turning, 3 ticks × 0.75 px
  })

  it('turns in place with face, without driving', () => {
    const env = new BattleCityEnv()
    env.reset({ seed: 1 })
    let obs = env.step([{ move: 'stop', face: 'left' }]).observation
    expect(P1(obs)).toMatchObject({ direction: 'left', x: 64, y: 192 })
    obs = env.step([{ face: 'left' }]).observation // already facing left: no tap, no movement
    expect(P1(obs)).toMatchObject({ direction: 'left', x: 64, y: 192 })
    obs = env.step([{ move: 'stop', face: 'up', fire: true }]).observation
    expect(P1(obs).direction).toBe('up')
    expect(obs.bullets.find((b) => b.side === 'player')?.direction).toBe('up')
  })

  it('ignores face while driving', () => {
    const env = new BattleCityEnv()
    env.reset({ seed: 1 })
    const obs = env.step([{ move: 'up', face: 'left' }]).observation
    expect(P1(obs)).toMatchObject({ direction: 'up', y: 189 })
  })

  it('counts a shot even when the bullet is gone before the step ends', () => {
    const env = new BattleCityEnv()
    env.reset({ stage: '1', seed: 1 })
    // At the spawn, facing down puts the gun against the map edge: the bullet dies on the tick it is fired.
    const { observation, info } = env.step([{ move: 'stop', face: 'down', fire: true }])
    expect(info.events[0].shots).toBe(1)
    expect(observation.bullets.filter((b) => b.side === 'player')).toHaveLength(0)
    expect(env.step([{ move: 'stop' }]).info.events[0].shots).toBe(0)
  })

  it('does not count a shot when the reload timer dips below zero and resets', () => {
    const env = new BattleCityEnv()
    env.reset({ stage: '1', seed: 1, ticksPerStep: 1 })
    expect(env.step([{ move: 'stop', face: 'down', fire: true }]).info.events[0].shots).toBe(1)
    let phantom = 0
    for (let i = 0; i < 40; i += 1) phantom += env.step([{ move: 'stop' }]).info.events[0].shots
    expect(phantom).toBe(0)
  })

  it('fires and reports the reload', () => {
    const env = new BattleCityEnv()
    env.reset({ seed: 1 })
    const { observation } = env.step([{ move: 'stop', fire: true }])
    expect(observation.bullets.filter((b) => b.side === 'player')).toHaveLength(1)
    expect(P1(observation)).toMatchObject({ fireReady: false, cooldown: 250 })
  })

  it('reports what each of the player gun directions would hit', () => {
    const env = new BattleCityEnv()
    const { observation } = env.reset({ stage: '1', seed: 1 })
    const sight = P1(observation).sight!
    // Stage 1 spawns P1 just left of the eagle's brick wall, so firing right would hit the base.
    expect(sight.right.kind).toBe('eagle')
    expect(sight.left).toMatchObject({ kind: 'edge', distance: 64, bricks: 0, brickDistance: null, tankId: null })
    expect(Object.keys(sight).sort()).toEqual(['down', 'left', 'right', 'up'])
    // Up from the spawn on stage 3 runs into brick before the edge: the first brick comes first.
    const stage3 = new BattleCityEnv().reset({ stage: '3', seed: 1 }).observation
    for (const lane of Object.values(P1(stage3).sight!)) {
      if (lane.bricks > 0) {
        expect(lane.brickDistance).not.toBeNull()
        expect(lane.brickDistance!).toBeLessThanOrEqual(lane.distance)
      } else {
        expect(lane.brickDistance).toBeNull()
      }
    }
  })

  it('measures terrain distances to the obstacle edge, not to the 4-px scan step', () => {
    const env = new BattleCityEnv()
    let obs = env.reset({ stage: '3', seed: 4, ticksPerStep: 6 }).observation
    const at = (o: typeof obs, x: number, y: number) => o.terrain[Math.floor(y / 4)]?.[Math.floor(x / 4)]
    let checked = 0
    for (let i = 0; i < 300 && obs.status === 'playing'; i += 1) {
      const me = P1(obs)
      if (me != null) {
        for (const [direction, lane] of Object.entries(me.sight!)) {
          const d = lane.kind === 'steel' ? lane.distance : lane.bricks > 0 ? lane.brickDistance : null
          if (d == null || direction !== me.direction) continue // other directions start from the turn's snap
          const expected = lane.kind === 'steel' && lane.bricks === 0 ? '@' : '#'
          // The pixel just past the reported distance, on the lane's centre line, is the obstacle;
          // the pixel just before it is not.
          const point = (offset: number) => {
            switch (direction) {
              case 'up': return [me.x + 7.5, me.y - offset]
              case 'down': return [me.x + 7.5, me.y + 16 + offset]
              case 'left': return [me.x - offset, me.y + 7.5]
              default: return [me.x + 16 + offset, me.y + 7.5]
            }
          }
          const [bx, by] = point(d + 0.5)
          const [ax, ay] = point(d - 0.5)
          if (at(obs, bx, by) === undefined) continue
          // The 3-px lane may meet the obstacle off the centre line; only check centred hits.
          if (at(obs, bx, by) === expected) {
            if (d >= 1) expect(at(obs, ax, ay)).not.toBe(expected)
            checked += 1
          }
        }
      }
      const moves = ['up', 'left', 'right', 'down', 'stop'] as const
      obs = env.step([{ move: moves[i % 5], fire: false }]).observation
    }
    expect(checked).toBeGreaterThan(5)
  })

  it('counts down to reappearing and scans from the start position while destroyed', () => {
    const env = new BattleCityEnv()
    let obs = env.reset({ stage: '1', seed: 1, ticksPerStep: 6 }).observation
    let seen: number[] = []
    for (let i = 0; i < 2000 && obs.status === 'playing'; i += 1) {
      obs = env.step([{ move: 'stop' }]).observation
      const spawn = obs.players[0].spawn
      if (spawn != null && obs.players[0].state === 'respawning') {
        expect(Object.keys(spawn.sight).sort()).toEqual(['down', 'left', 'right', 'up'])
        if (spawn.reappearIn != null) seen.push(spawn.reappearIn)
      } else if (seen.length > 0) {
        break
      }
    }
    expect(seen.length).toBeGreaterThan(1)
    for (let k = 1; k < seen.length; k += 1) expect(seen[k]).toBeLessThan(seen[k - 1])
  })

  it('reports enemy aim, incoming bullets and bullet speed consistently', () => {
    const env = new BattleCityEnv()
    let obs = env.reset({ stage: '1', seed: 2, ticksPerStep: 6 }).observation
    let threatsSeen = 0
    for (let i = 0; i < 400 && obs.status === 'playing'; i += 1) {
      obs = env.step([{ move: 'stop' }]).observation
      for (const bullet of obs.bullets) expect(bullet.speed).toBeGreaterThan(0)
      for (const bot of obs.tanks.filter((t) => t.side === 'bot')) {
        expect(bot.aim).toBeDefined()
        if (bot.aim!.kind === 'player') expect(bot.aim!.tankId).toBe(P1(obs)?.id)
      }
      const me = obs.tanks.find((t) => t.player === 0)
      for (const threat of me?.threats ?? []) {
        const bullet = obs.bullets.find((b) => b.id === threat.bulletId)
        expect(bullet?.side).toBe('bot')
        expect(threat.ticks).toBeGreaterThanOrEqual(0)
        // Dodges run sideways to the bullet: left/right for a vertical bullet, up/down for a horizontal one.
        const sideways = ['up', 'down'].includes(bullet!.direction) ? ['left', 'right'] : ['up', 'down']
        expect(threat.dodges.map((d) => d.direction).sort()).toEqual(sideways)
        if (threat.canShootDown) expect(threat.lineUp).toBe(true)
        if (threat.cancelledBy != null) {
          const mine = obs.bullets.find((b) => b.id === threat.cancelledBy)
          expect(mine?.side).toBe('player')
        }
        for (const d of threat.dodges) {
          for (const id of d.intoLineOf) expect(obs.tanks.find((t) => t.id === id)?.side).toBe('bot')
        }
        threatsSeen += 1
      }
      if (me == null) expect(obs.players[0].spawn).toMatchObject({ x: 64, y: 192 })
      else expect(obs.players[0].spawn).toBeUndefined()
    }
    expect(threatsSeen).toBeGreaterThan(0)
  })

  it('lists the enemies still to come, in the order they enter', () => {
    const env = new BattleCityEnv()
    let obs = env.reset({ stage: '2', seed: 0, ticksPerStep: 30, text: false }).observation
    // Stage 2 sends 2 armor, then 4 fast, then 14 basic (stage-2.json); the first is already on the field.
    const order = ['armor', 'armor', ...Array(4).fill('fast'), ...Array(14).fill('basic')]
    expect(obs.nextBots).toEqual(order.slice(20 - obs.remainingBots))
    const seen: string[] = obs.tanks.filter((t) => t.side === 'bot').map((t) => t.level)
    const ids = new Set(obs.tanks.filter((t) => t.side === 'bot').map((t) => t.id))
    for (let i = 0; i < 40 && obs.status === 'playing'; i += 1) {
      const before = obs.nextBots
      obs = env.step([{ move: 'stop' }]).observation
      expect(obs.nextBots).toHaveLength(obs.remainingBots)
      expect(before.slice(before.length - obs.nextBots.length)).toEqual(obs.nextBots)
      for (const t of obs.tanks) {
        if (t.side === 'bot' && !ids.has(t.id)) {
          ids.add(t.id)
          seen.push(t.level)
        }
      }
    }
    expect(seen).toEqual(order.slice(0, seen.length))
  })

  // The LLM prompt's WHERE TO SHOOT FROM: following a spot as told must give the engine's own clear shot.
  it('shot spots: drive there, turn, and the first hit is that enemy', () => {
    let checked = 0
    for (let seed = 1; seed <= 12; seed += 1) {
      const env = new BattleCityEnv()
      let obs = env.reset({ stage: String(1 + (seed % 6)), seed, ticksPerStep: 1, text: false }).observation
      const scene = env.scene as any // eslint-disable-line @typescript-eslint/no-explicit-any
      const plan = scriptedAction(seed)
      for (let i = 0; i < 1500 && obs.status === 'playing' && !(P1(obs)?.shots ?? []).some((s) => s.distance > 8); i += 1) {
        obs = env.step([i % 120 < 60 ? plan : { move: 'stop' }]).observation
      }
      if (P1(obs) == null || obs.status !== 'playing') continue
      // Freeze the enemies so the target stays put, then look again.
      for (const t of scene.tanks) if (t.side === 'bot') t.frozenTimeout = 1e9
      obs = env.step([{ move: 'stop' }]).observation
      const spot = P1(obs).shots!.find((s) => s.distance > 8)
      if (spot == null) continue
      const axis = spot.drive === 'up' || spot.drive === 'down' ? 'y' : 'x'
      const goal = spot[axis]
      let ticks = 0
      while (Math.abs(P1(obs)[axis] - goal) >= 4 && ticks < spot.ticks + 2) {
        obs = env.step([{ move: spot.drive }]).observation
        ticks += 1
      }
      obs = env.step([{ move: 'stop', face: spot.face }]).observation
      ticks += 1
      const me = P1(obs)
      expect([me.x, me.y, me.direction]).toEqual([spot.x, spot.y, spot.face])
      expect(ticks).toBeLessThanOrEqual(spot.ticks)
      expect(me.sight![spot.face]).toMatchObject({ kind: 'bot', tankId: spot.tankId, bricks: 0 })
      expect(Math.abs(me.sight![spot.face].distance - spot.shot)).toBeLessThan(0.01)
      checked += 1
    }
    expect(checked).toBeGreaterThanOrEqual(8)
  })

  it('drive distance: stops within half a tick of the target, also after a turn and across null actions', () => {
    const halfTick = 0.75 / 2 // a player drives 0.75 px per tick
    const start = () => {
      const env = new BattleCityEnv()
      return { env, me: P1(env.reset({ stage: '1', seed: 1, ticksPerStep: 30, text: false }).observation) }
    }
    // Straight ahead (P1 starts facing up): 6.4 px, then it stands still, still facing up.
    let { env, me } = start()
    let obs = env.step([{ move: 'up', distance: 6.4 }]).observation
    expect(Math.abs(me.y - P1(obs).y - 6.4)).toBeLessThanOrEqual(halfTick)
    expect([P1(obs).direction, P1(obs).moving]).toEqual(['up', false])
    // A turn first: the 90-degree snap only moves the tank sideways, so the distance is still exact.
    ;({ env, me } = start())
    obs = env.step([{ move: 'left', distance: 12 }]).observation
    expect(Math.abs(me.x - P1(obs).x - 12)).toBeLessThanOrEqual(halfTick)
    expect(P1(obs).direction).toBe('left')
    // Longer than the step: it keeps going through null actions (real time) until it gets there.
    ;({ env, me } = start())
    obs = env.step([{ move: 'up', distance: 40 }], 20).observation
    expect(me.y - P1(obs).y).toBeCloseTo(15, 5)
    obs = env.step([null], 60).observation
    expect(Math.abs(me.y - P1(obs).y - 40)).toBeLessThanOrEqual(halfTick)
    // A new action replaces the goal: plain 'up' drives on past 40 px.
    ;({ env, me } = start())
    env.step([{ move: 'up', distance: 40 }], 10)
    obs = env.step([{ move: 'up' }], 60).observation
    expect(me.y - P1(obs).y).toBeCloseTo(52.5, 5)
    // How the ticks are split into steps doesn't change anything.
    const a = start().env
    const b = start().env
    a.step([{ move: 'left', distance: 9, fire: true }], 40)
    b.step([{ move: 'left', distance: 9, fire: true }], 1)
    for (let i = 0; i < 39; i += 1) b.step([null], 1)
    expect(P1(b.step([null], 1).observation)).toEqual(P1(a.step([null], 1).observation))
    expect(() => start().env.step([{ move: 'up', distance: 0 }])).toThrow(/distance must be a positive number/)
    expect(() => start().env.step([{ move: 'up', distance: 'far' as unknown as number }])).toThrow(/distance/)
  })

  // Drive, then turn: the turn comes when the drive ends (reached or blocked), and the gun fires only after it.
  it('drive then face: turns when the drive ends and fires only the new way', () => {
    const halfTick = (0.045 * (1000 / 60)) / 2
    const start = () => {
      const env = new BattleCityEnv()
      return { env, me: P1(env.reset({ stage: '1', seed: 1, ticksPerStep: 30, text: false }).observation) }
    }
    // P1 starts at col 8 facing up; drive left 16 px (onto the grid), then face up and fire.
    let { env, me } = start()
    let result = env.step([{ move: 'left', distance: 16, face: 'up', fire: true }])
    let obs = result.observation
    expect(Math.abs(me.x - P1(obs).x - 16)).toBeLessThanOrEqual(halfTick)
    expect(P1(obs).direction).toBe('up')
    expect(result.info.events[0].shots).toBe(1)
    // Frame by frame: the way the tank faced on each frame it fired (its bullet may hit the brick
    // right in front within that same frame, so the shot is read from the events, not the bullets).
    const firedFacing = (action: PlayerAction) => {
      const one = new BattleCityEnv()
      one.reset({ stage: '1', seed: 1, ticksPerStep: 1, text: false })
      const facing: string[] = []
      let r = one.step([action])
      for (let i = 0; i < 40; i += 1) {
        if (r.info.events[0].shots > 0) facing.push(P1(r.observation).direction)
        r = one.step([null])
      }
      return facing
    }
    expect(firedFacing({ move: 'left', distance: 16, face: 'up', fire: true })).toEqual(['up'])
    expect(firedFacing({ move: 'left', distance: 16, fire: true })[0]).toBe('left')
    // Ending off the grid, the turn snaps the tank onto it, as every 90-degree turn does: 12 px -> 8 px.
    ;({ env, me } = start())
    obs = env.step([{ move: 'left', distance: 12, face: 'up' }]).observation
    expect([me.x - P1(obs).x, P1(obs).direction]).toEqual([8, 'up'])
    // Blocked before the distance: the turn still comes. Driving down from the start is blocked at once
    // by the map edge, so it turns right after 2 ticks without moving.
    ;({ env, me } = start())
    obs = env.step([{ move: 'down', distance: 20, face: 'right' }]).observation
    expect([P1(obs).x, P1(obs).y, P1(obs).direction]).toEqual([me.x, me.y, 'right'])
    // Already facing the turn's way: no tap (that would drive a step), the tank just stops.
    ;({ env, me } = start())
    obs = env.step([{ move: 'up', distance: 6.4, face: 'up' }]).observation
    expect(Math.abs(me.y - P1(obs).y - 6.4)).toBeLessThanOrEqual(halfTick)
    expect([P1(obs).direction, P1(obs).moving]).toEqual(['up', false])
    // One tick at a time gives exactly the same game.
    const a = start().env
    const b = start().env
    a.step([{ move: 'left', distance: 16, face: 'up', fire: true }], 40)
    b.step([{ move: 'left', distance: 16, face: 'up', fire: true }], 1)
    for (let i = 0; i < 39; i += 1) b.step([null], 1)
    expect(P1(b.step([null], 1).observation)).toEqual(P1(a.step([null], 1).observation))
    expect(() => start().env.step([{ move: 'left', distance: 8, face: 'sideways' as never }])).toThrow(/unknown face/)
  })

  // The LLM prompt's power-up routes: following one as told must take the power-up.
  it('pickup routes: following the route takes the power-up', () => {
    type Scene = any // eslint-disable-line @typescript-eslint/no-explicit-any
    /** A fresh stage-1 game with P1 placed at (x, y) facing right, the enemies frozen, and a star at (px, py). */
    const setUp = (seed: number, x: number, y: number, px: number, py: number) => {
      const env = new BattleCityEnv()
      env.reset({ stage: '1', seed, ticksPerStep: 1, text: false })
      const scene = env.scene as Scene
      const tank = scene.players[0].tank
      Object.assign(tank, { x, rx: x, y, ry: y, direction: 'right', helmetDuration: 0 })
      scene.powerUps.length = 0
      scene.powerUps.push(new PowerUp('star', px, py))
      const freeze = () => {
        for (const t of scene.tanks) if (t.side === 'bot') t.frozenTimeout = 1e9
      }
      freeze()
      return { env, freeze, obs: env.step([{ move: 'stop' }]).observation }
    }
    /**
     * Follow the route as the prompt tells it (cells to one decimal: drives that end on the grid rounded,
     * the last one rounded up with a pixel to spare); returns the ticks used, or null if the power-up
     * wasn't taken.
     */
    const follow = (env: BattleCityEnv, freeze: () => void, route: { legs: { direction: string; distance: number }[] }) => {
      let ticks = 0
      for (const [i, leg] of route.legs.entries()) {
        const tenths = i === route.legs.length - 1 ? Math.ceil(((leg.distance + 1) / 8) * 10 - 1e-9) : Math.round((leg.distance / 8) * 10)
        let obs = env.step([{ move: leg.direction as 'up', distance: (tenths / 10) * 8 }]).observation
        ticks += 1
        for (let j = 0; j < 400 && obs.powerUps.length > 0 && (j < 2 || P1(obs).moving); j += 1) {
          freeze()
          obs = env.step([null]).observation
          ticks += 1
        }
        if (obs.powerUps.length === 0) return ticks
      }
      return null
    }

    // Game 1 of the first series (2026-11-01): a star half over the brick column at cols 14-15, the tank
    // lined up with the star's listed col 15. Driving up is blocked; the route goes one col right first.
    {
      const { env, freeze, obs } = setUp(1, 120, 168, 120, 152)
      const route = P1(obs).pickups!.find((r) => r.x === 120 && r.y === 152)!
      expect(route.legs.map((l) => l.direction)).toEqual(['right', 'up'])
      expect(route.legs[0].distance).toBe(8)
      const score = obs.players[0].score
      expect(follow(env, freeze, route)).not.toBeNull()
      expect(env.step([null]).observation.players[0].score - score).toBe(500)
    }

    // Anywhere on the map: a random spot where the game itself would place a power-up, and the tank at a
    // random open grid spot facing a random way, sometimes a few px off the grid along its facing. No
    // enemies and no ice, since routes count neither tanks nor sliding on ice. A route is given exactly
    // when a flood fill over the AI's grid says the power-up can be reached by driving, and following it
    // takes the power-up.
    const directions = ['up', 'down', 'left', 'right'] as const
    let routed = 0
    let taken = 0
    let longest = 0
    for (let seed = 1; seed <= 70; seed += 1) {
      const stage = String(1 + ((seed * 13) % STAGE_COUNT))
      const env = new BattleCityEnv()
      env.reset({ stage, seed, ticksPerStep: 1, text: false })
      const scene = env.scene as Scene
      scene.botFlickers.length = 0
      scene.botSpawnTimer = 1e12
      scene.map.snows.fill(false)
      const random = mulberry(seed)
      const powerUpSpots = validPowerUpPositions(scene.map)
      const spot = powerUpSpots[Math.floor(random() * powerUpSpots.length)]
      const tank = scene.players[0].tank
      const free = (x: number, y: number) =>
        x >= 0 && y >= 0 && x <= 192 && y <= 192 &&
        !scene.map.collideBrick({ x, y, width: 16, height: 16 }, -0.01) &&
        !scene.map.collideSteel({ x, y, width: 16, height: 16 }, -0.01) &&
        !scene.map.collideRiver({ x, y, width: 16, height: 16 }, -0.01) &&
        !(x < scene.map.eagle.x + 16 && x + 16 > scene.map.eagle.x && y < scene.map.eagle.y + 16 && y + 16 > scene.map.eagle.y) &&
        !(x <= spot.x + 12 && x + 16 >= spot.x + 4 && y <= spot.y + 12 && y + 16 >= spot.y + 4)
      let x = 0
      let y = 0
      do {
        x = 8 * Math.floor(random() * 25)
        y = 8 * Math.floor(random() * 25)
      } while (!free(x, y))
      const direction = directions[Math.floor(random() * 4)]
      const off = Math.floor(random() * 8) - 3 // -3..4 px along the facing axis
      if (direction === 'up' || direction === 'down') {
        if (free(x, y + off)) y += off
      } else if (free(x + off, y)) x += off
      Object.assign(tank, { x, rx: x, y, ry: y, direction, helmetDuration: 0 })
      scene.powerUps.length = 0
      scene.powerUps.push(new PowerUp('star', spot.x, spot.y))
      const obs = env.step([null]).observation
      expect(obs.tanks.filter((t) => t.side === 'bot')).toEqual([])
      const route = P1(obs).pickups?.find((r) => r.x === spot.x && r.y === spot.y)
      const eagle = scene.map.eagle
      const open = spots.buildSpots(scene.map).map((s) => {
        const at = spots.spotToTankPos(s.t)
        return s.canPass && !(at.x < eagle.x + 16 && at.x + 16 > eagle.x && at.y < eagle.y + 16 && at.y + 16 > eagle.y)
      })
      const region = new Set([spots.getTankSpot({ x: Math.round(x / 8) * 8, y: Math.round(y / 8) * 8 })])
      for (const u of region) {
        for (const next of spots.dirs) {
          const v = next(u)
          if (v != null && open[v]) region.add(v)
        }
      }
      const reachable = [...region].some((t) => {
        const at = spots.spotToTankPos(t)
        return at.x <= spot.x + 12 && at.x + 16 >= spot.x + 4 && at.y <= spot.y + 12 && at.y + 16 >= spot.y + 4
      })
      const where = `stage ${stage} seed ${seed}: tank at ${x},${y} facing ${direction}, star at ${spot.x},${spot.y}: ${JSON.stringify(route)}`
      expect(route != null, where).toBe(reachable)
      if (route == null) continue
      routed += 1
      longest = Math.max(longest, route.legs.length)
      const score = obs.players[0].score
      const used = follow(env, () => {}, route)
      expect(used, where).not.toBeNull()
      // Waiting for the tank to stop after each drive adds up to 2 ticks per drive.
      expect(used!, where).toBeLessThanOrEqual(route.ticks + 2 * route.legs.length)
      expect(env.step([null]).observation.players[0].score - score, where).toBe(500)
      taken += 1
    }
    expect(routed).toBeGreaterThanOrEqual(35) // 43 of the 70; the rest are walled off by brick, steel or water
    expect(taken).toBe(routed)
    expect(longest).toBeGreaterThanOrEqual(4)
  }, 30_000) // about 5 s alone, more while the heavy versus tests run alongside

  // DRIVING: where the engine says a drive enters an enemy's close line of fire, that enemy's own aim scan must
  // report the tank (and not 3 px before); and the free distance is where terrain, the eagle or the edge stops it.
  it('drive views agree with the enemies\' aim and with the terrain', () => {
    type Scene = any // eslint-disable-line @typescript-eslint/no-explicit-any
    const directions = ['up', 'down', 'left', 'right'] as const
    let lines = 0
    let frees = 0
    for (let seed = 1; seed <= 8; seed += 1) {
      const env = new BattleCityEnv()
      env.reset({ stage: String(1 + ((seed * 13) % STAGE_COUNT)), seed, ticksPerStep: 6, text: false })
      const scene = env.scene as Scene
      const map = scene.map
      const blocked = (r: { x: number; y: number }) => {
        const rect = { x: r.x, y: r.y, width: 16, height: 16 }
        const eagle = map.eagle && { x: map.eagle.x, y: map.eagle.y, width: 16, height: 16 }
        return rect.x < 0 || rect.y < 0 || rect.x > 192 || rect.y > 192 || map.collideBrick(rect, -0.01) ||
          map.collideSteel(rect, -0.01) || map.collideRiver(rect, -0.01) ||
          (eagle != null && rect.x < eagle.x + 16 - 0.01 && rect.x + 16 > eagle.x + 0.01 && rect.y < eagle.y + 16 - 0.01 && rect.y + 16 > eagle.y + 0.01)
      }
      for (let i = 0; i < 300; i += 1) {
        const result = env.step([scriptedAction(i)])
        if (result.terminated || result.truncated) break
        const tank = scene.players[0].tank
        const views = P1(result.observation)?.drives
        if (tank == null || !tank.alive || views == null) continue
        for (const direction of directions) {
          const view = views[direction]
          const turning = (direction === 'up' || direction === 'down') !== (tank.direction === 'up' || tank.direction === 'down')
          const from = turning ? { x: tank.rx, y: tank.ry } : { x: tank.x, y: tank.y }
          const axis = direction === 'up' || direction === 'down' ? 'y' : 'x'
          const sign = direction === 'up' || direction === 'left' ? -1 : 1
          const at = (s: number) => ({ ...from, [axis]: from[axis] + sign * s })
          const where = `seed ${seed} tick ${result.observation.tick} ${direction} from ${from.x},${from.y}: ${JSON.stringify(view)}`
          expect(blocked(at(view.free)), where).toBe(false)
          expect(blocked(at(view.free + 1)), where).toBe(true)
          frees += 1
          for (const line of view.lines) {
            const bot = scene.tanks.find((t: Scene) => t.tankId === line.tankId)
            const saved = { x: tank.x, y: tank.y }
            const aimedAtTank = (s: number) => {
              Object.assign(tank, at(s))
              const aim = enemyAim(map, scene.tanks, bot, 1000 / 60)
              Object.assign(tank, saved)
              return aim.kind === 'player' && aim.tankId === tank.tankId
            }
            expect(aimedAtTank(line.enter + 0.5), where).toBe(true)
            // Crossing the line from the side, the tank isn't in it just before. (Driving along it, toward the
            // enemy, the tank enters its close part from the far end, and the aim reaches further.)
            const across = (bot.direction === 'up' || bot.direction === 'down') !== (axis === 'y')
            if (across && line.enter >= 3) expect(aimedAtTank(line.enter - 3), where).toBe(false)
            lines += 1
          }
        }
      }
    }
    expect(frees).toBeGreaterThan(1000)
    expect(lines).toBeGreaterThan(50)
  })

  // WHERE TO SHOOT FROM prefers a spot whose drive enters no other enemy's close line of fire.
  it('shot spots avoid driving through another enemy\'s line of fire', () => {
    type Scene = any // eslint-disable-line @typescript-eslint/no-explicit-any
    const env = new BattleCityEnv()
    env.reset({ stage: '1', seed: 1, ticksPerStep: 30, text: false })
    const scene = env.scene as Scene
    while (scene.tanks.filter((t: Scene) => t.side === 'bot').length < 2) env.step([{ move: 'stop' }])
    for (const terrain of [scene.map.bricks, scene.map.steels, scene.map.rivers]) terrain.fill(false)
    scene.map.version += 1
    const me = scene.players[0].tank
    const [target, other] = scene.tanks.filter((t: Scene) => t.side === 'bot')
    Object.assign(me, { x: 96, y: 160, rx: 96, ry: 160, direction: 'up' })
    Object.assign(target, { x: 16, y: 104, rx: 16, ry: 104, direction: 'down', frozenTimeout: 0 })
    // The other enemy faces left along rows 16-17, across the quickest drive (up, to row 14).
    Object.assign(other, { x: 176, y: 128, rx: 176, ry: 128, direction: 'left', frozenTimeout: 1e9 })
    const spot = () => shotSpots(scene.map, [me, target, other], me, 1000 / 60).find((s) => s.tankId === target.tankId)!
    expect(spot()).toMatchObject({ drive: 'up', distance: 48, face: 'left', crosses: [] })
    other.frozenTimeout = 0
    expect(spot()).toMatchObject({ drive: 'left', distance: 72, face: 'up', crosses: [target.tankId] })
    const views = driveViews(scene.map, [me, target, other], me)
    expect(views.up.lines).toEqual([{ tankId: other.tankId, enter: 23 }]) // 160 - (134 + 3): its lane is 3 px tall
    expect(views.left.lines).toEqual([{ tankId: target.tankId, enter: 71 }])
  })

  // DANGER's duel advice: for an enemy facing the player, how long a shot it fires still hits the
  // player if the player shoots first (AimView.shootWindow) or steps out of its line (Dodge.window).
  // Checked against real duels: the enemy fires at frame k, the player either fires from the start (its
  // gun reloading for `ready` frames) or steps aside; k < window must kill the player, k = window not.
  it('duel windows match the engine: shooting first, and stepping out of the line', () => {
    type Scene = any // eslint-disable-line @typescript-eslint/no-explicit-any
    const stepMs = 1000 / 60
    const setup = (offset: number, gap: number, botLevel: string, myLevel: string, ready: number) => {
      const env = new BattleCityEnv()
      env.reset({ stage: '1', seed: 1, ticksPerStep: 1, text: false })
      const scene = env.scene as Scene
      while (!scene.tanks.some((t: Scene) => t.side === 'bot')) env.step([{ move: 'stop' }])
      for (const terrain of [scene.map.bricks, scene.map.steels, scene.map.rivers]) terrain.fill(false)
      scene.map.version += 1
      scene.botFreezeTicks = 1e9 // the timer power-up: no enemy moves or fires on its own
      const me = scene.players[0].tank
      const bot = scene.tanks.find((t: Scene) => t.side === 'bot')
      // Column 6, away from the eagle, so a missed bullet flies on into the bottom edge.
      Object.assign(me, { x: 48, y: 160, rx: 48, ry: 160, direction: 'up', helmetDuration: 0, level: myLevel, cooldown: ready * stepMs - 1 })
      Object.assign(bot, { x: 48 + offset, y: 144 - gap, rx: 48 + offset, ry: 144 - gap, direction: 'down', hp: 1, level: botLevel, cooldown: 0 })
      return { env, scene, me, bot, aim: enemyAim(scene.map, scene.tanks, bot, stepMs, scene.bullets) }
    }
    // True when the player dies: the enemy fires at frame k while the player keeps doing `action`.
    const dies = (args: Parameters<typeof setup>, k: number, action: PlayerAction) => {
      const { env, scene, me, bot } = setup(...args)
      for (let tick = 0; tick < 120; tick += 1) {
        if (tick === k && bot.alive) fireTank(bot, true, stepMs, scene.bullets, { play: () => {} } as never)
        env.step([action])
        if (!me.alive) return true
        if (tick > k && !scene.bullets.some((b: Scene) => b.side === 'bot')) return false
      }
      return false
    }
    const wrong: string[] = []
    const check = (what: string, args: Parameters<typeof setup>, window: number, action: PlayerAction) => {
      for (const k of new Set([0, Math.floor(window / 2), window - 1, window].filter((k) => k >= 0))) {
        if (dies(args, k, action) !== k < window) wrong.push(`${what} ${JSON.stringify(args)}: window ${window}, fired at ${k}`)
      }
    }
    let lined = 0
    for (const offset of [0, 3, 4, 8]) for (const gap of [2, 16, 48]) for (const botLevel of ['basic', 'power'])
      for (const myLevel of ['basic', 'fast']) for (const ready of [0, 6]) {
        const args: Parameters<typeof setup> = [offset, gap, botLevel, myLevel, ready]
        const { aim } = setup(...args)
        expect(aim.replyOffset).toBe(offset)
        if (offset <= 3 && aim.shootWindow === 0) lined += 1
        check('shoot', args, aim.shootWindow!, { move: 'stop', fire: true })
        for (const d of aim.dodges!) check(`move ${d.direction}`, args, d.window!, { move: d.direction })
      }
    expect(wrong).toEqual([])
    expect(lined).toBeGreaterThan(20) // exactly lined up, a ready gun always wins
    // Bullets that pass each other: the enemy's still hits after the player's destroys it.
    expect(setup(8, 16, 'basic', 'basic', 0).aim.shootWindow).toBe(9)
    // No window when the gun is busy with a bullet in flight, or the enemy needs more than one hit.
    const busy = setup(0, 16, 'basic', 'basic', 0)
    busy.env.step([{ move: 'stop', fire: true }])
    expect(enemyAim(busy.scene.map, busy.scene.tanks, busy.bot, stepMs, busy.scene.bullets).shootWindow).toBeNull()
    const armor = setup(0, 16, 'armor', 'basic', 0)
    armor.bot.hp = 4
    expect(enemyAim(armor.scene.map, armor.scene.tanks, armor.bot, stepMs, armor.scene.bullets).shootWindow).toBeNull()
  }, 120000)

  it('validates the action list', () => {
    const env = new BattleCityEnv()
    expect(() => env.step([])).toThrow(/reset/)
    env.reset({ players: ['agent', 'autopilot'] })
    expect(() => env.step([])).toThrow(/expected 1 action/)
    expect(() => env.step([{ move: 'jump' as never }])).toThrow(/unknown move/)
  })

  it('is deterministic: same seed and actions give byte-identical results', () => {
    expect(playHash(7, 400)).toBe(playHash(7, 400))
    expect(playHash(7, 400)).not.toBe(playHash(8, 400))
  })

  it('stepping one tick at a time gives exactly the same game as step()', () => {
    // Tank and bullet ids are module-wide, so the two runs go one after the other, not interleaved.
    const whole = new BattleCityEnv()
    const expected = [JSON.stringify(whole.reset({ seed: 3 }))]
    for (let i = 0; i < 150; i += 1) {
      const result = whole.step([scriptedAction(i)])
      expected.push(JSON.stringify(result))
      if (result.terminated || result.truncated) break
    }
    const byTick = new BattleCityEnv()
    expect(JSON.stringify(byTick.reset({ seed: 3 }))).toBe(expected[0])
    for (let i = 1; i < expected.length; i += 1) {
      byTick.beginStep([scriptedAction(i - 1)])
      let ticks = 1
      while (!byTick.advance()) ticks += 1
      expect(byTick.scene).not.toBeNull()
      const result = byTick.finishStep()
      expect(JSON.stringify(result)).toBe(expected[i])
      expect(ticks).toBe(result.info.ticks)
    }
    expect(() => byTick.advance()).toThrow(/beginStep/)
  })

  it('a null action keeps the keys held, and ticks sets the step length', () => {
    const env = new BattleCityEnv()
    env.reset({ seed: 1, ticksPerStep: 4 })
    env.step([{ move: 'up' }])
    const kept = env.step([null], 8)
    expect(kept.info.ticks).toBe(8)
    expect(P1(kept.observation).y).toBe(192 - 12 * 0.75) // still driving up: 4 + 8 ticks
    expect(() => env.step([null], 0)).toThrow(/positive integer/)
  })

  it('reports whether each tank moved during the last tick, not whether a key is held', () => {
    const env = new BattleCityEnv()
    env.reset({ seed: 1, ticksPerStep: 4, text: false })
    expect(P1(env.step([{ move: 'up' }]).observation).moving).toBe(true)
    expect(P1(env.step([{ move: 'stop' }]).observation).moving).toBe(false)
    const x = P1(env.step([{ move: 'left' }], 120).observation).x // driven to the map edge...
    const blocked = P1(env.step([{ move: 'left' }]).observation)
    expect(blocked.x).toBe(x)
    expect(blocked.moving).toBe(false) // ...still pressing left, but not moving
  })

  it('splitting a held action into keep-key steps gives the same game as one long step', () => {
    // Tank and bullet ids are module-wide, so the two runs go one after the other.
    const plan: [PlayerAction, number][] = [[{ move: 'up', fire: true }, 30], [{ move: 'left' }, 25], [{ move: 'stop', face: 'up', fire: true }, 40]]
    const whole = new BattleCityEnv()
    whole.reset({ seed: 6 })
    let expected = ''
    for (const [action, ticks] of plan) expected = JSON.stringify(whole.step([action], ticks).observation)
    const split = new BattleCityEnv()
    split.reset({ seed: 6 })
    let actual = ''
    for (const [action, ticks] of plan) {
      split.step([action], 1)
      for (let left = ticks - 1; left > 0; left -= 7) actual = JSON.stringify(split.step([null], Math.min(7, left)).observation)
    }
    expect(actual).toBe(expected)
  })

  // The LLM prompt states these team rules, so they are pinned here against the engine.
  it('teammate fire: a shield blocks it, otherwise it freezes the tank for 1 s, which can still turn and fire', () => {
    const env = new BattleCityEnv()
    env.reset({ seed: 1, players: ['agent', 'agent'], ticksPerStep: 1, text: false })
    const scene = env.scene as any // eslint-disable-line @typescript-eslint/no-explicit-any
    const p2 = scene.players[1].tank
    // Put P2 straight above P1 (rows 20-21, col 8), in the line of fire of P1, which faces up.
    p2.x = p2.rx = 64
    p2.y = p2.ry = 160
    const P2 = (o: Observation) => o.tanks.find((t) => t.player === 1)!
    env.step([{ fire: true }, null], 1)
    let obs = env.step([{ fire: false }, null], 15).observation
    expect(P2(obs).helmet).toBeGreaterThan(0) // the spawn shield is still up...
    expect(P2(obs).frozen).toBe(0) // ...and it blocked the bullet
    expect(obs.bullets).toHaveLength(0)

    obs = env.step([null, null], 150).observation
    expect(P2(obs).helmet).toBe(0)
    env.step([{ fire: true }, null], 1)
    obs = env.step([{ fire: false }, null], 15).observation
    expect(P2(obs).frozen).toBeGreaterThan(700)
    expect(P2(obs).frozen).toBeLessThanOrEqual(1000)

    const y = P2(obs).y
    obs = env.step([null, { move: 'up' }], 10).observation
    expect(P2(obs).y).toBe(y) // frozen: can't drive
    obs = env.step([null, { move: 'left' }], 1).observation
    expect(P2(obs).direction).toBe('left') // but can turn
    const fired = env.step([null, { move: 'stop', fire: true }], 2)
    expect(fired.info.events[1].shots).toBe(1) // and fire
    obs = env.step([null, { move: 'left' }], 60).observation
    expect(P2(obs).frozen).toBe(0)
    expect(P2(obs).x).toBeLessThan(64) // free again after about 1 s
  })

  it('a player out of lives takes a spare life from its teammate by pressing fire', () => {
    const env = new BattleCityEnv()
    env.reset({ seed: 1, players: ['agent', 'agent'], ticksPerStep: 1, text: false })
    const scene = env.scene as any // eslint-disable-line @typescript-eslint/no-explicit-any
    scene.players[0].state.lives = 0
    scene.killPlayer(scene.players[0])
    let obs = env.step([null, null], 5).observation
    const spare = obs.players[1].lives
    expect(obs.players[0].lives).toBe(0)
    expect(obs.status).toBe('playing') // the team plays on while P2 is alive
    obs = env.step([{ fire: false }, null], 120).observation
    expect(obs.players[1].lives).toBe(spare) // nothing happens without pressing fire
    expect(P1(obs)).toBeUndefined()
    obs = env.step([{ fire: true }, null], 1).observation
    expect(obs.players[1].lives).toBe(spare - 1)
    expect(obs.players[0].state).toBe('spawning')
    obs = env.step([null, null], 60).observation
    expect([P1(obs)?.x, P1(obs)?.y]).toEqual([64, 192])
  })

  it('never hands an idle agent to the autopilot', () => {
    const env = new BattleCityEnv()
    env.reset({ seed: 1, players: ['agent', 'autopilot'], ticksPerStep: 60 })
    const start = env.step([{ move: 'stop' }]).observation
    let obs = start
    for (let i = 0; i < 10 && obs.status === 'playing'; i += 1) {
      obs = env.step([{ move: 'stop' }]).observation
    }
    // 11 s idle is past both takeover delays (2 s and 5 s) of the game's own autopilot.
    expect(obs.players[0].pilot).toBe('agent')
    const p1 = obs.tanks.find((t) => t.player === 0)
    if (p1 != null) expect(p1.intent?.move ?? null).toBeNull()
    const p2Start = start.tanks.find((t) => t.player === 1)!
    const p2 = obs.tanks.find((t) => t.player === 1)
    if (p2 != null) expect([p2.x, p2.y]).not.toEqual([p2Start.x, p2Start.y])
  })

  it('ends the episode with a result, and refuses steps afterwards', () => {
    const env = new BattleCityEnv()
    env.reset({ stage: '1', seed: 1, players: ['autopilot'], ticksPerStep: 600 })
    let result = env.step([])
    while (!result.terminated && !result.truncated) result = env.step([])
    expect(result.terminated).toBe(true)
    expect(['won', 'eagle', 'dead']).toContain(result.info.result)
    expect(result.observation.status).not.toBe('playing')
    expect(() => env.step([])).toThrow(/episode is over/)
  })

  it('truncates at maxTicks', () => {
    const env = new BattleCityEnv()
    const first = env.reset({ seed: 1, maxTicks: 100, ticksPerStep: 30 }).observation
    let result = env.step([{ move: 'stop' }])
    while (!result.truncated) result = env.step([{ move: 'stop' }])
    expect(first.tick).toBeLessThan(100)
    expect(result.observation.tick).toBe(100)
    expect(result.info.result).toBe('timeout')
    expect(result.terminated).toBe(false)
  })

  it('reports kills, score and reward for agent players only', () => {
    const env = new BattleCityEnv()
    env.reset({ stage: '1', seed: 3, players: ['autopilot', 'autopilot'], ticksPerStep: 600 })
    let kills = 0
    let score = 0
    let rewards = 0
    for (let result = env.step([]); ; result = env.step([])) {
      for (const e of result.info.events) {
        kills += Object.values(e.kills).reduce((a, b) => a + b, 0)
        score += e.score
      }
      rewards += result.reward
      if (result.terminated || result.truncated) {
        const final = result.observation.players.reduce((a, p) => a + p.score, 0)
        expect(score).toBe(final)
        break
      }
    }
    expect(kills).toBeGreaterThan(0)
    expect(rewards).toBe(0) // no agent players, so no reward
  })
})

describe('v1.3 facts', () => {
  type Scene = any // eslint-disable-line @typescript-eslint/no-explicit-any
  const stepMs = 1000 / 60
  /** Stage 1 with the bots frozen by the timer and the chosen terrain cleared; ice everywhere or nowhere. */
  const cleared = (ice: boolean, clear: string[] = ['bricks', 'steels', 'rivers', 'forests']) => {
    const env = new BattleCityEnv()
    env.reset({ stage: '1', seed: 1, ticksPerStep: 1, text: false })
    const scene = env.scene as Scene
    while (!scene.tanks.some((t: Scene) => t.side === 'bot')) env.step([{ move: 'stop' }])
    for (const name of clear) scene.map[name].fill(false)
    scene.map.version += 1
    scene.map.snows.fill(ice)
    scene.botFreezeTicks = 1e9
    return { env, scene, me: scene.players[0].tank }
  }

  it('ice: a drive slides on about a cell, a short one goes about two, and then_face turns then slides the new way', () => {
    for (const facing of ['up', 'left']) for (const d of [2, 4, 8, 12, 16, 24, 40, 64]) {
      const { env, me } = cleared(true)
      Object.assign(me, { x: 96, y: 112, rx: 96, ry: 112, direction: facing, helmetDuration: 0, slide: 0 })
      expect(driveViews(env.scene!.map, env.scene!.tanks, me).up.ice).toBe(true)
      env.step([{ move: 'up', distance: d }])
      for (let i = 0; i < 150; i += 1) env.step([null])
      const moved = 112 - me.y
      expect(moved).toBeGreaterThanOrEqual(Math.max(d, ICE.minPx))
      // About the asked distance plus the overshoot, and never less than the minimum, to within a frame.
      expect([facing, d, Math.abs(moved - Math.max(ICE.minPx, d + ICE.overshootPx)) <= 1 ? 'ok' : moved]).toEqual([facing, d, 'ok'])
    }
    for (const d of [4, 8, 9, 10, 12, 16, 24, 40]) {
      const { env, me } = cleared(true)
      Object.assign(me, { x: 96, y: 112, rx: 96, ry: 112, direction: 'up', helmetDuration: 0, slide: 0 })
      env.step([{ move: 'up', distance: d, face: 'left' }])
      for (let i = 0; i < 90; i += 1) env.step([null])
      if (d > ICE.lockPx) {
        // It turns where it was told to stop, then slides on the new way.
        // (the turn snaps it onto the 8-px grid, as on any ground)
        expect([me.direction, me.y]).toEqual(['left', Math.round((112 - d) / 8) * 8])
        expect(Math.abs(96 - me.x - ICE.overshootPx)).toBeLessThanOrEqual(0.5)
      } else {
        // Still locked in its slide when the turn is due, so it doesn't turn.
        expect(me.direction).toBe('up')
      }
    }
    const { env, me } = cleared(false)
    Object.assign(me, { x: 96, y: 112, rx: 96, ry: 112, direction: 'up', helmetDuration: 0, slide: 0 })
    expect(driveViews(env.scene!.map, env.scene!.tanks, me).up.ice).toBe(false)
  }, 60_000)

  it('too close: a drive comes within CLOSE_GAP of an enemy where driveViews says', () => {
    let checked = 0
    for (const [bx, by] of [[96, 40], [80, 40], [120, 60], [60, 96], [140, 112], [96, 136]]) {
      for (const direction of ['up', 'down', 'left', 'right'] as const) {
        const { env, scene, me } = cleared(false)
        const bot = scene.tanks.find((t: Scene) => t.side === 'bot')
        for (const other of scene.tanks) if (other.side === 'bot' && other !== bot) other.alive = false
        Object.assign(me, { x: 96, y: 112, rx: 96, ry: 112, direction, helmetDuration: 0 })
        Object.assign(bot, { x: bx, y: by, rx: bx, ry: by, direction: 'down' })
        const view = driveViews(scene.map, scene.tanks, me)[direction]
        const near = view.near.find((n) => n.tankId === bot.tankId)
        const gap = () => Math.max(Math.max(bot.x - me.x, me.x - bot.x) - 16, Math.max(bot.y - me.y, me.y - bot.y) - 16, 0)
        // Drive the whole way, a frame at a time, and find where the gap first reaches CLOSE_GAP.
        let first: number | null = gap() <= CLOSE_GAP ? 0 : null
        const start = { x: me.x, y: me.y }
        for (let i = 0; i < 400 && first == null; i += 1) {
          env.step([{ move: direction }])
          if (gap() <= CLOSE_GAP + 1e-9) first = Math.abs(me.x - start.x) + Math.abs(me.y - start.y)
          if (Math.abs(me.x - start.x) + Math.abs(me.y - start.y) >= view.free - 0.01) break
        }
        if (near == null) expect(first).toBeNull()
        else {
          expect(first).not.toBeNull()
          // Within a frame of driving (0.75 px), after the first frame's grid snap when turning.
          expect(Math.abs(first! - near.enter)).toBeLessThanOrEqual(direction === 'up' ? 0.76 : 8.76)
        }
        checked += 1
      }
    }
    expect(checked).toBe(24)
  }, 60_000)

  it('guard post: a player tank there takes the bullets fired at the eagle from that side', () => {
    const fire = (wall: boolean, guard: boolean, side: 'top' | 'left' | 'right', offset: number) => {
      const { env, scene, me } = cleared(false, wall ? ['steels', 'rivers', 'forests'] : ['bricks', 'steels', 'rivers', 'forests'])
      if (wall) {
        // Keep only the eagle's wall, rebuilt the way the shovel rebuilds it.
        const e = scene.map.eagle
        scene.map.bricks.fill(false)
        scene.map.version += 1
        scene.map.shovelConvert('brick', [{ x: e.x, y: e.y, width: 16, height: 16 }])
      }
      const e = scene.map.eagle
      const bot = scene.tanks.find((t: Scene) => t.side === 'bot')
      for (const other of scene.tanks) if (other.side === 'bot' && other !== bot) other.alive = false
      const post = guardPosts(scene.map, me, stepMs).find((p) => p.side === side)!
      expect(post).toBeDefined()
      if (guard) Object.assign(me, { x: post.x, y: post.y, rx: post.x, ry: post.y, direction: post.face, helmetDuration: 60_000 })
      else Object.assign(me, { x: 0, y: 0, rx: 0, ry: 0, helmetDuration: 60_000 })
      const at = side === 'top' ? { x: e.x + offset, y: 40, direction: 'down' }
        : side === 'left' ? { x: 8, y: Math.min(e.y + offset, 192), direction: 'right' }
          : { x: 184, y: Math.min(e.y + offset, 192), direction: 'left' }
      Object.assign(bot, { ...at, rx: at.x, ry: at.y, hp: 1, level: 'power', cooldown: 0 })
      // Enough shots to break through the wall, if any.
      for (let tick = 0; tick < 600; tick += 1) {
        if (tick % 40 === 0 && bot.alive) {
          bot.cooldown = 0 // a timer-frozen bot doesn't reload on its own
          fireTank(bot, true, stepMs, scene.bullets, { play: () => {} } as never)
        }
        env.step([null])
        if (scene.map.eagleBroken) break
      }
      return { broken: scene.map.eagleBroken as boolean, post }
    }
    const wrong: string[] = []
    for (const wall of [false, true]) for (const side of ['top', 'left', 'right'] as const) for (const offset of [-8, -4, 0, 4, 8]) {
      // The shots do reach the eagle unguarded, and don't with a guard at the post.
      if (!fire(wall, false, side, offset).broken) wrong.push(`unguarded ${wall} ${side} ${offset}`)
      if (fire(wall, true, side, offset).broken) wrong.push(`guarded ${wall} ${side} ${offset}`)
    }
    expect(wrong).toEqual([])
    // With the wall gone the post is in the wall's place; with it there, just beyond it.
    expect([fire(false, true, 'top', 0).post.y, fire(true, true, 'top', 0).post.y]).toEqual([176, 168])
  }, 120_000)
})

describe('the limited-bullets rule (ammo)', () => {
  /** Hold fire, turning now and then, for a number of steps; return the shots fired and the last observation. */
  function holdFire(env: BattleCityEnv, steps: number, ticks?: number): { shots: number; obs: Observation } {
    let shots = 0
    let obs: Observation | null = null
    for (let i = 0; i < steps; i += 1) {
      const r = env.step([{ move: i % 20 < 2 ? 'left' : 'stop', fire: true }], ticks)
      shots += r.info.events[0].shots
      obs = r.observation
      if (r.terminated || r.truncated) break
    }
    return { shots, obs: obs! }
  }

  it('fires exactly the bullets given, then never again, and says how many are left', () => {
    const env = new BattleCityEnv()
    const start = env.reset({ stage: '1', seed: 6, ticksPerStep: 30, ammo: 5, text: false }).observation
    expect(start.players[0].bulletsLeft).toBe(5)
    const { shots, obs } = holdFire(env, 60)
    expect(shots).toBe(5)
    expect(obs.players[0].bulletsLeft).toBe(0)
    expect(P1(obs)?.fireReady ?? false).toBe(false)
    const free = new BattleCityEnv()
    free.reset({ stage: '1', seed: 6, ticksPerStep: 30, text: false })
    expect(holdFire(free, 60).shots, 'without the rule the same keys fire far more').toBeGreaterThan(20)
    expect(free.reset({ stage: '1', seed: 6, text: false }).observation.players[0].bulletsLeft).toBeUndefined()
  })

  it('a fresh press with no bullets left fires nothing, also the fire at the end of a drive', () => {
    // Two players, so the game goes on while P1 has none left and P2 still has its bullets.
    const env = new BattleCityEnv()
    env.reset({ stage: '1', seed: 6, ticksPerStep: 30, players: ['agent', 'agent'], ammo: 1, text: false })
    const still: PlayerAction = { move: 'stop' }
    const p1 = (action: PlayerAction) => env.step([action, still]).info.events[0].shots
    expect(p1({ move: 'stop', fire: true })).toBe(1)
    for (let i = 0; i < 6; i += 1) expect(p1({ move: 'stop', fire: true })).toBe(0)
    expect(p1({ move: 'stop', face: 'left', fire: true })).toBe(0)
    let late = 0
    for (let i = 0; i < 4; i += 1) late += p1({ move: 'up', distance: 8, face: 'right', fire: true })
    expect(late).toBe(0)
    const obs = env.step([still, still]).observation
    expect(obs.players.map((p) => p.bulletsLeft)).toEqual([0, 1])
  })

  it('is the same game however the ticks are split', () => {
    // Tank ids are module-wide counters, so play one game to the end before starting the other.
    const coarse = new BattleCityEnv()
    coarse.reset({ stage: '3', seed: 7, ticksPerStep: 30, ammo: 7, text: false })
    const a = holdFire(coarse, 40)
    const fine = new BattleCityEnv()
    fine.reset({ stage: '3', seed: 7, ticksPerStep: 30, ammo: 7, text: false })
    let shots = 0
    let obs: Observation | null = null
    let over = false
    for (let i = 0; i < 40 && !over; i += 1) {
      for (let t = 0; t < 30 && !over; t += 1) {
        const r = fine.step([t === 0 ? { move: i % 20 < 2 ? 'left' : 'stop', fire: true } : null], 1)
        shots += r.info.events[0].shots
        obs = r.observation
        over = r.terminated || r.truncated
      }
    }
    expect(obs!.tick).toBe(a.obs.tick)
    expect(shots).toBe(a.shots)
    expect(JSON.stringify(obs!.tanks.map((t) => [t.id, t.x, t.y]))).toBe(JSON.stringify(a.obs.tanks.map((t) => [t.id, t.x, t.y])))
    expect(obs!.players[0].bulletsLeft).toBe(a.obs.players[0].bulletsLeft)
  })

  it("ends the game once the last bullet has landed, not while it's flying", () => {
    const env = new BattleCityEnv()
    env.reset({ stage: '1', seed: 6, ticksPerStep: 1, ammo: 2, text: false })
    let shots = 0
    let result = null
    let frames = 0
    let lastShotAt = -1
    for (; frames < 4000 && result == null; frames += 1) {
      const r = env.step([{ move: 'stop', fire: true }])
      shots += r.info.events[0].shots
      if (r.info.events[0].shots > 0) lastShotAt = frames
      result = r.info.result
      if (result != null) expect(r.terminated).toBe(true)
    }
    expect(shots).toBe(2)
    expect(result).toBe('ammo')
    expect(frames - lastShotAt, 'the game waits for the last bullet to land').toBeGreaterThan(1)
    const free = new BattleCityEnv()
    free.reset({ stage: '1', seed: 6, ticksPerStep: 30, text: false })
    let freeResult = null
    for (let i = 0; i < 20 && freeResult == null; i += 1) freeResult = free.step([{ move: 'stop', fire: true }]).info.result
    expect(freeResult, 'without the rule nothing ends the game early').toBeNull()
  })

  it('is refused where it does not belong', () => {
    const env = new BattleCityEnv()
    expect(() => env.reset({ stage: '1', ammo: 0 })).toThrow()
    expect(() => env.reset({ stage: '1', ammo: 2.5 })).toThrow()
    expect(() => env.reset({ stage: '1', players: ['agent', 'agent'], versus: true, ammo: 5 })).toThrow()
    expect(() => env.reset({ stage: '1', fireOnce: true }), 'one bullet an action goes with the rule').toThrow()
  })

  it('with fireOnce, each action fires at most one bullet, however long it runs or how its ticks are split', () => {
    const once = new BattleCityEnv()
    once.reset({ stage: '1', seed: 6, ticksPerStep: 30, ammo: 30, fireOnce: true, text: false })
    // A long action that would fire many times with the held key fires once.
    expect(once.step([{ move: 'stop', fire: true }], 240).info.events[0].shots).toBe(1)
    // Each new action may fire again, and only once.
    for (let i = 0; i < 5; i += 1) expect(once.step([{ move: 'stop', fire: true }], 120).info.events[0].shots).toBe(1)
    // Null actions leave the keys as they are: still no second bullet for the last action.
    let later = 0
    for (let t = 0; t < 120; t += 1) later += once.step([null], 1).info.events[0].shots
    expect(later).toBe(0)
    // The fire at the end of a drive that turns is the action's one bullet.
    const drive = once.step([{ move: 'up', distance: 8, face: 'right', fire: true }], 240)
    expect(drive.info.events[0].shots).toBe(1)
    expect(drive.observation.players[0].bulletsLeft).toBe(30 - 7)
    const held = new BattleCityEnv()
    held.reset({ stage: '1', seed: 6, ticksPerStep: 30, ammo: 30, text: false })
    expect(held.step([{ move: 'stop', fire: true }], 240).info.events[0].shots, 'without fireOnce the held key fires again').toBeGreaterThan(1)
  })
})

// Two rules the original game doesn't have, each making a common habit wrong (rules.ts; prompts 1.2-still, 1.2-hurt).
describe('standing still costs a life and power-ups hurt (rules.ts)', () => {
  type Scene = any // eslint-disable-line @typescript-eslint/no-explicit-any
  const stepMs = 1000 / 60
  /**
   * Stage 1 with no terrain, every enemy frozen (the timer power-up's freeze: they neither move nor fire) and none to
   * come, P1 at (x, y) facing up without its shield: nothing but a rule, or a bullet the test fires, can destroy it.
   */
  const calm = (options: Record<string, unknown>, x = 48, y = 160) => {
    const env = new BattleCityEnv()
    env.reset({ stage: '1', seed: 1, ticksPerStep: 1, text: false, ...options })
    const scene = env.scene as Scene
    while (!scene.tanks.some((t: Scene) => t.side === 'bot')) env.step([{ move: 'stop' }])
    for (const terrain of [scene.map.bricks, scene.map.steels, scene.map.rivers]) terrain.fill(false)
    scene.map.version += 1
    scene.botFreezeTicks = 1e9
    scene.botFlickers.length = 0
    scene.botSpawnTimer = 1e12
    const me = scene.players[0].tank
    Object.assign(me, { x, y, rx: x, ry: y, direction: 'up', helmetDuration: 0 })
    // One frame for the move there to count as moving, so the standing-still count starts at 0 here.
    env.step([{ move: 'stop' }])
    return { env, scene, me, bot: scene.tanks.find((t: Scene) => t.side === 'bot') }
  }
  /** Step one frame at a time with `action` until P1 is destroyed: the frame it went, its events, and the frames until it
   * is back on the field with the lives it then has. */
  const untilDestroyed = (env: BattleCityEnv, action: () => PlayerAction | null, limit = 1000) => {
    for (let frame = 1; frame <= limit; frame += 1) {
      const r = env.step([action()])
      if (r.info.events[0].deaths > 0) {
        let back = 0
        let obs = r.observation
        while (obs.players[0].state !== 'alive' && back < 1000) {
          obs = env.step([{ move: 'stop' }]).observation
          back += 1
        }
        return { frame, events: r.info.events[0], back, lives: obs.players[0].lives, at: [P1(obs).x, P1(obs).y], obs: r.observation }
      }
    }
    return null
  }

  it('a tank that stays put goes in the frame it reaches the limit, even with a shield, and comes back as after a hit', () => {
    const { env, me } = calm({ stillLimit: 180 })
    const before = env.step([{ move: 'stop' }]).observation
    expect(before.stillLimit).toBe(180)
    expect(before.players[0].stillFrames).toBe(1)
    me.helmetDuration = 1e9 // a shield the whole time
    const lives = before.players[0].lives
    const still = untilDestroyed(env, () => ({ move: 'stop' }))!
    expect(still.frame, 'the 180th frame standing, counting the one above').toBe(179)
    expect(still.events).toMatchObject({ deaths: 1, stillDeaths: 1 })
    expect(still.obs.players[0].stillFrames).toBe(0)
    expect(still.lives).toBe(lives - 1)
    expect(still.at).toEqual([64, 192])
    // The same tank destroyed by an enemy bullet, without the rule: the same wait to come back, the same life used.
    const shot = calm({})
    Object.assign(shot.bot, { x: 48, y: 64, rx: 48, ry: 64, direction: 'down', hp: 1, cooldown: 0 })
    fireTank(shot.bot, true, stepMs, shot.scene.bullets, { play: () => {} } as never)
    const hit = untilDestroyed(shot.env, () => ({ move: 'stop' }))!
    expect(hit.events.stillDeaths, 'no rule, no rule count').toBeUndefined()
    expect([hit.back, hit.lives, hit.at]).toEqual([still.back, still.lives, still.at])
  })

  it('only driving or sliding counts as moving: turning on the spot or pressing into a wall does not', () => {
    const faces = ['left', 'up', 'right', 'down'] as const
    // Turning every frame, a 90-degree turn each time. A drive of 3 px first leaves the tank off the 8-px grid, so the
    // first turn's snap shifts it: still a frame standing.
    const turning = calm({ stillLimit: 180 })
    const drove = turning.env.step([{ move: 'up', distance: 3 }], 10).observation
    const counted = drove.players[0].stillFrames!
    expect(counted, 'the frames after the drive').toBeGreaterThan(0)
    const snapped = turning.env.step([{ move: 'stop', face: 'left' }]).observation
    expect(P1(snapped).y, 'the snap moved it').not.toBe(P1(drove).y)
    expect(snapped.players[0].stillFrames).toBe(counted + 1)
    let k = 1
    expect(untilDestroyed(turning.env, () => ({ move: 'stop', face: faces[k++ % 4] }))!.frame).toBe(180 - counted - 1)
    // Pressing down against the bottom edge: the first frame turns, then the tank is blocked.
    const wall = calm({ stillLimit: 180 }, 48, 192)
    expect(untilDestroyed(wall.env, () => ({ move: 'down' }))!.frame).toBe(180)
    // Driving a little every 170 frames: never destroyed in 1,200 frames.
    const driving = calm({ stillLimit: 180 })
    let f = 0
    expect(untilDestroyed(driving.env, () => (f++ % 170 === 0 ? { move: f % 340 === 1 ? 'up' : 'down', distance: 2 } : null), 1200)).toBeNull()
    // On ice the tank slides on after its key is let go: those frames are moving too, and the count starts after them.
    const ice = calm({ stillLimit: 180 })
    ice.scene.map.snows.fill(true)
    let obs = ice.env.step([{ move: 'up' }], 10).observation
    let sliding = 0
    for (let i = 0; i < 40; i += 1) {
      const y = P1(obs).y
      obs = ice.env.step([{ move: 'stop' }]).observation
      if (P1(obs).y !== y) {
        sliding += 1
        expect(obs.players[0].stillFrames).toBe(0)
      }
    }
    expect(sliding, 'it slid').toBeGreaterThan(3)
    expect(obs.players[0].stillFrames).toBe(40 - sliding)
  })

  it('counts again from each reappearance, until the lives run out', () => {
    const env = new BattleCityEnv()
    const start = env.reset({ stage: '1', seed: 6, ticksPerStep: 1, text: false, stillLimit: 180 }).observation
    let deaths = 0
    let still = 0
    let result = null
    // Frames each tank spent on the field: frames that began with it there.
    let onField = 0
    let there = true
    const lifetimes: number[] = []
    for (let i = 0; i < 6000 && result == null; i += 1) {
      const r = env.step([{ move: 'stop' }])
      if (there) onField += 1
      there = r.observation.players[0].state === 'alive'
      if (r.info.events[0].deaths > 0) {
        lifetimes.push(onField)
        onField = 0
      }
      deaths += r.info.events[0].deaths
      still += r.info.events[0].stillDeaths ?? 0
      result = r.info.result
    }
    expect(result).toBe('dead')
    expect(deaths).toBe(start.players[0].lives + 1)
    expect(still, 'every death was the rule').toBe(deaths)
    expect(lifetimes, 'each tank stood exactly 180 frames on the field').toEqual(Array(deaths).fill(180))
  })

  it('a power-up that touches the tank destroys it, even with a shield, and gives nothing; without the rule it is taken', () => {
    const play = (hurt: boolean) => {
      const { env, scene, me } = calm(hurt ? { powerUpsHurt: true } : {})
      me.helmetDuration = 1e9
      scene.powerUps.push(new PowerUp('star', 48, 128)) // its middle is rows 16.5-17.5: the tank touches it after 20 px up
      const score = env.step([{ move: 'stop' }]).observation.players[0].score
      let obs: Observation | null = null
      let events = null
      for (let i = 0; i < 60 && events == null; i += 1) {
        const r = env.step([{ move: 'up' }])
        if (r.info.events[0].deaths > 0 || r.info.events[0].score > 0) {
          events = r.info.events[0]
          // The engine takes a touched power-up off the field at the start of the next frame.
          obs = env.step([{ move: 'stop' }]).observation
        }
      }
      return { events: events!, obs: obs!, score, level: me.level, frame: scene.time }
    }
    const hurt = play(true)
    expect(hurt.events).toMatchObject({ deaths: 1, pickupDeaths: 1, score: 0 })
    expect(hurt.obs.powerUpsHurt).toBe(true)
    expect(hurt.obs.powerUps).toEqual([])
    expect(hurt.obs.players[0].score).toBe(hurt.score)
    expect(hurt.level, 'no star').toBe('basic')
    const taken = play(false)
    expect(taken.events).toMatchObject({ deaths: 0, score: 500 })
    expect(taken.level).toBe('fast')
    expect(taken.frame, 'the same frame').toBe(hurt.frame)
  })

  it('also when a power-up appears under the tank, or the tank reappears on one; and no power-up routes are given', () => {
    const under = calm({ powerUpsHurt: true })
    // An enemy on a power-up leaves it there.
    Object.assign(under.bot, { x: 160, y: 96, rx: 160, ry: 96 })
    under.scene.powerUps.push(new PowerUp('timer', 160, 96))
    for (let i = 0; i < 3; i += 1) expect(under.env.step([{ move: 'stop' }]).observation.powerUps).toEqual([{ name: 'timer', x: 160, y: 96 }])
    under.scene.powerUps.length = 0
    expect(P1(under.env.step([{ move: 'stop' }]).observation).pickups, 'no routes under the rule').toBeUndefined()
    expect(P1(calm({}).env.step([{ move: 'stop' }]).observation).pickups, 'routes without it').toBeDefined()
    under.scene.powerUps.push(new PowerUp('grenade', 48, 160))
    expect(under.env.step([{ move: 'stop' }]).info.events[0]).toMatchObject({ deaths: 1, pickupDeaths: 1 })
    // While it waits to reappear, a power-up lies on its start: the tank goes again as it appears.
    under.scene.powerUps.push(new PowerUp('tank', 64, 192))
    let second = null
    for (let i = 0; i < 300 && second == null; i += 1) {
      const r = under.env.step([{ move: 'stop' }])
      if (r.info.events[0].deaths > 0) second = r
    }
    expect(second!.info.events[0]).toMatchObject({ deaths: 1, pickupDeaths: 1 })
    expect(under.env.step([{ move: 'stop' }]).observation.powerUps).toEqual([])
  })

  it('the same game however the ticks are split, and the same game again', () => {
    const play = (split: boolean, options: Record<string, unknown>) => {
      const env = new BattleCityEnv()
      env.reset({ stage: '3', seed: 7, ticksPerStep: 30, text: false, ...options })
      // A power-up in the tank's way up, for the power-up rule to act on.
      ;(env.scene as Scene).powerUps.push(new PowerUp('star', 64, 160))
      const counts = { deaths: 0, still: 0, pickup: 0 }
      let obs: Observation | null = null
      for (let i = 0; i < 60; i += 1) {
        const action = scriptedAction(i)
        const steps: (PlayerAction | null)[] = split ? [action, ...Array(29).fill(null)] : [action]
        let over = false
        for (const a of steps) {
          const r = env.step([a], split ? 1 : 30)
          counts.deaths += r.info.events[0].deaths
          counts.still += r.info.events[0].stillDeaths ?? 0
          counts.pickup += r.info.events[0].pickupDeaths ?? 0
          obs = r.observation
          over = r.terminated || r.truncated
          if (over) break
        }
        if (over) break
      }
      return JSON.stringify({ counts, tick: obs!.tick, players: obs!.players, tanks: obs!.tanks.map((t) => [t.id, t.x, t.y]) })
    }
    for (const options of [{ stillLimit: 90 }, { powerUpsHurt: true }]) {
      const whole = play(false, options)
      expect(play(true, options), JSON.stringify(options)).toBe(whole)
      expect(play(false, options)).toBe(whole)
    }
    expect(play(false, { stillLimit: 90 })).toMatch(/"still":[1-9]/)
    expect(play(false, { powerUpsHurt: true })).toMatch(/"pickup":1/)
  })

  it('is refused where it does not belong', () => {
    const env = new BattleCityEnv()
    expect(() => env.reset({ stage: '1', stillLimit: 0 })).toThrow()
    expect(() => env.reset({ stage: '1', stillLimit: 2.5 })).toThrow()
    expect(() => env.reset({ stage: '1', powerUpsHurt: 'yes' as never })).toThrow()
    expect(() => env.reset({ stage: '1', players: ['agent', 'agent'], versus: true, stillLimit: 180 })).toThrow()
    expect(() => env.reset({ stage: '1', players: ['agent', 'autopilot'], powerUpsHurt: true })).toThrow()
    const plain = env.reset({ stage: '1', seed: 6, text: false }).observation
    expect([plain.stillLimit, plain.powerUpsHurt, plain.players[0].stillFrames]).toEqual([undefined, undefined, undefined])
    expect(Object.keys(env.step([{ move: 'stop' }]).info.events[0]).sort()).toEqual(['deaths', 'kills', 'score', 'shots'])
  })
})
