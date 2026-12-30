/**
 * The play-it-yourself page (/human.html on the launcher's server): a person plays the classic game with the keyboard,
 * in real time or paused every half second like the models, and every key is logged to runs/ as a run log the replay
 * page and the replay checks read like a model's (human-game.ts). Nothing here calls a model or costs anything.
 */
import './styles.css'
import { Application, TextureSource } from 'pixi.js'
import type BattleScene from '../../battle-city/src/engine/BattleScene'
import { SCREEN_HEIGHT, SCREEN_WIDTH, ZOOM_LEVEL } from '../../battle-city/src/engine/constants'
import { STEP_MS } from '../../battle-city/src/engine/Game'
import Renderer from '../../battle-city/src/render/Renderer'
import { sharedAtlas } from '../../battle-city/src/render/SpriteAtlas'
import { BattleCityEnv, type PlayerAction } from '../src/env'
import { STATIC_SITE } from './backend'
import { gamePath } from './routes'
import { DECISION_TICKS, HumanGame, humanRunName, MAX_SECONDS, realtimeAction, TEST_MAPS, TEST_VARIATIONS, type HeldKeys, type HumanMode } from './human-game'

TextureSource.defaultOptions.scaleMode = 'nearest'

const $ = <T extends HTMLElement = HTMLElement>(id: string) => document.getElementById(id) as T
const ARROWS: Record<string, 'up' | 'down' | 'left' | 'right'> = { ArrowUp: 'up', ArrowDown: 'down', ArrowLeft: 'left', ArrowRight: 'right' }
const PLAYER = /^[a-z0-9-]{1,30}$/
const FLUSH_MS = 500
const RESULT_WORDS: Record<string, string> = {
  won: 'You won',
  eagle: 'You lost: the eagle was hit',
  dead: 'You lost: no lives left',
  timeout: 'Time ran out',
  stopped: 'You stopped the game',
}

/** Sends the log to the server as it grows, in order; the first request creates the file and fails if it exists. */
class LogWriter {
  private lines: string[] = []
  private chain: Promise<void> = Promise.resolve()
  private created = false
  failed: string | null = null

  constructor(readonly name: string) {}

  write(record: Record<string, unknown>): void {
    this.lines.push(JSON.stringify(record))
  }

  flush(): Promise<void> {
    this.chain = this.chain.then(async () => {
      // The public site has nowhere to save a game: the keys stay in this tab only.
      if (STATIC_SITE) {
        this.lines.length = 0
        return
      }
      if (this.lines.length === 0 || this.failed != null) return
      const batch = this.lines.splice(0)
      try {
        const response = await fetch(`/api/human/${encodeURIComponent(this.name)}`, {
          method: 'POST',
          headers: { 'content-type': 'text/plain', 'x-create': this.created ? '0' : '1' },
          body: batch.join('\n') + '\n',
        })
        if (!response.ok) throw new Error(`${response.status} ${await response.text()}`)
        this.created = true
      } catch (error) {
        this.lines.unshift(...batch)
        this.failed = error instanceof Error ? error.message : String(error)
      }
    })
    return this.chain
  }
}

class Page {
  private pixi = new Application()
  private renderer: Renderer | null = null
  private mounted: BattleScene | null = null
  private game: HumanGame | null = null
  private writer: LogWriter | null = null
  private flushTimer: number | null = null
  private keys: HeldKeys = { arrows: [], fire: false }
  /** Real time: a key pressed and let go between two frames still counts for the next frame. */
  private tapped: { arrow: PlayerAction['move'] | null; fire: boolean } = { arrow: null, fire: false }
  private lastOrder: PlayerAction | null = null
  private began = false
  private accumulator = 0
  private lastFrame = performance.now()
  private played = new Set<string>()
  /** The chosen map as it starts, on the board before a game begins. Dropped when a game starts. */
  private preview: BattleCityEnv | null = null

  async start(): Promise<void> {
    if (!STATIC_SITE) document.body.classList.add('local-app')
    this.fillMaps()
    for (const id of ['map', 'variation', 'mode', 'player']) $(id).addEventListener('change', () => this.onSettings())
    $('player').addEventListener('input', () => this.onSettings())
    $('start').addEventListener('click', () => this.begin())
    $('stop').addEventListener('click', () => this.stopGame())
    $('again').addEventListener('click', () => this.toSetup())
    window.addEventListener('keydown', (event) => this.onKey(event, true))
    window.addEventListener('keyup', (event) => this.onKey(event, false))
    window.addEventListener('blur', () => {
      this.keys = { arrows: [], fire: false }
    })
    this.onSettings()
    await Promise.all([this.loadPlayed(), this.startGraphics()])
    this.onSettings()
    requestAnimationFrame(this.frame)
  }

  /** The board. The menus and choices work without waiting for it; Start waits. */
  private async startGraphics(): Promise<void> {
    try {
      await this.pixi.init({ width: SCREEN_WIDTH * ZOOM_LEVEL, height: SCREEN_HEIGHT * ZOOM_LEVEL, background: 0x000000, autoStart: false, roundPixels: true })
      this.renderer = new Renderer(this.pixi, sharedAtlas())
      $('game').prepend(this.pixi.canvas)
    } catch (error) {
      console.error('the graphics could not start', error)
      $('graphics-note').textContent = 'Your browser could not start its graphics, so the game cannot be drawn or played here. Try another browser.'
      $('graphics-note').hidden = false
    }
  }

  private fillMaps(): void {
    const select = $<HTMLSelectElement>('map')
    const test = document.createElement('optgroup')
    test.label = 'Maps for first tries'
    const practice = document.createElement('optgroup')
    practice.label = 'Other maps'
    for (let map = 1; map <= 35; map += 1) {
      const option = new Option(`Map ${map}`, String(map))
      ;(TEST_MAPS.includes(map) ? test : practice).append(option)
    }
    // The public page has one plain list; the split into test and practice maps is for our own human games.
    if (STATIC_SITE) select.append(...[...test.children, ...practice.children].sort((a, b) => Number((a as HTMLOptionElement).value) - Number((b as HTMLOptionElement).value)))
    else select.append(test, practice)
    select.value = '1'
    const variation = $<HTMLSelectElement>('variation')
    for (const seed of TEST_VARIATIONS) variation.append(new Option(`Variation ${seed}`, String(seed)))
  }

  private get settings(): { mode: HumanMode; stage: string; seed: number; player: string; practice: boolean } {
    const stage = $<HTMLSelectElement>('map').value
    return {
      mode: $<HTMLSelectElement>('mode').value as HumanMode,
      stage,
      seed: Number($<HTMLSelectElement>('variation').value),
      player: $<HTMLInputElement>('player').value.trim().toLowerCase(),
      practice: !TEST_MAPS.includes(Number(stage)),
    }
  }

  /** Games this player already logged, by mode, map and variation: a second try at a test game isn't a first try. */
  private async loadPlayed(): Promise<void> {
    if (STATIC_SITE) {
      this.played = new Set()
      return
    }
    try {
      const runs: { name: string }[] = await (await fetch('/api/runs')).json()
      this.played = new Set(runs.map((run) => /_(human-[a-z0-9-]+)_(turn|realtime)_stage(\d+)_seed(\d+)\.jsonl$/.exec(run.name)).flatMap((m) => (m == null ? [] : [`${m[1]}|${m[2]}|${m[3]}|${m[4]}`])))
    } catch {
      this.played = new Set()
    }
  }

  private onSettings(): void {
    const s = this.settings
    const valid = PLAYER.test(s.player)
    const again = this.played.has(`human-${s.player}${s.practice ? '-practice' : ''}|${s.mode}|${s.stage}|${s.seed}`)
    $('practice-note').textContent = s.practice
      ? 'Play this map as often as you like.'
      : 'The models played this map with these enemies, so you can compare your game with theirs.'
    $('again-note').hidden = true
    void again
    if (this.game == null) this.drawPreview(s.stage, s.seed)
    $('player-note').hidden = valid
    $<HTMLButtonElement>('start').disabled = !valid || this.renderer == null
    $('controls-turn').hidden = s.mode !== 'turn'
    $('controls-realtime').hidden = s.mode !== 'realtime'
  }

  /** The map as it will start, so the board isn't black while choosing. */
  private drawPreview(stage: string, seed: number): void {
    this.preview ??= new BattleCityEnv()
    this.preview.reset({ stage, seed, players: ['agent'], text: false })
    this.mounted = null
    this.draw(this.preview.scene)
  }

  private begin(): void {
    const s = this.settings
    if (!PLAYER.test(s.player)) return
    // One environment at a time: the game's own replaces the preview.
    this.preview = null
    this.mounted = null
    const name = humanRunName(new Date(), s)
    this.writer = new LogWriter(name)
    const writer = this.writer
    this.game = new HumanGame({ ...s, write: (record) => writer.write(record) })
    void writer.flush()
    this.flushTimer = window.setInterval(() => void writer.flush(), FLUSH_MS)
    this.keys = { arrows: [], fire: false }
    this.tapped = { arrow: null, fire: false }
    this.lastOrder = null
    this.began = s.mode === 'turn'
    this.accumulator = 0
    document.body.dataset.view = 'game'
    $('result').hidden = true
    $('stop').hidden = false
    $('run-name').textContent = name
    ;(document.activeElement as HTMLElement | null)?.blur()
    this.status()
  }

  /** Two clicks, so a stray click (or Space on a focused button) doesn't end a game. */
  private stopGame(): void {
    const button = $<HTMLButtonElement>('stop')
    if (button.dataset.armed !== 'yes') {
      button.dataset.armed = 'yes'
      button.textContent = 'Click again to stop'
      window.setTimeout(() => {
        button.dataset.armed = 'no'
        button.textContent = 'Stop game'
      }, 3000)
      return
    }
    button.dataset.armed = 'no'
    button.textContent = 'Stop game'
    this.game?.stop()
  }

  private toSetup(): void {
    document.body.dataset.view = 'setup'
    this.game = null
    void this.loadPlayed().then(() => this.onSettings())
  }

  private onKey(event: KeyboardEvent, down: boolean): void {
    if ((event.target as HTMLElement | null)?.closest('input, select, button') != null && document.body.dataset.view !== 'game') return
    const game = this.game
    if (game == null || game.done) return
    const arrow = ARROWS[event.key]
    const fireKey = event.key === ' '
    if (arrow != null || fireKey) event.preventDefault()
    if (game.options.mode === 'realtime') {
      if (arrow != null) {
        this.keys.arrows = this.keys.arrows.filter((a) => a !== arrow)
        if (down) {
          this.keys.arrows.push(arrow)
          this.tapped.arrow = arrow
        }
      }
      if (fireKey) {
        this.keys.fire = down
        if (down) this.tapped.fire = true
      }
      if (down && (arrow != null || fireKey) && !this.began) {
        this.began = true
        this.lastFrame = performance.now()
      }
      return
    }
    // Paused: Space is held as a modifier; an order key gives the order.
    if (fireKey) {
      this.keys.fire = down
      return
    }
    if (!down || event.repeat || !game.waiting) return
    let order: PlayerAction | null = null
    if (arrow != null) order = event.shiftKey ? { move: 'stop', face: arrow, fire: this.keys.fire } : { move: arrow, fire: this.keys.fire }
    else if (event.key === 's' || event.key === 'S') order = { move: 'stop', fire: false }
    else if (event.key === 'f' || event.key === 'F') order = { move: 'stop', fire: true }
    else if (event.key === 'Enter' && this.lastOrder != null) order = this.lastOrder
    if (order == null) return
    event.preventDefault()
    this.lastOrder = order
    game.order(order)
    this.accumulator = 0
  }

  private readonly frame = (now: number): void => {
    try {
      this.step(now)
    } catch (error) {
      console.error(error)
      $('status').textContent = `Something went wrong: ${error instanceof Error ? error.message : String(error)}`
    }
    requestAnimationFrame(this.frame)
  }

  private step(now: number): void {
    const delta = Math.min(250, now - this.lastFrame)
    this.lastFrame = now
    const game = this.game
    if (game == null) return
    if (!game.done && this.began) {
      this.accumulator += delta
      while (this.accumulator >= STEP_MS && !game.done) {
        if (game.options.mode === 'realtime') {
          const keys = realtimeAction(this.keys)
          if (keys.move === 'stop' && this.tapped.arrow != null) keys.move = this.tapped.arrow
          if (!keys.fire && this.tapped.fire) keys.fire = true
          this.tapped = { arrow: null, fire: false }
          game.frame(keys)
        } else if (!game.tick()) {
          this.accumulator = 0
          break
        }
        this.accumulator -= STEP_MS
      }
    }
    this.draw(game.env.scene)
    this.status()
    if (game.done && $('result').hidden) void this.finish()
  }

  private async finish(): Promise<void> {
    const game = this.game!
    const writer = this.writer!
    $('result').hidden = false
    $('stop').hidden = true
    if (this.flushTimer != null) window.clearInterval(this.flushTimer)
    this.flushTimer = null
    $('result-title').textContent = RESULT_WORDS[game.result ?? ''] ?? `The game ended (${game.result}).`
    $('saved').textContent = 'Saving…'
    await writer.flush()
    const kills = Object.values(game.observation.players[0].kills).reduce((a, b) => a + b, 0)
    $('result-detail').textContent = `You destroyed ${kills} of 20 enemy tanks and lost ${game.deaths} ${game.deaths === 1 ? 'life' : 'lives'} in ${Math.max(1, Math.round(game.observation.tick / 60))} s.`
    if (STATIC_SITE) {
      $('saved').textContent = ''
    } else if (writer.failed != null) {
      $('saved').textContent = `Not saved: ${writer.failed}. Keep this tab open: the game is only here.`
    } else {
      $('saved').textContent = `Saved as ${writer.name}.`
      const link = $<HTMLAnchorElement>('watch')
      link.href = gamePath({ name: writer.name })
      link.hidden = false
    }
  }

  private status(): void {
    const game = this.game
    if (game == null) return
    const obs = game.observation
    const player = obs.players[0]
    const kills = Object.values(player.kills).reduce((a, b) => a + b, 0)
    $('hud-time').textContent = `${Math.max(0, MAX_SECONDS - obs.tick / 60).toFixed(1)} s`
    $('hud-lives').textContent = String(player.lives)
    $('hud-kills').textContent = `${kills} of 20`
    $('hud-orders').textContent = String(game.turns)
    let words = ''
    if (game.done) words = 'Game over.'
    else if (game.options.mode === 'realtime') words = this.began ? 'Playing' : 'Press an arrow key or Space to start.'
    else if (game.waiting) words = 'Paused: choose your next move.'
    else words = 'Playing your move…'
    $('status').textContent = words
    document.body.dataset.waiting = game.waiting ? 'yes' : 'no'
  }

  private draw(scene: BattleScene | null): void {
    if (scene == null || this.renderer == null) return
    if (scene !== this.mounted) {
      this.renderer.mountStage(scene.map)
      this.mounted = scene
    }
    this.renderer.syncTerrain(scene.map, scene.time)
    this.renderer.syncPowerUps(scene.powerUps)
    this.renderer.syncTanks(scene.tanks, scene.time)
    this.renderer.syncBullets(scene.bullets)
    this.renderer.syncExplosions(scene.explosions)
    this.renderer.syncFlickers(scene.flickers)
    this.renderer.syncScorePopups(scene.scorePopups)
    this.renderer.render()
  }
}

void new Page().start()
