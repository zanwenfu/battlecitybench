/**
 * How good was each answer a player actually gave? A search judges every logged answer, on exact copies at that moment of that game. It picks its favourite candidate on one set of futures, then scores that
 * favourite against the answer given on a second set, so picking the best of many noisy scores doesn't flatter the favourite. It costs no model call, and luck in what happened next doesn't count: both meet the same futures.
 * The judge knows the enemies' current plans, which no player sees, because it is grading, not playing: that makes its futures closer to what would really happen.
 * It is one judge's opinion: the value is a rule of thumb, so a high regret says the answer looked poor to this search, not that it was poor.
 *
 * Usage (bundle with build.mjs): regret.mjs LOG.jsonl OUT.jsonl LABEL key=value...   Appends one JSON line per game.
 */
import { appendFileSync, readFileSync } from 'node:fs'
import { deepCopy } from './clone'
import { type Action, CANDIDATES, type Env, hunter, kills, mix, newGame, play, value, type Weights } from './game'

const [path, out, label, ...rest] = process.argv.slice(2)
const p: Record<string, number> = { k: 3, h: 8, kill: 1000, life: 400, end: 20000, level: 60, near: 6, guard: 8, guardCells: 10 }
for (const kv of rest) { const [key, val] = kv.split('='); if (!(key in p)) throw new Error(`unknown setting ${key}`); p[key] = Number(val) }
const w: Weights = { kill: p.kill, life: p.life, end: p.end, level: p.level, near: p.near, guard: p.guard, guardCells: p.guardCells }
const records = readFileSync(path, 'utf8').split('\n').filter(Boolean).map((line) => JSON.parse(line))
const config = records.find((r) => r.type === 'config')
const stage = String(config.stage), seed = Number(config.seed)
const turns = records.filter((r) => r.type === 'turn')
const env: Env = newGame(stage, seed)
const judge = (turn: number, action: Action, first: number): number => {
  let total = 0
  for (let j = first; j < first + p.k; j += 1) {
    const copy = deepCopy(env)
    copy.session.scene.options.random.state = mix(Number(stage), seed, turn, j)
    play(copy, action)
    for (let n = 1; n < p.h && copy.result == null; n += 1) play(copy, hunter(copy))
    total += value(copy, w)
  }
  return total / p.k
}
const regrets: number[] = []
let mismatches = 0
for (const t of turns) {
  if (env.result != null) { mismatches += 1; break }
  const action: Action = t.action ?? { move: 'stop', fire: false }
  let favourite = action, best = judge(t.turn, action, 0)
  for (const c of CANDIDATES) {
    const v = judge(t.turn, c, 0)
    if (v > best) { best = v; favourite = c }
  }
  regrets.push(favourite === action ? 0 : Math.round(judge(t.turn, favourite, p.k) - judge(t.turn, action, p.k)))
  play(env, action)
  const tank = t.after?.p1
  const mine = env.session.scene.tanks.find((x: any) => x.side === 'player' && x.alive)
  if (tank != null && mine != null && (Math.abs(tank[0] - mine.x) > 1 || Math.abs(tank[1] - mine.y) > 1)) mismatches += 1
}
const sorted = [...regrets].sort((a, b) => a - b)
appendFileSync(out, JSON.stringify({
  player: label, stage: Number(stage), seed, answers: regrets.length, mean_regret: regrets.reduce((a, b) => a + b, 0) / Math.max(1, regrets.length), median_regret: sorted[sorted.length >> 1] ?? 0,
  big_mistakes: regrets.filter((r) => r >= 500).length, result: env.result, kills: kills(env), mismatches, regrets,
}) + '\n')
