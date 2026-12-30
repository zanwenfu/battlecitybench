/**
 * A person playing the classic game (one tank against the enemy tanks, defending the eagle) with the keyboard, recorded
 * as a run log that the replay checks verify exactly as they verify a model's (python/battle_city_bench/llm/replay.py,
 * viewer replay.ts). The settings are the main results' (Table 1): one player, 180 s limit, an order every 30 frames.
 *
 * Paused ('turn'): the game stops every DECISION_TICKS frames and waits for an order, which is then held for those
 * frames, as for the models. It writes a turn-mode log: one "turn" record per order, with the state after it.
 * Real time ('realtime'): the game never waits and the keys held are read every frame. It writes a real-time log: each
 * key change is an "input" record at the frame it took effect, with a "turn" record whose "at" is the state at that frame
 * (the checkpoint the replay compares).
 *
 * No DOM here, so the tests can drive it in Node (env/test/human-game.test.ts).
 */
import { BattleCityEnv, type Observation, type PlayerAction, type PlayerEvents, type StepResult } from '../src/env'
import { stateOf } from './replay'

export type HumanMode = 'turn' | 'realtime'
type Direction = NonNullable<PlayerAction['face']>

/** The main results' settings (results/paper/tables.md, Table 1). */
export const DECISION_TICKS = 30
export const MAX_SECONDS = 180
/** Logged in the config, so a later change to this page can be told apart in old logs. */
export const HUMAN_PAGE_VERSION = 1
/** The 12 core maps the models' results are reported on (research_notes/analysis_plan_new_rules_2026-11-06.md). */
export const TEST_MAPS = [1, 10, 12, 13, 15, 17, 20, 25, 28, 29, 30, 34]
/** The variations the models played each map in (Table 1: variations 6-8). */
export const TEST_VARIATIONS = [6, 7, 8]

export interface HumanGameOptions {
  stage: string
  seed: number
  mode: HumanMode
  /** Who played: letters, digits and '-'; it goes into the log's name. */
  player: string
  /** A practice game: logged, but not one of the games compared with the models. */
  practice: boolean
  write: (record: Record<string, unknown>) => void
  /** Milliseconds, for how long each paused order took and the game's wall time. */
  clock?: () => number
}

/** The log's name, in the pattern the replay page parses: <time>_human-<player>_<mode>_stage<n>_seed<n>.jsonl. */
export function humanRunName(when: Date, options: Pick<HumanGameOptions, 'player' | 'practice' | 'mode' | 'stage' | 'seed'>): string {
  const stamp = when.toISOString().replace(/[-:]/g, '').replace(/\.\d+Z$/, 'Z')
  const who = `human-${options.player}${options.practice ? '-practice' : ''}`
  return `${stamp}_${who}_${options.mode}_stage${options.stage}_seed${options.seed}.jsonl`
}

/** The move word a model's decision would carry for the same order. */
function moveName(action: PlayerAction): string {
  if ((action.move ?? 'stop') === 'stop' && action.face != null) return `face_${action.face}`
  return action.move ?? 'stop'
}

function sameAction(a: PlayerAction | null, b: PlayerAction): boolean {
  return a != null && (a.move ?? 'stop') === (b.move ?? 'stop') && Boolean(a.fire) === Boolean(b.fire) && a.face === b.face
}

/** What a paused order did, in a few words for the move log. */
function outcomeWords(events: PlayerEvents): string {
  const kills = Object.values(events.kills).reduce((a, b) => a + b, 0)
  const parts = [
    events.shots > 0 ? `fired ${events.shots === 1 ? 'once' : `${events.shots} times`}` : '',
    kills > 0 ? `destroyed ${kills === 1 ? 'an enemy' : `${kills} enemies`}` : '',
    events.deaths > 0 ? 'was destroyed' : '',
  ].filter((part) => part !== '')
  return parts.length === 0 ? 'played the order' : parts.join('; ')
}

export class HumanGame {
  readonly env = new BattleCityEnv()
  observation: Observation
  done = false
  result: string | null = null
  /** Orders given (paused) or key changes made (real time) so far. */
  turns = 0
  deaths = 0
  shots = 0
  private stepping = false
  private pending: { tick: number; action: PlayerAction; latency: number } | null = null
  private waitingSince: number
  private readonly started: number
  private held: PlayerAction | null = null
  private readonly clock: () => number

  constructor(readonly options: HumanGameOptions) {
    this.clock = options.clock ?? (() => performance.now())
    this.observation = this.env.reset({
      stage: options.stage,
      seed: options.seed,
      players: ['agent'],
      ticksPerStep: options.mode === 'turn' ? DECISION_TICKS : 1,
      maxTicks: MAX_SECONDS * 60,
      text: false,
    }).observation
    this.started = this.waitingSince = this.clock()
    options.write({
      type: 'config', mode: options.mode, provider: 'human', model: 'human', player: options.player, practice: options.practice,
      stage: options.stage, seed: options.seed, players: ['agent'], decision_ticks: DECISION_TICKS, max_seconds: MAX_SECONDS,
      ...(options.mode === 'realtime' ? { speed: 1, while_thinking: 'hold' } : {}),
      controls: 'keyboard', human_page: HUMAN_PAGE_VERSION,
    })
  }

  /** Paused: the game is stopped and waits for an order. */
  get waiting(): boolean {
    return this.options.mode === 'turn' && !this.done && !this.stepping
  }

  /** Paused: give the order for the next DECISION_TICKS frames; then call tick() once per frame to play them. */
  order(action: PlayerAction): void {
    if (!this.waiting) throw new Error('not waiting for an order')
    this.pending = { tick: this.observation.tick, action, latency: (this.clock() - this.waitingSince) / 1000 }
    this.env.beginStep([action])
    this.stepping = true
  }

  /** Paused: play one frame of the current order. Returns false when there is nothing to play (waiting, or over). */
  tick(): boolean {
    if (this.done || !this.stepping || this.pending == null) return false
    if (this.env.advance()) {
      const result = this.env.finishStep()
      const { tick, action, latency } = this.pending
      this.turns += 1
      this.count(result)
      this.options.write({
        type: 'turn', turn: this.turns, tick,
        decision: { move: moveName(action), fire: Boolean(action.fire), plan: '', error: null, thinking: null, latency_s: Number(latency.toFixed(2)), model: 'human' },
        action, outcome: outcomeWords(result.info.events[0]), reward: result.reward, result: result.info.result, after: stateOf(result.observation),
        cost_usd: null,
      })
      this.observation = result.observation
      this.stepping = false
      this.pending = null
      this.waitingSince = this.clock()
      if (result.terminated || result.truncated) this.finish(result.info.result)
    }
    return true
  }

  /** Real time: play one frame with these keys held. A change of keys is logged at the frame it takes effect. */
  frame(keys: PlayerAction): void {
    if (this.done) return
    let result: StepResult
    if (sameAction(this.held, keys) || (this.held == null && (keys.move ?? 'stop') === 'stop' && !keys.fire && keys.face == null)) {
      result = this.env.step([null], 1)
    } else {
      const tick = this.observation.tick
      this.turns += 1
      this.options.write({
        type: 'turn', player: 0, turn: this.turns, asked_tick: tick, tick,
        decision: { move: moveName(keys), fire: Boolean(keys.fire), plan: '', error: null, thinking: null, latency_s: 0, model: 'human' },
        action: keys, outcome_of_previous_order: null, at: stateOf(this.observation), cost_usd: null,
      })
      this.options.write({ type: 'input', tick, player: 0, action: keys, source: 'human', turn: this.turns })
      this.held = keys
      result = this.env.step([keys], 1)
    }
    this.count(result)
    this.observation = result.observation
    if (result.terminated || result.truncated) this.finish(result.info.result)
  }

  /** End the game now (the player stopped it); the log says so. */
  stop(): void {
    if (this.done) return
    if (this.stepping) {
      // Paused, mid-order: finish the order's frames so the log ends on a whole turn.
      while (!this.done && this.stepping) this.tick()
      if (this.done) return
    }
    this.finish('stopped')
  }

  private count(result: StepResult): void {
    const events = result.info.events[0]
    this.deaths += events.deaths
    this.shots += events.shots
  }

  private finish(result: string | null): void {
    this.done = true
    this.result = result
    const player = this.observation.players[0]
    this.options.write({
      type: 'summary', mode: this.options.mode, stage: this.options.stage, seed: this.options.seed, players: ['agent'],
      decision_ticks: DECISION_TICKS, ...(this.options.mode === 'realtime' ? { speed: 1, while_thinking: 'hold' } : {}),
      result, won: result === 'won', game_seconds: Math.round(this.observation.tick / 6) / 10, end_tick: this.observation.tick,
      wall_seconds: Math.round((this.clock() - this.started) / 100) / 10, api_error: null, provider: 'human', model: 'human',
      player: this.options.player, practice: this.options.practice, score: player.score, kills: player.kills,
      deaths: this.deaths, shots: this.shots, lives_left: player.lives, turns: this.turns,
    })
  }
}

/** The keys a person holds, turned into an order. Real time reads it every frame; paused reads it when an order is given. */
export interface HeldKeys {
  /** Arrow keys held, the most recently pressed last. */
  arrows: Direction[]
  fire: boolean
}

export function realtimeAction(keys: HeldKeys): PlayerAction {
  const move = keys.arrows.at(-1) ?? 'stop'
  return { move, fire: keys.fire }
}
