/**
 * Diagnosis-only copy of env/src/server.ts (read-only analysis of practice logs). Same engine, same env class; after
 * each reset it wraps two methods on that one scene instance, which only observe and then call the engine's own code:
 *   scene.applyHit       -> notes every enemy bullet that destroys a player tank (shooter tank id, bullet id, time)
 *   scene.map.destroyEagle -> notes the bullets already resolved in that frame (the eagle's hitter is among them)
 * Each step's info gets `diag`: the notes since the last step. Nothing else changes.
 */
import { createInterface } from 'node:readline'
import { BattleCityEnv, type PlayerAction, type ResetOptions } from '${BCB_REPO}/env/src/env'

console.log = console.error
console.info = console.error
console.warn = console.error

const env = new BattleCityEnv()
let notes: unknown[] = []
let hooked: unknown = null

// eslint-disable-next-line @typescript-eslint/no-explicit-any
function install(): void {
  // eslint-disable-next-line @typescript-eslint/no-explicit-any
  const scene = (env as any).session?.scene
  if (scene == null) throw new Error('no scene after reset')
  const engineHit = scene.applyHit // whatever is there now (the engine's, or a rule's wrapper)
  if (typeof engineHit !== 'function') throw new Error('no applyHit')
  // eslint-disable-next-line @typescript-eslint/no-explicit-any
  scene.applyHit = function diagHit(this: any, hit: any): void {
    const t = hit.target
    if (t.alive && hit.bullet.side === 'bot' && t.side === 'player') {
      // eslint-disable-next-line @typescript-eslint/no-explicit-any
      const slot = this.players.findIndex((p: any) => p.tank === t)
      notes.push({
        kind: 'player_hit', time: this.time, slot, target: t.tankId, shooter: hit.bullet.tankId,
        bullet: hit.bullet.bulletId, bx: hit.bullet.x, by: hit.bullet.y, dir: hit.bullet.direction, tx: t.x, ty: t.y,
      })
    }
    engineHit.call(this, hit)
  }
  const map = scene.map
  const engineDestroy = map.destroyEagle
  if (typeof engineDestroy !== 'function') throw new Error('no destroyEagle')
  // eslint-disable-next-line @typescript-eslint/no-explicit-any
  map.destroyEagle = function diagDestroy(this: any): void {
    notes.push({
      kind: 'eagle', time: scene.time, eagle: { x: map.eagle.x, y: map.eagle.y },
      // eslint-disable-next-line @typescript-eslint/no-explicit-any
      dead: scene.bullets.filter((b: any) => b.dead).map((b: any) => ({
        bullet: b.bulletId, shooter: b.tankId, side: b.side, x: b.x, y: b.y, dir: b.direction,
      })),
    })
    engineDestroy.call(this)
  }
  hooked = scene
}

function handle(cmd: unknown, args: Record<string, unknown>): unknown {
  switch (cmd) {
    case 'reset': {
      notes = []
      const out = env.reset(args as ResetOptions)
      install()
      return out
    }
    case 'step': {
      // eslint-disable-next-line @typescript-eslint/no-explicit-any
      if ((env as any).session?.scene !== hooked) throw new Error('the scene changed after reset')
      // eslint-disable-next-line @typescript-eslint/no-explicit-any
      const out = env.step(args.actions as (PlayerAction | null)[], args.ticks as number | undefined) as any
      out.info.diag = notes.splice(0)
      return out
    }
    case 'close':
      return null
    default:
      throw new Error(`unknown cmd ${JSON.stringify(cmd)}`)
  }
}

function send(message: unknown): void {
  process.stdout.write(JSON.stringify(message) + '\n')
}

const lines = createInterface({ input: process.stdin, crlfDelay: Infinity })
for await (const line of lines) {
  if (line.trim() === '') continue
  let request: { id?: unknown; cmd?: unknown; args?: Record<string, unknown> }
  try {
    request = JSON.parse(line)
  } catch {
    send({ id: null, ok: false, error: 'request is not valid JSON' })
    continue
  }
  try {
    send({ id: request.id ?? null, ok: true, result: handle(request.cmd, request.args ?? {}) })
  } catch (error) {
    send({ id: request.id ?? null, ok: false, error: error instanceof Error ? error.message : String(error) })
  }
  if (request.cmd === 'close') break
}
lines.close()
