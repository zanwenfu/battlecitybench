// The identity check in headless Chrome (test/identity-browser.ts) on the built site: its own Pyodide, its saved games,
// the Play page's code. A test page, never shipped, is served beside the built files from a temporary folder.
//
//   node scripts/run-identity-browser.mjs        (after scripts/build.mjs)
import { spawn } from 'node:child_process'
import { cpSync, mkdirSync, rmSync, writeFileSync } from 'node:fs'
import { createRequire } from 'node:module'
import { join, resolve } from 'node:path'
import { checkUnchanged, pythonFiles, REPO, SITE } from './pyfiles.mjs'

const require = createRequire(join(SITE, 'package.json'))
const { chromium } = require('playwright-core')
const esbuild = require(resolve(REPO, 'env/node_modules/esbuild'))
const root = resolve(process.env.IDENTITY_OUT ?? join(SITE, '.build/identity-browser'))
const port = Number(process.env.IDENTITY_PORT ?? 18081)

rmSync(root, { recursive: true, force: true })
mkdirSync(root, { recursive: true })
for (const part of ['pyodide', 'games']) cpSync(join(SITE, 'dist', part), join(root, part), { recursive: true })
const bundle = pythonFiles({ extra: ['bcb_check.py'] })
checkUnchanged(bundle)
writeFileSync(join(root, 'py-check.json'), JSON.stringify(bundle))
await esbuild.build({
  entryPoints: [join(SITE, 'test/identity-browser.ts')], outfile: join(root, 'identity.js'), bundle: true,
  format: 'esm', platform: 'browser', target: 'es2022', logLevel: 'warning',
})
writeFileSync(join(root, 'index.html'), '<!doctype html><meta charset="utf-8"><title>identity</title><body>running</body>' +
  '<script type="module" src="identity.js"></script>\n')

const server = spawn(process.execPath, [join(SITE, 'scripts/serve.mjs'), root, String(port)], { stdio: ['ignore', 'pipe', 'inherit'] })
await new Promise((ready) => server.stdout.once('data', ready))
const browser = await chromium.launch({ channel: 'chrome', headless: true, args: ['--host-resolver-rules=MAP * ~NOTFOUND, EXCLUDE 127.0.0.1'] })
let code = 1
try {
  const page = await browser.newPage()
  const started = Date.now()
  await page.goto(`http://127.0.0.1:${port}/index.html`)
  await page.waitForFunction(() => window.__identity != null, null, { timeout: 20 * 60 * 1000 })
  const result = await page.evaluate(() => window.__identity)
  if (result.error) console.log(`failed: ${result.error}`)
  else {
    for (const line of result.lines) console.log(line)
    console.log(JSON.stringify(result.counts))
    console.log(`in Chrome ${await browser.version()}, ${((Date.now() - started) / 1000).toFixed(1)} s`)
    code = result.counts.problems.length === 0 ? 0 : 1
  }
} finally {
  await browser.close()
  server.kill()
}
process.exit(code)
