import { createHash } from 'node:crypto'
import { describe, expect, it } from 'vitest'
import { BattleCityEnv, type PlayerAction } from '../src/env'
import { fireTank } from '../../battle-city/src/engine/systems/fire'

// Armor needs both tanks (src/armorpair.ts): an enemy armor tank is destroyed only when both player tanks hit it within
// the window; a lone hit does no damage.

type Scene = any // eslint-disable-line @typescript-eslint/no-explicit-any
const stepMs = 1000 / 60
const quiet = { play: () => {} } as never
const STOP: PlayerAction = { move: 'stop' }

/**
 * Stage 1 with two agent players, no terrain, every enemy frozen (they neither move nor fire) and none to come. The first
 * enemy is made an armor tank at (96, 48); the others are moved to the top right corner. P1 waits 32 px below the armor
 * tank facing up and P2 32 px to its left facing right, neither with a shield, so their bullets reach it in the same
 * number of frames.
 */
function arena(options: Record<string, unknown>) {
  const env = new BattleCityEnv()
  env.reset({ stage: '1', seed: 1, players: ['agent', 'agent'], ticksPerStep: 1, text: false, ...options })
  const scene = env.scene as Scene
  while (!scene.tanks.some((t: Scene) => t.side === 'bot')) env.step([STOP, STOP])
  for (const terrain of [scene.map.bricks, scene.map.steels, scene.map.rivers]) terrain.fill(false)
  scene.map.version += 1
  scene.botFreezeTicks = 1e9
  scene.botFlickers.length = 0
  scene.botSpawnTimer = 1e12
  const bots = scene.tanks.filter((t: Scene) => t.side === 'bot')
  const armor = bots[0]
  Object.assign(armor, { x: 96, y: 48, rx: 96, ry: 48, direction: 'down', level: 'armor', hp: 4, withPowerUp: false })
  bots.slice(1).forEach((b: Scene, i: number) => Object.assign(b, { x: 192 - 16 * i, y: 0, rx: 192 - 16 * i, ry: 0 }))
  const p1 = scene.players[0].tank
  const p2 = scene.players[1].tank
  Object.assign(p1, { x: 96, y: 96, rx: 96, ry: 96, direction: 'up', helmetDuration: 0, cooldown: 0 })
  Object.assign(p2, { x: 48, y: 48, rx: 48, ry: 48, direction: 'right', helmetDuration: 0, cooldown: 0 })
  return { env, scene, armor, p1, p2 }
}

/** Fire P1 now and P2 `gap` frames later (or only the given tanks), then run until both bullets are gone. */
function shoot(a: ReturnType<typeof arena>, gap: number, who: Array<'p1' | 'p2'> = ['p1', 'p2']) {
  const shooters = who.map((w) => ({ tank: a[w], at: w === 'p1' ? 0 : gap }))
  for (let frame = 0; frame < gap + 120; frame += 1) {
    for (const s of shooters) {
      if (s.at === frame) {
        s.tank.cooldown = 0
        fireTank(s.tank, true, stepMs, a.scene.bullets, quiet)
      }
    }
    a.env.step([STOP, STOP])
  }
}

const killsOf = (scene: Scene, slot: number) => scene.killInfo[slot]?.armor ?? 0

describe('armor needs both tanks (armorpair.ts)', () => {
  it('a lone hit does no damage, however many', () => {
    const a = arena({ armorPair: 60 })
    expect(a.env.step([STOP, STOP]).observation.armorPair).toBe(60)
    for (let n = 0; n < 6; n += 1) shoot(a, 0, ['p1'])
    expect(a.armor.alive).toBe(true)
    expect(a.armor.hp).toBe(4)
    expect(a.env.step([STOP, STOP]).observation.armorPairKills).toEqual([0, 0])
    // Without the rule the same six shots destroy it, after four hits.
    const off = arena({})
    for (let n = 0; n < 6; n += 1) shoot(off, 0, ['p1'])
    expect(off.armor.alive).toBe(false)
    expect(off.env.step([STOP, STOP]).observation.armorPair).toBeUndefined()
  }, 30_000) // twelve volleys of 120 frames: about 6.5 s on the rented machine, past vitest's 5 s default

  it('hits from both tanks within the window destroy it, credited to the second hit', () => {
    for (const gap of [0, 5, 30, 59]) {
      const a = arena({ armorPair: 60 })
      shoot(a, gap)
      expect(a.armor.alive, `gap ${gap}`).toBe(false)
      // P2's bullet lands last (in the same frame for gap 0, where the engine takes P1's bullet first).
      expect([killsOf(a.scene, 0), killsOf(a.scene, 1)], `gap ${gap}`).toEqual([0, 1])
      expect(a.env.step([STOP, STOP]).observation.armorPairKills).toEqual([0, 1])
    }
  })

  it('hits further apart than the window do nothing, and the window counts frames', () => {
    for (const [window, gap, dies] of [[60, 61, false], [60, 90, false], [10, 10, true], [10, 11, false], [10, 3, true]] as const) {
      const a = arena({ armorPair: window })
      shoot(a, gap)
      expect(a.armor.alive, `window ${window}, gap ${gap}`).toBe(!dies)
      if (!dies) expect(a.armor.hp).toBe(4)
    }
  })

  it('a later pair still counts after a lone hit that timed out', () => {
    const a = arena({ armorPair: 10 })
    shoot(a, 40) // too far apart: P2's hit is now the last lone hit
    expect(a.armor.alive).toBe(true)
    shoot(a, 0, ['p1']) // P1 alone, long after P2's hit: still nothing
    expect(a.armor.alive).toBe(true)
    shoot(a, 2) // both, close together
    expect(a.armor.alive).toBe(false)
  })

  it('a lone hit still makes an armor tank carrying a power-up drop it; other enemies die from one hit as before', () => {
    const a = arena({ armorPair: 60 })
    a.armor.withPowerUp = true
    const before = a.scene.powerUps.length
    shoot(a, 0, ['p1'])
    expect(a.armor.alive).toBe(true)
    expect(a.armor.withPowerUp).toBe(false)
    expect(a.scene.powerUps.length).toBe(before + 1)
    const b = arena({ armorPair: 60 })
    Object.assign(b.armor, { level: 'basic', hp: 1 })
    shoot(b, 0, ['p1'])
    expect(b.armor.alive).toBe(false)
    expect(b.scene.killInfo[0].basic).toBe(1)
  })

  it('the grenade still destroys an armor tank, and is not counted as a pair', () => {
    const a = arena({ armorPair: 60 })
    a.scene.applyPowerUp('grenade', a.scene.players[0], a.p1)
    expect(a.armor.alive).toBe(false)
    expect(a.env.step([STOP, STOP]).observation.armorPairKills).toEqual([0, 0])
  })

  it("a bullet whose tank has left the field neither damages nor pairs", () => {
    const a = arena({ armorPair: 60 })
    a.p1.cooldown = 0
    fireTank(a.p1, true, stepMs, a.scene.bullets, quiet)
    a.env.step([STOP, STOP])
    a.scene.killPlayer(a.scene.players[0]) // P1's tank goes while its bullet flies
    shoot(a, 0, ['p2'])
    expect(a.armor.alive, 'P1 bullet landed from a tank no longer on the field, P2 alone').toBe(true)
    expect(a.armor.hp).toBe(4)
  })

  it('the rule acts on the scene it is called on, so a copy of a game carries it without touching the original', () => {
    const a = arena({ armorPair: 60 })
    const b = arena({ armorPair: 60 })
    expect(a.scene.applyHit).not.toBe(b.scene.applyHit)
    // A's rule, called with B as the scene: only B's armor tank changes.
    const rule = a.scene.applyHit
    const hit = (scene: Scene, slot: number) => ({ bullet: { side: 'player', tankId: scene.players[slot].tank.tankId }, target: scene.tanks.find((t: Scene) => t.level === 'armor') })
    rule.call(b.scene, hit(b.scene, 0))
    rule.call(b.scene, hit(b.scene, 1))
    expect(b.armor.alive).toBe(false)
    expect(a.armor.alive).toBe(true)
    expect(a.armor.armorPairLast).toBeUndefined()
    expect(Object.keys(a.scene).filter((k) => k.startsWith('armorPair'))).toEqual(['armorPairFrames', 'armorPairKills'])
    expect([a.scene.armorPairKills, b.scene.armorPairKills]).toEqual([[0, 0], [0, 1]])
  })

  it('is deterministic, and changes the game on a stage with armor tanks', () => {
    // Stage 2 sends its two armor tanks first. Both tanks fire all game, P1 driving up and left, P2 up and right, so
    // neither shoots its own eagle. The rule's own observation field is left out of the hash, so a difference between
    // the games with and without the rule is a difference in play.
    const play = (options: Record<string, unknown>) => {
      const env = new BattleCityEnv()
      const hash = createHash('sha1')
      const strip = (o: Scene) => ({ ...o, armorPair: undefined })
      hash.update(JSON.stringify(strip(env.reset({ stage: '2', seed: 6, players: ['agent', 'agent'], ticksPerStep: 30, text: false, ...options }).observation)))
      let steps = 0
      for (let i = 0; i < 360; i += 1) {
        const r = env.step([{ move: i % 6 < 3 ? 'up' : 'left', fire: true }, { move: i % 6 < 3 ? 'up' : 'right', fire: true }])
        hash.update(JSON.stringify({ ...r, observation: strip(r.observation) }))
        steps += 1
        if (r.terminated || r.truncated) break
      }
      const scene = env.scene as Scene
      const armorKills = (scene.killInfo[0]?.armor ?? 0) + (scene.killInfo[1]?.armor ?? 0)
      return { hash: hash.digest('hex'), steps, armorKills }
    }
    const on = play({ armorPair: 60 })
    expect(play({ armorPair: 60 })).toEqual(on)
    const off = play({})
    expect(off.armorKills, 'the scripted play destroys armor tanks without the rule').toBeGreaterThan(0)
    expect(off.hash).not.toBe(on.hash)
  })

  it('needs two agent players in the classic game', () => {
    const env = new BattleCityEnv()
    expect(() => env.reset({ stage: '1', armorPair: 60 })).toThrow(/two|agent/)
    expect(() => env.reset({ stage: '1', players: ['agent', 'autopilot'], armorPair: 60 })).toThrow(/agent/)
    expect(() => env.reset({ stage: '1', players: ['agent', 'agent'], versus: true, armorPair: 60 })).toThrow(/classic/)
    expect(() => env.reset({ stage: '1', players: ['agent', 'agent'], armorPair: 0 })).toThrow()
  })
})
