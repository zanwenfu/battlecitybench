/** The engine's mulberry32 (battle-city/src/engine/random.ts), the same numbers in the same order, with its state where a copy can reach it. */
export interface ClonableRandom { (): number; state: number }

export function seededRandom(seed: number): ClonableRandom {
  const f = (() => {
    f.state = (f.state + 0x6d2b79f5) >>> 0
    let t = f.state
    t = Math.imul(t ^ (t >>> 15), t | 1)
    t ^= t + Math.imul(t ^ (t >>> 7), t | 61)
    return ((t ^ (t >>> 14)) >>> 0) / 4294967296
  }) as ClonableRandom
  f.state = seed >>> 0
  return f
}
