/**
 * The identity check in the browser: the same check as identity.ts, run by Chrome on the built site's own Pyodide
 * (pyodide/), the saved games (games/) and the Play page's code, from a test page that is never part of the site
 * (scripts/run-identity-browser.mjs serves it beside a copy of dist). The result lands in window.__identity.
 */
import { fetchLogText } from '../src/logfile'
import { installPython, type PythonFiles } from '../src/play/python'
import { checkLog, countsJson, newCounts } from './identity-core'

declare global {
  interface Window {
    __identity?: { lines: string[]; counts: Record<string, unknown> } | { error: string }
  }
}

async function main(): Promise<void> {
  const base = new URL('pyodide/', document.baseURI).href
  const { loadPyodide } = (await import(/* @vite-ignore */ `${base}pyodide.mjs`)) as { loadPyodide(o: { indexURL: string }): Promise<unknown> }
  const pyodide = await loadPyodide({ indexURL: base })
  const files = (await (await fetch('py-check.json')).json()) as PythonFiles
  const py = installPython(pyodide as never, files)
  const index = (await (await fetch('games/index.json')).json()) as { games: { file: string; identity: boolean }[] }
  const counts = newCounts()
  const lines: string[] = []
  for (const game of index.games.filter((g) => g.identity)) {
    const text = await fetchLogText(`games/${game.file}`)
    const records = text.split('\n').filter((l) => l.trim() !== '').map((l) => JSON.parse(l))
    lines.push(await checkLog(py, game.file, records, counts))
    document.body.textContent = lines.join('\n')
  }
  window.__identity = { lines, counts: countsJson(counts) }
}

main().catch((error: unknown) => {
  window.__identity = { error: error instanceof Error ? `${error.message}\n${error.stack}` : String(error) }
})
