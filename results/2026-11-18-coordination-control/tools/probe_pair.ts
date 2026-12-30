// Is a copy of a two-tank game exact under the armor rule? (the coordination control, 18 Nov 2026). As
// results/2026-11-06-search-players/tools/probe.ts, with two tanks: plays fixed moves straight, through a fresh copy each
// step, and with side trips on copies between steps, and compares every step's whole state, the armor tanks' rule state
// included. Side trips advance the engine's id counters, which are only used as keys, so that comparison leaves out id
// numbers (ids, and the bullet ids a shot crosses or a threat is cancelled by), as tools/probe2.ts of the search players
// does; a field-by-field look (18 Nov) found nothing else that differs, with or without the rule. Then two checks broken on purpose: the rule taken off a copy,
// and the same game without the rule.
// Usage (bundle with ../../2026-11-06-search-players/tools/build.mjs): probe_pair.mjs [STAGE=2] [SEED=6] [STEPS=300] [PAIR=60]
import { createHash } from 'node:crypto'
import { BattleCityEnv } from '../../../env/src/env'
import { deepCopy, survey } from '../../2026-11-06-search-players/tools/clone'

const STAGE = process.argv[2] ?? '2', SEED = Number(process.argv[3] ?? 6), STEPS = Number(process.argv[4] ?? 300), PAIR = Number(process.argv[5] ?? 60)
const newEnv = (pair = PAIR) => {
  const e = new BattleCityEnv()
  e.reset({ stage: STAGE, seed: SEED, players: ['agent', 'agent'], ticksPerStep: 30, maxTicks: 10800, text: false, ...(pair > 0 ? { armorPair: pair } : {}) })
  return e
}
let x = 12345
const next = () => (x = (Math.imul(x, 1103515245) + 12345) >>> 0)
// Moves that keep both tanks off their own eagle's line most of the time: up, the outer side, stop; firing two in three.
const P1 = ['up', 'left', 'stop', 'up'], P2 = ['up', 'right', 'stop', 'up']
const fixed = Array.from({ length: STEPS }, () => [
  { move: P1[next() % 4], fire: next() % 3 !== 0 },
  { move: P2[next() % 4], fire: next() % 3 !== 0 },
])
const armorState = (e: any) => e.session.scene.tanks.filter((t: any) => t.level === 'armor').map((t: any) => [t.tankId, t.alive, t.hp, t.armorPairLast ?? null])
// The rule's own observation fields (armorPair, and armorPairKills, which the paired kills also show in killInfo) are
// left out, so a game without the rule differs only if its play does.
const RULE = new Set(['armorPair', 'armorPairKills'])
const hash = (e: any) => createHash('md5').update(JSON.stringify([e.observe(), armorState(e), e.session.scene.killInfo], (k, v) => (RULE.has(k) ? undefined : v))).digest('hex')
const IDS = new Set(['id', 'tankId', 'bulletId', 'ownerId', 'intoLineOf', 'crosses', 'cancelledBy', ...RULE])
const noIds = (e: any) => createHash('md5').update(JSON.stringify([e.observe(), armorState(e).map((s: any[]) => s.slice(1)), e.session.scene.killInfo],
  (k, v) => (IDS.has(k) ? undefined : v))).digest('hex')
const quiet = (e: any, actions: unknown[]) => { e.beginStep(actions, 30); while (!e.advance()); e.pending = null }

const a: any = newEnv()
const s = survey(a)
console.log('functions reached that are not class methods:\n ' + s.functions.join('\n '))
const straight: string[] = []
const straightNoIds: string[] = []
for (const act of fixed) { if (a.result) break; a.step(act, 30); straight.push(hash(a)); straightNoIds.push(noIds(a)) }
const sc = a.session.scene
const armorKills = [0, 1].map((i) => sc.killInfo[i]?.armor ?? 0)
const lone = sc.tanks.filter((t: any) => t.level === 'armor' && t.armorPairLast != null).length
console.log(`straight: ${straight.length} steps, result ${a.result}, armor kills ${JSON.stringify(armorKills)}, armor tanks with a lone hit pending ${lone}`)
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
// Broken on purpose: a copy whose scene has lost the rule (the engine's own hit handling), played on from the start.
const d: any = deepCopy(newEnv()); delete d.session.scene.applyHit; bad = 0
straight.forEach((want, i) => { if (!d.result) { d.step(fixed[i], 30); if (hash(d) !== want) bad += 1 } })
console.log(`broken on purpose (the rule taken off a copy): ${bad > 0 ? `${bad} steps differ, as they should` : 'SAME, the check is blind'}`)
const off: any = newEnv(0); bad = 0
straight.forEach((want, i) => { if (!off.result) { off.step(fixed[i], 30); if (hash(off) !== want) bad += 1 } })
console.log(`broken on purpose (no rule): ${bad > 0 ? `${bad} steps differ, as they should` : 'SAME, the check is blind'}`)
