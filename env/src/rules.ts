/**
 * Two rules the original game doesn't have, for the classic game (agent players against the enemy bots), each of which
 * makes a common habit wrong (the user's question 2, 2026-11-08):
 *
 * - Standing still costs a life (`stillLimit`): a player tank that hasn't moved for this many frames in a row is
 *   destroyed, even with a shield, exactly where and when a bullet's hit would destroy it. Only driving or sliding counts
 *   as moving: a frame in which the tank turns (a 90-degree turn may snap it onto the 8-px grid) or presses toward
 *   something that blocks it is a frame standing still. The count starts at 0 when a tank appears and after every frame
 *   it moves.
 * - Power-ups hurt (`powerUpsHurt`): a power-up that touches a player tank (the engine's own pickup test, its centred
 *   8 x 8 px against the tank) destroys that tank, even with a shield, and gives nothing: no points and no effect. The
 *   power-up is gone. This holds however they come to touch: the tank drives onto it, it drops under the tank, or the
 *   tank appears on it.
 *
 * The vendored engine is not edited: as in versus.ts, the scene's pickup step (BattleScene.handlePickup, run once a frame
 * after the bullets' hits and before players reappear) is replaced on that one scene instance. Both rules act there, so a
 * tank they destroy goes through the same explosion, reappear wait and life count as one a bullet destroyed in that frame.
 */
import type BattleScene from '../../battle-city/src/engine/BattleScene'
import type PowerUp from '../../battle-city/src/engine/entities/PowerUp'
import type Tank from '../../battle-city/src/engine/entities/Tank'
import { testCollide } from '../../battle-city/src/engine/physics/geometry'

export interface ClassicRules {
  /** Standing still costs a life: frames a player tank may go without moving; the frame it reaches this, it is destroyed. */
  stillLimit: number | null
  /** Power-ups hurt: a power-up that touches a player tank destroys it and gives nothing. */
  powerUpsHurt: boolean
}

export interface ClassicRuleState {
  /** Per player slot: frames in a row its tank on the field hasn't moved; 0 while it has no tank on the field. */
  still: number[]
  /** Per player slot: times its tank was destroyed for standing still, and by touching a power-up. */
  stillDeaths: number[]
  pickupDeaths: number[]
}

interface Slot {
  tank: Tank | null
  flicker: { tank: Tank } | null
}

/** Put the rules on the scene before its first frame; the returned state is updated every frame. */
export function applyClassicRules(scene: BattleScene, rules: ClassicRules): ClassicRuleState {
  // The engine marks these private; they are plain fields and methods on the instance at run time.
  const s = scene as unknown as {
    players: Slot[]
    powerUps: PowerUp[]
    handlePickup(): void
    killPlayer(slot: Slot): void
  }
  const n = s.players.length
  const state: ClassicRuleState = { still: Array(n).fill(0), stillDeaths: Array(n).fill(0), pickupDeaths: Array(n).fill(0) }
  // Each slot's tank as it was at the end of the last frame: the one on the field, or the one about to appear (a tank
  // appears where its spawn animation showed it, after this step, so its first frame on the field compares with that).
  const last: ({ tankId: number; x: number; y: number; direction: string } | null)[] = Array(n).fill(null)
  const enginePickup = s.handlePickup.bind(s)
  s.handlePickup = () => {
    if (rules.stillLimit != null) {
      s.players.forEach((slot, i) => {
        const tank = slot.tank
        if (tank == null || !tank.alive) {
          state.still[i] = 0
          return
        }
        const before = last[i]
        // A frame that turns doesn't drive (systems/movement.ts applyInput), so a change of place in it is the turn's snap.
        const moved = before == null || before.tankId !== tank.tankId ||
          (before.direction === tank.direction && (before.x !== tank.x || before.y !== tank.y))
        state.still[i] = moved ? 0 : state.still[i] + 1
        if (state.still[i] >= rules.stillLimit!) {
          s.killPlayer(slot)
          state.still[i] = 0
          state.stillDeaths[i] += 1
        }
      })
    }
    if (rules.powerUpsHurt) {
      // The engine's order: each power-up goes to the first player slot whose tank touches it.
      for (const p of s.powerUps) {
        if (p.dead) continue
        const i = s.players.findIndex((slot) => slot.tank != null && slot.tank.alive && testCollide(p.rect(), slot.tank.rect()))
        if (i === -1) continue
        p.dead = true
        s.killPlayer(s.players[i])
        state.pickupDeaths[i] += 1
      }
    } else {
      enginePickup()
    }
    s.players.forEach((slot, i) => {
      const tank = slot.tank ?? slot.flicker?.tank ?? null
      last[i] = tank == null ? null : { tankId: tank.tankId, x: tank.x, y: tank.y, direction: tank.direction }
    })
  }
  return state
}
