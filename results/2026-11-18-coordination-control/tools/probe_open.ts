// Is a copy of a two-tank game exact with the eagle's wall open? (the coordination control, 18 Nov 2026). As probe_pair.ts
// for the armor rule: plays fixed moves straight, through a fresh copy each step, and with side trips on copies between
// steps, and compares every step's whole state (the observation, which holds the terrain, and the kill counts). Side trips
// advance the engine's id counters, which are only used as keys, so that comparison leaves out id numbers. Then the shovel,
// the one engine call the rule wraps: started in a copy mid-game (enemies frozen so the cycle runs to its end), the gaps
// must stay open at every step, the copy must play as the same shovel in a game replayed to that point does, and the
// original must be untouched. Two checks broken on purpose: a copy whose map lost the shovel's wrapper, and no rule.
// Usage (bundle with ../../2026-11-06-search-players/tools/build.mjs): probe_open.mjs [STAGE=12] [SEED=9] [STEPS=300] [SIDES=top,left]
import { createHash } from 'node:crypto'
import { BattleCityEnv } from '../../../env/src/env'
import { ITEM_SIZE_MAP, N_MAP } from '../../../battle-city/src/engine/constants'
import { deepCopy, survey } from '../../2026-11-06-search-players/tools/clone'

const STAGE = process.argv[2] ?? '12', SEED = Number(process.argv[3] ?? 9), STEPS = Number(process.argv[4] ?? 300)
const OPEN = (process.argv[5] ?? 'top,left').split(',')
const newEnv = (open: string[] | null = OPEN) => {
  const e = new BattleCityEnv()
  e.reset({ stage: STAGE, seed: SEED, players: ['agent', 'agent'], ticksPerStep: 30, maxTicks: 10800, text: false, ...(open ? { eagleOpen: open } : {}) })
  return e
}
let x = 12345
const next = () => (x = (Math.imul(x, 1103515245) + 12345) >>> 0)
const P1 = ['up', 'left', 'stop', 'up'], P2 = ['up', 'right', 'stop', 'up']
const fixed = Array.from({ length: STEPS }, () => [
  { move: P1[next() % 4], fire: next() % 3 !== 0 },
  { move: P2[next() % 4], fire: next() % 3 !== 0 },
])
const STOP = [{ move: 'stop' }, { move: 'stop' }]
// The rule's own observation field is left out, so a game without the rule differs only if its terrain or play does.
const RULE = new Set(['eagleOpen'])
const hash = (e: any) => createHash('md5').update(JSON.stringify([e.observe(), e.session.scene.killInfo], (k, v) => (RULE.has(k) ? undefined : v))).digest('hex')
const IDS = new Set(['id', 'tankId', 'bulletId', 'ownerId', 'intoLineOf', 'crosses', 'cancelledBy', ...RULE])
const noIds = (e: any) => createHash('md5').update(JSON.stringify([e.observe(), e.session.scene.killInfo], (k, v) => (IDS.has(k) ? undefined : v))).digest('hex')
const quiet = (e: any, actions: unknown[]) => { e.beginStep(actions, 30); while (!e.advance()); e.pending = null }
const gapsOpen = (map: any) => (map.eagleOpenRects as any[]).every((r) =>
  (map.rangeIndices(N_MAP.BRICK, ITEM_SIZE_MAP.BRICK, r) as number[]).every((t) => !map.bricks[t]) &&
  (map.rangeIndices(N_MAP.STEEL, ITEM_SIZE_MAP.STEEL, r) as number[]).every((t) => !map.steels[t]))

const a: any = newEnv()
console.log(`stage ${STAGE}, seed ${SEED}, open ${OPEN.join(',')}; gaps open at the start: ${gapsOpen(a.session.scene.map)}`)
console.log('functions reached that are not class methods:\n ' + survey(a).functions.join('\n '))
const straight: string[] = []
const straightNoIds: string[] = []
for (const act of fixed) { if (a.result) break; a.step(act, 30); straight.push(hash(a)); straightNoIds.push(noIds(a)) }
console.log(`straight: ${straight.length} steps, result ${a.result}, gaps open at the end: ${gapsOpen(a.session.scene.map)}`)
let b: any = newEnv(); let bad = 0
straight.forEach((want, i) => { b = deepCopy(b); b.step(fixed[i], 30); if (hash(b) !== want) bad += 1 })
console.log(`through a copy each step: ${bad} of ${straight.length} steps differ`)
const c: any = newEnv(); bad = 0; let idsOnly = 0
straight.forEach((want, i) => {
  for (let k = 0; k < 6; k += 1) {
    const side: any = deepCopy(c)
    for (let h = 0; h < 4 && !side.result; h += 1) quiet(side, [{ move: P1[next() % 4], fire: true }, { move: P2[next() % 4], fire: true }])
  }
  c.step(fixed[i], 30)
  if (noIds(c) !== straightNoIds[i]) bad += 1
  else if (hash(c) !== want) idsOnly += 1
})
console.log(`with side trips between steps: ${bad} of ${straight.length} steps differ apart from id numbers (${idsOnly} differ in id numbers only)`)

// The shovel in a copy, after a few steps, with the enemies frozen so the whole cycle plays.
const AT = Math.min(10, straight.length - 1)
const upTo = (e: any) => { for (let i = 0; i < AT && !e.result; i += 1) e.step(fixed[i], 30); e.session.scene.botFreezeTicks = 1e9; return e }
const base: any = upTo(newEnv())
const terrainBefore = JSON.stringify(base.observe().terrain)
const copy: any = deepCopy(base)
copy.session.scene.startShovel()
const replayed: any = upTo(newEnv())
replayed.session.scene.startShovel()
let open = gapsOpen(copy.session.scene.map), same = 0, steps = 0, sawSteel = false
for (let n = 0; n < 120 && !copy.result && copy.session.scene.shovelPhase !== 'none'; n += 1) {
  copy.step(STOP, 30); replayed.step(STOP, 30); steps += 1
  open = open && gapsOpen(copy.session.scene.map)
  sawSteel = sawSteel || copy.session.scene.shovelSteelShown
  if (noIds(copy) === noIds(replayed)) same += 1
}
console.log(`shovel started in a copy after ${AT} steps: ${steps} steps to its end (phase ${copy.session.scene.shovelPhase}, steel shown on the way: ${sawSteel}); ` +
  `gaps open at every step: ${open}; the copy plays as the game replayed to that point (id numbers aside, as a second game takes new ones) in ${same} of ${steps} steps; ` +
  `the original untouched: ${JSON.stringify(base.observe().terrain) === terrainBefore && base.session.scene.shovelPhase === 'none'}`)
// Broken on purpose: a copy whose map lost the wrapper (the engine's own shovel) walls the gaps in.
const lost: any = deepCopy(base); delete lost.session.scene.map.shovelConvert
lost.session.scene.startShovel()
console.log(`broken on purpose (the wrapper taken off a copy): ${gapsOpen(lost.session.scene.map) ? 'gaps still open, the check is blind' : 'gaps walled in, as they should be'}`)
const off: any = newEnv(null); bad = 0
straight.forEach((want, i) => { if (!off.result) { off.step(fixed[i], 30); if (hash(off) !== want) bad += 1 } })
console.log(`broken on purpose (no rule): ${bad > 0 ? `${bad} steps differ, as they should` : 'SAME, the check is blind'}`)
