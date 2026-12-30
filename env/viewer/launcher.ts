/**
 * The launcher's server side, part of the viewer's dev server (vite.config.ts). It tells the page
 * what is set up (key names and where they come from, never their values; library versions; the
 * model menu), starts a series of games (one, or several in a row on consecutive variations) by
 * running the Python runner with the page's settings, stops it, and reports how it is going.
 *
 *   GET  /api/setup?keys=NAME,...   python -m battle_city_bench.llm.setup_info
 *   POST /api/play  {GameSettings}  starts game 1 of the series; returns { name, series } (log name, series id)
 *   POST /api/stop                  asks the runner to stop and starts no further game of the series;
 *                                   the runner finishes the log first, so it still replays
 *   GET  /api/status                { running, name, exitCode, output, series } of the latest game and series
 *   GET  /api/series                every series in runs/, newest first, with each game's result (read from the logs)
 *
 * One spending cap covers the whole series: each game gets what is left of it.
 *
 * Python: $BATTLE_CITY_PYTHON, else the repo's .venv (./play creates it), else python3.
 */
import { execFile, spawn, type ChildProcess } from 'node:child_process'
import { closeSync, existsSync, mkdirSync, openSync, readdirSync, readSync, statSync, unlinkSync, writeFileSync } from 'node:fs'
import type { IncomingMessage, ServerResponse } from 'node:http'
import { tmpdir } from 'node:os'
import { join } from 'node:path'
import type { Plugin } from 'vite'
import { checkSettings, logName, modelPlayers, keyNames, RUN_NAME, setupProblems, toToml, type GameSettings, type SetupInfo } from './settings.ts'

/** How long the runner gets to finish its log after Stop before it is killed. */
const STOP_GRACE_MS = 20_000
const OUTPUT_LINES = 300
/** Pause between the games of a series: the page shows the result, and log names (to the second) differ. */
const NEXT_GAME_MS = 3_000
/** Results that mean the game ran to its end; anything else stops the series. */
const PLAYED_OUT = new Set(['won', 'eagle', 'dead', 'timeout', 'turn_limit', 'ammo'])

interface Series {
  id: string
  settings: GameSettings
  /** Logs of the games started so far, in order. */
  names: string[]
  /** Estimated US dollars spent by the finished games. */
  spent: number
  stopRequested: boolean
  /** The next game's start, while the series pauses between games. */
  next: NodeJS.Timeout | null
  /** Why the series ended; null while it goes on. */
  endedBy: 'done' | 'stopped' | 'cost_limit' | 'failed' | null
}

interface Game {
  name: string
  child: ChildProcess
  startedAt: number
  running: boolean
  exitCode: number | null
  practice: boolean
  /** The runner's console output (progress, errors); key values are never printed by it. */
  output: string[]
}

function pythonPath(repo: string): string {
  if (process.env.BATTLE_CITY_PYTHON) return process.env.BATTLE_CITY_PYTHON
  const venv = process.platform === 'win32' ? join(repo, '.venv', 'Scripts', 'python.exe') : join(repo, '.venv', 'bin', 'python')
  return existsSync(venv) ? venv : 'python3'
}

// eslint-disable-next-line @typescript-eslint/no-explicit-any
type Json = Record<string, any>

/** The first and the last complete line of a log: its config and, once it has ended, its summary. */
function headAndTail(path: string): [unknown, unknown] {
  const fd = openSync(path, 'r')
  try {
    const size = statSync(path).size
    const read = (from: number, length: number) => {
      const buffer = Buffer.alloc(Math.max(0, Math.min(length, size - from)))
      readSync(fd, buffer, 0, buffer.length, from)
      return buffer.toString('utf8')
    }
    const parse = (line: string | undefined) => {
      try {
        return line == null || line.trim() === '' ? null : JSON.parse(line)
      } catch {
        return null
      }
    }
    const head = read(0, 256 * 1024)
    const tail = read(Math.max(0, size - 64 * 1024), 64 * 1024).split('\n').filter((l) => l.trim() !== '')
    return [parse(head.includes('\n') ? head.slice(0, head.indexOf('\n')) : undefined), parse(tail.at(-1))]
  } finally {
    closeSync(fd)
  }
}

/** One game of a series, as its log tells it. */
export interface SeriesGame {
  name: string
  game: number
  seed: number
  result: string | null
  kills: number
  deaths: number
  score: number
  gameSeconds: number | null
  answers: number
  costUsd: number | null
  wallSeconds: number | null
}

export interface SeriesReport {
  id: string
  games: number
  config: Record<string, unknown>
  played: SeriesGame[]
}

/** Every series in the runs folder, newest first, from the logs' config and summary lines. */
export function seriesReports(runsDir: string): SeriesReport[] {
  const byId = new Map<string, SeriesReport>()
  let names: string[] = []
  try {
    names = readdirSync(runsDir).filter((name) => RUN_NAME.test(name)).sort()
  } catch {
    return []
  }
  for (const name of names) {
    let config: Json | null = null
    let summary: Json | null = null
    try {
      ;[config, summary] = headAndTail(join(runsDir, name)) as [Json | null, Json | null]
    } catch {
      continue
    }
    const series = config?.type === 'config' ? config.series : null
    if (series == null || typeof series.id !== 'string') continue
    if (summary?.type !== 'summary') summary = null
    const report: SeriesReport = byId.get(series.id) ??
      { id: series.id, games: series.games, config: { ...config, system: undefined, p2_system: undefined }, played: [] }
    byId.set(series.id, report)
    const sum = (kills: Record<string, number> | undefined) => Object.values(kills ?? {}).reduce((a, b) => a + b, 0)
    report.played.push({
      name,
      game: series.game,
      seed: config!.seed,
      result: summary?.result ?? null,
      kills: sum(summary?.kills) + sum(summary?.p2?.kills),
      deaths: (summary?.deaths ?? 0) + (summary?.p2?.deaths ?? 0),
      score: summary?.team_score ?? summary?.score ?? 0,
      gameSeconds: summary?.game_seconds ?? null,
      answers: summary?.turns ?? 0,
      costUsd: summary?.total_cost_usd ?? null,
      wallSeconds: summary?.wall_seconds ?? null,
    })
  }
  return [...byId.values()].reverse()
}

function send(res: ServerResponse, status: number, body: unknown): void {
  res.statusCode = status
  res.setHeader('content-type', 'application/json')
  res.setHeader('cache-control', 'no-store')
  res.end(JSON.stringify(body))
}

async function readJson(req: IncomingMessage): Promise<unknown> {
  let data = ''
  for await (const chunk of req) {
    data += chunk
    if (data.length > 100_000) throw new Error('request too large')
  }
  return JSON.parse(data || '{}')
}

export function launcherApi(repo: string, runsDir: string): Plugin {
  const python = pythonPath(repo)
  const pythonDir = join(repo, 'python')
  const configDir = join(tmpdir(), 'battle-city-bench')
  let game: Game | null = null
  let series: Series | null = null

  function setupInfo(keys: string[]): Promise<SetupInfo> {
    return new Promise((resolve, reject) => {
      execFile(python, ['-m', 'battle_city_bench.llm.setup_info', ...keys], { cwd: pythonDir, timeout: 30_000 },
        (error, stdout, stderr) => {
          if (error) {
            const missing = (error as NodeJS.ErrnoException).code === 'ENOENT'
            reject(new Error(missing
              ? `Python was not found (${python}). Start the launcher with ./play from the project folder; it sets Python up.`
              : `The setup check failed: ${(stderr || error.message).trim().split('\n').slice(-1)[0]}`))
            return
          }
          resolve(JSON.parse(stdout) as SetupInfo)
        })
    })
  }

  /** Start the series' next game: the next variation, with what is left of the spending cap. */
  function start(current: Series): Game {
    const index = current.names.length
    const cap = current.settings.maxCostUsd
    const settings: GameSettings = {
      ...current.settings,
      seed: current.settings.seed + index,
      maxCostUsd: cap == null ? null : Math.round((cap - current.spent) * 1e6) / 1e6,
    }
    // Names carry the start time to the second; never reuse one, or a log would be overwritten.
    let when = new Date()
    while (existsSync(join(runsDir, logName(settings, when)))) when = new Date(when.getTime() + 1000)
    const name = logName(settings, when)
    current.names.push(name)
    mkdirSync(configDir, { recursive: true })
    mkdirSync(runsDir, { recursive: true })
    const config = join(configDir, name.replace(/\.jsonl$/, '.toml'))
    writeFileSync(config, toToml(settings))
    // The page can read the log from the start; the runner fills it. Removed below if it stays empty.
    const log = join(runsDir, name)
    writeFileSync(log, '')
    const args = ['-u', '-m', 'battle_city_bench.llm.run', '--config', config, '--out', runsDir, '--log-name', name,
      '--series', `${current.id}:${index + 1}:${current.settings.games}`]
    if (settings.practice) args.push('--dry-run')
    const child = spawn(python, args, {
      cwd: pythonDir,
      env: { ...process.env, PYTHONUNBUFFERED: '1' },
      stdio: ['ignore', 'pipe', 'pipe'],
    })
    const started: Game = { name, child, startedAt: Date.now(), running: true, exitCode: null, practice: settings.practice, output: [] }
    const keep = (chunk: Buffer) => {
      started.output.push(...chunk.toString('utf8').split('\n').filter((line) => line.trim() !== ''))
      started.output.splice(0, Math.max(0, started.output.length - OUTPUT_LINES))
    }
    child.stdout!.on('data', keep)
    child.stderr!.on('data', keep)
    const removeIfEmpty = () => {
      try {
        // A game that failed before writing anything leaves no empty entry in the past-games list.
        if (statSync(log).size === 0) unlinkSync(log)
      } catch {
        // Already gone.
      }
    }
    child.on('error', (error) => {
      started.output.push(`Could not start Python (${python}): ${error.message}`)
      started.running = false
      started.exitCode ??= -1
      removeIfEmpty()
      gameEnded(current, started)
    })
    child.on('exit', (code, signal) => {
      started.running = false
      started.exitCode = code ?? (signal != null ? -1 : null)
      removeIfEmpty()
      gameEnded(current, started)
    })
    return started
  }

  /** After a game: add its cost, then start the next one unless the series is over. */
  function gameEnded(current: Series, finished: Game): void {
    if (current.endedBy != null || current.next != null) return
    let summary: Json | null = null
    try {
      summary = headAndTail(join(runsDir, finished.name))[1] as Json | null
    } catch {
      // No log: the game failed before it began.
    }
    if (summary?.type !== 'summary') summary = null
    current.spent += summary?.total_cost_usd ?? 0
    const cap = current.settings.maxCostUsd
    if (current.stopRequested || summary?.result === 'stopped') current.endedBy = 'stopped'
    else if (summary?.result === 'cost_limit' || (cap != null && cap - current.spent < 0.01)) current.endedBy = 'cost_limit'
    else if (summary == null || !PLAYED_OUT.has(summary.result)) current.endedBy = 'failed'
    else if (current.names.length >= current.settings.games) current.endedBy = 'done'
    if (current.endedBy != null) return
    current.next = setTimeout(() => {
      current.next = null
      if (current.stopRequested) current.endedBy = 'stopped'
      else game = start(current)
    }, NEXT_GAME_MS)
  }

  /** "20261101T051500Z-k3f9": when the series started, plus a few random characters. */
  function seriesId(): string {
    return `${new Date().toISOString().replace(/[-:]/g, '').replace(/\.\d+Z$/, 'Z')}-${Math.random().toString(36).slice(2, 6)}`
  }

  return {
    name: 'battle-city-launcher',
    configureServer(server) {
      server.httpServer?.once('close', () => {
        if (series?.next != null) clearTimeout(series.next)
        if (game?.running) game.child.kill('SIGINT')
      })

      server.middlewares.use('/api/setup', (req, res) => {
        const url = new URL(req.url ?? '/', 'http://localhost')
        const extra = (url.searchParams.get('keys') ?? '').split(',').filter((k) => /^[A-Za-z_][A-Za-z0-9_]*$/.test(k))
        setupInfo(extra).then(
          (info) => send(res, 200, { ...info, pythonPath: python }),
          (error: Error) => send(res, 500, { error: error.message }),
        )
      })

      server.middlewares.use('/api/play', (req, res) => {
        if (req.method !== 'POST') return send(res, 405, { error: 'use POST' })
        const busy = () => game?.running === true || (series != null && series.endedBy == null)
        if (busy()) return send(res, 409, { error: 'A game is already running. Stop it first.' })
        readJson(req)
          .then(async (body) => {
            const settings = checkSettings(body)
            if (!settings.practice) {
              const info = await setupInfo(modelPlayers(settings).flatMap(keyNames))
              const problems = setupProblems(info, settings)
              if (problems.length > 0) return send(res, 400, { error: problems.join(' ') })
            }
            if (busy()) return send(res, 409, { error: 'A game is already running. Stop it first.' })
            series = { id: seriesId(), settings, names: [], spent: 0, stopRequested: false, next: null, endedBy: null }
            game = start(series)
            send(res, 200, { name: game.name, series: series.id })
          })
          .catch((error: Error) => send(res, 400, { error: error.message }))
      })

      server.middlewares.use('/api/stop', (req, res) => {
        if (req.method !== 'POST') return send(res, 405, { error: 'use POST' })
        const current = game
        if (series != null && series.endedBy == null) {
          series.stopRequested = true
          if (series.next != null) {
            // Between two games: just don't start the next one.
            clearTimeout(series.next)
            series.next = null
            series.endedBy = 'stopped'
          }
        }
        if (current == null || !current.running) return send(res, 200, { stopping: series?.endedBy === 'stopped' })
        current.child.kill('SIGINT')
        setTimeout(() => {
          if (current.running) current.child.kill('SIGKILL')
        }, STOP_GRACE_MS).unref()
        send(res, 200, { stopping: true })
      })

      server.middlewares.use('/api/status', (_req, res) => {
        if (game == null) return send(res, 200, { running: false, name: null, series: null })
        send(res, 200, {
          running: game.running,
          name: game.name,
          startedAt: game.startedAt,
          exitCode: game.exitCode,
          practice: game.practice,
          output: game.output.slice(-60),
          series: series == null ? null : {
            id: series.id,
            games: series.settings.games,
            names: series.names,
            spentUsd: Math.round(series.spent * 1e6) / 1e6,
            active: series.endedBy == null,
            between: series.next != null,
            endedBy: series.endedBy,
          },
        })
      })

      server.middlewares.use('/api/series', (_req, res) => {
        send(res, 200, seriesReports(runsDir))
      })
    },
  }
}
