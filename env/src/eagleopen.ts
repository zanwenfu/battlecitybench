/**
 * The eagle's wall open (the coordination control, 18 Nov 2026; results/2026-11-18-coordination-control).
 *
 * The brick wall around the eagle is left open on the given sides: the strip of wall next to the eagle on that side,
 * 8 px thick and as wide as the eagle, has no brick or steel at the start, and keeps none for the whole game. The shovel
 * power-up still turns the rest of the wall to steel and back to brick, but leaves the open sides open. Everything else
 * is the engine's own, including bullets breaking the rest of the wall.
 *
 * The open strips are data on the map (`eagleOpenRects`), and the shovel's wrapper is a plain function that reads `this`
 * and holds only the engine's own shovelConvert, a method shared by every map. So a deep copy of a game (the search
 * players' simulated futures) carries the rule and acts on the copy. Nothing here is random.
 */
import { ITEM_SIZE_MAP, N_MAP } from '../../battle-city/src/engine/constants'

export const EAGLE_SIDES = ['top', 'left', 'right'] as const
export type EagleSide = (typeof EAGLE_SIDES)[number]

interface Rect {
  x: number
  y: number
  width: number
  height: number
}

/** The wall's strip on one side of the eagle, as the map's rangeIndices reads a rect (its far edges inclusive). */
function sideRect(eagle: { x: number; y: number }, side: EagleSide): Rect {
  if (side === 'top') return { x: eagle.x, y: eagle.y - 8, width: 15, height: 7 }
  if (side === 'left') return { x: eagle.x - 8, y: eagle.y, width: 7, height: 15 }
  return { x: eagle.x + 16, y: eagle.y, width: 7, height: 15 }
}

/** Clears every brick and steel cell of the open strips of a map. */
// eslint-disable-next-line @typescript-eslint/no-explicit-any
function clearOpenSides(map: any): void {
  for (const r of map.eagleOpenRects as Rect[]) {
    for (const t of map.rangeIndices(N_MAP.BRICK, ITEM_SIZE_MAP.BRICK, r) as number[]) map.bricks[t] = false
    for (const t of map.rangeIndices(N_MAP.STEEL, ITEM_SIZE_MAP.STEEL, r) as number[]) map.steels[t] = false
  }
  map.version += 1
}

/** Open the eagle's wall on these sides, on a scene that has not started yet. */
export function openEagleWall(scene: unknown, sides: readonly EagleSide[]): void {
  // eslint-disable-next-line @typescript-eslint/no-explicit-any
  const map = (scene as any).map
  if (map == null || map.eagle == null) throw new Error('the stage has no eagle')
  const engineShovel = Object.getPrototypeOf(map).shovelConvert as (mode: string, excludes: Rect[]) => void
  if (typeof engineShovel !== 'function') throw new Error('the engine has no shovelConvert to wrap')
  map.eagleOpenRects = sides.map((side) => sideRect(map.eagle, side))
  // eslint-disable-next-line @typescript-eslint/no-explicit-any
  map.shovelConvert = function eagleOpenShovel(this: any, mode: string, excludes: Rect[]): void {
    engineShovel.call(this, mode, excludes)
    clearOpenSides(this)
  }
  clearOpenSides(map)
}

/** The sides, checked: a non-empty list of distinct sides from EAGLE_SIDES. */
export function eagleSides(value: unknown): EagleSide[] {
  if (!Array.isArray(value) || value.length === 0) throw new Error('eagleOpen must be a non-empty list of sides')
  for (const side of value) {
    if (!(EAGLE_SIDES as readonly string[]).includes(side)) throw new Error(`eagleOpen: unknown side ${JSON.stringify(side)}; use top, left or right`)
  }
  if (new Set(value).size !== value.length) throw new Error('eagleOpen: a side is listed twice')
  return [...value] as EagleSide[]
}
