/**
 * Where the page gets its data. Locally (./play) it asks the dev server's /api routes. On the public site (a static
 * build with __STATIC_SITE__ defined, see the site repository's vite.config.ts) there is no server: the game list is
 * /games/index.json and each game is /games/<name>.gz, a gzipped copy of its run log. Live AI games and saving a
 * person's game need the local server and are switched off on the site.
 */
declare const __STATIC_SITE__: boolean | undefined

export const STATIC_SITE: boolean = typeof __STATIC_SITE__ !== 'undefined' && __STATIC_SITE__ === true

/** The text of a static game file: gzipped as stored, or already unpacked if the host sent it decoded. */
export async function fetchStaticLog(name: string): Promise<string | null> {
  const response = await fetch(`/games/${encodeURIComponent(name)}.gz`)
  if (response.status === 404) return null
  if (!response.ok) throw new Error(`could not read ${name} (${response.status})`)
  const bytes = new Uint8Array(await response.arrayBuffer())
  if (bytes[0] === 0x1f && bytes[1] === 0x8b) {
    const stream = new Blob([bytes]).stream().pipeThrough(new DecompressionStream('gzip'))
    return await new Response(stream).text()
  }
  return new TextDecoder().decode(bytes)
}
