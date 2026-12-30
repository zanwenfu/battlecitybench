// End-to-end test of the built site in headless Chrome, with a fake model provider and no real key.
//
//   node test/e2e.mjs            (after `node scripts/build.mjs`; needs Google Chrome, Python 3 and openssl)
//
// Chrome resolves the three providers' API hosts to the local fake provider (test/fake_provider.py, HTTPS with a
// throwaway certificate) and every other host name to nothing, so nothing can leave the machine, while the page runs its
// real requests to https://api.anthropic.com, https://api.openai.com and https://openrouter.ai, CORS preflights included.
// It plays full games (alone and as teams, on all three providers), checks each game's log with the Python replay, reads
// the browser's network log, and looks for the test key everywhere it must not be. Also: the spending cap, Stop, a key
// the provider refuses, the Watch page and the home page, and the security policy refusing other destinations.
import { spawn, spawnSync } from 'node:child_process'
import { randomBytes } from 'node:crypto'
import { existsSync, mkdirSync, readFileSync, writeFileSync } from 'node:fs'
import { createRequire } from 'node:module'
import { dirname, join, resolve } from 'node:path'
import { fileURLToPath } from 'node:url'

const SITE = resolve(dirname(fileURLToPath(import.meta.url)), '..')
const REPO = resolve(SITE, '..')
const require = createRequire(join(SITE, 'package.json'))
const { chromium } = require('playwright-core')

const OUT = resolve(process.env.E2E_OUT ?? join(SITE, '.build/e2e'))
const SITE_PORT = Number(process.env.E2E_SITE_PORT ?? 18080)
const FAKE_PORT = Number(process.env.E2E_FAKE_PORT ?? 18443)
const ORIGIN = `http://127.0.0.1:${SITE_PORT}`
// A throwaway test key: not a real key of any provider, and not shaped like one.
const KEY = `test-key-not-real-${randomBytes(6).toString('hex')}`
const PROVIDER_ORIGINS = ['https://api.anthropic.com', 'https://api.openai.com', 'https://openrouter.ai']
const results = { games: [], checks: [], network: {}, failures: [] }

function check(name, ok, detail = '') {
  results.checks.push({ name, ok, detail })
  if (!ok) results.failures.push(`${name}${detail ? `: ${detail}` : ''}`)
  console.log(`${ok ? 'PASS' : 'FAIL'} ${name}${detail ? ` (${detail})` : ''}`)
}

mkdirSync(OUT, { recursive: true })
const tls = join(OUT, 'tls')
if (!existsSync(join(tls, 'cert.pem'))) {
  mkdirSync(tls, { recursive: true })
  const made = spawnSync('openssl', ['req', '-x509', '-newkey', 'rsa:2048', '-nodes', '-keyout', join(tls, 'key.pem'),
    '-out', join(tls, 'cert.pem'), '-days', '2', '-subj', '/CN=fake-provider',
    '-addext', 'subjectAltName=DNS:api.anthropic.com,DNS:api.openai.com,DNS:openrouter.ai'], { stdio: 'ignore' })
  if (made.status !== 0) throw new Error('openssl could not make the test certificate')
}
const fakeLog = join(OUT, 'fake-provider-requests.jsonl')
const siteLog = join(OUT, 'site-requests.log')
writeFileSync(fakeLog, '')
writeFileSync(siteLog, '')

const children = []
function start(command, args, ready) {
  const child = spawn(command, args, { stdio: ['ignore', 'pipe', 'pipe'] })
  children.push(child)
  return new Promise((resolve, reject) => {
    const timer = setTimeout(() => reject(new Error(`${command} did not start`)), 15000)
    child.stdout.on('data', (data) => {
      if (String(data).includes(ready)) {
        clearTimeout(timer)
        resolve(child)
      }
    })
    child.on('exit', (code) => reject(new Error(`${command} exited with ${code}`)))
  })
}
function stopChildren() {
  for (const child of children) if (child.exitCode == null) child.kill()
}
process.on('exit', stopChildren)

await start(process.execPath, [join(SITE, 'scripts/serve.mjs'), join(SITE, 'dist'), String(SITE_PORT), `--log=${siteLog}`], 'serving')
await start('python3', ['-I', join(SITE, 'test/fake_provider.py'), '--port', String(FAKE_PORT), '--cert', join(tls, 'cert.pem'),
  '--key', join(tls, 'key.pem'), '--log', fakeLog, '--expect-key', KEY], 'fake provider')

const browser = await chromium.launch({
  channel: 'chrome',
  headless: true,
  args: [
    `--host-resolver-rules=${['api.anthropic.com', 'api.openai.com', 'openrouter.ai'].map((h) => `MAP ${h} 127.0.0.1:${FAKE_PORT}`).join(', ')}, MAP * ~NOTFOUND, EXCLUDE 127.0.0.1`,
  ],
})
// The fake provider's certificate is self-made; only these test pages see it.
const context = await browser.newContext({ ignoreHTTPSErrors: true, acceptDownloads: true })
await context.addInitScript(() => {
  window.__violations = []
  document.addEventListener('securitypolicyviolation', (e) => window.__violations.push(`${e.violatedDirective} ${e.blockedURI}`))
})

const network = []
const consoleLines = []
async function watchPage(page, label) {
  const cdp = await context.newCDPSession(page)
  await cdp.send('Network.enable')
  const byId = new Map()
  cdp.on('Network.requestWillBeSent', (e) => {
    const entry = { page: label, url: e.request.url, method: e.request.method, type: e.type, headers: e.request.headers }
    byId.set(e.requestId, entry)
    network.push(entry)
  })
  cdp.on('Network.responseReceived', (e) => {
    const entry = byId.get(e.requestId)
    if (entry != null) Object.assign(entry, { status: e.response.status, ip: e.response.remoteIPAddress, port: e.response.remotePort })
  })
  cdp.on('Network.loadingFailed', (e) => {
    const entry = byId.get(e.requestId)
    if (entry != null) Object.assign(entry, { failed: e.errorText, blocked: e.blockedReason ?? null, cors: e.corsErrorStatus?.corsError ?? null })
  })
  page.on('console', (m) => consoleLines.push(`${label} ${m.type()}: ${m.text()}`))
  page.on('pageerror', (e) => consoleLines.push(`${label} pageerror: ${e.message}`))
}

/** Set up and play one game on the Play page; returns what the page and the log say. */
async function playGame(spec) {
  const page = await context.newPage()
  await watchPage(page, spec.name)
  await page.goto(`${ORIGIN}/play.html`)
  if (spec.team) await page.click('input[name="players"][value="team"]') // the radio lies over its label's text
  await page.selectOption('#model-p1', spec.p1)
  if (spec.team) await page.selectOption('#model-p2', spec.p2)
  await page.selectOption('#map', String(spec.map))
  await page.fill('#seed', String(spec.seed))
  await page.fill('#cap', String(spec.cap ?? 5))
  for (const provider of spec.providers) {
    await page.fill(`#keys input[data-provider="${provider}"]`, spec.badKey ? 'a-wrong-test-key' : KEY)
  }
  const started = Date.now()
  await page.click('#play')
  if (spec.speed != null) await page.click(`[data-speed="${spec.speed}"]`)
  if (spec.stopAfterTurns != null) {
    await page.waitForFunction((n) => document.querySelectorAll('#feed .move').length >= n, spec.stopAfterTurns, { timeout: 120000 })
    // A game that already ended has no Stop button: then the check below fails, saying how the game ended.
    await page.click('#stop', { timeout: 5000 }).catch(() => undefined)
  }
  if (spec.instantAfterTurns != null) {
    // While a turn is being shown at 1x: switching to "At once" then must not leave the turn waiting for a frame.
    await page.waitForFunction((n) => document.querySelectorAll('#feed .move').length >= n, spec.instantAfterTurns, { timeout: 120000 })
    await page.click('[data-speed="0"]')
  }
  await page.waitForSelector('#result:not([hidden])', { timeout: 5 * 60 * 1000 })
  await page.waitForFunction(() => document.getElementById('sync').textContent !== '' || document.getElementById('result-error').textContent !== '', null, { timeout: 60000 }).catch(() => undefined)
  const seen = await page.evaluate(() => ({
    status: document.getElementById('status').textContent,
    title: document.getElementById('result-title').textContent,
    detail: document.getElementById('result-detail').textContent,
    error: document.getElementById('result-error').textContent,
    sync: document.getElementById('sync').textContent,
    cards: document.querySelectorAll('#feed .move').length,
    inputs: [...document.querySelectorAll('input')].map((i) => i.value),
    html: document.documentElement.outerHTML,
    url: location.href,
    storage: { local: localStorage.length, session: sessionStorage.length, cookie: document.cookie },
    violations: window.__violations,
  }))
  const databases = await page.evaluate(async () => (indexedDB.databases ? (await indexedDB.databases()).length : 0))
  const caches = await page.evaluate(async () => (await window.caches.keys()).length)
  let logText = ''
  let replay = null
  if (!spec.badKey) {
    const [download] = await Promise.all([page.waitForEvent('download'), page.click('#download')])
    const file = join(OUT, download.suggestedFilename())
    await download.saveAs(file)
    logText = readFileSync(file, 'utf8')
    const run = spawnSync('nice', ['-n', '10', 'python3', '-m', 'battle_city_bench.llm.replay', file],
      { cwd: join(REPO, 'python'), encoding: 'utf8' })
    replay = { code: run.status, output: (run.stdout + run.stderr).trim().split('\n').slice(-3).join(' | '), file }
  }
  const records = logText.split('\n').filter(Boolean).map((l) => JSON.parse(l))
  const summary = records.find((r) => r.type === 'summary')
  const game = {
    name: spec.name, seconds: Math.round((Date.now() - started) / 1000), status: seen.status, title: seen.title,
    result: summary?.result ?? null, turns: records.filter((r) => r.type === 'turn').length, cards: seen.cards,
    unusable: records.filter((r) => r.type === 'turn').reduce((n, r) => n + (r.decision.error ? 1 : 0) + (r.p2?.decision.error ? 1 : 0), 0),
    spent: summary?.total_cost_usd ?? null, sync: seen.sync, replay, error: seen.error || null,
  }
  results.games.push(game)
  const keyFree = !seen.html.includes(KEY) && !seen.inputs.some((v) => v.includes(KEY)) && !seen.url.includes(KEY) && !logText.includes(KEY)
  check(`${spec.name}: the key is nowhere in the page, its fields, its address or the log`, keyFree)
  check(`${spec.name}: nothing stored (local and session storage, cookies, IndexedDB, caches)`,
    seen.storage.local === 0 && seen.storage.session === 0 && seen.storage.cookie === '' && databases === 0 && caches === 0,
    JSON.stringify({ ...seen.storage, databases, caches }))
  check(`${spec.name}: no security-policy violation`, seen.violations.length === 0, seen.violations.join('; '))
  await page.close()
  return { game, seen, records, summary }
}

// ---------- the games ----------
const solo = await playGame({ name: 'solo Claude Haiku 5.5 (Anthropic)', p1: 'claude-haiku-5-5', providers: ['anthropic'], map: 1, seed: 6, speed: 0 })
check('solo game ran to the end', ['won', 'eagle', 'dead', 'timeout'].includes(solo.summary?.result), solo.summary?.result)
check('solo game log replays exactly (python -m battle_city_bench.llm.replay)', solo.game.replay?.code === 0, solo.game.replay?.output)
check('solo game: the page replayed its own log too', solo.seen.sync.startsWith('✓'), solo.seen.sync)

const team = await playGame({ name: 'team GPT-6 Luna (OpenAI) + GLM 5 (OpenRouter)', team: true, p1: 'gpt-6-luna', p2: 'openrouter:z-ai/glm-5', providers: ['openai', 'openrouter'], map: 10, seed: 6, speed: 0 })
check('team game ran to the end', ['won', 'eagle', 'dead', 'timeout'].includes(team.summary?.result), team.summary?.result)
check('team game log replays exactly', team.game.replay?.code === 0, team.game.replay?.output)
check('team game log has both players', team.records.some((r) => r.type === 'turn' && r.p2 != null))

const team2 = await playGame({ name: 'team two Claude Opus 5.5 (Anthropic)', team: true, p1: 'claude-opus-5-5', p2: 'claude-opus-5-5', providers: ['anthropic'], map: 18, seed: 7, speed: 0 })
check('second team game ran to the end and replays', ['won', 'eagle', 'dead', 'timeout'].includes(team2.summary?.result) && team2.game.replay?.code === 0, `${team2.summary?.result}; ${team2.game.replay?.output}`)

// A cap that two answers reach (about $0.0004 each from the fake), so it ends the game before anything else can. (A
// game that is lost on the turn the cap is reached ends as lost: the runner checks the game's end first.)
const capped = await playGame({ name: 'spending cap $0.0005', p1: 'claude-haiku-5-5', providers: ['anthropic'], map: 2, seed: 6, speed: 0, cap: 0.0005 })
check('the spending cap stops the game', capped.summary?.result === 'cost_limit' && capped.game.replay?.code === 0, `${capped.summary?.result}, $${capped.summary?.total_cost_usd}`)

// Map 2: the fake's first answers there drive up and away from the eagle, so the game is still on when Stop is pressed.
// (The fake picks each answer from the turn, map and player, so these games come out the same every run.)
const stopped = await playGame({ name: 'Stop button', p1: 'gpt-6.1-sol', providers: ['openai'], map: 2, seed: 6, speed: 1, stopAfterTurns: 3 })
check('Stop ends the game and the log still replays', stopped.summary?.result === 'stopped' && stopped.game.replay?.code === 0, `${stopped.summary?.result}; ${stopped.game.replay?.output}`)

const switched = await playGame({ name: 'speed switched mid-game', p1: 'claude-sonnet-5-5', providers: ['anthropic'], map: 5, seed: 6, speed: 1, instantAfterTurns: 2 })
check('switching to "At once" during a turn lets the game run on to its end', ['won', 'eagle', 'dead', 'timeout'].includes(switched.summary?.result) && switched.game.replay?.code === 0, `${switched.summary?.result}; ${switched.game.replay?.output}`)

const refused = await playGame({ name: 'a key the provider refuses', p1: 'claude-haiku-5-5', providers: ['anthropic'], map: 1, seed: 0, speed: 0, badKey: true })
check('a refused key ends the game with the provider\'s words, and no key in them', refused.seen.title.includes('error') && /HTTP 401/.test(refused.seen.error) && !refused.seen.error.includes('a-wrong-test-key'), refused.seen.error)

// ---------- the security policy refuses other destinations ----------
{
  const page = await context.newPage()
  await watchPage(page, 'policy')
  await page.goto(`${ORIGIN}/play.html`)
  const play = await page.evaluate(async () => {
    try { await fetch('https://example.com/collect', { method: 'POST', body: 'x' }); return 'sent' } catch { return 'refused' }
  })
  const playViolations = await page.evaluate(() => window.__violations)
  check('Play page: a request to any other site is refused by the policy', play === 'refused' && playViolations.some((v) => v.includes('example.com')), playViolations.join('; '))
  await page.goto(`${ORIGIN}/watch.html`)
  const watch = await page.evaluate(async () => {
    try { await fetch('https://api.anthropic.com/v1/messages', { method: 'POST', body: '{}' }); return 'sent' } catch { return 'refused' }
  })
  const watchViolations = await page.evaluate(() => window.__violations)
  check('Watch page: even the providers are refused (it never needs them)', watch === 'refused' && watchViolations.some((v) => v.includes('api.anthropic.com')), watchViolations.join('; '))
  const inline = await page.evaluate(() => {
    const s = document.createElement('script')
    s.textContent = 'window.__inlineRan = true'
    document.head.append(s)
    return window.__inlineRan === true
  })
  check('an inline script is refused', inline === false)
  await page.close()
}

// ---------- the Watch page and the home page ----------
{
  const page = await context.newPage()
  await watchPage(page, 'watch')
  await page.goto(`${ORIGIN}/watch.html#team-haiku-map14-v6`)
  await page.click('[data-speed="16"]')
  await page.waitForFunction(() => /^Finished/.test(document.getElementById('status').textContent), null, { timeout: 300000 })
  const watched = await page.evaluate(() => ({ sync: document.getElementById('sync').textContent, cards: document.querySelectorAll('#feed .move').length, games: document.querySelectorAll('.game-card').length, violations: window.__violations }))
  check('Watch page replays a saved team game to its end, matching its log', watched.sync.startsWith('✓ Replay matches'), `${watched.sync}; ${watched.cards} move cards; ${watched.games} games listed`)
  check('Watch page: no security-policy violation', watched.violations.length === 0, watched.violations.join('; '))
  await page.goto(`${ORIGIN}/index.html`)
  const home = await page.evaluate(() => ({ rows: document.querySelectorAll('#results-table tbody tr').length, title: document.title, violations: window.__violations }))
  check('home page shows the solo table', home.rows === 10, `${home.rows} rows; title "${home.title}"`)
  check('home page: no security-policy violation', home.violations.length === 0, home.violations.join('; '))
  await page.close()
}

// ---------- what each page downloads ----------
// Every file the page fetched from the site until the network went quiet: as served here (uncompressed), and gzipped,
// about what a host that compresses would send.
{
  const { gzipSync } = await import('node:zlib')
  const measure = async (label, url, after) => {
    const page = await context.newPage()
    await watchPage(page, label)
    await page.goto(url, { waitUntil: 'networkidle' })
    const firstCount = network.filter((r) => r.page === label).length
    let more = null
    if (after != null) {
      await after(page)
      await page.waitForLoadState('networkidle')
    }
    await page.close()
    const fileOf = (r) => join(SITE, 'dist', decodeURIComponent(new URL(r.url).pathname))
    const sum = (list) => {
      const files = [...new Set(list.filter((r) => r.url.startsWith(`${ORIGIN}/`) && r.status === 200).map(fileOf))]
      return { files: files.length, bytes: files.reduce((n, f) => n + readFileSync(f).length, 0), gzip: files.reduce((n, f) => n + gzipSync(readFileSync(f), { level: 9 }).length, 0) }
    }
    const mine = network.filter((r) => r.page === label)
    const first = sum(mine.slice(0, firstCount))
    if (after != null) more = sum(mine.slice(firstCount))
    return { first, more }
  }
  const mb = (n) => `${(n / 1e6).toFixed(2)} MB`
  const home = await measure('size home', `${ORIGIN}/index.html`)
  const watch = await measure('size watch', `${ORIGIN}/watch.html`)
  const play = await measure('size play', `${ORIGIN}/play.html`, async (page) => {
    // What pressing Play adds before the first answer: Python and the study's code (the game fails at once without a
    // key the fake knows, which is fine here).
    await page.fill('#keys input[data-provider="anthropic"]', 'size-check-no-key')
    await page.click('#play')
    await page.waitForSelector('#result:not([hidden])', { timeout: 120000 })
  })
  results.sizes = { home, watch, play }
  for (const [name, s] of Object.entries(results.sizes)) {
    console.log(`size: ${name} first load ${s.first.files} files, ${mb(s.first.bytes)} (${mb(s.first.gzip)} gzipped)${s.more ? `; pressing Play adds ${s.more.files} files, ${mb(s.more.bytes)} (${mb(s.more.gzip)} gzipped)` : ''}`)
  }
}

// ---------- the network log ----------
const web = network.filter((r) => /^https?:/.test(r.url))
const toSite = web.filter((r) => r.url.startsWith(`${ORIGIN}/`))
const toProviders = web.filter((r) => PROVIDER_ORIGINS.some((o) => r.url.startsWith(`${o}/`)))
const elsewhere = web.filter((r) => !toSite.includes(r) && !toProviders.includes(r))
const answeredByFake = toProviders.filter((r) => r.ip === '127.0.0.1' && r.port === FAKE_PORT)
const fake = readFileSync(fakeLog, 'utf8').split('\n').filter(Boolean).map((l) => JSON.parse(l))
const posts = fake.filter((r) => r.method === 'POST')
results.network = {
  requests: web.length, toSite: toSite.length, toProviders: toProviders.length,
  providerRequestsAnsweredByFake: answeredByFake.length, providerRequestsWithoutAnswer: toProviders.filter((r) => r.status == null).map((r) => `${r.page} ${r.method} ${r.url} ${r.failed ?? ''} ${r.blocked ?? ''}`),
  elsewhere: elsewhere.map((r) => `${r.page} ${r.method} ${r.url} ${r.failed ?? ''} ${r.blocked ?? ''}`),
  fakeProviderSaw: { posts: posts.length, preflights: fake.filter((r) => r.method === 'OPTIONS').length },
}
const provokedRefusals = elsewhere.filter((r) => r.page === 'policy')
check('network: every request went to the site or to a provider address, but for the two the policy test provoked',
  elsewhere.length === provokedRefusals.length && provokedRefusals.every((r) => r.failed != null || r.blocked != null),
  results.network.elsewhere.join('; '))
check('network: every provider request was answered by the local fake provider',
  toProviders.filter((r) => r.page !== 'policy').every((r) => r.ip === '127.0.0.1' && r.port === FAKE_PORT),
  `${answeredByFake.length} of ${toProviders.filter((r) => r.page !== 'policy').length}`)
check('network: the key never went to the site', !toSite.some((r) => JSON.stringify(r).includes(KEY)))
check('fake provider: every request carried the key in the provider\'s auth header and nowhere in the body',
  posts.filter((p) => p.host !== 'policy').every((p) => p.key_ok || p.status === 401) && posts.every((p) => !p.key_in_body))
check('fake provider: no cookie and no referrer was sent', posts.every((p) => !p.cookie && !p.referer))
const anthropic = posts.filter((p) => p.host === 'api.anthropic.com' && p.key_ok)
check('Anthropic requests: the study\'s settings (structured output, medium effort, reasoning summary, cached rules)',
  anthropic.every((p) => p.output_format === 'json_schema' && p.effort === 'medium' && p.system_cached && p.settings.max_tokens === 16000
    && p.settings.thinking?.display === 'summarized' && p.browser_access === 'true' && p.anthropic_version === '2023-06-01'),
  `${anthropic.length} requests`)
// claude.py FALLBACK_MODELS: Opus and Sonnet asked for server-side refusal fallbacks in the study; Haiku can't.
const FALLBACK_MODELS = ['claude-opus-5-5', 'claude-sonnet-5-5']
check('Anthropic requests for Opus and Sonnet carry the refusal-fallback beta, as the study\'s did; Haiku\'s don\'t',
  anthropic.every((p) => FALLBACK_MODELS.includes(p.model) === (p.anthropic_beta === 'server-side-fallback-2026-07-01' && p.settings.fallbacks === 'default')),
  [...new Set(anthropic.map((p) => `${p.model}: ${p.anthropic_beta ?? 'no beta'}`))].join('; '))
const chat = posts.filter((p) => p.host !== 'api.anthropic.com' && p.key_ok)
check('OpenAI and OpenRouter requests: strict JSON schema and the study\'s limits',
  chat.every((p) => p.response_format === 'json_schema' && (p.model.includes('glm') ? p.settings.max_tokens === 4096
    : p.settings.reasoning_effort === 'medium' && [2048, 4096].includes(p.settings.max_completion_tokens))), `${chat.length} requests`)
check('fake provider saw CORS preflights from the page', fake.some((r) => r.method === 'OPTIONS'))
const keyInConsole = consoleLines.some((l) => l.includes(KEY))
check('the key never appeared in the console', !keyInConsole)
// The browser itself logs the refusals this test provokes: the policy test's two requests, the fake provider's one "too
// busy" (429) per host, which the page retries, and the refused key (401). Anything else is a real error.
const provoked = /Content Security Policy|status of 429 \(Too Many Requests\)|status of 401 \(Unauthorized\)/
const errors = consoleLines.filter((l) => / (error|pageerror):/.test(l) && !provoked.test(l))
check('no console errors other than the refusals this test provokes', errors.length === 0, errors.slice(0, 5).join(' | '))

await browser.close()
stopChildren()
writeFileSync(join(OUT, 'network-log.json'), JSON.stringify(network.map(({ headers, ...r }) => r), null, 1))
writeFileSync(join(OUT, 'console.log'), consoleLines.join('\n'))
writeFileSync(join(OUT, 'results.json'), JSON.stringify(results, null, 1))
console.log(JSON.stringify({ games: results.games.map(({ replay, ...g }) => ({ ...g, replay: replay?.code })), network: results.network }, null, 1))
console.log(results.failures.length === 0 ? `ALL ${results.checks.length} CHECKS PASSED` : `${results.failures.length} OF ${results.checks.length} CHECKS FAILED`)
process.exit(results.failures.length === 0 ? 0 : 1)
