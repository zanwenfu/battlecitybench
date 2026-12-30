/**
 * The game library: one short entry per run log in runs/, for the page's "Watch" list.
 *
 * Each entry comes from the log's first line (its config) and last line (its summary), so building it reads about 20 KB
 * per log, not the whole file. Entries are kept in memory and rebuilt only for logs whose size or modification time
 * changed, so asking again is cheap even with thousands of logs.
 */
import { spawnSync } from 'node:child_process'
import { closeSync, existsSync, mkdirSync, openSync, readdirSync, readFileSync, readSync, statSync, writeFileSync } from 'node:fs'
import { resolve } from 'node:path'
import { modelFamily, shortModel } from './names.ts'

export type GameFormat = 'solo' | 'team' | 'talk' | 'duel' | 'free-for-all' | 'one-vs-two' | 'human'

export interface LibraryPlayer {
  label: string
  model: string
  family: ReturnType<typeof modelFamily>
}

export interface LibraryEntry {
  /** The public site only: the short name in the game's address (slug.ts). */
  slug?: string
  /** The public site only, for games of three or more (site-entries.ts): each player's side, who won, and how. */
  teams?: number[]
  winners?: string[]
  outcome?: string
  name: string
  /** When the game started (from the log's name), or the file's modification time. ISO string. */
  date: string
  bytes: number
  format: GameFormat
  /** "turn" (the game waits for each answer) or "realtime" (it never waits). */
  mode: string
  players: LibraryPlayer[]
  stage: number | null
  seed: number | null
  /** The summary's own result word ("won", "eagle", "p1", ...), or "unfinished" without a summary. */
  result: string
  /** One short line for the list: "Won, 20 kills", "GPT-6.1 Sol won", "Base lost, 7 kills". */
  headline: string
  /** For filtering: did the (first) side win? null for a draw, an unfinished game or a free-for-all. */
  won: boolean | null
  kills: number | null
  gameSeconds: number | null
  turns: number | null
  costUsd: number | null
  /** A broken or empty game (an API error, or no turn played): hidden from the list unless asked for. */
  broken: boolean
  promptVersion: string | null
  /** The game's rules in plain words: "Standard", "Only 30 bullets", "No hints", ... */
  rules: string
  /** The study folder a game came from (results/<folder>), or null for a game in runs/. */
  collection: string | null
}

const HEAD_BYTES = 64 * 1024
const TAIL_BYTES = 24 * 1024
const RUN_NAME = /^[\w.-]+\.jsonl$/

function readSlice(path: string, start: number, length: number): string {
  const fd = openSync(path, 'r')
  try {
    const buffer = Buffer.alloc(length)
    const read = readSync(fd, buffer, 0, length, start)
    return buffer.subarray(0, read).toString('utf8')
  } finally {
    closeSync(fd)
  }
}

function dateFromName(name: string): string | null {
  const m = /^(\d{4})(\d{2})(\d{2})T(\d{2})(\d{2})(\d{2})Z_/.exec(name)
  if (m == null) return null
  return new Date(Date.UTC(+m[1], +m[2] - 1, +m[3], +m[4], +m[5], +m[6])).toISOString()
}

type Json = Record<string, any>

function player(model: string, label?: string): LibraryPlayer {
  return { label: label ?? shortModel(model), model, family: modelFamily(model) }
}

/** The rule a game changed, in plain words, from its config. */
function rulesOf(config: Json): string {
  const pv = String(config.prompt_version ?? '')
  if (config.ammo != null) return `Only ${config.ammo} bullets`
  if (config.still_limit != null) return 'Standing still costs a life'
  if (config.assist === false) return 'No hints'
  if (/noadvice/.test(pv)) return 'No advice lines'
  if (config.versus_game === 'collect' || /^collect/.test(pv)) return 'Power-up race'
  if (config.view_window != null && Number(config.view_window) < 26) return 'Partial view'
  if (config.eagle_open != null) return 'Open eagle wall'
  if (config.armor_pair != null) return 'Armor needs both tanks'
  if (config.powerups_hurt === true) return 'Power-ups hurt'
  if (/joint/.test(pv)) return 'One model drives both tanks'
  if (/^1\.3/.test(pv)) return 'Prompt test'
  return 'Standard'
}

function describe(name: string, config: Json, summary: Json | null): Omit<LibraryEntry, 'name' | 'date' | 'bytes' | 'collection'> {
  const result: string = summary?.result ?? 'unfinished'
  const total = (kills: unknown) => Object.values((kills ?? {}) as Record<string, number>).reduce((a, b) => a + b, 0)
  // A team's kills are both tanks' kills: the summary keeps the second tank's apart.
  const kills = summary?.kills != null && typeof summary.kills === 'object' ? total(summary.kills) + total(summary.p2?.kills) : null
  const turns: number | null = typeof summary?.turns === 'number' ? summary.turns : null
  const broken = result === 'error' || (summary != null && turns === 0 && summary.arena_game == null)
  let format: GameFormat = 'solo'
  let players: LibraryPlayer[] = []
  let won: boolean | null = null
  let headline = ''

  if (config.provider === 'human') {
    format = 'human'
    // No names: the page may be public, and a person's name is theirs to share.
    players = [{ label: 'Human player', model: 'human', family: 'human' }]
  } else if (config.arena_game != null) {
    format = config.arena_game === 'free-for-all' ? 'free-for-all' : 'one-vs-two'
    const names: string[] = config.names ?? []
    const seats: Json[] = Array.isArray(config.seats) ? config.seats : []
    players = seats.length > 0
      ? seats.map((seat, i) => player(String(seat.model), names[i] != null ? shortModel(String(seat.model)) : undefined))
      : names.map((n) => player(n))
  } else if (config.versus === true) {
    format = 'duel'
    players = [player(String(config.model)), player(String(config.p2?.model ?? 'unknown'))]
  } else if (Array.isArray(config.players) && config.players.length === 2) {
    const talk = /talk/.test(String(config.prompt_version ?? '')) || config.talk === true
    format = talk ? 'talk' : 'team'
    players = config.players[1] === 'autopilot'
      ? [player(String(config.model)), player('autopilot', 'Built-in AI')]
      : [player(String(config.model)), player(String(config.p2?.model ?? config.model))]
  } else {
    players = [player(String(config.model))]
  }

  const secs = typeof summary?.game_seconds === 'number' ? summary.game_seconds : null
  if (summary == null) headline = 'Unfinished'
  else if (result === 'error') headline = 'Stopped by an error'
  else if (format === 'duel') {
    if (result === 'p1' || result === 'p2') {
      const winner = players[result === 'p1' ? 0 : 1]?.label ?? result
      headline = `${winner} won`
      won = result === 'p1'
    } else if (result === 'draw') headline = 'Draw'
    else headline = result === 'timeout' ? 'Time ran out' : result === 'stopped' ? 'Stopped early' : result
  } else if (format === 'free-for-all' || format === 'one-vs-two') {
    if (result === 'team0' || result === 'team1') headline = format === 'one-vs-two'
      ? (result === `team${summary.lone_side ?? 0}` ? 'The lone tank won' : 'The pair won')
      : `Team ${Number(result.slice(4)) + 1} won`
    else if (result === 'last_standing') headline = 'Last tank standing'
    else headline = result === 'timeout' ? 'Time ran out' : result
  } else {
    const k = kills != null ? `, ${kills} kill${kills === 1 ? '' : 's'}` : ''
    const words: Record<string, string> = {
      won: 'Won', dead: 'Out of lives', eagle: 'Base lost', timeout: 'Time ran out', ammo: 'Out of bullets',
      stopped: 'Stopped', turn_limit: 'Turn limit', draw: 'Draw',
    }
    headline = `${words[result] ?? result}${k}`
    won = result === 'won' ? true : ['dead', 'eagle', 'timeout', 'ammo'].includes(result) ? false : null
  }

  return {
    format,
    mode: String(config.mode ?? 'turn'),
    players,
    stage: config.stage != null ? Number(config.stage) : null,
    seed: typeof config.seed === 'number' ? config.seed : null,
    result,
    headline,
    won,
    kills: format === 'duel' || format === 'free-for-all' || format === 'one-vs-two' ? null : kills,
    gameSeconds: secs,
    turns,
    costUsd: typeof summary?.total_cost_usd === 'number' ? summary.total_cost_usd : typeof summary?.cost_usd === 'number' ? summary.cost_usd : null,
    broken,
    promptVersion: config.prompt_version ?? null,
    rules: rulesOf(config),
  }
}

/** Read one log's entry, or null when it has no readable config line. */
export function readEntry(runsDir: string, name: string): LibraryEntry | null {
  const path = resolve(runsDir, name)
  const stat = statSync(path)
  let head = readSlice(path, 0, Math.min(HEAD_BYTES, stat.size))
  // A config line longer than the usual head (a free-for-all's seven seats): read further, up to 1 MB.
  if (!head.includes('\n') && stat.size > HEAD_BYTES) head = readSlice(path, 0, Math.min(1024 * 1024, stat.size))
  const firstLine = head.split('\n', 1)[0]
  let config: Json
  try {
    config = JSON.parse(firstLine)
  } catch {
    return null // a config line longer than the head, or not a run log
  }
  if (config.type !== 'config') return null
  let summary: Json | null = null
  const tail = readSlice(path, Math.max(0, stat.size - TAIL_BYTES), Math.min(TAIL_BYTES, stat.size))
  const lines = tail.split('\n').filter((l) => l.trim() !== '')
  try {
    const last = JSON.parse(lines[lines.length - 1] ?? '')
    if (last.type === 'summary') summary = last
  } catch {
    // the last line is still being written, or was cut: the game shows as unfinished
  }
  return {
    name,
    date: dateFromName(name) ?? new Date(stat.mtimeMs).toISOString(),
    bytes: stat.size,
    collection: null,
    ...describe(name, config, summary),
  }
}

/** Where a study game lives: a loose file, or a member of an archive (index_study.py). */
type StudySource = { kind: 'file'; path: string } | { kind: 'tar'; archive: string; member: string }

/**
 * The library, newest first: the games in runs/ and the study's games from runs-study/index.jsonl, kept fresh by size
 * and modification time. A game in both places is listed once, from runs/.
 */
export class Library {
  private cache = new Map<string, { size: number; mtime: number; entry: LibraryEntry | null }>()
  private readonly runsDir: string
  private readonly studyDir: string
  private readonly repo: string
  private study: { mtime: number; entries: LibraryEntry[]; sources: Map<string, StudySource> } = { mtime: -1, entries: [], sources: new Map() }

  constructor(runsDir: string, studyDir: string, repo: string) {
    this.runsDir = runsDir
    this.studyDir = studyDir
    this.repo = repo
  }

  private loadStudy(): void {
    const index = resolve(this.studyDir, 'index.jsonl')
    let mtime: number
    try {
      mtime = statSync(index).mtimeMs
    } catch {
      return
    }
    if (mtime === this.study.mtime) return
    const entries: LibraryEntry[] = []
    const sources = new Map<string, StudySource>()
    for (const line of readFileSync(index, 'utf8').split('\n')) {
      if (line.trim() === '') continue
      let record: Json
      try {
        record = JSON.parse(line)
      } catch {
        continue
      }
      const name = String(record.name)
      sources.set(name, record.source as StudySource)
      entries.push({
        name,
        date: dateFromName(name) ?? new Date(0).toISOString(),
        bytes: 0,
        collection: String(record.collection),
        ...describe(name, record.config, record.summary ?? null),
      })
    }
    this.study = { mtime, entries, sources }
  }

  /** The file to serve for a game: in runs/, a loose study file, or one taken out of its archive (once, then cached). */
  resolve(name: string): string | null {
    if (!RUN_NAME.test(name)) return null
    const own = resolve(this.runsDir, name)
    if (existsSync(own)) return own
    this.loadStudy()
    const source = this.study.sources.get(name)
    if (source == null) return null
    if (source.kind === 'file') return resolve(this.repo, source.path)
    const cached = resolve(this.studyDir, 'cache', name)
    if (existsSync(cached)) return cached
    const out = spawnSync('nice', ['-n', '10', 'tar', '-xOf', resolve(this.repo, source.archive), source.member], { maxBuffer: 512 * 1024 * 1024 })
    if (out.status !== 0 || out.stdout.length === 0) return null
    mkdirSync(resolve(this.studyDir, 'cache'), { recursive: true })
    writeFileSync(cached, out.stdout)
    return cached
  }

  entries(): LibraryEntry[] {
    let names: string[] = []
    try {
      names = readdirSync(this.runsDir).filter((n) => RUN_NAME.test(n))
    } catch {
      names = []
    }
    const seen = new Set(names)
    for (const key of this.cache.keys()) if (!seen.has(key)) this.cache.delete(key)
    const out: LibraryEntry[] = []
    for (const name of names) {
      let stat
      try {
        stat = statSync(resolve(this.runsDir, name))
      } catch {
        continue
      }
      const cached = this.cache.get(name)
      let entry = cached?.entry ?? null
      if (cached == null || cached.size !== stat.size || cached.mtime !== stat.mtimeMs) {
        try {
          entry = readEntry(this.runsDir, name)
        } catch {
          entry = null
        }
        this.cache.set(name, { size: stat.size, mtime: stat.mtimeMs, entry })
      }
      if (entry != null) out.push(entry)
    }
    this.loadStudy()
    for (const entry of this.study.entries) if (!seen.has(entry.name)) out.push(entry)
    return out.sort((a, b) => (a.date < b.date ? 1 : a.date > b.date ? -1 : 0))
  }
}
