// Bundle a TypeScript entry (and the engine it imports) for Node with the repository's esbuild (env/node_modules).
import { createRequire } from 'node:module'
import { resolve } from 'node:path'
import { REPO } from './pyfiles.mjs'

const require = createRequire(import.meta.url)

export async function bundleForNode(entry, outfile) {
  const esbuild = require(resolve(REPO, 'env/node_modules/esbuild'))
  await esbuild.build({
    entryPoints: [entry],
    outfile,
    bundle: true,
    platform: 'node',
    format: 'esm',
    target: 'node20',
    external: ['pyodide', 'playwright-core'],
    logLevel: 'warning',
  })
  return outfile
}
