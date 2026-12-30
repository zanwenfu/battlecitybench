/**
 * Versus mode: two agent tanks and no enemy tanks, on a map that is the same seen from either side: the stage's
 * bottom half, turned 180 degrees about the map's centre, makes the top half. P1 starts at the bottom and
 * defends the game's own eagle; P2 starts at the turned spot at the top, facing down, and defends a second
 * eagle in the turned place. A player's bullet destroys the other player (in the co-op game it only freezes a
 * teammate; a bullet from a player's earlier tank stops harmlessly at its new one, so your own bullets never hurt
 * you), nobody can take the other's spare lives, and the game ends when an eagle is hit (by any bullet,
 * own ones included) or a player is out of lives; the time limit is a draw. Power-ups come in pairs at spots
 * symmetric about the centre, both of the same kind (tank, star or helmet: the others act on enemy tanks or
 * on the engine's one eagle), a pair every POWER_UP_PAIR_MS, replacing any left from the pair before.
 *
 * The vendored engine is not edited: the turned terrain is written into its map after loading, and the
 * scene's hit, spawn, life-lending and judging steps are replaced on that one scene instance. The engine knows
 * a single eagle, so P2's is a steel block (it stops tanks and bullets as an eagle does) whose hits the
 * environment takes from the engine itself: the bullet update asks the map for the steel cells each bullet's
 * swept box reaches (systems/bullet.ts, step 4), and an answer that includes one of the block's cells is a
 * hit, exactly when the engine makes that bullet explode on the block.
 *
 * The 'collect' game uses the same map and tanks with no eagles: a pair of power-ups (at spots symmetric about the
 * centre) appears every COLLECT_PAIR_MS, each stays until taken and counts one point (and does nothing else), and
 * when the time runs out the player with more points wins. A hit on the other player sends it back to its start
 * ('respawn': it reappears as after any hit, and lives never run out) or, as in the co-op game, freezes it ('freeze').
 */
import type BattleScene from '../../battle-city/src/engine/BattleScene'
import type Bullet from '../../battle-city/src/engine/entities/Bullet'
import PowerUp from '../../battle-city/src/engine/entities/PowerUp'
import ScorePopup from '../../battle-city/src/engine/entities/ScorePopup'
import {
  BLOCK_SIZE,
  FIELD_SIZE,
  ITEM_SIZE_MAP,
  N_MAP,
  PLAYER_SPAWN_POS,
  POWER_UP_SCORE,
} from '../../battle-city/src/engine/constants'
import type TerrainMap from '../../battle-city/src/engine/map/TerrainMap'
import type Tank from '../../battle-city/src/engine/entities/Tank'
import { canTankMove, type CollisionWorld } from '../../battle-city/src/engine/physics/collision'
import { getDirectionInfo, testCollide, type Rect } from '../../battle-city/src/engine/physics/geometry'
import { bulletMBR, spreadBullet } from '../../battle-city/src/engine/physics/bullet-collision'
import { validPowerUpPositions } from '../../battle-city/src/engine/systems/powerup'
import type { Direction, PowerUpName } from '../../battle-city/src/engine/types'

/** Where a 16-px thing at (x, y) lands when the map turns 180 degrees about its centre. */
export const turned = (p: { x: number; y: number }, size = BLOCK_SIZE) => ({
  x: FIELD_SIZE - size - p.x,
  y: FIELD_SIZE - size - p.y,
})
/** P1's eagle (the engine's own), and P2's: P1's turned about the centre. */
export const BOTTOM_EAGLE: Rect = { x: 6 * BLOCK_SIZE, y: 12 * BLOCK_SIZE, width: BLOCK_SIZE, height: BLOCK_SIZE }
export const TOP_EAGLE: Rect = { ...turned(BOTTOM_EAGLE), width: BLOCK_SIZE, height: BLOCK_SIZE }
/** With mirrored versus rules, how far each new bullet of P2's moves across its path, and how far its box moves toward
 * the low edges for terrain lookups (see applyVersusRules). */
export const MIRROR_SHIFT_PX = 1
export const MIRROR_EDGE_PX = 0.01
export const VERSUS_SPAWNS = [PLAYER_SPAWN_POS.player1, turned(PLAYER_SPAWN_POS.player1)]
/** Game ms between power-up pairs (the first pair appears this long after the start). */
export const POWER_UP_PAIR_MS = 20_000
/** The power-ups that act on the player who takes one; the others act on enemy tanks or the engine's one eagle. */
export const VERSUS_POWER_UPS: PowerUpName[] = ['tank', 'star', 'helmet']

/** Which versus game: defend your eagle and attack the other's, or collect the most power-ups in the time. */
export type VersusGame = 'duel' | 'collect'
/** The collect game: what a hit on the other player does (see the top of this file). */
export type CollectHit = 'respawn' | 'freeze'
/** The collect game: game ms between power-up pairs; the first pair appears as the game starts. */
export const COLLECT_PAIR_MS = 5_000
/** The collect game: the pictures power-ups are drawn with (each only counts a point). */
const COLLECT_PICTURES: PowerUpName[] = ['tank', 'star', 'grenade', 'timer', 'helmet', 'shovel']

/** The collect game: power-ups each player has taken, per scene. */
const collected = new WeakMap<BattleScene, [number, number]>()

/** P2's eagle's steel cells, as TerrainMap indexes them. */
export const TOP_EAGLE_CELLS = new Set<number>()
for (let row = TOP_EAGLE.y / ITEM_SIZE_MAP.STEEL; row < (TOP_EAGLE.y + TOP_EAGLE.height) / ITEM_SIZE_MAP.STEEL; row += 1) {
  for (let col = TOP_EAGLE.x / ITEM_SIZE_MAP.STEEL; col < (TOP_EAGLE.x + TOP_EAGLE.width) / ITEM_SIZE_MAP.STEEL; col += 1) {
    TOP_EAGLE_CELLS.add(row * N_MAP.STEEL + col)
  }
}

/** Scenes in which a bullet has hit P2's eagle (set by the map's steel lookup, see applyVersusRules). */
const topEagleHits = new WeakSet<BattleScene>()

/** Turn the bottom half of a grid of n x n cells 180 degrees onto the top half; with an odd n the middle row's
 * right half, turned, becomes its left half. */
function turnGrid(cells: boolean[], n: number): void {
  const at = (row: number, col: number) => cells[(n - 1 - row) * n + (n - 1 - col)]
  for (let row = 0; row < Math.floor(n / 2); row += 1) {
    for (let col = 0; col < n; col += 1) cells[row * n + col] = at(row, col)
  }
  if (n % 2 === 1) {
    const mid = (n - 1) / 2
    for (let col = 0; col < mid; col += 1) cells[mid * n + col] = at(mid, col)
  }
}

/** Make the map the same seen from either side (turned 180 degrees about its centre). A duel walls P2's eagle in
 * steel; the collect game has no eagles at all (their walls stay as brick). */
export function turnTerrain(map: TerrainMap, game: VersusGame = 'duel'): void {
  turnGrid(map.bricks, N_MAP.BRICK)
  turnGrid(map.steels, N_MAP.STEEL)
  turnGrid(map.rivers, N_MAP.RIVER)
  turnGrid(map.snows, N_MAP.SNOW)
  turnGrid(map.forests, N_MAP.FOREST)
  if (game === 'duel') setSteel(map, TOP_EAGLE, true)
  else {
    map.eagle = null
    map.version += 1
  }
}

/** Set (or clear) every steel cell inside `rect`. */
export function setSteel(map: TerrainMap, rect: Rect, on: boolean): void {
  const size = ITEM_SIZE_MAP.STEEL
  for (let row = rect.y / size; row < (rect.y + rect.height) / size; row += 1) {
    for (let col = rect.x / size; col < (rect.x + rect.width) / size; col += 1) {
      map.steels[row * N_MAP.STEEL + col] = on
    }
  }
  map.version += 1
}

/**
 * Replace this scene's rules with versus rules. The scene must not have started (no tank spawned yet).
 *
 * `mirrored` (versus rules of 2026-11-03, the default for new games; old logs replay without it) makes the two sides
 * exact mirror images where the engine is not:
 * - its muzzle sits 6 px from a tank's left (or top) edge whichever way the tank faces, so P2's bullets would fly 1 px
 *   off the mirror image of P1's;
 * - its terrain lookups take a box's low edges as open and its high edges as closed (TerrainMap collectIndices), so a
 *   bullet flying down or right hits a wall it just touches and one flying up or left only one it overlaps: mirrored,
 *   P2's bullets would reach each brick layer a frame before P1's;
 * - P2's eagle, a steel block, would break when a bullet's swept box reaches it, while the engine's own eagle (P1's)
 *   breaks when a blast's spread reaches it;
 * - a turning tank snaps onto the 8-px grid by rounding half up (systems/movement.ts updateReserved), and whether a
 *   tank is on ice goes by the 16-px cell under its centre, a centre on a cell's edge counting as in the cell after
 *   it: at exact half cells and cell edges, mirrored tanks would snap and slide differently.
 * With it, each new bullet of P2's moves 1 px across its path (MIRROR_SHIFT_PX); the terrain lookups for a bullet of
 * P2's take its box 0.01 px toward the low edges (MIRROR_EDGE_PX: positions come in steps of 0.25 px, so this changes
 * only exact touches, which then count as they would for P1's mirror image), while the map edge, tanks and P1's eagle,
 * whose checks treat every side alike, see the bullet where it is; P2's eagle stops a bullet that touches it and
 * breaks as P1's does; P2's tank rounds half down when it snaps (mirrorReserved), and the ice lookup for it takes its
 * centre MIRROR_EDGE_PX toward the low edges.
 * fairPickups (with mirrored; found 2026-11-04 by a scripted tank playing itself): the engine gives a power-up to the
 * first player slot touching it, so when the tanks meet between the two power-ups of a pair, P1 takes both; with it,
 * a power-up both tanks touch in the same frame goes to the tank on whose side of the map it lies.
 */
export function applyVersusRules(
  scene: BattleScene,
  game: VersusGame = 'duel',
  hit: CollectHit = 'respawn',
  mirrored = false,
  fairPickups = false,
): void {
  // The engine marks these steps private; they are plain methods on the instance at run time.
  const s = scene as unknown as {
    players: { tank: unknown; flicker: { tank: { direction: Direction; tankId: number } } | null }[]
    applyHit(hit: { bullet: { side: string; tankId: number }; target: { side: string; alive: boolean; tankId: number } }): void
    killPlayer(slot: unknown): void
    spawnPlayer(slot: unknown): void
    borrowLives(input: unknown): void
    judge(): void
    applyPowerUp(name: PowerUpName, slot: unknown, tank: unknown): void
    drive(tank: { tankId: number }, controller: unknown, ctx: unknown, delta: number): void
    bullets: Bullet[]
  }
  s.borrowLives = () => {}
  // The environment decides how a versus game ends (versusResult, collectResult); the scene plays on until then.
  s.judge = () => {}
  const spawnPlayer = s.spawnPlayer.bind(s)
  // Which player each tank id belongs to, so a bullet is known as a player's own even after its tank is gone.
  const owner = new Map<number, number>()
  const own = (slot: unknown) => {
    const p = slot as (typeof s.players)[number]
    if (p.flicker != null) owner.set(p.flicker.tank.tankId, s.players.indexOf(p))
  }
  if (mirrored) {
    // A tank fires in the engine's drive step; P2's new bullets then move across their path onto the mirror image of
    // where P1's would leave (both the position and the last one, as for a bullet that has not moved yet).
    // Whose tank the scene is driving, for the ice lookup.
    let driving: number | undefined
    const drive = s.drive.bind(s)
    s.drive = (tank, controller, ctx, delta) => {
      const before = s.bullets.length
      driving = owner.get(tank.tankId)
      drive(tank, controller, ctx, delta)
      driving = undefined
      if (owner.get(tank.tankId) === 1) mirrorReserved(tank as unknown as Tank, (ctx as { world: CollisionWorld }).world)
      for (const b of s.bullets.slice(before)) {
        if (owner.get(b.tankId) !== 1) continue
        if (b.direction === 'up' || b.direction === 'down') b.x = b.lastX = b.x + MIRROR_SHIFT_PX
        else b.y = b.lastY = b.y + MIRROR_SHIFT_PX
      }
    }
    // The bullet update looks up the brick and steel each bullet's swept box reaches (systems/bullet.ts, step 4).
    const mirroredLookup = (lookup: (rect: Rect) => number[]) => (rect: Rect): number[] =>
      s.bullets.some((b) => owner.get(b.tankId) === 1 && sameRect(bulletMBR(b), rect))
        ? lookup({ ...rect, x: rect.x - MIRROR_EDGE_PX, y: rect.y - MIRROR_EDGE_PX })
        : lookup(rect)
    scene.map.brickIndicesIn = mirroredLookup(scene.map.brickIndicesIn.bind(scene.map))
    scene.map.steelIndicesIn = mirroredLookup(scene.map.steelIndicesIn.bind(scene.map))
    // A player's move asks whether the tank's centre is on ice (systems/movement.ts applyPlayerMove).
    const isSnowAt = scene.map.isSnowAt.bind(scene.map)
    scene.map.isSnowAt = (px: number, py: number): boolean =>
      driving === 1 ? isSnowAt(px - MIRROR_EDGE_PX, py - MIRROR_EDGE_PX) : isSnowAt(px, py)
  }
  if (mirrored && fairPickups) {
    // The engine hands each power-up to the first player slot whose tank touches it (BattleScene.handlePickup), so
    // when the tanks met between the two power-ups of a pair, P1 took both. Here a power-up both tanks touch in the
    // same frame goes to the tank on whose side of the map it lies: of it and its turned spot, the one nearer that
    // tank's eagle, or on the centre row the one to that tank's left. Every other pickup is the engine's.
    const t = scene as unknown as {
      players: { tank: Tank | null }[]
      powerUps: PowerUp[]
      audio: { play(sound: string): void }
      scorePopups: ScorePopup[]
      addScore(slot: unknown, amount: number): void
      applyPowerUp(name: PowerUpName, slot: unknown, tank: unknown): void
      handlePickup(): void
    }
    t.handlePickup = () => {
      // Who takes what is decided for the frame first, so taking one power-up never changes another's claim.
      const takes: [PowerUp, (typeof t.players)[number]][] = []
      for (const u of t.powerUps) {
        if (u.dead) continue
        const touching = t.players.filter((slot) => slot.tank != null && slot.tank.alive && testCollide(u.rect(), slot.tank.rect()))
        if (touching.length === 0) continue
        const q = turned(u)
        const p1Side = u.y > q.y || (u.y === q.y && u.x < q.x)
        takes.push([u, touching.length === 1 ? touching[0] : t.players[p1Side ? 0 : 1]])
      }
      for (const [u, slot] of takes) {
        u.dead = true
        t.audio.play('powerup_pick')
        t.addScore(slot, POWER_UP_SCORE)
        t.scorePopups.push(new ScorePopup(POWER_UP_SCORE, u.x, u.y))
        t.applyPowerUp(u.name, slot, slot.tank)
      }
    }
  }
  if (game === 'collect') {
    const counts: [number, number] = [0, 0]
    collected.set(scene, counts)
    // A power-up counts a point for whoever takes it and does nothing else.
    s.applyPowerUp = (_name, slot) => {
      counts[s.players.indexOf(slot as (typeof s.players)[number])] += 1
    }
    s.spawnPlayer = (slot) => {
      // Lives never run out: reappearing uses none.
      const p = slot as (typeof s.players)[number] & { state: { lives: number } }
      const lives = p.state.lives
      spawnPlayer(slot)
      p.state.lives = lives
      own(slot)
      if (p === s.players[1] && p.flicker != null) p.flicker.tank.direction = 'down'
    }
    if (hit === 'freeze') return // the co-op game's own rule: a player's bullet freezes the other player
    const applyHit = s.applyHit.bind(s)
    s.applyHit = (h) => {
      if (h.bullet.side === 'player' && h.target.side === 'player') {
        // A bullet from a player's earlier tank stops harmlessly at its new one.
        if (!h.target.alive || owner.get(h.bullet.tankId) === owner.get(h.target.tankId)) return
        const slot = s.players.find((p) => p.tank === h.target)
        if (slot != null) s.killPlayer(slot)
        return
      }
      applyHit(h)
    }
    return
  }
  const map = scene.map
  if (mirrored) {
    // P2's eagle as the engine's own (systems/bullet.ts): a bullet whose swept box touches it stops there (step 3), and
    // it breaks when the spread of a blast reaches it (step 5; each blast looks up the brick in its spread, on its
    // bullet as it lies where it blew up).
    const steelIndicesIn = map.steelIndicesIn
    map.steelIndicesIn = (rect: Rect): number[] => {
      const cells = steelIndicesIn(rect)
      if (!testCollide(TOP_EAGLE, rect) || !s.bullets.some((b) => !b.dead && sameRect(bulletMBR(b), rect))) return cells
      return [...new Set([...cells, ...[...TOP_EAGLE_CELLS].filter((c) => map.steels[c])])]
    }
    const brickIndicesIn = map.brickIndicesIn
    map.brickIndicesIn = (rect: Rect): number[] => {
      if (testCollide(TOP_EAGLE, rect) && s.bullets.some((b) => b.dead && sameRect(spreadBullet(b), rect))) topEagleHits.add(scene)
      return brickIndicesIn(rect)
    }
  } else {
    // The bullet update looks up the steel each bullet's swept box reaches; a lookup for a bullet's own box that
    // includes P2's eagle is that bullet hitting it. Other lookups (power-up spots, explosions) use other boxes.
    const steelIndicesIn = map.steelIndicesIn.bind(map)
    map.steelIndicesIn = (rect: Rect): number[] => {
      const cells = steelIndicesIn(rect)
      if (cells.some((c) => TOP_EAGLE_CELLS.has(c)) && s.bullets.some((b) => sameRect(bulletMBR(b), rect))) {
        topEagleHits.add(scene)
      }
      return cells
    }
  }
  const applyHit = s.applyHit.bind(s)
  s.applyHit = (hit) => {
    if (hit.bullet.side === 'player' && hit.target.side === 'player') {
      // A shield already stopped the bullet in the bullet system, as for any shot at a player.
      if (!hit.target.alive || owner.get(hit.bullet.tankId) === owner.get(hit.target.tankId)) return
      const slot = s.players.find((p) => p.tank === hit.target)
      if (slot != null) s.killPlayer(slot)
      return
    }
    applyHit(hit)
  }
  s.spawnPlayer = (slot) => {
    spawnPlayer(slot)
    own(slot)
    const p = slot as (typeof s.players)[number]
    if (p === s.players[1] && p.flicker != null) p.flicker.tank.direction = 'down'
  }
}

/**
 * Power-ups, a pair at a time: every POWER_UP_PAIR_MS of game time, a kind from VERSUS_POWER_UPS and a spot the
 * engine would choose for a power-up whose turned spot is one too, both drawn from `random` (seeded from the
 * episode's seed, apart from the engine's own randomness). The new pair replaces what is left of the last.
 */
export function updateVersusPowerUps(scene: BattleScene, random: () => number, lastPairAt: number): number {
  if (scene.time - lastPairAt < POWER_UP_PAIR_MS) return lastPairAt
  const valid = validPowerUpPositions(scene.map)
  const key = (p: { x: number; y: number }) => `${p.x},${p.y}`
  const ok = new Set(valid.map(key))
  const spots = valid.filter((p) => {
    const q = turned(p)
    return ok.has(key(q)) && (Math.abs(p.x - q.x) >= BLOCK_SIZE || Math.abs(p.y - q.y) >= BLOCK_SIZE)
  })
  const name = VERSUS_POWER_UPS[Math.floor(random() * VERSUS_POWER_UPS.length)]
  const spot = spots[Math.floor(random() * spots.length)]
  for (const p of scene.powerUps) p.dead = true
  scene.powerUps.length = 0
  if (spot != null) {
    const other = turned(spot)
    scene.powerUps.push(new PowerUp(name, spot.x, spot.y), new PowerUp(name, other.x, other.y))
  }
  return lastPairAt + POWER_UP_PAIR_MS
}

/** Spots for a pair of power-ups: where the engine would put one, whose turned spot is one too, apart from each other
 * and from the power-ups already on the map. */
/** The pairs of places a pair of power-ups can appear on this map, whatever is on it now (as pairSpots), each pair once. */
export function pairPlaces(map: TerrainMap): [{ x: number; y: number }, { x: number; y: number }][] {
  const valid = validPowerUpPositions(map)
  const key = (p: { x: number; y: number }) => `${p.x},${p.y}`
  const ok = new Set(valid.map(key))
  return valid
    .filter((p) => {
      const q = turned(p)
      return ok.has(key(q)) && (Math.abs(p.x - q.x) >= BLOCK_SIZE || Math.abs(p.y - q.y) >= BLOCK_SIZE) && (p.y < q.y || (p.y === q.y && p.x < q.x))
    })
    .map((p) => [p, turned(p)])
}

export function pairSpots(scene: BattleScene): { x: number; y: number }[] {
  const valid = validPowerUpPositions(scene.map)
  const key = (p: { x: number; y: number }) => `${p.x},${p.y}`
  const ok = new Set(valid.map(key))
  const apart = (p: { x: number; y: number }, q: { x: number; y: number }) =>
    Math.abs(p.x - q.x) >= BLOCK_SIZE || Math.abs(p.y - q.y) >= BLOCK_SIZE
  return valid.filter((p) => {
    const q = turned(p)
    return ok.has(key(q)) && apart(p, q) && scene.powerUps.every((u) => u.dead || (apart(p, u) && apart(q, u)))
  })
}

/**
 * The collect game's power-ups: every COLLECT_PAIR_MS of game time a new pair, at spots chosen as in
 * updateVersusPowerUps from `random`, added to those still on the map. The environment places the first pair as the game
 * starts (reset) and passes that time as lastPairAt.
 */
export function updateCollectPowerUps(scene: BattleScene, random: () => number, lastPairAt: number): number {
  // The scene's clock adds 1000/60 ms a tick, so allow for rounding: a pair is due on the tick its time comes.
  if (scene.time - lastPairAt < COLLECT_PAIR_MS - 1e-6) return lastPairAt
  const spots = pairSpots(scene)
  const name = COLLECT_PICTURES[Math.floor(random() * COLLECT_PICTURES.length)]
  const spot = spots[Math.floor(random() * spots.length)]
  if (spot != null) {
    const other = turned(spot)
    scene.powerUps.push(new PowerUp(name, spot.x, spot.y), new PowerUp(name, other.x, other.y))
  }
  return Math.max(0, lastPairAt + COLLECT_PAIR_MS)
}

/** The collect game: power-ups each player has taken. */
export function collectedCounts(scene: BattleScene): [number, number] {
  return [...(collected.get(scene) ?? [0, 0])] as [number, number]
}

/** The collect game, when the time runs out: more power-ups wins. */
export function collectResult(scene: BattleScene): VersusResult {
  const [a, b] = collectedCounts(scene)
  return a > b ? 'p1' : b > a ? 'p2' : 'draw'
}

const sameRect = (a: Rect, b: Rect): boolean => a.x === b.x && a.y === b.y && a.width === b.width && a.height === b.height

/**
 * With mirrored rules, P2's tank after each of its moves: the engine keeps in reserve where a turn will snap it, the
 * coordinate along its way rounded to the 8-px grid, toward the free side when only one side is free, else half up
 * (systems/movement.ts updateReserved). P1's mirror image rounds half up, so P2 rounds half down.
 */
function mirrorReserved(tank: Tank, world: CollisionWorld): void {
  const { axis } = getDirectionInfo(tank.direction)
  const reserved = axis === 'x' ? 'rx' : 'ry'
  const coord = tank[axis]
  if (coord % 8 !== 4 || tank[reserved] !== coord + 4) return
  tank[axis] = coord - 4
  const free = canTankMove(world, tank)
  tank[axis] = coord
  if (free) tank[reserved] = coord - 4
}

/** Has a bullet hit P2's eagle? */
export function hitTopEagle(scene: BattleScene): boolean {
  return topEagleHits.has(scene)
}

export type VersusResult = 'p1' | 'p2' | 'draw'

/** Who has won after this tick, or null while both are in the game. */
export function versusResult(scene: BattleScene, topEagleHit: boolean): VersusResult | null {
  const out = (i: number): boolean => {
    const p = (scene as unknown as {
      players: { tank: unknown; flicker: unknown; respawnTimer: number; state: { lives: number } }[]
    }).players[i]
    return p.tank == null && p.flicker == null && p.state.lives <= 0 && p.respawnTimer <= 0
  }
  const p1Lost = scene.map.eagleBroken || out(0)
  const p2Lost = topEagleHit || out(1)
  if (p1Lost && p2Lost) return 'draw'
  if (p1Lost) return 'p2'
  if (p2Lost) return 'p1'
  return null
}
