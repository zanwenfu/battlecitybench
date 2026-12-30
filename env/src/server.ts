/**
 * Battle City environment over stdin/stdout: one JSON request per line in, one JSON response per line out.
 * Local pipes only, no network. See docs/agent-interface.md for the protocol.
 *
 *   → {"id": 1, "cmd": "reset", "args": {"stage": "1", "seed": 0}}
 *   ← {"id": 1, "ok": true, "result": {"observation": {...}, "info": {...}}}
 */
import { createInterface } from 'node:readline'
import { BattleCityEnv, ENV_VERSION, stageNames, type PlayerAction, type ResetOptions } from './env'
import { STEP_MS } from '../../battle-city/src/engine/Game'
import { engineFacts } from './facts'
import { CLOSE_GAP, ICE } from './perception'

interface Request {
  id?: unknown
  cmd?: unknown
  args?: Record<string, unknown>
}

// stdout carries the protocol; anything else that prints must not corrupt it.
console.log = console.error
console.info = console.error
console.warn = console.error

const env = new BattleCityEnv()

function handle(cmd: unknown, args: Record<string, unknown>): unknown {
  switch (cmd) {
    case 'info':
      return { version: ENV_VERSION, stages: stageNames(), stepMs: STEP_MS, facts: { ...engineFacts(), closeGapPx: CLOSE_GAP, ice: ICE } }
    case 'reset':
      return env.reset(args as ResetOptions)
    case 'step':
      return env.step(args.actions as (PlayerAction | null)[], args.ticks as number | undefined)
    case 'close':
      return null
    default:
      throw new Error(`unknown cmd ${JSON.stringify(cmd)}; use info, reset, step or close`)
  }
}

function send(message: unknown): void {
  process.stdout.write(JSON.stringify(message) + '\n')
}

const lines = createInterface({ input: process.stdin, crlfDelay: Infinity })
for await (const line of lines) {
  if (line.trim() === '') continue
  let request: Request
  try {
    request = JSON.parse(line)
  } catch {
    send({ id: null, ok: false, error: 'request is not valid JSON' })
    continue
  }
  try {
    send({ id: request.id ?? null, ok: true, result: handle(request.cmd, request.args ?? {}) })
  } catch (error) {
    send({ id: request.id ?? null, ok: false, error: error instanceof Error ? error.message : String(error) })
  }
  if (request.cmd === 'close') break
}
lines.close()
