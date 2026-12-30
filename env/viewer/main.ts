/**
 * The app (./play): a home page, a library of saved games to replay, a setup page to start a live AI game, and the
 * game view itself, with the board, a timeline to jump to any turn, and every move the models made.
 *
 * Starting and stopping games goes through the dev server (launcher.ts), which runs the Python
 * runner. The picture is always a replay of the run log through the same BattleCityEnv that played
 * the game (replay.ts), checked against the log as it goes, so what you see is what happened.
 */
import './styles.css'
import { Application, Container, Graphics, Sprite, Text, TextureSource } from 'pixi.js'
import type BattleScene from '../../battle-city/src/engine/BattleScene'
import { FIELD_SIZE, SCREEN_HEIGHT, SCREEN_WIDTH, ZOOM_LEVEL } from '../../battle-city/src/engine/constants'
import { STEP_MS } from '../../battle-city/src/engine/Game'
import { paintToDataUrl } from '../../battle-city/src/render/canvasImage'
import Renderer from '../../battle-city/src/render/Renderer'
import { sharedAtlas } from '../../battle-city/src/render/SpriteAtlas'
import { drawTank } from '../../battle-city/src/render/sprites/tank'
import { renderStagePreview } from '../../battle-city/src/render/stagePreview'
import { BattleCityEnv, type Observation, type Pilot, type PlayerAction } from '../src/env'
import { STAGES } from '../src/stages'
import { TOP_EAGLE } from '../src/versus'
import { Feed, formatCost, moveWords, onScreen } from './feed'
import { RealtimeReplay, Replay, RunLog, ruleLabel, type Playback, type RunConfig, type Summary } from './replay'
import type { GameSettings, SetupInfo } from './settings'
import { renderSeries, renderSeriesSummary, type SeriesReport, type SeriesTableDeps } from './series'
import { SetupPanel } from './setup'
import type { LibraryEntry } from './library'
import { shortModel } from './names'
import { STATIC_SITE } from './backend'
import { HERO_GAMES } from './featured'
import { currentPath, gamePath, isAppPath } from './routes'
import { LibraryView, longLabel, renderFeatured } from './watch'

/** What a real-time player's held keys do, in the move log's words. */
function keyWords(action: PlayerAction): string {
  const drive = action.move != null && action.move !== 'stop'
  const move = action.face != null && !drive ? `face_${action.face}` : (action.move ?? 'stop')
  const cells = action.distance == null ? null : action.distance / 8
  return moveWords(move, cells, drive ? action.face : null).words
}

TextureSource.defaultOptions.scaleMode = 'nearest'

const POLL_MS = 500
/** How long a finished game of a series stays on screen before the page moves on to the next one. */
const SHOW_RESULT_MS = 4000
const $ = (id: string) => document.getElementById(id)!
const TANK_ICONS = (['yellow', 'green', 'silver', 'red'] as const).map((color) =>
  paintToDataUrl(16, 16, (ctx) => drawTank(ctx, 'player', 'basic', color, 0)),
)
/** The partial view: each tank's window is outlined in its tank's colour (P1 yellow, P2 green). */
const WINDOW_COLORS = [0xf0c020, 0x30c040]

/** What the launcher server says about the latest game it started, and its series. */
interface ServerStatus {
  running: boolean
  name: string | null
  exitCode?: number | null
  output?: string[]
  series?: {
    id: string
    games: number
    names: string[]
    spentUsd: number
    /** More games may still start (also true in the pause between two games). */
    active: boolean
    between: boolean
    endedBy: 'done' | 'stopped' | 'cost_limit' | 'failed' | null
  } | null
}

/**
 * The enemies on the map and destroyed so far. Counted from the enemies left, not from the players' kills: when a bullet
 * hits after its shooter is gone, the game credits no one.
 */
function countEnemies(obs: Playback['observation']): { onMap: number; destroyed: number } {
  const onMap = obs.tanks.filter((t) => t.side === 'bot').length + obs.spawning.filter((s) => s.side === 'bot').length
  return { onMap, destroyed: 20 - obs.remainingBots - onMap }
}

/** Headline and explanation for each way a game can end. */
const RESULTS: Record<string, [string, string]> = {
  won: ['Won', 'All 20 enemy tanks were destroyed.'],
  eagle: ['Lost: the eagle was hit', 'One hit on the eagle ends the game.'],
  dead: ['Lost: out of lives', ''],
  timeout: ['Time ran out', 'Nobody won before the time limit.'],
  turn_limit: ['Answer limit reached', 'The AI answered as many times as you allowed.'],
  ammo: ['Lost: out of bullets', 'The last bullet was used before all the enemies were destroyed.'],
  cost_limit: ['Spending cap reached', 'The estimated spend reached your cap.'],
  stopped: ['Stopped', 'The game was stopped before the end.'],
  invalid: ['Stopped: unusable answers', 'The AI gave 5 unusable answers in a row.'],
  error: ['Stopped by an error', 'The model could not be reached.'],
  // Versus duels (a timeout is a draw too).
  p1: ['Player 1 won', ''],
  p2: ['Player 2 won', ''],
  draw: ['Draw', 'Both players lost at the same moment.'],
}

/** The headline and ranking of a free-for-all or one against two; null while a fault ended it (the usual words say why). */
function arenaOutcome(config: RunConfig, summary: Summary, name: (slot: number) => string): [string, string] | null {
  if (summary.seats == null || !['timeout', 'team0', 'team1', 'last_standing', 'draw'].includes(summary.result ?? '')) return null
  const line = (s: NonNullable<Summary['seats']>[number]) =>
    `${s.place}. ${name(s.slot)}: ${s.kills_total} kill${s.kills_total === 1 ? '' : 's'}`
  const ordered = [...summary.seats].sort((a, b) => a.place - b.place || a.slot - b.slot)
  const ranking = ordered.map(line).join('\n')
  if (config.arena_game === 'free-for-all') {
    const why = summary.result === 'timeout' ? 'Time ran out.' : summary.result === 'draw' ? 'The last tanks went at the same moment.' : 'Only one player had tanks left.'
    const first = ordered.filter((s) => s.place === 1).map((s) => name(s.slot))
    return [first.length === 1 ? `${first[0]} won` : `Tie: ${first.join(' and ')}`, `${why} The most kills win. Ties go to the tank that was destroyed less often.\n${ranking}`]
  }
  const lone = summary.seats.find((s) => summary.seats!.filter((o) => o.team === s.team).length === 1)
  const pair = summary.seats.filter((s) => s.team !== lone?.team).map((s) => name(s.slot)).join(' and ')
  const title = summary.winning_team == null ? 'Draw' : summary.winning_team === lone?.team ? `${lone == null ? 'The lone tank' : name(lone.slot)} won alone` : `${pair} won`
  const why = summary.result === 'timeout' ? 'Time ran out, so the side with more kills wins.' : summary.result === 'draw' ? 'Both sides ran out of tanks at the same moment.' : 'One side has no tanks left.'
  return [title, `${why}\n${ranking}`]
}

/** How a duel was decided, from which eagles were hit; or a power-up race's score. */
function duelDetail(result: string | null, eagles: { p1: boolean; p2: boolean } | undefined, collected: [number, number] | undefined, name: (slot: number) => string): string | null {
  if (collected != null && (result === 'p1' || result === 'p2' || result === 'draw')) {
    const [a, b] = collected
    return `${result === 'draw' ? 'Equal' : 'More'} power-ups: ${name(0)} took ${a}, ${name(1)} took ${b}.`
  }
  if (eagles == null || (result !== 'p1' && result !== 'p2' && result !== 'draw')) return null
  if (result === 'draw') {
    return eagles.p1 && eagles.p2 ? 'Both eagles were hit at the same moment.' : 'Both players lost at the same moment.'
  }
  const loser = result === 'p1' ? 'p2' : 'p1'
  return eagles[loser]
    ? `${name(loser === 'p1' ? 0 : 1)}'s eagle was hit.`
    : `${name(loser === 'p1' ? 0 : 1)}'s tank was destroyed and had no lives left.`
}

/** Plain words for the errors a first run is likely to hit. A request the API rejects isn't charged. */
const ERROR_HINTS: [RegExp, string][] = [
  [/not scoped to a workspace/i,
    'Your API key works for every workspace in your Anthropic organization, so each request must say which one to use. ' +
    'Add a line ANTHROPIC_WORKSPACE_ID=wrkspc_... to the .env file (the ID is in the Claude Console under Settings > Workspaces), ' +
    'or create a new key inside one workspace. Then press New game and Play.'],
  [/authentication_error|invalid x-api-key|invalid api key/i,
    'Anthropic did not accept the API key. Check that the whole key was copied into the .env file, then press New game and Play.'],
  [/credit balance/i, 'The Anthropic account for this key has no credit left for the API.'],
  [/permission_error/i, 'This key is not allowed to use this model or workspace.'],
  [/not_found_error/i, 'Anthropic does not recognise something in the request, most likely the model name for your account.'],
  [/rate_limit_error|overloaded_error/i, 'Anthropic was too busy or a rate limit was reached, even after retrying. Try again in a minute.'],
]

/** What is left of a player, in words: "2 spare lives", "last life", "out". */
function lifeWords(player: { lives: number; state: string }): string {
  if (player.state === 'out') return 'out of the game'
  return player.lives === 0 ? 'last life' : `${player.lives} spare ${player.lives === 1 ? 'life' : 'lives'}`
}

/** A changed rule, for a game's title: "Claude Opus 5.5 alone, with only 30 bullets". */
const RULE_TITLES: Record<string, string> = {
  'Only 30 bullets': ', with only 30 bullets', 'No hints': ', without hints', 'Standing still costs a life': ': standing still costs a life',
}

type View = 'home' | 'library' | 'setup' | 'game'

class App {
  private pixi = new Application()
  private renderer!: Renderer
  /** The board's graphics start on their own; the menus, lists and moves never wait for them. */
  private graphics: 'starting' | 'ready' | 'failed' = 'starting'
  /** What stands where the board goes: the canvas, a note when graphics cannot start, or nothing yet. */
  private boardElement: HTMLElement | null = null
  private tankNumbers: Container | null = null
  /** Versus replays: P2's eagle, drawn over the steel block that stands for it in the game. */
  private topEagle: Sprite | null = null
  /** The partial view: each tank's window, outlined over the field. */
  private windows: Graphics | null = null
  private mounted: BattleScene | null = null
  private setup!: SetupPanel
  /** Why the replay of the game on screen could not start (shown instead of "Loading…"), or null. */
  private replayError: string | null = null
  /** The saved games (from /api/library), for the home page and the "Watch games" list. */
  private library: LibraryEntry[] = []
  private libraryView!: LibraryView
  private libraryLoading: Promise<void> | null = null
  private feed!: Feed
  private info: SetupInfo | null = null
  private view: View = 'home'
  private log: RunLog | null = null
  private replay: Playback | null = null
  private server: ServerStatus = { running: false, name: null }
  /** Used only on the setup screen, so it never runs alongside a replay (tank ids are module-wide). */
  private preview: BattleCityEnv | null = null
  private speed = 1
  private paused = false
  private accumulator = 0
  private lastFrame = performance.now()
  private waitingSince = performance.now()
  private stopping = false
  /** True while the reader drags the timeline: the replay does not move it back. */
  private scrubbing = false
  private shownText = new Map<string, string>()
  /** The series whose games this page follows live, switching to each new game as it starts. */
  private following: string | null = null
  /** The newest series this page has shown or let go; a newer one started elsewhere opens on its own. */
  private seenSeries: string | null = null
  /** The series whose end has been reflected in the results table. */
  private endedSeries: string | null = null
  /** When the result of the game on screen appeared (its replay reached the end); null before. */
  private resultShownAt: number | null = null
  private seriesReports: SeriesReport[] = []
  private readonly seriesDeps: SeriesTableDeps = {
    modelLabel: (model) => this.modelLabel(model),
    onWatch: (name) => void this.openRun(name),
  }

  async start(): Promise<void> {
    if (!STATIC_SITE) document.body.classList.add('local-app')
    // Each page decides where it opens (route); the browser's own guess fights with it.
    history.scrollRestoration = 'manual'
    this.feed = new Feed($('feed'), $('feed-chips'), (slot) => this.playerName(slot), (slot) => TANK_ICONS[slot % TANK_ICONS.length])
    this.setup = new SetupPanel($('setup-view'), {
      stageThumb: (i) => renderStagePreview(STAGES[i]),
      tankIcon: (slot) => TANK_ICONS[slot],
      onChange: (settings) => this.drawPreview(settings),
      onPlay: (settings) => void this.play(settings),
      onRecheck: (keys) => void this.loadInfo(keys),
    })
    this.libraryView = new LibraryView({ thumb: (stage) => this.thumb(stage) })
    this.bindControls()
    void this.startGraphics()
    requestAnimationFrame(this.frame)
    if (!STATIC_SITE) await Promise.all([this.loadInfo(this.setup.extraKeys()), this.pollStatus()])
    this.seenSeries = this.server.series?.id ?? null
    // Old links (?run=<name>) still open their game.
    const wanted = new URLSearchParams(location.search).get('run')
    if (wanted != null) history.replaceState(null, '', gamePath({ name: wanted }))
    // A game running when the page opens is shown, unless the address asks for something else.
    if (this.server.running && this.server.name != null && currentPath() === '/') {
      history.replaceState(null, '', gamePath({ name: this.server.name }))
    }
    window.addEventListener('popstate', () => void this.route())
    document.addEventListener('click', (event) => this.followLink(event))
    await this.route()
    void this.loadLibrary()
    setInterval(() => void this.pollLog(), POLL_MS)
    if (!STATIC_SITE) setInterval(() => void this.pollStatus(), 2 * POLL_MS)
  }

  private async startGraphics(): Promise<void> {
    try {
      await this.pixi.init({
        width: SCREEN_WIDTH * ZOOM_LEVEL,
        height: SCREEN_HEIGHT * ZOOM_LEVEL,
        background: 0x000000,
        autoStart: false,
        roundPixels: true,
      })
      this.renderer = new Renderer(this.pixi, sharedAtlas())
      this.graphics = 'ready'
      this.boardElement = this.pixi.canvas
    } catch (error) {
      console.error('the graphics could not start', error)
      this.graphics = 'failed'
      this.boardElement = Object.assign(document.createElement('p'), {
        className: 'board-note',
        textContent: 'Your browser could not start its graphics, so the board cannot be drawn. The list of games and the models\u2019 moves still work.',
      })
    }
    this.mounted = null
    this.lastFrame = performance.now()
    this.placeBoard()
    if (this.view === 'setup') this.drawPreview(this.setup.settings)
  }

  /** One board: on the home page it plays the featured game; elsewhere it is the main screen. */
  private placeBoard(): void {
    const host = this.view === 'home' ? $('hero-game') : $('game')
    if (this.boardElement != null && this.boardElement.parentElement !== host) host.prepend(this.boardElement)
  }

  private bindControls(): void {
    $('result-again').addEventListener('click', () => {
      this.seekTo(0)
      this.setPaused(false)
    })
    $('stop').addEventListener('click', () => void this.stop())
    $('pause').addEventListener('click', () => {
      // At the end, the play button plays the game again.
      if (this.resultShownAt != null && !$('result').hidden) {
        this.seekTo(0)
        this.setPaused(false)
      } else this.setPaused(!this.paused)
    })
    $('restart').addEventListener('click', () => this.seekTo(0))
    const scrubber = $('scrubber') as HTMLInputElement
    scrubber.addEventListener('input', () => {
      this.scrubbing = true
      this.seekTo(Number(scrubber.value))
    })
    scrubber.addEventListener('change', () => {
      this.scrubbing = false
    })
    document.addEventListener('keydown', (event) => {
      if (this.view !== 'game' || event.metaKey || event.ctrlKey || event.altKey) return
      const target = event.target instanceof Element ? event.target : null
      if (target?.closest('input, select, textarea, [contenteditable]') != null && target !== scrubber) return
      if (event.key === ' ') {
        event.preventDefault()
        this.setPaused(!this.paused)
      } else if ((event.key === 'ArrowLeft' || event.key === 'ArrowRight') && this.replay != null) {
        event.preventDefault()
        const by = (event.shiftKey ? 10 : 1) * (event.key === 'ArrowLeft' ? -1 : 1)
        this.setPaused(true)
        this.seekTo(Math.max(0, this.replay.shownTurns + by))
      }
    })
    for (const button of document.querySelectorAll<HTMLButtonElement>('[data-speed]')) {
      button.addEventListener('click', () => this.setSpeed(Number(button.dataset.speed)))
    }
    this.setSpeed(Number(new URLSearchParams(location.search).get('speed')) || 1)
  }

  private setSpeed(speed: number): void {
    this.speed = speed
    for (const button of document.querySelectorAll<HTMLButtonElement>('[data-speed]')) {
      button.setAttribute('aria-pressed', String(Number(button.dataset.speed) === speed))
    }
  }

  private async loadInfo(extraKeys: string[]): Promise<void> {
    try {
      const response = await fetch(`/api/setup?keys=${encodeURIComponent(extraKeys.join(','))}`)
      const body = await response.json()
      if (!response.ok) throw new Error(body.error ?? `setup check failed (${response.status})`)
      this.info = body as SetupInfo
      this.setup.setInfo(this.info)
    } catch (error) {
      this.setup.setInfo(null, (error as Error).message)
    }
  }

  private async pollStatus(): Promise<void> {
    try {
      this.server = await (await fetch('/api/status')).json()
    } catch {
      return // the dev server is gone; the page says so through the stale status
    }
    this.updateLivePill()
    const series = this.server.series
    const busy = this.server.running || series?.active === true
    this.setup.setGameRunning(busy)
    if (!busy) this.stopping = false
    if (series == null) return
    if (!series.active && this.endedSeries !== series.id) {
      this.endedSeries = series.id
      void this.refreshSeries()
    }
    // A series started elsewhere (another tab, or the launcher's API) opens on the setup screen.
    if (this.view === 'setup' && series.active && series.id !== this.seenSeries && series.names.length > 0) {
      await this.openRun(series.names[0], true)
      return
    }
    // Following: once the game on screen has finished playing and its result has been shown for a
    // moment, move on to the next game: the series' next one in order, or the first game of a newer
    // series that started after the followed one ended (even if that one has ended too).
    if (this.following == null || this.view !== 'game' || this.log == null) return
    const shown = this.resultShownAt != null && performance.now() - this.resultShownAt >= SHOW_RESULT_MS
    // The server reports only its newest series; an older one's games come from the results table.
    const names = series.id === this.following
      ? series.names
      : [...(this.seriesReports.find((r) => r.id === this.following)?.played ?? [])].sort((a, b) => a.game - b.game).map((g) => g.name)
    const at = names.indexOf(this.log.name)
    const next = at < 0 ? undefined : names[at + 1]
    if (next != null) {
      if (shown) await this.openRun(next, true)
    } else if (series.id !== this.following && shown && series.names.length > 0) {
      this.following = series.id
      await this.openRun(series.names[0], true)
    }
  }

  /** Every series' results (from the logs), for the comparison table and the result box. */
  private async refreshSeries(): Promise<void> {
    try {
      this.seriesReports = await (await fetch('/api/series')).json()
    } catch {
      return
    }
    const live = this.server.series?.active ? this.server.series.id : null
    renderSeries($('series-table'), this.seriesReports, this.seriesDeps, live)
    this.shownText.delete('result-series')
  }

  private modelLabel(id: string): string {
    if (id === 'idle' || id === 'practice') return 'Practice'
    return this.info?.models.find((m) => m.model === id)?.label ?? shortModel(id)
  }

  /** "Haiku 5.5", "gpt-6-luna", "Built-in AI", ... for a player slot of the run on screen (short, for the score boxes). */
  private playerName(slot: number): string {
    const config = this.log?.config
    if (config == null) return '-'
    if (config.arena != null) {
      const seat = config.seats?.[slot]
      return seat != null ? shortModel(seat.model) : config.names?.[slot] ?? '-'
    }
    if ((config as { provider?: string }).provider === 'human') return 'Human player'
    if (slot === 0) return config.model === 'idle' ? 'Stand-in (practice)' : shortModel(config.model)
    if (config.p2 != null) return config.p2.model === 'idle' ? 'Stand-in (practice)' : shortModel(config.p2.model)
    return config.players[1] === 'autopilot' ? 'Built-in AI' : '-'
  }

  private setView(view: View): void {
    // Leaving the setup page stops its preview; leaving a game lets go of its replay (a live game keeps running).
    if (view !== this.view && (this.view === 'game' || this.view === 'home')) {
      this.log = null
      this.replay = null
      this.following = null
    }
    if (view !== this.view) this.mounted = null
    if (this.view === 'library' && view !== 'library') this.libraryScroll = window.scrollY
    const changed = view !== this.view
    this.view = view
    this.placeBoard()
    document.body.dataset.view = view
    for (const link of document.querySelectorAll<HTMLAnchorElement>('[data-nav]')) {
      if (link.dataset.nav === view) link.setAttribute('aria-current', 'page')
      else link.removeAttribute('aria-current')
    }
    document.title = view === 'home' ? 'BattleCityBench · Watch AI models play a tank game' : `${view === 'library' ? 'Watch games' : view === 'setup' ? 'New AI game' : 'Game'} · BattleCityBench`
    if (changed) {
      this.hideBoard()
      this.scrollTo(0)
    }
    this.updateLivePill()
  }

  private scrollTo(top: number): void {
    window.scrollTo({ top, behavior: 'instant' })
  }

  /** The list the reader came from (its tab), and how far down they were, for the way back from a game. */
  private libraryPath = '/watch'
  private libraryScroll = 0

  /** A link to another view of this page: change the address and the view without loading the page again. */
  private followLink(event: MouseEvent): void {
    if (event.defaultPrevented || event.button !== 0 || event.metaKey || event.ctrlKey || event.shiftKey || event.altKey) return
    const link = event.target instanceof Element ? event.target.closest<HTMLAnchorElement>('a[href]') : null
    if (link == null || link.target !== '' || link.origin !== location.origin || !isAppPath(link.pathname)) return
    event.preventDefault()
    const path = `${link.pathname}${link.search}`
    if (path !== `${location.pathname}${location.search}`) history.pushState(null, '', path)
    else this.scrollTo(0)
    void this.route()
  }

  /** The log's file name for a game's address: the public site's addresses use short names. */
  private async nameOf(id: string): Promise<string> {
    if (!STATIC_SITE) return id
    await this.loadLibrary()
    return this.library.find((e) => e.slug === id || e.name === id)?.name ?? id
  }

  /** Follow the address: / home, /watch the library, /new the setup, /game/<name> one game. */
  private async route(): Promise<void> {
    if (location.hash.startsWith('#/')) history.replaceState(null, '', currentPath())
    const address = currentPath()
    const [full, query] = address.split('?')
    const path = full.replace(/^\//, '')
    if (path.startsWith('game/')) {
      if (this.view !== 'game' && this.library.length === 0) this.setView('game')
      const name = await this.nameOf(decodeURIComponent(path.slice('game/'.length)))
      if (currentPath() !== address) return // the reader went on to another page meanwhile
      if (this.view !== 'game' || this.log?.name !== name) {
        const live = this.server.running && this.server.name === name
        await this.openRun(name, live)
      }
      return
    }
    if (path === 'watch') {
      const params = new URLSearchParams(query ?? '')
      // Back from a game to the same list: the filters and the place in the list are kept.
      const back = this.view === 'game' && address === this.libraryPath
      this.libraryPath = address
      this.setView('library')
      this.libraryView.setTab(params.get('all') === '1' || params.has('format'))
      if (!back) this.libraryView.setFormat(params.get('format'))
      this.scrollTo(back ? this.libraryScroll : 0)
      void this.loadLibrary()
      return
    }
    if (path === 'new' && !STATIC_SITE) {
      this.showSetup()
      return
    }
    if (path !== '') history.replaceState(null, '', '/')
    this.setView('home')
    this.renderHome()
    void this.loadLibrary()
    void this.startHero()
  }

  private heroIndex = 0
  private heroDoneAt: number | null = null

  /** The home page's board: one of the featured games, played on a loop, the next one after each ends. */
  private async startHero(): Promise<void> {
    const pick = HERO_GAMES[this.heroIndex % HERO_GAMES.length]
    const log = new RunLog(pick.name)
    this.log = log
    this.replay = null
    this.mounted = null
    this.accumulator = 0
    this.heroDoneAt = null
    $('hero-caption-text').textContent = `${pick.title}. Watch it from the start →`
    ;($('hero-caption') as HTMLAnchorElement).href = gamePath(this.library.find((e) => e.name === pick.name) ?? pick)
    try {
      await log.poll()
    } catch {
      return
    }
    if (this.log === log && this.view === 'home') this.ensureReplay()
  }

  /** The saved games, from the dev server; again only when asked or older than a minute. */
  private loadLibrary(force = false): Promise<void> {
    if (this.libraryLoading != null) return this.libraryLoading
    if (!force && this.library.length > 0 && (STATIC_SITE || performance.now() - this.libraryLoadedAt < 60_000)) return Promise.resolve()
    this.libraryLoading = (async () => {
      try {
        const response = await fetch(STATIC_SITE ? '/games/index.json' : '/api/library')
        if (!response.ok) throw new Error(String(response.status))
        this.library = await response.json()
        this.libraryLoadedAt = performance.now()
        this.libraryView.setEntries(this.library)
        this.renderHome()
      } catch {
        const why = `The list of saved games could not be loaded. ${STATIC_SITE ? 'Check your connection, then reload the page.' : 'Is ./play still running?'}`
        for (const id of ['home-featured', 'library-featured', 'library-count']) {
          if (this.library.length === 0 || id === 'library-count') $(id).textContent = why
        }
      } finally {
        this.libraryLoading = null
      }
    })()
    return this.libraryLoading
  }

  private libraryLoadedAt = 0
  /** The list the cards were last drawn from: drawn again only for a new list, so they don't blink on every visit. */
  private drawnLibrary: LibraryEntry[] | null = null

  private renderHome(): void {
    if (this.drawnLibrary === this.library) return
    this.drawnLibrary = this.library
    const byName = new Map(this.library.map((e) => [e.name, e]))
    renderFeatured($('home-featured'), byName, { thumb: (stage) => this.thumb(stage) }, true)
    renderFeatured($('library-featured'), byName, { thumb: (stage) => this.thumb(stage) })
    const playable = this.library.filter((e) => !e.broken).length
    $('all-count').textContent = this.library.length === 0 ? '' : `(${playable.toLocaleString()})`
  }

  private thumbs = new Map<number, string>()

  /** A small picture of map 1-35, drawn once. */
  private thumb(stage: number): string {
    let url = this.thumbs.get(stage)
    if (url == null) {
      url = renderStagePreview(STAGES[stage - 1])
      this.thumbs.set(stage, url)
    }
    return url
  }

  /** The notice in the top bar while a game runs and is not on screen. */
  private updateLivePill(): void {
    const pill = $('live-pill') as HTMLAnchorElement
    const name = this.server.running ? this.server.name : null
    const onScreen = this.view === 'game' && this.log?.name === name
    pill.hidden = name == null || onScreen
    if (name != null) {
      pill.href = gamePath({ name })
      $('live-pill-text').textContent = 'A game is running · watch live'
    }
  }

  private setPaused(paused: boolean): void {
    this.paused = paused
    const button = $('pause')
    button.textContent = paused ? '▶' : '❚❚'
    button.setAttribute('aria-label', paused ? 'Play' : 'Pause')
    button.title = paused ? 'Play (space)' : 'Pause (space)'
  }

  /** Jump to a turn: replay the game from the start up to it, without drawing the frames in between. */
  private seekTo(target: number): void {
    const log = this.log
    if (log?.config == null) return
    this.replay = null
    this.mounted = null
    this.resultShownAt = null
    this.ensureReplay()
    const replay = this.replay as Playback | null
    if (replay == null) return
    let guard = 0
    while (replay.shownTurns < target && guard < 2_000_000) {
      if (!replay.tick()) break
      guard += 1
    }
    this.accumulator = 0
    this.shownText.clear()
    this.draw(replay.env.scene, replay.observation.topEagle)
    this.syncWindows(replay.observation)
  }

  private showSetup(): void {
    // Going back to the setup lets go of the series on screen: it won't open again by itself.
    this.following = null
    this.seenSeries = this.server.series?.id ?? this.seenSeries
    this.setView('setup')
    this.log = null
    this.replay = null
    this.mounted = null
    this.setup.setBusy(false)
    void this.refreshSeries()
    this.drawPreview(this.setup.settings)
  }

  /** The chosen stage as it will start, on the big screen, with its enemy list and terrain. */
  private drawPreview(settings: GameSettings): void {
    if (this.view !== 'setup') return
    const players: Pilot[] = settings.p2 === 'none' ? ['agent'] : ['agent', settings.p2 === 'autopilot' ? 'autopilot' : 'agent']
    this.preview ??= new BattleCityEnv()
    const { observation } = this.preview.reset({ stage: settings.stage, seed: settings.seed, players, text: false })
    this.mounted = null
    this.draw(this.preview.scene)
    const stage = STAGES[Number(settings.stage) - 1]
    const lineup = stage.bots.map((group) => group.replace('*', ' ')).join(', ')
    const kinds: [string, string][] = [['#', 'brick'], ['@', 'steel'], ['%', 'forest'], ['~', 'water'], [':', 'ice']]
    const terrain = kinds.filter(([c]) => observation.terrain.some((row) => row.includes(c))).map(([, name]) => name)
    this.setup.setStageInfo(`Stage ${settings.stage}: 20 enemy tanks arrive in this order: ${lineup}. Terrain: ${terrain.join(', ')}.`)
    $('screen-label').textContent = `Preview · stage ${settings.stage}`
  }

  private async play(settings: GameSettings): Promise<void> {
    try {
      const response = await fetch('/api/play', {
        method: 'POST',
        headers: { 'content-type': 'application/json' },
        body: JSON.stringify(settings),
      })
      const body = await response.json()
      if (!response.ok) throw new Error(body.error ?? `could not start (${response.status})`)
      this.server = { running: true, name: body.name }
      this.setup.setBusy(false)
      this.following = body.series ?? null
      await this.openRun(body.name, true)
    } catch (error) {
      this.setup.showError((error as Error).message)
    }
  }

  private async stop(): Promise<void> {
    this.stopping = true
    $('stop').textContent = 'Stopping…'
    await fetch('/api/stop', { method: 'POST' }).catch(() => undefined)
  }

  /** Show a game. `follow` keeps following its series live; opening any other game stops that. */
  private async openRun(name: string, follow = false): Promise<void> {
    if (!follow) this.following = null
    else this.following ??= this.server.series?.active ? this.server.series.id : null
    if (this.following != null) this.seenSeries = this.following
    this.setView('game')
    const log = new RunLog(name)
    this.log = log
    this.replay = null
    this.replayError = null
    this.mounted = null
    this.accumulator = 0
    this.setPaused(false)
    this.waitingSince = performance.now()
    this.resultShownAt = null
    this.feed.reset(null)
    this.clearGame()
    const params = new URLSearchParams(location.search)
    const target = gamePath(this.library.find((e) => e.name === name) ?? { name })
    if (location.pathname !== target) history.replaceState(null, '', `${target}${params.has('speed') ? `?speed=${params.get('speed')}` : ''}`)
    $('back-link').setAttribute('href', this.server.running && this.server.name === name ? '/new' : this.libraryPath)
    this.updateLivePill()
    try {
      await log.poll()
    } catch {
      // Shown as "waiting" until the next poll succeeds.
    }
    if (this.log !== log) return
    if (log.missing) this.replayError = 'There is no saved game at this address. Choose one from the list of all games.'
    this.ensureReplay()
  }

  /** The canvas keeps its last picture: it stays hidden until the next game is drawn on it. */
  private hideBoard(): void {
    if (this.graphics === 'ready') this.pixi.canvas.style.visibility = 'hidden'
  }

  /** Empty the game page, so nothing of the last game stands there while the next one loads. */
  private clearGame(): void {
    this.shownText.clear()
    $('result').hidden = true
    for (const id of ['screen-label', 'run-title', 'run-detail', 'status', 'sync', 'scrub-total']) $(id).textContent = ''
    $('status').hidden = false
    for (const id of ['score-p1', 'score-p2', 'score-enemies', 'score-arena', 'score-time', 'score-spend']) $(id).textContent = '-'
    $('scrub-now').textContent = 'Turn 0'
    const scrubber = $('scrubber') as HTMLInputElement
    scrubber.max = '0'
    scrubber.value = '0'
    this.hideBoard()
  }

  private ensureReplay(): void {
    const log = this.log
    if (log == null || this.replay != null || log.config == null) return
    const config = log.config
    if (config.mode === 'realtime' && !new URLSearchParams(location.search).has('speed')) this.setSpeed(config.speed ?? 1)
    try {
      this.replay = config.mode === 'realtime' ? new RealtimeReplay(log, config) : new Replay(log, config)
    } catch (error) {
      // Say what went wrong instead of "Loading…"; the next poll tries again.
      console.error('the replay could not start', error)
      this.replayError = `This game could not be replayed: ${error instanceof Error ? error.message : String(error)}`
      return
    }
    this.replayError = null
    this.feed.reset(config)
  }

  private async pollLog(): Promise<void> {
    const log = this.log
    if (log == null) return
    if (log.missing) return
    if (log.summary == null) {
      try {
        await log.poll()
      } catch {
        if (STATIC_SITE && this.log === log) this.replayError = 'This game could not be loaded yet. Check your connection; the page keeps trying.'
        return
      }
    }
    // Also for a finished game, so a replay that failed to start is tried again.
    if (this.log === log) this.ensureReplay()
  }

  private readonly frame = (now: number): void => {
    try {
      this.step(now)
    } catch (error) {
      // Keep the page alive (the menus, the next game) and say what failed.
      console.error('drawing failed', error)
      $('status').hidden = false
      this.text('status', `Something went wrong while showing this game: ${error instanceof Error ? error.message : String(error)}`)
    }
    requestAnimationFrame(this.frame)
  }

  private step(now: number): void {
    const delta = Math.min(250, now - this.lastFrame)
    this.lastFrame = now
    // The game waits for its board, so its first moves are not missed.
    const replay = this.graphics === 'starting' ? null : this.replay
    const home = this.view === 'home'
    if ((this.view === 'game' && !this.paused) || home) {
      if (home && replay != null && (replay.done || replay.mismatch != null)) {
        this.heroDoneAt ??= now
        if (now - this.heroDoneAt > 2500) {
          this.heroIndex += 1
          void this.startHero()
        }
      }
    }
    if (((this.view === 'game' && !this.paused) || home) && replay != null) {
      this.accumulator += delta * (home ? 3 : this.speed)
      while (this.accumulator >= STEP_MS) {
        if (!replay.tick()) {
          // Nothing to play yet (the model is thinking): don't bank time to fast-forward later.
          this.accumulator = 0
          break
        }
        this.accumulator -= STEP_MS
        if (!replay.waiting) this.waitingSince = now
      }
      this.draw(replay.env.scene, replay.observation.topEagle)
      this.syncWindows(replay.observation)
    }
    if (this.view === 'game') this.updateGame(now)
  }

  private draw(scene: BattleScene | null, topEagle?: { broken: boolean }): void {
    if (scene == null || this.graphics !== 'ready') return
    if (scene !== this.mounted) {
      this.renderer.mountStage(scene.map)
      this.mounted = scene
      this.topEagle = null
      if (topEagle != null) {
        // Versus: the engine knows one eagle, so P2's is a steel block in the game (env versus.ts); draw it as an
        // eagle, on the renderer's terrain layer right after its own eagle (mountStage cleared the layer).
        this.topEagle = new Sprite(sharedAtlas().get('eagle/initial'))
        this.topEagle.position.set(TOP_EAGLE.x, TOP_EAGLE.y)
        ;(this.renderer as unknown as { terrainLayer: Container }).terrainLayer.addChild(this.topEagle)
      }
    }
    if (this.topEagle != null && topEagle?.broken) this.topEagle.texture = sharedAtlas().get('eagle/broken')
    this.renderer.syncTerrain(scene.map, scene.time)
    this.renderer.syncPowerUps(scene.powerUps)
    this.renderer.syncTanks(scene.tanks, scene.time)
    this.renderer.syncBullets(scene.bullets)
    this.renderer.syncExplosions(scene.explosions)
    this.renderer.syncFlickers(scene.flickers)
    this.renderer.syncScorePopups(scene.scorePopups)
    this.syncTankNumbers(scene)
    this.renderer.render()
    this.pixi.canvas.style.visibility = ''
  }

  /**
   * The partial view: outline each tank's window, cut to the map, as of the last answer (the window each tank's turn text
   * was written from; it moves when the next answer starts). Drawn above everything on the field; hidden for other games.
   */
  private syncWindows(observation: Observation): void {
    if (this.graphics !== 'ready') return
    const views = this.log?.config?.view_window != null ? observation.views : undefined
    if (this.windows == null) {
      if (views == null) return
      this.windows = new Graphics()
      ;(this.renderer as unknown as { battlefield: Container }).battlefield.addChild(this.windows)
    }
    this.windows.clear()
    this.windows.visible = views != null
    views?.forEach((view, slot) => {
      const w = view.view?.window
      if (w == null) return
      const x0 = Math.max(0, w.x0)
      const y0 = Math.max(0, w.y0)
      const x1 = Math.min(FIELD_SIZE, w.x1)
      const y1 = Math.min(FIELD_SIZE, w.y1)
      // Inset by half the line so both outlines stay inside the field at the map's edges.
      this.windows!.rect(x0 + 0.5, y0 + 0.5, x1 - x0 - 1, y1 - y0 - 1).stroke({ width: 1, color: WINDOW_COLORS[slot % WINDOW_COLORS.length], alpha: 0.9 })
    })
  }

  /** Arena games: up to 7 tanks and only 4 tank colours, so each tank carries its player's number. */
  private syncTankNumbers(scene: BattleScene): void {
    const arena = this.log?.config?.arena != null
    if (this.tankNumbers == null) {
      if (!arena) return
      this.tankNumbers = new Container()
      ;(this.renderer as unknown as { battlefield: Container }).battlefield.addChild(this.tankNumbers)
    }
    const players = (scene as unknown as { players: { tank: { x: number; y: number } | null }[] }).players
    const labels = this.tankNumbers.children as Text[]
    players.forEach((player, slot) => {
      let label = labels[slot]
      if (label == null) {
        label = new Text({ text: String(slot + 1), style: { fontFamily: 'monospace', fontSize: 10, fontWeight: 'bold', fill: '#ffffff', stroke: { color: '#000000', width: 3 } } })
        this.tankNumbers!.addChild(label)
      }
      label.visible = arena && player.tank != null
      if (player.tank != null) label.position.set(player.tank.x + 4, player.tank.y + 2)
    })
    for (const extra of labels.slice(players.length)) extra.visible = false
  }

  /** Set an element's text only when it changed; the panel is refreshed every frame. */
  private text(id: string, value: string, className?: string): void {
    const key = `${id}|${className ?? ''}`
    if (this.shownText.get(key) === value) return
    this.shownText.set(key, value)
    const el = $(id)
    el.textContent = value
    if (className != null) el.className = className
  }

  private isLive(): boolean {
    return this.log != null && this.server.running && this.server.name === this.log.name
  }

  private updateGame(now: number): void {
    const log = this.log
    if (log == null) {
      $('status').hidden = false
      this.text('status', 'Loading…') // a game link opened directly: its name is still being looked up
      return
    }
    const replay = this.replay
    const live = this.isLive()
    const ended = log.summary != null
    const failed = !live && !ended && this.server.name === log.name && this.server.exitCode != null

    // Header: live / replay, and Stop while this page's game is running.
    $('stop').hidden = !live
    const series = this.server.series
    if (live && !this.stopping) this.text('stop', series?.active && series.games > 1 ? 'Stop series' : 'Stop game')
    this.text('mode-chip', live ? 'LIVE' : 'REPLAY', `chip-mode ${live ? 'live' : 'replay'}`)

    // A game that ended before writing its log: show why.
    $('run-error').hidden = !failed
    if (failed) this.text('run-error-output', (this.server.output ?? []).join('\n') || `The game process exited with code ${this.server.exitCode}.`)

    const config = log.config
    if (config == null || replay == null) {
      this.text('status', failed ? 'The game did not start' : live ? 'Starting the game… (loading Python and the AI client)'
        : this.replayError ?? 'Loading…')
      return
    }
    this.feed.sync(log, replay.shownTurns)
    const total = log.turns.length
    const scrubber = $('scrubber') as HTMLInputElement
    scrubber.max = String(Math.max(total, 1))
    if (!this.scrubbing) scrubber.value = String(Math.min(replay.shownTurns, total))
    const unit = config.mode === 'realtime' ? 'Answer' : 'Turn'
    // In the games of three or more every answer is its own record: count the turns, as the rest of the page does.
    const at = Math.min(replay.shownTurns, total)
    const now_ = config.arena != null ? log.turns[at - 1]?.turn ?? 0 : at
    this.text('scrub-now', `${unit} ${now_} of ${config.arena != null ? log.turns.at(-1)?.turn ?? 0 : total}`)
    this.text('scrub-total', live ? '● live' : '')
    this.text('run-title', this.headTitle(config))
    if (document.title !== `${this.headTitle(config)} · BattleCityBench`) document.title = `${this.headTitle(config)} · BattleCityBench`
    this.text('run-detail', this.runTitle(config))
    this.updateStatus(log, replay, now, live)
    this.updateScoreboard(log, replay.observation, config, replay)
    this.updateResult(log, replay)
  }

  /** Who plays, for the game's big title: "GPT-6.1 Sol · solo", "Opus 5.5 vs GPT-6.1 Sol", "Free-for-all · 7 models". */
  private headTitle(config: RunConfig): string {
    if (config.arena != null) {
      const n = config.seats?.length ?? config.players.length
      return config.arena_game === 'free-for-all' ? `Free-for-all: ${n} models` : `One against two: ${this.arenaSides(config)}`
    }
    const p1 = longLabel(this.playerName(0))
    if (config.versus === true) return `${p1} against ${longLabel(this.playerName(1))}`
    const version = String((config as { prompt_version?: string }).prompt_version ?? '')
    if (config.players.length === 2) {
      const p2 = longLabel(this.playerName(1))
      if (/joint/.test(version)) return `One ${p1} drives both tanks`
      const pair = p1 === p2 ? `Two ${p1} tanks` : `${p1} + ${p2}`
      return /talk/.test(version) ? `${pair} that send messages` : pair
    }
    const rules = this.library.find((e) => e.name === this.log?.name)?.rules ?? ''
    return `${p1} alone${RULE_TITLES[rules] ?? ''}${config.mode === 'realtime' ? ', in real time' : ''}`
  }

  /** "GPT-6.1 Sol against GLM 5 and Jev 1.14": the lone tank first. */
  private arenaSides(config: RunConfig): string {
    const teams = (config.arena as { teams?: number[] } | undefined)?.teams
    const slots = config.players.map((_, slot) => slot)
    const lone = slots.find((slot) => teams != null && teams.filter((t) => t === teams[slot]).length === 1)
    if (lone == null) return slots.map((slot) => this.playerName(slot)).join(', ')
    return `${this.playerName(lone)} against ${slots.filter((slot) => slot !== lone).map((slot) => this.playerName(slot)).join(' and ')}`
  }

  private runTitle(config: RunConfig): string {
    if (STATIC_SITE) {
      return `Map ${config.stage} · ${config.mode === 'realtime' ? 'The game kept moving while the model was thinking' : 'The game waited for each answer. This replay skips the waiting.'}`
    }
    const mode = config.mode === 'realtime'
      ? `real time${(config.speed ?? 1) !== 1 ? ` at ${config.speed}×` : ''}`
      : `turn-based, ${(config.decision_ticks / 60).toFixed(1)} s per turn`
    const game = config.arena_game != null ? `${config.arena_game === 'free-for-all' ? 'Rule 2' : 'Rule 1'} · `
      : config.series != null && config.series.games > 1 ? `Game ${config.series.game} of ${config.series.games} · ` : ''
    const rule = ruleLabel(config)
    return `${game}${rule != null ? `${rule[0].toUpperCase()}${rule.slice(1)} · ` : ''}Stage ${config.stage} · variation ${config.seed} · ${mode}`
  }

  private updateStatus(log: RunLog, replay: Playback, now: number, live: boolean): void {
    const config = log.config!
    const summary = log.summary
    const thinking = config.arena != null ? 'The AIs are thinking' : config.p2 != null ? 'Both AIs are thinking' : `${this.playerName(0)} is thinking`
    // "Finished:" / "Run ended:" start the status once the game is over (docs/handoff.md §9 checks for them).
    const result = (value: string | null | undefined) => (RESULTS[value ?? '']?.[0] ?? value ?? 'ended').toLowerCase()
    let status: string
    if (replay.mismatch != null) status = 'Replay stopped: it no longer matches the log'
    else if (replay instanceof Replay) {
      if (replay.done) status = STATIC_SITE ? 'Finished' : `Finished: ${result(summary?.result ?? replay.observation.status)}`
      else if (summary != null && replay.next >= replay.total) status = STATIC_SITE ? 'Finished' : `Run ended: ${result(summary.result)}`
      else if (replay.waiting) status = `Turn ${replay.next + 1}: ${thinking}… ${((now - this.waitingSince) / 1000).toFixed(0)} s`
      else status = `Playing turn ${replay.next + 1} of ${replay.total}${summary == null ? ' so far (live)' : ''}`
    } else {
      const realtime = replay as RealtimeReplay
      if (realtime.done) status = STATIC_SITE ? 'Finished' : `Finished: ${result(summary?.result ?? replay.observation.status)}`
      else if (realtime.waiting) status = live ? 'Following the live game…' : 'Waiting for the log…'
      else if (summary != null && realtime.observation.tick >= Math.max(...log.turns.map((t) => t.tick), 0)) status = 'Playing the end of the game (no more answers)'
      else status = `Playing${summary == null ? ' (live)' : ''}`
    }
    this.text('status', status, `status ${replay.mismatch != null ? 'bad' : ''}`)
    $('status').hidden = status === 'Finished' // the result box says how it ended

    let sync = ''
    let syncClass = 'muted'
    if (replay.mismatch != null) {
      sync = `Out of sync at ${replay.mismatch}`
      syncClass = 'bad'
    } else if (replay instanceof Replay && replay.current != null && replay.current.after == null) {
      sync = 'This log was written before checkpoints existed: replayed, but nothing to check against'
    } else if (replay instanceof Replay && replay.next > 0) {
      sync = STATIC_SITE ? '✓ This is the real game, replayed move by move' : `✓ Replay matches the log: this is exactly how the game went (checked ${replay.next} turns)`
      syncClass = 'good'
    } else if (replay instanceof RealtimeReplay && replay.checked > 0) {
      sync = STATIC_SITE ? '✓ This is the real game, replayed move by move' : `✓ Replay matches the log: this is exactly how the game went (checked ${replay.checked} answers)`
      syncClass = 'good'
    }
    this.text('sync', sync, syncClass)
  }

  private spend(log: RunLog): string {
    if (log.config?.model === 'idle' || log.config?.dry_run) return 'nothing (free practice)'
    let total = 0
    let priced = 0
    let unknown = false
    // One model driving both tanks gives one answer: its price stands with the first tank.
    const joint = /joint/.test(String((log.config as { prompt_version?: string } | null)?.prompt_version ?? ''))
    for (const turn of log.turns) {
      for (const cost of [turn.cost_usd, joint ? undefined : turn.p2?.cost_usd]) {
        if (cost === null) unknown = true
        if (typeof cost === 'number') {
          total += cost
          priced += 1
        }
      }
    }
    if (priced === 0) return unknown ? 'unknown' : '—'
    return `${total >= 0.01 ? `$${total.toFixed(2)}` : formatCost(total)}${unknown ? ' + unknown' : ''}`
  }

  private updateScoreboard(log: RunLog, obs: Observation, config: RunConfig, replay: Playback): void {
    const time = replay instanceof RealtimeReplay ? replay.frame / 60 : obs.tick / 60
    const arena = obs.arena
    for (const id of ['score-p1-card', 'score-enemies-card']) $(id).hidden = arena != null
    $('score-arena-card').hidden = arena == null
    if (arena != null) {
      const row = (slot: number) => {
        const kills = arena.kills[slot].reduce((a, b) => a + b, 0)
        const tag = config.arena_game === 'one-against-two' ? (arena.teams.filter((t) => t === arena.teams[slot]).length === 1 ? ' (alone)' : ' (pair)') : ''
        return `Tank ${slot + 1} · ${this.playerName(slot)}${tag}: ${kills} kill${kills === 1 ? '' : 's'}, ${lifeWords(obs.players[slot])}`
      }
      this.text('score-arena', obs.players.map((_, slot) => row(slot)).join('\n'))
    } else obs.players.forEach((p, slot) => {
      const kills = Object.values(p.kills).reduce((a, b) => a + b, 0)
      this.text(`score-p${slot + 1}-name`, `P${slot + 1} · ${this.playerName(slot)}`)
      const lives = lifeWords(p)
      // A duel has no enemy tanks: no kills or points to count. In the power-up race lives never run out: the score
      // is the power-ups taken.
      const race = config.versus_game === 'collect'
      const took = obs.collected?.[slot] ?? 0
      this.text(`score-p${slot + 1}`, race ? `${took} power-up${took === 1 ? '' : 's'}` : config.versus ? lives : `${kills} kill${kills === 1 ? '' : 's'}\n${lives}${p.bulletsLeft == null ? '' : `\n${p.bulletsLeft} bullets left`}`)
    })
    $('score-p2-card').hidden = obs.players.length < 2 || arena != null
    if (config.versus_game === 'collect') {
      this.text('score-enemies-label', 'Power-ups')
      this.text('score-enemies', `${obs.powerUps.length} on the map\none pair every 5 s`)
    } else if (config.versus) {
      const state = (eagle: { broken: boolean } | null | undefined) => (eagle?.broken ? 'hit' : 'standing')
      this.text('score-enemies-label', 'Eagles')
      this.text('score-enemies', `P1: ${state(obs.eagle)}\nP2: ${state(obs.topEagle)}`)
    } else {
      const { onMap, destroyed } = countEnemies(obs)
      this.text('score-enemies-label', 'Enemies')
      this.text('score-enemies', `${destroyed} of 20 destroyed\n${onMap} on the map\n${obs.remainingBots} to come`)
    }
    // The words in the models' answers that the board does not show.
    const p2 = longLabel(this.playerName(1))
    const grid = 'Rows count from the top and columns from the left, starting at 0. A tank is 2 cells wide.'
    this.text('feed-note', config.versus
      ? `${p2} reads the board upside down, so in its own words up means down and left means right. ${config.versus_game === 'collect' ? '' : grid}`
      : config.arena != null ? grid
      : !log.turns.some((t) => t.decision?.plan) ? '' // a model that writes no text
      : `In their answers the models call the enemy tanks A, B, C, in the order they appear. ${grid}`)
    this.text('score-time', `${time.toFixed(1)} s\nof ${config.max_seconds} s`)
    this.text('score-spend', this.spend(log))
    // The latest order of each model, on the big screen's caption.
    const latest = log.turns[replay.shownTurns - 1]
    if (config.arena != null && config.mode !== 'realtime') {
      this.text('screen-label', '')
    } else if (latest != null && config.mode !== 'realtime') {
      const order = (d: { move: string | null; fire: boolean | null; cells?: number | null; then_face?: string | null }) => {
        const { arrow, words } = moveWords(d.move, d.cells, d.then_face)
        return `${arrow} ${words}${d.fire ? ' + fire' : ''}`
      }
      // In a duel, P2's order as its tank carries it out on this screen (it answered in its turned view).
      const p2 = latest.p2 == null ? null : config.versus
        ? { ...latest.p2.decision, move: onScreen(latest.p2.decision.move) ?? null, then_face: onScreen(latest.p2.decision.then_face) }
        : latest.p2.decision
      const parts = [`P1: ${order(latest.decision)}`, ...(p2 != null ? [`P2: ${order(p2)}`] : [])]
      this.text('screen-label', parts.join('\n'))
    } else if (config.arena != null && obs.players.length > 3) {
      this.text('screen-label', '') // seven tanks' orders don't fit under the board; the move log has them
    } else if (replay instanceof RealtimeReplay) {
      const keys = replay.keys
        .map((k, slot) => (k == null ? null : `${config.arena != null ? 'Tank ' : 'P'}${slot + 1} is doing: ${k.source === 'release' ? 'nothing' : `${keyWords(k.action)}${k.action.fire ? ' + fire' : ''}`}`))
        .filter(Boolean)
      this.text('screen-label', keys.join('\n'))
    }
  }

  /** After a game of a series: whether another one follows, or why the series ended. */
  private seriesNote(log: RunLog): string {
    const series = log.config?.series
    if (series == null || series.games < 2) return ''
    const now = this.server.series
    if (now?.id === series.id && now.active) {
      return ` Game ${series.game} of ${series.games} is done; the next game starts in a moment.`
    }
    if (now?.id === series.id && now.names.at(-1) === log.name) {
      if (now.endedBy === 'stopped') return ' The series was stopped here.'
      if (now.endedBy === 'cost_limit') return ' The series stopped here: it reached its spending cap.'
      if (now.endedBy === 'failed') return ' The series stopped here, because this game did not end normally.'
      return ' That was the last game of the series.'
    }
    return ''
  }

  /** The series' results so far, under the game's result. */
  private updateSeriesBox(log: RunLog): void {
    const id = log.config?.series?.id
    const report = this.seriesReports.find((r) => r.id === id)
    const box = $('result-series')
    box.hidden = report == null || report.games < 2
    if (report == null || report.games < 2) return
    const key = JSON.stringify(report.played.map((g) => [g.name, g.result]))
    if (this.shownText.get('result-series') === key) return
    this.shownText.set('result-series', key)
    renderSeriesSummary(box, report, this.seriesDeps, this.server.series?.id === id && this.server.series?.active === true)
  }

  private updateResult(log: RunLog, replay: Playback): void {
    const summary = log.summary
    const atEnd = summary != null && (replay.done || (replay instanceof Replay && replay.next >= replay.total))
    $('result').hidden = !atEnd
    $('pause').textContent = atEnd || this.paused ? '▶' : '❚❚'
    if (!atEnd) return
    this.resultShownAt ??= performance.now()
    const names = (slot: number) => longLabel(this.playerName(slot))
    const arena = log.config?.arena != null ? arenaOutcome(log.config, summary, names) : null
    const [title, generic] = arena ?? RESULTS[summary.result ?? ''] ?? [summary.result ?? 'Ended', '']
    const lost = arena == null && (summary.result === 'dead' || summary.result === 'eagle' || summary.result === 'ammo')
    const kills = replay.observation.players.reduce((n, player) => n + Object.values(player.kills).reduce((x, y) => x + y, 0), 0)
    const late = countEnemies(replay.observation).destroyed - kills
    const reached = !lost ? '' : `${kills} of the 20 enemy tanks were shot.${late <= 0 ? ''
      : ` ${late === 1 ? 'One more was' : `${late} more were`} hit by a bullet that landed after the tank that fired it was gone, which the game does not count.`}`
    const detail = duelDetail(summary.result, summary.eagles, summary.collected, names) ?? `${generic} ${reached}`.trim()
    const winner = arena == null && (summary.result === 'p1' || summary.result === 'p2') ? `${names(summary.result === 'p1' ? 0 : 1)} won` : null
    this.text('result-title', winner ?? title, `result-title ${summary.result === 'won' ? 'good' : ''}`)
    const error = summary.result === 'error' ? summary.api_error : null
    const hint = error != null ? ERROR_HINTS.find(([pattern]) => pattern.test(error))?.[1] : undefined
    const explained = hint != null ? `${hint} Nothing was charged for the rejected request.` : detail
    this.text('result-detail', `${explained}${STATIC_SITE ? '' : ` API cost: ${this.spend(log)}.`}${this.seriesNote(log)}`)
    this.updateSeriesBox(log)
    $('result-raw').hidden = error == null
    if (error != null) this.text('result-raw', `Anthropic's message: ${error}`)
  }
}

void new App().start().catch((error: unknown) => {
  $('status').textContent = `The page failed to start: ${error instanceof Error ? error.message : String(error)}`
  document.body.dataset.view = 'game'
})
