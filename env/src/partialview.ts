/**
 * The partial view (the A3a positive control; research_notes/partial_view_plan_2026-12-07.md, sections 2 and 3).
 *
 * Each player tank sees enemy tanks, bullets and power-ups only inside a square window around itself. The window reaches
 * `cells` cells (8 px each) beyond the tank's 2 x 2 cells on each side, so it is 2 * cells + 2 cells wide:
 * x0 = x - 8 * cells, x1 = x + 16 + 8 * cells, and the same for y, for a tank whose top-left corner is at (x, y). While
 * the tank is destroyed (or has no lives left), the window is centred on its start position, where it will reappear.
 *
 * - Enemy tanks, enemies appearing (spawn animation) and power-ups are in view when their 16 x 16 px box overlaps the
 *   window; touching an edge does not count.
 * - Bullets other than the tank's own are in view when their middle is strictly inside the window. The tank's own bullets
 *   are always shown: those fired by any tank of its player slot, also after that tank is destroyed or has reappeared as
 *   a new tank (env.ts keeps each player tank's slot, `owners`).
 * - Always shown: the terrain, the eagle, the teammate's tank, player tanks appearing, and the global counts (enemies
 *   destroyed, still to come, the timer). The view's `view` field gives the global counts of enemies on the field and
 *   appearing, and the ids of every enemy created so far, in order (so letters can follow creation order).
 *
 * Membership is tested on the observation's own rounded positions, against the window as it is (not cut to the map),
 * so a bullet briefly off the map stays in view when the window covers it. With cells = 26 the window covers the whole
 * map from any position, and every view equals what the observation gives with the switch off (env.test, partialview.test).
 *
 * Every hint in a view is recomputed by the engine's own perception functions from what that tank sees: the view's
 * tanks, bullets and power-ups, and the whole terrain. Fields built from all tanks (the teammate's start-position hints,
 * the teammate tank's own hints, the enemies' `intent`) are left out of the view, as are the global `views` and the
 * game's own full-board `text`. So are two fields that would tell of hidden things: the gun state of every tank but the
 * reader's own (`cooldown`, `fireReady`: they count that tank's bullets in flight, which may be out of view), and the
 * shooter of a bullet in view whose shooter is an enemy out of view (its `tankId` is null; with `entered` it would give
 * that enemy's letter). Neither reaches the text: the text shows no other tank's gun and calls such a bullet "an
 * enemy's bullet" either way.
 *
 * The kill recorder (`recordKills`) only observes: it wraps the scene's killBot and step on that one scene instance,
 * calls the engine's own methods unchanged, and keeps its log on the scene. Nothing here is random.
 */
import type BattleScene from '../../battle-city/src/engine/BattleScene'
import { BLOCK_SIZE, BULLET_SIZE, FIELD_SIZE, N_MAP, PLAYER_SPAWN_POS, TANK_SIZE } from '../../battle-city/src/engine/constants'
import type Tank from '../../battle-city/src/engine/entities/Tank'
import type { TankLevel } from '../../battle-city/src/engine/types'
import type { BulletObservation, Observation, PlayerObservation, TankObservation } from './env'
import {
  aimsAtSpawn,
  driveViews,
  eagleWallDamaged,
  enemyAim,
  guardPosts,
  pickupRoutes,
  playerSight,
  shotSpots,
  spawnSight,
  threatsTo,
} from './perception'

/** px in one cell of the 26 x 26 map the turn text uses. */
export const VIEW_CELL_PX = FIELD_SIZE / N_MAP.STEEL
/** The map is this many cells wide: a window of this many cells covers the whole map from any position. */
export const MAP_CELLS = N_MAP.STEEL
/** A power-up is drawn 16 x 16 px (entities/PowerUp.ts); its pickup box is the centred 8 x 8 px. */
const POWER_UP_PX = BLOCK_SIZE
const SPAWNS = [PLAYER_SPAWN_POS.player1, PLAYER_SPAWN_POS.player2]

/** A window in px: x0 <= x < x1, y0 <= y < y1 (the edges themselves do not count as inside). */
export interface WindowBox {
  x0: number
  y0: number
  x1: number
  y1: number
}

/** The `view` field of a partial view. */
export interface ViewInfo {
  /** The window in px, not cut to the map (membership is tested on this box). */
  window: WindowBox
  /** R: cells the window reaches beyond the tank on each side. */
  cells: number
  /** Enemies on the field, seen or not (the score panel's count). */
  onField: number
  /** Enemies in their spawn animation, seen or not (player tanks appearing are not counted). */
  appearing: number
  /** The ids of every enemy created so far, in the order they were created (the start of their spawn animation). */
  entered: number[]
}

/** One enemy destroyed during a step (StepInfo.killed). */
export interface KillRecord {
  /** The enemy tank's id. */
  id: number
  /** The player slot the engine credits (killInfo), or null when it credits nobody (the shooter's tank was gone). */
  by: number | null
  /** 'bullet': destroyed by a player's bullet (the engine's killBot); 'grenade': by the grenade power-up. */
  how: 'bullet' | 'grenade'
}

/** The window of `cells` cells around a tank whose top-left corner is `center` (not cut to the map). */
export function windowBox(center: { x: number; y: number }, cells: number): WindowBox {
  const reach = cells * VIEW_CELL_PX
  return { x0: center.x - reach, y0: center.y - reach, x1: center.x + TANK_SIZE + reach, y1: center.y + TANK_SIZE + reach }
}

/** The window cut to the map (0 to 208 px), for the text only. */
export function cutBox(box: WindowBox): WindowBox {
  return {
    x0: Math.max(0, box.x0),
    y0: Math.max(0, box.y0),
    x1: Math.min(FIELD_SIZE, box.x1),
    y1: Math.min(FIELD_SIZE, box.y1),
  }
}

/** A box overlaps the window by more than a touch (tanks, appearing tanks, power-ups). */
export function inWindow(box: { x: number; y: number; width: number; height: number }, window: WindowBox): boolean {
  return box.x < window.x1 && box.x + box.width > window.x0 && box.y < window.y1 && box.y + box.height > window.y0
}

/** A bullet's middle is strictly inside the window. */
export function bulletInWindow(bullet: { x: number; y: number }, window: WindowBox): boolean {
  const cx = bullet.x + BULLET_SIZE / 2
  const cy = bullet.y + BULLET_SIZE / 2
  return cx > window.x0 && cx < window.x1 && cy > window.y0 && cy < window.y1
}

const tankBox = (t: { x: number; y: number }) => ({ x: t.x, y: t.y, width: TANK_SIZE, height: TANK_SIZE })
const powerUpBox = (p: { x: number; y: number }) => ({ x: p.x, y: p.y, width: POWER_UP_PX, height: POWER_UP_PX })

/** Hint fields a tank can carry in any observation; a view sets only its own tank's, and its enemies' aim. */
const HINT_FIELDS = ['sight', 'threats', 'shots', 'pickups', 'guards', 'drives', 'baseShots', 'baseRoute', 'pickupsFromStart', 'waiting', 'aim'] as const
/** A tank's gun state: it counts the tank's bullets in flight, which may be out of the reader's view. The reader's own only. */
export const GUN_FIELDS = ['cooldown', 'fireReady'] as const

function withoutHints(t: TankObservation): Record<string, unknown> {
  const copy: Record<string, unknown> = { ...t }
  for (const key of HINT_FIELDS) delete copy[key]
  return copy
}

/** A tank as another tank's view shows it: no hints, no gun state, and for enemies no `intent` (their keys). */
function seenTank(t: TankObservation, dropIntent: boolean): TankObservation {
  const copy = withoutHints(t)
  for (const key of GUN_FIELDS) delete copy[key]
  if (dropIntent) delete copy.intent
  return copy as unknown as TankObservation
}

/**
 * What player `slot` sees: the observation `obs` (the global one, taken at this moment of `scene`) cut to its window of
 * `cells` cells, with every hint recomputed from the view. `entered` lists the ids of every enemy created so far, in order;
 * `owners` gives the player slot of every player tank id seen in the game, so a bullet stays its player's after its tank
 * is gone.
 */
export function windowView(
  obs: Observation,
  scene: BattleScene,
  slot: number,
  cells: number,
  stepMs: number,
  entered: readonly number[],
  owners: ReadonlyMap<number, number>,
): Observation {
  const map = scene.map
  const meObs = obs.tanks.find((t) => t.player === slot) ?? null
  const start = SPAWNS[slot]
  if (start == null) throw new Error(`the partial view has no start position for player slot ${slot}`)
  const window = windowBox(meObs ?? start, cells)

  // What is in view, on the observation's own (rounded) positions.
  const tanksIn = obs.tanks.filter((t) => t.side === 'player' || inWindow(tankBox(t), window))
  const isOwn = (b: { tankId: number }) => owners.get(b.tankId) === slot || (meObs != null && b.tankId === meObs.id)
  const bulletsIn = obs.bullets.filter((b) => isOwn(b) || bulletInWindow(b, window))
  const powerUpIn = obs.powerUps.map((p) => inWindow(powerUpBox(p), window))
  const spawning = obs.spawning.filter((s) => s.side === 'player' || inWindow(tankBox(s), window))

  // The same things as engine objects, in the scene's order, for the perception functions.
  const tankIds = new Set(tanksIn.map((t) => t.id))
  const bulletIds = new Set(bulletsIn.map((b) => b.id))
  const viewTanks = scene.tanks.filter((t) => tankIds.has(t.tankId))
  const viewBullets = scene.bullets.filter((b) => bulletIds.has(b.bulletId))
  if (viewTanks.length !== tankIds.size || viewBullets.length !== bulletIds.size || scene.powerUps.length !== obs.powerUps.length) {
    throw new Error('the partial view was given an observation of another moment of the scene')
  }
  const viewPowerUps = scene.powerUps.filter((_, i) => powerUpIn[i])

  const me = meObs == null ? null : viewTanks.find((t) => t.tankId === meObs.id)!
  const tanks = tanksIn.map((t) => {
    if (t.side === 'bot') {
      const bot = viewTanks.find((v) => v.tankId === t.id)!
      return { ...seenTank(t, true), aim: enemyAim(map, viewTanks, bot, stepMs, viewBullets) }
    }
    if (me == null || t.id !== me.tankId) return seenTank(t, false)
    // The same fields and hints, in the same order, as the observation gives a player tank with the switch off (env.ts
    // observe): its own gun state stays.
    const own = withoutHints(t) as unknown as TankObservation
    own.sight = playerSight(map, viewTanks, me)
    own.threats = threatsTo(map, viewTanks, viewBullets, me, stepMs)
    own.shots = shotSpots(map, viewTanks, me, stepMs)
    own.drives = driveViews(map, viewTanks, me)
    if (!obs.powerUpsHurt) own.pickups = pickupRoutes(map, me, viewPowerUps, stepMs)
    if (map.eagle != null && !map.eagleBroken) own.guards = eagleWallDamaged(map) ? guardPosts(map, me, stepMs) : []
    return own
  })

  const players: PlayerObservation[] = obs.players.map((p, i) => {
    if (p.spawn == null) return p
    const { x, y, reappearIn } = p.spawn
    if (i !== slot) {
      // The teammate's start-position hints are built from every tank: left out (the text never shows them).
      return { ...p, spawn: { x, y, reappearIn } as PlayerObservation['spawn'] }
    }
    const at = { x, y }
    return { ...p, spawn: { x, y, reappearIn, sight: spawnSight(map, viewTanks, at), aimedBy: aimsAtSpawn(map, viewTanks, at) } }
  })

  const { views: _views, text: _text, ...rest } = obs
  const view: ViewInfo = {
    window,
    cells,
    onField: obs.tanks.filter((t) => t.side === 'bot').length,
    appearing: obs.spawning.filter((s) => s.side === 'bot').length,
    entered: [...entered],
  }
  // A bullet names its shooter only when the reader sees that tank now or it is a player's (always shown); otherwise
  // (an enemy out of view, or one already destroyed) its tankId is null. The hints above were computed on the scene.
  const named = (b: BulletObservation) => tankIds.has(b.tankId) || owners.has(b.tankId) || isOwn(b)
  const bullets = bulletsIn.map((b) => (named(b) ? b : ({ ...b, tankId: null } as unknown as BulletObservation)))
  return {
    ...rest,
    players,
    tanks,
    bullets,
    powerUps: obs.powerUps.filter((_, i) => powerUpIn[i]),
    spawning,
    view,
  }
}

/** The scene's own fields the kill recorder reads; the engine marks them private, but they are plain fields at run time. */
interface RecordedScene {
  players: { tank: Tank | null }[]
  tanks: Tank[]
  killInfo: Record<TankLevel, number>[]
  killLog: KillRecord[]
  killFrame: KillRecord[]
  killBot(bot: Tank, shooterId: number): void
  step(delta: number, input: unknown): void
}

const total = (kills: Record<TankLevel, number>) => kills.basic + kills.fast + kills.power + kills.armor

/**
 * Install the kill recorder on a scene that has not started yet. Every enemy destroyed is appended to the scene's
 * `killLog` as { id, by, how }:
 * - A bullet kill passes through the engine's killBot, which is wrapped to note the shooter's slot, found as the engine
 *   finds it (none when the shooter's tank has left the field: the engine then credits nobody, and `by` is null).
 * - The grenade's kills don't pass through killBot (BattleScene.applyPowerUp). So the living enemies are compared before
 *   and after each frame, and the rest of those gone are grenade kills. Each slot's grenade kills in the frame are the
 *   rise in its killInfo minus its credited bullet kills in that frame.
 * The engine's own killBot and step run unchanged; the recorder only reads.
 */
export function recordKills(scene: unknown): void {
  const s = scene as RecordedScene
  const proto = Object.getPrototypeOf(s) as RecordedScene
  const engineKillBot = proto.killBot
  const engineStep = proto.step
  if (typeof engineKillBot !== 'function' || typeof engineStep !== 'function') {
    throw new Error('the engine has no killBot or step to wrap')
  }
  s.killLog = []
  s.killFrame = []
  s.killBot = function recordedKillBot(this: RecordedScene, bot: Tank, shooterId: number): void {
    // BattleScene.playerSlotOfTank: the slot whose tank on the field fired the bullet.
    const by = this.players.findIndex((p) => p.tank != null && p.tank.tankId === shooterId)
    this.killFrame.push({ id: bot.tankId, by: by === -1 ? null : by, how: 'bullet' })
    engineKillBot.call(this, bot, shooterId)
  }
  s.step = function recordedStep(this: RecordedScene, delta: number, input: unknown): void {
    const before = this.tanks.filter((t) => t.side === 'bot' && t.alive).map((t) => t.tankId)
    const killsBefore = this.killInfo.map(total)
    this.killFrame = []
    engineStep.call(this, delta, input)
    const bullet = this.killFrame
    this.killFrame = []
    const alive = new Set(this.tanks.filter((t) => t.side === 'bot' && t.alive).map((t) => t.tankId))
    const byBullet = new Set(bullet.map((k) => k.id))
    const grenade = before.filter((id) => !alive.has(id) && !byBullet.has(id))
    const records = [...bullet]
    let next = 0
    this.killInfo.forEach((kills, slot) => {
      const rise = total(kills) - killsBefore[slot] - bullet.filter((k) => k.by === slot).length
      for (let n = 0; n < rise && next < grenade.length; n += 1) records.push({ id: grenade[next++], by: slot, how: 'grenade' })
    })
    // Never expected: an enemy gone with no kill counted. Kept, with nobody credited, so a check can catch it.
    while (next < grenade.length) records.push({ id: grenade[next++], by: null, how: 'grenade' })
    this.killLog.push(...records)
  }
}
