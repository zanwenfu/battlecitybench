/**
 * A deep copy of a running game, so a player can try moves without touching the game itself. Copies everything reachable: class instances keep
 * their classes, shared references stay shared. Functions are kept as they are, except the random stream, which gets its own copy.
 */
import { seededRandom, type ClonableRandom } from './clonable_random'

export function deepCopy<T>(root: T, shared?: Set<object>): T {
  const seen = new Map<object, object>()
  const walk = (v: any): any => {
    if (v === null) return v
    const type = typeof v
    if (type !== 'object' && type !== 'function') return v
    if (shared?.has(v)) return v
    const had = seen.get(v)
    if (had !== undefined) return had
    if (type === 'function') {
      if (typeof (v as ClonableRandom).state !== 'number') return v
      const r = seededRandom(0)
      r.state = (v as ClonableRandom).state
      seen.set(v, r)
      return r
    }
    if (Array.isArray(v)) {
      const out: any[] = new Array(v.length)
      seen.set(v, out)
      for (let i = 0; i < v.length; i += 1) out[i] = walk(v[i])
      return out
    }
    if (v instanceof Map) {
      const out = new Map()
      seen.set(v, out)
      for (const [k, x] of v) out.set(walk(k), walk(x))
      return out
    }
    if (v instanceof Set) {
      const out = new Set()
      seen.set(v, out)
      for (const x of v) out.add(walk(x))
      return out
    }
    if (ArrayBuffer.isView(v)) {
      const out = (v as any).slice()
      seen.set(v, out)
      return out
    }
    const out = Object.create(Object.getPrototypeOf(v))
    seen.set(v, out)
    for (const key of Object.keys(v)) out[key] = walk(v[key])
    return out
  }
  return walk(root)
}

/** Every function reachable from root that isn't a method on a class, with a path to it; and how many objects there are. */
export function survey(root: unknown): { functions: string[]; objects: number; byClass: Record<string, number> } {
  const seen = new Set<object>()
  const functions: string[] = []
  const byClass: Record<string, number> = {}
  const walk = (v: any, path: string): void => {
    if (v === null) return
    if (typeof v === 'function') {
      if (!seen.has(v)) { seen.add(v); functions.push(`${path} [${v.name || 'anonymous'}]${typeof v.state === 'number' ? ' random stream' : ''}`) }
      return
    }
    if (typeof v !== 'object' || seen.has(v)) return
    seen.add(v)
    const name = v.constructor?.name ?? 'null'
    byClass[name] = (byClass[name] ?? 0) + 1
    if (Array.isArray(v)) v.forEach((x, i) => walk(x, `${path}[${i}]`))
    else if (v instanceof Map) for (const [k, x] of v) { walk(k, `${path}<key>`); walk(x, `${path}<${String(k)}>`) }
    else if (v instanceof Set) { let i = 0; for (const x of v) walk(x, `${path}{${i++}}`) }
    else if (!ArrayBuffer.isView(v)) for (const key of Object.keys(v)) walk(v[key], `${path}.${key}`)
  }
  walk(root, 'env')
  return { functions, objects: seen.size, byClass }
}
