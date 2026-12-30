/**
 * The game engine as the site uses it: the benchmark's own environment (env/src/env.ts) on the vendored engine.
 *
 * The engine numbers its tanks, bullets, explosions and power-ups with counters that live as long as the page. The
 * Python runner starts a fresh engine process for every game, so a page that plays or replays several games one after
 * another sets the counters back to where a fresh process starts them. Then a game in the page is the same game a
 * fresh process plays, whatever the page did before.
 */
import { resetBulletIds } from '../../battle-city/src/engine/entities/Bullet'
import { resetExplosionIds } from '../../battle-city/src/engine/entities/Explosion'
import { resetPowerUpIds } from '../../battle-city/src/engine/entities/PowerUp'
import { resetTankIds } from '../../battle-city/src/engine/entities/Tank'
import { BattleCityEnv } from '../../env/src/env'

export function resetEngineCounters(): void {
  resetTankIds()
  resetBulletIds()
  resetExplosionIds()
  resetPowerUpIds()
}

/** A new environment, as a fresh engine process would have it. Only one should be in use at a time. */
export function freshEnv(): BattleCityEnv {
  resetEngineCounters()
  return new BattleCityEnv()
}
