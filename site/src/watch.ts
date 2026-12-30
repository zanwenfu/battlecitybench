/**
 * The Watch page: saved games of the study, replayed in the browser from their logs by the same engine that played
 * them, checked against the log after every turn (env/viewer/replay.ts), with the move log beside them.
 */
import { STEP_MS } from '../../battle-city/src/engine/Game'
import { Feed, formatCost, moveWords } from '../../env/viewer/feed'
import { Replay, type RunLog } from '../../env/viewer/replay'
import { Board } from './board'
import { resetEngineCounters } from './engine'
import { $, el, frame, TANK_ICONS } from './layout'
import { fetchLogText, runLogOf } from './logfile'
import { modelName, RESULTS, scoreTexts } from './words'

interface SavedGame {
  file: string
  agent: string
  team: boolean
  map: number
  variation: number
  result: string
  kills: number
  lives_lost: number
  turns: number
  game_seconds: number
  cost_usd: number | null
  packed_bytes: number
}

frame('watch', 'Watch')

const board = new Board()
const feed = new Feed($('feed'), $('feed-chips'), (slot) => playerName(slot), (slot) => TANK_ICONS[slot % TANK_ICONS.length])
let games: SavedGame[] = []
let current: SavedGame | null = null
let log: RunLog | null = null
let replay: Replay | null = null
let speed = 1
let paused = false
let accumulator = 0
let lastFrame = performance.now()
let loading = 0

function text(id: string, value: string): void {
  const node = $(id)
  if (node.textContent !== value) node.textContent = value
}

function playerName(slot: number): string {
  const config = log?.config
  if (config == null) return `P${slot + 1}`
  const model = slot === 0 ? config.model : config.p2?.model
  return model == null ? `P${slot + 1}` : modelName(model)
}

function renderList(): void {
  const byMap = new Map<number, SavedGame[]>()
  for (const game of games) byMap.set(game.map, [...(byMap.get(game.map) ?? []), game])
  $('games').replaceChildren(...[...byMap].map(([map, list]) => {
    const group = el('div', 'games-map')
    group.append(el('h3', undefined, `Map ${map}`))
    const row = el('div', 'games-row')
    for (const game of list) {
      const button = el('button', 'game-card')
      button.type = 'button'
      button.dataset.file = game.file
      button.setAttribute('aria-pressed', String(game === current))
      const won = game.result === 'won'
      button.append(
        el('strong', undefined, game.agent),
        el('span', won ? 'good' : 'muted', `${RESULTS[game.result]?.[0] ?? game.result} · ${game.kills} kills`),
      )
      button.addEventListener('click', () => void open(game))
      row.append(button)
    }
    group.append(row)
    return group
  }))
}

async function open(game: SavedGame): Promise<void> {
  const ticket = ++loading
  current = game
  history.replaceState(null, '', `#${game.file.replace(/\.jsonl\.gz$/, '')}`)
  renderList()
  replay = null
  feed.reset(null)
  text('status', `Loading ${game.agent} on map ${game.map}…`)
  text('sync', '')
  text('screen-label', '')
  let loaded: RunLog
  try {
    loaded = runLogOf(game.file, await fetchLogText(`games/${game.file}`))
  } catch (error) {
    text('status', `This game could not be loaded: ${error instanceof Error ? error.message : String(error)}`)
    return
  }
  if (ticket !== loading) return // another game was chosen meanwhile
  log = loaded
  resetEngineCounters() // the replay starts as a fresh engine process did when the game was played
  replay = new Replay(loaded, loaded.config!)
  feed.reset(loaded.config)
  accumulator = 0
  paused = false
  text('pause', '❚❚ Pause')
  const config = loaded.config!
  text('run-title', `${game.team ? `${playerName(0)} and ${playerName(1)} as a team` : playerName(0)} · map ${config.stage} · ` +
    `variation ${config.seed} · turn-based, ${(config.decision_ticks / 60).toFixed(1)} s a turn · ${game.turns} turns`)
  board.draw(replay.env.scene)
}

function spent(): string {
  let total = 0
  for (const turn of (log?.turns ?? []).slice(0, replay?.shownTurns ?? 0)) {
    for (const cost of [turn.cost_usd, turn.p2?.cost_usd]) if (typeof cost === 'number') total += cost
  }
  return formatCost(total)
}

function update(): void {
  if (replay == null || log == null) return
  const config = log.config!
  const scores = scoreTexts(replay.observation, config.max_seconds)
  text('score-p1-name', `P1 · ${playerName(0)}`)
  text('score-p1', scores.players[0])
  $('score-p2-card').hidden = replay.observation.players.length < 2
  if (replay.observation.players.length === 2) {
    text('score-p2-name', `P2 · ${playerName(1)}`)
    text('score-p2', scores.players[1])
  }
  text('score-enemies', scores.enemies)
  text('score-time', scores.time)
  text('score-spend', spent())
  feed.sync(log, replay.shownTurns)
  const latest = log.turns[replay.shownTurns - 1]
  if (latest != null) {
    const order = (d: { move: string | null; fire: boolean | null; cells?: number | null; then_face?: string | null }) => {
      const { arrow, words } = moveWords(d.move, d.cells, d.then_face)
      return `${arrow} ${words}${d.fire ? ' + fire' : ''}`
    }
    text('screen-label', [`P1: ${order(latest.decision)}`, ...(latest.p2 != null ? [`P2: ${order(latest.p2.decision)}`] : [])].join('   '))
  }
  if (replay.mismatch != null) {
    text('status', 'Replay stopped: it no longer matches the log')
    text('sync', `Out of sync at ${replay.mismatch}`)
    $('sync').className = 'bad'
  } else if (replay.done) {
    const result = log.summary?.result ?? replay.observation.status
    text('status', `Finished: ${(RESULTS[result ?? '']?.[0] ?? result ?? 'ended').toLowerCase()}`)
  } else {
    text('status', `Playing turn ${replay.next + 1} of ${replay.total}`)
  }
  if (replay.mismatch == null && replay.next > 0) {
    text('sync', `✓ Replay matches the log: this is exactly how the game went (checked ${replay.next} turns)`)
    $('sync').className = 'good'
  }
}

function step(now: number): void {
  const delta = Math.min(250, now - lastFrame)
  lastFrame = now
  if (replay != null && !paused) {
    accumulator += delta * speed
    while (accumulator >= STEP_MS) {
      if (!replay.tick()) {
        accumulator = 0
        break
      }
      accumulator -= STEP_MS
    }
    board.draw(replay.env.scene)
  }
  update()
  requestAnimationFrame(step)
}

async function main(): Promise<void> {
  await board.mount($('game'))
  $('pause').addEventListener('click', () => {
    paused = !paused
    text('pause', paused ? '▶ Resume' : '❚❚ Pause')
  })
  $('restart').addEventListener('click', () => current != null && void open(current))
  for (const button of document.querySelectorAll<HTMLButtonElement>('[data-speed]')) {
    button.addEventListener('click', () => {
      speed = Number(button.dataset.speed)
      for (const b of document.querySelectorAll<HTMLButtonElement>('[data-speed]')) b.setAttribute('aria-pressed', String(b === button))
    })
    button.setAttribute('aria-pressed', String(Number(button.dataset.speed) === speed))
  }
  const index = (await (await fetch('games/index.json', { credentials: 'omit' })).json()) as { games: SavedGame[] }
  games = index.games
  const size = games.reduce((sum, g) => sum + g.packed_bytes, 0)
  text('games-note', `${games.length} saved games of the study (${(size / 1e6).toFixed(1)} MB in all). Every agent of the ` +
    'solo table on maps 1 and 14, variation 6, and two Claude Haiku 5.5 tanks as a team. Pick one.')
  const wanted = games.find((g) => `#${g.file.replace(/\.jsonl\.gz$/, '')}` === location.hash) ?? games[0]
  renderList()
  requestAnimationFrame(step)
  if (wanted != null) await open(wanted)
}

main().catch((error: unknown) => {
  text('status', `The page failed to start: ${error instanceof Error ? error.message : String(error)}`)
})
