// Bundles a tool with the game's engine, with the engine's random stream swapped for clonable_random.ts. Usage: node build.mjs ENV_DIR ENTRY.ts OUT.mjs
import { createRequire } from 'node:module'
import { resolve, dirname } from 'node:path'
import { fileURLToPath } from 'node:url'
const [envDir, entry, out] = process.argv.slice(2)
const esbuild = createRequire(resolve(envDir, 'package.json'))('esbuild')
const here = dirname(fileURLToPath(import.meta.url))
await esbuild.build({
  entryPoints: [entry], bundle: true, platform: 'node', format: 'esm', target: 'node18', outfile: out, logLevel: 'warning',
  plugins: [{ name: 'clonable-random', setup(b) {
    b.onResolve({ filter: /engine\/random$|^\.\/random$|^\.\.\/random$/ }, () => ({ path: resolve(here, 'clonable_random.ts') }))
  } }],
})
