// The Python the page runs on Pyodide: the study's modules copied byte for byte from python/battle_city_bench/llm, the
// site's driver (py/bcb_web.py), and two one-line package files in place of the package's own __init__ files, which
// import more than the page needs (the engine process, the provider SDKs, the settings reader).
import { createHash } from 'node:crypto'
import { readFileSync } from 'node:fs'
import { dirname, resolve } from 'node:path'
import { fileURLToPath } from 'node:url'

export const SITE = resolve(dirname(fileURLToPath(import.meta.url)), '..')
export const REPO = resolve(SITE, '..')

/** The study's modules, unchanged. prompt.py is the locked prompt v1.2. */
export const STUDY_MODULES = ['prompt.py', 'claude.py', 'openai_compat.py', 'seats.py', 'pricing.py']

const PACKAGE_STUB = '"""Only the modules the page needs (see bcb_web.py)."""\n'

export function sha256(text) {
  return createHash('sha256').update(Buffer.from(text, 'utf8')).digest('hex')
}

/** { files, sha256, source } as py/files.json holds it. `extra` adds site modules (the identity check's bcb_check.py). */
export function pythonFiles({ extra = [] } = {}) {
  const files = {
    'battle_city_bench/__init__.py': PACKAGE_STUB,
    'battle_city_bench/llm/__init__.py': PACKAGE_STUB,
  }
  for (const name of STUDY_MODULES) {
    files[`battle_city_bench/llm/${name}`] = readFileSync(resolve(REPO, 'python/battle_city_bench/llm', name), 'utf8')
  }
  for (const name of ['bcb_web.py', ...extra]) files[name] = readFileSync(resolve(SITE, 'py', name), 'utf8')
  const hashes = Object.fromEntries(Object.entries(files).map(([path, text]) => [path, sha256(text)]))
  return { files, sha256: hashes, source: 'python/battle_city_bench/llm (unchanged) and site/py' }
}

/** Every study module in `bundle` must be byte-identical to the repository's; throws otherwise. */
export function checkUnchanged(bundle) {
  for (const name of STUDY_MODULES) {
    const path = `battle_city_bench/llm/${name}`
    // The file's raw bytes, not its decoded text, so any change of encoding would show too.
    const original = createHash('sha256').update(readFileSync(resolve(REPO, 'python/battle_city_bench/llm', name))).digest('hex')
    if (bundle.sha256[path] !== original || sha256(bundle.files[path]) !== original) {
      throw new Error(`${path} differs from python/battle_city_bench/llm/${name}`)
    }
  }
  return STUDY_MODULES.length
}
