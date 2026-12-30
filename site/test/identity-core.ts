/**
 * The identity check's core, shared by its Node runner (identity.ts) and its browser runner (identity-browser.ts): one
 * saved v1.2 game played again through the Play page's pipeline (game.ts, bcb_web.py on Pyodide, the engine in
 * TypeScript) with the model's logged answers in place of the model, compared line by line with its log.
 */
import { WebGame, type Ask } from '../src/play/game'
import type { PythonSide } from '../src/play/python'

export type Json = Record<string, any>

export function newCounts(): Counts {
  return {
    logs: 0, turns: 0, prompts: 0, promptsSame: 0, answers: 0, decisionsSame: 0, actionsSame: 0, outcomesSame: 0,
    checkpointsSame: 0, recordsSame: 0, rulesSame: 0, rules: 0, summariesSame: 0, costsSame: 0, costNotes: new Set(),
    problems: [],
  }
}

export function countsJson(counts: Counts): Json {
  return { ...counts, costNotes: [...counts.costNotes] }
}

/** The first place two JSON values differ, or null. `only` limits a comparison of objects to the expected side's keys. */
function diff(expected: unknown, actual: unknown, path = '', only = false): string | null {
  if (typeof expected !== typeof actual || Array.isArray(expected) !== Array.isArray(actual) || (expected === null) !== (actual === null)) {
    return `${path || '.'}: logged ${JSON.stringify(expected)?.slice(0, 120)}, rebuilt ${JSON.stringify(actual)?.slice(0, 120)}`
  }
  if (Array.isArray(expected)) {
    const a = actual as unknown[]
    if (expected.length !== a.length) return `${path}: logged ${expected.length} items, rebuilt ${a.length}`
    for (let i = 0; i < expected.length; i++) {
      const d = diff(expected[i], a[i], `${path}[${i}]`, only)
      if (d) return d
    }
    return null
  }
  if (expected !== null && typeof expected === 'object') {
    const e = expected as Json
    const a = actual as Json
    const keys = only ? Object.keys(e) : [...new Set([...Object.keys(e), ...Object.keys(a)])]
    for (const key of keys) {
      if (!(key in a)) return `${path}.${key}: missing from the rebuilt line`
      if (!(key in e)) return `${path}.${key}: only in the rebuilt line`
      const d = diff(e[key], a[key], `${path}.${key}`, only)
      if (d) return d
    }
    return null
  }
  return expected === actual ? null : `${path}: logged ${JSON.stringify(expected)?.slice(0, 160)}, rebuilt ${JSON.stringify(actual)?.slice(0, 160)}`
}

export interface Counts {
  logs: number
  turns: number
  prompts: number
  promptsSame: number
  answers: number
  decisionsSame: number
  actionsSame: number
  outcomesSame: number
  checkpointsSame: number
  recordsSame: number
  rulesSame: number
  rules: number
  summariesSame: number
  costsSame: number
  costNotes: Set<string>
  problems: string[]
}

export async function checkLog(py: PythonSide, name: string, records: Json[], counts: Counts): Promise<string> {
  const config = records[0]
  const logged = records.filter((r) => r.type === 'turn')
  const summary = records.find((r) => r.type === 'summary')
  const problems: string[] = []
  const v12 = config.mode === 'turn' && config.prompt_version == null && !config.turn_lookahead && !config.versus && config.arena == null
  if (!v12) throw new Error(`${name} is not a turn-mode prompt v1.2 game`)
  const specs = [{ provider: config.provider, model: config.model, options: config.options ?? {} }]
  if (config.p2 != null) specs.push({ provider: config.p2.provider, model: config.p2.model, options: config.p2_options ?? {} })
  const game = py.newGame(JSON.stringify({
    stage: config.stage, seed: config.seed, decision_ticks: config.decision_ticks, max_seconds: config.max_seconds,
    players: specs, log_prompts: true,
  }))
  const check = py.module('bcb_check')
  const used = specs.map(() => 0)
  // In place of the model: the answer it gave on this turn, as its provider sent it.
  const ask: Ask = async (request) => {
    const record = logged[used[request.slot]++]
    if (record == null || record.turn !== request.turn) throw new Error(`the log has no answer for turn ${request.turn}`)
    const decision = request.slot === 0 ? record.decision : record.p2.decision
    const text = check.logged_response(specs[request.slot].provider, JSON.stringify(decision)) as string
    return { text, latencyS: decision.latency_s, retries: decision.retries ?? 0 }
  }
  const web = new WebGame(game, ask)
  const lines = (await web.play()).map((line) => JSON.parse(line))
  game.destroy?.()

  // The rules each model got.
  const rebuiltConfig = lines[0]
  for (const key of ['system', 'p2_system']) {
    if (config[key] == null) continue
    counts.rules += 1
    if (config[key] === rebuiltConfig[key]) counts.rulesSame += 1
    else problems.push(`${key} differs`)
  }
  for (const key of ['mode', 'provider', 'model', 'p2', 'stage', 'seed', 'players', 'decision_ticks', 'max_seconds', 'assist']) {
    const d = diff(config[key], rebuiltConfig[key], `config.${key}`)
    if (config[key] !== undefined && d) problems.push(d)
  }
  // Every turn.
  const rebuilt = lines.filter((r) => r.type === 'turn')
  if (rebuilt.length !== logged.length) problems.push(`logged ${logged.length} turns, rebuilt ${rebuilt.length}`)
  for (let i = 0; i < Math.min(rebuilt.length, logged.length); i++) {
    const [e, a] = [logged[i], rebuilt[i]]
    counts.turns += 1
    const parts: [Json, Json][] = [[e, a], ...(e.p2 != null ? [[e.p2, a.p2] as [Json, Json]] : [])]
    for (const [ep, ap] of parts) {
      counts.prompts += 1
      counts.answers += 1
      if (ep.prompt === ap?.prompt) counts.promptsSame += 1
      else problems.push(`turn ${e.turn}: the text differs${firstLineDiff(ep.prompt, ap?.prompt)}`)
      if (!diff(ep.decision, ap?.decision, 'decision', true)) counts.decisionsSame += 1
      else problems.push(`turn ${e.turn}: ${diff(ep.decision, ap?.decision, 'decision', true)}`)
      if (!diff(ep.action, ap?.action)) counts.actionsSame += 1
      else problems.push(`turn ${e.turn}: ${diff(ep.action, ap?.action, 'action')}`)
      if (ep.outcome === ap?.outcome) counts.outcomesSame += 1
      else problems.push(`turn ${e.turn}: outcome logged ${JSON.stringify(ep.outcome)}, rebuilt ${JSON.stringify(ap?.outcome)}`)
    }
    if (!diff(e.after, a.after)) counts.checkpointsSame += 1
    else problems.push(`turn ${e.turn}: ${diff(e.after, a.after, 'after')}`)
    // The whole line, on the logged line's keys (older logs lack fields added since, like a decision's retries), but
    // for the cost estimates: they follow the price table, which was revised after some games (GLM 5's, on 5 Nov).
    const whole = diff(withoutCosts(e), withoutCosts(a), '', true)
    if (!whole) counts.recordsSame += 1
    else if (!problems.some((p) => p.startsWith(`turn ${e.turn}:`))) problems.push(`turn ${e.turn}: ${whole}`)
    const costs = parts.every(([ep, ap]) => ep.cost_usd === undefined || ep.cost_usd === ap?.cost_usd)
    if (costs) counts.costsSame += 1
    else counts.costNotes.add(`${name}: logged cost estimates differ (the price table has changed since this game)`)
  }
  // The summary, but for the wall-clock time.
  const rebuiltSummary = lines.find((r) => r.type === 'summary')
  if (summary != null) {
    const { wall_seconds: _w, ...expected } = summary
    const d = diff(withoutCosts(expected), withoutCosts(rebuiltSummary), 'summary', true)
    if (!d) counts.summariesSame += 1
    else problems.push(d)
  }
  counts.logs += 1
  counts.problems.push(...problems.slice(0, 5).map((p) => `${name}: ${p}`))
  return `${name}: ${logged.length} turns, ${parts(config)} - ${problems.length === 0 ? 'identical' : `${problems.length} differences`}`
}

/** A record without its cost estimates (a turn's and its P2 half's cost_usd; a summary's cost_usd and total_cost_usd). */
function withoutCosts(record: Json | undefined): Json | undefined {
  if (record == null) return record
  const { cost_usd: _c, total_cost_usd: _t, ...rest } = record
  if (rest.p2 != null && typeof rest.p2 === 'object') {
    const { cost_usd: _p, ...p2 } = rest.p2
    rest.p2 = p2
  }
  return rest
}

function parts(config: Json): string {
  return config.p2 != null ? `team of ${config.model} and ${config.p2.model}` : config.model
}

function firstLineDiff(a: string | undefined, b: string | undefined): string {
  const x = (a ?? '').split('\n')
  const y = (b ?? '').split('\n')
  for (let i = 0; i < Math.max(x.length, y.length); i++) {
    if (x[i] !== y[i]) return ` at line ${i + 1}: logged ${JSON.stringify(x[i])?.slice(0, 100)}, rebuilt ${JSON.stringify(y[i])?.slice(0, 100)}`
  }
  return ''
}

