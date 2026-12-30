/**
 * The identity check, in Node: do saved games of the study come out the same through the page's pipeline?
 *
 * For each log: the engine in TypeScript (env/src/env.ts, as the page runs it), the text from the study's Python on
 * Pyodide (bcb_web.Game, as the page runs it), and in place of the model, the answers the model gave, sent back as its
 * provider's JSON. Then every rebuilt line must equal the logged one: the rules, every turn's text byte for byte, the
 * decision read from each answer, the action, what the model was told happened, the checkpoint, and the summary.
 *
 *   node .build/identity.mjs <py-check.json> <log.jsonl[.gz]>...      (scripts/run-identity.mjs builds and runs it)
 *
 * Prints one line per log and a JSON total on the last line; exits 1 if anything differs.
 */
import { readFileSync } from 'node:fs'
import { gunzipSync } from 'node:zlib'
import { loadPyodide } from 'pyodide'
import { installPython, type PythonFiles } from '../src/play/python'
import { checkLog, countsJson, newCounts, type Json } from './identity-core'

function readLog(path: string): Json[] {
  const raw = readFileSync(path)
  const text = path.endsWith('.gz') ? gunzipSync(raw).toString('utf8') : raw.toString('utf8')
  return text.split('\n').filter((line) => line.trim() !== '').map((line) => JSON.parse(line))
}

async function main(): Promise<void> {
  const [filesPath, ...logs] = process.argv.slice(2)
  const files = JSON.parse(readFileSync(filesPath, 'utf8')) as PythonFiles
  const pyodide = await loadPyodide()
  const py = installPython(pyodide as never, files)
  const counts = newCounts()
  for (const log of logs) {
    const started = performance.now()
    const line = await checkLog(py, log.split('/').pop()!, readLog(log), counts)
    console.log(`${line} (${((performance.now() - started) / 1000).toFixed(1)} s)`)
  }
  console.log(JSON.stringify(countsJson(counts)))
  process.exit(counts.problems.length === 0 ? 0 : 1)
}

void main()
