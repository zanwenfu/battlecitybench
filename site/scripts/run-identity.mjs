// The identity check in Node (test/identity.ts): saved v1.2 games replayed through the page's pipeline must give the
// logged text, decisions and actions byte for byte.
//
//   node scripts/run-identity.mjs <log.jsonl[.gz]>...        default: the curated games in public/games
import { spawnSync } from 'node:child_process'
import { mkdirSync, readFileSync, writeFileSync } from 'node:fs'
import { resolve } from 'node:path'
import { bundleForNode } from './node-bundle.mjs'
import { SITE, checkUnchanged, pythonFiles } from './pyfiles.mjs'

const build = resolve(SITE, '.build')
mkdirSync(build, { recursive: true })
const bundle = pythonFiles({ extra: ['bcb_check.py'] })
console.log(`study modules byte-identical to the repository's: ${checkUnchanged(bundle)}`)
const files = resolve(build, 'py-check.json')
writeFileSync(files, JSON.stringify(bundle))
const script = await bundleForNode(resolve(SITE, 'test/identity.ts'), resolve(build, 'identity.mjs'))

let logs = process.argv.slice(2)
if (logs.length === 0) {
  // The curated games that are turn-mode v1.2 LLM games (the reference players and Jev answer in other ways).
  const index = JSON.parse(readFileSync(resolve(SITE, 'public/games/index.json'), 'utf8'))
  logs = index.games.filter((g) => g.identity).map((g) => resolve(SITE, 'public/games', g.file))
}
const run = spawnSync('nice', ['-n', '10', process.execPath, script, files, ...logs], { stdio: 'inherit' })
process.exit(run.status ?? 1)
