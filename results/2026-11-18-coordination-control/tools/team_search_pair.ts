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
 *   team_search_pair.mjs separate|joint STAGE SEED OUT.jsonl [k=3] [h=6] [m=8] [turns=N] [hold=0|1] [pair=FRAMES] [open=SIDES]
 * Appends one JSON line with both tanks' answers; team_plans_to_logs.py plays them through the normal harness.
 *
 * Hold fire (17 Nov 2026, plan: research_notes/holdfire_control_plan_2026-11-17.md). A copy of
 * results/2026-11-15-positive-control/tools/team_search.ts; with hold=0 it plays exactly the same answers. With hold=1 every
 * answer, in the real game and in every simulated future, keeps the heeding scripts' rule (results/2026-11-14-team-fixes/
 * tools/team_pairs.py): no shot when the first thing the bullet would hit is the teammate, in any way it could leave (the
 * way the tank faces, turns to or drives), read from the lane view that the text's LINES OF FIRE uses
 * (env/src/perception.ts playerSight). The answers recorded are the ones played, after the rule.
 *
 * Armor needs both tanks (18 Nov 2026, the coordination control; plan: research_notes/coordination_control_plan_2026-11-18.md).
 * A copy of results/2026-11-17-holdfire-control/tools/team_search_hold.ts; with pair=0 (the default) it plays exactly the
 * same answers. With pair=F the game is played under env/src/armorpair.ts: an enemy armor tank is destroyed only when both
 * tanks hit it within F frames of each other. The rule is part of the game, so every simulated future (a deep copy) plays
 * under it too. Nothing else changes: the same answers, futures, team value and play after the first answer.
 * With open=SIDES (like top or top,left) the eagle's wall is open on those sides (env/src/eagleopen.ts), in the game and
 * in every simulated future.
 */
import { appendFileSync } from 'node:fs'
import { BattleCityEnv } from '../../../env/src/env'
import { playerSight } from '../../../env/src/perception'
import { deepCopy } from '../../2026-11-06-search-players/tools/clone'
import { type Action, CANDIDATES, cellsApart, destroyed, type Env, foes, forgetRoutes, MAX_TICKS, mix, TICKS, type Weights } from '../../2026-11-06-search-players/tools/game'

const LEVELS = ['basic', 'fast', 'power', 'armor']
const SLOTS = [0, 1] as const

let PAIR = 0
let OPEN: string[] = []

export function newTeamGame(stage: string, seed: number): Env {
  const env = new BattleCityEnv() as Env
  // as run_episode does with p2 (and armor_pair, under the rule)
  env.reset({ stage, seed, players: ['agent', 'agent'], ticksPerStep: TICKS, maxTicks: MAX_TICKS, text: false, ...(PAIR > 0 ? { armorPair: PAIR } : {}),
    ...(OPEN.length > 0 ? { eagleOpen: OPEN } : {}) })
  if ((env.session.scene.armorPairFrames ?? 0) !== PAIR) throw new Error('the armor rule is not on the scene as asked')
  if ((env.session.scene.map.eagleOpenRects?.length ?? 0) !== OPEN.length) throw new Error("the eagle's open wall is not on the map as asked")
  env.lost = [0, 0]
  return env
}

let HOLD = false

/** The heeding scripts' rule: no shot when the teammate is the first thing the bullet would hit, in any way it could leave. */
function holdFire(env: Env, slot: number, action: Action): Action {
  if (!HOLD || !action.fire) return action
  const tank = tankOf(env, slot)
  if (tank == null) return action
  const ways = new Set<string>([tank.direction])
  if (action.face != null) ways.add(action.face)
  if (action.move !== 'stop') ways.add(action.move)
  const scene = env.session.scene
  const sight = playerSight(scene.map, scene.tanks, tank) as Record<string, { kind: string; bricks: number }>
  // The teammate must be the first thing hit (no brick before it), as the text's "YOUR TEAMMATE" line and the heeding
  // scripts read it; a teammate behind bricks ("brick ...; behind it YOUR TEAMMATE") does not stop the shot.
  for (const way of ways) if (sight[way].kind === 'player' && sight[way].bricks === 0) return { ...action, fire: false }
  return action
}

/** One answer for each tank, run for `ticks` frames, each answer after the hold-fire rule when it is on. Reads nothing it
 * doesn't need (no observation). */
function step(env: Env, actions: Action[], ticks: number): void {
  env.beginStep(HOLD ? actions.map((a, slot) => holdFire(env, slot, a)) : actions, ticks)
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
  const answers: Action[][] = [[], []]
  const held = [0, 0]
  const heldAt: number[][] = [[], []]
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
    const played = SLOTS.map((slot) => holdFire(env, slot, CANDIDATES[pick[slot]]))
    for (const slot of SLOTS) {
      if (played[slot].fire !== CANDIDATES[pick[slot]].fire) {
        held[slot] += 1
        heldAt[slot].push(turn + 1)
      }
    }
    step(env, played, TICKS)
    answers[0].push(played[0])
    answers[1].push(played[1])
  }
  return { env, answers, differs, held, heldAt, turns: turn }
}

const [arm, stage, seedText, out, ...rest] = process.argv.slice(2)
if (arm !== 'separate' && arm !== 'joint') throw new Error(`unknown arm ${arm}; use separate or joint`)
const seed = Number(seedText)
const p: Record<string, number> = { k: 3, h: 6, m: 8, turns: Infinity, hold: 0, pair: 0, kill: 1000, life: 400, end: 20000, level: 60, near: 6, guard: 8, guardCells: 10 }
for (const kv of rest) {
  const [key, val] = kv.split('=')
  if (key === 'open') { OPEN = val.split(',').filter((s) => s.length > 0); continue }
  if (!(key in p)) throw new Error(`unknown setting ${key}`)
  p[key] = Number(val)
}
const w: Weights = { kill: p.kill, life: p.life, end: p.end, level: p.level, near: p.near, guard: p.guard, guardCells: p.guardCells }
if (p.hold !== 0 && p.hold !== 1) throw new Error('hold must be 0 or 1')
HOLD = p.hold === 1
if (!Number.isInteger(p.pair) || p.pair < 0) throw new Error('pair must be a whole number of frames, 0 for off')
PAIR = p.pair
const started = performance.now()
const { env, answers, differs, held, heldAt, turns } = play(arm, stage, seed, p.k, p.h, p.m, p.turns, w)
appendFileSync(out, JSON.stringify({
  player: `search-team-${arm}${HOLD ? '-hold' : ''}${PAIR > 0 ? `-pair${PAIR}` : ''}${OPEN.length > 0 ? `-open-${OPEN.join('-')}` : ''}`, arm, settings: { ...p, turns: Number.isFinite(p.turns) ? p.turns : null }, stage: Number(stage), seed,
  result: env.result, kills: SLOTS.map((slot) => killsOf(env, slot)), destroyed: destroyed(env), lives_lost: env.lost, turns,
  armor_pair: PAIR > 0 ? PAIR : null, eagle_open: OPEN.length > 0 ? OPEN : null, armor_kills: SLOTS.map((slot) => (env.session.scene.killInfo[slot] as Record<string, number>).armor ?? 0),
  armor_left: env.session.scene.tanks.filter((t: any) => t.side === 'bot' && t.alive && t.level === 'armor').length,
  armor_pair_kills: PAIR > 0 ? env.session.scene.armorPairKills : null,
  joint_differs: arm === 'joint' ? differs : null, held, held_at: heldAt, wall_s: Math.round((performance.now() - started) / 1000),
  answers,
}) + '\n')
