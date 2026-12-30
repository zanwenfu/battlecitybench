/**
 * The "New game" panel: four plain steps (map, players, time, limits) and a Play button. It keeps
 * the settings (remembered in this browser), shows whether each model's key is in place, estimates
 * the cost, and explains in one sentence what pressing Play will do.
 */
import { STAGES } from '../src/stages'
import { formatCost } from './feed'
import {
  checkSettings,
  DEFAULT_MODEL,
  DEFAULT_SETTINGS,
  EFFORTS,
  keyNames,
  modelPlayers,
  setupProblems,
  type CatalogModel,
  type Effort,
  type GameSettings,
  type ModelChoice,
  type SetupInfo,
} from './settings'

const STORAGE_KEY = 'battle-city-bench.settings.v1'
const TURN_LENGTHS = [6, 12, 24, 30]
const SPEEDS = [0.25, 0.5, 1]
const GAME_COUNTS = [1, 3, 5]
/**
 * Tokens per answer, for the estimate: the turn text, the cached rules, and the output by effort.
 * Measured on the first real games (2026-10-31, medium effort, Haiku / Sonnet / Opus 5.5): about
 * 1,000-1,300 new and 2,900 cached input tokens, and 50-350 output tokens, thinking included.
 * Haiku games with a longer prompt (2026-10-31) measured 1,170-1,430 new and 3,530-3,770 cached
 * tokens for 8,800-9,600 characters of rules. The rules are now 10,500-11,600 characters, so the
 * cached number is scaled by length until real games remeasure it. The other efforts aren't
 * measured yet, so their ranges are wider guesses.
 */
const INPUT_TOKENS = 1500
const CACHED_TOKENS = 4400
const OUTPUT_TOKENS: Record<Effort, [number, number]> = {
  low: [30, 300],
  medium: [50, 600],
  high: [150, 2000],
  xhigh: [400, 5000],
  max: [1000, 12_000],
}
/** Shown until the setup check reports the full model menu. */
const FALLBACK_MODELS: CatalogModel[] = [
  { provider: 'anthropic', model: 'claude-haiku-5-5', label: 'Claude Haiku 5.5', note: 'Cheapest and fastest', price: null },
]

export interface SetupDeps {
  stageThumb(index: number): string
  tankIcon(slot: number): string
  onChange(settings: GameSettings): void
  onPlay(settings: GameSettings): void
  /** Ask the server again which keys are in place (and about these extra key variables). */
  onRecheck(extraKeys: string[]): void
}

function load(): GameSettings {
  try {
    const saved = JSON.parse(localStorage.getItem(STORAGE_KEY) ?? 'null')
    if (saved != null) return checkSettings({ ...DEFAULT_SETTINGS, ...saved })
  } catch {
    // Missing, unreadable or from an older version: start from the defaults.
  }
  return structuredClone(DEFAULT_SETTINGS)
}

function plural(n: number, word: string): string {
  return `${n} ${word}${n === 1 ? '' : 's'}`
}

function seconds(ticks: number): string {
  return `${Math.round((ticks / 60) * 100) / 100} s`
}

function playerCard(slot: 0 | 1): string {
  const control =
    slot === 0
      ? '<span class="pill">AI model</span>'
      : `<div class="segmented" role="radiogroup" aria-label="Who controls player 2">
           <label><input type="radio" name="p2" value="none"><span>No one</span></label>
           <label><input type="radio" name="p2" value="autopilot"><span>Built-in AI</span></label>
           <label><input type="radio" name="p2" value="model"><span>AI model</span></label>
         </div>`
  return `
  <div class="player-card p${slot + 1}" data-slot="${slot}">
    <div class="player-head">
      <img class="tank-icon big" data-icon alt="">
      <div class="player-name"><h3>Player ${slot + 1}</h3><span>${slot === 0 ? 'yellow tank' : 'green tank'}</span></div>
      ${control}
    </div>
    ${slot === 1 ? '<p class="hint p2-note" data-p2-note></p>' : ''}
    <div class="model-fields" data-model-fields>
      <label class="field"><span class="field-label">Model</span><select data-f="kind"></select></label>
      <p class="hint" data-price></p>
      <div class="sub-fields" data-openai>
        <label class="field" data-compatible-only><span class="field-label">Server address</span>
          <input data-f="baseUrl" type="url" placeholder="http://localhost:11434/v1" spellcheck="false"></label>
        <label class="field"><span class="field-label">Model id</span>
          <input data-f="model" type="text" placeholder="the model's name on that service" spellcheck="false"></label>
        <label class="field"><span class="field-label">Key variable in .env</span>
          <input data-f="keyEnv" type="text" placeholder="empty if the server needs no key" spellcheck="false"></label>
        <label class="field"><span class="field-label">Answer format</span>
          <select data-f="jsonMode">
            <option value="schema">Strict: the server enforces it</option>
            <option value="object">Any JSON object</option>
            <option value="none">Free text: we find the JSON in it</option>
          </select></label>
      </div>
      <div class="sub-fields" data-claude>
        <div class="field"><span class="field-label">Thinking effort</span>
          <div class="segmented small" role="radiogroup" aria-label="Thinking effort">
            ${EFFORTS.map((e) => `<label><input type="radio" name="effort-${slot}" value="${e}" data-f="effort"><span>${e}</span></label>`).join('')}
          </div>
          <span class="hint">How hard it thinks before each move: higher is smarter, but slower and pricier.</span>
        </div>
        <label class="check"><input type="checkbox" data-f="reasoning">
          <span>Show its reasoning in the move log <em>(same price)</em></span></label>
      </div>
      <div class="key-status" data-key></div>
    </div>
  </div>`
}

const TEMPLATE = `
<form class="setup" novalidate>
  <div class="setup-intro">
    <h2>New game</h2>
    <p>Set it up in four steps, then press <strong>Play</strong>. The AI drives its tank on its own.</p>
  </div>

  <section class="step">
    <header><span class="step-no">1</span><h3>Pick a map</h3></header>
    <div class="stage-grid" role="radiogroup" aria-label="Stage" data-stages></div>
    <p class="stage-info" data-stage-info></p>
    <p class="hint">Enemy types: <b>basic</b> slow · <b>fast</b> quick · <b>power</b> fast bullets · <b>armor</b> takes 4 hits.</p>
    <div class="field inline-field">
      <span class="field-label">Variation</span>
      <input id="seed" type="number" min="0" step="1" inputmode="numeric">
      <button type="button" class="ghost" id="seed-dice">Shuffle</button>
      <span class="hint">Same map, different enemy moves and power-up drops.</span>
    </div>
  </section>

  <section class="step">
    <header><span class="step-no">2</span><h3>Who plays</h3></header>
    ${playerCard(0)}
    ${playerCard(1)}
  </section>

  <section class="step">
    <header><span class="step-no">3</span><h3>How time works</h3></header>
    <div class="choice-cards" role="radiogroup" aria-label="Mode">
      <label class="choice"><input type="radio" name="mode" value="turn">
        <strong>Turn-based</strong>
        <span>The game freezes while the AI thinks, then plays its move for a moment. Tests decisions, not speed.</span></label>
      <label class="choice"><input type="radio" name="mode" value="realtime">
        <strong>Real time</strong>
        <span>The game never waits. While the AI thinks, its tank keeps doing its last move. Slow thinking costs it.</span></label>
    </div>
    <div class="field" data-turn-only><span class="field-label">Each turn plays</span>
      <div class="segmented" role="radiogroup" aria-label="Turn length">
        ${TURN_LENGTHS.map((t) => `<label><input type="radio" name="ticks" value="${t}"><span>${seconds(t)}</span></label>`).join('')}
      </div>
      <span class="hint">of game time. Shorter turns mean finer control but more answers (and cost) per stage.</span></div>
    <div class="field" data-realtime-only><span class="field-label">Game speed</span>
      <div class="segmented" role="radiogroup" aria-label="Game speed">
        ${SPEEDS.map((v) => `<label><input type="radio" name="speed" value="${v}"><span>${v === 1 ? 'Normal' : v === 0.5 ? 'Half' : 'Quarter'}</span></label>`).join('')}
      </div>
      <span class="hint">A slower game gives a slow model more time per move.</span></div>
    <div class="field" data-realtime-only><span class="field-label">While the AI thinks, its tank</span>
      <div class="segmented" role="radiogroup" aria-label="While thinking">
        <label><input type="radio" name="hold" value="hold"><span>keeps its last order</span></label>
        <label><input type="radio" name="hold" value="stop"><span data-stop-label>stops after 0.2 s</span></label>
      </div></div>
  </section>

  <section class="step">
    <header><span class="step-no">4</span><h3>Limits</h3></header>
    <div class="field"><span class="field-label">Games in a row</span>
      <div class="segmented" role="radiogroup" aria-label="Games in a row">
        ${GAME_COUNTS.map((n) => `<label><input type="radio" name="games" value="${n}"><span>${n}</span></label>`).join('')}
      </div>
      <span class="hint">A series: each game uses the next variation (from the one chosen in step 1), so two series with the same map and variation face the same games and their results can be compared. One game alone can be luck. The limits below apply to each game, except the spending cap, which covers the whole series.</span></div>
    <div class="limit-row">
      <label class="field"><span class="field-label">Stop after each AI answers</span>
        <span class="with-unit"><input id="max-turns" type="number" min="1" step="1" inputmode="numeric"><span>times</span></span></label>
      <label class="check"><input type="checkbox" id="no-turn-limit"><span>No limit: play the whole stage</span></label>
    </div>
    <div class="limit-row">
      <label class="field"><span class="field-label" data-cap-label>Stop when estimated spend reaches</span>
        <span class="with-unit"><span>$</span><input id="max-cost" type="number" min="0.01" step="0.05" inputmode="decimal"></span></label>
      <label class="check"><input type="checkbox" id="no-cost-cap"><span>No spending cap</span></label>
    </div>
    <div class="limit-row">
      <label class="field"><span class="field-label">Game time limit</span>
        <span class="with-unit"><input id="max-seconds" type="number" min="10" max="600" step="10" inputmode="numeric"><span>seconds</span></span></label>
    </div>
    <div class="estimate" data-estimate aria-live="polite"></div>
  </section>

  <details class="advanced">
    <summary>Advanced</summary>
    <label class="check"><input type="checkbox" id="assist"><span><b>Engine hints.</b> Tell the AI what its gun would hit in each direction and which bullets are coming at it, computed by the game engine. Turn off to test its raw map reading.</span></label>
    <label class="check"><input type="checkbox" id="practice"><span><b>Free practice.</b> A stand-in player that stands still instead of an AI: no key needed, nothing spent. Use it to try the launcher.</span></label>
  </details>

  <div class="play-bar">
    <p class="play-summary" data-summary></p>
    <div class="problems" data-problems role="alert"></div>
    <button type="submit" class="play-button" data-play><span>Play</span></button>
  </div>
</form>`

export class SetupPanel {
  settings: GameSettings = load()
  private info: SetupInfo | null = null
  private infoError: string | null = null
  private serverError: string | null = null
  private busy = false
  private gameRunning = false
  private readonly form: HTMLFormElement

  constructor(
    private readonly root: HTMLElement,
    private readonly deps: SetupDeps,
  ) {
    root.innerHTML = TEMPLATE
    this.form = root.querySelector('form')!
    this.buildStages()
    for (const card of this.cards()) card.querySelector<HTMLImageElement>('[data-icon]')!.src = deps.tankIcon(Number(card.dataset.slot))
    this.form.addEventListener('input', (event) => this.onInput(event.target as HTMLElement, false))
    this.form.addEventListener('change', (event) => this.onInput(event.target as HTMLElement, true))
    this.form.addEventListener('submit', (event) => {
      event.preventDefault()
      this.play()
    })
    this.form.addEventListener('click', (event) => {
      const target = event.target as HTMLElement
      if (target.closest('[data-recheck]') != null) this.deps.onRecheck(this.extraKeys())
      const stage = target.closest<HTMLButtonElement>('[data-stage]')
      if (stage != null) this.update({ stage: stage.dataset.stage! })
    })
    this.form.querySelector('#seed-dice')!.addEventListener('click', () => this.update({ seed: Math.floor(Math.random() * 10_000) }))
    this.writeInputs()
    this.refresh()
  }

  /** The key variables beyond the standard ones that the chosen models use. */
  extraKeys(): string[] {
    return modelPlayers(this.settings).flatMap(keyNames)
  }

  setInfo(info: SetupInfo | null, error: string | null = null): void {
    this.info = info
    this.infoError = error
    this.fillModelMenus()
    this.refresh()
  }

  setStageInfo(text: string): void {
    this.root.querySelector('[data-stage-info]')!.textContent = text
  }

  /** A message from the server after pressing Play (cleared by the next change). */
  showError(message: string | null): void {
    this.serverError = message
    this.busy = false
    this.refresh()
  }

  setBusy(busy: boolean): void {
    this.busy = busy
    this.refresh()
  }

  setGameRunning(running: boolean): void {
    if (running === this.gameRunning) return
    this.gameRunning = running
    this.refresh()
  }

  private cards(): HTMLElement[] {
    return [...this.root.querySelectorAll<HTMLElement>('.player-card')]
  }

  private choice(slot: number): ModelChoice {
    return slot === 0 ? this.settings.p1 : this.settings.p2Model
  }

  private update(patch: Partial<GameSettings>, rewrite = true): void {
    this.settings = { ...this.settings, ...patch }
    this.serverError = null
    try {
      localStorage.setItem(STORAGE_KEY, JSON.stringify(this.settings))
    } catch {
      // Private window or blocked storage: settings just aren't remembered.
    }
    if (rewrite) this.writeInputs()
    this.refresh()
    this.deps.onChange(this.settings)
  }

  private updateModel(slot: number, patch: Partial<ModelChoice>): void {
    const next = { ...this.choice(slot), ...patch }
    this.update(slot === 0 ? { p1: next } : { p2Model: next }, false)
  }

  private buildStages(): void {
    const grid = this.root.querySelector('[data-stages]')!
    grid.replaceChildren(
      ...STAGES.map((stage, i) => {
        const button = document.createElement('button')
        button.type = 'button'
        button.className = 'stage'
        button.dataset.stage = String(stage.name)
        button.setAttribute('role', 'radio')
        button.setAttribute('aria-label', `Stage ${stage.name}`)
        const img = document.createElement('img')
        img.src = this.deps.stageThumb(i)
        img.alt = ''
        const label = document.createElement('span')
        label.textContent = String(stage.name)
        button.append(img, label)
        return button
      }),
    )
  }

  private fillModelMenus(): void {
    const models = this.info?.models ?? FALLBACK_MODELS
    for (const card of this.cards()) {
      const slot = Number(card.dataset.slot)
      const select = card.querySelector<HTMLSelectElement>('[data-f="kind"]')!
      const current = this.choice(slot)
      const claude = models.filter((m) => m.provider === 'anthropic')
      const extra = current.provider === 'anthropic' && !claude.some((m) => m.model === current.model)
        ? `<option value="anthropic:${current.model}">${current.model}</option>`
        : ''
      select.innerHTML = `
        <optgroup label="Claude (needs an Anthropic key)">
          ${claude.map((m) => `<option value="anthropic:${m.model}">${m.label} · ${m.note}</option>`).join('')}${extra}
        </optgroup>
        <optgroup label="Other providers">
          <option value="openai">OpenAI model…</option>
          <option value="compatible">Other server (OpenAI-compatible)…</option>
        </optgroup>`
      select.value = this.kindOf(current)
    }
  }

  private kindOf(m: ModelChoice): string {
    if (m.provider === 'anthropic') return `anthropic:${m.model}`
    return m.baseUrl === '' ? 'openai' : 'compatible'
  }

  /** Put the settings into the form controls (after load or a change made in code). */
  private writeInputs(): void {
    const s = this.settings
    const f = this.form
    const check = (name: string, value: string) => {
      for (const input of f.querySelectorAll<HTMLInputElement>(`input[name="${name}"]`)) input.checked = input.value === value
    }
    for (const button of f.querySelectorAll<HTMLButtonElement>('[data-stage]')) {
      button.setAttribute('aria-checked', String(button.dataset.stage === s.stage))
    }
    ;(f.querySelector('#seed') as HTMLInputElement).value = String(s.seed)
    check('p2', s.p2)
    check('mode', s.mode)
    check('ticks', String(s.decisionTicks))
    check('speed', String(s.speed))
    check('hold', s.whileThinking)
    check('games', String(s.games))
    ;(f.querySelector('#max-turns') as HTMLInputElement).value = String(s.maxTurns ?? DEFAULT_SETTINGS.maxTurns)
    ;(f.querySelector('#no-turn-limit') as HTMLInputElement).checked = s.maxTurns == null
    ;(f.querySelector('#max-cost') as HTMLInputElement).value = (s.maxCostUsd ?? DEFAULT_SETTINGS.maxCostUsd!).toFixed(2)
    ;(f.querySelector('#no-cost-cap') as HTMLInputElement).checked = s.maxCostUsd == null
    ;(f.querySelector('#max-seconds') as HTMLInputElement).value = String(s.maxSeconds)
    ;(f.querySelector('#assist') as HTMLInputElement).checked = s.assist
    ;(f.querySelector('#practice') as HTMLInputElement).checked = s.practice
    for (const card of this.cards()) {
      const slot = Number(card.dataset.slot)
      const m = this.choice(slot)
      const field = (name: string) => card.querySelector<HTMLInputElement | HTMLSelectElement>(`[data-f="${name}"]`)!
      field('kind').value = this.kindOf(m)
      field('model').value = m.model
      field('baseUrl').value = m.baseUrl
      field('keyEnv').value = m.keyEnv
      field('jsonMode').value = m.jsonMode
      ;(field('reasoning') as HTMLInputElement).checked = m.reasoning
      for (const input of card.querySelectorAll<HTMLInputElement>('input[data-f="effort"]')) input.checked = input.value === m.effort
    }
  }

  /**
   * Text and number fields update as you type, and re-check keys once committed (`committed`, the
   * change event). Radios, checkboxes and menus update on change only, so nothing happens twice.
   */
  private onInput(target: HTMLElement, committed: boolean): void {
    const input = target as HTMLInputElement
    const typed = input instanceof HTMLInputElement && ['text', 'number', 'url'].includes(input.type)
    if (typed && committed) {
      if (input.dataset.f === 'keyEnv') this.deps.onRecheck(this.extraKeys())
      return
    }
    if (!typed && !committed) return
    const card = target.closest<HTMLElement>('.player-card')
    const name = input.name
    if (card != null && input.dataset.f != null) {
      const slot = Number(card.dataset.slot)
      const key = input.dataset.f
      if (key === 'kind') {
        const kind = input.value
        if (kind.startsWith('anthropic:')) {
          this.updateModel(slot, { ...DEFAULT_MODEL, effort: this.choice(slot).effort, reasoning: this.choice(slot).reasoning, model: kind.slice('anthropic:'.length) })
        } else if (kind === 'openai') {
          this.updateModel(slot, { provider: 'openai', model: '', baseUrl: '', keyEnv: 'OPENAI_API_KEY', jsonMode: 'schema' })
        } else {
          this.updateModel(slot, { provider: 'openai', model: '', baseUrl: 'http://localhost:11434/v1', keyEnv: '', jsonMode: 'object' })
        }
        this.writeInputs()
        this.deps.onRecheck(this.extraKeys())
      } else if (key === 'effort') {
        this.updateModel(slot, { effort: input.value as Effort })
      } else if (key === 'reasoning') {
        this.updateModel(slot, { reasoning: input.checked })
      } else if (key === 'jsonMode') {
        this.updateModel(slot, { jsonMode: input.value as ModelChoice['jsonMode'] })
      } else if (key === 'model' || key === 'baseUrl' || key === 'keyEnv') {
        this.updateModel(slot, { [key]: input.value.trim() })
      }
      return
    }
    const number = (id: string) => Number((this.form.querySelector(`#${id}`) as HTMLInputElement).value)
    switch (name || input.id) {
      case 'p2':
        this.update({ p2: input.value as GameSettings['p2'] }, false)
        this.deps.onRecheck(this.extraKeys())
        return
      case 'mode':
        return this.update({ mode: input.value as GameSettings['mode'] }, false)
      case 'ticks':
        return this.update({ decisionTicks: Number(input.value) }, false)
      case 'speed':
        return this.update({ speed: Number(input.value) }, false)
      case 'hold':
        return this.update({ whileThinking: input.value as GameSettings['whileThinking'] }, false)
      case 'games':
        return this.update({ games: Number(input.value) }, false)
      case 'seed':
        return this.update({ seed: Math.max(0, Math.trunc(number('seed')) || 0) }, false)
      case 'max-turns':
      case 'no-turn-limit': {
        const none = (this.form.querySelector('#no-turn-limit') as HTMLInputElement).checked
        return this.update({ maxTurns: none ? null : Math.trunc(number('max-turns')) }, false)
      }
      case 'max-cost':
      case 'no-cost-cap': {
        const none = (this.form.querySelector('#no-cost-cap') as HTMLInputElement).checked
        return this.update({ maxCostUsd: none ? null : number('max-cost') }, false)
      }
      case 'max-seconds':
        return this.update({ maxSeconds: Math.trunc(number('max-seconds')) }, false)
      case 'assist':
        return this.update({ assist: input.checked }, false)
      case 'practice':
        return this.update({ practice: input.checked }, false)
    }
  }

  private modelLabel(m: ModelChoice): string {
    if (m.provider === 'anthropic') return (this.info?.models ?? FALLBACK_MODELS).find((c) => c.model === m.model)?.label ?? m.model
    return m.model === '' ? 'an unnamed model' : m.model
  }

  private keyStatus(m: ModelChoice): { ok: boolean; html: string } {
    const recheck = '<button type="button" class="link" data-recheck>Re-check</button>'
    if (this.info == null) {
      return { ok: false, html: this.infoError ? `<span class="bad">✕ ${escape(this.infoError)}</span>` : '<span class="muted">Checking for keys…</span>' }
    }
    const names = keyNames(m)
    if (names.length === 0) return { ok: true, html: '<span class="good">✓ No key needed for this server.</span>' }
    const found = names.find((n) => this.info!.keys[n] != null)
    if (found != null) {
      const where = (name: string) => (this.info!.keys[name] === '.env' ? 'the .env file' : 'your terminal (it overrides .env)')
      const who = m.provider === 'anthropic' ? 'Your Anthropic account for that key pays.' : 'The account for that key pays.'
      const workspace = m.provider === 'anthropic' && this.info.keys.ANTHROPIC_WORKSPACE_ID != null
        ? ` Workspace: <code>ANTHROPIC_WORKSPACE_ID</code> from ${where('ANTHROPIC_WORKSPACE_ID')}.`
        : ''
      return { ok: true, html: `<span class="good">✓ Uses <code>${found}</code> from ${where(found)}.${workspace}</span> <span class="muted">${who}</span>` }
    }
    const saved = m.provider === 'anthropic' && this.info.anthropicSavedLogin
      ? '<br><span class="muted">A saved Anthropic login exists on this computer, but the launcher only uses a key you put in .env, so you always know which account pays.</span>'
      : ''
    const name = escape(names[0])
    return {
      ok: false,
      html: `<span class="bad">✕ No <code>${name}</code> yet.</span> Add a line <code>${name}=your-key</code> to the <code>.env</code> file in the project folder, then ${recheck}.${saved}`,
    }
  }

  private estimate(s: GameSettings): string {
    if (s.practice) return '<strong>Free.</strong> No AI is called and nothing is spent.'
    const answers = s.maxTurns ?? (s.mode === 'turn' ? Math.ceil((s.maxSeconds * 60) / s.decisionTicks) : Math.ceil(s.maxSeconds / s.speed))
    const models = modelPlayers(s)
    let low = 0
    let high = 0
    const unknown: string[] = []
    for (const m of models) {
      const price = m.provider === 'anthropic' ? (this.info?.models ?? []).find((c) => c.model === m.model)?.price : null
      if (price == null) {
        unknown.push(this.modelLabel(m))
        continue
      }
      const [outLow, outHigh] = OUTPUT_TOKENS[m.effort]
      const base = INPUT_TOKENS * price.input + CACHED_TOKENS * price.cache_read
      low += (s.games * answers * (base + outLow * price.output)) / 1e6
      high += (s.games * answers * (base + outHigh * price.output)) / 1e6
    }
    const per = models.length === 2 ? ' per AI' : ''
    const each = s.games > 1 ? ` in each of ${s.games} games` : ''
    const scope = s.maxTurns != null ? `up to ${plural(answers, 'answer')}${per}${each}` : `${s.games > 1 ? `${s.games} whole games` : 'a whole stage'}: up to about ${answers} answers${per}${s.games > 1 ? ' each' : ''}`
    const parts: string[] = []
    if (unknown.length < models.length) {
      parts.push(`<strong>Estimated cost: about ${formatCost(low)} – ${formatCost(high)}</strong> for ${scope}. A rough guess: it depends on how long the AI thinks.`)
    }
    if (unknown.length > 0) parts.push(`No price on file for ${unknown.join(' and ')}, so its cost can't be shown or capped; keep an answer limit.`)
    const what = s.games > 1 ? 'The series' : 'The game'
    parts.push(s.maxCostUsd != null ? `${what} stops at <strong>${formatCost(s.maxCostUsd)}</strong> at the latest${s.games > 1 ? ', all games together' : ''}.` : '<span class="bad">No spending cap:</span> only the answer and time limits stop it.')
    return parts.join(' ')
  }

  private summary(s: GameSettings): string {
    const p1 = s.practice ? 'A stand-in player (practice)' : this.modelLabel(s.p1)
    const mate =
      s.p2 === 'none' ? 'alone' : s.p2 === 'autopilot' ? 'with the built-in AI as teammate' : `with ${s.practice ? 'another stand-in' : this.modelLabel(s.p2Model)} as teammate`
    const time = s.mode === 'turn' ? `turn-based (${seconds(s.decisionTicks)} per turn)` : `in real time${s.speed !== 1 ? ` at ${s.speed}× speed` : ''}`
    const stops = [
      s.maxTurns != null ? `after ${plural(s.maxTurns, 'answer')}${modelPlayers(s).length === 2 ? ' per AI' : ''}` : null,
      s.maxCostUsd != null && !s.practice ? `at ${formatCost(s.maxCostUsd)}` : null,
      `after ${s.maxSeconds} s of game time`,
    ].filter(Boolean)
    const series = s.games > 1 ? ` ${s.games} games in a row, on variations ${s.seed} to ${s.seed + s.games - 1}.` : ''
    const cap = s.games > 1 && s.maxCostUsd != null && !s.practice ? ` The whole series stops at ${formatCost(s.maxCostUsd)}.` : ''
    const perGame = stops.filter((stop) => !(s.games > 1 && stop?.startsWith('at $')))
    return `${p1} plays stage ${s.stage} ${mate}, ${time}.${series} Each game stops when the stage is won or lost, or ${perGame.join(', or ')}.${cap}`
  }

  private problems(): string[] {
    const s = this.settings
    const problems: string[] = []
    try {
      checkSettings(s)
    } catch (error) {
      problems.push(`Check the settings: ${(error as Error).message}.`)
    }
    if (!s.practice) {
      if (this.info == null) problems.push(this.infoError ?? 'Checking your setup…')
      else problems.push(...setupProblems(this.info, s).filter((p) => !p.startsWith('No ')))
      for (const m of modelPlayers(s)) {
        if (this.info != null && !this.keyStatus(m).ok) problems.push(`Add the key for ${this.modelLabel(m)} first (see step 2).`)
      }
    }
    if (this.gameRunning) problems.push('A game is already running. Stop it first.')
    if (this.serverError) problems.push(this.serverError)
    return [...new Set(problems)]
  }

  private play(): void {
    if (this.busy || this.problems().length > 0) return
    this.busy = true
    this.refresh()
    this.deps.onPlay(this.settings)
  }

  /** Update everything that depends on the settings: visibility, key status, estimate, summary, Play. */
  private refresh(): void {
    const s = this.settings
    const f = this.form
    f.dataset.mode = s.mode
    f.dataset.p2 = s.p2
    f.classList.toggle('practice', s.practice)
    for (const el of f.querySelectorAll<HTMLElement>('[data-turn-only]')) el.hidden = s.mode !== 'turn'
    for (const el of f.querySelectorAll<HTMLElement>('[data-realtime-only]')) el.hidden = s.mode !== 'realtime'
    f.querySelector('[data-stop-label]')!.textContent = `stops after ${seconds(s.decisionTicks)}`
    ;(f.querySelector('#max-turns') as HTMLInputElement).disabled = s.maxTurns == null
    ;(f.querySelector('#max-cost') as HTMLInputElement).disabled = s.maxCostUsd == null
    for (const card of this.cards()) {
      const slot = Number(card.dataset.slot)
      const m = this.choice(slot)
      const isModel = slot === 0 || s.p2 === 'model'
      card.querySelector<HTMLElement>('[data-model-fields]')!.hidden = !isModel
      card.classList.toggle('inactive', !isModel)
      card.querySelector<HTMLElement>('[data-openai]')!.hidden = m.provider !== 'openai'
      card.querySelector<HTMLElement>('[data-compatible-only]')!.hidden = m.baseUrl === ''
      card.querySelector<HTMLElement>('[data-claude]')!.hidden = m.provider !== 'anthropic'
      const price = m.provider === 'anthropic' ? this.info?.models.find((c) => c.model === m.model)?.price : null
      card.querySelector('[data-price]')!.textContent = price != null
        ? `Price: $${price.input.toFixed(2)} per million tokens in, $${price.output.toFixed(2)} out. Thinking counts as output.`
        : m.provider === 'openai' ? 'Its price isn\'t on file, so the cost can\'t be estimated or capped.' : ''
      card.querySelector('[data-key]')!.innerHTML = s.practice ? '<span class="muted">Free practice: no key needed.</span>' : this.keyStatus(m).html
      if (slot === 1) {
        card.querySelector('[data-p2-note]')!.textContent =
          s.p2 === 'none' ? 'Player 1 plays alone.' : s.p2 === 'autopilot' ? "The game's own AI drives player 2. It is free." : 'A second model drives player 2. The two never see each other\'s plans.'
      }
    }
    f.querySelector('[data-estimate]')!.innerHTML = this.estimate(s)
    f.querySelector('[data-summary]')!.textContent = this.summary(s)
    const problems = this.problems()
    const box = f.querySelector<HTMLElement>('[data-problems]')!
    box.replaceChildren(...problems.map((p) => Object.assign(document.createElement('p'), { textContent: p })))
    const button = f.querySelector<HTMLButtonElement>('[data-play]')!
    button.disabled = this.busy || problems.length > 0
    button.querySelector('span')!.textContent = this.busy ? 'Starting…' : s.practice ? 'Play (free practice)' : 'Play'
  }
}

function escape(text: string): string {
  return text.replace(/[&<>"]/g, (c) => ({ '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;' })[c]!)
}
