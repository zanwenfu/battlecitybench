import { createHash } from 'node:crypto'
import { describe, expect, it } from 'vitest'
import { BattleCityEnv, type PlayerAction } from '../src/env'
import { fireTank } from '../../battle-city/src/engine/systems/fire'

// The eagle's wall open (src/eagleopen.ts): the wall next to the eagle has no brick or steel on the given sides, for the
// whole game; the shovel leaves them open.

type Scene = any // eslint-disable-line @typescript-eslint/no-explicit-any
const STOP: PlayerAction = { move: 'stop' }
const stepMs = 1000 / 60
const quiet = { play: () => {} } as never

const start = (options: Record<string, unknown>, stage = '1') => {
  const env = new BattleCityEnv()
  const obs = env.reset({ stage, seed: 1, players: ['agent', 'agent'], ticksPerStep: 1, text: false, ...options }).observation
  return { env, obs, scene: env.scene as Scene }
}
/** Is there any brick or steel in the rect (inclusive far edges, as the map's rangeIndices reads it)? */
const wallIn = (map: Scene, r: { x: number; y: number; width: number; height: number }) =>
  map.rangeIndices(52, 4, r).some((t: number) => map.bricks[t]) || map.rangeIndices(26, 8, r).some((t: number) => map.steels[t])
const TOP = { x: 96, y: 184, width: 15, height: 7 }
const LEFT = { x: 88, y: 192, width: 7, height: 15 }
const RIGHT = { x: 112, y: 192, width: 7, height: 15 }

describe("the eagle's open wall (eagleopen.ts)", () => {
  it('opens exactly the given sides, and the observation says so', () => {
    const closed = start({})
    for (const r of [TOP, LEFT, RIGHT]) expect(wallIn(closed.scene.map, r)).toBe(true)
    expect(closed.obs.eagleOpen).toBeUndefined()
    const open = start({ eagleOpen: ['top', 'left'] })
    expect(open.obs.eagleOpen).toEqual(['top', 'left'])
    expect([wallIn(open.scene.map, TOP), wallIn(open.scene.map, LEFT), wallIn(open.scene.map, RIGHT)]).toEqual([false, false, true])
    // The corners and every other cell of the map are as the stage has them.
    const diff = (a: boolean[], b: boolean[]) => a.reduce((n, v, i) => n + (v !== b[i] ? 1 : 0), 0)
    expect(diff(open.scene.map.bricks, closed.scene.map.bricks)).toBe(8 + 8)
    expect(diff(open.scene.map.steels, closed.scene.map.steels)).toBe(0)
  })

  it('the shovel walls in the rest, in steel and then brick, and leaves the open sides open', () => {
    const { env, scene } = start({ eagleOpen: ['top'] })
    // No enemy moves, fires or comes, so nothing ends the game while the shovel runs its course.
    while (!scene.tanks.some((t: Scene) => t.side === 'bot')) env.step([STOP, STOP])
    scene.botFreezeTicks = 1e9
    scene.botFlickers.length = 0
    scene.botSpawnTimer = 1e12
    scene.applyPowerUp('shovel', scene.players[0], scene.players[0].tank)
    expect(wallIn(scene.map, LEFT) && wallIn(scene.map, RIGHT)).toBe(true)
    expect(scene.map.rangeIndices(26, 8, LEFT).some((t: number) => scene.map.steels[t])).toBe(true)
    expect(wallIn(scene.map, TOP)).toBe(false)
    for (let i = 0; i < 60 * 30 && scene.shovelPhase !== 'none'; i += 1) env.step([STOP, STOP])
    expect(scene.shovelPhase).toBe('none')
    expect(wallIn(scene.map, TOP)).toBe(false)
    expect(scene.map.rangeIndices(52, 4, LEFT).some((t: number) => scene.map.bricks[t])).toBe(true)
  })

  it('an enemy bullet through the open top reaches the eagle', () => {
    const { env, scene } = start({ eagleOpen: ['top'] })
    while (!scene.tanks.some((t: Scene) => t.side === 'bot')) env.step([STOP, STOP])
    for (const terrain of [scene.map.bricks, scene.map.steels]) {
      // Clear the field above the wall, keep the wall itself (rows 46 and below of the 4-px grid).
      for (let i = 0; i < 46 * 52; i += 1) terrain[i] = false
    }
    scene.map.version += 1
    scene.botFreezeTicks = 1e9
    scene.botFlickers.length = 0
    scene.botSpawnTimer = 1e12
    const bot = scene.tanks.find((t: Scene) => t.side === 'bot')
    Object.assign(bot, { x: 96, y: 96, rx: 96, ry: 96, direction: 'down', cooldown: 0 })
    fireTank(bot, true, stepMs, scene.bullets, quiet)
    for (let i = 0; i < 120 && (env as Scene).result == null; i += 1) env.step([STOP, STOP])
    expect((env as Scene).result).toBe('eagle')
    // The same shot with the wall closed is stopped by the brick.
    const shut = start({})
    while (!shut.scene.tanks.some((t: Scene) => t.side === 'bot')) shut.env.step([STOP, STOP])
    for (const terrain of [shut.scene.map.bricks, shut.scene.map.steels]) for (let i = 0; i < 46 * 52; i += 1) terrain[i] = false
    shut.scene.map.version += 1
    shut.scene.botFreezeTicks = 1e9
    shut.scene.botFlickers.length = 0
    shut.scene.botSpawnTimer = 1e12
    const b2 = shut.scene.tanks.find((t: Scene) => t.side === 'bot')
    Object.assign(b2, { x: 96, y: 96, rx: 96, ry: 96, direction: 'down', cooldown: 0 })
    fireTank(b2, true, stepMs, shut.scene.bullets, quiet)
    for (let i = 0; i < 120; i += 1) shut.env.step([STOP, STOP])
    expect((shut.env as Scene).result).toBeNull()
  })

  it('the wrapper acts on the map it is called on', () => {
    const a = start({ eagleOpen: ['left'] })
    const b = start({ eagleOpen: ['left'] })
    b.scene.map.eagleOpenRects = [RIGHT]
    a.scene.map.shovelConvert.call(b.scene.map, 'brick', [])
    expect(wallIn(b.scene.map, RIGHT)).toBe(false)
    expect(wallIn(b.scene.map, LEFT)).toBe(true)
    expect(wallIn(a.scene.map, LEFT)).toBe(false)
  })

  it('is deterministic, and changes the game', () => {
    const play = (options: Record<string, unknown>) => {
      const env = new BattleCityEnv()
      const hash = createHash('sha1')
      const strip = (o: Scene) => ({ ...o, eagleOpen: undefined, terrain: undefined })
      hash.update(JSON.stringify(strip(env.reset({ stage: '3', seed: 6, players: ['agent', 'agent'], ticksPerStep: 30, text: false, ...options }).observation)))
      for (let i = 0; i < 360; i += 1) {
        const r = env.step([{ move: i % 6 < 3 ? 'up' : 'left', fire: true }, { move: i % 6 < 3 ? 'up' : 'right', fire: true }])
        hash.update(JSON.stringify({ ...r, observation: strip(r.observation) }))
        if (r.terminated || r.truncated) break
      }
      return hash.digest('hex')
    }
    const on = play({ eagleOpen: ['top', 'left'] })
    expect(play({ eagleOpen: ['top', 'left'] })).toBe(on)
    expect(play({})).not.toBe(on)
  })

  it('takes only known sides, in the classic game', () => {
    const env = new BattleCityEnv()
    expect(() => env.reset({ stage: '1', eagleOpen: [] })).toThrow()
    expect(() => env.reset({ stage: '1', eagleOpen: ['bottom'] })).toThrow(/unknown side/)
    expect(() => env.reset({ stage: '1', eagleOpen: ['top', 'top'] })).toThrow(/twice/)
    expect(() => env.reset({ stage: '1', players: ['agent', 'agent'], versus: true, eagleOpen: ['top'] })).toThrow(/classic/)
  })
})
