/**
 * Results of game series (several games in a row on consecutive variations), from /api/series:
 * one row per series with averages, so two series can be compared (for example the same model at
 * two thinking efforts), and a button per game to watch it. Model text never reaches this table;
 * everything is set with textContent.
 */
import type { SeriesGame, SeriesReport } from './launcher'
import { ruleLabel } from './replay'

/** Results that mean a game ran to its end; others (stopped, cap, error, still running) aren't averaged. */
const PLAYED_OUT = new Set(['won', 'eagle', 'dead', 'timeout', 'turn_limit', 'ammo'])
const ENDINGS: Record<string, string> = {
  won: 'won',
  eagle: 'base lost',
  dead: 'out of lives',
  timeout: 'time up',
  turn_limit: 'answer limit',
  ammo: 'out of bullets',
  stopped: 'stopped',
  cost_limit: 'spending cap',
  error: 'error',
  invalid: 'unusable answers',
}

export interface SeriesTableDeps {
  /** "claude-haiku-5-5" → "Claude Haiku 5.5". */
  modelLabel: (model: string) => string
  /** Open a game's replay. */
  onWatch: (name: string) => void
}

function el<K extends keyof HTMLElementTagNameMap>(tag: K, className?: string, text?: string): HTMLElementTagNameMap[K] {
  const node = document.createElement(tag)
  if (className) node.className = className
  if (text != null) node.textContent = text
  return node
}

const average = (values: number[]) => values.reduce((a, b) => a + b, 0) / values.length
const range = (values: number[]) => (values.length > 1 ? ` (${Math.min(...values)}–${Math.max(...values)})` : '')

function started(id: string): string {
  const m = /^(\d{4})(\d{2})(\d{2})T(\d{2})(\d{2})(\d{2})Z/.exec(id)
  if (m == null) return id
  const date = new Date(Date.UTC(+m[1], +m[2] - 1, +m[3], +m[4], +m[5], +m[6]))
  return date.toLocaleString([], { month: 'short', day: 'numeric', hour: 'numeric', minute: '2-digit' })
}

function who(config: Record<string, any>, label: (model: string) => string): string { // eslint-disable-line @typescript-eslint/no-explicit-any
  const one = (model: string, options: Record<string, unknown> | undefined) => {
    if (model === 'idle') return 'Practice stand-in'
    const effort = typeof options?.effort === 'string' ? ` · ${options.effort} thinking` : ''
    return `${label(model)}${effort}`
  }
  const p1 = one(config.model, config.options)
  if (config.p2 != null) return `${p1} + ${one(config.p2.model, config.p2_options)}`
  return config.players?.[1] === 'autopilot' ? `${p1} + built-in AI` : p1
}

function how(config: Record<string, any>): string { // eslint-disable-line @typescript-eslint/no-explicit-any
  const rule = ruleLabel(config)
  if (config.mode !== 'realtime') return `turn-based, ${(config.decision_ticks / 60).toFixed(1)} s turns${rule != null ? `, ${rule}` : ''}`
  const speed = (config.speed ?? 1) !== 1 ? ` at ${config.speed}×` : ''
  const thinking = config.while_thinking === 'stop' ? `stops after ${(config.decision_ticks / 60).toFixed(1)} s` : 'keeps last order'
  return `real time${speed}, ${thinking}`
}

function money(dollars: number): string {
  return dollars < 1 ? `$${dollars.toFixed(3)}` : `$${dollars.toFixed(2)}`
}

/** One series as a table row; `games` lists each game with a Watch button. */
function row(report: SeriesReport, deps: SeriesTableDeps, live: boolean): HTMLTableRowElement {
  const config = report.config as Record<string, any> // eslint-disable-line @typescript-eslint/no-explicit-any
  const played = [...report.played].sort((a, b) => a.game - b.game)
  const done = played.filter((g) => g.result != null && PLAYED_OUT.has(g.result))
  const cells: (string | HTMLElement)[] = []
  cells.push(started(report.id))
  cells.push(who(config, deps.modelLabel))
  cells.push(how(config))
  cells.push(`stage ${config.stage}, variations ${config.seed}–${config.seed + report.games - 1}`)
  const unfinished = played.length - done.length
  cells.push(`${done.length} of ${report.games}${live ? ' (playing)' : ''}${unfinished > 0 && !live ? `, ${unfinished} not finished` : ''}`)
  cells.push(done.length === 0 ? '–' : `${average(done.map((g) => g.kills)).toFixed(1)}${range(done.map((g) => g.kills))}`)
  cells.push(done.length === 0 ? '–' : average(done.map((g) => g.deaths)).toFixed(1))
  const endings = new Map<string, number>()
  for (const g of done) endings.set(ENDINGS[g.result!] ?? g.result!, (endings.get(ENDINGS[g.result!] ?? g.result!) ?? 0) + 1)
  cells.push(done.length === 0 ? '–' : [...endings].map(([what, n]) => `${what} ×${n}`).join(', '))
  const seconds = done.map((g) => g.gameSeconds).filter((s): s is number => s != null)
  cells.push(seconds.length === 0 ? '–' : `${average(seconds).toFixed(0)} s`)
  const costs = played.map((g) => g.costUsd)
  cells.push(config.model === 'idle' ? 'free' : costs.some((c) => c != null) ? money(costs.reduce<number>((a, c) => a + (c ?? 0), 0)) : 'unknown')

  const games = el('div', 'series-games')
  for (const g of played) {
    const kills = `${g.kills} ${g.kills === 1 ? 'kill' : 'kills'}`
    const button = el('button', 'series-game', `${g.game}: ${g.result == null ? '…' : `${kills}, ${ENDINGS[g.result] ?? g.result}`}`)
    button.type = 'button'
    button.title = `Watch game ${g.game} (variation ${g.seed})`
    button.addEventListener('click', () => deps.onWatch(g.name))
    games.append(button)
  }
  cells.push(games)

  const tr = el('tr')
  for (const cell of cells) {
    const td = el('td')
    if (typeof cell === 'string') td.textContent = cell
    else td.append(cell)
    tr.append(td)
  }
  return tr
}

const HEADINGS = ['Started', 'AI', 'Time', 'Map', 'Games done', 'Avg kills', 'Avg lives lost', 'How they ended', 'Avg game time', 'Cost', 'Watch a game']

/** Draw the table of `reports` (newest first) into `container`; `liveId` marks a series still playing. */
export function renderSeries(container: HTMLElement, reports: SeriesReport[], deps: SeriesTableDeps, liveId: string | null): void {
  if (reports.length === 0) {
    container.replaceChildren(el('p', 'muted', 'No series yet. Choose 3 or 5 under "Games in a row" and press Play.'))
    return
  }
  const table = el('table', 'series-table')
  const head = el('tr')
  for (const heading of HEADINGS) head.append(el('th', undefined, heading))
  table.append(el('thead'), el('tbody'))
  table.tHead!.append(head)
  for (const report of reports) table.tBodies[0].append(row(report, deps, report.id === liveId))
  const scroll = el('div', 'series-scroll')
  scroll.append(table)
  container.replaceChildren(scroll)
}

/** One series in a few lines, for the result box under a game: its averages and its games. */
export function renderSeriesSummary(container: HTMLElement, report: SeriesReport, deps: SeriesTableDeps, live: boolean): void {
  const cells = [...row(report, deps, live).cells]
  const text = (i: number) => cells[i].textContent ?? ''
  const line = el('p', undefined,
    `Games done: ${text(4)} · average kills ${text(5)} · average lives lost ${text(6)} · ${text(7)} · ` +
    `average game time ${text(8)} · cost ${text(9)}`)
  container.replaceChildren(el('p', 'label', `This series: ${text(1)}, ${text(2)}, ${text(3)}`), line, cells[10].firstChild!)
}

export type { SeriesGame, SeriesReport }
