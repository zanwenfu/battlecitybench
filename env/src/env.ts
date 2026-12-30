import type BattleScene from '../../battle-city/src/engine/BattleScene'
import { STEP_MS } from '../../battle-city/src/engine/Game'
import GameSession, { type PlayerConfig } from '../../battle-city/src/engine/GameSession'
import { PLAYER_SPAWN_POS } from '../../battle-city/src/engine/constants'
import { resetBulletIds } from '../../battle-city/src/engine/entities/Bullet'
import { resetTankIds } from '../../battle-city/src/engine/entities/Tank'
import { seededRandom } from '../../battle-city/src/engine/random'
import type {
  BulletSnapshot,
  SceneSnapshot,
  SessionSnapshot,
  TankSnapshot,
} from '../../battle-city/src/engine/snapshot'
import { textView } from '../../battle-city/src/engine/textView'
import type {
  Direction,
  RawStageConfig,
  TankColor,
  TankLevel,
} from '../../battle-city/src/engine/types'
import { getDirectionInfo } from '../../battle-city/src/engine/physics/geometry'
import { bulletLimit, moveSpeed } from '../../battle-city/src/engine/values'
import InputManager from '../../battle-city/src/input/InputManager'
import type { PlayerControl } from '../../battle-city/src/input/bindings'
import { BIG_EXPLOSION_DURATION } from '../../battle-city/src/engine/entities/Explosion'
import { FLICKER_DURATION } from '../../battle-city/src/engine/entities/Flicker'
import {
  aimsAtSpawn,
  driveViews,
  enemyAim,
  pickupRoutes,
  eagleWallDamaged,
  guardPosts,
  playerSight,
  shotSpots,
  spawnSight,
  threatsTo,
  type AimView,
  type DriveView,
  type LaneView,
  type PickupRoute,
  type GuardPost,
  type ShotSpot,
  type SpawnAim,
  type Threat,
} from './perception'
import { findStage, STAGES } from './stages'
import {
  applyVersusRules,
  COLLECT_PAIR_MS,
  collectedCounts,
  collectResult,
  type CollectHit,
  updateCollectPowerUps,
  type VersusGame,
  hitTopEagle,
  TOP_EAGLE,
  turnTerrain,
  updateVersusPowerUps,
  VERSUS_SPAWNS,
  versusResult,
} from './versus'
import { versusView, type BaseRoute, type BaseShot, type WaitingSpot } from './versus-view'
import { applyArenaRules, arenaResult, arenaView, type ArenaOptions, type ArenaResult, type ArenaState } from './arena'
import { applyClassicRules, type ClassicRules, type ClassicRuleState } from './rules'
import { applyArmorPair } from './armorpair'
import { eagleSides, openEagleWall, type EagleSide } from './eagleopen'
import { recordKills, windowView, type KillRecord, type ViewInfo } from './partialview'

export const ENV_VERSION = '0.1.0'

/** Who drives a player tank: the caller of step(), or the game's built-in TeammateBrain. */
export type Pilot = 'agent' | 'autopilot'

export type Move = Direction | 'stop'

/** One player's controls for a whole step, applied like held keys. */
export interface PlayerAction {
  /** Held direction. Facing another way turns first (one tick), then drives forward. Default 'stop'. */
  move?: Move
  /** Hold the fire key. Default false. */
  fire?: boolean
  /**
   * With move 'stop': turn to face this direction without driving; the key is tapped for one tick,
   * then released, and firing in the same step shoots the new way. With a direction in `move` and a
   * `distance`: turn to face this way once the drive ends (the distance is reached, or the tank is
   * blocked), and only then fire, so the bullet isn't spent on the way. Ignored otherwise.
   */
  face?: Direction
  /**
   * With a direction in `move`: drive only this many px, measured along that direction from where the
   * tank is when the action is applied (or where it reappears), then let go of the key; the tank
   * stays facing that way. It stops within half a tick's travel of the point (ice still slides).
   * The goal lasts until it is reached or another action replaces it, also across null actions.
   */
  distance?: number
}

/** A drive of a set distance (PlayerAction.distance), optionally ending in a turn (PlayerAction.face). */
interface DriveGoal {
  direction: Direction
  distance: number
  /** The tank the target was measured for; a new tank (after reappearing) measures again. */
  tankId: number | null
  target: number
  face: Direction | null
  fire: boolean
  /** For a goal ending in a turn: the tank's coordinate before the last tick, and ticks it hasn't moved. */
  last: number | null
  stuck: number
}

export interface ResetOptions {
  /** Built-in stage name ('1'–'35') or a custom stage in the battle-city JSON format. Default '1'. */
  stage?: string | number | RawStageConfig
  /** Seed for every random decision in the game. Default 0. */
  seed?: number
  /** One entry per player slot (P1, P2). Default ['agent']. */
  players?: Pilot[]
  /** Game ticks (1/60 s each) advanced per step() call. Default 4. */
  ticksPerStep?: number
  /** End the episode as truncated after this many battle ticks. Default 36,000 (10 minutes). */
  maxTicks?: number
  /** Include the 26×26 text view in observations. Default true. */
  text?: boolean
  /** Arena mode (arena.ts): 2 to 7 agents and no enemy tanks, for the free-for-all and one against two. */
  arena?: ArenaOptions
  /**
   * The limited-bullets rule: each agent player gets this many bullets for the whole game and can't fire once they're
   * spent. A bullet is spent when it's fired, whatever it hits. The game ends (result 'ammo') once every agent player's
   * bullets are spent and none is still flying, unless it was won or lost first. Off when absent. Not with versus or arena.
   */
  ammo?: number
  /**
   * With the limited-bullets rule: each action fires at most one bullet, at the first moment its gun can fire; the fire
   * key is let go after that shot until the next action. Default false: an action's fire keeps firing whenever the gun
   * can, as a held key does in the original game.
   */
  fireOnce?: boolean
  /**
   * Standing still costs a life (rules.ts): a player tank that hasn't moved for this many frames in a row is destroyed,
   * even with a shield. Only driving or sliding counts as moving; turning on the spot and pressing toward something
   * that blocks the tank don't. Each player's `stillFrames` is in the observation. Off when absent. Classic game only,
   * every player an agent.
   */
  stillLimit?: number
  /**
   * Power-ups hurt (rules.ts): a power-up that touches a player tank destroys it, even with a shield, and gives nothing
   * (no points, no effect); the power-up is gone. The power-up routes (`pickups`) are left out of the observation.
   * Default false. Classic game only, every player an agent.
   */
  powerUpsHurt?: boolean
  /**
   * Armor needs both tanks (armorpair.ts; the coordination control, 18 Nov 2026): an enemy armor tank is destroyed only
   * when both player tanks hit it within this many frames of each other; a lone hit does no damage. Off when absent.
   * Classic game only, two agent players. The observation's `armorPair` gives the frames.
   */
  armorPair?: number
  /**
   * The eagle's wall open (eagleopen.ts; the coordination control, 18 Nov 2026): the wall next to the eagle has no brick
   * or steel on these sides ('top', 'left', 'right') for the whole game; the shovel leaves them open. Off when absent.
   * Classic game only. The observation's `eagleOpen` lists the sides.
   */
  eagleOpen?: string[]
  /**
   * The partial view (partialview.ts; the A3a positive control, 7 Dec 2026): each player tank sees enemy tanks, bullets and
   * power-ups only within this many cells of its tank on each side. The observation then carries `viewWindow` and no
   * per-tank hints; `views` holds one view per player, each with its hints recomputed from what that tank sees; and each
   * step's info lists the enemies destroyed (`killed`). 26 covers the whole map from anywhere. Off when absent. Classic
   * game only, every player an agent.
   */
  viewWindow?: number
  /** Versus mode (versus.ts): two agents and no enemy tanks on the stage's map, made the same from both sides; each
   * defends its own eagle. Needs players ['agent', 'agent']. Default false. */
  versus?: boolean
  /** Versus mode: 'duel' (each defends its own eagle; the default) or 'collect' (no eagles: the most power-ups in the
   * time limit wins; see versus.ts). */
  versusGame?: VersusGame
  /** The collect game: a hit sends the other player back to its start ('respawn', the default) or freezes it. */
  collectHit?: CollectHit
  /** The duel: add each tank's baseRoute to the views (prompt versus-3). Off by default: it takes several route
   * searches per observation. */
  baseRoutes?: boolean
  /** The duel: with each line and spot to the other tank's base, how long until a bullet hits it, the shots played
   * out by the engine's rules (versus-view.ts shootTicks); spots and routes ordered by it (prompt versus-4). */
  hitTimes?: boolean
  /** Versus: the two sides exact mirror images where the engine is not (bullets, terrain and eagle hits, turn snaps and
   * ice; versus.ts applyVersusRules). Off by default, as games logged before 2026-11-03 were played; the Python runner
   * turns it on for new games and logs it. */
  mirrored?: boolean
  /** Versus, with `mirrored`: a power-up both tanks touch in the same frame goes to the tank on whose side of the map
   * it lies (the engine gives it to P1; versus.ts applyVersusRules). Off by default, as games logged before 2026-11-04
   * were played; the Python runner turns it on for new games and logs it. */
  fairPickups?: boolean
}

export interface TankObservation extends TankSnapshot {
  /** Player slot (0 = P1, 1 = P2) for player tanks; null for enemies. */
  player: number | null
  /** Milliseconds until the gun is reloaded. */
  cooldown: number
  /** The gun is reloaded and the tank is under its bullet limit. */
  fireReady: boolean
  /** The tank's position changed during the last tick (driving or sliding); false when blocked or standing. */
  moving: boolean
  /** Player tanks: what a bullet would hit first if fired facing each direction. */
  sight?: Record<Direction, LaneView>
  /** Player tanks: enemy bullets on course to hit this tank if it stays put, nearest first. */
  threats?: Threat[]
  /** Player tanks: per enemy, the quickest spot one straight drive away with a clear shot at it. */
  shots?: ShotSpot[]
  /** Player tanks: per power-up, the quickest route of one or two straight drives that takes it. */
  pickups?: PickupRoute[]
  /** Players: a guard post per side of the eagle, with the route there (see perception guardPosts); empty while
   * the eagle's wall is whole. */
  guards?: GuardPost[]
  /** Player tanks: per direction, how far the tank can drive and the close enemy lines of fire it would enter. */
  drives?: Record<Direction, DriveView>
  /** Versus views only: the quickest spots (one drive and a turn) from which this tank's bullet reaches the
   * other player's base, each further one with fewer brick layers in the way. */
  baseShots?: BaseShot[]
  /** Versus duel views only: the quickest route of any number of drives (through brick, never firing toward its own
   * base) to a spot from which this tank's bullets reach the other base; null when none (versus-view.ts baseRoute). */
  baseRoute?: BaseRoute | null
  /** The race's views only: pickups as if the tank were back at its start (where a hit sends it), facing its start way. */
  pickupsFromStart?: PickupRoute[]
  /** The race's views, the reader's tank, when no power-up on the map is its to take first: where to wait for the next
   * pair (versus-view.ts waitingSpot); null when there is no such spot. */
  waiting?: WaitingSpot | null
  /**
   * Enemies: what their bullet would hit first in the direction they face (other enemies don't block
   * it). When that is a player tank, `dodges` gives that player's sideways moves out of the line.
   */
  aim?: AimView
}

export interface BulletObservation extends BulletSnapshot {
  // In a partial view (partialview.ts) `tankId` is null when the shooter is an enemy out of that view.
  /** Pixels per millisecond (multiply by 1000/60 for pixels per tick). */
  speed: number
  /** Versus views only: whose bullet it is (0 = the reader's, 1 = the opponent's), even after its tank is gone. */
  owner?: number
}

export interface PlayerObservation {
  pilot: Pilot
  lives: number
  score: number
  state: SceneSnapshot['slots'][number]['state']
  tankId: number | null
  /** Kills so far this episode, by enemy type. Grenade kills count, as in the game's results screen. */
  kills: Record<TankLevel, number>
  /** The limited-bullets rule only: bullets this player has left (agent slots). */
  bulletsLeft?: number
  /** Standing still costs a life (stillLimit) only: frames in a row this player's tank hasn't moved; 0 while it has none
   * on the field. The tank is destroyed in the frame this reaches the limit. */
  stillFrames?: number
  /**
   * While the player has no tank on the field: where it will reappear, in how many ms (null when it
   * won't), what a bullet fired from there would hit, and enemies aimed at that spot.
   */
  spawn?: {
    x: number
    y: number
    reappearIn: number | null
    sight: Record<Direction, LaneView>
    aimedBy: SpawnAim[]
  }
}

export interface Observation {
  stage: string
  /** Battle ticks since the stage began (1 tick = 1/60 s). */
  tick: number
  status: SceneSnapshot['status']
  loseReason: SceneSnapshot['loseReason']
  /** Enemies that haven't entered the field yet. */
  remainingBots: number
  /** Their types, in the order they will enter (the stage's fixed order). */
  nextBots: TankLevel[]
  /** A timer power-up is freezing every enemy. */
  botsFrozen: boolean
  players: PlayerObservation[]
  tanks: TankObservation[]
  bullets: BulletObservation[]
  powerUps: SceneSnapshot['powerUps']
  /** Tanks still in their spawn animation. */
  spawning: SceneSnapshot['spawning']
  eagle: SceneSnapshot['eagle']
  /** Versus mode only: P2's eagle at the top (P1's is `eagle`). In a view, the opponent's base (the reader's is `eagle`). */
  topEagle?: { x: number; y: number; broken: boolean }
  /** The collect game only: power-ups each player has taken (in a view: [the reader's, the opponent's]). */
  collected?: number[]
  /** The collect game only: game ms until the next pair of power-ups appears. */
  nextPair?: number
  /** Arena mode only: the score so far. kills[a][b] is how many times player a destroyed player b. In a view, `viewer`
   * is the player reading it. */
  arena?: { teams: number[]; kills: number[][]; deaths: number[]; freezes: number[]; lives: number[]; viewer?: number }
  /** Versus mode only: what each player is shown (versus-view.ts): [P1's view, P2's view, turned 180 degrees]. In a
   * view, player 0 is the reader, and the hints are worked out against the opponent. Arena mode: one view per player
   * (arena.ts). The partial view: one view per player slot (partialview.ts windowView), each with a `view` field. */
  views?: Observation[]
  /** The partial view only: the window's reach in cells (ResetOptions.viewWindow), on the observation and its views. */
  viewWindow?: number
  /** The partial view only, in a player's view: its window, the global counts of enemies, and the enemies created so far. */
  view?: ViewInfo
  /** Standing still costs a life only: the frames a player tank may go without moving (ResetOptions.stillLimit). */
  stillLimit?: number
  /** Power-ups hurt only: true (ResetOptions.powerUpsHurt). */
  powerUpsHurt?: boolean
  /** Armor needs both tanks only: the frames within which both tanks' hits must land (ResetOptions.armorPair). */
  armorPair?: number
  /** Armor needs both tanks only: each player's armor tanks destroyed by a pair of hits (the grenade's not counted). */
  armorPairKills?: number[]
  /** The eagle's wall open only: its open sides (ResetOptions.eagleOpen). */
  eagleOpen?: string[]
  /** 52 rows × 52 chars at 4-px detail: # brick, @ steel, ~ water, : ice, % forest, . empty. */
  terrain: string[]
  /** The game's own text view: a header plus the field as 26×26 cells. Omitted when text is false. */
  text?: string
}

/** Versus mode ends as 'p1' or 'p2' (the winner), 'draw' (both lost in the same tick) or 'timeout' (a draw too). The
 * collect game ends at the time limit as 'p1', 'p2' or 'draw', by the power-ups taken. */
/** The limited-bullets rule ends a game as 'ammo' once every agent player's bullets are spent and none is still flying. */
export type Result = 'won' | 'eagle' | 'dead' | 'timeout' | 'ammo' | 'p1' | 'p2' | 'draw' | ArenaResult

export interface PlayerEvents {
  /** Score gained this step. */
  score: number
  /** Enemies destroyed this step, by type. */
  kills: Record<TankLevel, number>
  /** Times this player's tank was destroyed this step. */
  deaths: number
  /** Bullets this player fired this step, including ones that hit something before the step ended. */
  shots: number
  /** Standing still costs a life only: of `deaths`, the times its tank was destroyed for standing still. */
  stillDeaths?: number
  /** Power-ups hurt only: of `deaths`, the times its tank was destroyed by touching a power-up. */
  pickupDeaths?: number
}

export interface StepInfo {
  /** Ticks actually advanced; fewer than ticksPerStep when the episode ended mid-step. */
  ticks: number
  /** Per player slot, in the same order as observation.players. */
  events: PlayerEvents[]
  /** How the episode ended, or null while it's still running. */
  result: Result | null
  /** The partial view only: the enemies destroyed during the step, in the order they went (partialview.ts recordKills). */
  killed?: KillRecord[]
}

export interface StepResult {
  observation: Observation
  /** Score gained this step by agent-controlled players. */
  reward: number
  /** The stage was won or lost. */
  terminated: boolean
  /** maxTicks was reached first. */
  truncated: boolean
  info: StepInfo
}

const DEFAULT_TICKS_PER_STEP = 4
const DEFAULT_MAX_TICKS = 36_000
/** The stage curtain and spawn animation take about 150 ticks; this only guards against a stuck reset. */
const MAX_RESET_TICKS = 2_000
const COLORS: TankColor[] = ['yellow', 'green', 'silver', 'red']
const SPAWNS = [PLAYER_SPAWN_POS.player1, PLAYER_SPAWN_POS.player2]
const DIRECTIONS: Direction[] = ['up', 'down', 'left', 'right']
const MOVES: Move[] = [...DIRECTIONS, 'stop']

/** Key codes no real keyboard produces, so agent input can't collide with a human's. */
function agentControl(index: number): PlayerControl {
  const prefix = `Agent${index + 1}`
  return {
    up: `${prefix}Up`,
    down: `${prefix}Down`,
    left: `${prefix}Left`,
    right: `${prefix}Right`,
    fire: `${prefix}Fire`,
  }
}

function resolveStage(stage: ResetOptions['stage']): RawStageConfig {
  if (stage == null) return STAGES[0]
  if (typeof stage === 'object') return stage
  const found = findStage(String(stage))
  if (found == null) {
    throw new Error(`unknown stage ${JSON.stringify(stage)}; built-in stages are '1'–'${STAGES.length}'`)
  }
  return found
}

function positiveInteger(value: unknown, name: string): number {
  if (typeof value !== 'number' || !Number.isInteger(value) || value < 1) {
    throw new Error(`${name} must be a positive integer, got ${JSON.stringify(value)}`)
  }
  return value
}

function emptyKills(): Record<TankLevel, number> {
  return { basic: 0, fast: 0, power: 0, armor: 0 }
}

const round = (v: number): number => Math.round(v * 1000) / 1000

/**
 * One Battle City episode (a single stage), advanced only when step() is called.
 * Runs the vendored engine in-process; the game waits for the agent, so there is no real-time pressure.
 * Tank and bullet ids are module-wide counters, so keep one environment per process.
 */
export class BattleCityEnv {
  private session: GameSession | null = null
  private input = new InputManager()
  private pilots: Pilot[] = []
  private ticksPerStep = DEFAULT_TICKS_PER_STEP
  private maxTicks = DEFAULT_MAX_TICKS
  private withText = true
  private result: Result | null = null
  private versus = false
  private versusGame: VersusGame = 'duel'
  private collectHit: CollectHit = 'respawn'
  private baseRoutes = false
  private hitTimes = false
  private mirrored = false
  private fairPickups = false
  /** Arena mode: its options and its running state. */
  private arena: ArenaOptions | null = null
  private arenaState: ArenaState | null = null
  /** Versus mode: a bullet has hit P2's eagle. */
  private topEagleHit = false
  /** Versus mode: the power-up pairs' own randomness, and the game time (ms) the last pair was due. */
  private versusRandom: () => number = Math.random
  private lastPairAt = 0
  /** Versus mode, the limited-bullets rule and the partial view: the player slot of every player tank id seen, so a
   * bullet keeps its owner after its tank is gone. */
  private owners = new Map<number, number>()
  /** Player slots that asked to turn in place this step, with the direction to tap. */
  private faceTaps = new Map<number, Direction>()
  /** Player slots driving a set distance: the direction, and the target coordinate once known. */
  private driveGoals = new Map<number, DriveGoal>()
  /** Turns started by a drive goal that ended mid-step: keys to let go of after the next tick. */
  private lateTaps = new Map<number, Direction>()
  /** Tanks whose position changed during the last tick: what a viewer sees moving. */
  private moved = new Set<number>()
  /** Battle time (ms) each player slot was last destroyed, for the reappear countdown. */
  private diedAt: (number | null)[] = []
  /** The limited-bullets rule: bullets each player slot has left; null when the rule is off. */
  private ammo: number[] | null = null
  /** The limited-bullets rule's one bullet an action (fireOnce), and which player slots have fired since their last action. */
  private fireOnce = false
  private firedThisAction: boolean[] = []
  /** Standing still costs a life and power-ups hurt (rules.ts): the options, and the state the scene's hook keeps. */
  private classicRules: ClassicRules = { stillLimit: null, powerUpsHurt: false }
  private ruleState: ClassicRuleState | null = null
  private armorPair: number | null = null
  private eagleOpen: EagleSide[] | null = null
  /** The partial view: the window's reach in cells, or null when off; and the ids of the enemies created so far, in order. */
  private viewWindow: number | null = null
  private entered: number[] = []
  private enteredIds = new Set<number>()
  /** The step between beginStep() and finishStep(). */
  private pending: {
    agents: number[]
    before: { score: number; kills: Record<TankLevel, number> }[]
    /** The rules' death counts when the step began (rules.ts), per player slot. */
    ruleDeaths: { still: number; pickup: number }[]
    deaths: number[]
    shots: number[]
    alive: boolean[]
    ticks: number
    /** Ticks this step runs: ticksPerStep unless the caller asked for another length. */
    limit: number
  } | null = null

  reset(options: ResetOptions = {}): { observation: Observation; info: { stage: string } } {
    const pilots = options.players ?? ['agent']
    this.arena = options.arena ?? null
    this.arenaState = null
    if (this.arena != null) {
      const { teams, eagles, starts } = this.arena
      if (options.versus) throw new Error('arena and versus are different modes')
      if (!Array.isArray(pilots) || pilots.length < 2 || pilots.length > 7 || pilots.some((p) => p !== 'agent')) {
        throw new Error('arena mode needs 2 to 7 players, all "agent"')
      }
      if (!Array.isArray(teams) || teams.length !== pilots.length) throw new Error('arena.teams needs one team per player')
      if (starts === 'sides' && teams.some((t) => t !== 0 && t !== 1)) throw new Error('arena starts "sides" needs teams 0 and 1')
      if (eagles && starts !== 'sides') throw new Error('arena eagles need starts "sides"')
    } else if (!Array.isArray(pilots) || pilots.length < 1 || pilots.length > 2) {
      throw new Error('players must list 1 or 2 pilots, e.g. ["agent"] or ["agent", "autopilot"]')
    }
    for (const pilot of pilots) {
      if (pilot !== 'agent' && pilot !== 'autopilot') {
        throw new Error(`unknown pilot ${JSON.stringify(pilot)}; use "agent" or "autopilot"`)
      }
    }
    const seed = options.seed ?? 0
    if (!Number.isInteger(seed)) throw new Error(`seed must be an integer, got ${JSON.stringify(seed)}`)
    this.ticksPerStep = positiveInteger(options.ticksPerStep ?? DEFAULT_TICKS_PER_STEP, 'ticksPerStep')
    this.maxTicks = positiveInteger(options.maxTicks ?? DEFAULT_MAX_TICKS, 'maxTicks')
    this.withText = options.text ?? true
    this.versus = options.versus ?? false
    this.versusGame = options.versusGame ?? 'duel'
    this.collectHit = options.collectHit ?? 'respawn'
    this.baseRoutes = options.baseRoutes === true
    this.hitTimes = options.hitTimes === true
    this.mirrored = options.mirrored === true
    this.fairPickups = options.fairPickups === true
    if (this.versusGame !== 'duel' && this.versusGame !== 'collect') throw new Error(`unknown versus game ${JSON.stringify(this.versusGame)}`)
    if (this.collectHit !== 'respawn' && this.collectHit !== 'freeze') throw new Error(`unknown collect hit ${JSON.stringify(this.collectHit)}`)
    this.topEagleHit = false
    // Apart from the engine's randomness, so turning versus power-ups on changes nothing else in the game.
    this.versusRandom = seededRandom(seed ^ 0x5eed)
    this.lastPairAt = this.versusGame === 'collect' ? -COLLECT_PAIR_MS : 0
    this.owners.clear()
    if (this.versus && (pilots.length !== 2 || pilots.some((p) => p !== 'agent'))) {
      throw new Error('versus mode needs players ["agent", "agent"]')
    }
    if (options.ammo != null && (this.versus || this.arena != null)) throw new Error('the limited-bullets rule is for the classic game')
    const ammo = options.ammo == null ? null : positiveInteger(options.ammo, 'ammo')
    if (options.fireOnce != null && typeof options.fireOnce !== 'boolean') throw new Error('fireOnce must be true or false')
    if (options.fireOnce === true && ammo == null) throw new Error('fireOnce goes with the limited-bullets rule (ammo)')
    this.fireOnce = options.fireOnce === true
    if (options.powerUpsHurt != null && typeof options.powerUpsHurt !== 'boolean') throw new Error('powerUpsHurt must be true or false')
    this.classicRules = {
      stillLimit: options.stillLimit == null ? null : positiveInteger(options.stillLimit, 'stillLimit'),
      powerUpsHurt: options.powerUpsHurt === true,
    }
    const classic = this.classicRules.stillLimit != null || this.classicRules.powerUpsHurt
    if (classic && (this.versus || this.arena != null)) throw new Error('standing still and power-ups hurt are rules of the classic game')
    if (classic && pilots.some((p) => p !== 'agent')) throw new Error('standing still and power-ups hurt are for agent players only')
    this.ruleState = null
    this.armorPair = options.armorPair == null ? null : positiveInteger(options.armorPair, 'armorPair')
    if (this.armorPair != null && (this.versus || this.arena != null)) throw new Error('armor needs both tanks is a rule of the classic game')
    if (this.armorPair != null && (pilots.length !== 2 || pilots.some((p) => p !== 'agent'))) {
      throw new Error('armor needs both tanks needs players ["agent", "agent"]')
    }
    this.eagleOpen = options.eagleOpen == null ? null : eagleSides(options.eagleOpen)
    if (this.eagleOpen != null && (this.versus || this.arena != null)) throw new Error("the eagle's open wall is a rule of the classic game")
    const viewWindow = options.viewWindow == null ? null : positiveInteger(options.viewWindow, 'viewWindow')
    if (viewWindow != null && (this.versus || this.arena != null)) throw new Error('the partial view is for the classic game')
    if (viewWindow != null && pilots.some((p) => p !== 'agent')) throw new Error('the partial view is for agent players only')
    this.viewWindow = viewWindow
    this.entered = []
    this.enteredIds = new Set()
    // Versus and arena: the stage's map, no enemy tanks.
    const stage = this.versus || this.arena != null ? { ...resolveStage(options.stage), bots: [] } : resolveStage(options.stage)

    resetTankIds()
    resetBulletIds()
    this.pilots = [...pilots]
    this.diedAt = pilots.map(() => null)
    this.ammo = ammo == null ? null : pilots.map(() => ammo)
    this.firedThisAction = pilots.map(() => false)
    this.moved = new Set()
    this.pending = null
    this.result = null
    this.input = new InputManager()
    this.driveGoals.clear()
    this.lateTaps.clear()
    const configs: PlayerConfig[] = pilots.map((_, i) => ({
      control: agentControl(i),
      color: COLORS[i % COLORS.length],
      // Arena rules set the real starts once the map exists.
      spawnPos: this.versus ? VERSUS_SPAWNS[i] : (SPAWNS[i] ?? SPAWNS[0]),
    }))
    // autopilot: false turns off the idle takeover, so an agent that waits never loses its tank.
    // Autopilot slots are then pinned by setting their pilot directly.
    const session = new GameSession([stage], 0, configs, { play: () => {} }, {
      autopilot: false,
      random: seededRandom(seed),
    })
    pilots.forEach((pilot, i) => {
      if (pilot === 'autopilot') session.players[i].pilot = 'autopilot'
    })
    this.session = session

    // Skip the stage curtain and the spawn animation so the first observation is actionable.
    // Versus rules go on the scene as soon as it exists, before its first tank spawns (scene.start()).
    let versusReady = !this.versus
    let arenaReady = this.arena == null
    let rulesReady = !classic
    let armorReady = this.armorPair == null
    let wallReady = this.eagleOpen == null
    let killsReady = this.viewWindow == null
    for (let t = 0; !this.allSpawned(); t += 1) {
      if (t >= MAX_RESET_TICKS) throw new Error('stage never reached a playable state')
      this.tick()
      if (!rulesReady && session.scene != null) {
        if (session.phase === 'playing') throw new Error('the rules came too late: the scene had started')
        this.ruleState = applyClassicRules(session.scene, this.classicRules)
        rulesReady = true
      }
      if (!armorReady && session.scene != null) {
        if (session.phase === 'playing') throw new Error('the armor rule came too late: the scene had started')
        applyArmorPair(session.scene, this.armorPair!)
        armorReady = true
      }
      if (!wallReady && session.scene != null) {
        if (session.phase === 'playing') throw new Error("the eagle's open wall came too late: the scene had started")
        openEagleWall(session.scene, this.eagleOpen!)
        wallReady = true
      }
      if (!killsReady && session.scene != null) {
        if (session.phase === 'playing') throw new Error('the kill recorder came too late: the scene had started')
        recordKills(session.scene)
        killsReady = true
      }
      if (!versusReady && session.scene != null) {
        if (session.phase === 'playing') throw new Error('versus rules came too late: the scene had started')
        turnTerrain(session.scene.map, this.versusGame)
        applyVersusRules(session.scene, this.versusGame, this.collectHit, this.mirrored, this.fairPickups)
        versusReady = true
      }
      if (!arenaReady && session.scene != null) {
        if (session.phase === 'playing') throw new Error('arena rules came too late: the scene had started')
        this.arenaState = applyArenaRules(session.scene, this.arena!, seed)
        arenaReady = true
      }
    }
    // The collect game's first pair is on the map from the first observation; the next come every COLLECT_PAIR_MS.
    if (this.versus && this.versusGame === 'collect') {
      const scene = session.scene!
      updateCollectPowerUps(scene, this.versusRandom, this.lastPairAt)
      this.lastPairAt = scene.time
    }
    // No enemy can be destroyed before the players can act; the first step's kills start from here.
    if (this.viewWindow != null) this.recordedKills().length = 0
    return { observation: this.observe(), info: { stage: String(stage.name) } }
  }

  /**
   * Apply one action per agent player, then run ticksPerStep ticks (or `ticks`, when given).
   * A null action leaves that player's keys exactly as they are, which is how a real-time driver
   * lets the game run on while the agent is still deciding.
   */
  step(actions: (PlayerAction | null)[] = [], ticks?: number): StepResult {
    this.beginStep(actions, ticks)
    while (!this.advance()) {
      // advance() runs one tick at a time; a plain step runs them all at once.
    }
    return this.finishStep()
  }

  /**
   * The current stage, for drawing it. The replay viewer renders it after every advance(), using
   * the same stepping code that played the game, so what it shows is what happened.
   */
  get scene(): BattleScene | null {
    return this.session?.scene ?? null
  }

  /** Apply the actions for a step without running any ticks yet. Follow with advance() until it returns true. */
  beginStep(actions: (PlayerAction | null)[] = [], ticks?: number): void {
    const session = this.session
    if (session == null) throw new Error('call reset() before step()')
    if (this.result != null) throw new Error('episode is over; call reset()')
    if (this.pending != null) throw new Error('a step is already in progress')
    const agents = this.pilots.flatMap((pilot, i) => (pilot === 'agent' ? [i] : []))
    if (!Array.isArray(actions) || actions.length !== agents.length) {
      throw new Error(`expected ${agents.length} action(s), one per agent player, got ${JSON.stringify(actions)}`)
    }
    const limit = ticks == null ? this.ticksPerStep : positiveInteger(ticks, 'ticks')
    this.faceTaps.clear()
    agents.forEach((slot, k) => {
      if (actions[k] != null) this.applyAction(slot, actions[k]!)
    })

    const scene = session.scene!
    for (const [slot, direction] of this.faceTaps) {
      // Tapping the direction already faced would drive forward a step, so only tap to actually turn.
      if (this.playerTank(slot)?.direction !== direction) this.input.keyDown(agentControl(slot)[direction])
    }
    this.pending = {
      agents,
      before: session.players.map((p, i) => ({ score: p.score, kills: { ...scene.killInfo[i] } })),
      ruleDeaths: this.pilots.map((_, i) => ({ still: this.ruleState?.stillDeaths[i] ?? 0, pickup: this.ruleState?.pickupDeaths[i] ?? 0 })),
      deaths: this.pilots.map(() => 0),
      shots: this.pilots.map(() => 0),
      alive: this.pilots.map((_, i) => scene.controllable(i)),
      ticks: 0,
      limit,
    }
  }

  /** Run one tick of the step in progress. Returns true once the step is complete. */
  advance(): boolean {
    const step = this.pending
    if (step == null) throw new Error('call beginStep() before advance()')
    if (step.ticks >= step.limit || this.result != null) return true
    const scene = this.session!.scene!
    // Firing sets cooldown to the full reload time, which counts a shot even if the bullet hit
    // something within the same step. Cooldown can also dip below 0 and snap back to 0 without a
    // shot (fire.ts), so only a rise to a positive value counts.
    const tanks = this.pilots.map((_, i) => this.playerTank(i))
    const cooldowns = tanks.map((tank) => tank?.cooldown ?? 0)
    const positions = new Map(scene.tanks.map((tank) => [tank.tankId, [tank.x, tank.y]]))
    this.releaseReachedGoals()
    // The limited-bullets rule: once the last bullet is fired, let go of a held fire key (a held key keeps firing). No new
    // press happens with none left (pressFire), and a press's own edge is cleared at the end of the tick it was made in.
    this.ammo?.forEach((left, i) => {
      if (left <= 0 && this.pilots[i] === 'agent') this.input.keyUp(agentControl(i).fire)
    })
    if (this.versus) {
      this.lastPairAt = this.versusGame === 'collect'
        ? updateCollectPowerUps(scene, this.versusRandom, this.lastPairAt)
        : updateVersusPowerUps(scene, this.versusRandom, this.lastPairAt)
    }
    this.tick()
    this.moved = new Set(
      scene.tanks
        .filter((tank) => {
          const at = positions.get(tank.tankId)
          return at != null && (at[0] !== tank.x || at[1] !== tank.y)
        })
        .map((tank) => tank.tankId),
    )
    step.ticks += 1
    if (step.ticks === 1) {
      for (const [slot, direction] of this.faceTaps) this.input.keyUp(agentControl(slot)[direction])
    }
    tanks.forEach((tank, i) => {
      if (tank != null && tank.cooldown > 0 && tank.cooldown > cooldowns[i]) {
        step.shots[i] += 1
        if (this.ammo != null) this.ammo[i] -= 1
        if (this.fireOnce) {
          // One bullet an action: let go of fire, and press it no more (pressFire) until the next action.
          this.firedThisAction[i] = true
          this.input.keyUp(agentControl(i).fire)
        }
      }
    })
    const now = this.pilots.map((_, i) => scene.controllable(i))
    now.forEach((isAlive, i) => {
      if (step.alive[i] && !isAlive) {
        step.deaths[i] += 1
        this.diedAt[i] = scene.time
      }
    })
    step.alive = now
    if (this.arena != null) {
      const outcome = arenaResult(scene, this.arena)
      if (outcome != null) this.result = outcome
      else if (this.battleTick() >= this.maxTicks) this.result = 'timeout'
    } else if (this.versus && this.versusGame === 'collect') {
      if (this.battleTick() >= this.maxTicks) this.result = collectResult(scene)
    } else if (this.versus) {
      this.topEagleHit ||= hitTopEagle(scene)
      const outcome = versusResult(scene, this.topEagleHit)
      if (outcome != null) this.result = outcome
      else if (this.battleTick() >= this.maxTicks) this.result = 'timeout'
    } else if (scene.status !== 'playing') {
      this.result = scene.status === 'won' ? 'won' : (scene.loseReason ?? 'dead')
    } else if (this.battleTick() >= this.maxTicks) {
      this.result = 'timeout'
    } else if (this.ammo != null) {
      const spent = this.pilots.every((pilot, i) => pilot !== 'agent' ||
        (this.ammo![i] <= 0 && !scene.bullets.some((b) => !b.dead && this.owners.get(b.tankId) === i)))
      if (spent) this.result = 'ammo'
    }
    return step.ticks >= step.limit || this.result != null
  }

  /** Close the step in progress and report what happened during it. */
  finishStep(): StepResult {
    const step = this.pending
    if (step == null) throw new Error('call beginStep() before finishStep()')
    this.pending = null
    const session = this.session!
    const scene = session.scene!
    const events: PlayerEvents[] = session.players.map((p, i) => {
      const kills = emptyKills()
      for (const level of Object.keys(kills) as TankLevel[]) {
        kills[level] = scene.killInfo[i][level] - step.before[i].kills[level]
      }
      const ev: PlayerEvents = { score: p.score - step.before[i].score, kills, deaths: step.deaths[i], shots: step.shots[i] }
      if (this.ruleState != null && this.classicRules.stillLimit != null) ev.stillDeaths = this.ruleState.stillDeaths[i] - step.ruleDeaths[i].still
      if (this.ruleState != null && this.classicRules.powerUpsHurt) ev.pickupDeaths = this.ruleState.pickupDeaths[i] - step.ruleDeaths[i].pickup
      return ev
    })
    const reward = step.agents.reduce((sum, slot) => sum + events[slot].score, 0)
    const info: StepInfo = { ticks: step.ticks, events, result: this.result }
    // The partial view: the enemies destroyed since the last step ended, taken off the recorder's log.
    if (this.viewWindow != null) info.killed = this.recordedKills().splice(0)
    return {
      observation: this.observe(),
      reward,
      terminated: this.result != null && this.result !== 'timeout',
      truncated: this.result === 'timeout',
      info,
    }
  }

  /** The partial view: the kill recorder's log on the scene (partialview.ts recordKills). */
  private recordedKills(): KillRecord[] {
    return (this.session!.scene as unknown as { killLog: KillRecord[] }).killLog
  }

  /** Mirrors the LAN host's applyRemote: hold exactly the requested keys for the coming ticks. */
  private applyAction(slot: number, action: PlayerAction): void {
    if (action == null || typeof action !== 'object') {
      throw new Error(`action must be an object like {"move": "up", "fire": true}, got ${JSON.stringify(action)}`)
    }
    const move = action.move ?? 'stop'
    if (!MOVES.includes(move)) {
      throw new Error(`unknown move ${JSON.stringify(move)}; use up, down, left, right or stop`)
    }
    this.driveGoals.delete(slot)
    if (action.face != null && !DIRECTIONS.includes(action.face)) {
      throw new Error(`unknown face ${JSON.stringify(action.face)}; use up, down, left or right`)
    }
    // A drive that ends in a turn holds its fire until the turn.
    let thenFace = false
    if (action.distance != null) {
      if (typeof action.distance !== 'number' || !Number.isFinite(action.distance) || action.distance <= 0) {
        throw new Error(`distance must be a positive number of px, got ${JSON.stringify(action.distance)}`)
      }
      if (move !== 'stop') {
        thenFace = action.face != null
        this.driveGoals.set(slot, {
          direction: move, distance: action.distance, tankId: null, target: 0,
          face: action.face ?? null, fire: action.fire === true, last: null, stuck: 0,
        })
      }
    }
    if (action.face != null && move === 'stop') this.faceTaps.set(slot, action.face)
    const control = agentControl(slot)
    for (const direction of DIRECTIONS) {
      const code = control[direction]
      if (move === direction) {
        if (!this.input.isDown(code)) this.input.keyDown(code)
      } else {
        this.input.keyUp(code)
      }
    }
    // Re-press fire every step: holding it keeps auto-firing, and the fresh press also lets a
    // player who is out of lives borrow one from a teammate, as pressing fire does in the game.
    this.input.keyUp(control.fire)
    this.firedThisAction[slot] = false
    if (action.fire === true && !thenFace) this.pressFire(slot)
  }

  /**
   * Press a player's fire key, unless the limited-bullets rule leaves it none. The game counts a press made since the last
   * tick as well as a held key (InputManager.consumeFire), so a press with no bullets left must not happen at all.
   */
  private pressFire(slot: number): void {
    if (this.ammo != null && this.ammo[slot] <= 0) return
    if (this.fireOnce && this.firedThisAction[slot]) return
    this.input.keyDown(agentControl(slot).fire)
  }

  /**
   * Before a tick: let go of the drive key of each player whose tank has come within half a tick's
   * travel of its target. Checked every tick, so how a caller splits ticks into steps doesn't matter.
   * A goal that ends in a turn (`face`) also ends when the tank has been blocked for 2 ticks; the turn
   * key is then tapped for one tick and, if the action fired, the fire key pressed.
   */
  private releaseReachedGoals(): void {
    for (const [slot, direction] of this.lateTaps) this.input.keyUp(agentControl(slot)[direction])
    this.lateTaps.clear()
    for (const [slot, goal] of this.driveGoals) {
      const tank = this.playerTank(slot)
      if (tank == null) continue
      const { axis, delta } = getDirectionInfo(goal.direction)
      if (goal.tankId !== tank.tankId) {
        // Measured from where the tank is when the action arrives, or where it reappears.
        goal.tankId = tank.tankId
        goal.target = tank[axis] + delta * goal.distance
        goal.last = null
        goal.stuck = 0
      }
      // A 90-degree turn only snaps the tank sideways, so the target is measured after it.
      if (tank.direction !== goal.direction) continue
      if (goal.face != null) {
        goal.stuck = goal.last === tank[axis] ? goal.stuck + 1 : 0
        goal.last = tank[axis]
      }
      const reached = (goal.target - tank[axis]) * delta < (moveSpeed(tank) * STEP_MS) / 2
      if (!reached && !(goal.face != null && goal.stuck >= 2)) continue
      const control = agentControl(slot)
      this.input.keyUp(control[goal.direction])
      this.driveGoals.delete(slot)
      if (goal.face == null) continue
      if (tank.direction !== goal.face) {
        this.input.keyDown(control[goal.face])
        this.lateTaps.set(slot, goal.face)
      }
      if (goal.fire) this.pressFire(slot)
    }
  }

  private tick(): void {
    this.session!.step(STEP_MS, this.input)
    this.input.endTick()
    // Whose bullet is whose, after its tank is gone: versus, the limited-bullets rule's end, and the partial view (a
    // tank always sees its own bullets, also those of its earlier tanks).
    if ((this.versus || this.ammo != null || this.viewWindow != null) && this.session!.scene != null) {
      this.pilots.forEach((_, i) => {
        const tank = this.playerTank(i)
        if (tank != null) this.owners.set(tank.tankId, i)
      })
    }
    if (this.viewWindow != null && this.session!.scene != null) this.noteEntered(this.session!.scene)
  }

  /**
   * The partial view: add each new enemy's id to `entered`. An enemy is created when its spawn animation starts
   * (BattleScene.spawnBot puts it among the scene's flickers), the moment the stage's "still to come" count drops; an
   * animation lasts many frames, so each is seen here. Tank ids grow as tanks are created, so the list is in creation
   * order. The enemies on the field are checked too, in case one were ever placed without an animation.
   */
  private noteEntered(scene: BattleScene): void {
    const add = (tank: { side: string; tankId: number }) => {
      if (tank.side === 'bot' && !this.enteredIds.has(tank.tankId)) {
        this.enteredIds.add(tank.tankId)
        this.entered.push(tank.tankId)
      }
    }
    for (const flicker of scene.flickers) add(flicker.tank)
    for (const tank of scene.tanks) add(tank)
  }

  /**
   * Player tanks keep the slot's color for their whole life, which identifies the slot. An arena game has more tanks than
   * colors, so there the scene says which tank is whose.
   */
  private playerTank(slot: number) {
    const scene = this.session!.scene!
    if (this.arena != null) {
      const tank = (scene as unknown as { players: { tank: (typeof scene.tanks)[number] | null }[] }).players[slot].tank
      return tank != null && tank.alive ? tank : undefined
    }
    return scene.tanks.find((t) => t.side === 'player' && t.alive && t.color === COLORS[slot])
  }

  private allSpawned(): boolean {
    const session = this.session!
    return (
      session.phase === 'playing' &&
      session.scene != null &&
      this.pilots.every((_, i) => session.scene!.controllable(i))
    )
  }

  private battleTick(): number {
    return Math.round(this.session!.scene!.time / STEP_MS)
  }

  private observe(): Observation {
    const session = this.session!
    const scene = session.scene!
    const snapshot = session.snapshot()
    const sceneSnapshot = snapshot.scene!
    const live = new Map(scene.tanks.map((tank) => [tank.tankId, tank]))
    const tanks: TankObservation[] = sceneSnapshot.tanks.map((t) => {
      const tank = live.get(t.id)!
      const active = scene.bullets.filter((b) => b.tankId === t.id && !b.dead).length
      const slot = sceneSnapshot.slots.findIndex((s) => s.tankId === t.id)
      const observed: TankObservation = {
        ...t,
        player: slot === -1 ? null : slot,
        cooldown: round(Math.max(0, tank.cooldown)),
        fireReady: tank.cooldown <= 0 && active < bulletLimit(tank) && !(slot !== -1 && this.ammo != null && this.ammo[slot] <= 0),
        moving: this.moved.has(t.id),
      }
      if (this.versus || this.arena != null) {
        // The hints are in the views, worked out against the opponent.
      } else if (this.viewWindow != null) {
        // The partial view: the hints are in the views, each worked out from what that tank sees.
      } else if (tank.side === 'player') {
        observed.sight = playerSight(scene.map, scene.tanks, tank)
        observed.threats = threatsTo(scene.map, scene.tanks, scene.bullets, tank, STEP_MS)
        observed.shots = shotSpots(scene.map, scene.tanks, tank, STEP_MS)
        observed.drives = driveViews(scene.map, scene.tanks, tank)
        // Power-ups hurt: no routes to take them (the hint would lead the tank to its death).
        if (!this.classicRules.powerUpsHurt) observed.pickups = pickupRoutes(scene.map, tank, scene.powerUps, STEP_MS)
        // Only needed (and only worth the route search) once the eagle's wall has a gap.
        if (scene.map.eagle != null && !scene.map.eagleBroken) {
          observed.guards = eagleWallDamaged(scene.map) ? guardPosts(scene.map, tank, STEP_MS) : []
        }
      } else {
        observed.aim = enemyAim(scene.map, scene.tanks, tank, STEP_MS, scene.bullets)
      }
      return observed
    })
    const speeds = new Map(scene.bullets.map((b) => [b.bulletId, b.speed]))
    const bullets: BulletObservation[] = sceneSnapshot.bullets.map((b) => ({
      ...b,
      speed: speeds.get(b.id) ?? 0,
    }))
    const players: PlayerObservation[] = snapshot.players.map((p, i) => {
      const player: PlayerObservation = {
        pilot: this.pilots[i],
        lives: p.lives,
        score: p.score,
        state: sceneSnapshot.slots[i].state,
        tankId: sceneSnapshot.slots[i].tankId,
        kills: { ...scene.killInfo[i] },
      }
      if (this.ammo != null && this.pilots[i] === 'agent') player.bulletsLeft = this.ammo[i]
      if (this.classicRules.stillLimit != null) player.stillFrames = player.state === 'alive' ? (this.ruleState?.still[i] ?? 0) : 0
      if (player.state !== 'alive') {
        // The engine waits for the explosion, then plays the spawn animation (BattleScene.killPlayer).
        const died = this.diedAt[i]
        const total = (player.state === 'respawning' ? BIG_EXPLOSION_DURATION : 0) + FLICKER_DURATION
        const reappearIn =
          player.state === 'spawning'
            ? null
            : player.state === 'respawning' && player.lives > 0 && died != null
              ? round(Math.max(0, died + total - scene.time))
              : null
        const spawn = this.arena != null ? session.players[i].spawnPos : this.versus ? VERSUS_SPAWNS[i] : SPAWNS[i]
        player.spawn = {
          ...spawn,
          reappearIn,
          sight: spawnSight(scene.map, scene.tanks, spawn),
          aimedBy: aimsAtSpawn(scene.map, scene.tanks, spawn),
        }
      }
      return player
    })
    const observation: Observation = {
      stage: snapshot.stageName,
      tick: this.battleTick(),
      status: sceneSnapshot.status,
      loseReason: sceneSnapshot.loseReason,
      remainingBots: sceneSnapshot.remainingBots,
      // The scene's own queue: spawnBot() takes from the front, in the stage file's order.
      nextBots: [...(scene as unknown as { remainingBots: TankLevel[] }).remainingBots],
      botsFrozen: sceneSnapshot.botsFrozen,
      players,
      tanks,
      bullets,
      powerUps: sceneSnapshot.powerUps,
      spawning: sceneSnapshot.spawning,
      eagle: sceneSnapshot.eagle,
      ...(this.versus && this.versusGame === 'duel' ? { topEagle: { x: TOP_EAGLE.x, y: TOP_EAGLE.y, broken: this.topEagleHit } } : {}),
      ...(this.versus && this.versusGame === 'collect'
        ? { collected: collectedCounts(scene), nextPair: Math.max(0, Math.round(COLLECT_PAIR_MS - (scene.time - this.lastPairAt))) }
        : {}),
      ...(this.arenaState != null
        ? {
            arena: {
              teams: this.arenaState.teams,
              kills: this.arenaState.kills.map((row) => [...row]),
              deaths: [...this.arenaState.deaths],
              freezes: [...this.arenaState.freezes],
              lives: players.map((p) => p.lives),
            },
          }
        : {}),
      terrain: sceneSnapshot.terrain,
    }
    if (this.classicRules.stillLimit != null) observation.stillLimit = this.classicRules.stillLimit
    if (this.classicRules.powerUpsHurt) observation.powerUpsHurt = true
    if (this.armorPair != null) {
      observation.armorPair = this.armorPair
      observation.armorPairKills = [...((scene as unknown as { armorPairKills: number[] }).armorPairKills)]
    }
    if (this.eagleOpen != null) observation.eagleOpen = [...this.eagleOpen]
    if (this.viewWindow != null) observation.viewWindow = this.viewWindow
    if (this.withText) observation.text = textView(this.relabel(snapshot))
    if (this.viewWindow != null) {
      const cells = this.viewWindow
      observation.views = this.pilots.map((_, slot) => windowView(observation, scene, slot, cells, STEP_MS, this.entered, this.owners))
    }
    if (this.arenaState != null && this.arena!.views !== false) {
      observation.views = this.pilots.map((_, v) => arenaView(observation, scene, v, this.arenaState!, STEP_MS))
    }
    if (this.versus) {
      const broken: [boolean, boolean] = [scene.map.eagleBroken, this.topEagleHit]
      observation.views = [0, 1].map((v) =>
        versusView(observation, scene, v as 0 | 1, this.owners, broken, STEP_MS, this.versusGame, this.baseRoutes, this.hitTimes, this.mirrored))
    }
    return observation
  }

  /** textView prints the engine's pilot names; show "agent" rather than "human" for agent slots. */
  private relabel(snapshot: SessionSnapshot): SessionSnapshot {
    return {
      ...snapshot,
      players: snapshot.players.map((p, i) => ({
        ...p,
        pilot: this.pilots[i] as unknown as SessionSnapshot['players'][number]['pilot'],
      })),
    }
  }
}

export function stageNames(): string[] {
  return STAGES.map((stage) => String(stage.name))
}
