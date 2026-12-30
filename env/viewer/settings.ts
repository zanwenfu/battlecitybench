/**
 * The launcher's game settings: what the page sends when you press Play, how the server checks
 * them, and how they become the Python runner's TOML config (python/battle_city_bench/llm/config.py).
 * Shared by the page (main.ts) and the dev server (launcher.ts), so both agree on every rule.
 */

export const EFFORTS = ['low', 'medium', 'high', 'xhigh', 'max'] as const
export type Effort = (typeof EFFORTS)[number]
export const JSON_MODES = ['schema', 'object', 'none'] as const
export type JsonMode = (typeof JSON_MODES)[number]
export type Provider = 'anthropic' | 'openai'
export type Teammate = 'none' | 'autopilot' | 'model'

/** Built-in stages '1'–'35' (env/src/stages.ts STAGE_COUNT; not imported here, the server can't load stage files). */
const STAGE_COUNT = 35
/** Most games in one series. */
export const MAX_GAMES = 10
/** The viewer only serves run logs named like this (vite.config.ts). */
export const RUN_NAME = /^[\w.-]+\.jsonl$/

/** One AI-controlled tank: which model, and how it is called. */
export interface ModelChoice {
  provider: Provider
  model: string
  /** anthropic: how hard it thinks before each answer. */
  effort: Effort
  /** anthropic: log a readable summary of its reasoning each turn (same price). */
  reasoning: boolean
  /** openai: server address; '' means OpenAI itself. */
  baseUrl: string
  /** openai: the environment variable holding the key; '' for a server that needs none. */
  keyEnv: string
  /** openai: how strictly the server is asked for JSON. */
  jsonMode: JsonMode
}

export interface GameSettings {
  mode: 'turn' | 'realtime'
  stage: string
  seed: number
  p1: ModelChoice
  /** Who drives P2: nobody, the game's built-in AI, or a second model (p2Model). */
  p2: Teammate
  p2Model: ModelChoice
  /** Turn mode: frames per turn. Real time with whileThinking 'stop': how long an order lasts. */
  decisionTicks: number
  /** Real time: game speed, 1 = 60 frames per second. */
  speed: number
  whileThinking: 'hold' | 'stop'
  maxSeconds: number
  /** Answers per model before the run stops; null = no limit. */
  maxTurns: number | null
  /** Estimated US dollars before the series stops (all its games together); null = no cap. */
  maxCostUsd: number | null
  /** Games in a row, on variations seed, seed + 1, ...: a series whose results are compared. */
  games: number
  /** Include the engine-computed LINES OF FIRE and DANGER in each turn. */
  assist: boolean
  /** A stand-in player that stands still: no AI, no key, no cost (the runner's --dry-run). */
  practice: boolean
}

export const DEFAULT_MODEL: ModelChoice = {
  provider: 'anthropic',
  model: 'claude-haiku-5-5',
  effort: 'medium',
  reasoning: true,
  baseUrl: '',
  keyEnv: 'OPENAI_API_KEY',
  jsonMode: 'schema',
}

export const DEFAULT_SETTINGS: GameSettings = {
  mode: 'turn',
  stage: '1',
  seed: 0,
  p1: DEFAULT_MODEL,
  p2: 'none',
  p2Model: DEFAULT_MODEL,
  decisionTicks: 12,
  speed: 1,
  whileThinking: 'hold',
  maxSeconds: 180,
  maxTurns: 30,
  maxCostUsd: 1,
  games: 1,
  assist: true,
  practice: false,
}

/** What python -m battle_city_bench.llm.setup_info reports (names of keys, never values). */
export interface SetupInfo {
  python: string
  packages: Record<'anthropic' | 'openai', { version: string | null; minimum: string; ok: boolean }>
  /** Where a run would get each key: "shell", ".env", or null. */
  keys: Record<string, 'shell' | '.env' | null>
  envFile: boolean
  anthropicSavedLogin: boolean
  models: CatalogModel[]
}

export interface CatalogModel {
  provider: Provider
  model: string
  label: string
  note: string
  /** US dollars per million tokens; null when unknown. */
  price: { input: number; output: number; cache_read: number; cache_write: number } | null
}

/** The key variables a model needs: any one of them will do. Empty when it needs none. */
export function keyNames(choice: ModelChoice): string[] {
  if (choice.provider === 'anthropic') return ['ANTHROPIC_API_KEY', 'ANTHROPIC_AUTH_TOKEN']
  return choice.keyEnv === '' ? [] : [choice.keyEnv]
}

/** The models that will actually be called. */
export function modelPlayers(s: GameSettings): ModelChoice[] {
  return [s.p1, ...(s.p2 === 'model' ? [s.p2Model] : [])]
}

/** Why the game can't start yet, in plain words; empty when it can. */
export function setupProblems(info: SetupInfo, s: GameSettings): string[] {
  if (s.practice) return []
  const problems: string[] = []
  for (const choice of modelPlayers(s)) {
    const pkg = info.packages[choice.provider]
    if (!pkg.ok) {
      problems.push(
        `The ${choice.provider} Python library is ${pkg.version == null ? 'missing' : `too old (${pkg.version})`}; ` +
          `quit and start ./play again to install version ${pkg.minimum} or newer.`,
      )
    }
    const names = keyNames(choice)
    if (names.length > 0 && !names.some((name) => info.keys[name] != null)) {
      problems.push(`No ${names[0]} found. Add ${names[0]}=... to the .env file in the project folder, then press Re-check.`)
    }
  }
  return [...new Set(problems)]
}

function fail(message: string): never {
  throw new Error(message)
}

function integer(value: unknown, name: string, min: number, max: number): number {
  if (typeof value !== 'number' || !Number.isInteger(value) || value < min || value > max) {
    fail(`${name} must be a whole number from ${min} to ${max}`)
  }
  return value
}

function number(value: unknown, name: string, min: number, max: number): number {
  if (typeof value !== 'number' || !Number.isFinite(value) || value < min || value > max) {
    fail(`${name} must be a number from ${min} to ${max}`)
  }
  return value
}

function oneOf<T extends string>(value: unknown, name: string, allowed: readonly T[]): T {
  if (!allowed.includes(value as T)) fail(`${name} must be one of ${allowed.join(', ')}`)
  return value as T
}

function text(value: unknown, name: string, pattern: RegExp, hint: string): string {
  if (typeof value !== 'string' || !pattern.test(value)) fail(`${name} ${hint}`)
  return value
}

function bool(value: unknown, name: string): boolean {
  if (typeof value !== 'boolean') fail(`${name} must be true or false`)
  return value
}

function checkModel(raw: unknown, who: string): ModelChoice {
  const m = (raw ?? {}) as Record<string, unknown>
  const provider = oneOf(m.provider, `${who} provider`, ['anthropic', 'openai'] as const)
  return {
    provider,
    model: text(m.model, `${who} model`, /^[\w.:/@+-]{1,120}$/, 'needs a model id (letters, digits and . : / @ + - _)'),
    effort: oneOf(m.effort, `${who} effort`, EFFORTS),
    reasoning: bool(m.reasoning, `${who} reasoning`),
    baseUrl: text(m.baseUrl, `${who} server address`, /^(|https?:\/\/[^\s"'\\]{1,300})$/, 'must start with http:// or https://'),
    keyEnv: text(m.keyEnv, `${who} key variable`, /^(|[A-Za-z_][A-Za-z0-9_]{0,99})$/, 'must be a variable name like OPENAI_API_KEY, or empty'),
    jsonMode: oneOf(m.jsonMode, `${who} JSON mode`, JSON_MODES),
  }
}

/** Check settings sent by the page; throws an Error with a plain message on the first problem. */
export function checkSettings(raw: unknown): GameSettings {
  const s = (raw ?? {}) as Record<string, unknown>
  const stage = text(s.stage, 'stage', /^\d{1,2}$/, `must be 1 to ${STAGE_COUNT}`)
  if (Number(stage) < 1 || Number(stage) > STAGE_COUNT) fail(`stage must be 1 to ${STAGE_COUNT}`)
  return {
    mode: oneOf(s.mode, 'mode', ['turn', 'realtime'] as const),
    stage,
    seed: integer(s.seed, 'seed', 0, 999_999_999),
    p1: checkModel(s.p1, 'Player 1'),
    p2: oneOf(s.p2, 'Player 2', ['none', 'autopilot', 'model'] as const),
    p2Model: checkModel(s.p2Model, 'Player 2'),
    decisionTicks: integer(s.decisionTicks, 'turn length', 1, 120),
    speed: number(s.speed, 'game speed', 0.1, 4),
    whileThinking: oneOf(s.whileThinking, 'while thinking', ['hold', 'stop'] as const),
    maxSeconds: integer(s.maxSeconds, 'time limit', 10, 600),
    maxTurns: s.maxTurns == null ? null : integer(s.maxTurns, 'answer limit', 1, 100_000),
    maxCostUsd: s.maxCostUsd == null ? null : number(s.maxCostUsd, 'spending cap', 0.01, 1000),
    games: integer(s.games, 'number of games', 1, MAX_GAMES),
    assist: bool(s.assist, 'engine hints'),
    practice: bool(s.practice, 'practice'),
  }
}

const str = (value: string) => JSON.stringify(value) // a TOML basic string uses the same escapes

function modelToml(table: string, m: ModelChoice): string[] {
  const lines = [`[${table}]`, `provider = ${str(m.provider)}`, `model = ${str(m.model)}`]
  if (m.provider === 'anthropic') {
    lines.push(`effort = ${str(m.effort)}`, `thinking_summary = ${m.reasoning}`)
  } else {
    if (m.baseUrl !== '') lines.push(`base_url = ${str(m.baseUrl)}`)
    lines.push(`api_key_env = ${str(m.keyEnv)}`, `json_mode = ${str(m.jsonMode)}`)
  }
  return lines
}

/** The runner's config file for these settings (see configs/*.toml for annotated examples). */
export function toToml(s: GameSettings): string {
  const lines = [
    '# Written by the launcher (./play) for one game.',
    '[run]',
    `mode = ${str(s.mode)}`,
    `stage = ${str(s.stage)}`,
    `seed = ${s.seed}`,
    `decision_ticks = ${s.decisionTicks}`,
    `speed = ${s.speed}`,
    `while_thinking = ${str(s.whileThinking)}`,
    `max_seconds = ${s.maxSeconds}`,
    `assist = ${s.assist}`,
  ]
  if (s.maxTurns != null) lines.push(`max_turns = ${s.maxTurns}`)
  if (s.maxCostUsd != null) lines.push(`max_cost_usd = ${s.maxCostUsd}`)
  lines.push('', ...modelToml('p1', s.p1))
  if (s.p2 === 'autopilot') lines.push('', '[p2]', 'provider = "autopilot"')
  if (s.p2 === 'model') lines.push('', ...modelToml('p2', s.p2Model))
  return lines.join('\n') + '\n'
}

/** The run log's file name, in the runner's own pattern: time, models, mode, stage, seed. */
export function logName(s: GameSettings, now: Date): string {
  const stamp = now.toISOString().replace(/[-:]/g, '').replace(/\.\d+Z$/, 'Z')
  const who = s.practice ? 'practice' : modelPlayers(s).map((m) => `${m.provider}-${m.model}`).join('_and_')
  const name = `${stamp}_${who.replace(/[^\w.-]/g, '_')}_${s.mode}_stage${s.stage}_seed${s.seed}.jsonl`
  return RUN_NAME.test(name) ? name : fail('could not make a valid log name')
}
