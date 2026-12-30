/**
 * Arena mode: 2 to 7 agent tanks and no enemy tanks, for the new rules the user proposed on 2026-11-06.
 *
 * Every tank belongs to a team, given per player slot. A bullet from another team destroys a tank and counts a kill for
 * whoever fired it. A bullet from a teammate freezes it, as in the co-op game, and a tank's own bullets never hurt it.
 *
 * - The free-for-all: every tank is its own team, on the stage's map with no eagle. They start at random open spots,
 *   and a destroyed tank comes back at a random spot chosen by safeSpot.
 * - One against two: two teams on a map that is the same from both sides, starting at opposite ends and coming back at
 *   their own starts, with or without the two eagles of a duel.
 *
 * The game ends at the time limit, when one team is left, or (with eagles) when an eagle is hit. Random spots come from
 * their own seeded streams, one a tank, apart from the engine's randomness, so a game replays exactly and one tank's
 * restart doesn't change where another comes back.
 *
 * The vendored engine is not edited: as in versus.ts, the scene's hit, spawn, life-lending and judging steps are
 * replaced on that one scene instance.
 */
import type BattleScene from '../../battle-city/src/engine/BattleScene'
import { BULLET_OFFSET } from '../../battle-city/src/engine/ai/lane'
import { BULLET_SIZE, FIELD_SIZE, PLAYER_SPAWN_POS, TANK_SIZE } from '../../battle-city/src/engine/constants'
import type Bullet from '../../battle-city/src/engine/entities/Bullet'
import type Tank from '../../battle-city/src/engine/entities/Tank'
import type TerrainMap from '../../battle-city/src/engine/map/TerrainMap'
import { getDirectionInfo, testCollide, type Rect } from '../../battle-city/src/engine/physics/geometry'
import { seededRandom } from '../../battle-city/src/engine/random'
import type { Direction, Point } from '../../battle-city/src/engine/types'
import type { Observation, TankObservation } from './env'
import { dodges, driveViews, playerSight, shotSpots, threatsTo, type AimView } from './perception'
import { applyVersusRules, hitTopEagle, turned, turnTerrain } from './versus'

export interface ArenaOptions {
  /** One team number per player slot; 0 and 1 for two teams. Every slot alone is a free-for-all. */
  teams: number[]
  /** Tanks each slot has in all, the first included. Default 3. */
  lives?: number
  /** Where tanks start: random open spots, or at opposite ends (two teams only). Default 'random'. */
  starts?: 'random' | 'sides'
  /** Where a destroyed tank comes back. Default 'random'. */
  respawn?: 'random' | 'start'
  /** A duel's two eagles (two teams, 'sides' only): team 0 defends the bottom one, team 1 the top. Default false. */
  eagles?: boolean
  /** With random starts, which start each slot takes: slot i takes start (i + rotation) mod n. Default 0. */
  rotation?: number
  /** Work out each player's hints every observation. Default true; scripts that don't read them can skip the cost. */
  views?: boolean
}

export type ArenaResult = 'team0' | 'team1' | 'last_standing' | 'draw'

/** How far apart random starts are, in px: the first of these that fits every tank. */
const START_GAPS = [96, 80, 64, 48, 32, 16]
/** A restart stays this far from every other tank, in px, when it can. */
export const RESPAWN_GAP_PX = 48
const GRID = 8
const SEED_STARTS = 0xa7e4a
const SEED_RESPAWN = 0x5a1f3

const box = (p: Point): Rect => ({ x: p.x, y: p.y, width: TANK_SIZE, height: TANK_SIZE })
const apart = (a: Point, b: Point) => Math.max(Math.abs(a.x - b.x), Math.abs(a.y - b.y))

/** A tank fits here now: no brick, steel, water or ice under it, and clear of the map's eagle if it has one. */
function fits(map: TerrainMap, p: Point): boolean {
  const r = box(p)
  if (map.collideBrick(r, -0.02) || map.collideSteel(r, -0.02) || map.collideRiver(r, -0.02)) return false
  for (let y = p.y + 4; y < p.y + TANK_SIZE; y += GRID) {
    for (let x = p.x + 4; x < p.x + TANK_SIZE; x += GRID) {
      if (map.isSnowAt(x, y)) return false
    }
  }
  const e = map.eagle
  return e == null || apart(p, e) >= TANK_SIZE
}

/** Spots on the 8-px grid that belong to the map's largest open area, brick counting as open since it can be shot away. */
export function arenaSpots(map: TerrainMap): Point[] {
  const key = (x: number, y: number) => y * FIELD_SIZE + x
  const passable = new Map<number, Point>()
  for (let y = 0; y <= FIELD_SIZE - TANK_SIZE; y += GRID) {
    for (let x = 0; x <= FIELD_SIZE - TANK_SIZE; x += GRID) {
      const r = box({ x, y })
      if (!map.collideSteel(r, -0.02) && !map.collideRiver(r, -0.02)) passable.set(key(x, y), { x, y })
    }
  }
  const seen = new Set<number>()
  let largest: Point[] = []
  for (const [start, first] of passable) {
    if (seen.has(start)) continue
    const area: Point[] = []
    const queue = [first]
    seen.add(start)
    while (queue.length > 0) {
      const p = queue.pop()!
      area.push(p)
      for (const [dx, dy] of [[GRID, 0], [-GRID, 0], [0, GRID], [0, -GRID]]) {
        const k = key(p.x + dx, p.y + dy)
        const q = passable.get(k)
        if (q != null && !seen.has(k)) {
          seen.add(k)
          queue.push(q)
        }
      }
    }
    if (area.length > largest.length) largest = area
  }
  return largest.filter((p) => fits(map, p))
}

function shuffled<T>(items: T[], random: () => number): T[] {
  const out = [...items]
  for (let i = out.length - 1; i > 0; i -= 1) {
    const j = Math.floor(random() * (i + 1))
    ;[out[i], out[j]] = [out[j], out[i]]
  }
  return out
}

/** n random open spots, as far apart as they can be from the list of gaps. Depends only on the map and the seed. */
export function randomStarts(map: TerrainMap, n: number, seed: number): Point[] {
  const spots = arenaSpots(map)
  for (const gap of START_GAPS) {
    const order = shuffled(spots, seededRandom((seed ^ SEED_STARTS) >>> 0))
    const chosen: Point[] = []
    for (const p of order) {
      if (chosen.every((q) => apart(p, q) >= gap)) chosen.push(p)
      if (chosen.length === n) return chosen
    }
  }
  throw new Error(`this map has no room for ${n} tanks`)
}

/** The way a new tank faces from a spot: toward the middle of the map, along the axis it is furthest off. */
export function faceMiddle(p: Point): Direction {
  const mid = (FIELD_SIZE - TANK_SIZE) / 2
  const dx = mid - p.x
  const dy = mid - p.y
  if (Math.abs(dx) > Math.abs(dy)) return dx > 0 ? 'right' : 'left'
  return dy >= 0 ? 'down' : 'up'
}

/** Is there a clear straight line between these two tank boxes, with no brick or steel in between? */
export function clearLine(map: TerrainMap, a: Point, b: Point): boolean {
  const overlapX = Math.abs(a.x - b.x) < TANK_SIZE
  const overlapY = Math.abs(a.y - b.y) < TANK_SIZE
  if (!overlapX && !overlapY) return false
  const between: Rect = overlapX
    ? { x: Math.max(a.x, b.x), y: Math.min(a.y, b.y) + TANK_SIZE, width: TANK_SIZE - Math.abs(a.x - b.x), height: Math.abs(a.y - b.y) - TANK_SIZE }
    : { x: Math.min(a.x, b.x) + TANK_SIZE, y: Math.max(a.y, b.y), width: Math.abs(a.x - b.x) - TANK_SIZE, height: TANK_SIZE - Math.abs(a.y - b.y) }
  if (between.width <= 0 || between.height <= 0) return true
  return !map.collideBrick(between, -0.02) && !map.collideSteel(between, -0.02)
}

/**
 * Where a destroyed tank comes back: a random open spot, away from the other tanks and out of their straight lines. Each
 * test is dropped in turn if the map has nowhere that passes it, so a spot is always found.
 */
export function safeSpot(map: TerrainMap, others: Point[], random: () => number): Point {
  const spots = shuffled(arenaSpots(map), random)
  const clear = (p: Point) => others.every((q) => apart(p, q) >= TANK_SIZE)
  const far = (p: Point) => others.every((q) => apart(p, q) >= RESPAWN_GAP_PX)
  const hidden = (p: Point) => others.every((q) => !clearLine(map, p, q))
  return (
    spots.find((p) => clear(p) && far(p) && hidden(p)) ??
    spots.find((p) => clear(p) && far(p)) ??
    spots.find(clear) ??
    spots[0]
  )
}

interface Slot {
  tank: Tank | null
  flicker: { tank: Tank } | null
  respawnTimer: number
  state: { lives: number; spawnPos: Point }
}

export interface ArenaState {
  teams: number[]
  /** Kills per slot, and who killed whom: kills[a][b] is how many times a destroyed b. */
  kills: number[][]
  /** Times each slot has been destroyed. */
  deaths: number[]
  /** Each slot's own bullets that froze a teammate. */
  freezes: number[]
  starts: Point[]
  /** Every tank id ever seen, with its slot, so a bullet keeps its owner after its tank is gone. */
  owners: Map<number, number>
}

/** Set the map and rules on a scene that hasn't started. The scene's player states must already exist. */
export function applyArenaRules(scene: BattleScene, options: ArenaOptions, seed: number): ArenaState {
  const s = scene as unknown as {
    players: Slot[]
    applyHit(hit: { bullet: { side: string; tankId: number }; target: Tank }): void
    killPlayer(slot: unknown): void
    spawnPlayer(slot: unknown): void
    borrowLives(input: unknown): void
    judge(): void
    tanks: Tank[]
    flickers: { tank: Tank }[]
    killInfo: Record<string, number>[]
  }
  const n = s.players.length
  const { teams, lives = 3, starts: startKind = 'random', respawn = 'random', eagles = false, rotation = 0 } = options
  const engineSpawn = s.spawnPlayer.bind(s)
  const engineHit = s.applyHit.bind(s)
  if (eagles) {
    turnTerrain(scene.map, 'duel')
    applyVersusRules(scene, 'duel', 'respawn', false, false) // tells when a bullet hits the top eagle
  } else {
    if (startKind === 'sides') turnTerrain(scene.map, 'collect')
    scene.map.eagle = null
    scene.map.version += 1
  }
  s.borrowLives = () => {}
  s.judge = () => {} // the environment decides how an arena game ends (arenaResult)

  let starts: Point[]
  if (startKind === 'sides') {
    const seats = [PLAYER_SPAWN_POS.player1, PLAYER_SPAWN_POS.player2]
    const used = [0, 0]
    starts = teams.map((team) => {
      const seat = seats[used[team]++]
      return team === 0 ? seat : turned(seat)
    })
  } else {
    const spots = randomStarts(scene.map, n, seed)
    starts = spots.map((_, i) => spots[(i + rotation) % n])
  }
  const facing = (slot: number, p: Point): Direction =>
    startKind === 'sides' ? (teams[slot] === 0 ? 'up' : 'down') : faceMiddle(p)

  const state: ArenaState = {
    teams: [...teams],
    kills: teams.map(() => teams.map(() => 0)),
    deaths: teams.map(() => 0),
    freezes: teams.map(() => 0),
    starts,
    owners: new Map(),
  }
  const streams = teams.map((_, i) => seededRandom((seed ^ SEED_RESPAWN ^ Math.imul(i + 1, 0x9e3779b1)) >>> 0))
  s.players.forEach((p, i) => {
    p.state.lives = lives
    p.state.spawnPos = starts[i]
  })
  const firstSpawn = teams.map(() => true)
  s.spawnPlayer = (slot) => {
    const p = slot as Slot
    const i = s.players.indexOf(p)
    if (!firstSpawn[i] && respawn === 'random') {
      const others = s.players.flatMap((o) => {
        const t = o === p ? null : (o.tank ?? o.flicker?.tank ?? null)
        return t != null && t.alive ? [{ x: t.x, y: t.y }] : []
      })
      p.state.spawnPos = safeSpot(scene.map, others, streams[i])
    }
    firstSpawn[i] = false
    engineSpawn(slot)
    if (p.flicker != null) {
      p.flicker.tank.direction = facing(i, p.state.spawnPos)
      state.owners.set(p.flicker.tank.tankId, i)
    }
  }
  s.applyHit = (hit) => {
    if (hit.bullet.side !== 'player' || hit.target.side !== 'player') return engineHit(hit)
    const from = state.owners.get(hit.bullet.tankId)
    const to = state.owners.get(hit.target.tankId)
    if (from == null || to == null || !hit.target.alive || from === to) return undefined
    if (teams[from] === teams[to]) {
      state.freezes[from] += 1
      return engineHit(hit) // the co-op game's rule: a teammate's bullet freezes
    }
    const slot = s.players.find((p) => p.tank === hit.target)
    if (slot == null) return undefined
    s.killPlayer(slot)
    state.kills[from][to] += 1
    state.deaths[to] += 1
    s.killInfo[from].basic += 1 // so the step's events and the players' kills count it, as for an enemy tank
    return undefined
  }
  return state
}

const isOut = (p: Slot) => p.tank == null && p.flicker == null && p.state.lives <= 0 && p.respawnTimer <= 0

/** How the game has ended after this tick, or null while it goes on. The time limit is the environment's. */
export function arenaResult(scene: BattleScene, options: ArenaOptions): ArenaResult | null {
  const players = (scene as unknown as { players: Slot[] }).players
  const left = new Set(options.teams.filter((_, i) => !isOut(players[i])))
  if (options.eagles) {
    const lost0 = scene.map.eagleBroken || !left.has(0)
    const lost1 = hitTopEagle(scene) || !left.has(1)
    if (lost0 && lost1) return 'draw'
    if (lost0) return 'team1'
    if (lost1) return 'team0'
    return null
  }
  if (left.size === 0) return 'draw'
  if (left.size > 1) return null
  if (new Set(options.teams).size === 2) return left.has(0) ? 'team0' : 'team1'
  return 'last_standing'
}

function as<T extends Tank | Bullet>(t: T, side: 'player' | 'bot'): T {
  return Object.assign(Object.create(t) as T, { side })
}

/** A tank as an enemy for the hints. A frozen tank can still fire here, so unlike a frozen computer enemy it keeps its line of fire. */
const enemy = (t: Tank): Tank => Object.assign(as(t, 'bot'), { frozenTimeout: 0 })

/** The first other tank between a bullet and `me` now, which the bullet would hit first; the hints' lanes count only terrain. */
function tankInWay(bullet: Bullet, me: Tank, live: Tank[]): number | null {
  const { axis, delta } = getDirectionInfo(bullet.direction)
  const [lo, hi] = delta > 0 ? [bullet[axis] + BULLET_SIZE, me[axis]] : [me[axis] + TANK_SIZE, bullet[axis]]
  if (hi <= lo) return null
  const between: Rect =
    axis === 'x'
      ? { x: lo, y: bullet.y, width: hi - lo, height: BULLET_SIZE }
      : { x: bullet.x, y: lo, width: BULLET_SIZE, height: hi - lo }
  const hit = live
    .filter((t) => t !== me && t.tankId !== bullet.tankId && testCollide({ x: t.x, y: t.y, width: TANK_SIZE, height: TANK_SIZE }, between, -0.01))
    .sort((a, b) => (delta > 0 ? a[axis] - b[axis] : b[axis] - a[axis]))
  return hit[0]?.tankId ?? null
}

/**
 * What one player is shown. The game isn't turned for anyone: each reads the same coordinates. The hints are worked out
 * with perception.ts, every tank of another team standing in for an enemy and its bullets as the ones to dodge. Teammates
 * stay on the player's side.
 */
export function arenaView(obs: Observation, scene: BattleScene, viewer: number, state: ArenaState, stepMs: number): Observation {
  const { teams, owners } = state
  const live = scene.tanks.filter((t) => t.alive && t.side === 'player' && owners.has(t.tankId))
  const me = live.find((t) => owners.get(t.tankId) === viewer) ?? null
  const hostile = (t: Tank) => teams[owners.get(t.tankId)!] !== teams[viewer]
  const hints = new Map<number, Partial<TankObservation>>()
  if (me != null) {
    const tanks = live.map((t) => (hostile(t) ? enemy(t) : t))
    const bullets = scene.bullets
      .filter((b) => !b.dead)
      .map((b) => as(b, teams[owners.get(b.tankId) ?? viewer] !== teams[viewer] ? 'bot' : 'player'))
    hints.set(me.tankId, {
      sight: playerSight(scene.map, tanks, me),
      threats: threatsTo(scene.map, tanks, bullets, me, stepMs).map((threat) => {
        const bullet = scene.bullets.find((b) => b.bulletId === threat.bulletId)
        return { ...threat, inWay: bullet == null ? null : tankInWay(bullet, me, live) }
      }),
      shots: shotSpots(scene.map, tanks, me, stepMs, FIELD_SIZE),
      // A model can fire at any range, so a line of fire runs as far as its first wall, not just where a computer enemy fires often.
      drives: driveViews(scene.map, tanks, me, FIELD_SIZE),
    })
  }
  for (const t of live) {
    if (t === me) continue
    // What this tank would hit first: its own enemies stand in as enemies, whoever they are.
    const mine = teams[owners.get(t.tankId)!]
    const seen = live.map((o) => (o === t || teams[owners.get(o.tankId)!] === mine ? o : enemy(o)))
    const aim: AimView = { ...playerSight(scene.map, seen, t)[t.direction as Direction] }
    if (me != null && hostile(t) && aim.kind === 'bot' && aim.tankId === me.tankId) {
      const cross = getDirectionInfo(t.direction).axis === 'x' ? 'y' : 'x'
      aim.dodges = dodges(scene.map, live.map((o) => (hostile(o) ? enemy(o) : o)), me, cross, t[cross] + BULLET_OFFSET, stepMs)
    }
    hints.set(t.tankId, { aim })
  }
  const place = (o: TankObservation) => (o.player === viewer ? 0 : 1)
  const tanks = [...obs.tanks]
    .sort((a, b) => place(a) - place(b) || (a.player ?? 0) - (b.player ?? 0))
    .map((t) => ({ ...t, ...hints.get(t.id) }))
  return { ...obs, tanks, views: undefined, arena: obs.arena == null ? undefined : { ...obs.arena, viewer } }
}
