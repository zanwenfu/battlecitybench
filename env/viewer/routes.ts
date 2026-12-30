/**
 * The pages' addresses: / (home), /watch (the games), /game/<name> (one game), /new (the local app's setup) and the
 * play page. Older links wrote them after a "#" (/#/watch); those still work and turn into the plain address.
 */

/** A game's address: its short public name when it has one ("claude-opus-5-5-map-14"), else its log's file name. */
export function gamePath(game: { name: string; slug?: string }): string {
  return `/game/${encodeURIComponent(game.slug ?? game.name)}`
}

/** "/watch?all=1" for the page's address now, reading an old "#/watch?all=1" address too. */
export function currentPath(): string {
  return location.hash.startsWith('#/') ? location.hash.slice(1) : `${location.pathname}${location.search}`
}

/** Whether a link stays inside this page (the play page and outside links load normally). */
export function isAppPath(path: string): boolean {
  return path === '/' || path === '/watch' || path === '/new' || path.startsWith('/game/')
}
