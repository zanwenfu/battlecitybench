// A small static server for trying the built site locally, on 127.0.0.1 only.
//
//   node scripts/serve.mjs [dir=dist] [port=5180] [--headers] [--log=<file>]
//
// By default it sends files with their types and nothing else, like a plain static host (GitHub Pages), so the pages'
// meta tags alone set the security policy. --headers also applies dist/_headers, as Netlify or Cloudflare Pages would.
// --log writes one line per request (method, path, status) for the tests.
import { appendFileSync, existsSync, readFileSync, statSync } from 'node:fs'
import { createServer } from 'node:http'
import { extname, join, normalize, resolve } from 'node:path'

const args = process.argv.slice(2)
const flags = new Set(args.filter((a) => a.startsWith('--')).map((a) => a.split('=')[0]))
const logFile = args.find((a) => a.startsWith('--log='))?.slice('--log='.length)
const [dir = 'dist', port = '5180'] = args.filter((a) => !a.startsWith('--'))
const root = resolve(dir)

const TYPES = {
  '.html': 'text/html; charset=utf-8', '.js': 'text/javascript; charset=utf-8', '.mjs': 'text/javascript; charset=utf-8',
  '.css': 'text/css; charset=utf-8', '.json': 'application/json; charset=utf-8', '.wasm': 'application/wasm',
  '.zip': 'application/zip', '.gz': 'application/gzip', '.txt': 'text/plain; charset=utf-8', '.svg': 'image/svg+xml',
  '.png': 'image/png', '.ico': 'image/x-icon',
}

/** dist/_headers: path pattern -> headers (a "! Name" line drops a header set by an earlier rule). */
function headerRules() {
  const path = join(root, '_headers')
  if (!flags.has('--headers') || !existsSync(path)) return []
  const rules = []
  for (const line of readFileSync(path, 'utf8').split('\n')) {
    if (line.trim() === '') continue
    if (!line.startsWith(' ')) rules.push({ pattern: line.trim(), set: [], drop: [] })
    else if (line.trim().startsWith('!')) rules.at(-1).drop.push(line.trim().slice(1).trim().toLowerCase())
    else {
      const at = line.indexOf(':')
      rules.at(-1).set.push([line.slice(0, at).trim(), line.slice(at + 1).trim()])
    }
  }
  return rules
}
const rules = headerRules()

function matches(pattern, path) {
  const re = new RegExp(`^${pattern.replace(/[.+?^${}()|[\]\\]/g, '\\$&').replace(/\*/g, '.*')}$`)
  return re.test(path)
}

createServer((req, res) => {
  const url = new URL(req.url ?? '/', 'http://localhost')
  let path = decodeURIComponent(url.pathname)
  if (path.endsWith('/')) path += 'index.html'
  const file = normalize(join(root, path))
  let status = 200
  if (!file.startsWith(root) || !existsSync(file) || !statSync(file).isFile()) status = 404
  else if (req.method !== 'GET' && req.method !== 'HEAD') status = 405
  if (logFile) appendFileSync(logFile, `${req.method} ${url.pathname} ${status}\n`)
  if (status !== 200) {
    res.writeHead(status, { 'content-type': 'text/plain' })
    res.end(status === 404 ? 'not found' : 'method not allowed')
    return
  }
  const headers = new Map([['content-type', TYPES[extname(file)] ?? 'application/octet-stream'], ['cache-control', 'no-store']])
  for (const rule of rules) {
    if (!matches(rule.pattern, path)) continue
    for (const name of rule.drop) headers.delete(name)
    for (const [name, value] of rule.set) headers.set(name.toLowerCase(), value)
  }
  res.writeHead(200, Object.fromEntries(headers))
  res.end(req.method === 'HEAD' ? undefined : readFileSync(file))
}).listen(Number(port), '127.0.0.1', () => {
  console.log(`serving ${root} at http://127.0.0.1:${port}/${flags.has('--headers') ? ' (with _headers)' : ''}`)
})
