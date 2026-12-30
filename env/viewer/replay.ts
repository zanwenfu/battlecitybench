/**
 * Replaying a run log through the same BattleCityEnv that played it. The engine is deterministic,
 * so the replay is the game the model played; it is checked against the position and score the
 * run logged, after every turn (turn mode) or at every answer (real-time mode).
 *
 * Turn mode logs one action per turn. Real-time logs record each key change with the frame it
 * took effect ("input" records), plus "clock" records that say how far the game has run.
 * stateOf / sameState mirror python/battle_city_bench/llm/seats.py, and both replay classes mirror
 * python/battle_city_bench/llm/replay.py; keep them in step (docs/handoff.md §7).
 */
import type { ArenaOptions } from '../src/arena'
import { BattleCityEnv, type Observation, type Pilot, type PlayerAction, type StepResult } from '../src/env'
import { STATIC_SITE, fetchStaticLog } from './backend'

export interface RunConfig {
  mode?: 'turn' | 'realtime'
  provider?: string
  model: string
  stage: string
  seed: number
  players: Pilot[]
  decision_ticks: number
  max_seconds: number
  speed?: number
  while_thinking?: 'hold' | 'stop'
  /** Launcher series (games in a row): this game's place in it. */
  series?: { id: string; game: number; games: number }
  /** Present when P2 is a second model. */
  p2?: { provider?: string; model: string }
  /** A versus duel (env versus.ts). */
  versus?: boolean
  /** Versus: 'collect' for the power-up race, and what a hit does in it. */
  versus_game?: 'duel' | 'collect'
  collect_hit?: 'respawn' | 'freeze'
  /** Versus: the two sides exact mirror images where the engine is not (env versus.ts); absent in logs before 2026-11-03. */
  mirrored?: boolean
  /** Versus, with mirrored: a power-up both tanks touch at once goes to the tank on whose side it lies (env versus.ts);
   * absent in logs before 2026-11-04. */
  fair_pickups?: boolean
  /** The free-for-all and one against two (env arena.ts): up to 7 models, one per slot. */
  arena?: ArenaOptions
  arena_game?: 'free-for-all' | 'one-against-two'
  seats?: { slot: number; provider?: string | null; model: string }[]
  names?: (string | null)[]
  dry_run?: boolean
  /** The limited-bullets rule (prompt 1.2-ammo): the bullets the player had for the stage. */
  ammo?: number
  /** Prompt 1.2-ammo2: each answer fired at most one bullet. */
  fire_once?: boolean
  /** Standing still costs a life (prompt 1.2-still): the frames the tank could go without moving. */
  still_limit?: number
  /** Power-ups hurt (prompt 1.2-hurt). */
  powerups_hurt?: boolean
  /** Armor needs both tanks (the coordination control; search and script players only): the frames within which both
   * tanks' hits on an armor tank must land. */
  armor_pair?: number
  /** The eagle's wall open (the coordination control; search and script players only): the open sides. */
  eagle_open?: string[]
  /** The partial view (prompts 1.2-pv and 1.2-pv-talk; script players only; env partialview.ts): each tank sees enemies,
   * bullets and power-ups only within this many cells of its tank; 26 is the full view. */
  view_window?: number
}

/** The full view of the partial-view game: a window this many cells wide covers the whole map (prompt.FULL_VIEW_CELLS). */
export const FULL_VIEW_CELLS = 26

/** The rule the original game doesn't have that a classic game was played under (prompts 1.2-still and 1.2-hurt, the
 * coordination control's armor rule and open wall, and the partial view), in a few words for its title and the series
 * table; null for none of these. */
export function ruleLabel(
  config: Pick<RunConfig, 'still_limit' | 'powerups_hurt' | 'armor_pair' | 'eagle_open' | 'view_window'>,
): string | null {
  if (config.still_limit != null) return `standing still costs a life (${(config.still_limit / 60).toFixed(1)} s)`
  if (config.powerups_hurt === true) return 'power-ups hurt'
  if (config.armor_pair != null) return `armor needs both tanks (${(config.armor_pair / 60).toFixed(1)} s)`
  if (config.eagle_open != null) return `the eagle's wall open (${config.eagle_open.join(', ')})`
  if (config.view_window != null) {
    return config.view_window >= FULL_VIEW_CELLS
      ? 'partial-view rules, full view (each tank sees the whole map)'
      : `partial view (each tank sees ${config.view_window} cells around it)`
  }
  return null
}

export type FrameState = {
  tick: number
  p1: [number, number] | null
  score: number
  p2?: [number, number] | null
  p2_score?: number
  /** Arena games: every tank's position by slot, and every tank's kills. */
  tanks?: ([number, number] | null)[]
  kills?: number[]
}

export interface Decision {
  move: string | null
  fire: boolean | null
  plan: string
  error: string | null
  thinking: string | null
  latency_s: number
  model?: string | null
  usage?: Record<string, number>
  /** Drive only this many cells (logs from 2026-11-01 on); null or missing drives the whole order. */
  cells?: number | null
  /** With cells: turn this way when the drive ends (logs from 2026-11-01 evening on). */
  then_face?: string | null
}

/** Turn mode with two models: P2's half of a turn record. */
export interface TurnPart {
  prompt?: string
  action: PlayerAction
  outcome: string
  decision: Decision
  /** Estimated dollars for this answer; null when the price is unknown; absent in older logs. */
  cost_usd?: number | null
  /** Talk games: the message this tank sent its teammate with this answer. */
  message?: string | null
}

export interface TurnRecord {
  turn: number
  /** Real time: whose answer this is (0 = P1, 1 = P2). */
  player?: number
  /** Turn mode: the frame the turn started. Real time: the frame the answer arrived and took effect. */
  tick: number
  prompt?: string
  /** null in real time when the reply was unusable (the keys did not change). */
  action: PlayerAction | null
  outcome?: string
  /** Real time: the frame whose state the model was asked about. */
  asked_tick?: number
  outcome_of_previous_order?: string | null
  decision: Decision
  cost_usd?: number | null
  /** Talk games: the message P1 sent its teammate with this answer. */
  message?: string | null
  /** Turn mode with two models: both actions in slot order, and P2's decision. */
  actions?: PlayerAction[]
  p2?: TurnPart
  /** Turn mode: the state after the turn. */
  after?: FrameState
  /** Real time: the state when the answer arrived, before it took effect. */
  at?: FrameState
}

/** An arena turn: every player's action, and the state after it; `shown` is how many answers the log had by then. */
export interface StepRecord {
  turn: number
  tick: number
  actions: PlayerAction[]
  after: FrameState
  shown: number
}

export interface InputRecord {
  tick: number
  /** 0 = P1, 1 = P2; logs from before two-model play have no player and mean P1. */
  player?: number
  action: PlayerAction
  /** 'human': a key a person pressed on the play-it-yourself page (human-game.ts). */
  source: 'model' | 'release' | 'human'
  turn: number | null
}

export interface Summary {
  result: string | null
  score: number
  turns: number
  api_error: string | null
  end_tick?: number
  game_seconds?: number
  total_cost_usd?: number | null
  /** Versus duels: whether each player's eagle was hit. */
  eagles?: { p1: boolean; p2: boolean }
  /** The power-up race: power-ups each player took. */
  collected?: [number, number]
  /** Arena games: each tank's kills, deaths and place; one against two: which team won (null for a draw). */
  seats?: { slot: number; team: number; kills_total: number; deaths_total: number; place: number; spare_lives: number }[]
  winning_team?: number | null
}

/** While following a live real-time run, stay this far behind it so playback does not stutter between polls. */
const LIVE_BUFFER_S = 1.5
/** In real time, refresh the observation (score, lives) at least this often while replaying. */
const MAX_CHUNK_TICKS = 30

/** A run log read as it grows; a partly written last line waits until the rest arrives. */
export class RunLog {
  config: RunConfig | null = null
  turns: TurnRecord[] = []
  inputs: InputRecord[] = []
  steps: StepRecord[] = []
  summary: Summary | null = null
  /** Real time: the game is known to have reached this frame with no key change still unlogged before it. */
  knownTick = 0
  /** The public site: there is no such game, so it is not asked for again. */
  missing = false
  private offset = 0
  private partial = ''
  /** The read in progress. Two reads from the same offset would both add the same records. */
  private reading: Promise<boolean> | null = null

  constructor(readonly name: string) {}

  /**
   * Read what was added since the last poll. Returns false when the log doesn't exist (yet).
   * A call while a read is still in progress waits for that read instead of starting another.
   */
  poll(): Promise<boolean> {
    this.reading ??= this.read().finally(() => {
      this.reading = null
    })
    return this.reading
  }

  private async read(): Promise<boolean> {
    let text: string
    if (STATIC_SITE) {
      // The public site: the whole log at once, read only the first time.
      if (this.offset > 0) return true
      const whole = this.missing ? null : await fetchStaticLog(this.name)
      if (whole == null) {
        this.missing = true
        return false
      }
      this.offset = whole.length
      text = whole.endsWith('\n') ? whole : `${whole}\n`
    } else {
      const response = await fetch(`/api/runs/${encodeURIComponent(this.name)}?from=${this.offset}`)
      if (response.status === 404) return false
      if (!response.ok) throw new Error(`could not read ${this.name} (${response.status})`)
      this.offset = Number(response.headers.get('x-next-offset') ?? this.offset)
      text = await response.text()
    }
    const lines = (this.partial + text).split('\n')
    this.partial = lines.pop() ?? ''
    for (const line of lines) {
      if (line.trim() === '') continue
      const record = JSON.parse(line)
      if (record.type === 'config') this.config = record
      else if (record.type === 'turn') this.turns.push(record)
      else if (record.type === 'input') this.inputs.push(record)
      else if (record.type === 'step') this.steps.push({ ...record, shown: this.turns.length })
      else if (record.type === 'summary') this.summary = record
      // An input at frame t is known to last through frame t + 1; anything else stamps the frame it was written at.
      if (typeof record.tick === 'number') {
        this.knownTick = Math.max(this.knownTick, record.type === 'input' ? record.tick + 1 : record.tick)
      }
      if (record.type === 'summary' && typeof record.end_tick === 'number') this.knownTick = record.end_tick
    }
    return true
  }
}

function position(observation: Observation, slot: number): [number, number] | null {
  const tank = observation.tanks.find((t) => t.player === slot)
  return tank == null ? null : [tank.x, tank.y]
}

/** The checkpoint the runner logs (python seats.state_of). */
export function stateOf(observation: Observation): FrameState {
  const state: FrameState = { tick: observation.tick, p1: position(observation, 0), score: observation.players[0].score }
  if (observation.players.length === 2) {
    state.p2 = position(observation, 1)
    state.p2_score = observation.players[1].score
  }
  if (observation.arena != null) {
    state.tanks = observation.players.map((_, slot) => position(observation, slot))
    state.kills = observation.arena.kills.map((row) => row.reduce((a, b) => a + b, 0))
  }
  return state
}

/** Compare only what the log recorded, so logs written before P2 was checked still verify. */
export function sameState(expected: FrameState, actual: FrameState): boolean {
  return Object.entries(expected).every(
    ([key, value]) => JSON.stringify(actual[key as keyof FrameState]) === JSON.stringify(value),
  )
}

function describeState(state: FrameState): string {
  const p2 = state.p2 !== undefined ? `, P2 at ${JSON.stringify(state.p2)}, P2 score ${state.p2_score}` : ''
  const tanks = state.tanks !== undefined ? `, tanks at ${JSON.stringify(state.tanks)}, kills ${JSON.stringify(state.kills)}` : ''
  return `tick ${state.tick}, P1 at ${JSON.stringify(state.p1)}, score ${state.score}${p2}${tanks}`
}

/** What the viewer needs from either kind of replay. */
export interface Playback {
  readonly env: BattleCityEnv
  readonly observation: Observation
  readonly done: boolean
  readonly mismatch: string | null
  readonly waiting: boolean
  /** How many of the log's turn records the replay has reached: those are the moves on screen so far. */
  readonly shownTurns: number
  /** Run one frame. Returns false when there is nothing to play yet. */
  tick(): boolean
}

/** Replays a turn-mode log's actions through the environment, one tick at a time. */
export class Replay implements Playback {
  readonly env = new BattleCityEnv()
  observation: Observation
  next = 0
  done = false
  mismatch: string | null = null
  private stepping = false
  private readonly arena: boolean

  constructor(
    readonly log: RunLog,
    config: RunConfig,
  ) {
    // The same options the runner passed to reset(), so the replay starts from the same game.
    this.observation = this.env.reset({
      stage: config.stage,
      seed: config.seed,
      players: config.players,
      ticksPerStep: config.decision_ticks,
      maxTicks: Math.trunc(config.max_seconds * 60),
      text: false,
      versus: config.versus ?? false,
      versusGame: config.versus_game ?? 'duel',
      collectHit: config.collect_hit ?? 'respawn',
      mirrored: config.mirrored ?? false,
      fairPickups: config.fair_pickups ?? false,
      ...(config.arena != null ? { arena: { ...config.arena, views: false } } : {}),
      ...(config.ammo != null ? { ammo: config.ammo } : {}),
      ...(config.fire_once === true ? { fireOnce: true } : {}),
      ...(config.still_limit != null ? { stillLimit: config.still_limit } : {}),
      ...(config.powerups_hurt === true ? { powerUpsHurt: true } : {}),
      ...(config.armor_pair != null ? { armorPair: config.armor_pair } : {}),
      ...(config.eagle_open != null ? { eagleOpen: config.eagle_open } : {}),
      // The window does not change the game; passing it gives the observation each tank's view (its window, drawn).
      ...(config.view_window != null ? { viewWindow: config.view_window } : {}),
    }).observation
    this.arena = config.arena != null
  }

  /** What the replay steps through: the log's turns, or in an arena game its steps (a turn record there is one player's). */
  private get script(): (TurnRecord | StepRecord)[] {
    return this.arena ? this.log.steps : this.log.turns
  }

  /** How many turns the log has so far. */
  get total(): number {
    return this.script.length
  }

  get waiting(): boolean {
    return !this.done && !this.stepping && this.next >= this.total
  }

  get shownTurns(): number {
    const reached = this.stepping ? this.next + 1 : this.next
    return this.arena ? (this.log.steps[reached - 1]?.shown ?? 0) : reached
  }

  /** The turn on screen: the one being played, or the last one finished while waiting. */
  get current(): TurnRecord | StepRecord | undefined {
    return this.script[this.stepping ? this.next : this.next - 1]
  }

  /** Run one tick of the current turn. Returns false when there is nothing to play yet. */
  tick(): boolean {
    if (this.done || this.mismatch != null) return false
    if (!this.stepping) {
      const turn = this.script[this.next]
      if (turn == null) return false
      this.env.beginStep(turn.actions ?? [(turn as TurnRecord).action])
      this.stepping = true
    }
    if (this.env.advance()) {
      const result = this.env.finishStep()
      this.check(result, this.script[this.next])
      this.observation = result.observation
      this.stepping = false
      this.next += 1
      this.done = result.terminated || result.truncated
    }
    return true
  }

  private check(result: StepResult, turn: TurnRecord | StepRecord): void {
    if (turn.after == null) return
    const actual = stateOf(result.observation)
    if (!sameState(turn.after, actual)) {
      this.mismatch = `turn ${turn.turn}: the log says ${describeState(turn.after)}; the replay has ${describeState(actual)}`
    }
  }
}

/**
 * Replays a real-time log: the game runs frame by frame with the keys held, and each logged key
 * change is applied at the frame it took effect in the run. At each answer the state is checked
 * against the log.
 */
export class RealtimeReplay implements Playback {
  readonly env = new BattleCityEnv()
  observation: Observation
  done = false
  mismatch: string | null = null
  /** The frame on screen, also mid-step. */
  frame: number
  /** By player slot: the latest answer that has arrived by the frame on screen, and the keys held. */
  shown: (TurnRecord | undefined)[] = []
  keys: (InputRecord | undefined)[] = []
  checked = 0
  /** Player slots that take actions, in the order step() expects them. */
  private readonly agentSlots: number[]
  private stepping = false
  private nextInput = 0
  private nextTurn = 0

  constructor(
    readonly log: RunLog,
    readonly config: RunConfig,
  ) {
    this.observation = this.env.reset({
      stage: config.stage,
      seed: config.seed,
      players: config.players,
      ticksPerStep: 1,
      maxTicks: Math.trunc(config.max_seconds * 60),
      text: false,
      versus: config.versus ?? false,
      versusGame: config.versus_game ?? 'duel',
      collectHit: config.collect_hit ?? 'respawn',
      mirrored: config.mirrored ?? false,
      fairPickups: config.fair_pickups ?? false,
      ...(config.arena != null ? { arena: { ...config.arena, views: false } } : {}),
      ...(config.ammo != null ? { ammo: config.ammo } : {}),
      ...(config.fire_once === true ? { fireOnce: true } : {}),
      ...(config.still_limit != null ? { stillLimit: config.still_limit } : {}),
      ...(config.powerups_hurt === true ? { powerUpsHurt: true } : {}),
      ...(config.armor_pair != null ? { armorPair: config.armor_pair } : {}),
      ...(config.eagle_open != null ? { eagleOpen: config.eagle_open } : {}),
      // The window does not change the game; passing it gives the observation each tank's view (its window, drawn).
      ...(config.view_window != null ? { viewWindow: config.view_window } : {}),
    }).observation
    this.frame = this.observation.tick
    this.agentSlots = config.players.flatMap((pilot, slot) => (pilot === 'agent' ? [slot] : []))
  }

  /** How far the replay may run now: the whole run once it has ended, else a little behind the live game. */
  private get limit(): number {
    if (this.log.summary != null) return this.log.knownTick
    return this.log.knownTick - Math.round(LIVE_BUFFER_S * 60 * (this.config.speed ?? 1))
  }

  get waiting(): boolean {
    return !this.done && !this.stepping && this.observation.tick >= this.limit
  }

  get shownTurns(): number {
    return this.nextTurn
  }

  tick(): boolean {
    if (this.done || this.mismatch != null) return false
    if (!this.stepping) {
      const now = this.observation.tick
      if (this.log.summary != null && now >= this.log.knownTick) {
        this.done = true
        return false
      }
      if (now >= this.limit) return false
      // Answers that arrived at this frame: check the state the run logged for them.
      while (this.nextTurn < this.log.turns.length && this.log.turns[this.nextTurn].tick <= now) {
        const turn = this.log.turns[this.nextTurn++]
        this.shown[turn.player ?? 0] = turn
        if (turn.at != null && turn.tick === now) {
          const actual = stateOf(this.observation)
          if (!sameState(turn.at, actual)) {
            const who = this.config.p2 != null ? `P${(turn.player ?? 0) + 1}'s ` : ''
            this.mismatch = `${who}answer ${turn.turn}: the log says ${describeState(turn.at)}; the replay has ${describeState(actual)}`
            return false
          }
          this.checked += 1
        }
      }
      const input = this.log.inputs[this.nextInput]
      if (input != null && input.tick === now) {
        // Key changes at this frame, possibly from both players: applied together, as in the run.
        const changes = new Map<number, PlayerAction>()
        while (this.log.inputs[this.nextInput]?.tick === now) {
          const change = this.log.inputs[this.nextInput++]
          changes.set(change.player ?? 0, change.action)
          this.keys[change.player ?? 0] = change
        }
        this.env.beginStep(this.agentSlots.map((slot) => changes.get(slot) ?? null), 1)
      } else {
        // Keep the keys until the next logged event, the edge of what is known, or a refresh.
        const until = Math.min(
          input?.tick ?? Infinity,
          this.log.turns[this.nextTurn]?.tick ?? Infinity,
          this.limit,
          now + MAX_CHUNK_TICKS,
        )
        this.env.beginStep(this.agentSlots.map(() => null), until - now)
      }
      this.stepping = true
    }
    this.frame += 1
    if (this.env.advance()) {
      const result = this.env.finishStep()
      this.observation = result.observation
      this.frame = result.observation.tick
      this.stepping = false
      this.done = result.terminated || result.truncated
    }
    return true
  }
}
