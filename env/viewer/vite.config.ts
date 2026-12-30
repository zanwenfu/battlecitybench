import { appendFileSync, closeSync, openSync, readdirSync, readFileSync, readSync, statSync, writeSync } from 'node:fs'
import { resolve } from 'node:path'
import { fileURLToPath } from 'node:url'
import { defineConfig, type Plugin } from 'vite'
import { launcherApi } from './launcher.ts'
import { Library } from './library.ts'

const here = fileURLToPath(new URL('.', import.meta.url))
const repo = resolve(here, '../..')
/** Where the LLM runner writes its logs (python/battle_city_bench/llm/run.py RUNS_DIR). */
const runsDir = resolve(repo, 'runs')
const RUN_NAME = /^[\w.-]+\.jsonl$/
/** The library: runs/ plus the study's games indexed in runs-study/ (library.ts, tools/index_study.py). */
const library = new Library(runsDir, resolve(repo, 'runs-study'), repo)

/** Where a log belongs: its batch (a sweep, runs/sweeps/<label>.json), stage and variation, and for a duel its players. */
interface RunBatch {
  batch: string
  stage: number
  seed: number
  p1?: string
  p2?: string
  /** The new games (llm/arena_sweep.py): which game, and which rotation of the players or side of the lone tank. */
  arena?: { game: string; rotation: number; lone_side: number }
}

/** Every sweep log's batch, from the sweep records in runs/sweeps/. */
function batches(): Map<string, RunBatch> {
  const out = new Map<string, RunBatch>()
  let files: string[] = []
  try {
    files = readdirSync(resolve(runsDir, 'sweeps')).filter((file) => file.endsWith('.json'))
  } catch {
    return out
  }
  for (const file of files) {
    try {
      const sweep = JSON.parse(readFileSync(resolve(runsDir, 'sweeps', file), 'utf8'))
      for (const game of sweep.games ?? []) {
        out.set(game.log, {
          batch: String(sweep.label),
          stage: game.stage,
          seed: game.seed,
          ...(game.p1 != null ? { p1: game.p1.name, p2: game.p2.name } : {}),
          ...(game.seats != null ? { arena: { game: String(sweep.settings?.game), rotation: game.rotation, lone_side: game.lone_side } } : {}),
        })
      }
    } catch {
      // A record still being written, or not a sweep record: its logs show as single games.
    }
  }
  return out
}

/**
 * GET /api/runs lists the run logs, newest first, each with its batch when a sweep record lists it. GET /api/runs/<name>?from=<byte> returns the log
 * from that byte on, with X-Next-Offset, so the page can follow a run while it is being written.
 * Only *.jsonl files directly inside runs/ are served.
 */
function runsApi(): Plugin {
  return {
    name: 'battle-city-runs',
    configureServer(server) {
      server.middlewares.use('/api/runs', (req, res) => {
        const url = new URL(req.url ?? '/', 'http://localhost')
        const name = decodeURIComponent(url.pathname.replace(/^\/+/, ''))
        if (name === '') {
          let runs: ({ name: string; size: number; modified: number } & Partial<RunBatch>)[] = []
          try {
            const known = batches()
            runs = readdirSync(runsDir)
              .filter((file) => RUN_NAME.test(file))
              .map((file) => {
                const stat = statSync(resolve(runsDir, file))
                return { name: file, size: stat.size, modified: stat.mtimeMs, ...known.get(file) }
              })
              .sort((a, b) => b.modified - a.modified)
          } catch {
            // No runs/ folder yet: report an empty list.
          }
          res.setHeader('content-type', 'application/json')
          res.end(JSON.stringify(runs))
          return
        }
        if (!RUN_NAME.test(name)) {
          res.statusCode = 404
          res.end('not found')
          return
        }
        const path = library.resolve(name)
        let size: number
        try {
          if (path == null) throw new Error('not found')
          size = statSync(path).size
        } catch {
          res.statusCode = 404
          res.end('not found')
          return
        }
        const from = Math.min(Math.max(0, Number(url.searchParams.get('from')) || 0), size)
        const buffer = Buffer.alloc(size - from)
        if (buffer.length > 0) {
          const fd = openSync(path, 'r')
          readSync(fd, buffer, 0, buffer.length, from)
          closeSync(fd)
        }
        res.setHeader('content-type', 'text/plain; charset=utf-8')
        res.setHeader('x-next-offset', String(size))
        res.setHeader('cache-control', 'no-store')
        res.end(buffer)
      })
    },
  }
}

/** A game a person played on the play-it-yourself page (human-game.ts humanRunName). */
const HUMAN_RUN = /^\d{8}T\d{6}Z_human-[a-z0-9-]{1,40}_(turn|realtime)_stage\d{1,2}_seed\d{1,3}\.jsonl$/
const HUMAN_RECORDS = new Set(['config', 'turn', 'input', 'summary'])
const HUMAN_MAX_BODY = 4 * 1024 * 1024

/**
 * POST /api/human/<name> adds lines to a person's game log in runs/ (human.ts). With "x-create: 1" the file must not
 * exist yet, so a game never writes over another; without it, it must exist. Every line must be one JSON record of a
 * run log's kinds.
 */
function humanApi(): Plugin {
  return {
    name: 'battle-city-human',
    configureServer(server) {
      server.middlewares.use('/api/human', (req, res) => {
        const name = decodeURIComponent(new URL(req.url ?? '/', 'http://localhost').pathname.replace(/^\/+/, ''))
        const fail = (status: number, message: string) => {
          res.statusCode = status
          res.end(message)
        }
        if (req.method !== 'POST') return fail(405, 'POST only')
        if (!HUMAN_RUN.test(name)) return fail(400, 'not a human game log name')
        const chunks: Buffer[] = []
        let size = 0
        req.on('data', (chunk: Buffer) => {
          size += chunk.length
          if (size <= HUMAN_MAX_BODY) chunks.push(chunk)
        })
        req.on('end', () => {
          if (size > HUMAN_MAX_BODY) return fail(413, 'too large')
          const body = Buffer.concat(chunks).toString('utf8')
          const lines = body.split('\n').filter((line) => line.trim() !== '')
          try {
            for (const line of lines) {
              const record = JSON.parse(line)
              if (!HUMAN_RECORDS.has(record?.type)) return fail(400, `unexpected record type ${String(record?.type)}`)
            }
          } catch {
            return fail(400, 'every line must be JSON')
          }
          const path = resolve(runsDir, name)
          const text = lines.map((line) => line + '\n').join('')
          try {
            if (req.headers['x-create'] === '1') {
              const fd = openSync(path, 'wx')
              writeSync(fd, text)
              closeSync(fd)
            } else {
              statSync(path)
              appendFileSync(path, text)
            }
          } catch (error) {
            return fail(409, error instanceof Error ? error.message : String(error))
          }
          res.end('ok')
        })
      })
    },
  }
}

/**
 * GET /api/library: one short entry per game in runs/ (players, format, result, map), newest first, for the page's
 * "Watch" list. Built from each log's first and last lines and cached by size and modification time (library.ts).
 */
function libraryApi(): Plugin {
  return {
    name: 'battle-city-library',
    configureServer(server) {
      server.middlewares.use('/api/library', (req, res) => {
        if (req.method !== 'GET') {
          res.statusCode = 405
          res.end()
          return
        }
        res.setHeader('Content-Type', 'application/json')
        res.setHeader('Cache-Control', 'no-store')
        res.end(JSON.stringify(library.entries()))
      })
    },
  }
}

export default defineConfig({
  root: here,
  plugins: [runsApi(), humanApi(), libraryApi(), launcherApi(repo, runsDir)],
  // The page imports the game engine and renderer from battle-city/ and the env from env/src.
  server: { port: 5174, fs: { allow: [repo] } },
})
