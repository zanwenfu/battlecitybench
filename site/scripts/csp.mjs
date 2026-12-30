// Each page's Content-Security-Policy, for the pages' meta tags (vite.config.ts), the _headers file (build.mjs) and the
// tests. No inline script or style and no other site's scripts anywhere; only the Play page may run WebAssembly (Python
// on Pyodide) and connect to the model providers in src/providers.json.
import { readFileSync } from 'node:fs'
import { dirname, resolve } from 'node:path'
import { fileURLToPath } from 'node:url'

const site = resolve(dirname(fileURLToPath(import.meta.url)), '..')
const providers = JSON.parse(readFileSync(resolve(site, 'src/providers.json'), 'utf8')).providers

/** The provider origins the Play page may connect to, and nothing else. */
export const PROVIDER_ORIGINS = [...new Set(Object.values(providers).map((p) => new URL(p.url).origin))]

export function contentSecurityPolicy(page) {
  const play = page === 'play'
  return [
    "default-src 'none'",
    `script-src 'self'${play ? " 'wasm-unsafe-eval'" : ''}`,
    "style-src 'self'",
    "img-src 'self' data: blob:",
    `connect-src 'self'${play ? ` ${PROVIDER_ORIGINS.join(' ')}` : ''}`,
    "worker-src 'self'",
    "manifest-src 'self'",
    "base-uri 'none'",
    "form-action 'none'",
    "object-src 'none'",
  ].join('; ')
}
