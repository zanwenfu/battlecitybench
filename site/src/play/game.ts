/**
 * One game in the page, turn by turn, as the Python runner's run_episode plays it (python/battle_city_bench/llm/run.py):
 * the engine (env/src/env.ts) runs here, the text each model reads and the reading of its answer come from the study's
 * Python (bcb_web.Game on Pyodide), and `ask` gets each answer from the model's provider.
 *
 * The engine is deterministic and doesn't depend on wall time, so animating a turn frame by frame for the screen gives
 * the same game as running it at once.
 */
import type { BattleCityEnv, Observation, PlayerAction, StepResult } from '../../../env/src/env'
import { freshEnv, resetEngineCounters } from '../engine'
import { pythonErrorLine, type PyGame } from './python'

/** What the study's player would send for one model this turn (bcb_web.Game.request). */
export interface ProviderRequest {
  slot: number
  /** The answer this is, counting from 1 (the turn). */
  turn: number
  body: Record<string, unknown>
  /** Headers the SDK would make of the request (an Anthropic beta); never a key. */
  headers: Record<string, string>
}

export interface ProviderAnswer {
  /** The provider's JSON answer, as received. */
  text: string
  latencyS: number
  retries: number
}

/** Gets one model's answer. Rejects with an Error whose message is safe to show and to log (it never holds a key). */
export type Ask = (request: ProviderRequest, signal: AbortSignal) => Promise<ProviderAnswer>

export interface TurnDone {
  turn: number
  /** The turn's log record (parsed). */
  record: Record<string, unknown>
  outcomes: string[]
  /** Estimated dollars so far, for the models with a known price. */
  spent: number
  done: boolean
  result: string | null
}

export interface GameHooks {
  /** Every log line, as written. */
  onLine?(line: string): void
  /** The models are being asked about this turn. */
  onAsk?(turn: number, prompts: string[]): void
  /** One model has answered (its decision as logged). */
  onAnswer?(slot: number, decision: Record<string, unknown>): void
  /** A turn has been played. */
  onTurn?(done: TurnDone): void
  /** After each frame of a turn: draw it. */
  onFrame?(env: BattleCityEnv): void
  /** Pacing between frames (the page waits for the screen); without it a turn runs at once. */
  nextFrame?(): Promise<void>
}

export class WebGame {
  readonly lines: string[] = []
  readonly env: BattleCityEnv = freshEnv()
  /** The game as it stands after the last turn (or at the start). */
  observation: Observation | null = null
  private stopping = false
  private controller: AbortController | null = null
  private turn = 0

  constructor(
    private readonly py: PyGame,
    private readonly ask: Ask,
    private readonly hooks: GameHooks = {},
  ) {}

  /** Stop the game: answers still on the way are dropped, and the log ends with the summary. */
  stop(): void {
    this.stopping = true
    this.controller?.abort()
  }

  get stopped(): boolean {
    return this.stopping
  }

  /** Play to the end. Resolves with the log's lines (config, turns, an error if any, summary). */
  async play(): Promise<string[]> {
    const started = performance.now()
    this.write(this.py.config_line())
    resetEngineCounters() // as a fresh engine process starts them, whatever the page did before
    const { observation } = this.env.reset(JSON.parse(this.py.reset_options()))
    this.observation = observation
    this.py.start(JSON.stringify(observation))
    for (;;) {
      if (this.stopping) {
        this.py.stop()
        break
      }
      const prompts = JSON.parse(this.py.ask()) as string[]
      this.turn += 1
      this.hooks.onAsk?.(this.turn, prompts)
      const controller = new AbortController()
      this.controller = controller
      // Both models are asked about the same state at the same time; the game waits for both, as in the runner.
      const settled = await Promise.allSettled(prompts.map((_, slot) => this.askOne(slot, controller.signal)))
      this.controller = null
      if (this.stopping) {
        this.py.stop()
        break
      }
      const failed = settled.findIndex((s) => s.status === 'rejected')
      if (failed >= 0) {
        const reason = (settled[failed] as PromiseRejectedResult).reason
        this.write(this.py.fail(failed, reason instanceof Error ? reason.message : String(reason)))
        break
      }
      const actions = JSON.parse(this.py.actions()) as PlayerAction[]
      const result = await this.playTurn(actions)
      this.observation = result.observation
      const after = JSON.parse(this.py.after(JSON.stringify(result))) as {
        line: string; done: boolean; result: string | null; outcomes: string[]; spent: number
      }
      this.write(after.line)
      this.hooks.onTurn?.({
        turn: this.turn, record: JSON.parse(after.line), outcomes: after.outcomes, spent: after.spent,
        done: after.done, result: after.result,
      })
      if (after.done) break
    }
    this.write(this.py.summary((performance.now() - started) / 1000))
    return this.lines
  }

  private async askOne(slot: number, signal: AbortSignal): Promise<void> {
    const { body, headers } = JSON.parse(this.py.request(slot)) as Pick<ProviderRequest, 'body' | 'headers'>
    const answer = await this.ask({ slot, turn: this.turn, body, headers }, signal)
    if (this.stopping) return
    let decision: string
    try {
      decision = this.py.answer(slot, answer.text, answer.latencyS, answer.retries)
    } catch (error) {
      // An answer the player code can't read at all (not the provider's JSON): the runner ends the game the same way.
      throw new Error(pythonErrorLine(error))
    }
    this.hooks.onAnswer?.(slot, JSON.parse(decision))
  }

  /** One turn of the engine, frame by frame (env.step does the same in one go). */
  private async playTurn(actions: PlayerAction[]): Promise<StepResult> {
    this.env.beginStep(actions)
    for (;;) {
      const finished = this.env.advance()
      this.hooks.onFrame?.(this.env)
      if (finished) break
      if (this.hooks.nextFrame != null) await this.hooks.nextFrame()
    }
    return this.env.finishStep()
  }

  private write(line: string): void {
    this.lines.push(line)
    this.hooks.onLine?.(line)
  }
}
