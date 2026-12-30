// Where do side trips change the game? Compares the whole state, field by field, with and without side trips.
import { BattleCityEnv } from '../../../env/src/env'
import { deepCopy } from './clone'
const STAGE = process.argv[2] ?? '5', SEED = Number(process.argv[3] ?? 6), STEPS = Number(process.argv[4] ?? 120)
const newEnv = () => { const e = new BattleCityEnv(); e.reset({ stage: STAGE, seed: SEED, players: ['agent'], ticksPerStep: 30, maxTicks: 10800, text: false }); return e }
let x = 12345
const next = () => (x = (Math.imul(x, 1103515245) + 12345) >>> 0)
const MOVES = ['up', 'down', 'left', 'right', 'stop']
const fixed = Array.from({ length: STEPS }, () => ({ move: MOVES[next() % 5], fire: next() % 3 !== 0 }))
const quiet = (e: any, action: unknown) => { e.beginStep([action], 30); while (!e.advance()); e.pending = null }
function diff(a: any, b: any, path: string, out: Map<string, string>): void {
  if (a === b) return
  if (typeof a !== 'object' || typeof b !== 'object' || a === null || b === null) { const key = path.replace(/\[\d+\]/g, '[]'); if (!out.has(key)) out.set(key, `${JSON.stringify(a)} vs ${JSON.stringify(b)}`); return }
  for (const k of new Set([...Object.keys(a), ...Object.keys(b)])) diff(a[k], b[k], `${path}.${k}`, out)
}
const IDS = /\.(id|tankId|bulletId|ownerId)$|intoLineOf\.\d+$/
const a: any = newEnv(), c: any = newEnv()
const fields = new Map<string, string>(); let steps = 0, restFirst = -1
for (const act of fixed) {
  if (a.result || c.result) break
  for (let k = 0; k < 6; k += 1) { const side: any = deepCopy(c); for (let h = 0; h < 4 && !side.result; h += 1) quiet(side, { move: MOVES[next() % 5], fire: next() % 2 === 0 }) }
  a.step([act], 30); c.step([act], 30); steps += 1
  const here = new Map<string, string>(); diff(a.observe(), c.observe(), 'obs', here)
  for (const [k, v] of here) { fields.set(k, v); if (restFirst < 0 && !IDS.test(k)) restFirst = steps }
}
console.log(`${steps} steps; first step where something other than an id differs: ${restFirst}`); const other = [...fields].filter(([k]) => !IDS.test(k)); console.log(`fields that differ: ${fields.size}; not ids: ${other.length}`); for (const [k, v] of other) console.log(' ', k, v)
