/**
 * Two players that choose by trying answers on exact copies of the game. No model and no text: they read the game's state. The pace and the answers are the
 * models': one answer per 30 frames, chosen from moves the models' answer format can give, in the Table 1 setting (one player, 180 s).
 *
 *   ahead  Searches whole games with the game's real random stream, so it sees the future. Not a fair player: a reference for what this pace and these answers allow.
 *          Beam search: at each answer it keeps the WIDTH best games so far, tries every candidate from each, and stops at the first win.
 *   fair   (The file's name for it; "fair" overstates it: see the README.) Plans only with random streams of its own, so it doesn't know what the game's dice will do. For each candidate it plays K short
 *          futures of H answers on copies (the candidate, then a simple hunter) and takes the best average. With blind=1 its copies also forget each enemy's current route and plan, which the turn text
 *          doesn't show, but they run the real enemy code and keep the spawn timer and gun cooldowns. With blind=2 they keep only what the text gives: enemies as the rules describe them, those hidden timers drawn afresh.
 *   aim    A simple real-time script: stands still, turns to the nearest enemy and fires unless that line reaches its own eagle (delay= only).
 *
 *   fair with delay=D is the same player in real time, on a game clock: the game runs on while it thinks. Asked at frame t, its answer takes effect at frame t+D, the tank holding its last order until
 *          then, and the next question comes one frame later, as in the harness's real-time runner (realtime.py). Its thinking itself takes no game time: the delay is the only cost, as in the delay curve.
 *          budget=B limits it to what it could simulate in that delay, at B frames per second of delay (about 50,000 is one cluster core here). seq=FILE takes the delays of a model's own game,
 *          answer by answer, knowing only the mean of the last three, as the model's text says.
 *
 * Usage (bundle with build.mjs, run with node): search.mjs PLAYER STAGE SEED OUT.jsonl key=value...   (ahead: width=; fair: k= h= delay= blind= budget= seq=; aim: delay=)
 * Appends one JSON line with the game's answers; plans_to_logs.py plays them through the normal harness, so the game that counts is an ordinary, checked log.
 */
import { appendFileSync, readFileSync } from 'node:fs'
import { scanLane } from '../../../battle-city/src/engine/ai/lane'
import { deepCopy } from './clone'
import { CANDIDATES, CELL, destroyed, DIRS, type Env, foes, forgetRoutes, hunter, kills, me, mix, newGame, play, rulesOnly, run, TICKS, value, type Weights } from './game'

interface Node { env: Env; score: number; last: Link | null }
interface Link { parent: Link | null; action: number }
const pathOf = (l: Link | null) => { const out: number[] = []; for (; l != null; l = l.parent) out.push(l.action); return out.reverse() }

function ahead(stage: string, seed: number, width: number, w: Weights): { env: Env; path: number[] } {
  let layer: Node[] = [{ env: newGame(stage, seed), score: 0, last: null }]
  let best: { env: Env; path: number[]; rank: number } | null = null
  while (layer.length > 0) {
    const next: Node[] = []
    for (const node of layer) {
      for (let i = 0; i < CANDIDATES.length; i += 1) {
        const env = deepCopy(node.env)
        play(env, CANDIDATES[i])
        const link = { parent: node.last, action: i }
        if (env.result === 'won') return { env, path: pathOf(link) }
        if (env.result != null) {
          const rank = kills(env) * 100 + destroyed(env) - env.lost
          if (best == null || rank > best.rank) best = { env, path: pathOf(link), rank }
        } else next.push({ env, score: value(env, w), last: link })
      }
    }
    // The best game at each place, so the beam doesn't fill with nearly the same game.
    next.sort((a, b) => b.score - a.score)
    const places = new Set<string>()
    const kept: Node[] = []
    for (const node of next) {
      const tank = me(node.env)
      const place = `${tank == null ? 'x' : `${Math.round(tank.x / CELL)},${Math.round(tank.y / CELL)},${tank.direction}`},${destroyed(node.env)},${node.env.lost}`
      if (places.has(place)) continue
      places.add(place)
      kept.push(node)
      if (kept.length === width) break
    }
    layer = kept
  }
  return { env: best!.env, path: best!.path }
}

/** Real time on a game clock: every order is D frames stale when it lands, in the player's futures as in the game. */
function fairDelayed(stage: string, seed: number, k: number, h: number, w: Weights, delay: number, blind: number, budget = 0, seq: number[] | null = null): { env: Env; path: number[]; delays: number[] } {
  const env = newGame(stage, seed)
  const path: number[] = [], delays: number[] = []
  for (let turn = 0; env.result == null; turn += 1) {
    const real = seq ? seq[turn % seq.length] : delay
    const last = delays.slice(-3)
    const expected = seq ? (last.length > 0 ? Math.max(1, Math.round(last.reduce((a, b) => a + b) / last.length)) : 60) : delay // what it can know: the text gives the mean of the last answers
    let frames = Math.max(h * TICKS, 3 * (expected + 1))
    let futures = k
    if (budget > 0) { // only what can be simulated while this answer is awaited: budget frames per second of its delay
      const each = (budget * real) / 60 / CANDIDATES.length
      futures = Math.max(1, Math.floor(each / frames))
      if (each < frames) frames = Math.max(expected + 1, Math.floor(each))
    }
    delays.push(real)
    let bestI = 0, bestV = -Infinity
    for (let i = 0; i < CANDIDATES.length; i += 1) {
      let total = 0
      for (let j = 0; j < futures; j += 1) {
        const copy = deepCopy(env)
        copy.session.scene.options.random.state = mix(Number(stage), seed, turn, j)
        if (blind === 1) forgetRoutes(copy)
        if (blind === 2) rulesOnly(copy)
        run(copy, null, expected)
        if (copy.result == null) run(copy, CANDIDATES[i], 1)
        for (let used = expected + 1; used < frames && copy.result == null; used += expected + 1) {
          const next = hunter(copy)
          run(copy, null, expected)
          if (copy.result == null) run(copy, next, 1)
        }
        total += value(copy, w)
      }
      if (total > bestV) { bestV = total; bestI = i }
    }
    run(env, null, real)
    if (env.result != null) break // the game ended before this answer landed
    run(env, CANDIDATES[bestI], 1)
    path.push(bestI)
  }
  return { env, path, delays }
}

/** A very simple real-time script for comparison: stands still, keeps turning to the nearest enemy and firing. Decides when asked; the answer lands D frames later. */
function aimDelayed(stage: string, seed: number, delay: number): { env: Env; path: number[] } {
  const env = newGame(stage, seed)
  const path: number[] = []
  const choose = (): number => {
    const tank = me(env)
    const enemies = foes(env)
    if (tank == null || enemies.length === 0) return CANDIDATES.findIndex((a) => a.move === 'stop' && a.fire && a.face == null)
    const near = enemies.reduce((a: any, b: any) => (Math.abs(b.x - tank.x) + Math.abs(b.y - tank.y) < Math.abs(a.x - tank.x) + Math.abs(a.y - tank.y) ? b : a))
    const dx = near.x - tank.x, dy = near.y - tank.y
    const face = Math.abs(dx) > Math.abs(dy) ? (dx < 0 ? 'left' : 'right') : dy < 0 ? 'up' : 'down'
    const ownGoal = scanLane(env.session.scene.map, [], tank, tank, face as any).hit.kind === 'eagle' // never fires along a line to its own eagle
    return CANDIDATES.findIndex((a) => a.move === 'stop' && a.fire === !ownGoal && a.face === face)
  }
  while (env.result == null) {
    const i = choose()
    run(env, null, delay)
    if (env.result != null) break
    run(env, CANDIDATES[i], 1)
    path.push(i)
  }
  return { env, path }
}

function fair(stage: string, seed: number, k: number, h: number, w: Weights, blind: number): { env: Env; path: number[] } {
  const env = newGame(stage, seed)
  const path: number[] = []
  for (let turn = 0; env.result == null; turn += 1) {
    let bestI = 0, bestV = -Infinity
    for (let i = 0; i < CANDIDATES.length; i += 1) {
      let total = 0
      for (let j = 0; j < k; j += 1) {
        const copy = deepCopy(env)
        const random = copy.session.scene.options.random
        if (copy.session.options.random !== random) throw new Error('two random streams in the copy')
        random.state = mix(Number(stage), seed, turn, j) // the same futures for every candidate, unrelated to the game's own stream
        if (blind === 1) forgetRoutes(copy)
        if (blind === 2) rulesOnly(copy)
        play(copy, CANDIDATES[i])
        for (let n = 1; n < h && copy.result == null; n += 1) play(copy, hunter(copy))
        total += value(copy, w)
      }
      if (total > bestV) { bestV = total; bestI = i }
    }
    play(env, CANDIDATES[bestI])
    path.push(bestI)
  }
  return { env, path }
}

const [player, stage, seedText, out, ...rest] = process.argv.slice(2)
const seed = Number(seedText)
const p: Record<string, number> = { width: 40, k: 3, h: 8, delay: 0, blind: 0, kill: 1000, life: 400, end: 20000, level: 60, near: 6, guard: 8, guardCells: 10 }
let seq: number[] | null = null
let seqName: string | null = null
for (const kv of rest) {
  const [key, val] = kv.split('=')
  if (key === 'budget') p.budget = Number(val)
  else if (key === 'seq') { seqName = val; seq = JSON.parse(readFileSync(val, 'utf8'))[`${stage}-${seedText}`]; p.delay = 1 } // the delays of a model's own game, in frames
  else if (!(key in p)) throw new Error(`unknown setting ${key}`)
  else p[key] = Number(val)
}
const w: Weights = { kill: p.kill, life: p.life, end: p.end, level: p.level, near: p.near, guard: p.guard, guardCells: p.guardCells }
const started = performance.now()
const { env, path, delays } = (player === 'ahead' ? ahead(stage, seed, p.width, w) : player === 'aim' ? aimDelayed(stage, seed, p.delay) : player === 'fair' && p.delay > 0 ? fairDelayed(stage, seed, p.k, p.h, w, p.delay, p.blind, p.budget ?? 0, seq) : player === 'fair' ? fair(stage, seed, p.k, p.h, w, p.blind) : (() => { throw new Error(`unknown player ${player}`) })()) as { env: Env; path: number[]; delays?: number[] }
appendFileSync(out, JSON.stringify({
  player, settings: p, stage: Number(stage), seed, result: env.result, kills: kills(env), destroyed: destroyed(env), lives_lost: env.lost, turns: path.length,
  wall_s: Math.round((performance.now() - started) / 1000), answers: path.map((i) => CANDIDATES[i]), ...(seq ? { delays, seq: seqName } : {}),
}) + '\n')
