// The play-it-yourself page's recorder (viewer/human-game.ts): a person's game, in either mode, must replay exactly
// through the viewer's replay (viewer/replay.ts), as a model's does. python/tests/test_logs.py checks the same through
// Python's replay, on the two fixtures this file writes when run with WRITE_HUMAN_FIXTURES=1.
import { writeFileSync } from 'node:fs'
import { resolve } from 'node:path'
import { afterEach, describe, expect, it, vi } from 'vitest'
import type { PlayerAction } from '../src/env'
import { DECISION_TICKS, HumanGame, humanRunName, MAX_SECONDS, realtimeAction, type HumanMode } from '../viewer/human-game'
import { RealtimeReplay, Replay, RunLog } from '../viewer/replay'

const FIXTURES = resolve(__dirname, '../../python/tests/fixtures/logs')

function record(mode: HumanMode, drive: (game: HumanGame) => void): { game: HumanGame; text: string } {
  const lines: string[] = []
  let now = 0
  const game = new HumanGame({
    stage: '1', seed: 6, mode, player: 'test', practice: true,
    write: (r) => lines.push(JSON.stringify(r)),
    clock: () => (now += 250),
  })
  drive(game)
  return { game, text: lines.join('\n') + '\n' }
}

/** Paused: a fixed list of orders, every kind the page can give, until the game ends or 40 orders, then stop. */
const ORDERS: PlayerAction[] = [
  { move: 'up', fire: true }, { move: 'up', fire: true }, { move: 'up', fire: false }, { move: 'left', fire: true },
  { move: 'stop', face: 'right', fire: true }, { move: 'stop', fire: true }, { move: 'right', fire: true }, { move: 'stop', fire: false },
  { move: 'down', fire: false }, { move: 'stop', face: 'up', fire: false },
]
function pausedGame(game: HumanGame): void {
  for (let i = 0; i < 40 && !game.done; i += 1) {
    game.order(ORDERS[i % ORDERS.length])
    while (game.tick()) if (game.waiting || game.done) break
  }
  game.stop()
}

/** Real time: keys that change every so often, with a tap of fire and two arrows held together, for 15 s, then stop. */
function realtimeGame(game: HumanGame, frames = 900): void {
  const turns: ('up' | 'down' | 'left' | 'right')[] = ['up', 'left', 'up', 'right', 'down', 'left']
  for (let f = 0; f < frames && !game.done; f += 1) {
    const arrows = f % 150 < 120 ? [turns[Math.floor(f / 150) % turns.length]] : []
    if (f % 300 > 250) arrows.push('right')
    const fire = f % 90 < 40 || f % 97 === 0
    game.frame(realtimeAction({ arrows, fire }))
  }
  game.stop()
}

async function load(text: string): Promise<RunLog> {
  vi.stubGlobal('fetch', async () => new Response(text, { headers: { 'x-next-offset': String(text.length) } }))
  const log = new RunLog('human.jsonl')
  expect(await log.poll()).toBe(true)
  return log
}

function play(log: RunLog): Replay | RealtimeReplay {
  const replay = log.config!.mode === 'realtime' ? new RealtimeReplay(log, log.config!) : new Replay(log, log.config!)
  for (let i = 0; i < 400_000 && !replay.done && replay.mismatch == null && !replay.waiting; i += 1) replay.tick()
  return replay
}

afterEach(() => {
  vi.unstubAllGlobals()
})

describe('a person playing on the play-it-yourself page', () => {
  it('paused: logs one turn per order, at the main results settings, and replays exactly', async () => {
    const { game, text } = record('turn', pausedGame)
    const log = await load(text)
    expect(log.config).toMatchObject({ mode: 'turn', provider: 'human', model: 'human', players: ['agent'], decision_ticks: DECISION_TICKS, max_seconds: MAX_SECONDS })
    expect(log.turns.length).toBe(game.turns)
    expect(log.turns.length).toBeGreaterThan(10)
    expect(log.turns[1].decision.latency_s).toBe(0.25)
    expect(log.turns.map((t) => t.decision.move)).toContain('face_right')
    const replay = play(log)
    expect(replay.mismatch).toBeNull()
    expect(replay.shownTurns).toBe(log.turns.length)
    expect(log.summary).toMatchObject({ provider: 'human', player: 'test', practice: true })
  })

  it('real time: logs each key change at its frame with the state there, and replays exactly', async () => {
    const { game, text } = record('realtime', realtimeGame)
    const log = await load(text)
    expect(log.config).toMatchObject({ mode: 'realtime', speed: 1, while_thinking: 'hold' })
    expect(log.inputs.length).toBe(game.turns)
    expect(log.inputs.length).toBeGreaterThan(10)
    expect(log.inputs.every((input, i) => input.tick === log.turns[i].tick && input.source === 'human')).toBe(true)
    const replay = play(log) as RealtimeReplay
    expect(replay.mismatch).toBeNull()
    expect(replay.checked).toBe(log.turns.length)
    expect(log.summary!.end_tick).toBe(game.observation.tick)
    expect(replay.observation.tick, 'the replay reaches the frame the game ended at').toBe(log.summary!.end_tick)
  })

  it('real time: a changed key is caught by the replay', async () => {
    const { text } = record('realtime', realtimeGame)
    const lines = text.trim().split('\n').map((line) => JSON.parse(line))
    const input = lines.find((r) => r.type === 'input' && r.tick > 300 && r.action.move === 'left')
    input.action = { ...input.action, move: 'right' }
    const replay = play(await load(lines.map((r) => JSON.stringify(r)).join('\n') + '\n'))
    expect(replay.mismatch).not.toBeNull()
  })

  it('a key held on is not logged again; letting go is', () => {
    const { text } = record('realtime', (game) => {
      for (let f = 0; f < 30; f += 1) game.frame({ move: 'stop', fire: false })
      for (let f = 0; f < 30; f += 1) game.frame({ move: 'up', fire: false })
      for (let f = 0; f < 30; f += 1) game.frame({ move: 'stop', fire: false })
      game.stop()
    })
    const inputs = text.trim().split('\n').map((line) => JSON.parse(line)).filter((r) => r.type === 'input')
    expect(inputs.map((r) => r.action.move)).toEqual(['up', 'stop'])
  })

  it('names the log so the replay page lists it as a single game', () => {
    const name = humanRunName(new Date(Date.UTC(2026, 10, 8, 3, 4, 5)), { player: 'author', practice: false, mode: 'turn', stage: '12', seed: 6 })
    expect(name).toBe('20261108T030405Z_human-author_turn_stage12_seed6.jsonl')
    expect(humanRunName(new Date(0), { player: 'a', practice: true, mode: 'realtime', stage: '2', seed: 7 })).toContain('_human-a-practice_realtime_stage2_seed7')
  })
})

if (process.env.WRITE_HUMAN_FIXTURES === '1') {
  it('writes the fixtures', () => {
    writeFileSync(resolve(FIXTURES, 'v4_turn_human.jsonl'), record('turn', pausedGame).text)
    writeFileSync(resolve(FIXTURES, 'v4_realtime_human.jsonl'), record('realtime', realtimeGame).text)
  })
}
