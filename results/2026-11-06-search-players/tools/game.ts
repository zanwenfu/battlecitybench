/** What the search players and the answer judge share: a game they can copy and run, the answers they try, how good a position is, and the simple hunter used in their futures. */
import { BattleCityEnv } from '../../../env/src/env'
import { scanLane } from '../../../battle-city/src/engine/ai/lane'

const FIRE_RANGE = 96 // what the rules text states (ENEMY_FIRE_RANGE_PX in prompt.py)
export const CELL = 8
export const TICKS = 30
export const MAX_TICKS = 180 * 60
export const DIRS = ['up', 'down', 'left', 'right'] as const
export const TOTAL_BOTS = 20

export interface Action { move: string; fire: boolean; face?: string; distance?: number }
export type Env = any

/** Every answer tried: stay; turn; drive the whole answer; drive 1 or 2 cells, perhaps ending in a turn and a shot. */
export function candidates(): Action[] {
  const out: Action[] = [{ move: 'stop', fire: false }, { move: 'stop', fire: true }]
  for (const d of DIRS) {
    out.push({ move: 'stop', face: d, fire: true }, { move: 'stop', face: d, fire: false }, { move: d, fire: true }, { move: d, fire: false })
    for (const cells of [1, 2]) {
      out.push({ move: d, fire: true, distance: cells * CELL })
      for (const e of DIRS) if (e !== d) out.push({ move: d, fire: true, distance: cells * CELL, face: e })
    }
  }
  return out
}
export const CANDIDATES = candidates()

export function newGame(stage: string, seed: number): Env {
  const env = new BattleCityEnv() as Env
  env.reset({ stage, seed, players: ['agent'], ticksPerStep: TICKS, maxTicks: MAX_TICKS, text: false }) // as the harness does (run.py)
  env.lost = 0
  return env
}

/** One answer's 30 frames. Reads nothing it doesn't need: finishStep() would work out the whole observation. */
export function play(env: Env, action: Action): void {
  env.beginStep([action], TICKS)
  while (!env.advance());
  env.lost += env.pending.deaths[0]
  env.pending = null
}

export const me = (env: Env) => env.session.scene.tanks.find((t: any) => t.side === 'player' && t.alive)
export const foes = (env: Env) => env.session.scene.tanks.filter((t: any) => t.side !== 'player' && t.alive)
export const cellsApart = (a: { x: number; y: number }, b: { x: number; y: number }) => (Math.abs(a.x - b.x) + Math.abs(a.y - b.y)) / CELL
export const kills = (env: Env) => Object.values(env.session.scene.killInfo[0] as Record<string, number>).reduce((a, b) => a + b, 0)

/** Enemies destroyed by any means (a bomb destroys without a credited kill). */
export function destroyed(env: Env): number {
  const scene = env.session.scene
  return TOTAL_BOTS - scene.remainingBots.length - foes(env).length - scene.flickers.filter((f: any) => f.tank.side !== 'player').length
}

/** How good a position is: enemies gone, lives kept, level, near the enemies, and no enemy near the eagle. */
export function value(env: Env, w: Weights): number {
  const scene = env.session.scene
  let v = w.kill * destroyed(env) - w.life * env.lost
  if (env.result === 'won') return v + w.end
  if (env.result === 'eagle' || env.result === 'dead') return v - w.end
  const tank = me(env)
  const enemies = foes(env)
  if (tank != null) {
    v += w.level * ['basic', 'fast', 'power', 'armor'].indexOf(tank.level)
    if (enemies.length > 0) v -= w.near * Math.min(...enemies.map((e: any) => cellsApart(tank, e)))
  }
  const eagle = scene.map.eagle
  if (eagle != null) for (const e of enemies) v -= w.guard * Math.max(0, w.guardCells - cellsApart(e, eagle))
  return v
}
export interface Weights { kill: number; life: number; end: number; level: number; near: number; guard: number; guardCells: number }

/** The fair player's futures after the first answer: a shot at any enemy in line, else drive at the nearest, firing. */
export function hunter(env: Env): Action {
  const tank = me(env)
  if (tank == null) return { move: 'stop', fire: false }
  let best: { d: number; dir: string } | null = null
  let nearest: any = null
  for (const e of foes(env)) {
    const dx = e.x - tank.x, dy = e.y - tank.y, d = Math.abs(dx) + Math.abs(dy)
    if (nearest == null || d < Math.abs(nearest.x - tank.x) + Math.abs(nearest.y - tank.y)) nearest = e
    if ((Math.abs(dx) < 14 || Math.abs(dy) < 14) && (best == null || d < best.d)) {
      best = { d, dir: Math.abs(dx) < 14 ? (dy < 0 ? 'up' : 'down') : dx < 0 ? 'left' : 'right' }
    }
  }
  if (best != null) return tank.direction === best.dir ? { move: 'stop', fire: true } : { move: 'stop', face: best.dir, fire: true }
  if (nearest == null) return { move: 'stop', fire: true }
  const dx = nearest.x - tank.x, dy = nearest.y - tank.y
  return { move: Math.abs(dx) > Math.abs(dy) ? (dx < 0 ? 'left' : 'right') : dy < 0 ? 'up' : 'down', fire: true }
}

export function mix(a: number, b: number, c: number, d: number): number {
  let h = 0x811c9dc5
  for (const x of [a, b, c, d]) h = Math.imul(h ^ x, 0x01000193) >>> 0
  return h
}

/** Each enemy starts its thinking afresh in the copy: what it was planning isn't on the screen. */
export function forgetRoutes(env: Env): void {
  const brains = env.session.scene.brains
  for (const [id, brain] of brains) brains.set(id, new brain.constructor())
}

/** An enemy as the rules text describes it, not as the engine plays it. The numbers the text doesn't give (how long it keeps a direction, how fast it turns on the eagle, "rarely") were set here once, before any game. */
class DescribedBrain {
  private heading: string | null = null
  private keep = 0
  private fireIn = 0
  private at: [number, number] = [0, 0]
  private still = 0
  onBaseHit(): void {}
  move(tank: any, ctx: any, delta: number): any {
    this.keep -= delta
    this.still = tank.x === this.at[0] && tank.y === this.at[1] ? this.still + delta : 0
    this.at = [tank.x, tank.y]
    if (this.heading == null || this.keep <= 0 || this.still >= 200) {
      const eagle = ctx.map.eagle
      if (eagle != null && ctx.random() < Math.min(1, ctx.time / 120_000)) {
        const dx = eagle.x - tank.x, dy = eagle.y - tank.y
        this.heading = ctx.random() < 0.5 && dx !== 0 ? (dx < 0 ? 'left' : 'right') : dy < 0 ? 'up' : 'down'
      } else {
        this.heading = DIRS[Math.floor(ctx.random() * DIRS.length)]
      }
      this.keep = 500 + ctx.random() * 1500
      this.still = 0
    }
    return tank.direction === this.heading ? { type: 'forward' } : { type: 'turn', direction: this.heading }
  }
  fire(tank: any, ctx: any, delta: number): boolean {
    this.fireIn -= delta
    if (this.fireIn > 0) return false
    this.fireIn = 250
    const players = ctx.tanks.filter((t: any) => t.side === 'player')
    const { hit, bricks } = scanLane(ctx.map, players, tank, tank, tank.direction)
    const facing = bricks > 0 || ((hit.kind === 'eagle' || hit.kind === 'player') && hit.distance <= FIRE_RANGE)
    return ctx.random() < (facing ? 0.5 : 0.05)
  }
}

/** Keeps in the copy only what the text gives: enemies become the rules' description (new ones too), and the spawn timer, next spawn column and gun cooldowns, which the text doesn't show, are drawn afresh. */
export function rulesOnly(env: Env): void {
  const scene = env.session.scene
  const random = scene.options.random
  const brains = scene.brains
  brains.set = function (id: number): Map<number, any> { return Map.prototype.set.call(this, id, new DescribedBrain()) as Map<number, any> }
  for (const id of [...brains.keys()]) brains.set(id, null)
  if (scene.botSpawnTimer > 0) scene.botSpawnTimer = random() * scene.botSpawnInterval
  scene.nextBotSpawnIndex = Math.floor(random() * 3)
  for (const tank of foes(env)) tank.cooldown = random() * 300
}

/** Runs the game on: `action` (null keeps the keys) replaces the keys first. */
export function run(env: Env, action: Action | null, ticks: number): void {
  env.beginStep([action], ticks)
  while (!env.advance());
  env.lost += env.pending.deaths[0]
  env.pending = null
}

