/**
 * Visitors' API keys. They live in this module's memory only, for as long as the page is open: never in localStorage,
 * sessionStorage, IndexedDB, a cookie, the URL, the game log, an error message or the console. A key leaves the page
 * only inside the request to its own provider (providers.ts).
 */
export type ProviderId = 'anthropic' | 'openai' | 'openrouter'

const held = new Map<ProviderId, string>()

export function setKey(provider: ProviderId, key: string): void {
  const clean = key.trim()
  if (clean === '') held.delete(provider)
  else held.set(provider, clean)
}

export function hasKey(provider: ProviderId): boolean {
  return held.has(provider)
}

/** Only providers.ts reads a key, to put it in the request's auth header. */
export function keyFor(provider: ProviderId): string | undefined {
  return held.get(provider)
}

export function forgetKeys(): void {
  held.clear()
}

/** Strings shaped like API keys or bearer tokens, from any provider. */
const KEY_SHAPES = [
  /\bsk-[A-Za-z0-9_-]{8,}/g,
  /\b(?:Bearer|bearer)\s+[A-Za-z0-9._~+/=-]{8,}/g,
  /\b[A-Za-z0-9_-]{40,}\b/g,
]

/** Text that may hold a key (a provider's error message), with every held key and anything key-shaped taken out. */
export function redact(text: string): string {
  let out = text
  for (const key of held.values()) {
    if (key.length >= 4) out = out.split(key).join('[your key]')
  }
  for (const shape of KEY_SHAPES) out = out.replace(shape, '[hidden]')
  return out
}
