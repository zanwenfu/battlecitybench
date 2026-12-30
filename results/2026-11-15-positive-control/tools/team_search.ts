/**
 * A team built to coordinate, and its reference (plan: research_notes/positive_control_plan_2026-11-15.md). No model and
 * no text: both read the game's state and choose by trying answers on copies of the game, as the solo search of
 * results/2026-11-06-search-players does (its player without enemy plans: blind=1), here with two tanks.
 *
 *   separate  Each tank tries its 50 answers, its teammate assumed to hunt, and plays its best.
 *   joint     The same first step gives each tank's M best answers; all M x M pairs are tried together on the same
 *             futures, and the best pair is played. The separate pair is tried first and kept on ties, so in the
 *             planner's own futures the joint pair is never worse.
 *
 * Both: the same 50 answers, the same futures (one random stream per future, the same for every answer and pair), the
 * same team value (the solo search's weights summed over the two tanks), and the same play after the first answer
 * (both tanks hunt; a tank out of lives presses fire, which takes a life from a teammate who has one).
 *
 * Usage (bundle with ../../2026-11-06-search-players/tools/build.mjs, run with node):
 *   team_search.mjs separate|joint STAGE SEED OUT.jsonl [k=3] [h=6] [m=8] [turns=N]
 * Appends one JSON line with both tanks' answers; team_plans_to_logs.py plays them through the normal harness.
 */
import { appendFileSync } from 'node:fs'
import { BattleCityEnv } from '../../../env/src/env'
import { deepCopy } from '../../2026-11-06-search-players/tools/clone'
import { type Action, CANDIDATES, cellsApart, destroyed, type Env, foes, forgetRoutes, MAX_TICKS, mix, TICKS, type Weights } from '../../2026-11-06-search-players/tools/game'

const LEVELS = ['basic', 'fast', 'power', 'armor']
const SLOTS = [0, 1] as const

export function newTeamGame(stage: string, seed: number): Env {
  const env = new BattleCityEnv() as Env
  env.reset({ stage, seed, players: ['agent', 'agent'], ticksPerStep: TICKS, maxTicks: MAX_TICKS, text: false }) // as run_episode does with p2
  env.lost = [0, 0]
  return env
}

/** One answer for each tank, run for `ticks` frames. Reads nothing it doesn't need (no observation). */
function step(env: Env, actions: Action[], ticks: number): void {
  env.beginStep(actions, ticks)
  while (!env.advance());
  env.lost[0] += env.pending.deaths[0]
  env.lost[1] += env.pending.deaths[1]
  env.pending = null
}

/** A slot's tank on the field, or null (destroyed, appearing, or out of lives). */
function tankOf(env: Env, slot: number): any {
  const tank = env.session.scene.players[slot].tank
  return tank != null && tank.alive ? tank : null
}

const killsOf = (env: Env, slot: number) => Object.values(env.session.scene.killInfo[slot] as Record<string, number>).reduce((a, b) => a + b, 0)

/** The solo search's value with both tanks: enemies gone, lives kept, each tank's level and nearness, no enemy near the eagle. */
function teamValue(env: Env, w: Weights): number {
  let v = w.kill * destroyed(env) - w.life * (env.lost[0] + env.lost[1])
  if (env.result === 'won') return v + w.end
  if (env.result === 'eagle' || env.result === 'dead') return v - w.end
  const enemies = foes(env)
  for (const slot of SLOTS) {
    const tank = tankOf(env, slot)
    if (tank == null) continue
    v += w.level * LEVELS.indexOf(tank.level)
    if (enemies.length > 0) v -= w.near * Math.min(...enemies.map((e: any) => cellsApart(tank, e)))
  }
  const eagle = env.session.scene.map.eagle
  if (eagle != null) for (const e of enemies) v -= w.guard * Math.max(0, w.guardCells - cellsApart(e, eagle))
  return v
}

/** The solo search's hunter for one tank: a shot at any enemy in line, else drive at the nearest, firing. A tank that
 * isn't on the field presses fire, which brings it back with a teammate's life when it has none left. */
function hunterOf(env: Env, slot: number): Action {
  const tank = tankOf(env, slot)
  if (tank == null) return { move: 'stop', fire: true }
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

/** A copy of the game with future j's own random stream, its enemies' current routes forgotten (blind=1). */
function future(env: Env, stage: number, seed: number, turn: number, j: number): Env {
  const copy = deepCopy(env)
  const random = copy.session.scene.options.random
  if (copy.session.options.random !== random) throw new Error('two random streams in the copy')
  random.state = mix(stage, seed, turn, j)
  forgetRoutes(copy)
  return copy
}

/** The first answers, then h - 1 answers of both tanks hunting; the team value at the end. */
function rollout(copy: Env, first: (c: Env) => Action[], h: number, w: Weights): number {
  step(copy, first(copy), TICKS)
  for (let n = 1; n < h && copy.result == null; n += 1) step(copy, [hunterOf(copy, 0), hunterOf(copy, 1)], TICKS)
  return teamValue(copy, w)
}

function play(arm: string, stage: string, seed: number, k: number, h: number, m: number, maxTurns: number, w: Weights) {
  const env = newTeamGame(stage, seed)
  const s = Number(stage)
  const answers: number[][] = [[], []]
  let differs = 0
  let turn = 0
  for (; env.result == null && turn < maxTurns; turn += 1) {
    // Each tank's 50 answers, its teammate hunting (the separate team's whole choice; the joint team's first step).
    const totals = SLOTS.map((slot) => CANDIDATES.map((candidate) => {
      let total = 0
      for (let j = 0; j < k; j += 1) {
        total += rollout(future(env, s, seed, turn, j), (c) => (slot === 0 ? [candidate, hunterOf(c, 1)] : [hunterOf(c, 0), candidate]), h, w)
      }
      return total
    }))
    const ranked = totals.map((t) => t.map((v, i) => i).sort((a, b) => t[b] - t[a] || a - b))
    let pick = [ranked[0][0], ranked[1][0]]
    if (arm === 'joint') {
      let bestV = -Infinity
      for (const a of ranked[0].slice(0, m)) {
        for (const b of ranked[1].slice(0, m)) {
          let total = 0
          for (let j = 0; j < k; j += 1) total += rollout(future(env, s, seed, turn, j), () => [CANDIDATES[a], CANDIDATES[b]], h, w)
          if (total > bestV) { bestV = total; pick = [a, b] }
        }
      }
      differs += pick[0] !== ranked[0][0] || pick[1] !== ranked[1][0] ? 1 : 0
    }
    step(env, [CANDIDATES[pick[0]], CANDIDATES[pick[1]]], TICKS)
    answers[0].push(pick[0])
    answers[1].push(pick[1])
  }
  return { env, answers, differs, turns: turn }
}

const [arm, stage, seedText, out, ...rest] = process.argv.slice(2)
if (arm !== 'separate' && arm !== 'joint') throw new Error(`unknown arm ${arm}; use separate or joint`)
const seed = Number(seedText)
const p: Record<string, number> = { k: 3, h: 6, m: 8, turns: Infinity, kill: 1000, life: 400, end: 20000, level: 60, near: 6, guard: 8, guardCells: 10 }
for (const kv of rest) {
  const [key, val] = kv.split('=')
  if (!(key in p)) throw new Error(`unknown setting ${key}`)
  p[key] = Number(val)
}
const w: Weights = { kill: p.kill, life: p.life, end: p.end, level: p.level, near: p.near, guard: p.guard, guardCells: p.guardCells }
const started = performance.now()
const { env, answers, differs, turns } = play(arm, stage, seed, p.k, p.h, p.m, p.turns, w)
appendFileSync(out, JSON.stringify({
  player: `search-team-${arm}`, arm, settings: { ...p, turns: Number.isFinite(p.turns) ? p.turns : null }, stage: Number(stage), seed,
  result: env.result, kills: SLOTS.map((slot) => killsOf(env, slot)), destroyed: destroyed(env), lives_lost: env.lost, turns,
  joint_differs: arm === 'joint' ? differs : null, wall_s: Math.round((performance.now() - started) / 1000),
  answers: answers.map((list) => list.map((i) => CANDIDATES[i])),
}) + '\n')
