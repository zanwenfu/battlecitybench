/**
 * What each player is shown in versus mode. P1 sees the game as it is; P2 sees it turned 180 degrees about the
 * centre, so each player starts at the bottom, defends the base there and attacks the one at the top, and the
 * same code builds both views. In a view, player 0 is the one reading it and player 1 the opponent.
 *
 * The hints are worked out in the view with perception.ts, the other tank standing in for an enemy: its exact box
 * in lines of fire (perception gives a teammate 2 px of margin), its bullets as the ones to dodge. Both bases are
 * steel blocks there, which is what they are to a bullet or a tank (the engine's eagle stops both the same way),
 * so a line of fire ends at a base as at steel and `base` says whose it is.
 */
import type BattleScene from '../../battle-city/src/engine/BattleScene'
import { BULLET_OFFSET } from '../../battle-city/src/engine/ai/lane'
import { BULLET_SIZE, FIELD_SIZE, STEEL_POWER, TANK_SIZE } from '../../battle-city/src/engine/constants'
import type Bullet from '../../battle-city/src/engine/entities/Bullet'
import PowerUp from '../../battle-city/src/engine/entities/PowerUp'
import * as spots from '../../battle-city/src/engine/ai/spots'
import type Tank from '../../battle-city/src/engine/entities/Tank'
import TerrainMap from '../../battle-city/src/engine/map/TerrainMap'
import type { ParsedStage } from '../../battle-city/src/engine/map/parseStage'
import { borderCollisionRect, explosionPosFromRects, getMBR, spreadBullet } from '../../battle-city/src/engine/physics/bullet-collision'
import { getDirectionInfo, isPerpendicular, round8, testCollide, type Rect } from '../../battle-city/src/engine/physics/geometry'
import { terrainSnapshot } from '../../battle-city/src/engine/snapshot'
import { bulletStartPosition } from '../../battle-city/src/engine/systems/fire'
import type { Direction, Point } from '../../battle-city/src/engine/types'
import { bulletInterval, bulletLimit, bulletPower, bulletSpeed, moveSpeed } from '../../battle-city/src/engine/values'
import type { BulletObservation, Observation, PlayerObservation, TankObservation } from './env'
import {
  canSlide,
  dodges,
  driveViews,
  inLineOf,
  laneStrip,
  pickupRoutes,
  playerSight,
  routeSearch,
  type Leg,
  shotSpots,
  spawnSight,
  threatsTo,
  turnedPosition,
  view,
  type AimView,
  type LaneView,
} from './perception'
import { BOTTOM_EAGLE, MIRROR_EDGE_PX, MIRROR_SHIFT_PX, pairPlaces, setSteel, TOP_EAGLE, TOP_EAGLE_CELLS, turned, VERSUS_SPAWNS, type VersusGame } from './versus'

const DIRECTIONS: Direction[] = ['up', 'down', 'left', 'right']
const FLIP: Record<Direction, Direction> = { up: 'down', down: 'up', left: 'right', right: 'left' }
const EPS = 0.01
/** Where each start position is in a view: the reader's at the bottom, the opponent's at the top. */
const VIEW_SPAWNS = [VERSUS_SPAWNS[0], turned(VERSUS_SPAWNS[0])]

/** Whose base a line of fire ends at, for the player reading the view. */
export type BaseSide = 'yours' | 'theirs'

export interface VersusLaneView extends LaneView {
  /** The steel it stops at is a base: the reader's own (bottom) or the opponent's (top). */
  base?: BaseSide
  /** With hit times (prompt versus-4), for a line to the other tank's base: shootTicks from facing this way. */
  shootTicks?: number | null
}

/** A spot one straight drive away from which a bullet, once the tank turns 90 degrees, reaches a base. */
export interface BaseShot {
  drive: Direction
  /** Pixels to the spot. Stopping within 4 px of it is enough: the turn snaps the tank onto it. */
  distance: number
  /** Ticks to get there and face the base: turning to drive, driving, turning to face. */
  ticks: number
  face: Direction
  x: number
  y: number
  /** Brick layers (4 px each, about one shot apiece) in front of the base, its own wall included. */
  bricks: number
  /** Pixels from the tank's front edge to the base. */
  shot: number
  /** The other tank's line of fire (up to the first wall) covers the spot. */
  intoLineOf: number[]
  /** With hit times (prompt versus-4): shootTicks from the spot, so ticks + shootTicks is when a bullet hits the base. */
  shootTicks?: number
}

/** Copy `t` as perception should see it: the same tank, on the other side (an enemy to the one looking). */
function as<T extends Tank | Bullet>(t: T, side: 'player' | 'bot'): T {
  return Object.assign(Object.create(t) as T, { side })
}

/** The view's terrain: P2's turned, with both bases (in a duel) as the steel blocks they are to bullets and tanks. */
function viewMap(map: TerrainMap, turn: boolean, game: VersusGame): TerrainMap {
  const cells = (c: boolean[]) => (turn ? [...c].reverse() : [...c])
  const view = new TerrainMap({
    bricks: cells(map.bricks),
    steels: cells(map.steels),
    rivers: cells(map.rivers),
    snows: cells(map.snows),
    forests: cells(map.forests),
    eagle: null,
  } as unknown as ParsedStage)
  if (game === 'duel') {
    setSteel(view, BOTTOM_EAGLE, true)
    setSteel(view, TOP_EAGLE, true)
  }
  return view
}

function turnedTank(t: Tank): Tank {
  const copy = Object.assign(Object.create(Object.getPrototypeOf(t)) as Tank, t)
  const at = turned(t)
  const snapped = turned({ x: t.rx, y: t.ry })
  return Object.assign(copy, { x: at.x, y: at.y, rx: snapped.x, ry: snapped.y, direction: FLIP[t.direction] })
}

function turnedBullet(b: Bullet): Bullet {
  const copy = Object.assign(Object.create(Object.getPrototypeOf(b)) as Bullet, b)
  const at = turned(b, BULLET_SIZE)
  const last = turned({ x: b.lastX, y: b.lastY }, BULLET_SIZE)
  return Object.assign(copy, { x: at.x, y: at.y, lastX: last.x, lastY: last.y, direction: FLIP[b.direction] })
}

function turnedPowerUp(p: PowerUp): PowerUp {
  return Object.assign(Object.create(Object.getPrototypeOf(p)) as PowerUp, p, turned(p))
}

/** A copy of tank `t` put back at a start position, facing `direction` (where a hit in the race sends it). */
function atStart(t: Tank, at: Point, direction: Direction): Tank {
  return Object.assign(Object.create(Object.getPrototypeOf(t)) as Tank, t, { x: at.x, y: at.y, rx: at.x, ry: at.y, direction })
}

/** The race: where to wait for the next pair of power-ups (versusView, when no power-up on the map is the reader's to take
 * first). */
export interface WaitingSpot {
  x: number
  y: number
  /** Ticks to the nearer power-up of a pair from the spot, averaged over the places a pair can appear. */
  average: number
  /** The same from where the tank is now. */
  here: number
  /** How many pairs of places there are. */
  places: number
  /** The drives there (through brick where quicker), and their ticks. */
  legs: Leg[]
  ticks: number
}

/** Ticks from `tank` to the nearer of each pair of places (pickup routes through brick), averaged; null if some pair
 * that `need` says is reachable can't be reached from here. Also returns which pairs were reached. */
function nearerAverage(map: TerrainMap, tank: Tank, ups: PowerUp[], stepMs: number, need: boolean[] | null) {
  const ticks = new Map(pickupRoutes(map, tank, ups, stepMs, true).map((r) => [`${r.x},${r.y}`, r.ticks]))
  let sum = 0
  let n = 0
  const reached: boolean[] = []
  for (let i = 0; i < ups.length; i += 2) {
    const t = Math.min(ticks.get(`${ups[i].x},${ups[i].y}`) ?? Infinity, ticks.get(`${ups[i + 1].x},${ups[i + 1].y}`) ?? Infinity)
    reached.push(t < Infinity)
    if (t === Infinity) {
      if (need != null && need[i / 2]) return null
      continue
    }
    sum += t
    n += 1
  }
  return n === 0 ? null : { average: sum / n, reached }
}

/** Per scene and reader: the best place to wait found for a map version (it depends on the terrain only). */
const waitingSpots = new WeakMap<BattleScene, Map<number, { version: number; spot: Point | null; average: number }>>()

/**
 * The race: the grid spot, on a 16-px lattice, from which the nearer power-up of a pair is quickest to reach on average
 * over the places a pair can appear (pickup routes through brick, a tank facing up there), with the drives from `tank`
 * to it. Worked out once per terrain version for each reader; only spots that reach every pair `tank` reaches count.
 */
function waitingSpot(scene: BattleScene, viewer: number, map: TerrainMap, tank: Tank, stepMs: number): WaitingSpot | null {
  const places = pairPlaces(map)
  const ups = places.flatMap(([p, q]) => [new PowerUp('star', p.x, p.y), new PowerUp('star', q.x, q.y)])
  const here = nearerAverage(map, tank, ups, stepMs, null)
  if (here == null) return null
  let byReader = waitingSpots.get(scene)
  if (byReader == null) waitingSpots.set(scene, (byReader = new Map()))
  let best = byReader.get(viewer)
  if (best == null || best.version !== scene.map.version) {
    best = { version: scene.map.version, spot: null, average: Infinity }
    for (const s of spots.buildSpots(map)) {
      const row = spots.getRow(s.t)
      const col = s.t - row * spots.N
      if (!s.canPass || row % 2 === 0 || col % 2 === 0) continue
      const at = spots.spotToTankPos(s.t)
      const r = nearerAverage(map, atStart(tank, at, 'up'), ups, stepMs, here.reached)
      if (r != null && r.average < best.average - EPS) best = { ...best, spot: at, average: r.average }
    }
    byReader.set(viewer, best)
  }
  if (best.spot == null) return null
  const goal = best.spot
  const search = routeSearch(map, tank, stepMs, true)
  let state = -1
  for (let h = 0; h < 4; h += 1) {
    const st = spots.getTankSpot(goal) * 4 + h
    if (search.cost[st] < (state === -1 ? Infinity : search.cost[state]) - EPS) state = st
  }
  const there = Math.abs(tank.x - goal.x) < 0.5 && Math.abs(tank.y - goal.y) < 0.5
  if (!there && state === -1) return null
  const legs = there ? [] : search.route(state, 0)
  return { ...goal, average: best.average, here: here.average, places: places.length, legs, ticks: there ? 0 : search.ticks(legs) }
}

/** A stand-in tank at a start position, as an enemy to the one looking, so no tank id is used up. */
function ghost(at: Point): Tank {
  return {
    alive: true,
    side: 'bot',
    tankId: -1,
    direction: 'up',
    x: at.x,
    y: at.y,
    rx: at.x,
    ry: at.y,
    rect: () => ({ x: at.x, y: at.y, width: TANK_SIZE, height: TANK_SIZE }),
  } as unknown as Tank
}

const box = (at: Point): Rect => ({ x: at.x, y: at.y, width: TANK_SIZE, height: TANK_SIZE })

/** Mark a line of fire that ends at a base's steel. */
function withBase(lane: LaneView, from: Point, direction: Direction): VersusLaneView {
  if (lane.kind !== 'steel') return lane
  const strip = laneStrip(from, direction, lane.distance, lane.distance + 4)
  if (testCollide(strip, BOTTOM_EAGLE, -EPS)) return { ...lane, base: 'yours' }
  if (testCollide(strip, TOP_EAGLE, -EPS)) return { ...lane, base: 'theirs' }
  return lane
}

/** With `clock` (hit times), the lines to `target`, the other tank's base, also get shootTicks. */
function sightOf(map: TerrainMap, tanks: Tank[], tank: Tank, clock: ShotClock | null = null, target: BaseSide = 'theirs'): Record<Direction, VersusLaneView> {
  const sight = playerSight(map, tanks, tank)
  const out = {} as Record<Direction, VersusLaneView>
  for (const d of DIRECTIONS) {
    const from = turnedPosition(tank, d)
    out[d] = withBase(sight[d], from, d)
    if (clock != null && out[d].base === target) out[d].shootTicks = clock(tank, from, d, target === 'theirs' ? TOP_EAGLE : BOTTOM_EAGLE)
  }
  return out
}

/** A bullet of shootTicks's own: the engine's Bullet without its id, so trying shots uses none of the game's ids. */
function trialBullet(at: Point, direction: Direction, speed: number, power: number) {
  return {
    direction,
    speed,
    power,
    x: at.x,
    y: at.y,
    lastX: at.x,
    lastY: at.y,
    dead: false,
    rect(): Rect {
      return { x: this.x, y: this.y, width: BULLET_SIZE, height: BULLET_SIZE }
    },
    lastRect(): Rect {
      return { x: this.lastX, y: this.lastY, width: BULLET_SIZE, height: BULLET_SIZE }
    },
  }
}

/**
 * Ticks from when `tank`, standing at `at` facing `face` with its gun ready, fires as often as the gun allows until it
 * hits a base, counting the tick it first fires as 1: one shot per brick layer, each next shot waiting for the reload
 * and for a free bullet (the last one landing), so far brick takes longer than near brick. It plays the shots out with
 * the engine's own rules on a copy of the game's terrain (the engine's frame, not a view: the muzzle offsets are not
 * symmetric about the centre) with no tanks: the fire rule of systems/fire.ts (cooldown, bullets in flight) and the
 * bullet steps of systems/bullet.ts (move; then the eagle, brick, steel and the map edge for every bullet; then each
 * blast's spread of broken brick). `target` is whose base: P1's is the engine's eagle, broken when a blast's spread
 * reaches it; P2's is the steel block whose cells a bullet's swept box reaches (versus.ts). With `mirrored` versus rules,
 * the shooter is P2 when the target is P1's base and its bullets leave from the mirror image of P1's muzzle, and P2's
 * base breaks by the spread rule too. Null if no bullet gets there within `limit` ticks.
 */
export function shootTicks(
  map: TerrainMap,
  tank: Tank,
  at: Point,
  face: Direction,
  target: 0 | 1,
  stepMs: number,
  mirrored = false,
  limit = 3600,
): number | null {
  const copy = new TerrainMap({
    bricks: [...map.bricks],
    steels: [...map.steels],
    rivers: map.rivers,
    snows: map.snows,
    forests: map.forests,
    eagle: null,
  } as unknown as ParsedStage)
  const shooter = Object.assign(Object.create(tank) as Tank, { x: at.x, y: at.y, direction: face })
  const { axis, delta } = getDirectionInfo(face)
  const muzzle = bulletStartPosition(shooter)
  // With mirrored rules the shooter is P2 when the target is P1's base: its bullets leave from the mirror image of P1's
  // muzzle, and its terrain lookups take its box MIRROR_EDGE_PX toward the low edges (versus.ts applyVersusRules).
  const p2 = mirrored && target === 0
  if (p2) muzzle[axis === 'x' ? 'y' : 'x'] += MIRROR_SHIFT_PX
  const lookup = (rect: Rect): Rect => (p2 ? { ...rect, x: rect.x - MIRROR_EDGE_PX, y: rect.y - MIRROR_EDGE_PX } : rect)
  const box = target === 0 ? BOTTOM_EAGLE : TOP_EAGLE
  // P1's base (the engine's eagle) stops a bullet that touches it and breaks when a blast's spread reaches it; P2's
  // breaks when a bullet's swept box reaches its steel, or as P1's with mirrored rules.
  const bySpread = target === 0 || mirrored
  const border = borderCollisionRect(FIELD_SIZE)
  let bullets: ReturnType<typeof trialBullet>[] = []
  let cooldown = 0
  for (let tick = 1; tick <= limit; tick += 1) {
    // systems/fire.ts, fireTank, with the fire button held.
    let next = cooldown <= 0 ? 0 : cooldown - stepMs
    if (cooldown <= 0 && bullets.length < bulletLimit(shooter)) {
      bullets.push(trialBullet(muzzle, face, bulletSpeed(shooter), bulletPower(shooter)))
      next = bulletInterval(shooter)
    }
    cooldown = next
    // systems/bullet.ts, updateBullets: move them all, find each one's hits, then settle them.
    for (const b of bullets) {
      b.lastX = b.x
      b.lastY = b.y
      b[axis] += delta * b.speed * stepMs
    }
    let hit = false
    const found = bullets.map((b) => {
      const mbr = getMBR(b.lastRect(), b.rect())
      const rects: Rect[] = []
      if (bySpread && testCollide(box, mbr)) rects.push(box)
      for (const t of copy.brickIndicesIn(lookup(mbr))) rects.push(copy.brickRectAt(t))
      for (const t of copy.steelIndicesIn(lookup(mbr))) {
        rects.push(copy.steelRectAt(t))
        if (!bySpread && TOP_EAGLE_CELLS.has(t)) hit = true
      }
      if (b.x <= 0 || b.x + BULLET_SIZE >= FIELD_SIZE || b.y <= 0 || b.y + BULLET_SIZE >= FIELD_SIZE) rects.push(border)
      return rects
    })
    if (hit) return tick
    bullets.forEach((b, i) => {
      if (found[i].length === 0) return
      b.dead = true
      Object.assign(b, explosionPosFromRects(b as unknown as Bullet, found[i]))
      const spread = spreadBullet(b as unknown as Bullet)
      copy.removeBricks(copy.brickIndicesIn(spread))
      if (b.power >= STEEL_POWER) copy.removeSteels(copy.steelIndicesIn(spread))
      if (bySpread && testCollide(box, spread)) hit = true
    })
    if (hit) return tick
    bullets = bullets.filter((b) => !b.dead)
  }
  return null
}

/** shootTicks for a spot in a view, `base` the view's TOP_EAGLE or BOTTOM_EAGLE: worked out in the game's frame. */
export type ShotClock = (tank: Tank, at: Point, face: Direction, base: Rect) => number | null

function shotClock(game: TerrainMap, turn: boolean, stepMs: number, mirrored: boolean): ShotClock {
  return (tank, at, face, base) =>
    shootTicks(game, tank, turn ? turned(at) : at, turn ? FLIP[face] : face, (base === TOP_EAGLE) !== turn ? 1 : 0, stepMs, mirrored)
}

/**
 * The spots one straight drive away from which `tank`'s bullet, after a 90-degree turn, reaches `base`, like
 * perception's shotSpots. Only the spots nothing beats on both counts are kept: the quickest first, then each
 * further one with fewer brick layers in the way. With `clock` (prompt versus-4), each gets its shootTicks and the
 * counts are when a bullet hits the base (ticks + shootTicks) and how soon the tank is there: the quickest hit
 * first, then each further one the tank reaches sooner.
 */
export function baseShots(map: TerrainMap, tanks: Tank[], tank: Tank, base: Rect, stepMs: number, clock: ShotClock | null = null): BaseShot[] {
  const found: BaseShot[] = []
  const perTick = moveSpeed(tank) * stepMs
  for (const drive of DIRECTIONS) {
    const { axis, delta } = getDirectionInfo(drive)
    const from = turnedPosition(tank, drive)
    const turn = tank.direction === drive ? 0 : 1
    for (let step = 1; ; step += 1) {
      const target = round8(from[axis]) + delta * 8 * step
      const amount = target - from[axis]
      if (!canSlide(map, tanks, tank, from, axis, amount)) break
      const at: Point = { ...from, [axis]: target }
      for (const face of DIRECTIONS) {
        if (!isPerpendicular(face, drive)) continue
        const lane = view(map, tanks, tank, at, face)
        if (lane.kind !== 'steel' || !testCollide(laneStrip(at, face, lane.distance, lane.distance + 4), base, -EPS)) continue
        found.push({
          drive,
          distance: Math.round(Math.abs(amount) * 100) / 100,
          ticks: turn + Math.ceil(Math.abs(amount) / perTick - EPS) + 1,
          face,
          x: at.x,
          y: at.y,
          bricks: lane.bricks,
          shot: lane.distance,
          intoLineOf: inLineOf(map, tanks, box(at)),
        })
      }
    }
  }
  const kept: BaseShot[] = []
  if (clock != null) {
    const timed = found.flatMap((s) => {
      const shoot = clock(tank, s, s.face, base)
      return shoot == null ? [] : [{ ...s, shootTicks: shoot }]
    })
    timed.sort((a, b) => a.ticks + a.shootTicks - (b.ticks + b.shootTicks) || a.ticks - b.ticks)
    for (const spot of timed) if (kept.length === 0 || spot.ticks < kept[kept.length - 1].ticks) kept.push(spot)
    return kept
  }
  found.sort((a, b) => a.ticks - b.ticks || a.bricks - b.bricks)
  for (const spot of found) if (kept.length === 0 || spot.bricks < kept[kept.length - 1].bricks) kept.push(spot)
  return kept
}

/** The quickest way, of any number of straight drives, to a spot from which a tank's bullets reach a base. */
export interface BaseRoute {
  /** The drives to the spot (the last one ends on it; Leg.bricks: brick layers shot through on the way). */
  legs: Leg[]
  /** The spot, and the way to face there. */
  x: number
  y: number
  face: Direction
  /** Brick layers between the spot and the base, about one shot each. */
  bricks: number
  /** Pixels from the tank's front at the spot to the base. */
  shot: number
  /** Ticks to drive there and face the base. */
  ticks: number
  /** Ticks to shoot through the brick layers in the way once there: one reload each, or with `clock` (prompt
   * versus-4) shootTicks, until a bullet hits the base. */
  shootTicks: number
}

/**
 * The quickest route of straight drives (as pickupRoutes: on the AI's grid, other tanks and ice not counted; with
 * `dig`, through brick too, but never firing toward `own`, the tank's own base) to a spot from which `tank`, turned to
 * face `base`, has a line to it through brick only; quickest counting the drive, the turn and one reload per brick
 * layer still in the shot's way, or with `clock` (prompt versus-4) until a bullet hits the base (shootTicks).
 * Null when none.
 */
export function baseRoute(
  map: TerrainMap,
  tank: Tank,
  base: Rect,
  stepMs: number,
  dig = false,
  own: Rect | null = null,
  clock: ShotClock | null = null,
): BaseRoute | null {
  const search = routeSearch(map, tank, stepMs, dig, own)
  const reload = Math.ceil(bulletInterval(tank) / stepMs - EPS)
  // Spots one drive or more away; turning where the tank stands is LINES OF FIRE's.
  let best: BaseRoute | null = null
  let bestScore = Infinity
  const candidates: { legs: Leg[]; at: Point; face: Direction; lane: LaneView; ticks: number; least: number }[] = []
  for (let state = 0; state < search.states; state += 1) {
    if (search.cost[state] === Infinity) continue
    const at = search.at(Math.floor(state / 4))
    for (const face of DIRECTIONS) {
      // Only lines that can reach the base: within a tank's width of it across, and facing toward it.
      const vertical = face === 'up' || face === 'down'
      if (vertical ? Math.abs(at.x - base.x) > TANK_SIZE : Math.abs(at.y - base.y) > TANK_SIZE) continue
      if ((face === 'up' && at.y < base.y) || (face === 'down' && at.y > base.y)) continue
      if ((face === 'left' && at.x < base.x) || (face === 'right' && at.x > base.x)) continue
      const lane = view(map, [], tank, at, face)
      if (lane.kind !== 'steel' || !testCollide(laneStrip(at, face, lane.distance, lane.distance + 4), base, -EPS)) continue
      const legs = search.route(state, 0)
      const ticks = search.ticks(legs) + (DIRECTIONS[state % 4] === face ? 0 : 1)
      if (clock != null) {
        // At least a reload per layer, and at least the flight to the base: play out the shots only where that could win.
        const flight = Math.floor(lane.distance / (bulletSpeed(tank) * stepMs))
        candidates.push({ legs, at, face, lane, ticks, least: ticks + Math.max(lane.bricks * reload, flight) })
        continue
      }
      const score = ticks + lane.bricks * reload
      if (score < bestScore - EPS || (Math.abs(score - bestScore) <= EPS && best != null && legs.length < best.legs.length)) {
        bestScore = score
        best = { legs, x: at.x, y: at.y, face, bricks: lane.bricks, shot: lane.distance, ticks, shootTicks: lane.bricks * reload }
      }
    }
  }
  // In search order among equal lower bounds, as above.
  candidates.sort((a, b) => a.least - b.least)
  for (const { legs, at, face, lane, ticks, least } of candidates) {
    if (least > bestScore + EPS) break
    const shoot = clock!(tank, at, face, base)
    if (shoot == null) continue
    const score = ticks + shoot
    if (score < bestScore - EPS || (Math.abs(score - bestScore) <= EPS && best != null && legs.length < best.legs.length)) {
      bestScore = score
      best = { legs, x: at.x, y: at.y, face, bricks: lane.bricks, shot: lane.distance, ticks, shootTicks: shoot }
    }
  }
  return best
}

/**
 * The view of one player. `obs` is the engine-frame observation (players, tanks and bullets as the snapshot has
 * them); `owners` gives the player slot of every player tank id seen so far, so a bullet whose tank is gone
 * still has an owner; `broken` is whether P1's and P2's bases have been hit.
 */
export function versusView(
  obs: Observation,
  scene: BattleScene,
  viewer: 0 | 1,
  owners: Map<number, number>,
  broken: [boolean, boolean],
  stepMs: number,
  game: VersusGame = 'duel',
  routes = false,
  hitTimes = false,
  mirrored = false,
): Observation {
  const turn = viewer === 1
  const other = 1 - viewer
  const rel = (slot: number) => (slot === viewer ? 0 : 1)
  const at = <T extends { x: number; y: number }>(p: T, size?: number): T => (turn ? { ...p, ...turned(p, size) } : p)
  const facing = (d: Direction) => (turn ? FLIP[d] : d)
  const map = viewMap(scene.map, turn, game)
  const clock = hitTimes && game === 'duel' ? shotClock(scene.map, turn, stepMs, mirrored) : null

  const live = (slot: number) => {
    const id = obs.players[slot].tankId
    const tank = scene.tanks.find((t) => t.tankId === id && t.alive)
    return tank == null ? null : turn ? turnedTank(tank) : tank
  }
  const me = live(viewer)
  const them = live(other)
  const bullets = scene.bullets.filter((b) => !b.dead).map((b) => (turn ? turnedBullet(b) : b))
  // In reading order (top to bottom, left to right), so both players list a symmetric pair the same way.
  const byPlace = <T extends { x: number; y: number }>(a: T, b: T) => a.y - b.y || a.x - b.x
  const powerUps = scene.powerUps.filter((p) => !p.dead).map((p) => (turn ? turnedPowerUp(p) : p)).sort(byPlace)
  // Each tank's own bullets are 'player' and the other's 'bot', as perception expects from an enemy.
  const bulletsFor = (slot: number) => bullets.map((b) => as(b, owners.get(b.tankId) === slot ? 'player' : 'bot'))

  const hints = new Map<number, Partial<TankObservation>>()
  // The race: no power-up on the map is the reader's to take first, by both tanks' quickest routes.
  const nothingFirst = (mine: { x: number; y: number; ticks: number }[], theirs: { x: number; y: number; ticks: number }[] | null) =>
    !mine.some((r) => theirs == null || !theirs.some((o) => o.x === r.x && o.y === r.y && o.ticks <= r.ticks))
  if (me != null) {
    const tanks = them == null ? [me] : [me, as(them, 'bot')]
    hints.set(me.tankId, {
      sight: sightOf(map, tanks, me, clock),
      threats: threatsTo(map, tanks, bulletsFor(viewer), me, stepMs),
      shots: shotSpots(map, tanks, me, stepMs),
      drives: driveViews(map, tanks, me),
      // The race's routes may shoot through brick (most of its power-ups have some under them).
      pickups: pickupRoutes(map, me, powerUps, stepMs, game === 'collect'),
      // The race: the same routes from the tank's start, where a hit sends it.
      ...(game === 'collect' ? { pickupsFromStart: pickupRoutes(map, atStart(me, VIEW_SPAWNS[0], 'up'), powerUps, stepMs, true) } : {}),
      ...(game === 'duel'
        ? {
            baseShots: baseShots(map, tanks, me, TOP_EAGLE, stepMs, clock),
            ...(routes ? { baseRoute: baseRoute(map, me, TOP_EAGLE, stepMs, true, BOTTOM_EAGLE, clock) } : {}),
          }
        : {}),
    })
  }
  if (them != null) {
    const tanks = me == null ? [them] : [them, as(me, 'bot')]
    const sight = sightOf(map, tanks, them, clock, 'yours')
    const aim: AimView = { ...sight[them.direction] }
    if (me != null && aim.kind === 'bot') {
      // The reader's sideways moves out of the opponent's line of fire.
      const cross = getDirectionInfo(them.direction).axis === 'x' ? 'y' : 'x'
      aim.dodges = dodges(map, [me, as(them, 'bot')], me, cross, them[cross] + BULLET_OFFSET, stepMs)
    }
    hints.set(them.tankId, {
      sight,
      aim,
      threats: threatsTo(map, tanks, bulletsFor(other), them, stepMs),
      pickups: pickupRoutes(map, them, powerUps, stepMs, game === 'collect'),
      ...(game === 'collect' ? { pickupsFromStart: pickupRoutes(map, atStart(them, VIEW_SPAWNS[1], 'down'), powerUps, stepMs, true) } : {}),
      ...(game === 'duel'
        ? {
            baseShots: baseShots(map, tanks, them, BOTTOM_EAGLE, stepMs, clock),
            ...(routes ? { baseRoute: baseRoute(map, them, BOTTOM_EAGLE, stepMs, true, TOP_EAGLE, clock) } : {}),
          }
        : {}),
    })
  }

  if (game === 'collect' && me != null) {
    const mine = hints.get(me.tankId)!
    const theirs = them == null ? null : hints.get(them.tankId)!.pickups ?? []
    if (nothingFirst(mine.pickups ?? [], theirs)) mine.waiting = waitingSpot(scene, viewer, map, me, stepMs)
  }

  // The reader's tank first.
  const order = (t: TankObservation) => (t.player == null ? 2 : rel(t.player))
  const tanks: TankObservation[] = [...obs.tanks].sort((a, b) => order(a) - order(b)).map((t) => {
    const { sight: _s, threats: _t, shots: _h, drives: _d, pickups: _p, guards: _g, aim: _a, ...plain } = t
    return {
      ...plain,
      ...at(t),
      direction: facing(t.direction),
      intent: null,
      player: t.player == null ? null : rel(t.player),
      ...hints.get(t.id),
    }
  })
  const bulletViews: BulletObservation[] = obs.bullets.map((b) => {
    const slot = owners.get(b.tankId)
    return { ...b, ...at(b, BULLET_SIZE), direction: facing(b.direction), ...(slot == null ? {} : { owner: rel(slot) }) }
  })
  // With mirrored rules, in reading order as the power-ups, so both views list the same bullets alike (games played
  // before keep the engine's order, as their texts had it).
  if (mirrored) bulletViews.sort(byPlace)
  const players: PlayerObservation[] = [viewer, other].map((slot, i) => {
    const p = obs.players[slot]
    if (p.spawn == null) return { ...p }
    // Where it reappears in this view, what a bullet from there would hit, and whether the other tank is aimed there.
    const spawn = VIEW_SPAWNS[i]
    const rival = i === 0 ? them : me
    const aimedBy: { tankId: number; distance: number; bricks: number }[] = []
    if (rival != null) {
      const lane = view(map, [ghost(spawn)], rival, rival, rival.direction)
      if (lane.kind === 'bot' && lane.tankId === -1) aimedBy.push({ tankId: rival.tankId, distance: lane.distance, bricks: lane.bricks })
    }
    const sight = spawnSight(map, rival == null ? [] : [as(rival, 'bot')], spawn)
    return { ...p, spawn: { ...spawn, reappearIn: p.spawn.reappearIn, sight, aimedBy } }
  })

  return {
    ...obs,
    players,
    tanks,
    bullets: bulletViews,
    // A power-up taken this tick is still in the snapshot until the next tick removes it.
    powerUps: obs.powerUps.filter((p) => scene.powerUps.some((u) => !u.dead && u.x === p.x && u.y === p.y)).map((p) => at(p)).sort(byPlace),
    // In reading order, as the power-ups, so a pair appearing at once is listed alike in both views.
    spawning: obs.spawning.map((s) => at(s)).sort(byPlace),
    ...(game === 'duel'
      ? {
          eagle: { x: BOTTOM_EAGLE.x, y: BOTTOM_EAGLE.y, broken: broken[viewer] },
          topEagle: { x: TOP_EAGLE.x, y: TOP_EAGLE.y, broken: broken[other] },
        }
      : { eagle: null, collected: [obs.collected?.[viewer] ?? 0, obs.collected?.[other] ?? 0] }),
    terrain: terrainSnapshot(map),
    text: undefined,
    views: undefined,
  }
}
