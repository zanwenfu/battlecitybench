// The browser viewer's own replay code (viewer/replay.ts), run over every run-log format in
// python/tests/fixtures/logs/: each must replay to the end and match every logged checkpoint, as
// python/battle_city_bench/llm/replay.py does for the same files.
import { readdirSync, readFileSync } from 'node:fs'
import { resolve } from 'node:path'
import { afterEach, describe, expect, it, vi } from 'vitest'
import { moveWords } from '../viewer/feed'
import { RealtimeReplay, Replay, RunLog, ruleLabel } from '../viewer/replay'

const FIXTURES = resolve(__dirname, '../../python/tests/fixtures/logs')

/** Read a fixture through RunLog.poll(), with the launcher's /api/runs answer stubbed by the file. */
async function load(name: string, edit: (text: string) => string = (text) => text): Promise<RunLog> {
  const text = edit(readFileSync(resolve(FIXTURES, name), 'utf8'))
  vi.stubGlobal('fetch', async () => new Response(text, { headers: { 'x-next-offset': String(text.length) } }))
  const log = new RunLog(name)
  expect(await log.poll()).toBe(true)
  return log
}

function play(log: RunLog): Replay | RealtimeReplay {
  const replay = log.config!.mode === 'realtime' ? new RealtimeReplay(log, log.config!) : new Replay(log, log.config!)
  for (let i = 0; i < 200_000 && !replay.done && replay.mismatch == null && !replay.waiting; i += 1) replay.tick()
  return replay
}

afterEach(() => {
  vi.unstubAllGlobals()
})

describe('viewer replay of the versus rules a log was played by', () => {
  it('passes mirrored on: P2 fires from the mirror image of where P1 does, in its own view', async () => {
    for (const [mirrored, offset] of [[true, 6], [false, 7]] as const) {
      const log = await load('v4_turn_versus_mirrored.jsonl', (text) => (mirrored ? text : text.replace('"mirrored": true', '"mirrored": false')))
      expect(log.config!.mirrored).toBe(mirrored)
      const replay = new Replay(log, log.config!)
      // eslint-disable-next-line @typescript-eslint/no-explicit-any
      const scene = replay.env.scene as any
      for (const [i, x, y, direction] of [[0, 64, 192, 'up'], [1, 128, 0, 'down']] as const) {
        const tank = scene.players[i].tank
        Object.assign(tank, { x, rx: x, y, ry: y, direction, helmetDuration: 0 })
      }
      const views = replay.env.step([{ fire: true }, { fire: true }], 1).observation.views!
      const [mine, theirs] = views.map((v) => v.bullets.find((b) => b.owner === 0)!)
      expect(mine.x - 64).toBe(6)
      expect(theirs.x - 64, `mirrored ${mirrored}`).toBe(offset)
    }
  })
})

describe('viewer replay of every log format', () => {
  const names = readdirSync(FIXTURES).filter((name) => name.endsWith('.jsonl'))

  it('has the fixtures', () => {
    expect(names.length).toBeGreaterThanOrEqual(13)
  })

  for (const name of names) {
    it(name, async () => {
      const log = await load(name)
      const replay = play(log)
      expect(replay.mismatch).toBeNull()
      if (replay instanceof RealtimeReplay) {
        expect(replay.checked).toBeGreaterThan(0)
      } else {
        expect(replay.shownTurns).toBe(log.turns.length)
      }
    })
  }

  it('the move log names a turn after a drive', () => {
    expect(moveWords('down', 1.3, 'left').words).toBe('Drive down 1.3 cells, then face left')
    expect(moveWords('down', null, 'left').words).toBe('Drive down')
    expect(moveWords('face_up').words).toBe('Turn to face up')
  })

  // The launcher page polls every 500 ms; a slow read must not overlap the next one, or the same
  // lines are added twice (seen live: turn 59 twice, then "Replay stopped: it no longer matches").
  it('overlapping polls add each record once', async () => {
    const text = readFileSync(resolve(FIXTURES, 'v4_turn_solo.jsonl'), 'utf8')
    const asked: number[] = []
    vi.stubGlobal('fetch', async (url: string) => {
      const from = Number(new URL(url, 'http://x').searchParams.get('from'))
      asked.push(from)
      await new Promise((done) => setTimeout(done, 20))
      return new Response(text.slice(from), { headers: { 'x-next-offset': String(text.length) } })
    })
    const log = new RunLog('v4_turn_solo.jsonl')
    await Promise.all([log.poll(), log.poll(), log.poll()])
    await log.poll()
    const turns = log.turns.map((t) => t.turn)
    expect(new Set(turns).size).toBe(turns.length)
    expect(turns.length).toBe(text.split('\n').filter((l) => l.includes('"type": "turn"')).length)
    expect(asked).toEqual([0, text.length])
    expect(play(log).mismatch).toBeNull()
  })

  // A game played under standing still costs a life, power-ups hurt or armor needs both tanks, replayed without its
  // rule, must not match.
  for (const [name, rule, off] of [
    ['v4_turn_still.jsonl', '"still_limit": 180', '"still_limit": null'],
    ['v4_turn_hurt.jsonl', '"powerups_hurt": true', '"powerups_hurt": false'],
    ['v4_turn_armor_pair.jsonl', '"armor_pair": 60', '"armor_pair": null'],
  ] as const) {
    it(`${name} replayed without its rule is caught`, async () => {
      const log = await load(name, (text) => text.replace(rule, off))
      expect(JSON.stringify(log.config)).toContain(off.replace(': ', ':'))
      expect(play(log).mismatch).not.toBeNull()
    })
  }

  it('names the rule a game was played under', () => {
    expect(ruleLabel({ still_limit: 180 })).toBe('standing still costs a life (3.0 s)')
    expect(ruleLabel({ powerups_hurt: true })).toBe('power-ups hurt')
    expect(ruleLabel({ armor_pair: 60 })).toBe('armor needs both tanks (1.0 s)')
    expect(ruleLabel({ eagle_open: ['top', 'left'] })).toBe("the eagle's wall open (top, left)")
    expect(ruleLabel({ view_window: 6 })).toBe('partial view (each tank sees 6 cells around it)')
    expect(ruleLabel({ view_window: 26 })).toBe('partial-view rules, full view (each tank sees the whole map)')
    expect(ruleLabel({})).toBeNull()
  })

  it('passes the partial view\'s window on, so each tank\'s window can be drawn, and leaves it off for other games', async () => {
    const log = await load('v4_turn_partial_view_talk.jsonl')
    const cells = log.config!.view_window!
    expect(cells).toBe(6)
    const replay = play(log)
    expect(replay.mismatch).toBeNull()
    const obs = replay.observation
    expect(obs.viewWindow).toBe(cells)
    expect(obs.views).toHaveLength(2)
    obs.views!.forEach((view, slot) => {
      const me = obs.tanks.find((t) => t.player === slot)
      const at = me ?? [{ x: 64, y: 192 }, { x: 128, y: 192 }][slot]
      expect(view.view!.window).toEqual({ x0: at.x - 8 * cells, y0: at.y - 8 * cells, x1: at.x + 16 + 8 * cells, y1: at.y + 16 + 8 * cells })
    })
    const plain = play(await load('v4_turn_talk.jsonl'))
    expect(plain.observation.views).toBeUndefined()
    expect(plain.observation.viewWindow).toBeUndefined()
  })

  // Without the drive distance the tanks drive on, so the viewer must report a mismatch.
  for (const name of ['v4_turn_drive_distance.jsonl', 'v4_realtime_drive_distance.jsonl']) {
    it(`${name} without its distances is caught`, async () => {
      const log = await load(name, (text) => text.replace(/, "distance": [0-9.]+/g, ''))
      expect(log.turns.some((t) => JSON.stringify(t).includes('"distance"'))).toBe(false)
      expect(play(log).mismatch).not.toBeNull()
    })
  }
})
