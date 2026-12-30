/**
 * Facts an agent would otherwise have to work out from the grid: what a bullet fired from a tank
 * would hit first, which enemy bullets are on course to hit a player tank, and how to get out of
 * a bullet's way. Built on the same lane scan and checks the game's own AI uses, so it agrees with
 * the engine's geometry.
 */
import type { AIContext } from '../../battle-city/src/engine/ai/controller'
import {
  BULLET_OFFSET,
  BULLET_WIDTH,
  openLane,
  scanLane,
  type LaneHitKind,
} from '../../battle-city/src/engine/ai/lane'
import { counterFire } from '../../battle-city/src/engine/ai/self-defense'
import * as spots from '../../battle-city/src/engine/ai/spots'
import { BLOCK_SIZE, BULLET_SIZE, FIELD_SIZE, TANK_SIZE } from '../../battle-city/src/engine/constants'
import type Bullet from '../../battle-city/src/engine/entities/Bullet'
import type PowerUp from '../../battle-city/src/engine/entities/PowerUp'
import type Tank from '../../battle-city/src/engine/entities/Tank'
import type TerrainMap from '../../battle-city/src/engine/map/TerrainMap'
import { getDirectionInfo, isInField, isPerpendicular, round8, testCollide, type Rect } from '../../battle-city/src/engine/physics/geometry'
import type { Direction, Point } from '../../battle-city/src/engine/types'
import { bulletInterval, bulletLimit, bulletSpeed, moveSpeed } from '../../battle-city/src/engine/values'
import { engineFacts } from './facts'

/** What a bullet fired from a tank, facing one direction, hits first. */
export interface LaneView {
  /** bot / player tank, the eagle (or the brick wall right around it), steel, or the map edge. */
  kind: LaneHitKind
  /** Pixels from the tank's front edge to what it hits. */
  distance: number
  /**
   * Brick layers (4 px each, about one shot apiece) the bullet must break through before reaching
   * `kind`. Counted in 4-px steps from the tank's front, so it can be off by one when the tank isn't
   * on the 4-px grid.
   */
  bricks: number
  /** Pixels to the first brick when bricks > 0: the bullet's first actual hit. Otherwise null. */
  brickDistance: number | null
  /** The tank it hits, when kind is bot or player. */
  tankId: number | null
}

/** One way to sidestep out of a bullet lane. */
export interface Dodge {
  direction: Direction
  /** Pixels to move until no part of the tank is in the lane. */
  distance: number
  /** Ticks needed, including a turn tick when the tank doesn't already face that way. */
  ticks: number
  /** Nothing (terrain, eagle, map edge, another tank) is in the way. */
  clear: boolean
  /** Enemies whose line of fire (up to the first wall) covers the spot this dodge ends on. */
  intoLineOf: number[]
  /**
   * Out of an enemy's line of fire (AimView.dodges only): a shot that enemy fires within this many
   * frames from now still hits the tank while it makes this move; one fired later misses.
   */
  window?: number
}

export interface Threat {
  bulletId: number
  /** Ticks until the bullet reaches the tank if the tank doesn't move. */
  ticks: number
  /**
   * Facing the bullet and firing right now would put your bullet in its path, so the two cancel:
   * the gun is ready and lines up with it, counting the grid snap of a 90-degree turn.
   * The same check the game's autopilot uses (ai/self-defense.ts counterFire).
   */
  canShootDown: boolean
  /** Your gun lines up with the bullet once you face it (whether or not it can fire right now). */
  lineUp: boolean
  /** A player bullet already flying the other way in the same lane, so the two should cancel first. */
  cancelledBy: number | null
  /** Arena games: the first other tank between the bullet and this tank now, which it would hit first. */
  inWay?: number | null
  /** The two sideways moves out of the bullet's lane. */
  dodges: Dodge[]
}

/** An enemy's aim at a player tank, with the sideways moves out of its line of fire. */
export interface AimView extends LaneView {
  dodges?: Dodge[]
  /**
   * When aimed at a player: px between this enemy's bullet path and the path of a bullet the player
   * fires back after turning to face it (the turn's snap included). The two bullets meet and cancel
   * only when this is at most BULLET_SIZE (3); otherwise they pass each other and both can hit.
   */
  replyOffset?: number
  /**
   * When aimed at a player who can shoot back (turn to face this enemy and fire, with nothing in
   * between): a shot this enemy fires within this many frames from now still hits the player even
   * though it fires first and keeps firing (0: none can). Within BULLET_SIZE, its bullets meet the
   * player's; otherwise they pass each other, and a bullet outlives the tank that fired it. Null when
   * the player's shot back would not hit it (something in between), its gun is busy with a bullet in
   * flight, or the enemy takes more than one hit.
   */
  shootWindow?: number | null
}

/**
 * A spot one straight drive away from which a player's first hit, once it turns 90 degrees, is an
 * enemy with nothing in between: drive `drive` for `distance` px, then face `face`.
 */
export interface ShotSpot {
  /** The enemy the shot would hit, where it is now. */
  tankId: number
  drive: Direction
  /** Pixels to the spot. Stopping within 4 px of it is enough: the turn snaps the tank onto it. */
  distance: number
  /** Ticks to get there and face the enemy: turning to drive, driving, turning to face. */
  ticks: number
  face: Direction
  /** The tank's top-left corner at the spot. */
  x: number
  y: number
  /** Pixels from the tank's front edge to the enemy, from the spot. */
  shot: number
  /** Enemies whose line of fire (up to the first wall) covers the spot; may include the target. */
  intoLineOf: number[]
  /** Enemies whose close line of fire (see `closeLanes`) the drive to the spot enters; may include the target. */
  crosses: number[]
}

/** An enemy's close line of fire that driving one way would take the tank into. */
export interface LineAhead {
  tankId: number
  /** Px of driving until the tank is in the line (0: it is already). */
  enter: number
}

/** What driving one way would mean, from where the tank is (after the grid snap of a 90-degree turn). */
export interface DriveView {
  /** Px the tank can drive before brick, steel, water, the eagle or the map edge stops it (tanks not counted). */
  free: number
  /** Close enemy lines of fire the tank would enter within `free`, nearest first. */
  lines: LineAhead[]
  /** The tank's centre is on ice where this drive starts: it slides on past where it stops (see ICE). */
  ice: boolean
  /** Enemies whose box the tank's box would come within CLOSE_GAP px of within `free`, nearest first. */
  near: LineAhead[]
}

/**
 * Ice, measured in the engine (env.test.ts "ice"): a drive on ice goes about overshootPx past where it was told
 * to stop, and at least minPx in all; a turn at its end (then_face) happens only after more than lockPx, and the
 * slide then carries on the new way. The engine: SNOW_SLIDE_START, SNOW_SLIDE_LOCK in systems/movement.ts.
 */
export const ICE = { minPx: 16, overshootPx: 7.75, lockPx: 8 }
/** Enemies within this many px (box to box) can shoot a player before it can answer again (prompt "TOO CLOSE"). */
export const CLOSE_GAP = 16

/** A spot that covers one side of the eagle: the player's tank there stands between the eagle and shots from that side. */
export interface GuardPost {
  side: 'top' | 'bottom' | 'left' | 'right'
  /** The tank's top-left corner at the post, and the way to face there (away from the eagle). */
  x: number
  y: number
  face: Direction
  /** Straight drives to get there (empty when already there); null when driving can't reach it. */
  legs: Leg[] | null
  ticks: number | null
}

const DIRECTIONS: Direction[] = ['up', 'down', 'left', 'right']
const EPS = 0.01
/** lane.ts widens the lane by this much for teammates, so the target search does the same. */
const FRIENDLY_MARGIN = 2

/** Where the tank's gun would be after turning to `direction`: a 90-degree turn snaps it to the grid. */
export function turnedPosition(tank: Tank, direction: Direction): Point {
  return isPerpendicular(direction, tank.direction) ? { x: tank.rx, y: tank.ry } : { x: tank.x, y: tank.y }
}

/** The nearest tank of `kind` overlapping the bullet lane in front of `from`: the one scanLane hit. */
function laneTarget(
  tanks: Tank[],
  self: Tank,
  from: Point,
  direction: Direction,
  kind: LaneHitKind,
): number | null {
  if (kind !== 'bot' && kind !== 'player') return null
  const { axis, delta } = getDirectionInfo(direction)
  const cross = axis === 'x' ? 'y' : 'x'
  const margin = kind === 'player' ? FRIENDLY_MARGIN : 0
  const lo = from[cross] + BULLET_OFFSET - margin
  const hi = lo + BULLET_WIDTH + 2 * margin
  let best: { id: number; distance: number } | null = null
  for (const tank of tanks) {
    if (tank === self || !tank.alive || tank.side !== kind) continue
    if (tank[cross] + TANK_SIZE <= lo || tank[cross] >= hi) continue
    const ahead = delta > 0 ? tank[axis] - (from[axis] + TANK_SIZE) : from[axis] - (tank[axis] + TANK_SIZE)
    if (ahead <= -TANK_SIZE) continue
    if (best == null || ahead < best.distance) best = { id: tank.tankId, distance: ahead }
  }
  return best?.id ?? null
}

/** The bullet lane in front of a tank at `from`, between `start` and `end` px from its front (lane.ts laneRect). */
export function laneStrip(from: Point, direction: Direction, start: number, end: number): Rect {
  const length = end - start
  switch (direction) {
    case 'up':
      return { x: from.x + BULLET_OFFSET, y: from.y - end, width: BULLET_WIDTH, height: length }
    case 'down':
      return { x: from.x + BULLET_OFFSET, y: from.y + TANK_SIZE + start, width: BULLET_WIDTH, height: length }
    case 'left':
      return { x: from.x - end, y: from.y + BULLET_OFFSET, width: length, height: BULLET_WIDTH }
    case 'right':
      return { x: from.x + TANK_SIZE + start, y: from.y + BULLET_OFFSET, width: length, height: BULLET_WIDTH }
  }
}

/**
 * scanLane and openLane step through terrain 4 px at a time and report where the step holding the
 * obstacle starts, which can be up to 4 px short. This measures to the obstacle's actual near edge.
 */
function exactTerrainDistance(map: TerrainMap, from: Point, direction: Direction, approx: number): number {
  const strip = laneStrip(from, direction, approx, approx + 4 + EPS)
  const rects = [
    ...map.brickIndicesIn(strip).map((t) => map.brickRectAt(t)),
    ...map.steelIndicesIn(strip).map((t) => map.steelRectAt(t)),
  ]
  if (rects.length === 0) return approx
  const near = (r: Rect) => {
    switch (direction) {
      case 'up':
        return from.y - (r.y + r.height)
      case 'down':
        return r.y - (from.y + TANK_SIZE)
      case 'left':
        return from.x - (r.x + r.width)
      case 'right':
        return r.x - (from.x + TANK_SIZE)
    }
  }
  return Math.min(approx + 4, Math.max(approx, Math.min(...rects.map(near))))
}

export function view(map: TerrainMap, blockers: Tank[], tank: Tank, from: Point, direction: Direction): LaneView {
  const { hit, bricks } = scanLane(map, blockers, tank, from, direction)
  let distance = hit.distance
  // Tank, eagle-body and map-edge distances are exact already; terrain hits come from the 4-px steps.
  if (hit.kind === 'steel' || hit.kind === 'eagle') distance = exactTerrainDistance(map, from, direction, distance)
  let brickDistance: number | null = null
  if (bricks > 0) {
    // With bricks before the target, the terrain-only open lane ends at the first brick.
    const open = openLane(map, from, direction, FIELD_SIZE)
    const length = open == null ? 0 : getDirectionInfo(direction).axis === 'x' ? open.width : open.height
    brickDistance = Math.round(exactTerrainDistance(map, from, direction, length) * 100) / 100
  }
  return {
    kind: hit.kind,
    distance: Math.round(distance * 1000) / 1000,
    bricks,
    brickDistance,
    tankId: laneTarget(blockers, tank, from, direction, hit.kind),
  }
}

/**
 * A player's bullet is stopped by any tank, so every direction is scanned against all tanks.
 * Directions that need a 90-degree turn are scanned from where the turn's grid snap would put the tank.
 */
export function playerSight(map: TerrainMap, tanks: Tank[], tank: Tank): Record<Direction, LaneView> {
  const sight = {} as Record<Direction, LaneView>
  for (const direction of DIRECTIONS) {
    sight[direction] = view(map, tanks, tank, turnedPosition(tank, direction), direction)
  }
  return sight
}

/**
 * How far in front of an enemy its own fire rule fires often at a player straight ahead (about half the
 * time, against 0.05 otherwise): ai/env.ts determineFire, probed by facts.ts.
 */
const FIRE_RANGE = engineFacts().enemyFireRange.player

/** Each enemy's close line of fire: its bullet lane up to the first wall, at most FIRE_RANGE px long. Frozen enemies have none. */
function closeLanes(map: TerrainMap, tanks: Tank[], range: number = FIRE_RANGE): { tankId: number; lane: Rect }[] {
  const lanes = []
  for (const bot of tanks) {
    if (bot.side !== 'bot' || !bot.alive || bot.frozenTimeout > 0) continue
    const lane = openLane(map, bot, bot.direction, range)
    if (lane == null) continue
    // A bullet reaching the eagle stops there.
    if (map.eagle != null && testCollide(lane, { ...map.eagle, width: BLOCK_SIZE, height: BLOCK_SIZE }, -EPS)) {
      const { axis, delta } = getDirectionInfo(bot.direction)
      const size = axis === 'x' ? 'width' : 'height'
      const end = delta > 0 ? map.eagle[axis] : map.eagle[axis] + BLOCK_SIZE
      if (delta > 0) lane[size] = end - lane[axis]
      else {
        lane[size] = lane[axis] + lane[size] - end
        lane[axis] = end
      }
      if (lane[size] <= 0) continue
    }
    lanes.push({ tankId: bot.tankId, lane })
  }
  return lanes
}

/** Px a tank at `from` drives toward `direction` until it overlaps `lane`; null if it never does within `limit`. */
function enterLane(from: Point, direction: Direction, lane: Rect, limit: number): number | null {
  const { axis, delta } = getDirectionInfo(direction)
  const cross = axis === 'x' ? 'y' : 'x'
  const size = (a: 'x' | 'y') => (a === 'x' ? lane.width : lane.height)
  // Overlapping by more than EPS, as inLineOf's testCollide(lane, box, -EPS).
  if (from[cross] >= lane[cross] + size(cross) - EPS || from[cross] + TANK_SIZE <= lane[cross] + EPS) return null
  const [enter, leave] =
    delta > 0
      ? [lane[axis] - from[axis] - TANK_SIZE, lane[axis] + size(axis) - from[axis]]
      : [from[axis] - lane[axis] - size(axis), from[axis] + TANK_SIZE - lane[axis]]
  if (leave <= EPS || enter > limit - EPS) return null
  return Math.max(0, Math.round(enter * 100) / 100)
}

/** Px a tank at `from` can drive toward `direction` before terrain, the eagle or the map edge stops it. */
function freeDistance(map: TerrainMap, tank: Tank, from: Point, direction: Direction): number {
  const { axis, delta } = getDirectionInfo(direction)
  const front = delta > 0 ? from[axis] + TANK_SIZE : from[axis]
  // Everything that stops a tank lies on the 4-px grid, so the front can only be stopped on it.
  let edge = delta > 0 ? Math.ceil(front / 4 + EPS) * 4 : Math.floor(front / 4 - EPS) * 4
  let free = 0
  for (;;) {
    const amount = Math.abs(edge - front)
    if (!canSlide(map, [], tank, from, axis, delta * amount)) return free
    free = amount
    edge += delta * 4
  }
}

/**
 * For each direction: how far the tank can drive, and which close enemy lines of fire it would enter on
 * the way, for where the enemies are and face now. A drive that needs a 90-degree turn starts from where
 * the turn's grid snap puts the tank.
 */
export function driveViews(map: TerrainMap, tanks: Tank[], tank: Tank, range: number = FIRE_RANGE): Record<Direction, DriveView> {
  const lanes = closeLanes(map, tanks, range)
  const views = {} as Record<Direction, DriveView>
  for (const direction of DIRECTIONS) {
    const from = turnedPosition(tank, direction)
    const free = freeDistance(map, tank, from, direction)
    const lines: LineAhead[] = []
    for (const { tankId, lane } of lanes) {
      const enter = enterLane(from, direction, lane, free + EPS)
      if (enter != null) lines.push({ tankId, enter })
    }
    const near: LineAhead[] = []
    for (const bot of tanks) {
      if (bot.side !== 'bot' || !bot.alive) continue
      const enter = enterNear(from, direction, bot, free + EPS)
      if (enter != null) near.push({ tankId: bot.tankId, enter })
    }
    views[direction] = {
      free: Math.round(free * 100) / 100,
      lines: lines.sort((a, b) => a.enter - b.enter),
      ice: map.isSnowAt(from.x + TANK_SIZE / 2, from.y + TANK_SIZE / 2),
      near: near.sort((a, b) => a.enter - b.enter),
    }
  }
  return views
}

/** Px along the drive at which the tank's box first comes within CLOSE_GAP of `bot`'s box (0: already), or null. */
function enterNear(from: Point, direction: Direction, bot: Tank, limit: number): number | null {
  const { axis, delta } = getDirectionInfo(direction)
  const cross = axis === 'x' ? 'y' : 'x'
  // Across the drive the gap stays the same; along it, it shrinks until the boxes pass.
  const across = Math.max(0, Math.abs(bot[cross] - from[cross]) - TANK_SIZE)
  if (across > CLOSE_GAP) return null
  const ahead = delta * (bot[axis] - from[axis]) // > 0: the enemy is in front
  const along = Math.max(0, Math.abs(ahead) - TANK_SIZE)
  if (along <= CLOSE_GAP) return 0
  if (ahead < 0) return null
  const enter = along - CLOSE_GAP
  return enter <= limit ? Math.round(enter * 100) / 100 : null
}

/** Enemies (not frozen) whose line of fire, up to the first wall, covers a tank-sized box. */
export function inLineOf(map: TerrainMap, tanks: Tank[], box: Rect): number[] {
  return tanks
    .filter((bot) => {
      if (bot.side !== 'bot' || !bot.alive || bot.frozenTimeout > 0) return false
      const lane = openLane(map, bot, bot.direction, FIELD_SIZE)
      return lane != null && testCollide(lane, box, -EPS)
    })
    .map((bot) => bot.tankId)
}

/**
 * For each enemy, the quickest spot one straight drive away from which the tank, after a 90-degree
 * turn, has a clear shot at it (where the enemies are now). The turn snaps the tank to the 8-px grid,
 * so only grid spots are tried; turning in place is left to `playerSight`. Like the autopilot's
 * shooting spots (teammate-brain.ts), but limited to one straight drive. A spot whose drive enters no
 * other enemy's close line of fire beats a quicker one whose drive does.
 */
export function shotSpots(map: TerrainMap, tanks: Tank[], tank: Tank, stepMs: number, range: number = FIRE_RANGE): ShotSpot[] {
  const best = new Map<number, ShotSpot>()
  const lanes = closeLanes(map, tanks, range)
  const risky = (spot: ShotSpot) => spot.crosses.some((id) => id !== spot.tankId)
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
        if (lane.kind !== 'bot' || lane.bricks > 0 || lane.tankId == null) continue
        const ticks = turn + Math.ceil(Math.abs(amount) / perTick - EPS) + 1
        const spot: ShotSpot = {
          tankId: lane.tankId,
          drive,
          distance: Math.round(Math.abs(amount) * 100) / 100,
          ticks,
          face,
          x: at.x,
          y: at.y,
          shot: lane.distance,
          intoLineOf: inLineOf(map, tanks, { x: at.x, y: at.y, width: TANK_SIZE, height: TANK_SIZE }),
          crosses: lanes.filter((l) => enterLane(from, drive, l.lane, Math.abs(amount)) != null).map((l) => l.tankId),
        }
        const known = best.get(lane.tankId)
        if (known != null && (risky(known) === risky(spot) ? known.ticks <= ticks : !risky(known))) continue
        best.set(lane.tankId, spot)
      }
    }
  }
  return [...best.values()].sort((a, b) => a.ticks - b.ticks)
}

/** One straight drive of a route: turn to `direction` if needed, then drive `distance` px. */
export interface Leg {
  direction: Direction
  distance: number
  /** Routes that may shoot through brick (pickupRoutes with dig): the 4-px brick layers in this drive's way, each
   * taking one shot while driving with the gun firing. Left out when there are none. */
  bricks?: number
}

/** The quickest way for a player tank to drive onto a power-up, as straight drives. */
export interface PickupRoute {
  /** The power-up's top-left corner, as in the observation's powerUps list. */
  x: number
  y: number
  legs: Leg[]
  /** Ticks for the whole route, turns included. */
  ticks: number
}

/** Px to drive from `from` toward `direction` until a tank there touches `rect`; null if that line never does. */
function driveToTouch(from: Point, direction: Direction, rect: Rect): number | null {
  const { axis, delta } = getDirectionInfo(direction)
  const cross = axis === 'x' ? 'y' : 'x'
  const size = (a: 'x' | 'y') => (a === 'x' ? rect.width : rect.height)
  // testCollide counts touching edges, so the bounds are inclusive.
  if (from[cross] < rect[cross] - TANK_SIZE || from[cross] > rect[cross] + size(cross)) return null
  const lo = rect[axis] - TANK_SIZE
  const hi = rect[axis] + size(axis)
  const distance = delta > 0 ? lo - from[axis] : from[axis] - hi
  return distance > 0 ? distance : null
}

/** Each drive after the first counts as this much extra driving: the tank stops, and it takes another answer. */
const LEG_COST = 16
/** The next spot of the AI's grid in each direction, or null at the edge. */
const NEXT_SPOT: Record<Direction, spots.DirFn> = { up: spots.up, down: spots.down, left: spots.left, right: spots.right }

/**
 * For each power-up, the quickest route that brings the tank to touch its middle (PowerUp.rect(): the
 * centred 8 x 8 px, where pickup is checked). The route runs on the grid the game's own AI plans its
 * routes on (ai/spots.ts: tank positions 8 px apart, where a tank fits between brick, steel and water),
 * with the eagle added as an obstacle; turning snaps the tank onto that grid, so every drive but the
 * last ends on it. Shortest first, counting each extra drive as LEG_COST px. Other tanks are not
 * counted, because they move, and neither is ice. Power-ups that driving can't reach are left out.
 * With `dig`, drives may also go through brick, one shot per 4-px layer in the way (Leg.bricks; see routeSearch).
 */
export function pickupRoutes(map: TerrainMap, tank: Tank, powerUps: PowerUp[], stepMs: number, dig = false): PickupRoute[] {
  const live = powerUps.filter((p) => !p.dead)
  if (live.length === 0) return []
  const search = routeSearch(map, tank, stepMs, dig)
  const routes: PickupRoute[] = []
  for (const powerUp of live) {
    const target = powerUp.rect()
    let goal = -1
    let goalCost = Infinity
    let shortBy = 0
    // Only the grid spots whose tank touches the middle (end below), in the order of a scan over all states.
    const span = (lo: number, hi: number) => [Math.max(0, Math.ceil((lo + 8) / 8)), Math.min(spots.N - 1, Math.floor((hi + 8) / 8))]
    const [col0, col1] = span(target.x - TANK_SIZE, target.x + target.width)
    const [row0, row1] = span(target.y - TANK_SIZE, target.y + target.height)
    for (let row = row0; row <= row1; row += 1) for (let col = col0; col <= col1; col += 1) for (let h = 0; h < 4; h += 1) {
      const state = (row * spots.N + col) * 4 + h
      if (search.cost[state] === Infinity) continue
      const end = search.at(Math.floor(state / 4))
      if (end.x > target.x + target.width || end.x + TANK_SIZE < target.x) continue
      if (end.y > target.y + target.height || end.y + TANK_SIZE < target.y) continue
      // The tank takes the power-up as soon as it touches the middle, which can be before this spot.
      const direction = DIRECTIONS[state % 4]
      const from = search.legStart(state)
      const touch = driveToTouch(from, direction, target)
      if (touch == null) continue
      const { axis } = getDirectionInfo(direction)
      const overshoot = Math.abs(end[axis] - from[axis]) - touch
      const c = search.cost[state] - overshoot
      if (c < goalCost - EPS || (Math.abs(c - goalCost) <= EPS && search.legs[state] < search.legs[goal])) {
        goal = state
        goalCost = c
        shortBy = overshoot
      }
    }
    if (goal === -1) continue
    const route = search.route(goal, shortBy)
    routes.push({ x: powerUp.x, y: powerUp.y, legs: route, ticks: search.ticks(route) })
  }
  return routes
}

/**
 * Guard posts, one per side of the eagle: the spot right outside the eagle on that side (in the wall's
 * place when it is gone, else just beyond the wall), centred on the eagle and facing away from it, with the
 * quickest route of straight drives there. A player tank there stops bullets fired at the eagle from that
 * side (env.test.ts "guard post"). Other tanks and ice are not counted, as for power-up routes.
 */
export function guardPosts(map: TerrainMap, tank: Tank, stepMs: number): GuardPost[] {
  if (map.eagle == null) return []
  const e = map.eagle
  const sides: { side: GuardPost['side']; face: Direction; posts: Point[] }[] = [
    { side: 'top', face: 'up', posts: [{ x: e.x, y: e.y - TANK_SIZE }, { x: e.x, y: e.y - TANK_SIZE - 8 }] },
    { side: 'bottom', face: 'down', posts: [{ x: e.x, y: e.y + TANK_SIZE }, { x: e.x, y: e.y + TANK_SIZE + 8 }] },
    { side: 'left', face: 'left', posts: [{ x: e.x - TANK_SIZE, y: e.y }, { x: e.x - TANK_SIZE - 8, y: e.y }] },
    { side: 'right', face: 'right', posts: [{ x: e.x + TANK_SIZE, y: e.y }, { x: e.x + TANK_SIZE + 8, y: e.y }] },
  ]
  const search = routeSearch(map, tank, stepMs)
  const out: GuardPost[] = []
  for (const { side, face, posts } of sides) {
    // The nearer post if a tank fits there, else the one a cell further out.
    const post = posts.find((p) => isInField({ ...p, width: TANK_SIZE, height: TANK_SIZE }) && search.isOpen(p))
    if (post == null) continue
    if (Math.abs(tank.x - post.x) < 0.5 && Math.abs(tank.y - post.y) < 0.5) {
      out.push({ side, x: post.x, y: post.y, face, legs: [], ticks: 0 })
      continue
    }
    const spot = spots.getTankSpot(post)
    let goal = -1
    for (let h = 0; h < DIRECTIONS.length; h += 1) {
      const state = spot * 4 + h
      if (search.cost[state] < (goal === -1 ? Infinity : search.cost[goal]) - EPS) goal = state
    }
    if (goal === -1) {
      out.push({ side, x: post.x, y: post.y, face, legs: null, ticks: null })
      continue
    }
    const route = search.route(goal, 0)
    out.push({ side, x: post.x, y: post.y, face, legs: route, ticks: search.ticks(route) + (DIRECTIONS[goal % 4] === face ? 0 : 1) })
  }
  return out
}

/** True when a 4-px piece of the eagle's wall (the 8-px band around it, inside the field) is missing. */
export function eagleWallDamaged(map: TerrainMap): boolean {
  if (map.eagle == null) return false
  const e = map.eagle
  for (let x = e.x - 8; x < e.x + BLOCK_SIZE + 8; x += 4) {
    for (let y = e.y - 8; y < e.y + BLOCK_SIZE + 8; y += 4) {
      if (x >= e.x && x < e.x + BLOCK_SIZE && y >= e.y && y < e.y + BLOCK_SIZE) continue
      const piece = { x, y, width: 4, height: 4 }
      if (!isInField(piece)) continue
      if (!map.collideBrick(piece, -0.1) && !map.collideSteel(piece, -0.1)) return true
    }
  }
  return false
}

/** What the route search needs from a map's terrain, worked out once per map version: which grid spots a tank fits
 * on, and the brick layers in each 8-px step between neighbouring spots (routeSearch). */
interface RouteGrid {
  version: number
  open: boolean[]
  /** Brick layers a tank on spot s moves into stepping one spot in direction h, at s * 4 + h (-1 until worked out). */
  layers: Int8Array
}
const routeGrids = new WeakMap<TerrainMap, Map<boolean, RouteGrid>>()

/**
 * Dijkstra over (spot, heading) states for straight-drive routes from `tank`; see pickupRoutes. With `dig`, a spot
 * where only brick is in the tank's way is open too: driving into it takes one shot per 4-px brick layer the tank's
 * front moves into (a shot from a tank on the grid removes a layer the tank's width, physics/bullet-collision.ts
 * spreadBullet), each costing the gun's reload, and the tank drives on as each layer goes.
 */
export function routeSearch(map: TerrainMap, tank: Tank, stepMs: number, dig = false, holdFireAt: Rect | null = null) {
  const eagle = map.eagle == null ? null : { x: map.eagle.x, y: map.eagle.y, width: BLOCK_SIZE, height: BLOCK_SIZE }
  const at = (t: number): Point => spots.spotToTankPos(t)
  const box = (p: Point): Rect => ({ ...p, width: TANK_SIZE, height: TANK_SIZE })
  // The terrain part is the same for every search on this map version (the eagle doesn't move).
  let grids = routeGrids.get(map)
  if (grids == null) routeGrids.set(map, (grids = new Map()))
  let grid = grids.get(dig)
  if (grid == null || grid.version !== map.version) {
    const fits = spots.buildSpots(map).map((s) => {
      const rect = box(at(s.t))
      if (eagle != null && testCollide(eagle, rect, -EPS)) return false
      if (!dig || s.canPass) return s.canPass
      return isInField(rect) && !map.collideSteel(rect, -0.01) && !map.collideRiver(rect, -0.01)
    })
    grid = { version: map.version, open: fits, layers: new Int8Array(spots.N * spots.N * DIRECTIONS.length).fill(-1) }
    grids.set(dig, grid)
  }
  const open = grid.open
  const stepLayers = grid.layers
  const perTick = moveSpeed(tank) * stepMs
  /** Ticks of shooting per brick layer: the gun's reload (the bullet lands at once, the brick being right ahead). */
  const layerTicks = Math.ceil(bulletInterval(tank) / stepMs - EPS)
  /** The 4-px brick layers a tank at `from` moves into driving `amount` px along `axis` (0 without dig). */
  const layersAhead = (from: Point, axis: 'x' | 'y', amount: number): number => {
    if (!dig) return 0
    let n = 0
    const sign = Math.sign(amount)
    const front = sign > 0 ? from[axis] + TANK_SIZE : from[axis]
    for (let d = 0; d < Math.abs(amount) - EPS; d += 4) {
      const strip: Rect = { ...from, width: TANK_SIZE, height: TANK_SIZE }
      strip[axis] = sign > 0 ? front + d : front - d - Math.min(4, Math.abs(amount) - d)
      strip[axis === 'x' ? 'width' : 'height'] = Math.min(4, Math.abs(amount) - d)
      if (map.collideBrick(strip, -EPS)) n += 1
    }
    return n
  }
  // Search states: (spot, heading), as spot * 4 + heading.
  const states = spots.N * spots.N * DIRECTIONS.length
  const cost = new Array<number>(states).fill(Infinity)
  const px = new Array<number>(states).fill(0)
  const legs = new Array<number>(states).fill(0)
  /** Brick layers shot through on the way to each state (dig only). */
  const dug = new Array<number>(states).fill(0)
  /** The state the current drive started from (the previous drive's end), or -1 for the first drive. */
  const corner = new Array<number>(states).fill(-1)
  const firstFrom = new Map<Direction, Point>()
  const queue: number[] = []
  const offer = (state: number, c: number, p: number, l: number, from: number, layers = 0) => {
    if (c < cost[state] - EPS || (Math.abs(c - cost[state]) <= EPS && l < legs[state])) {
      cost[state] = c
      px[state] = p
      legs[state] = l
      dug[state] = layers
      corner[state] = from
      queue.push(state)
    }
  }
  /** A brick layer's shooting time, as driving px, for the search's cost. */
  const layerPx = layerTicks * perTick
  /** Digging fires the gun the way the tank drives: never toward `holdFireAt` (a player's own base), whatever is in
   * between, when a tank at `from` facing `direction` is lined up with it. */
  const aimsAtHeld = (from: Point, direction: Direction): boolean => {
    if (holdFireAt == null) return false
    const r = holdFireAt
    switch (direction) {
      case 'up': return Math.abs(from.x - r.x) < TANK_SIZE && r.y < from.y
      case 'down': return Math.abs(from.x - r.x) < TANK_SIZE && r.y > from.y
      case 'left': return Math.abs(from.y - r.y) < TANK_SIZE && r.x < from.x
      default: return Math.abs(from.y - r.y) < TANK_SIZE && r.x > from.x
    }
  }
  // The first drive starts from where the tank is (or where turning snaps it), usually off the grid.
  for (const [h, direction] of DIRECTIONS.entries()) {
    const { axis, delta } = getDirectionInfo(direction)
    const from = turnedPosition(tank, direction)
    if (from[axis === 'x' ? 'y' : 'x'] % 8 !== 0) continue
    firstFrom.set(direction, from)
    let stop = round8(from[axis])
    if (delta * (stop - from[axis]) <= EPS) stop += delta * 8
    const amount = stop - from[axis]
    const end = { ...from, [axis]: stop }
    const spot = spots.getTankSpot(end)
    if (canSlide(map, [], tank, from, axis, amount)) {
      if (open[spot]) offer(spot * 4 + h, Math.abs(amount), Math.abs(amount), 1, -1)
    } else if (dig && open[spot] && isInField(box(end)) && !map.collideSteel(box(end), -0.01) && !map.collideRiver(box(end), -0.01)) {
      const layers = layersAhead(from, axis, amount)
      if (layers > 0 && !aimsAtHeld(from, direction)) offer(spot * 4 + h, Math.abs(amount) + layers * layerPx, Math.abs(amount), 1, -1, layers)
    }
  }
  // Dijkstra over the grid; a sorted queue is plenty for 2,704 states.
  const done = new Uint8Array(states)
  while (queue.length > 0) {
    let best = 0
    for (let i = 1; i < queue.length; i += 1) if (cost[queue[i]] < cost[queue[best]]) best = i
    const state = queue.splice(best, 1)[0]
    if (done[state]) continue
    done[state] = 1
    const spot = Math.floor(state / 4)
    for (const [h, direction] of DIRECTIONS.entries()) {
      const next = NEXT_SPOT[direction](spot)
      if (next == null || !open[next]) continue
      const turning = h !== state % 4
      const { axis, delta } = getDirectionInfo(direction)
      if (stepLayers[spot * 4 + h] === -1) stepLayers[spot * 4 + h] = layersAhead(at(spot), axis, delta * 8)
      const layers = stepLayers[spot * 4 + h]
      if (layers > 0 && aimsAtHeld(at(spot), direction)) continue
      offer(next * 4 + h, cost[state] + 8 + (turning ? LEG_COST : 0) + layers * layerPx, px[state] + 8,
        legs[state] + (turning ? 1 : 0), turning ? state : corner[state], dug[state] + layers)
    }
  }

  const drive = (distance: number) => Math.ceil(distance / perTick - EPS)
  const legStart = (state: number): Point =>
    corner[state] === -1 ? firstFrom.get(DIRECTIONS[state % 4])! : at(Math.floor(corner[state] / 4))
  /** The straight drives ending in `goal`, the last one cut short by `cut` px. */
  const route = (goal: number, cut: number): Leg[] => {
    const legsOut: Leg[] = []
    for (let state = goal, c = cut; state !== -1; state = corner[state], c = 0) {
      const direction = DIRECTIONS[state % 4]
      const { axis } = getDirectionInfo(direction)
      const distance = Math.abs(at(Math.floor(state / 4))[axis] - legStart(state)[axis]) - c
      const bricks = dug[state] - (corner[state] === -1 ? 0 : dug[corner[state]])
      legsOut.unshift({ direction, distance: Math.round(distance * 1000) / 1000, ...(bricks > 0 ? { bricks } : {}) })
    }
    return legsOut
  }
  const ticks = (r: Leg[]) =>
    r.reduce((sum, leg, i) => sum + (i === 0 && leg.direction === tank.direction ? 0 : 1) + drive(leg.distance) + (leg.bricks ?? 0) * layerTicks, 0)
  const isOpen = (p: Point) => p.x % 8 === 0 && p.y % 8 === 0 && open[spots.getTankSpot(p)] === true
  return { states, cost, legs, at, legStart, route, ticks, isOpen }
}

/** Enemy bullets pass through other enemies, so only player tanks can block an enemy's aim. */
export function enemyAim(map: TerrainMap, tanks: Tank[], bot: Tank, stepMs: number, bullets: Bullet[] = []): AimView {
  const players = tanks.filter((t) => t.side === 'player')
  const aim: AimView = view(map, players, bot, bot, bot.direction)
  if (aim.kind === 'player') {
    const target = players.find((t) => t.tankId === aim.tankId)
    const cross = getDirectionInfo(bot.direction).axis === 'x' ? 'y' : 'x'
    if (target != null) {
      // Frames its bullet needs to cover the gap (the lane's px from its front to the player); the
      // windows below are fitted to engine duels and pinned by env.test.ts.
      const its = bulletSpeed(bot) * stepMs
      aim.dodges = dodges(map, tanks, target, cross, bot[cross] + BULLET_OFFSET, stepMs)
      for (const d of aim.dodges) d.window = Math.max(0, d.ticks - Math.floor(aim.distance / its + EPS) - 1)
      const face = OPPOSITE[bot.direction]
      const from = turnedPosition(target, face)
      aim.replyOffset = Math.abs(from[cross] - bot[cross])
      const back = view(map, tanks, target, from, face)
      const ready = fireIn(target, bullets, stepMs)
      aim.shootWindow = null
      if (back.kind === 'bot' && back.tankId === bot.tankId && back.bricks === 0) {
        if (ready == null || bot.hp > 1) aim.shootWindow = null
        else if (aim.replyOffset <= BULLET_SIZE) aim.shootWindow = Math.max(0, ready - Math.floor(aim.distance / its + EPS))
        else aim.shootWindow = ready + Math.floor(back.distance / (bulletSpeed(target) * stepMs) + EPS) + 1
      }
    }
  }
  return aim
}

/** Frames until `tank` can fire: 0 when ready, null while its bullets in flight are at the limit. */
export function fireIn(tank: Tank, bullets: Bullet[], stepMs: number): number | null {
  const active = bullets.filter((b) => b.tankId === tank.tankId && !b.dead).length
  if (active >= bulletLimit(tank)) return null
  return tank.cooldown <= 0 ? 0 : Math.ceil(tank.cooldown / stepMs - EPS)
}

/** An enemy aimed at a player's start position while that player waits to reappear. */
export interface SpawnAim {
  tankId: number
  /** Pixels from the enemy's front edge to the start position. */
  distance: number
  /** Brick layers in between. */
  bricks: number
}

/** A plain object standing in for a tank at the start position, so no tank id is used up. */
function ghostAt(spawn: Point): Tank {
  return {
    alive: true,
    side: 'player',
    tankId: -1,
    direction: 'up',
    x: spawn.x,
    y: spawn.y,
    rx: spawn.x,
    ry: spawn.y,
    rect: () => ({ x: spawn.x, y: spawn.y, width: TANK_SIZE, height: TANK_SIZE }),
  } as unknown as Tank
}

/** What a bullet fired from the start position would hit first in each direction. */
export function spawnSight(map: TerrainMap, tanks: Tank[], spawn: Point): Record<Direction, LaneView> {
  const ghost = ghostAt(spawn)
  const sight = {} as Record<Direction, LaneView>
  for (const direction of DIRECTIONS) sight[direction] = view(map, tanks, ghost, spawn, direction)
  return sight
}

/** Enemies whose line of fire reaches the start position `spawn`, as if a tank already stood there. */
export function aimsAtSpawn(map: TerrainMap, tanks: Tank[], spawn: Point): SpawnAim[] {
  const ghost = ghostAt(spawn)
  const players = [...tanks.filter((t) => t.side === 'player'), ghost]
  const aims: SpawnAim[] = []
  for (const bot of tanks) {
    if (bot.side !== 'bot' || !bot.alive) continue
    const lane = view(map, players, bot, bot, bot.direction)
    if (lane.kind === 'player' && lane.tankId === -1) {
      aims.push({ tankId: bot.tankId, distance: lane.distance, bricks: lane.bricks })
    }
  }
  return aims
}

/** The swept area of `tank` sliding `amount` px along `axis` from `from` is free to drive through. */
export function canSlide(map: TerrainMap, tanks: Tank[], tank: Tank, from: Point, axis: 'x' | 'y', amount: number): boolean {
  const swept: Rect = { x: from.x, y: from.y, width: TANK_SIZE, height: TANK_SIZE }
  swept[axis === 'x' ? 'width' : 'height'] += Math.abs(amount)
  if (amount < 0) swept[axis] += amount
  if (swept.x < 0 || swept.y < 0 || swept.x + swept.width > FIELD_SIZE || swept.y + swept.height > FIELD_SIZE) {
    return false
  }
  const eagle = map.eagle == null ? null : { x: map.eagle.x, y: map.eagle.y, width: BLOCK_SIZE, height: BLOCK_SIZE }
  if (
    map.collideBrick(swept, -EPS) ||
    map.collideSteel(swept, -EPS) ||
    map.collideRiver(swept, -EPS) ||
    (eagle != null && testCollide(eagle, swept, -EPS))
  ) {
    return false
  }
  return !tanks.some((t) => t !== tank && t.alive && testCollide(t.rect(), swept, -EPS))
}

/**
 * The two sideways moves that take `tank` fully out of a 3-px lane starting at `laneLo` on `cross`:
 * how far, how many ticks, and whether the way is clear. Modeled on the autopilot's sidestep.
 */
export function dodges(map: TerrainMap, tanks: Tank[], tank: Tank, cross: 'x' | 'y', laneLo: number, stepMs: number): Dodge[] {
  const options: Dodge[] = []
  const perTick = moveSpeed(tank) * stepMs
  for (const direction of DIRECTIONS) {
    const { axis, delta } = getDirectionInfo(direction)
    if (axis !== cross) continue
    const from = turnedPosition(tank, direction)
    const distance = delta > 0 ? laneLo + BULLET_SIZE - from[cross] : from[cross] + TANK_SIZE - laneLo
    const needed = Math.max(0, distance)
    const end: Rect = { x: from.x, y: from.y, width: TANK_SIZE, height: TANK_SIZE }
    end[cross] += delta * needed
    options.push({
      direction,
      distance: Math.round(needed * 100) / 100,
      ticks: (tank.direction === direction ? 0 : 1) + Math.ceil(needed / perTick - EPS),
      clear: canSlide(map, tanks, tank, from, cross, delta * needed),
      intoLineOf: inLineOf(map, tanks, end),
    })
  }
  return options
}

const OPPOSITE: Record<Direction, Direction> = { up: 'down', down: 'up', left: 'right', right: 'left' }

/** A player bullet flying the other way in `bullet`'s lane, with open terrain between: the two will meet. */
function cancellingBullet(map: TerrainMap, bullets: Bullet[], bullet: Bullet): number | null {
  const { axis, delta } = getDirectionInfo(bullet.direction)
  const cross = axis === 'x' ? 'y' : 'x'
  for (const other of bullets) {
    if (other.dead || other.side !== 'player' || other.direction !== OPPOSITE[bullet.direction]) continue
    if (Math.abs(other[cross] - bullet[cross]) >= BULLET_SIZE) continue
    const [lo, hi] = delta > 0 ? [bullet[axis] + BULLET_SIZE, other[axis]] : [other[axis] + BULLET_SIZE, bullet[axis]]
    if (hi < lo - BULLET_SIZE) continue // the other bullet is behind this one
    const between =
      axis === 'x'
        ? { x: Math.min(lo, hi), y: bullet.y, width: Math.abs(hi - lo), height: BULLET_SIZE }
        : { x: bullet.x, y: Math.min(lo, hi), width: BULLET_SIZE, height: Math.abs(hi - lo) }
    if (hi > lo && (map.collideBrick(between, -EPS) || map.collideSteel(between, -EPS))) continue
    return other.bulletId
  }
  return null
}

/**
 * Enemy bullets on course to hit `tank` if it stays put, nearest first. Adapted from the autopilot's
 * incomingBullet (ai/self-defense.ts) without its 600 ms horizon. Bullets cancelling each other is ignored.
 */
export function threatsTo(map: TerrainMap, tanks: Tank[], bullets: Bullet[], tank: Tank, stepMs: number): Threat[] {
  const threats: Threat[] = []
  // counterFire only reads the bullet list from its context.
  const ctx = { bullets } as AIContext
  for (const bullet of bullets) {
    if (bullet.dead || bullet.side !== 'bot') continue
    const { axis, delta } = getDirectionInfo(bullet.direction)
    const cross = axis === 'x' ? 'y' : 'x'
    if (bullet[cross] + BULLET_SIZE <= tank[cross] || bullet[cross] >= tank[cross] + TANK_SIZE) continue
    const [lo, hi] =
      delta > 0 ? [bullet[axis] + BULLET_SIZE, tank[axis]] : [tank[axis] + TANK_SIZE, bullet[axis]]
    if (hi < lo) continue
    const between =
      axis === 'x'
        ? { x: lo, y: bullet.y, width: hi - lo, height: BULLET_SIZE }
        : { x: bullet.x, y: lo, width: BULLET_SIZE, height: hi - lo }
    if (hi > lo && (map.collideBrick(between, -EPS) || map.collideSteel(between, -EPS))) continue
    // counterFire's alignment test, without its "gun ready now" condition.
    const gun = turnedPosition(tank, OPPOSITE[bullet.direction])[cross] + BULLET_OFFSET
    threats.push({
      bulletId: bullet.bulletId,
      ticks: Math.ceil((hi - lo) / (bullet.speed * stepMs)),
      canShootDown: counterFire(tank, ctx, bullet) != null,
      lineUp: Math.abs(bullet[cross] - gun) < BULLET_SIZE,
      cancelledBy: cancellingBullet(map, bullets, bullet),
      dodges: dodges(map, tanks, tank, cross, bullet[cross], stepMs),
    })
  }
  return threats.sort((a, b) => a.ticks - b.ticks)
}
