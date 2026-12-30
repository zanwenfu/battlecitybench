// The launcher's series results (viewer/launcher.ts seriesReports), read from run logs the way the
// /api/series endpoint does: grouped by the "series" tag in each log's config line, with each
// game's result from its summary line, newest series first. Logs without a series tag are left out.
import { mkdtempSync, readFileSync, writeFileSync } from 'node:fs'
import { tmpdir } from 'node:os'
import { join, resolve } from 'node:path'
import { describe, expect, it } from 'vitest'
import { seriesReports } from '../viewer/launcher'
import { checkSettings, DEFAULT_SETTINGS } from '../viewer/settings'

const FIXTURE = resolve(__dirname, '../../python/tests/fixtures/logs/v4_turn_solo.jsonl')

/** A copy of a real log, tagged as one game of a series and given a summary with these numbers. */
function game(dir: string, name: string, series: object | null, summary: object | null): void {
  const lines = readFileSync(FIXTURE, 'utf8').trim().split('\n')
  const config = { ...JSON.parse(lines[0]), ...(series == null ? {} : { series }) }
  const body = lines.slice(1).filter((line) => JSON.parse(line).type !== 'summary')
  const end = summary == null ? [] : [JSON.stringify({ type: 'summary', ...summary })]
  writeFileSync(join(dir, name), [JSON.stringify(config), ...body, ...end].join('\n') + '\n')
}

describe('series results', () => {
  it('groups games by series, newest first, with each game from its summary', () => {
    const dir = mkdtempSync(join(tmpdir(), 'series-'))
    const won = { result: 'eagle', kills: { basic: 15, fast: 1 }, deaths: 2, score: 1700, game_seconds: 70.5, turns: 140, total_cost_usd: 0.061, wall_seconds: 480 }
    game(dir, '20261101T050000Z_a_turn_stage1_seed0.jsonl', { id: 'old-1', game: 1, games: 2 }, won)
    game(dir, '20261101T050900Z_a_turn_stage1_seed1.jsonl', { id: 'old-1', game: 2, games: 2 }, { ...won, result: 'dead', kills: { basic: 18 } })
    game(dir, '20261101T060000Z_a_turn_stage1_seed0.jsonl', { id: 'new-2', game: 1, games: 3 }, null) // still playing
    game(dir, '20261101T061000Z_a_turn_stage1_seed0.jsonl', null, won) // a single game: not a series
    writeFileSync(join(dir, 'notes.txt'), 'ignored')

    const reports = seriesReports(dir)
    expect(reports.map((r) => r.id)).toEqual(['new-2', 'old-1'])
    const [now, old] = reports
    expect(now.games).toBe(3)
    expect(now.played).toHaveLength(1)
    expect(now.played[0]).toMatchObject({ game: 1, result: null, kills: 0 })
    expect(old.played.map((g) => [g.game, g.seed, g.result, g.kills, g.deaths, g.costUsd])).toEqual([
      [1, 0, 'eagle', 16, 2, 0.061],
      [2, 0, 'dead', 18, 2, 0.061],
    ])
    expect(old.config.system).toBeUndefined() // the rules text isn't sent to the page
    expect(old.config.model).toBe(JSON.parse(readFileSync(FIXTURE, 'utf8').split('\n')[0]).model)
  })

  it('a missing folder has no series', () => {
    expect(seriesReports(join(tmpdir(), 'no-such-folder-for-series'))).toEqual([])
  })

  it('the number of games is checked', () => {
    expect(checkSettings({ ...DEFAULT_SETTINGS, games: 5 }).games).toBe(5)
    expect(() => checkSettings({ ...DEFAULT_SETTINGS, games: 0 })).toThrow(/number of games/)
    expect(() => checkSettings({ ...DEFAULT_SETTINGS, games: 11 })).toThrow(/number of games/)
    expect(() => checkSettings({ ...DEFAULT_SETTINGS, games: 2.5 })).toThrow(/number of games/)
  })
})
