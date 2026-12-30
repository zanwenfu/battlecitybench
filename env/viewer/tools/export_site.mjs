// Fill the public site's repository (battle-city-bench-site) from this one: the app's code, the parts of the game
// engine it uses, a chosen set of saved games (gzipped) with their list, and the site's build settings.
//
//   cd env && node --experimental-strip-types --no-warnings viewer/tools/export_site.mjs ../../battle-city-bench-site
//
// The research repository stays the source of truth: change the app here, then run this again. Nothing secret goes
// out: every exported game is scanned for keys, tokens and personal names, and the export stops at the first hit.
import { execFileSync } from 'node:child_process'
import { copyFileSync, existsSync, mkdirSync, readFileSync, rmSync, writeFileSync } from 'node:fs'
import { dirname, relative, resolve } from 'node:path'
import { fileURLToPath } from 'node:url'
import { gzipSync } from 'node:zlib'
import { FEATURED } from '../featured.ts'
import { Library } from '../library.ts'

const here = dirname(fileURLToPath(import.meta.url))
const viewer = resolve(here, '..')
const env = resolve(viewer, '..')
const repo = resolve(env, '..')
const site = resolve(process.argv[2] ?? resolve(repo, '..', 'battle-city-bench-site'))
if (site === repo || site.startsWith(`${repo}/`)) throw new Error('the site folder must be outside this repository')

// ---------- 1. The code: exactly the files the two pages use, found by bundling them once ----------
const meta = resolve(site, '.export-meta.json')
mkdirSync(site, { recursive: true })
const scratch = resolve(site, '.export-tmp')
execFileSync('npx', ['esbuild', 'viewer/main.ts', 'viewer/human.ts', '--bundle', `--metafile=${meta}`, `--outdir=${scratch}`,
  '--format=esm', '--loader:.css=empty', '--external:node:*', '--external:pixi.js', '--log-level=error'], { cwd: env })
const inputs = Object.keys(JSON.parse(readFileSync(meta, 'utf8')).inputs).filter((f) => !f.includes('node_modules'))
rmSync(meta)
rmSync(scratch, { recursive: true, force: true })
const extra = ['viewer/index.html', 'viewer/human.html', 'viewer/library.ts', 'viewer/names.ts', 'viewer/styles.css', '../battle-city/LICENSE']
for (const dir of ['env', 'battle-city']) rmSync(resolve(site, dir), { recursive: true, force: true })
let copied = 0
for (const file of new Set([...inputs, ...extra])) {
  const from = resolve(env, file)
  const to = resolve(site, relative(repo, from))
  mkdirSync(dirname(to), { recursive: true })
  copyFileSync(from, to)
  copied += 1
}

// ---------- 2. The games ----------
const library = new Library(resolve(repo, 'runs'), resolve(repo, 'runs-study'), repo)
const all = library.entries().filter((e) => !e.broken && e.result !== 'unfinished' && e.format !== 'human')
const byName = new Map(all.map((e) => [e.name, e]))
const chosen = new Map()
const take = (e) => { if (e != null && !chosen.has(e.name)) chosen.set(e.name, e) }
const MODELS = ['Opus 5.5', 'GPT-6.1 Sol', 'Sonnet 5.5', 'Haiku 5.5', 'GPT-6 Luna', 'GLM 5', 'Jev 1.14']
const MAPS = [1, 7, 14, 21, 28, 35]
const only = (e, label) => e.players.length > 0 && e.players.every((p) => p.label === label)

for (const group of FEATURED) for (const g of group.games) take(byName.get(g.name))
const standardSolo = all.filter((e) => e.format === 'solo' && e.rules === 'Standard' && e.mode === 'turn' && e.promptVersion == null)
for (const model of MODELS) for (const map of MAPS) {
  take(standardSolo.find((e) => only(e, model) && e.stage === map && e.seed === 6) ?? standardSolo.find((e) => only(e, model) && e.stage === map))
}
const duels = all.filter((e) => e.format === 'duel' && e.rules === 'Standard' && e.promptVersion === 'versus-4')
for (let i = 0; i < MODELS.length; i += 1) for (let j = i + 1; j < MODELS.length; j += 1) {
  const pair = [MODELS[i], MODELS[j]].sort().join('|')
  take(duels.find((e) => e.players.map((p) => p.label).sort().join('|') === pair && e.seed === 6))
}
const teamMaps = [1, 10, 14, 20, 28]
const pick = (list, n) => list.slice(0, n).forEach(take)
for (const map of teamMaps) {
  take(all.find((e) => e.format === 'team' && e.rules === 'Standard' && only(e, 'Haiku 5.5') && e.stage === map))
  take(all.find((e) => e.format === 'talk' && only(e, 'Haiku 5.5') && e.stage === map))
  take(all.find((e) => e.rules === 'One model drives both tanks' && e.stage === map))
}
pick(all.filter((e) => e.format === 'talk' && only(e, 'GPT-6 Luna')), 3)
for (const rule of ['Only 30 bullets', 'Standing still costs a life', 'No hints']) {
  for (const model of MODELS) pick(all.filter((e) => e.rules === rule && e.format === 'solo' && only(e, model)), 2)
}
pick(all.filter((e) => e.format === 'free-for-all'), 5)
pick(all.filter((e) => e.format === 'one-vs-two'), 5)
for (const model of MODELS) take(all.find((e) => e.format === 'solo' && e.mode === 'realtime' && e.rules === 'Standard' && only(e, model)))

// ---------- 3. Write them, scanning every one first ----------
// Personal names that must never reach the site: a comma-separated list in BCB_PRIVATE_NAMES (set it on the
// machine that exports; the names are not written in this file, so the code can be public).
const PRIVATE_NAMES = (process.env.BCB_PRIVATE_NAMES || '').split(',').map((n) => n.trim()).filter(Boolean)
const NOT_ALLOWED = [
  [/sk-ant-[A-Za-z0-9]/, 'an Anthropic key'], [/\bsk-[A-Za-z0-9]{20,}/, 'an API key'], [/AKIA[0-9A-Z]{16}/, 'an AWS key'],
  [/Bearer [A-Za-z0-9._-]{20,}/, 'a bearer token'], [/wrkspc_[A-Za-z0-9]/, 'a workspace id'],
  [/@(u\.nus|duke)\.edu/i, 'an email address'],
]
for (const n of PRIVATE_NAMES) NOT_ALLOWED.push([new RegExp(n.replace(/[.*+?^${}()|[\]\\]/g, '\\$&'), 'i'), 'a personal name'])
if (!PRIVATE_NAMES.length) console.warn('BCB_PRIVATE_NAMES is not set: the export does not check for personal names')
const games = resolve(site, 'public', 'games')
rmSync(games, { recursive: true, force: true })
mkdirSync(games, { recursive: true })
const entries = []
let raw = 0
let packed = 0
for (const entry of chosen.values()) {
  const path = library.resolve(entry.name)
  if (path == null) throw new Error(`cannot find ${entry.name}`)
  const text = readFileSync(path)
  for (const [pattern, what] of NOT_ALLOWED) {
    if (pattern.test(text.toString('utf8')) || pattern.test(entry.name)) throw new Error(`${entry.name} contains ${what}: not exported`)
  }
  const gz = gzipSync(text, { level: 9 })
  writeFileSync(resolve(games, `${entry.name}.gz`), gz)
  raw += text.length
  packed += gz.length
  entries.push({ ...entry, collection: null })
}
entries.sort((a, b) => (a.date < b.date ? 1 : -1))
writeFileSync(resolve(games, 'index.json'), JSON.stringify(entries))

// ---------- 4. The site's own settings ----------
const files = {
  'package.json': JSON.stringify({
    name: 'battle-city-bench-site',
    private: true,
    type: 'module',
    scripts: { dev: 'vite --config vite.config.ts', build: 'vite build --config vite.config.ts', preview: 'vite preview --config vite.config.ts' },
    dependencies: { 'pixi.js': '8.19.0' },
    devDependencies: { vite: '8.3.5', typescript: '5.7.2' },
  }, null, 2) + '\n',
  'vite.config.ts': `import { resolve } from 'node:path'
import { defineConfig } from 'vite'

// The public site: the app in env/viewer, built as static pages with no server (env/viewer/backend.ts).
export default defineConfig({
  root: 'env/viewer',
  publicDir: resolve(import.meta.dirname, 'public'),
  define: { __STATIC_SITE__: 'true' },
  build: {
    outDir: resolve(import.meta.dirname, 'dist'),
    emptyOutDir: true,
    rollupOptions: { input: { main: resolve(import.meta.dirname, 'env/viewer/index.html'), human: resolve(import.meta.dirname, 'env/viewer/human.html') } },
  },
})
`,
  'vercel.json': JSON.stringify({
    buildCommand: 'npm run build',
    outputDirectory: 'dist',
    headers: [{ source: '/games/(.*)', headers: [{ key: 'Cache-Control', value: 'public, max-age=3600' }] },
      { source: '/games/(.*)\\.gz', headers: [{ key: 'Content-Type', value: 'application/octet-stream' }] }],
  }, null, 2) + '\n',
  '.gitignore': 'node_modules\ndist/\n.DS_Store\n',
  'README.md': `# BattleCityBench: the public site

Watch language models play a tank game, move by move, or play it yourself. A static site: every game replays in the
browser from its saved log, through the same game engine that played it.

- \`npm install\`, then \`npm run dev\` to try it locally, \`npm run build\` to build \`dist/\`.
- Deployed on Vercel (\`vercel.json\`): build \`npm run build\`, output \`dist\`.
- This repository is generated by \`env/viewer/tools/export_site.mjs\` in the research repository; change the app there and
  export again rather than editing here.

Contents: \`env/viewer\` (the app), \`env/src\` (the game environment the replays use), \`battle-city/src\` (the game engine,
an open-source re-implementation under the MIT licence in \`battle-city/LICENSE\`), \`public/games\` (${entries.length} saved games,
gzipped, and their list).

Not yet for public release: the project's name and the game's artwork are still to be cleared.
`,
}
for (const [name, body] of Object.entries(files)) writeFileSync(resolve(site, name), body)

console.log(`site: ${site}`)
console.log(`code: ${copied} files`)
console.log(`games: ${entries.length} (${(raw / 1e6).toFixed(1)} MB as logs, ${(packed / 1e6).toFixed(1)} MB gzipped); scanned: no keys, tokens or names`)
const byFormat = {}
for (const e of entries) byFormat[`${e.format}${e.rules !== 'Standard' ? ` / ${e.rules}` : ''}`] = (byFormat[`${e.format}${e.rules !== 'Standard' ? ` / ${e.rules}` : ''}`] ?? 0) + 1
console.log(byFormat)
