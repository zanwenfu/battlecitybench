/**
 * Armor needs both tanks (the coordination control, 18 Nov 2026; results/2026-11-18-coordination-control).
 *
 * In a team game of two agents, an enemy armor tank is destroyed only when both player tanks hit it within `frames`
 * frames of each other (60 frames are a second of game time). A lone hit does no damage, though it still makes a tank that carries a power-up drop it, as any hit
 * does. The hit that pairs with the teammate's destroys the armor tank outright, credited to that hit's shooter in the
 * engine's own way. A hit from a bullet whose tank is no longer on the field neither damages nor pairs. Every other
 * enemy, the freeze when a player hits its teammate, and the grenade power-up (which destroys every enemy on the field,
 * armor too) are the engine's own.
 *
 * The scene counts each player's armor tanks destroyed by a pair of hits (`armorPairKills`), apart from the grenade's.
 *
 * The rule is a plain function on the scene that reads `this`, with its state on the scene (`armorPairFrames`,
 * `armorPairKills`) and on each armor tank (`armorPairLast`); the only thing it holds is the engine's own applyHit, a method shared by every scene.
 * So a deep copy of a game (the search players' simulated futures) carries the rule and acts on the copy, never on the
 * original. Nothing here is random, so the game stays deterministic.
 */
import { STEP_MS } from '../../battle-city/src/engine/Game'

/** The last lone hit on an armor tank: the shooter's player slot and the frame it landed. */
interface PairHit {
  slot: number
  frame: number
}

/** Install the rule on a scene that has not started yet. */
export function applyArmorPair(scene: unknown, frames: number): void {
  // eslint-disable-next-line @typescript-eslint/no-explicit-any
  const s = scene as any
  const engineApplyHit = Object.getPrototypeOf(s).applyHit as (hit: unknown) => void
  if (typeof engineApplyHit !== 'function') throw new Error('the engine has no applyHit to wrap')
  s.armorPairFrames = frames
  s.armorPairKills = s.players.map(() => 0)
  // eslint-disable-next-line @typescript-eslint/no-explicit-any
  s.applyHit = function armorPairHit(this: any, hit: any): void {
    const target = hit.target
    if (target.alive && hit.bullet.side === 'player' && target.side === 'bot' && target.level === 'armor') {
      // The shooter's slot, found as the engine's killBot finds it: none once the shooter's tank has left the field.
      // eslint-disable-next-line @typescript-eslint/no-explicit-any
      const shooter = this.players.findIndex((p: any) => p.tank != null && p.tank.tankId === hit.bullet.tankId)
      const frame = Math.round(this.time / STEP_MS)
      const last: PairHit | null | undefined = target.armorPairLast
      if (shooter >= 0 && last != null && last.slot !== shooter && frame - last.frame <= this.armorPairFrames) {
        target.hp = 1 // the engine takes the last point below and destroys the tank
        target.armorPairLast = null
        this.armorPairKills[shooter] += 1
      } else {
        if (shooter >= 0) target.armorPairLast = { slot: shooter, frame }
        target.hp += 1 // a lone hit does no damage: the engine takes back this point below
      }
    }
    engineApplyHit.call(this, hit)
  }
}
