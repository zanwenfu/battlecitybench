// The anonymity and secrets scan: the site goes public while the paper is under double-blind review, so nothing in it
// may name or point to its author, and nothing may look like a key.
//
//   node scripts/scan.mjs [dir ...]          default: dist and public/games; exits 1 on any finding
//   SITE_SCAN_TERMS="term1,term2" node scripts/scan.mjs     more words to look for (an institution, an account name)
//
// It looks in every file, inside .gz files too, for: personal folders (/Users/<name>, /home/<name>, C:\Users\<name>),
// e-mail addresses, anything shaped like an API key or token, and the identity of whoever runs it, read from this
// machine at run time so that it is never written into the site: the user name, the home folder's name, the host name,
// and git's user.name and user.email. Strings reviewed as harmless third-party text are in scan-allow.json.
import { execFileSync } from 'node:child_process'
import { existsSync, readFileSync, readdirSync, statSync } from 'node:fs'
import { homedir, hostname, userInfo } from 'node:os'
import { basename, join, relative, resolve } from 'node:path'
import { gunzipSync } from 'node:zlib'
import { SITE } from './pyfiles.mjs'

const KEY_SHAPES = [
  ['an Anthropic or OpenAI-style key', /\bsk-(?:ant-|proj-|or-v1-|svcacct-)?[A-Za-z0-9_-]{20,}/g],
  ['an AWS access key id', /\b(?:AKIA|ASIA)[0-9A-Z]{16}\b/g],
  ['a GitHub token', /\b(?:gh[pousr]_[A-Za-z0-9]{36,}|github_pat_[A-Za-z0-9_]{22,})/g],
  ['a Slack token', /\bxox[abprs]-[A-Za-z0-9-]{10,}/g],
  ['a Google API key', /\bAIza[0-9A-Za-z_-]{35}\b/g],
  ['a private key', /-----BEGIN [A-Z ]*PRIVATE KEY-----/g],
  ['a bearer token', /\bBearer\s+[A-Za-z0-9._~+/-]{24,}=*/g],
]
const PERSONAL_PATH = /(?:\/Users\/|\/home\/|[A-Za-z]:\\Users\\)([A-Za-z0-9._-]+)/g
// An address starts with a letter or digit and ends in a lowercase domain; the game's map rows ("..@@..", "A@B") don't.
const EMAIL = /\b[A-Za-z0-9][A-Za-z0-9._%+-]*@(?:[A-Za-z0-9-]+\.)+[a-z]{2,}\b/g

function git(...args) {
  try {
    return execFileSync('git', args, { encoding: 'utf8', stdio: ['ignore', 'pipe', 'ignore'] }).trim()
  } catch {
    return ''
  }
}

/** Who is running this, from the machine itself; and the extra terms. Never printed, never saved. */
function identityTerms() {
  const email = git('config', 'user.email')
  const terms = [
    userInfo().username, basename(homedir()), hostname().split('.')[0], git('config', 'user.name'), email,
    email.split('@')[0], ...(process.env.SITE_SCAN_TERMS ?? '').split(','),
  ]
  return [...new Set(terms.map((t) => t.trim().toLowerCase()).filter((t) => t.length >= 4))]
}

function allowed() {
  const path = resolve(SITE, 'scripts/scan-allow.json')
  return existsSync(path) ? JSON.parse(readFileSync(path, 'utf8')).allow.map((a) => a.text) : []
}

function filesUnder(path) {
  if (!existsSync(path)) return []
  if (statSync(path).isFile()) return [path]
  return readdirSync(path, { withFileTypes: true }).flatMap((e) => filesUnder(join(path, e.name)))
}

/** Findings for every file under the given folders, as "file: what was found (where)". Terms are never echoed. */
export function scan(paths) {
  const terms = identityTerms()
  const allow = allowed()
  const findings = []
  const seen = new Set()
  for (const file of paths.flatMap(filesUnder)) {
    let bytes = readFileSync(file)
    if (file.endsWith('.gz')) bytes = gunzipSync(bytes)
    // Binary files (WebAssembly, the zipped standard library) are read byte by byte so their plain strings show.
    const text = bytes.toString(/\.(wasm|zip)$/.test(file) ? 'latin1' : 'utf8')
    const name = relative(SITE, file)
    // `shown` is a masked hint for reviewing a finding; a found identity term is never shown at all.
    const report = (what, match, index, shown) => {
      // Only exact, reviewed third-party strings are let through; a name of the site's builder never is.
      if (shown !== '' && allow.includes(match)) return
      const key = `${name}|${what}|${match}`
      if (seen.has(key)) return
      seen.add(key)
      findings.push(`${name}: ${what}${shown ? ` (${shown})` : ''} at character ${index}`)
    }
    for (const m of text.matchAll(PERSONAL_PATH)) {
      report('a personal folder', m[0], m.index, `${m[0].slice(0, m[0].length - m[1].length)}${m[1].slice(0, 2)}…`)
    }
    for (const m of text.matchAll(EMAIL)) {
      // npm-style "name@1.2.3" and file names like "x@2x.png" are not addresses
      if (/@\d/.test(m[0]) || /\.(png|jpe?g|svg|js|mjs|css|json)$/i.test(m[0])) continue
      report('an e-mail address', m[0], m.index, `${m[0].slice(0, 2)}…@${m[0].split('@')[1]}`)
    }
    for (const [what, shape] of KEY_SHAPES) {
      for (const m of text.matchAll(shape)) report(`something shaped like ${what}`, m[0], m.index, `${m[0].slice(0, 6)}…`)
    }
    const lower = text.toLowerCase()
    for (const term of terms) {
      let at = lower.indexOf(term)
      while (at !== -1) {
        report('a name of whoever built the site (from this machine or SITE_SCAN_TERMS)', lower.slice(at, at + term.length), at, '')
        at = lower.indexOf(term, at + term.length)
      }
    }
  }
  return findings
}

if (import.meta.url === `file://${process.argv[1]}`) {
  const dirs = process.argv.slice(2)
  const targets = dirs.length > 0 ? dirs.map((d) => resolve(d)) : [resolve(SITE, 'dist'), resolve(SITE, 'public/games')]
  const files = targets.flatMap(filesUnder)
  const findings = scan(targets)
  const terms = identityTerms().length
  console.log(`scanned ${files.length} files for personal folders, e-mail addresses, key-shaped strings and ${terms} identity terms`)
  for (const f of findings) console.log(`  ${f}`)
  console.log(findings.length === 0 ? 'clean' : `${findings.length} findings`)
  process.exit(findings.length === 0 ? 0 : 1)
}
