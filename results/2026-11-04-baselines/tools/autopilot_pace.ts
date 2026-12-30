/**
 * The game's built-in AI (the autopilot, TeammateBrain) deciding only once every PACE frames, on the Table 1 games
 * (one player, 180 s, the stages and seeds given). PACE 30 is the models' pace (one answer per 30 frames).
 *
 * The AI keeps its own controls (the engine's controller interface, with its exact stopping distances); only how
 * often it decides changes. A wrapper sits in the player slot where the engine would put the brain:
 *   - on a decision frame it asks the brain, exactly as the engine does (move, then fire after the move), with the
 *     time since its last decision as `delta`;
 *   - on the other frames it carries that decision out: a turn onto the next leg of the brain's route becomes
 *     "turn, then drive to the end of that leg" (then the goal's facing, at the route's last leg); a drive of at most
 *     N px keeps going until those N px are covered; any other turn or a stop is held; fire stays as decided while
 *     the tank still faces the way it faced at the decision.
 * Two per-frame details of the brain are adapted for PACE > 1 (at PACE 1 the wrapper is exactly the engine's own
 * autopilot, the known-answer check): when a route leg ends, the brain stops for one frame before the next leg, so
 * the wrapper asks again at once with no time passing; and the route follower's blocked check ("no movement for
 * 200 ms") is fed one frame's time per decision, since a fresh route would otherwise count as blocked at once
 * (the brain's own 1.5 s stall watch still re-plans when the tank is stuck).
 *
 * A first attempt played each decision through the models' answer format instead (the env's PlayerAction); it lost
 * 13 of the autopilot's 41 wins even deciding every frame, so it measured the translation, not the pace, and was
 * dropped.
 *
 * Usage (bundle with esbuild, run with node): autopilot_pace.mjs PACE STAGES SEEDS OUT.jsonl  (STAGES 1-35, SEEDS 6-8)
 */
import { writeFileSync } from 'node:fs'
import { BattleCityEnv } from '../../../env/src/env'
import { STEP_MS } from '../../../battle-city/src/engine/Game'
import TeammateBrain from '../../../battle-city/src/engine/ai/teammate-brain'
import { getDirectionInfo } from '../../../battle-city/src/engine/physics/geometry'

const MAX_SECONDS = 180
const REACH_EPS = 0.01 // as in the engine's path follower

type Dir = 'up' | 'down' | 'left' | 'right'
type Input = { type: 'turn'; direction: Dir } | { type: 'forward'; maxDistance?: number } | null
interface Brain {
  move(tank: any, ctx: unknown, delta: number): Input
  fire(tank: any, ctx: unknown, delta: number): boolean
  following: boolean
  countering: boolean
  evading: boolean
  goal: { face: Dir | null } | null
  follower: { done: boolean; path: number[]; pathIndex: number; segTarget: number
    heading(): Dir | null; detectBlocked(tank: any, delta: number): boolean }
}

/** The two adaptations are on for PACE > 1; ADAPT=1 turns them on at PACE 1 too, to measure what they cost. */
function adapt(pace: number): boolean {
  return pace > 1 || process.env.ADAPT === '1'
}

/** A decision being carried out: drive along `dir` to `target` (on its axis), then turn to `face`; or hold `input`. */
interface Plan { input: Input; dir?: Dir; target?: number; face?: Dir; fire: boolean; facing: Dir }

class Paced {
  readonly brain: Brain
  private frame = 0
  private plan: Plan | null = null
  private decidedThisFrame = false

  constructor(readonly pace: number) {
    this.brain = new TeammateBrain() as unknown as Brain
    if (adapt(pace)) {
      const follower = this.brain.follower
      const check = follower.detectBlocked.bind(follower)
      follower.detectBlocked = (tank, delta) => check(tank, Math.min(delta, STEP_MS))
    }
  }

  move(tank: any, ctx: unknown, delta: number): Input {
    this.decidedThisFrame = this.frame % this.pace === 0
    this.frame += 1
    if (!this.decidedThisFrame) return this.carryOut(tank)
    const b = this.brain
    let input = b.move(tank, ctx, delta * this.pace)
    if (adapt(this.pace) && input == null && b.following && !b.follower.done) input = b.move(tank, ctx, 0)
    const f = b.follower
    const plan: Plan = { input, fire: false, facing: tank.direction }
    const lastLeg = b.following && !f.done && f.pathIndex >= f.path.length - 1
    const face = lastLeg && b.goal?.face != null ? b.goal.face : undefined
    if (input?.type === 'turn' && b.following && !b.countering && !b.evading && f.heading() === input.direction) {
      Object.assign(plan, { dir: input.direction, target: f.segTarget, face })
    } else if (input?.type === 'forward' && input.maxDistance != null) {
      const { axis, delta: sign } = getDirectionInfo(tank.direction)
      Object.assign(plan, { dir: tank.direction, target: tank[axis] + sign * input.maxDistance, face })
    }
    this.plan = plan
    return input
  }

  fire(tank: any, ctx: unknown, delta: number): boolean {
    if (this.decidedThisFrame) {
      this.plan!.fire = this.brain.fire(tank, ctx, delta * this.pace)
      this.plan!.facing = tank.direction
      return this.plan!.fire
    }
    return this.plan != null && this.plan.fire && tank.direction === this.plan.facing
  }

  private carryOut(tank: any): Input {
    const p = this.plan
    if (p == null) return null
    if (p.dir == null) {
      // A plain turn is done once; a stop or an open-ended drive is held.
      return p.input?.type === 'turn' ? (tank.direction === p.input.direction ? null : p.input) : p.input
    }
    if (tank.direction !== p.dir && !(p.face != null && tank.direction === p.face)) return { type: 'turn', direction: p.dir }
    const { axis, delta: sign } = getDirectionInfo(p.dir)
    const ahead = (p.target! - tank[axis]) * sign
    if (tank.direction === p.dir && ahead > REACH_EPS) return { type: 'forward', maxDistance: ahead }
    if (p.face != null && tank.direction !== p.face) return { type: 'turn', direction: p.face }
    return null
  }
}

function range(text: string): number[] {
  const [lo, hi] = text.split('-').map(Number)
  return Array.from({ length: (hi ?? lo) - lo + 1 }, (_, i) => lo + i)
}

function play(pace: number, stage: number, seed: number) {
  const env = new BattleCityEnv()
  env.reset({ stage: String(stage), seed, players: ['autopilot'], ticksPerStep: 1, maxTicks: MAX_SECONDS * 60, text: false })
  let deaths = 0
  let obs: any
  let result: string | null = null
  while (result == null) {
    // Put a fresh wrapper in the slot whenever the engine has dropped its brain (it does at every spawn).
    const slot = (env as any).session.scene.players[0]
    if (!(slot.brain instanceof Paced)) slot.brain = new Paced(pace)
    const step = env.step([])
    deaths += step.info.events[0].deaths
    obs = step.observation
    result = step.info.result
  }
  const kills = Object.values(obs.players[0].kills as Record<string, number>).reduce((a, b) => a + b, 0)
  return { stage, seed, pace, result, kills, lives_lost: deaths, game_seconds: Number((obs.tick / 60).toFixed(1)) }
}

const [pace, stages, seeds, out] = process.argv.slice(2)
const rows = range(stages).flatMap((stage) => range(seeds).map((seed) => play(Number(pace), stage, seed)))
writeFileSync(out, rows.map((r) => JSON.stringify(r)).join('\n') + '\n')
const counts: Record<string, number> = {}
for (const r of rows) counts[r.result!] = (counts[r.result!] ?? 0) + 1
console.log(`pace ${pace}: ${rows.length} games, ${JSON.stringify(counts)}, kills a game ${(rows.reduce((a, r) => a + r.kills, 0) / rows.length).toFixed(2)}`)
