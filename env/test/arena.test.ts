import { describe, expect, it } from 'vitest'
import { arenaSpots, clearLine, faceMiddle, RESPAWN_GAP_PX, safeSpot } from '../src/arena'
import { BattleCityEnv, type Observation, type PlayerAction } from '../src/env'
import { TOP_EAGLE } from '../src/versus'
import { seededRandom } from '../../battle-city/src/engine/random'

// eslint-disable-next-line @typescript-eslint/no-explicit-any
type Scene = any
const P = (o: Observation, i: number) => o.tanks.find((t) => t.player === i)
const FFA = [0, 1, 2, 3, 4, 5, 6]
const apart = (a: { x: number; y: number }, b: { x: number; y: number }) => Math.max(Math.abs(a.x - b.x), Math.abs(a.y - b.y))

const arena = (teams: number[], extra: Record<string, unknown> = {}, stage = '1', seed = 0, maxTicks?: number) => {
  const env = new BattleCityEnv()
  const { observation } = env.reset({
    stage,
    seed,
    players: teams.map(() => 'agent' as const),
    ticksPerStep: 1,
    text: false,
    ...(maxTicks ? { maxTicks } : {}),
    arena: { teams, ...extra },
  })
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
/** Open a clear field: no brick, steel or water anywhere. */
const clearField = (scene: Scene) => {
  scene.map.bricks.fill(false)
  scene.map.steels.fill(false)
  scene.map.rivers.fill(false)
  scene.map.version += 1
}
/** Everyone idle for `ticks`, except the listed actions on the first tick. */
const run = (env: BattleCityEnv, n: number, ticks: number, first: Record<number, PlayerAction> = {}) => {
  let last = env.step(Array.from({ length: n }, (_, i) => first[i] ?? null), 1)
  for (let t = 1; t < ticks && last.info.result == null; t += 1) last = env.step(Array.from({ length: n }, () => null), 1)
  return last
}

describe('arena: the free-for-all', () => {
  it('seats 7 tanks at spread-out open spots facing the middle, with no eagle and no enemy tanks', () => {
    for (const stage of ['1', '12', '20', '35']) {
      const { obs, scene } = arena(FFA, {}, stage, 6)
      expect(obs.tanks.length).toBe(7)
      expect(obs.tanks.every((t) => t.side === 'player')).toBe(true)
      expect(obs.remainingBots).toBe(0)
      expect(scene.map.eagle).toBeNull()
      const spots = FFA.map((i) => ({ x: P(obs, i)!.x, y: P(obs, i)!.y }))
      for (const [a, p] of spots.entries()) {
        expect(P(obs, a)!.direction).toBe(faceMiddle(p))
        spots.forEach((q, b) => {
          if (a !== b) expect(apart(p, q)).toBeGreaterThanOrEqual(32)
        })
      }
    }
  })

  it('a rotation hands the same starts round the players, and another seed gives other starts', () => {
    const at = (rotation: number, seed = 6) => {
      const { obs } = arena(FFA, { rotation }, '1', seed)
      return FFA.map((i) => `${P(obs, i)!.x},${P(obs, i)!.y}`)
    }
    const a = at(0)
    for (let r = 1; r < 7; r += 1) {
      expect(new Set(at(r))).toEqual(new Set(a))
      expect(at(r)[0]).toBe(a[r])
    }
    expect(at(0, 7)).not.toEqual(a)
  })

  it('the same seed and actions give the same game, tick by tick', () => {
    const play = () => {
      const { env } = arena(FFA, { views: false }, '3', 8)
      const trace: string[] = []
      const moves: PlayerAction['move'][] = ['up', 'left', 'down', 'right', 'stop', 'up', 'left']
      for (let t = 0; t < 900; t += 1) {
        const actions = t % 60 === 0 ? FFA.map((i) => ({ move: moves[(i + t / 60) % 7], fire: true })) : FFA.map(() => null)
        const { observation: o, info } = env.step(actions, 1)
        trace.push(JSON.stringify([o.tick, o.tanks.map((k) => [k.player, k.x, k.y]), o.arena!.kills, info.result]))
        if (info.result != null) break
      }
      return trace
    }
    expect(play()).toEqual(play())
  })

  it('a kill counts for whoever fired it, costs the other a life, and it comes back somewhere else with a shield', () => {
    const { env, scene } = arena([0, 1, 2], { views: false }, '1', 6)
    clearField(scene)
    place(scene, 0, 100, 150, 'up')
    place(scene, 1, 100, 60, 'up')
    place(scene, 2, 16, 16, 'up')
    const lives = scene.players[1].state.lives
    let last = run(env, 3, 1, { 0: { fire: true } })
    let got = 0
    for (let t = 0; t < 120 && last.observation.arena!.kills[0][1] === 0; t += 1) {
      last = env.step([null, null, null], 1)
      got += last.info.events[0].kills.basic
    }
    expect(last.observation.arena!.kills[0]).toEqual([0, 1, 0])
    expect(last.observation.arena!.deaths).toEqual([0, 1, 0])
    expect(got).toBe(1)
    // Comes back after the explosion and the spawn animation, at a spot away from the others.
    for (let t = 0; t < 300 && P(last.observation, 1) == null; t += 1) last = env.step([null, null, null], 1)
    const back = P(last.observation, 1)!
    expect(back).toBeDefined()
    expect(scene.players[1].state.lives).toBe(lives - 1)
    expect(`${back.x},${back.y}`).not.toBe('100,60')
    expect(back.helmet).toBeGreaterThan(0)
    for (const i of [0, 2]) expect(apart(back, P(last.observation, i)!)).toBeGreaterThanOrEqual(RESPAWN_GAP_PX)
  })

  it("a tank's own bullets never hurt it, and a shield stops a bullet with no kill", () => {
    const { env, scene } = arena([0, 1], { views: false }, '1', 6)
    clearField(scene)
    place(scene, 0, 100, 150, 'up')
    place(scene, 1, 100, 60, 'up')
    scene.players[1].tank.helmetDuration = 5000
    let last = run(env, 2, 1, { 0: { fire: true } })
    for (let t = 0; t < 90; t += 1) last = env.step([null, null], 1)
    expect(last.observation.arena!.kills).toEqual([[0, 0], [0, 0]])
    expect(P(last.observation, 1)).toBeDefined()
  })

  it('bullets from two tanks cancel when they meet, as in the duel', () => {
    const { env, scene } = arena([0, 1], { views: false }, '1', 6)
    clearField(scene)
    place(scene, 0, 100, 150, 'up')
    place(scene, 1, 100, 60, 'down')
    let last = run(env, 2, 1, { 0: { fire: true }, 1: { fire: true } })
    last = env.step([{ fire: false }, { fire: false }], 1)
    for (let t = 0; t < 90; t += 1) last = env.step([null, null], 1)
    expect(last.observation.arena!.kills).toEqual([[0, 0], [0, 0]])
  })

  it('when lives run out the tank stays out, and the last one left ends the game', () => {
    const { env, scene } = arena([0, 1, 2], { lives: 1, views: false }, '1', 6)
    clearField(scene)
    place(scene, 0, 100, 150, 'up')
    place(scene, 1, 100, 60, 'up')
    place(scene, 2, 16, 16, 'up')
    let last = run(env, 3, 1, { 0: { fire: true } })
    for (let t = 0; t < 120 && last.observation.arena!.kills[0][1] === 0; t += 1) last = env.step([null, null, null], 1)
    expect(last.info.result).toBeNull()
    for (let t = 0; t < 200; t += 1) last = env.step([null, null, null], 1)
    expect(P(last.observation, 1)).toBeUndefined() // out of lives, so it doesn't come back
    expect(last.info.result).toBeNull()
    place(scene, 2, 100, 60, 'up')
    last = env.step([{ fire: true }, null, null], 1)
    for (let t = 0; t < 120 && last.info.result == null; t += 1) last = env.step([null, null, null], 1)
    expect(last.info.result).toBe('last_standing')
    expect(last.terminated).toBe(true)
    expect(last.observation.arena!.kills[0]).toEqual([0, 1, 1])
  })

  it('the time limit ends the game', () => {
    const { env } = arena(FFA, { views: false }, '1', 6, 120)
    const last = run(env, 7, 400)
    expect(last.info.result).toBe('timeout')
    expect(last.truncated).toBe(true)
  })

  it('each player reads its own view: the others as enemies, its own hints, in the same coordinates', () => {
    const { env, scene } = arena([0, 1, 2], {}, '1', 6)
    clearField(scene)
    place(scene, 0, 96, 150, 'up')
    place(scene, 1, 96, 60, 'down')
    place(scene, 2, 16, 16, 'right')
    const { observation: o } = env.step([null, null, null], 1)
    expect(o.views!.length).toBe(3)
    const v0 = o.views![0]
    expect(v0.arena!.viewer).toBe(0)
    expect(v0.tanks[0].player).toBe(0)
    expect(v0.tanks[0].sight!.up.kind).toBe('bot')
    expect(v0.tanks[0].sight!.up.tankId).toBe(P(o, 1)!.id)
    expect(v0.tanks[0].drives).toBeDefined()
    // Enemy 1 faces player 0, with the ways out of its line.
    const them = v0.tanks.find((t) => t.player === 1)!
    expect(them.aim!.kind).toBe('bot')
    expect(them.aim!.tankId).toBe(P(o, 0)!.id)
    expect(them.aim!.dodges).toBeDefined()
    expect(v0.tanks.find((t) => t.player === 1)!.sight).toBeUndefined()
    // Coordinates aren't turned for anyone.
    expect(o.views![2].tanks[0].x).toBe(P(o, 2)!.x)
  })

  it('restarts avoid other tanks and their straight lines when the map has room', () => {
    const { scene } = arena([0, 1], { views: false }, '1', 6)
    const others = [{ x: 100, y: 100 }, { x: 16, y: 180 }, { x: 180, y: 16 }]
    const random = seededRandom(5)
    for (let k = 0; k < 40; k += 1) {
      const p = safeSpot(scene.map, others, random)
      for (const q of others) {
        expect(apart(p, q)).toBeGreaterThanOrEqual(RESPAWN_GAP_PX)
        expect(clearLine(scene.map, p, q)).toBe(false)
      }
    }
    expect(arenaSpots(scene.map).length).toBeGreaterThan(50)
  })

  it('every tank carries out a drive distance, a turn at its end and a shot, also after coming back', () => {
    const { env, scene } = arena(FFA, {}, '1', 6)
    clearField(scene)
    const line = () => FFA.forEach((i) => place(scene, i, 8 + 24 * i, 120, 'right'))
    const order = () => FFA.map(() => ({ move: 'right', distance: 8, face: 'up', fire: true }) as PlayerAction)
    const check = (slots: number[]) => {
      const last = env.step(order(), 50)
      for (const i of slots) {
        const tank = scene.players[i].tank
        expect(tank.x, `tank ${i + 1} drives 8 px`).toBeCloseTo(8 + 24 * i + 8, 0)
        expect(tank.direction, `tank ${i + 1} turns at the end`).toBe('up')
        expect(last.info.events[i].shots, `tank ${i + 1}'s shot counts`).toBeGreaterThanOrEqual(1)
      }
    }
    line()
    check(FFA)
    for (const i of [0, 1, 2]) (scene as unknown as { killPlayer(slot: unknown): void }).killPlayer(scene.players[i])
    env.step(FFA.map(() => ({ move: 'stop', fire: false }) as PlayerAction), 80)
    for (const i of [0, 1, 2]) expect(scene.players[i].tank, `tank ${i + 1} is back`).not.toBeNull()
    line()
    FFA.forEach((i) => { scene.players[i].tank.helmetDuration = 0 })
    check(FFA)
    // A turn in place is carried out by the right tank too, whatever its twin in color faces.
    line()
    env.step(FFA.map(() => ({ move: 'stop', fire: false }) as PlayerAction), 2)
    scene.players[4].tank.direction = 'left'
    env.step(FFA.map((i) => (i === 0 ? { move: 'stop', face: 'left', fire: false } : null)) as (PlayerAction | null)[], 2)
    expect(scene.players[0].tank.direction).toBe('left')
  })

  it('a frozen enemy keeps its line of fire in the hints, and ways out count every tank', () => {
    const { env, scene } = arena([0, 1, 1, 2], { views: true }, '1', 6)
    clearField(scene)
    place(scene, 0, 64, 64, 'up')
    place(scene, 1, 96, 64, 'left')
    place(scene, 2, 64, 88, 'up')
    place(scene, 3, 200, 200, 'up')
    scene.players[1].tank.frozenTimeout = 900
    const view = env.step([null, null, null, null], 1).observation.views![0]
    const facing = view.tanks.find((t) => t.player === 1)!
    expect(facing.aim!.kind).toBe('bot')
    expect(facing.aim!.tankId).toBe(view.tanks.find((t) => t.player === 0)!.id)
    const down = facing.aim!.dodges!.find((d) => d.direction === 'down')!
    expect(down.clear, 'tank 3 stands in the way down').toBe(false)
    const me = view.tanks.find((t) => t.player === 0)!
    const lines = me.drives!.right.lines.concat(me.drives!.left.lines, me.drives!.up.lines, me.drives!.down.lines)
    expect(me.drives).toBeDefined()
    expect(lines.length + (me.sight!.right.kind === 'bot' ? 1 : 0)).toBeGreaterThan(0)
  })

  it('a line of fire runs to the first wall, not just the 12 cells where a computer enemy fires often', () => {
    const { env, scene } = arena([0, 1], {}, '1', 6)
    clearField(scene)
    place(scene, 0, 32, 180, 'left')
    place(scene, 1, 64, 0, 'down')
    const me = env.step([null, null], 1).observation.views![0].tanks.find((t) => t.player === 0)!
    expect(me.drives!.right.lines.map((l) => l.tankId)).toContain(scene.players[1].tank.tankId)
  })

  it('WHERE TO SHOOT FROM counts a far line of fire on the way, as DRIVING does', () => {
    const { env, scene } = arena([0, 1, 2], {}, '1', 6)
    clearField(scene)
    place(scene, 0, 64, 160, 'left')
    place(scene, 1, 120, 16, 'down') // a far line across the way right
    place(scene, 2, 160, 40, 'left') // the target: reached by driving right
    const me = env.step([null, null, null], 1).observation.views![0].tanks.find((t) => t.player === 0)!
    expect(me.drives!.right.lines.map((l) => l.tankId)).toContain(scene.players[1].tank.tankId)
    const spot = me.shots!.find((x) => x.tankId === scene.players[2].tank.tankId && x.drive === 'right')
    if (spot != null) expect(spot.crosses).toContain(scene.players[1].tank.tankId)
    expect(me.shots!.length).toBeGreaterThan(0)
  })

  it('a bullet with another tank in the way says so', () => {
    const { env, scene } = arena([0, 1, 2], {}, '1', 6)
    clearField(scene)
    place(scene, 0, 64, 150, 'up')
    place(scene, 1, 64, 110, 'left')
    place(scene, 2, 64, 40, 'down')
    const obs = run(env, 3, 4, { 2: { fire: true } }).observation
    const threats = obs.views![0].tanks.find((t) => t.player === 0)!.threats!
    expect(threats.length).toBe(1)
    expect(threats[0].inWay).toBe(scene.players[1].tank.tankId)
    const nearer = obs.views![1].tanks.find((t) => t.player === 1)!.threats!
    expect(nearer[0].inWay).toBeNull()
  })

  it('working out the hints changes nothing in the game', () => {
    const script = (i: number, t: number): PlayerAction => ({ move: (['up', 'left', 'down', 'right'] as const)[(i + (t >> 5)) % 4], fire: (t + i) % 7 === 0 })
    const with_ = arena(FFA, { views: true }, '1', 8)
    const without = arena(FFA, { views: false }, '1', 8)
    let kills = 0
    for (let t = 0; t < 900; t += 1) {
      const a = with_.env.step(FFA.map((i) => script(i, t)), 1).observation
      const b = without.env.step(FFA.map((i) => script(i, t)), 1).observation
      expect(a.tanks.map((x) => [x.player, x.x, x.y])).toEqual(b.tanks.map((x) => [x.player, x.x, x.y]))
      expect(a.arena!.kills).toEqual(b.arena!.kills)
      kills = a.arena!.deaths.reduce((x, y) => x + y, 0)
    }
    expect(kills).toBeGreaterThan(0)
    expect(without.env.step(FFA.map(() => null), 1).observation.views).toBeUndefined()
  })

  it('what the rules say about coming back: 1.2 s, then a shield of about 2 s, using up a spare life', () => {
    const { env, scene } = arena([0, 1], {}, '1', 6)
    clearField(scene)
    place(scene, 0, 64, 64, 'right')
    place(scene, 1, 96, 64, 'left')
    expect(scene.players[1].state.lives).toBe(2)
    run(env, 2, 1, { 0: { fire: true } })
    let t = 0
    while (scene.players[1].tank != null && t < 120) {
      env.step([{ fire: false }, null], 1)
      t += 1
    }
    expect(scene.players[1].tank).toBeNull()
    let back = 0
    while (scene.players[1].tank == null && back < 300) {
      env.step([null, null], 1)
      back += 1
    }
    expect(back).toBe(72)
    expect(scene.players[1].state.lives).toBe(1)
    let shield = 0
    while (scene.players[1].tank.helmetDuration > 0 && shield < 400) {
      env.step([null, null], 1)
      shield += 1
    }
    expect(shield).toBeGreaterThanOrEqual(120)
    expect(shield).toBeLessThanOrEqual(150)
  })

  it('every one of the 35 maps has room for 7 tanks', () => {
    for (let stage = 1; stage <= 35; stage += 1) {
      const { obs } = arena(FFA, { views: false }, String(stage), 6)
      expect(obs.tanks.length).toBe(7)
    }
  })
})

describe('arena: one against two', () => {
  const sides = (eagles: boolean, teams = [0, 1, 1]) => arena(teams, { starts: 'sides', respawn: 'start', eagles, views: false }, '1', 6)

  it('starts at opposite ends, the lone tank at the bottom or the top', () => {
    const { obs } = sides(false)
    expect(P(obs, 0)!.y).toBeGreaterThan(150)
    expect(P(obs, 0)!.direction).toBe('up')
    expect(P(obs, 1)!.y).toBeLessThan(50)
    expect(P(obs, 2)!.y).toBeLessThan(50)
    expect(P(obs, 1)!.direction).toBe('down')
    expect(P(obs, 1)!.x).not.toBe(P(obs, 2)!.x)
    const flipped = sides(false, [1, 0, 0]).obs
    expect(P(flipped, 0)!.y).toBeLessThan(50)
    expect(P(flipped, 1)!.y).toBeGreaterThan(150)
  })

  it("a teammate's bullet freezes and doesn't kill; an opponent's kills", () => {
    const { env, scene } = sides(false)
    clearField(scene)
    place(scene, 0, 16, 16, 'up')
    place(scene, 1, 100, 150, 'up')
    place(scene, 2, 100, 60, 'up')
    let last = run(env, 3, 1, { 1: { fire: true } })
    for (let t = 0; t < 40 && last.observation.arena!.freezes[1] === 0; t += 1) last = env.step([null, null, null], 1)
    expect(last.observation.arena!.freezes).toEqual([0, 1, 0])
    expect(last.observation.arena!.kills[1]).toEqual([0, 0, 0])
    expect(scene.players[2].tank.frozenTimeout).toBeGreaterThan(0)
    expect(last.observation.arena!.deaths).toEqual([0, 0, 0])
  })

  it('what the rules say about a frozen tank: it can turn and fire, not drive, and a shield blocks the freeze', () => {
    const { env, scene } = sides(false)
    clearField(scene)
    place(scene, 0, 16, 16, 'up')
    place(scene, 1, 100, 150, 'up')
    place(scene, 2, 100, 60, 'up')
    const tank = scene.players[2].tank
    const fireAtTeammate = () => {
      let last = run(env, 3, 1, { 1: { fire: true } })
      for (let t = 0; t < 60 && last.observation.bullets.length > 0; t += 1) last = env.step([null, { fire: false }, null], 1)
      return last
    }
    expect(fireAtTeammate().observation.arena!.freezes[1]).toBe(1)
    expect(tank.frozenTimeout).toBeGreaterThan(0)
    const y = tank.y
    env.step([null, null, { move: 'up', fire: true }], 6)
    expect(tank.y).toBe(y)
    expect(scene.bullets.some((b: { tankId: number; dead: boolean }) => b.tankId === tank.tankId && !b.dead)).toBe(true)
    env.step([null, null, { move: 'left', fire: false }], 2)
    expect(tank.direction).toBe('left')
    env.step([null, null, { move: 'stop', fire: false }], 70)
    expect(tank.frozenTimeout).toBe(0)
    place(scene, 2, 100, 60, 'up')
    tank.helmetDuration = 5000
    env.step([null, { move: 'stop', fire: false }, { move: 'stop', fire: false }], 30)
    expect(fireAtTeammate().observation.bullets.length).toBe(0)
    expect(tank.frozenTimeout).toBe(0)
  })

  it('a destroyed tank comes back at its own start', () => {
    const { env, scene, obs } = sides(false)
    const start = { x: P(obs, 0)!.x, y: P(obs, 0)!.y }
    clearField(scene)
    place(scene, 0, 100, 150, 'up')
    place(scene, 1, 100, 60, 'down')
    place(scene, 2, 16, 16, 'right')
    let last = run(env, 3, 1, { 1: { fire: true } })
    for (let t = 0; t < 400 && !(P(last.observation, 0) != null && last.observation.arena!.deaths[0] === 1); t += 1) last = env.step([null, null, null], 1)
    expect(last.observation.arena!.deaths[0]).toBe(1)
    expect({ x: P(last.observation, 0)!.x, y: P(last.observation, 0)!.y }).toEqual(start)
  })

  it('with no eagles, a side wins when the other is out of lives', () => {
    const { env, scene } = arena([0, 1, 1], { starts: 'sides', respawn: 'start', lives: 1, views: false }, '1', 6)
    clearField(scene)
    expect(scene.map.eagle).toBeNull()
    place(scene, 0, 100, 150, 'up')
    place(scene, 1, 100, 60, 'up')
    place(scene, 2, 16, 150, 'up')
    let last = run(env, 3, 1, { 0: { fire: true } })
    for (let t = 0; t < 120 && last.observation.arena!.kills[0][1] === 0; t += 1) last = env.step([null, null, null], 1)
    expect(last.info.result).toBeNull()
    place(scene, 0, 100, 150, 'left')
    place(scene, 2, 16, 150, 'up')
    last = env.step([{ fire: true }, null, null], 1)
    for (let t = 0; t < 120 && last.info.result == null; t += 1) last = env.step([null, null, null], 1)
    expect(last.info.result).toBe('team0')
  })

  it('with eagles, a shot at the top eagle wins it for the bottom side, and one at the bottom eagle for the top', () => {
    const a = sides(true)
    clearField(a.scene)
    a.scene.map.eagle = a.scene.map.eagle ?? { x: 96, y: 192 }
    place(a.scene, 0, TOP_EAGLE.x, TOP_EAGLE.y + 60, 'up')
    place(a.scene, 1, 16, 16, 'up')
    place(a.scene, 2, 180, 16, 'up')
    a.scene.map.steels.fill(false)
    for (let row = TOP_EAGLE.y / 8; row < (TOP_EAGLE.y + TOP_EAGLE.height) / 8; row += 1) {
      for (let col = TOP_EAGLE.x / 8; col < (TOP_EAGLE.x + TOP_EAGLE.width) / 8; col += 1) a.scene.map.steels[row * 26 + col] = true
    }
    let last = run(a.env, 3, 1, { 0: { fire: true } })
    for (let t = 0; t < 120 && last.info.result == null; t += 1) last = a.env.step([null, null, null], 1)
    expect(last.info.result).toBe('team0')

    const b = sides(true)
    clearField(b.scene)
    const eagle = b.scene.map.eagle
    place(b.scene, 0, 16, 180, 'up')
    place(b.scene, 1, eagle.x, eagle.y - 60, 'down')
    place(b.scene, 2, 180, 16, 'up')
    last = run(b.env, 3, 1, { 1: { fire: true } })
    for (let t = 0; t < 120 && last.info.result == null; t += 1) last = b.env.step([null, null, null], 1)
    expect(last.info.result).toBe('team1')
  })

  it('rejects settings that make no sense', () => {
    const env = new BattleCityEnv()
    const tryIt = (players: 'agent'[], a: Record<string, unknown>) => () => env.reset({ players, text: false, arena: { teams: [0, 1], ...a } as never })
    expect(tryIt(['agent'], {})).toThrow()
    expect(tryIt(['agent', 'agent'], { eagles: true })).toThrow()
    expect(tryIt(['agent', 'agent', 'agent'], {})).toThrow()
  })
})
