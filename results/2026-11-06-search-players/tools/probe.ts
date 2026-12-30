// Is a copy of the game exact, and how fast is it? Plays fixed moves three ways and compares every step: straight; through a fresh copy each step; and with side trips between steps.
import { createHash } from 'node:crypto'
import { BattleCityEnv } from '../../../env/src/env'
import { deepCopy, survey } from './clone'

const STAGE = process.argv[2] ?? '5', SEED = Number(process.argv[3] ?? 6), STEPS = Number(process.argv[4] ?? 200)
const newEnv = () => { const e = new BattleCityEnv(); e.reset({ stage: STAGE, seed: SEED, players: ['agent'], ticksPerStep: 30, maxTicks: 10800, text: false }); return e }
let x = 12345
const next = () => (x = (Math.imul(x, 1103515245) + 12345) >>> 0)
const MOVES = ['up', 'down', 'left', 'right', 'stop']
const fixed = Array.from({ length: STEPS }, () => ({ move: MOVES[next() % 5], fire: next() % 3 !== 0 }))
const hash = (e: any) => createHash('md5').update(JSON.stringify(e.observe())).digest('hex')
const quiet = (e: any, action: unknown) => { e.beginStep([action], 30); while (!e.advance()); e.pending = null }

const a: any = newEnv()
const s = survey(a)
console.log('objects', s.objects); console.log('by class', JSON.stringify(s.byClass)); console.log('functions reached:\n ' + s.functions.join('\n '))
let t = performance.now(); let ticks = 0
const straight: string[] = []
for (const act of fixed) { if (a.result) break; a.step([act], 30); ticks += 30; straight.push(hash(a)) }
console.log(`straight: ${straight.length} steps with whole state each, ${(ticks / (performance.now() - t) * 1000).toFixed(0)} ticks/s, result ${a.result}, kills ${JSON.stringify(a.scene.killInfo[0])}`)
const q: any = newEnv(); t = performance.now(); ticks = 0
for (const act of fixed) { if (q.result) break; quiet(q, act); ticks += 30 }
console.log(`no state read: ${(ticks / (performance.now() - t) * 1000).toFixed(0)} ticks/s`)
let b: any = newEnv(); let bad = 0; t = performance.now(); let copies = 0
straight.forEach((want, i) => { b = deepCopy(b); copies += 1; b.step([fixed[i]], 30); if (hash(b) !== want) bad += 1 })
console.log(`through a copy each step: ${bad} of ${straight.length} steps differ`)
const c: any = newEnv(); bad = 0
straight.forEach((want, i) => {
  for (let k = 0; k < 6; k += 1) { const side: any = deepCopy(c); for (let h = 0; h < 4 && !side.result; h += 1) quiet(side, { move: MOVES[next() % 5], fire: next() % 2 === 0 }) }
  c.step([fixed[i]], 30); if (hash(c) !== want) bad += 1
})
console.log(`with side trips between steps: ${bad} of ${straight.length} steps differ`)
const d: any = newEnv(); for (let i = 0; i < 40; i += 1) quiet(d, fixed[i])
t = performance.now(); for (let i = 0; i < 2000; i += 1) deepCopy(d); console.log(`copy: ${((performance.now() - t) / 2000 * 1000).toFixed(0)} microseconds`)
const broken: any = newEnv(); broken.step([{ move: fixed[0].move === 'up' ? 'down' : 'up', fire: !fixed[0].fire }], 30)
console.log(`broken on purpose (first move changed): first step ${hash(broken) === straight[0] ? 'SAME, the check is blind' : 'differs, as it should'}`)
