/**
 * Calling a model provider from the visitor's browser with the visitor's key. The request body is the one the study's
 * player code builds (bcb_web.Game.request); this adds only the provider's fixed headers and the key, sends it to the
 * provider's own address (providers.json, also the pages' connect-src), and retries what the SDKs retry.
 */
import providerList from '../providers.json'
import type { Ask, ProviderAnswer, ProviderRequest } from './game'
import { keyFor, redact, type ProviderId } from './keys'

export interface ProviderInfo {
  label: string
  url: string
  keyPage: string
  keyHint: string
}

export const PROVIDERS = providerList.providers as Record<ProviderId, ProviderInfo>

/** The SDKs' per-request limit in the study (claude.py REQUEST_TIMEOUT_S). */
const TIMEOUT_MS = 120_000
/** Waits before retrying a request the provider turned away as busy or over a rate limit, or that failed to arrive. */
const RETRY_WAITS_S = [1, 2, 4, 8, 16, 30, 60]

function headersFor(provider: ProviderId, key: string): Record<string, string> {
  if (provider === 'anthropic') {
    return {
      'content-type': 'application/json',
      'x-api-key': key,
      'anthropic-version': '2023-06-01',
      // Anthropic asks browser callers to say they know the key is in the page; the page is the visitor's own.
      'anthropic-dangerous-direct-browser-access': 'true',
    }
  }
  return { 'content-type': 'application/json', authorization: `Bearer ${key}` }
}

/** The provider's own words for a failed request, without anything key-shaped. */
function describe(provider: ProviderId, status: number, text: string): string {
  let message = text.slice(0, 400)
  try {
    const body = JSON.parse(text)
    message = body?.error?.message ?? body?.message ?? message
  } catch {
    // not JSON: keep the start of the text
  }
  return redact(`${PROVIDERS[provider].label} answered HTTP ${status}: ${String(message).slice(0, 400)}`)
}

function retryable(status: number): boolean {
  return status === 408 || status === 409 || status === 429 || status >= 500
}

function wait(ms: number, signal: AbortSignal): Promise<void> {
  return new Promise((resolve, reject) => {
    const timer = setTimeout(resolve, ms)
    signal.addEventListener('abort', () => {
      clearTimeout(timer)
      reject(new DOMException('stopped', 'AbortError'))
    }, { once: true })
  })
}

/** One model's answer from its provider; `provider` picks the address and the key. */
export async function callProvider(provider: ProviderId, request: ProviderRequest, signal: AbortSignal): Promise<ProviderAnswer> {
  const key = keyFor(provider)
  if (key == null) throw new Error(`No ${PROVIDERS[provider].label} key was given.`)
  const started = performance.now()
  for (let attempt = 0; ; attempt++) {
    const timeout = AbortSignal.timeout(TIMEOUT_MS)
    let response: Response
    try {
      response = await fetch(PROVIDERS[provider].url, {
        method: 'POST',
        headers: { ...request.headers, ...headersFor(provider, key) },
        body: JSON.stringify(request.body),
        signal: AbortSignal.any([signal, timeout]),
        mode: 'cors',
        credentials: 'omit', // no cookies of the provider's own site go with it
        cache: 'no-store',
        referrerPolicy: 'no-referrer',
        redirect: 'error', // a redirect could carry the key elsewhere
      })
    } catch (error) {
      if (signal.aborted) throw error
      if (attempt < RETRY_WAITS_S.length) {
        await wait(RETRY_WAITS_S[attempt] * 1000, signal)
        continue
      }
      throw new Error(redact(`${PROVIDERS[provider].label} could not be reached (${timeout.aborted ? 'no answer within 2 minutes' : 'network error'}).`))
    }
    const text = await response.text()
    if (response.ok) return { text, latencyS: (performance.now() - started) / 1000, retries: attempt }
    if (retryable(response.status) && attempt < RETRY_WAITS_S.length) {
      const after = Number(response.headers.get('retry-after'))
      await wait(Math.min(60, Number.isFinite(after) && after > 0 ? after : RETRY_WAITS_S[attempt]) * 1000, signal)
      continue
    }
    throw new Error(describe(provider, response.status, text))
  }
}

/** The game's `ask`: each player slot's provider. */
export function askProviders(providers: ProviderId[]): Ask {
  return (request, signal) => callProvider(providers[request.slot], request, signal)
}
