/**
 * The Play page: a visitor picks a model and a map, gives their own API key, and watches the model play one game of the
 * study's classic game (turn mode, prompt v1.2, 0.5 s of game time an answer, 3 minutes at most), alone or as a team of
 * two. The game runs in this tab (game.ts); its log stays here until the visitor downloads it.
 *
 * Model text is untrusted: it reaches the page only through textContent (the move log is env/viewer/feed.ts).
 */
import { Feed, formatCost, moveWords } from '../../../env/viewer/feed'
import { Replay, RunLog, type RunConfig } from '../../../env/viewer/replay'
import type { BattleCityEnv } from '../../../env/src/env'
import { STAGES } from '../../../env/src/stages'
import { Board } from '../board'
import { freshEnv, resetEngineCounters } from '../engine'
import { $, el, frame, TANK_ICONS } from '../layout'
import { addRecord } from '../logfile'
import { RESULTS, scoreTexts } from '../words'
import { WebGame } from './game'
import { forgetKeys, hasKey, setKey, type ProviderId } from './keys'
import { loadPythonSide } from './load-python'
import { extraPrices, modelById, MODELS, type ModelChoice } from './models'
import { askProviders, PROVIDERS } from './providers'

/** The study's settings for every game (python/battle_city_bench/llm/sweep.py as run for the paper). */
const DECISION_TICKS = 30
const MAX_SECONDS = 180

frame('play', 'Play')

const board = new Board()
const feed = new Feed($('feed'), $('feed-chips'), (slot) => playerLabel(slot), (slot) => TANK_ICONS[slot % TANK_ICONS.length])
let speed = 1
let game: WebGame | null = null
let log: RunLog | null = null
let lines: string[] = []
let labels: string[] = []
let logName = ''
let thinkingSince = 0
let thinkingTurn = 0
let previewEnv: BattleCityEnv | null = null

function setView(view: 'setup' | 'game'): void {
  document.body.dataset.view = view
}

function text(id: string, value: string): void {
  const node = $(id)
  if (node.textContent !== value) node.textContent = value
}

function playerLabel(slot: number): string {
  return labels[slot] ?? `P${slot + 1}`
}

/** "an Anthropic", "an OpenAI", "a ..." */
function an(name: string): string {
  return `${/^[AEIOU]/.test(name) ? 'an' : 'a'} ${name}`
}

// ---------- setup ----------

function fillModels(select: HTMLSelectElement, chosen: string): void {
  const groups = new Map<ProviderId, ModelChoice[]>()
  for (const model of MODELS) groups.set(model.provider, [...(groups.get(model.provider) ?? []), model])
  select.replaceChildren(...[...groups].map(([provider, models]) => {
    const group = el('optgroup')
    group.label = `With a key from ${PROVIDERS[provider].label}`
    group.append(...models.map((m) => Object.assign(el('option', undefined, m.label), { value: m.id })))
    return group
  }))
  select.value = chosen
}

function team(): boolean {
  return document.querySelector<HTMLInputElement>('input[name="players"]:checked')?.value === 'team'
}

function chosenModels(): ModelChoice[] {
  const p1 = modelById($<HTMLSelectElement>('model-p1').value)
  return team() ? [p1, modelById($<HTMLSelectElement>('model-p2').value)] : [p1]
}

/** One key field per provider the chosen models need. Typing puts the key in memory (keys.ts); nothing else keeps it. */
function renderKeys(): void {
  const needed = [...new Set(chosenModels().map((m) => m.provider))]
  const box = $('keys')
  box.replaceChildren(...needed.map((provider) => {
    const info = PROVIDERS[provider]
    const held = `Held in this tab’s memory only; sent only to ${new URL(info.url).host}.`
    const row = el('div', 'key-row')
    const label = el('label', 'field')
    const input = el('input')
    input.type = 'password'
    input.autocomplete = 'off'
    input.spellcheck = false
    input.placeholder = hasKey(provider) ? 'A key is held in this tab (type to replace it)' : info.keyHint
    input.dataset.provider = provider
    input.setAttribute('aria-label', `${info.label} API key`)
    input.setAttribute('autocapitalize', 'off')
    input.setAttribute('data-1p-ignore', 'true')
    input.setAttribute('data-lpignore', 'true')
    input.addEventListener('input', () => {
      setKey(provider, input.value)
      status.textContent = hasKey(provider) ? held : 'No key yet.'
      checkSetup()
    })
    label.append(el('span', 'field-label', `${info.label} API key`), input)
    const status = el('span', 'key-status', hasKey(provider) ? held : 'No key yet.')
    const actions = el('span', 'key-actions')
    const forget = el('button', 'ghost', 'Forget')
    forget.type = 'button'
    forget.addEventListener('click', () => {
      forgetKeys()
      renderKeys()
      checkSetup()
    })
    const get = el('a', undefined, `Get ${an(info.label)} key`)
    get.href = info.keyPage
    get.target = '_blank'
    get.rel = 'noopener noreferrer'
    actions.append(forget, get)
    row.append(label, status, actions)
    return row
  }))
}

function fillMaps(): void {
  const select = $<HTMLSelectElement>('map')
  select.replaceChildren(...STAGES.map((_, i) => Object.assign(el('option', undefined, `Map ${i + 1}`), { value: String(i + 1) })))
  select.value = '1'
}

/** The chosen map as it starts, on the board, with its enemy list and terrain (as the launcher's preview does). */
function preview(): void {
  if (document.body.dataset.view !== 'setup') return
  const stage = $<HTMLSelectElement>('map').value
  const seed = Number($<HTMLInputElement>('seed').value) || 0
  previewEnv = freshEnv()
  const { observation } = previewEnv.reset({ stage, seed, players: team() ? ['agent', 'agent'] : ['agent'], text: false })
  board.draw(previewEnv.scene)
  const raw = STAGES[Number(stage) - 1]
  const lineup = raw.bots.map((group) => group.replace('*', ' ')).join(', ')
  const kinds: [string, string][] = [['#', 'brick'], ['@', 'steel'], ['%', 'forest'], ['~', 'water'], [':', 'ice']]
  const terrain = kinds.filter(([c]) => observation.terrain.some((row) => row.includes(c))).map(([, name]) => name)
  text('map-info', `Map ${stage}: 20 enemy tanks arrive in this order: ${lineup}. Terrain: ${terrain.join(', ')}.`)
  text('screen-label', `Preview · map ${stage}`)
}

function cap(): number {
  return Number($<HTMLInputElement>('cap').value)
}

function checkSetup(): boolean {
  const problems: string[] = []
  for (const provider of new Set(chosenModels().map((m) => m.provider))) {
    if (!hasKey(provider)) problems.push(`Give ${an(PROVIDERS[provider].label)} API key.`)
  }
  if (!(cap() > 0)) problems.push('Set a spending cap above $0.')
  const seed = Number($<HTMLInputElement>('seed').value)
  if (!Number.isInteger(seed) || seed < 0 || seed > 999) problems.push('The variation is a whole number from 0 to 999.')
  $('problems').replaceChildren(...problems.map((p) => el('p', undefined, p)))
  $<HTMLButtonElement>('play').disabled = problems.length > 0
  const models = chosenModels()
  const typical = models.reduce((sum, m) => sum + (m.studyCostPerGame ?? 0), 0)
  const who = models.length === 2 ? 'these two tanks' : models[0].label
  text('estimate',
    `In the study, a full game cost about ${formatCost(typical)} for ${who} at list prices (about 120 answers each). ` +
    `The game stops once its estimated cost reaches your cap of ${formatCost(cap() > 0 ? cap() : 0)}; the answers ` +
    'already on their way may add a little. Your provider bills you directly; the estimate is not a bill.')
  text('model-p1-note', models[0].note)
  return problems.length === 0
}

// ---------- the game ----------

/** Turns are shown at the chosen speed; a hidden tab (and "At once") plays them without waiting. */
let budget = 0
let lastFrame = performance.now()
/** Ends the current wait for a frame early: "At once" was chosen, or the tab was hidden (a hidden tab gets no frames). */
let wake: (() => void) | null = null
document.addEventListener('visibilitychange', () => {
  if (document.hidden) wake?.()
})
function nextFrame(): Promise<void> {
  if (speed === 0 || document.hidden) return Promise.resolve()
  if (budget >= 1) {
    budget -= 1
    return Promise.resolve()
  }
  return new Promise((resolve) => {
    let waiting = true
    const done = (): void => {
      if (!waiting) return
      waiting = false
      wake = null
      resolve()
    }
    wake = done
    const step = (now: number): void => {
      if (!waiting) return
      // A speed of 0 would never add a frame: stop waiting.
      if (speed === 0 || document.hidden) {
        lastFrame = now
        done()
        return
      }
      budget = Math.min(budget + ((now - lastFrame) * 60 * speed) / 1000, 4)
      lastFrame = now
      if (budget >= 1) {
        budget -= 1
        done()
      } else requestAnimationFrame(step)
    }
    requestAnimationFrame(step)
  })
}

let lastDraw = 0
function drawFrame(env: BattleCityEnv, force = false): void {
  const now = performance.now()
  if (!force && (document.hidden || now - lastDraw < 14)) return
  lastDraw = now
  board.draw(env.scene)
}

function updateScores(): void {
  const obs = game?.observation
  if (obs == null) return
  const scores = scoreTexts(obs, MAX_SECONDS)
  text('score-p1', scores.players[0])
  text('score-p1-name', `P1 · ${playerLabel(0)}`)
  $('score-p2-card').hidden = obs.players.length < 2
  if (obs.players.length === 2) {
    text('score-p2', scores.players[1])
    text('score-p2-name', `P2 · ${playerLabel(1)}`)
  }
  text('score-enemies', scores.enemies)
  text('score-time', scores.time)
}

function spentText(): string {
  let total = 0
  let unknown = false
  for (const turn of log?.turns ?? []) {
    for (const cost of [turn.cost_usd, turn.p2?.cost_usd]) {
      if (cost === null) unknown = true
      if (typeof cost === 'number') total += cost
    }
  }
  return `${formatCost(total)}${unknown ? ' + unknown' : ''}`
}

function stamp(date: Date): string {
  return date.toISOString().replace(/[-:]/g, '').replace(/\.\d+Z$/, 'Z')
}

async function play(): Promise<void> {
  if (!checkSetup() || game != null) return
  const models = chosenModels()
  const stage = $<HTMLSelectElement>('map').value
  const seed = Number($<HTMLInputElement>('seed').value)
  // The key is in memory now (keys.ts); take it out of the page's fields too.
  for (const input of document.querySelectorAll<HTMLInputElement>('#keys input')) input.value = ''
  labels = models.map((m) => m.label)
  setView('game')
  previewEnv = null
  log = new RunLog('')
  lines = []
  feed.reset(null)
  $('result').hidden = true
  $('stop').hidden = false
  $<HTMLButtonElement>('stop').disabled = false
  text('stop', 'Stop game')
  text('mode-chip', 'LIVE')
  $('mode-chip').className = 'chip-mode live'
  text('sync', '')
  text('screen-label', '')
  text('run-title', `${models.length === 2 ? `${labels[0]} and ${labels[1]} as a team` : labels[0]} · map ${stage} · variation ${seed} · turn-based, 0.5 s a turn`)
  text('status', 'Loading Python and the study’s code (about 12 MB, 6 MB compressed; once per visit)…')
  logName = `${stamp(new Date())}_${models.map((m) => `${m.spec.provider}-${m.spec.model}`).join('_and_').replace(/[^\w.-]/g, '_')}_turn_stage${stage}_seed${seed}.jsonl`
  let py
  try {
    py = await loadPythonSide()
  } catch (error) {
    finish(`Python could not load: ${error instanceof Error ? error.message : String(error)}`)
    return
  }
  const setup = {
    stage, seed, decision_ticks: DECISION_TICKS, max_seconds: MAX_SECONDS, max_cost_usd: cap(), log_prompts: true,
    players: models.map((m) => m.spec), prices: extraPrices(models),
    config: { played_on: 'website', served_by: models.map((m) => m.provider) }, // which provider answered each player
  }
  const pyGame = py.newGame(JSON.stringify(setup))
  const ticker = setInterval(() => {
    if (thinkingTurn > 0) {
      const who = labels.length === 2 ? 'Both models are' : `${labels[0]} is`
      text('status', `Turn ${thinkingTurn}: ${who} thinking… ${((performance.now() - thinkingSince) / 1000).toFixed(0)} s`)
    }
  }, 250)
  game = new WebGame(pyGame, askProviders(models.map((m) => m.provider)), {
    onLine: (line) => {
      lines.push(line)
      const record = JSON.parse(line)
      addRecord(log!, record)
      if (record.type === 'config') feed.reset(record as RunConfig)
    },
    onAsk: (turn) => {
      thinkingTurn = turn
      thinkingSince = performance.now()
      updateScores()
    },
    onTurn: (done) => {
      thinkingTurn = 0
      feed.sync(log!, log!.turns.length)
      const latest = log!.turns.at(-1)
      if (latest != null) {
        const order = (d: { move: string | null; fire: boolean | null; cells?: number | null; then_face?: string | null }) => {
          const { arrow, words } = moveWords(d.move, d.cells, d.then_face)
          return `${arrow} ${words}${d.fire ? ' + fire' : ''}`
        }
        text('screen-label', [`P1: ${order(latest.decision)}`, ...(latest.p2 != null ? [`P2: ${order(latest.p2.decision)}`] : [])].join('   '))
      }
      text('score-spend', spentText())
      updateScores()
      if (!done.done) text('status', `Turn ${done.turn} played`)
    },
    onFrame: (env) => drawFrame(env),
    nextFrame,
  })
  lastFrame = performance.now()
  try {
    await game.play()
  } catch (error) {
    finish(`The page failed: ${error instanceof Error ? error.message : String(error)}`)
    return
  } finally {
    clearInterval(ticker)
    pyGame.destroy?.()
  }
  drawFrame(game.env, true)
  updateScores()
  finish(null)
}

/** After the game: the result, the download, and a check that the log replays to the same game. */
function finish(failure: string | null): void {
  thinkingTurn = 0
  $('stop').hidden = true
  text('mode-chip', 'FINISHED')
  $('mode-chip').className = 'chip-mode'
  const summary = log?.summary
  const [title, detail] = failure != null ? ['The game could not run', failure]
    : RESULTS[summary?.result ?? ''] ?? [summary?.result ?? 'Ended', '']
  text('status', failure != null ? 'Stopped' : `Finished: ${title.toLowerCase()}`)
  text('result-title', title)
  const score = summary != null ? ` Score: ${summary.score} points${log?.config?.p2 != null ? ' for P1' : ''}.` : ''
  text('result-detail', `${detail}${score} Spent (estimate): ${spentText()}.`)
  const apiError = summary?.api_error ?? null
  $('result-error').hidden = apiError == null
  if (apiError != null) text('result-error', apiError)
  $<HTMLButtonElement>('download').disabled = lines.length === 0
  $('result').hidden = false
  game = null
  if (log?.config != null && log.summary != null && log.turns.length > 0) verify(log)
}

/** Replay the log from the start through a fresh engine and compare every turn's checkpoint, as the Watch page does. */
function verify(played: RunLog): void {
  resetEngineCounters()
  const replay = new Replay(played, played.config!)
  while (replay.tick()) {
    // run every frame of every turn
  }
  text('sync', replay.mismatch != null
    ? `The log does not replay the same game: ${replay.mismatch}`
    : `✓ Replaying the log from the start gives the same game (checked ${replay.next} turns).`)
  $('sync').className = replay.mismatch != null ? 'bad' : 'good'
}

function download(): void {
  const blob = new Blob([lines.join('\n') + '\n'], { type: 'application/x-ndjson' })
  const url = URL.createObjectURL(blob)
  const link = el('a')
  link.href = url
  link.download = logName
  document.body.append(link)
  link.click()
  link.remove()
  setTimeout(() => URL.revokeObjectURL(url), 10_000)
}

function newGame(): void {
  setView('setup')
  renderKeys()
  checkSetup()
  preview()
}

// ---------- wiring ----------

async function main(): Promise<void> {
  await board.mount($('game'))
  fillModels($<HTMLSelectElement>('model-p1'), 'claude-haiku-5-5')
  fillModels($<HTMLSelectElement>('model-p2'), 'claude-haiku-5-5')
  fillMaps()
  for (const radio of document.querySelectorAll<HTMLInputElement>('input[name="players"]')) {
    radio.addEventListener('change', () => {
      $('model-p2-field').hidden = !team()
      $('team-note').hidden = !team()
      renderKeys()
      checkSetup()
      preview()
    })
  }
  for (const id of ['model-p1', 'model-p2']) $(id).addEventListener('change', () => {
    renderKeys()
    checkSetup()
  })
  $('map').addEventListener('change', preview)
  $('seed').addEventListener('change', () => {
    checkSetup()
    preview()
  })
  $('cap').addEventListener('input', () => checkSetup())
  $('play').addEventListener('click', () => void play())
  $('stop').addEventListener('click', () => {
    game?.stop()
    $<HTMLButtonElement>('stop').disabled = true
    text('stop', 'Stopping…')
  })
  $('download').addEventListener('click', download)
  $('new-game').addEventListener('click', newGame)
  for (const button of document.querySelectorAll<HTMLButtonElement>('[data-speed]')) {
    button.addEventListener('click', () => {
      speed = Number(button.dataset.speed)
      if (speed === 0) wake?.()
      for (const b of document.querySelectorAll<HTMLButtonElement>('[data-speed]')) b.setAttribute('aria-pressed', String(b === button))
    })
    button.setAttribute('aria-pressed', String(Number(button.dataset.speed) === speed))
  }
  window.addEventListener('beforeunload', (event) => {
    if (game != null) event.preventDefault() // a game is running: leaving stops it
  })
  renderKeys()
  checkSetup()
  preview()
}

main().catch((error: unknown) => {
  text('status', `The page failed to start: ${error instanceof Error ? error.message : String(error)}`)
  setView('game')
})
