// Build the static site into site/dist: the three pages (Vite, with the tools in env/node_modules), Pyodide's core files
// from the pinned npm package, the study's Python modules (checked byte for byte against python/), the saved games
// (public/games, from scripts/curate.py), the licences, and a _headers file for hosts that read one. Then it reports the
// sizes and runs the anonymity scan.
//
//   node scripts/build.mjs            (from site/; `npm run build`)
import { copyFileSync, existsSync, mkdirSync, readFileSync, readdirSync, statSync, writeFileSync } from 'node:fs'
import { join, resolve } from 'node:path'
import { pathToFileURL } from 'node:url'
import { gzipSync } from 'node:zlib'
import { contentSecurityPolicy } from './csp.mjs'
import { REPO, SITE, checkUnchanged, pythonFiles } from './pyfiles.mjs'
import { scan } from './scan.mjs'

const dist = resolve(SITE, 'dist')
const vite = await import(pathToFileURL(resolve(REPO, 'env/node_modules/vite/dist/node/index.js')).href)
await vite.build({ configFile: resolve(SITE, 'vite.config.ts'), logLevel: 'warn' })

// Pyodide: only what loading the interpreter and its standard library needs.
const pyodideDir = resolve(SITE, 'node_modules/pyodide')
const pyodideVersion = JSON.parse(readFileSync(join(pyodideDir, 'package.json'), 'utf8')).version
mkdirSync(join(dist, 'pyodide'), { recursive: true })
for (const file of ['pyodide.mjs', 'pyodide.asm.js', 'pyodide.asm.wasm', 'python_stdlib.zip', 'pyodide-lock.json']) {
  copyFileSync(join(pyodideDir, file), join(dist, 'pyodide', file))
}

// The study's Python, unchanged, and the site's driver.
const bundle = pythonFiles()
const checked = checkUnchanged(bundle)
mkdirSync(join(dist, 'py'), { recursive: true })
writeFileSync(join(dist, 'py/files.json'), JSON.stringify(bundle))

// Licences of the code the pages run.
const licence = (title, path, note = '') => {
  const text = path != null && existsSync(path) ? readFileSync(path, 'utf8').trim() : ''
  return `== ${title} ==\n${note}${note && text ? '\n\n' : ''}${text}\n`
}
const modules = resolve(REPO, 'env/node_modules')
writeFileSync(join(dist, 'licenses.txt'), [
  'The code these pages run, besides the benchmark\'s own, and its licences.\n',
  licence('battle-city (the game engine and its graphics), run unmodified', resolve(REPO, 'battle-city/LICENSE'),
    'https://github.com/feichao93/battle-city'),
  licence(`Pyodide ${pyodideVersion} (Python in the browser)`, null,
    'Mozilla Public License 2.0. Source: https://github.com/pyodide/pyodide. It includes CPython (Python Software Foundation License).'),
  licence('pixi.js (drawing)', join(modules, 'pixi.js/LICENSE')),
  ...['@pixi/colord', 'earcut', 'eventemitter3', 'parse-svg-path', 'ismobilejs', 'tiny-lru', 'gifuct-js', '@xmldom/xmldom']
    .filter((name) => existsSync(join(modules, name)))
    .map((name) => licence(`${name} (used by pixi.js)`, ['LICENSE', 'LICENSE.md', 'license', 'LICENSE.txt']
      .map((f) => join(modules, name, f)).find((f) => existsSync(f)),
      `License: ${JSON.parse(readFileSync(join(modules, name, 'package.json'), 'utf8')).license ?? 'see the package'}`)),
].join('\n'))

// For hosts that read a _headers file (Netlify, Cloudflare Pages): the same policy as the pages' meta tags, plus what a
// meta tag can't say (framing). Hosts without one still get the meta tags.
const common = ['  X-Content-Type-Options: nosniff', '  Referrer-Policy: no-referrer', '  X-Frame-Options: DENY',
  '  Permissions-Policy: camera=(), microphone=(), geolocation=(), payment=()', '  Cross-Origin-Opener-Policy: same-origin']
// Each page's policy only on its own paths (with and without .html), never on a wildcard: some hosts merge every rule
// that matches, and two policies on one page would forbid what either forbids.
const headers = ['/*', ...common, '']
for (const [page, paths] of [['index', ['/', '/index.html', '/index']], ['watch', ['/watch.html', '/watch']], ['play', ['/play.html', '/play']]]) {
  for (const path of paths) headers.push(path, `  Content-Security-Policy: ${contentSecurityPolicy(page)}; frame-ancestors 'none'`, '')
}
headers.push('/pyodide/*.wasm', '  Content-Type: application/wasm', '')
writeFileSync(join(dist, '_headers'), headers.join('\n'))

// Sizes: what each page loads first, Pyodide (loaded when a game starts), the saved games.
function files(dir) {
  return readdirSync(dir, { withFileTypes: true }).flatMap((e) => (e.isDirectory() ? files(join(dir, e.name)) : [join(dir, e.name)]))
}
const all = files(dist)
const size = (paths) => paths.reduce((sum, p) => sum + statSync(p).size, 0)
const packed = (paths) => paths.reduce((sum, p) => sum + gzipSync(readFileSync(p), { level: 9 }).length, 0)
const mb = (n) => `${(n / 1e6).toFixed(2)} MB`
const report = {}
for (const page of ['index', 'watch', 'play']) {
  const html = readFileSync(join(dist, `${page}.html`), 'utf8')
  const refs = [...html.matchAll(/(?:src|href)="\.\/(assets\/[^"]+)"/g)].map((m) => join(dist, m[1]))
  const first = [join(dist, `${page}.html`), ...refs]
  report[page] = { files: first.length, bytes: size(first), gzip: packed(first) }
}
const pyo = all.filter((p) => p.includes('/pyodide/')).concat(join(dist, 'py/files.json'))
report.python = { bytes: size(pyo), gzip: packed(pyo) }
const games = all.filter((p) => p.includes('/games/'))
report.games = { files: games.length, bytes: size(games) }
report.total = { files: all.length, bytes: size(all) }
writeFileSync(join(SITE, '.build-report.json'), JSON.stringify(report, null, 1))
console.log(`study modules byte-identical to python/: ${checked}; Pyodide ${pyodideVersion}`)
for (const page of ['index', 'watch', 'play']) {
  // The map files load right after these; test/e2e.mjs measures everything a page fetches.
  console.log(`${page}.html and the files it names: ${report[page].files} files, ${mb(report[page].bytes)} (${mb(report[page].gzip)} gzipped)`)
}
console.log(`Python on the Play page (Pyodide + the study's modules, loaded when a game starts): ${mb(report.python.bytes)} (${mb(report.python.gzip)} gzipped)`)
console.log(`saved games: ${report.games.files - 1} logs + index, ${mb(report.games.bytes)}`)
console.log(`whole site: ${report.total.files} files, ${mb(report.total.bytes)}`)

const findings = scan([dist, resolve(SITE, 'public/games')])
if (findings.length > 0) {
  console.error(`anonymity scan: ${findings.length} findings`)
  for (const f of findings.slice(0, 40)) console.error(`  ${f}`)
  process.exit(1)
}
console.log('anonymity scan: clean')
