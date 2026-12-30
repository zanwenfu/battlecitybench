import { describe, expect, it } from 'vitest'
import { BattleCityEnv, type Observation, type PlayerAction } from '../src/env'
import { turnedPosition } from '../src/perception'
import { COLLECT_PAIR_MS, POWER_UP_PAIR_MS, TOP_EAGLE, turned, VERSUS_POWER_UPS } from '../src/versus'
import type { VersusLaneView } from '../src/versus-view'
import type { Direction } from '../../battle-city/src/engine/types'

// eslint-disable-next-line @typescript-eslint/no-explicit-any
type Scene = any
const P = (o: Observation, i: number) => o.tanks.find((t) => t.player === i)
const versus = (stage = '1', seed = 0) => {
  const env = new BattleCityEnv()
  const { observation } = env.reset({ stage, seed, players: ['agent', 'agent'], ticksPerStep: 1, text: false, versus: true })
  return { env, obs: observation, scene: env.scene as Scene }
}
/** Put a player's tank at (x, y) facing `direction`, with its spawn shield off. */
const place = (scene: Scene, i: number, x: number, y: number, direction: string) => {
  const tank = scene.players[i].tank
  tank.x = tank.rx = x
  tank.y = tank.ry = y
  tank.direction = direction
  tank.helmetDuration = 0
}

const FLIP = { up: 'down', down: 'up', left: 'right', right: 'left', stop: 'stop' } as const
/** The same action for the other side of the map. */
const mirror = (a: PlayerAction): PlayerAction => ({ ...a, ...(a.move ? { move: FLIP[a.move] } : {}), ...(a.face ? { face: FLIP[a.face] } : {}) })

/** A view with tank and bullet ids replaced by whose they are, so P1's and P2's views can be compared. */
function normalized(v: Observation): unknown {
  const tankIds = new Map(v.tanks.filter((t) => t.player != null).map((t) => [t.id, t.player === 0 ? 'me' : 'them']))
  const bullets = [...v.bullets].sort((a, b) => a.x - b.x || a.y - b.y)
  const bulletIds = new Map(bullets.map((b, i) => [b.id, `b${i}`]))
  const tid = (x: unknown) => (typeof x === 'number' && x !== -1 ? tankIds.get(x) ?? 'gone' : x)
  const players = v.players.map((p) => ({ ...p, score: 0 }))
  return JSON.parse(
    JSON.stringify({ ...v, bullets, players }, function (this: object, key, value) {
      if (key === 'color') return undefined
      if (key === 'tankId') return tid(value)
      if (key === 'intoLineOf' || key === 'crosses') return value.map(tid)
      if (key === 'bulletId' || key === 'cancelledBy') return value == null ? value : bulletIds.get(value)
      if (key === 'id') return 'level' in this ? tid(value) : 'speed' in this ? bulletIds.get(value) : undefined
      return value
    }),
  )
}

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

describe('versus mode', () => {
  it('makes the map the same from either side (turned about its centre), with P2 and its steel-walled eagle at the top', () => {
    for (const stage of ['1', '3', '17', '24']) {
      const { obs } = versus(stage)
      const rows = obs.terrain
      const eagleCols = (c: number) => c >= TOP_EAGLE.x / 4 && c < (TOP_EAGLE.x + TOP_EAGLE.width) / 4
      for (let r = 0; r < 52; r += 1) {
        for (let c = 0; c < 52; c += 1) {
          // Every 4-px cell matches the cell turned about the centre, except the two eagles (P2's is steel).
          if (r < TOP_EAGLE.height / 4 && eagleCols(c)) expect(rows[r][c]).toBe('@')
          else if (r >= 52 - TOP_EAGLE.height / 4 && eagleCols(c)) continue
          else expect(rows[r][c], `stage ${stage} row ${r} col ${c}`).toBe(rows[51 - r][51 - c])
        }
      }
      expect([P(obs, 0)?.x, P(obs, 0)?.y, P(obs, 0)?.direction]).toEqual([64, 192, 'up'])
      expect([P(obs, 1)?.x, P(obs, 1)?.y, P(obs, 1)?.direction]).toEqual([128, 0, 'down'])
      expect(obs.eagle).toMatchObject({ x: 96, y: 192, broken: false })
      expect(obs.topEagle).toEqual({ x: 96, y: 0, broken: false })
    }
  })

  it('has no enemy tanks, and the game goes on until someone wins', () => {
    const { env } = versus()
    const r = env.step([null, null], 1200)
    expect(r.observation.tanks.filter((t) => t.side === 'bot')).toHaveLength(0)
    expect(r.observation.remainingBots).toBe(0)
    expect(r.terminated).toBe(false)
  })

  it("a player's bullet destroys the other player (a shield blocks it), who comes back on a spare life", () => {
    const { env, scene } = versus()
    // Stage 1 leaves column 8 open from top to bottom: put P2 there, in P1's line of fire.
    place(scene, 1, 64, 0, 'down')
    scene.players[1].tank.helmetDuration = 2000
    let obs = env.step([{ fire: true }, null], 120).observation
    expect(P(obs, 1)).toBeDefined() // the shield blocked it
    expect(obs.players[1].lives).toBe(2)
    place(scene, 0, 64, 192, 'up')
    place(scene, 1, 64, 0, 'down')
    env.step([{ fire: true }, null], 1)
    const hit = env.step([{ fire: false }, null], 120) // a bullet crosses the map in about 90 ticks
    expect(P(hit.observation, 1)).toBeUndefined() // destroyed, not frozen
    expect(hit.info.events[1].deaths).toBe(1)
    obs = env.step([null, null], 200).observation
    expect(P(obs, 1)).toMatchObject({ x: 128, y: 0, direction: 'down' }) // back at its start, on a spare life
    expect(obs.players[1].lives).toBe(1)
  })

  it("hitting P2's eagle wins for P1, and hitting P1's eagle wins for P2, own bullets included", () => {
    // Each eagle has a brick wall (stage 1's, mirrored at the top): shoot through it from just outside, until the game ends.
    const shoot = (env: BattleCityEnv, who: 0 | 1) => {
      let r = env.step(who === 0 ? [{ fire: true }, null] : [null, { fire: true }], 1)
      for (let t = 0; t < 600 && !r.terminated; t += 1) r = env.step(who === 0 ? [{ fire: true }, null] : [null, { fire: true }], 1)
      return r
    }
    let { env, scene } = versus()
    place(scene, 0, 96, 24, 'up') // below P2's eagle and its wall
    let r = shoot(env, 0)
    expect(r.info.result).toBe('p1')
    expect(r.observation.topEagle?.broken).toBe(true)
    expect(r.observation.eagle?.broken).toBe(false)
    ;({ env, scene } = versus())
    place(scene, 1, 96, 168, 'down') // above P1's eagle and its wall
    r = shoot(env, 1)
    expect(r.info.result).toBe('p2')
    expect(r.observation.eagle?.broken).toBe(true)
    ;({ env, scene } = versus())
    place(scene, 1, 96, 24, 'up') // P2 shoots its own eagle
    r = shoot(env, 1)
    expect(r.info.result).toBe('p1')
  })

  it('a player out of lives loses, and cannot take the other player\'s spare lives', () => {
    const { env, scene } = versus()
    scene.players[1].state.lives = 0
    place(scene, 0, 64, 192, 'up')
    place(scene, 1, 64, 0, 'left') // P2 keeps pressing fire, but away from P1's bullet
    let r = env.step([{ fire: true }, { fire: true }], 1)
    for (let t = 0; t < 300 && !r.terminated; t += 1) r = env.step([{ fire: false }, { fire: true }], 1)
    expect(r.info.result).toBe('p1')
    expect(r.observation.players[0].lives).toBe(2) // P2 pressing fire took nothing from P1
  })

  it('puts power-ups in pairs of one kind at spots symmetric about the centre, replacing the last pair', () => {
    const pairsOf = (seed: number) => {
      const { env } = versus('1', seed)
      const seen: string[] = []
      for (let k = 0; k < 3; k += 1) {
        const ups = env.step([null, null], POWER_UP_PAIR_MS / (1000 / 60)).observation.powerUps
        expect(ups).toHaveLength(2)
        const [a, b] = ups
        expect(a.name).toBe(b.name)
        expect(VERSUS_POWER_UPS).toContain(a.name)
        expect([a.x + b.x, a.y + b.y]).toEqual([192, 192]) // each is the other turned about the centre
        seen.push(`${a.name}@${a.x},${a.y}`)
      }
      return seen
    }
    const a = pairsOf(1)
    expect(pairsOf(1)).toEqual(a) // the same seed, the same pairs
    expect(new Set([...a, ...pairsOf(2), ...pairsOf(3)]).size).toBeGreaterThan(3) // and they vary
  })

  it('times out as a draw, and is deterministic', () => {
    const play = () => {
      const env = new BattleCityEnv()
      env.reset({ stage: '5', seed: 3, players: ['agent', 'agent'], ticksPerStep: 30, maxTicks: 1800, text: false, versus: true })
      const moves = ['left', 'up', 'right', 'down', 'stop'] as const
      const states: string[] = []
      for (let i = 0; i < 80; i += 1) {
        const r = env.step([{ move: moves[i % 5], fire: i % 4 === 0 }, { move: moves[(i + 2) % 5], fire: i % 3 === 0 }])
        states.push(JSON.stringify([r.observation.tanks, r.observation.bullets, r.info.result]))
        if (r.terminated || r.truncated) break
      }
      return states
    }
    const a = play()
    expect(a).toEqual(play())
    expect(a.at(-1)).toMatch(/"(timeout|p1|p2|draw)"\]$/)
  })

  it("a bullet passing beside P2's base and stopping at the map edge is not a hit", () => {
    for (const x of [80, 112]) {
      const { env, scene } = versus()
      // Clear the bricks of the base's wall, so the bullet flies past the base's side to the top edge.
      for (let i = 0; i < 52 * 6; i += 1) scene.map.bricks[i] = false
      scene.map.version += 1
      place(scene, 0, x, 48, 'up')
      env.step([{ fire: true }, null], 1)
      const r = env.step([{ fire: false }, null], 40)
      expect(r.observation.bullets).toHaveLength(0) // it reached the edge...
      expect(r.terminated).toBe(false) // ...without hitting the base
    }
  })

  it("shows P2 the game turned 180 degrees: at the start both players' views are the same", () => {
    for (let stage = 1; stage <= 35; stage += 1) {
      const { obs } = versus(String(stage))
      expect(normalized(obs.views![1]), `stage ${stage}`).toEqual(normalized(obs.views![0]))
      expect(P(obs.views![1], 0)).toMatchObject({ x: 64, y: 192, direction: 'up' }) // P2 sees itself at the bottom
      expect(P(obs.views![1], 1)).toMatchObject({ x: 128, y: 0, direction: 'down' })
    }
  })

  it("keeps the views the same while P2 drives the mirror image of P1's moves (no firing, no ice)", () => {
    for (const stage of ['1', '2', '5', '11']) {
      for (const seed of [1, 2]) {
        const env = new BattleCityEnv()
        env.reset({ stage, seed, players: ['agent', 'agent'], ticksPerStep: 30, text: false, versus: true })
        const random = mulberry(seed * 100 + Number(stage))
        const directions = ['up', 'down', 'left', 'right'] as const
        // 200 answers of 30 frames take the game past several power-up pairs.
        for (let i = 0; i < 200; i += 1) {
          const d = Math.floor(random() * 5)
          const a: PlayerAction =
            d === 4 ? { move: 'stop', face: directions[Math.floor(random() * 4)] } : { move: directions[d], distance: 8 * (1 + Math.floor(random() * 4)) }
          const views = env.step([a, mirror(a)]).observation.views!
          expect(normalized(views[1]), `stage ${stage} seed ${seed} answer ${i}`).toEqual(normalized(views[0]))
        }
      }
    }
  })

  it('works out the hints against the opponent: its exact box, both bases, its bullets', () => {
    const { env, scene } = versus()
    // Stage 1 leaves column 8 open from top to bottom.
    place(scene, 0, 64, 192, 'up')
    place(scene, 1, 64, 0, 'down')
    let obs = env.step([null, null], 1).observation
    const [mine, theirs] = obs.views!
    expect(P(mine, 0)!.sight!.up).toMatchObject({ kind: 'bot', tankId: P(mine, 1)!.id, bricks: 0 }) // the opponent
    expect(P(theirs, 0)!.sight!.up).toMatchObject({ kind: 'bot', tankId: P(theirs, 1)!.id, bricks: 0 }) // and back
    expect(P(mine, 1)!.aim).toMatchObject({ kind: 'bot', tankId: P(mine, 0)!.id }) // it is aimed at me
    expect(P(mine, 1)!.aim!.dodges).toHaveLength(2)
    // 3 px to the side, the lanes no longer meet the other tank's box (a teammate would still count, with 2 px of margin).
    place(scene, 1, 64 + 13, 0, 'down')
    obs = env.step([null, null], 1).observation
    expect(P(obs.views![0], 0)!.sight!.up.kind).not.toBe('bot')
    // Above its own base, facing down: the line of fire ends at the reader's own base.
    place(scene, 0, 96, 160, 'down')
    obs = env.step([null, null], 1).observation
    expect(P(obs.views![0], 0)!.sight!.down).toMatchObject({ kind: 'steel', base: 'yours' })
    // Up the open column 8, then facing right: through the base's wall (2 brick layers) to the opponent's base. Driving
    // 32 px (43 frames at 0.75 px a frame) and turning beats driving on to the top, which has as many bricks.
    place(scene, 0, 64, 40, 'up')
    place(scene, 1, 128, 0, 'down')
    obs = env.step([null, null], 1).observation
    expect(P(obs.views![0], 0)!.baseShots).toEqual([
      { drive: 'up', distance: 32, ticks: 44, face: 'right', x: 64, y: 8, bricks: 2, shot: 16, intoLineOf: [] },
    ])
    // The opponent's bullet on course to hit the reader.
    place(scene, 0, 64, 192, 'up')
    place(scene, 1, 64, 0, 'down')
    obs = env.step([null, { fire: true }], 3).observation
    const threat = P(obs.views![0], 0)!.threats!
    expect(threat).toHaveLength(1)
    expect(obs.views![0].bullets[0].owner).toBe(1)
    expect(obs.views![1].bullets[0].owner).toBe(0)
    expect(P(obs.views![1], 1)!.threats).toHaveLength(1) // P2 sees the same bullet about to hit its opponent
  })

  it('a standoff: exactly lined up and both firing the same gun, the bullets keep cancelling (versus rules, rule 3)', () => {
    // Stage 1 leaves column 8 open from top to bottom: P1 faces up, P2 faces down, in the same column.
    const failures: string[] = []
    for (const level of ['basic', 'fast', 'power', 'armor']) {
      for (const gap of [0, 8, 40, 120]) {
        for (const offset of [0, 2]) {
          // P2 opens fire later, but before P1's first bullet could reach it (a basic bullet flies 2 px a frame).
          for (const lead of [0, Math.floor(gap / 4)]) {
            const { env, scene } = versus()
            place(scene, 0, 64, 192, 'up')
            place(scene, 1, 64 + offset, 192 - 16 - gap, 'down')
            for (const i of [0, 1]) scene.players[i].tank.level = level
            let deaths = 0
            let at = -1
            for (let t = 0; t < 600 && deaths === 0; t += 1) {
              const r = env.step([{ fire: true }, t >= lead ? { fire: true } : null], 1)
              deaths += r.info.events[0].deaths + r.info.events[1].deaths
              if (deaths) at = t
            }
            if (deaths) failures.push(`${level} gap ${gap} off ${offset} lead ${lead}: a death at frame ${at}`)
          }
        }
      }
    }
    expect(failures).toEqual([])
  }, 120_000)

  it('pins the small asymmetries of the original game that turning P2 shows, and the mirrored rules that remove them', () => {
    // The gun is 6 px from the tank's left edge whichever way it faces up or down, so turned, P2's shots fly 1 px
    // from where P1's mirrored shots would; with mirrored rules they leave from the same place in either view.
    for (const [mirrored, offset] of [[false, 7], [true, 6]] as const) {
      const env = new BattleCityEnv()
      env.reset({ stage: '1', seed: 0, players: ['agent', 'agent'], ticksPerStep: 1, text: false, versus: true, mirrored })
      const scene = env.scene as Scene
      env.step([null, null], 1)
      place(scene, 0, 64, 192, 'up')
      place(scene, 1, 128, 0, 'down')
      const obs = env.step([{ fire: true }, { fire: true }], 1).observation
      const [mine, theirs] = obs.views!.map((v) => v.bullets.find((b) => b.owner === 0)!)
      expect(mine.x - 64).toBe(6)
      expect(theirs.x - 64, `mirrored ${mirrored}`).toBe(offset)
    }
  })

  // Mirrored rules (the default for new games): P2 firing, snapping onto the grid and sliding on ice as P1's mirror
  // image would, and P2's eagle breaking as P1's. Both tanks play the same seeded answers, P2's turned, firing included,
  // on every map: both views stay the same at every answer, and the game never goes to one side. Without the mirrored
  // rules, the views part on nearly every map.
  it('mirrored rules: both sides stay exact mirror images, firing included, on every map', () => {
    const parted: Record<string, string[]> = { false: [], true: [] }
    const ends: string[] = []
    for (const mirrored of [false, true]) {
      for (let stage = 1; stage <= 35; stage += 1) {
        const env = new BattleCityEnv()
        env.reset({ stage: String(stage), seed: 6, players: ['agent', 'agent'], ticksPerStep: 30, text: false, versus: true, mirrored, baseRoutes: true, hitTimes: true })
        const random = mulberry(stage * 13)
        const directions = ['up', 'down', 'left', 'right'] as const
        for (let i = 0; i < 160; i += 1) {
          const d = Math.floor(random() * 5)
          const a: PlayerAction =
            d === 4
              ? { move: 'stop', face: directions[Math.floor(random() * 4)], fire: random() < 0.6 }
              : { move: directions[d], distance: 8 * (1 + Math.floor(random() * 4)), fire: random() < 0.6 }
          const r = env.step([a, mirror(a)])
          const [mine, theirs] = r.observation.views!
          if (JSON.stringify(normalized(mine)) !== JSON.stringify(normalized(theirs))) {
            parted[String(mirrored)].push(`map ${stage} answer ${i}`)
            break
          }
          if (r.terminated || r.truncated) {
            if (mirrored && (r.info.result === 'p1' || r.info.result === 'p2')) ends.push(`map ${stage}: ${r.info.result}`)
            break
          }
        }
      }
    }
    expect(parted.true).toEqual([])
    expect(ends).toEqual([])
    expect(parted.false.length).toBeGreaterThan(30)
  }, 900_000)

  it('needs two agents', () => {
    const env = new BattleCityEnv()
    expect(() => env.reset({ players: ['agent', 'autopilot'], versus: true })).toThrow(/versus mode needs/)
  })
})

// The duel's eagle routes (versus-3 prompt): from the start of every map, following the route as the text says (each
// drive with the gun firing where it has brick in the way), then facing the opponent's eagle and firing, wins by
// hitting it; and no route ever makes the tank hit its own eagle.
it.each([false, true])('eagle routes: following one from the start wins on every map (hit times %s)', (hitTimes) => {
  const lost: string[] = []
  let won = 0
  let dug = 0
  for (let stage = 1; stage <= 35; stage += 1) {
    const env = new BattleCityEnv()
    env.reset({ stage: String(stage), seed: 6, players: ['agent', 'agent'], ticksPerStep: 1, text: false, versus: true, baseRoutes: true, hitTimes })
    const route = P(env.step([null, null], 1).observation.views![0], 0)!.baseRoute!
    expect(route, `map ${stage}`).not.toBeNull()
    if (route.legs.some((l) => (l.bricks ?? 0) > 0)) dug += 1
    const goals = (env as unknown as { driveGoals: Map<number, unknown> }).driveGoals
    const tank = () => (env.scene as Scene).players[0].tank
    let r = env.step([null, null], 1)
    for (const leg of route.legs) {
      const tenths = Math.round((leg.distance / 8) * 10)
      r = env.step([{ move: leg.direction, distance: (tenths / 10) * 8, fire: (leg.bricks ?? 0) > 0 }, null], 1)
      let still = 0
      for (let j = 0; j < 400 && goals.has(0) && still < 24 && !r.terminated; j += 1) {
        const before = `${tank().x},${tank().y}`
        r = env.step([null, null], 3)
        still = `${tank().x},${tank().y}` === before ? still + 3 : 0
      }
      if (r.terminated) break
    }
    if (!r.terminated) r = env.step([{ move: 'stop', face: route.face, fire: true }, null], 1)
    for (let j = 0; j < 300 && !r.terminated; j += 1) r = env.step([null, null], 3)
    if (r.observation.eagle!.broken) lost.push(`map ${stage}: own eagle hit`)
    else if (r.info.result === 'p1') won += 1
    else lost.push(`map ${stage}: ${r.info.result ?? 'not over'}`)
  }
  expect(lost.filter((l) => l.includes('own eagle'))).toEqual([])
  expect(dug).toBeGreaterThan(5)
  expect(won, lost.join('; ')).toBe(35)
}, 300_000)

// The duel's hit times (versus-4 prompt): for both players at the start of every map, the eagle spots are listed by when
// a bullet hits, and a tank put on each spot facing the other base, firing as often as its gun allows, hits that base
// on the very tick shootTicks says (counting the tick it first fires as 1). So does a tank turning to an eagle line.
it.each([false, true])('hit times: firing from each listed eagle spot hits the other base exactly when shootTicks says (mirrored %s)', (mirrored) => {
  const misses: string[] = []
  let checked = 0
  let reordered = 0
  const MOVES = ['up', 'down', 'left', 'right'] as const
  /** Seeded drives and shots for both tanks (none at n = 0), both told to stop, then quiet until no bullet flies. */
  const script = (stage: number, n: number): (PlayerAction | null)[][] => {
    const rng = mulberry(stage * 31 + n)
    const steps: (PlayerAction | null)[][] = []
    for (let i = 0; i < n * 4; i += 1) {
      steps.push([0, 1].map(() => ({ move: MOVES[Math.floor(rng() * 4)], fire: rng() < 0.4 })))
    }
    return steps
  }
  const start = (stage: number, steps: (PlayerAction | null)[][], hitTimes = true) => {
    const env = new BattleCityEnv()
    env.reset({ stage: String(stage), seed: 6, players: ['agent', 'agent'], ticksPerStep: 1, text: false, versus: true, hitTimes, mirrored })
    let r = env.step([null, null], 1)
    for (const step of steps) if (!r.terminated) r = env.step(step, 30)
    if (!r.terminated) r = env.step([{ move: 'stop' }, { move: 'stop' }], 1)
    for (let j = 0; j < 300 && !r.terminated && (r.observation.bullets.length > 0 || j < 20); j += 1) r = env.step([null, null], 1)
    return { env, r }
  }
  const engineFace = (who: 0 | 1, d: string) => (who === 0 ? d : FLIP[d as keyof typeof FLIP])
  /** From that point, put player `who`'s tank at `at` facing `face` (engine frame) and fire until the game ends. */
  const fireFrom = (stage: number, steps: (PlayerAction | null)[][], who: 0 | 1, at: (scene: Scene) => { x: number; y: number }, face: string) => {
    const { env } = start(stage, steps)
    const scene = env.scene as Scene
    const spot = at(scene)
    place(scene, who, spot.x, spot.y, face)
    const act: (PlayerAction | null)[] = [null, null]
    act[who] = { move: 'stop', fire: true }
    let r = env.step(act, 1)
    let ticks = 1
    while (!r.terminated && ticks < 4000) {
      r = env.step(act, 1)
      ticks += 1
    }
    return { ticks, result: r.info.result }
  }
  for (let stage = 1; stage <= 35; stage += 1) {
    for (const n of [0, 1, 2, 3, 4, 5, 6, 7]) {
      const steps = script(stage, n)
      const { r } = start(stage, steps)
      if (r.terminated) continue
      for (const who of [0, 1] as const) {
        const me = P(r.observation.views![who], 0)
        if (me == null) continue
        const line = (d: Direction) => me.sight![d] as VersusLaneView
        const spots = me.baseShots!
        const hitAt = (s: (typeof spots)[number]) => s.ticks + s.shootTicks!
        for (let i = 1; i < spots.length; i += 1) {
          expect(hitAt(spots[i]), `map ${stage} P${who + 1}`).toBeGreaterThanOrEqual(hitAt(spots[i - 1]))
          expect(spots[i].ticks).toBeLessThan(spots[i - 1].ticks)
        }
        const before = P(start(stage, steps, false).r.observation.views![who], 0)?.baseShots?.[0]
        if (spots[0] != null && before != null && (spots[0].x !== before.x || spots[0].y !== before.y || spots[0].face !== before.face)) {
          reordered += 1
        }
        const tried = [
          ...spots.map((s) => ({
            what: `spot ${s.x},${s.y} facing ${s.face}`,
            at: () => (who === 0 ? s : turned(s)),
            face: engineFace(who, s.face),
            expected: s.shootTicks!,
          })),
          // Lines by turning where it stands (LINES OF FIRE): from the turn's snap, as the sight is measured.
          ...MOVES.filter((d) => line(d).base === 'theirs' && line(d).shootTicks != null).map((d) => ({
            what: `line ${d}`,
            at: (scene: Scene) => turnedPosition(scene.players[who].tank, engineFace(who, d) as Direction),
            face: engineFace(who, d),
            expected: line(d).shootTicks!,
          })),
        ]
        for (const t of tried) {
          const { ticks, result } = fireFrom(stage, steps, who, t.at, t.face)
          checked += 1
          if (result !== (who === 0 ? 'p1' : 'p2') || ticks !== t.expected) {
            misses.push(`map ${stage} after ${n * 2} s, P${who + 1} ${t.what}: hit after ${ticks} ticks (${result}), said ${t.expected}`)
          }
        }
      }
    }
  }
  expect(misses).toEqual([])
  expect(checked).toBeGreaterThan(70)
  // Sometimes the quickest hit is not the quickest spot to reach, which versus-2 and versus-3 list first.
  expect(reordered).toBeGreaterThan(0)
  console.log(`hit times: ${checked} spots and lines checked, all exact; the first spot listed changes in ${reordered} views`)
}, 900_000)

describe('versus collect game', () => {
  const collect = (stage = '1', seed = 0, hit: 'respawn' | 'freeze' = 'respawn', maxTicks = 3600) => {
    const env = new BattleCityEnv()
    const { observation } = env.reset({
      stage, seed, players: ['agent', 'agent'], ticksPerStep: 1, maxTicks, text: false, versus: true, versusGame: 'collect', collectHit: hit,
    })
    return { env, obs: observation, scene: env.scene as Scene }
  }
  /** Put a player's tank right on a power-up, so the next tick takes it. */
  const onto = (scene: Scene, i: number, p: { x: number; y: number }) => place(scene, i, p.x, p.y, 'up')

  it('has no eagles, and both players see the same at the start of every map', () => {
    for (let stage = 1; stage <= 35; stage += 1) {
      const { obs, scene } = collect(String(stage))
      expect(scene.map.eagle).toBeNull()
      expect(obs.eagle).toBeNull()
      expect(obs.topEagle).toBeUndefined()
      expect(obs.collected).toEqual([0, 0])
      expect(obs.powerUps, `stage ${stage}: the first pair is there from the start`).toHaveLength(2)
      expect(normalized(obs.views![1]), `stage ${stage}`).toEqual(normalized(obs.views![0]))
    }
  })

  it('adds a pair of power-ups at symmetric spots every 5 s, which stay until taken', () => {
    const { env } = collect('3', 2)
    let obs = env.step([null, null], 1).observation
    expect(obs.powerUps).toHaveLength(2)
    for (let k = 2; k <= 4; k += 1) {
      obs = env.step([null, null], COLLECT_PAIR_MS / (1000 / 60)).observation
      expect(obs.powerUps).toHaveLength(2 * k)
    }
    const spots = new Set(obs.powerUps.map((p) => `${p.x},${p.y}`))
    for (const p of obs.powerUps) expect(spots.has(`${192 - p.x},${192 - p.y}`)).toBe(true)
  })

  it('counts a point for each power-up taken, which does nothing else', () => {
    const { env, scene } = collect('1', 5)
    let obs = env.step([null, null], 1).observation
    const [a, b] = obs.powerUps
    expect(obs.views!.map((v) => v.powerUps.length)).toEqual([2, 2])
    const before = { lives: obs.players.map((p) => p.lives), level: scene.players[0].tank.level }
    onto(scene, 0, a)
    onto(scene, 1, b)
    obs = env.step([null, null], 1).observation
    expect(obs.collected).toEqual([1, 1])
    expect(obs.views![0].powerUps).toHaveLength(0)
    expect(obs.players.map((p) => p.lives)).toEqual(before.lives)
    expect(scene.players[0].tank.level).toBe(before.level)
    expect(scene.players[0].tank.helmetDuration).toBe(0)
    expect(obs.views![1].collected).toEqual([1, 1])
  })

  it('a hit sends the other player back to its start, and lives never run out', () => {
    const { env, scene, obs: start } = collect()
    const lives = start.players[1].lives
    for (let round = 0; round < 4; round += 1) {
      place(scene, 0, 64, 192, 'up')
      place(scene, 1, 64, 40, 'down')
      env.step([{ fire: true }, null], 1)
      const r = env.step([{ fire: false }, null], 120)
      expect(r.info.events[1].deaths, `round ${round}`).toBe(1)
      expect(r.terminated).toBe(false)
      const obs = env.step([null, null], 200).observation
      expect(P(obs, 1)).toMatchObject({ x: 128, y: 0, direction: 'down' })
      expect(obs.players[1].lives).toBe(lives)
    }
  })

  it("with collectHit 'freeze', a hit freezes the other player instead", () => {
    const { env, scene } = collect('1', 0, 'freeze')
    place(scene, 0, 64, 192, 'up')
    place(scene, 1, 64, 120, 'down')
    env.step([{ fire: true }, null], 1)
    const r = env.step([{ fire: false }, null], 40)
    expect(r.info.events[1].deaths).toBe(0)
    expect(P(r.observation, 1)!.frozen).toBeGreaterThan(0)
  })

  // The race's power-up routes may shoot through brick: following one as the prompt tells it (each drive with the
  // gun firing where it has brick in the way) takes the power-up, in about the time the route says.
  it('routes through brick: following one takes the power-up', () => {
    let dug = 0
    let taken = 0
    let tried = 0
    const slow: string[] = []
    for (const stage of ['2', '4', '8', '15', '21', '34', '1', '13']) {
      for (let seed = 1; seed <= 6; seed += 1) {
        const first = collect(stage, seed).env
        const view = first.step([null, null], 1).observation.views![0]
        for (const target of view.powerUps) {
          const route = P(view, 0)!.pickups!.find((r) => r.x === target.x && r.y === target.y)
          if (route == null) continue
          tried += 1
          if (route.legs.some((l) => (l.bricks ?? 0) > 0)) dug += 1
          const { env } = collect(stage, seed)
          env.step([null, null], 1)
          const goals = (env as unknown as { driveGoals: Map<number, unknown> }).driveGoals
          const tank = () => (env.scene as Scene).players[0].tank
          let ticks = 0
          let got = false
          for (const [i, leg] of route.legs.entries()) {
            const tenths = i === route.legs.length - 1 ? Math.ceil(((leg.distance + 1) / 8) * 10 - 1e-9) : Math.round((leg.distance / 8) * 10)
            let obs = env.step([{ move: leg.direction, distance: (tenths / 10) * 8, fire: (leg.bricks ?? 0) > 0 }, null], 1).observation
            ticks += 1
            // On to the next drive when this one is done, or when the tank has stood still for longer than a reload
            // (a drive can stop a fraction of a px short of a wall; a turn's answer would end it anyway).
            let still = 0
            for (let j = 0; j < 400 && goals.has(0) && still < 24 && obs.collected![0] === 0; j += 1) {
              const before = `${tank().x},${tank().y}`
              obs = env.step([null, null], 3).observation
              ticks += 3
              still = `${tank().x},${tank().y}` === before ? still + 3 : 0
            }
            if (obs.collected![0] > 0) {
              got = true
              break
            }
          }
          if (got) taken += 1
          if (got && ticks > route.ticks * 1.25 + 30) slow.push(`map ${stage} seed ${seed}: ${ticks} ticks, said ${route.ticks}`)
        }
      }
    }
    expect(dug).toBeGreaterThan(20)
    expect(taken / tried).toBeGreaterThan(0.95)
    expect(slow).toEqual([])
  }, 400_000) // about 2.5 minutes: race views work out every tank's routes on each of these short steps

  it('where to wait: the same for both players on every map, and the best of the places tried', () => {
    for (let stage = 1; stage <= 35; stage += 1) {
      const { env, scene } = collect(String(stage), 6)
      scene.powerUps.length = 0
      const views = env.step([null, null], 1).observation.views!
      const waits = views.map((v) => P(v, 0)!.waiting)
      expect(normalized(views[1]), `map ${stage}`).toEqual(normalized(views[0]))
      const w = waits[0]
      if (w == null) continue
      expect(w.average).toBeLessThanOrEqual(w.here + 1e-9)
      expect(w.places).toBeGreaterThan(0)
      // With a power-up the reader gets to first, there is no waiting spot.
      const busy = collect(String(stage), 6).env.step([null, null], 1).observation.views![0]
      expect(P(busy, 0)!.waiting).toBeUndefined()
    }
  }, 300_000)

  it('ends at the time limit, won by more power-ups, as a draw when equal, and replays exactly', () => {
    const { env, scene } = collect('1', 5, 'respawn', 600)
    let obs = env.step([null, null], 1).observation
    onto(scene, 0, obs.powerUps[0])
    obs = env.step([null, null], 1).observation
    expect(obs.collected).toEqual([1, 0])
    let r = env.step([null, null], 1)
    while (!r.terminated && !r.truncated) r = env.step([null, null], 60)
    expect(r.info.result).toBe('p1')
    const quiet = collect('2', 1, 'respawn', 300).env
    r = quiet.step([null, null], 400)
    expect(r.info.result).toBe('draw')
    const play = () => {
      const e = new BattleCityEnv()
      e.reset({ stage: '15', seed: 3, players: ['agent', 'agent'], ticksPerStep: 30, maxTicks: 1800, text: false, versus: true, versusGame: 'collect' })
      const moves = ['left', 'up', 'right', 'down', 'stop'] as const
      const states: string[] = []
      for (let i = 0; i < 70; i += 1) {
        const s = e.step([{ move: moves[i % 5], fire: i % 4 === 0 }, { move: moves[(i + 2) % 5], fire: i % 3 === 0 }])
        states.push(JSON.stringify([s.observation.tanks, s.observation.powerUps, s.observation.collected, s.info.result]))
        if (s.terminated || s.truncated) break
      }
      return states
    }
    expect(play()).toEqual(play())
  })
})
