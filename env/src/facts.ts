/**
 * Game numbers read from the engine itself, reported by the server's `info` command. The LLM
 * prompt (python/battle_city_bench/llm/prompt.py) states several of these as constants; a Python
 * test compares the two, so the prompt can't drift from the engine unnoticed.
 */
import {
  BOT_SPAWN_X,
  MAX_BOT_ON_FIELD,
  PLAYER_SPAWN_POS,
  POWER_UP_BOT_INDICES,
  SHOVEL_STEEL_DURATION,
  TANK_KILL_SCORE_MAP,
  TANK_LEVELS,
} from '../../battle-city/src/engine/constants'
import { determineFire, RelativePosition, type TankEnv } from '../../battle-city/src/engine/ai/env'
import { BULLET_OFFSET, BULLET_WIDTH } from '../../battle-city/src/engine/ai/lane'
import type Tank from '../../battle-city/src/engine/entities/Tank'
import type { TankLevel } from '../../battle-city/src/engine/types'
import { bulletInterval, bulletLimit, bulletSpeed, moveSpeed } from '../../battle-city/src/engine/values'

// The value functions only read side and level.
const tank = (side: 'player' | 'bot', level: TankLevel) => ({ side, level }) as Tank
const byLevel = (f: (level: TankLevel) => number) =>
  Object.fromEntries(TANK_LEVELS.map((level) => [level, f(level)])) as Record<TankLevel, number>

/**
 * px between top-left corners: how far straight ahead an enemy treats the eagle or a player as a
 * target, which makes it fire far more often (ai/env.ts FireThreshold). Found by asking the engine's
 * own fire rule: a roll of 0.3 fires only for an in-range target (idle chance 0.05, in range 0.5+).
 */
function enemyFireRange(target: 'eagle' | 'player', side = 0): number {
  const bot = { x: 0, y: 0, direction: 'down' } as Tank
  const open = { type: 'border', length: Infinity } as const
  const fires = (distance: number) => {
    const at = new RelativePosition(bot, { x: side, y: distance })
    const env: TankEnv = {
      eagle: target === 'eagle' ? at : null,
      nearestPlayer: target === 'player' ? at : null,
      barrier: { up: open, down: open, left: open, right: open },
    }
    return determineFire(bot, env, () => 0.3)
  }
  let range = 0
  while (range < 1000 && fires(range + 1)) range += 1
  return range
}

/** px: how far to the side a player 48 px ahead can be and still count as straight ahead (the same probe). */
function enemyAimOffset(): number {
  let offset = 0
  while (offset < 100 && enemyFireRange('player', offset + 1) > 0) offset += 1
  return offset
}

export function engineFacts() {
  return {
    /** px per ms. A player's speed doesn't depend on its level (stars). */
    playerSpeed: moveSpeed(tank('player', 'basic')),
    enemySpeed: byLevel((level) => moveSpeed(tank('bot', level))),
    /** px per ms, by the shooter's level; for players, basic = 0 stars, fast = 1 star, ... */
    enemyBulletSpeed: byLevel((level) => bulletSpeed(tank('bot', level))),
    playerBulletSpeed: byLevel((level) => bulletSpeed(tank('player', level))),
    playerBulletLimit: byLevel((level) => bulletLimit(tank('player', level))),
    /** ms between shots */
    playerReloadMs: byLevel((level) => bulletInterval(tank('player', level))),
    enemyPoints: { ...TANK_KILL_SCORE_MAP },
    /** px, top-left corner */
    playerSpawns: [PLAYER_SPAWN_POS.player1, PLAYER_SPAWN_POS.player2],
    enemySpawnX: [...BOT_SPAWN_X],
    maxEnemiesOnField: { ...MAX_BOT_ON_FIELD },
    /** 0-based: the 4th, 11th and 18th enemy carry a power-up */
    powerUpCarriers: [...POWER_UP_BOT_INDICES],
    enemyFireRange: { eagle: enemyFireRange('eagle'), player: enemyFireRange('player') },
    /** px: a bullet's path is this wide and starts this far in from the shooter's side (ai/lane.ts) */
    bulletLane: { offset: BULLET_OFFSET, width: BULLET_WIDTH },
    enemyAimOffset: enemyAimOffset(),
    /** ms the shovel keeps the eagle's wall steel before it is rebuilt as brick */
    shovelSteelMs: SHOVEL_STEEL_DURATION,
  }
}
