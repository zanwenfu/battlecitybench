/**
 * The models the Play page offers, in one place. Each runs with the study's settings for it (the [p1] options its games
 * logged), on a provider that accepts calls from a browser. Which models to offer is still open; edit this list.
 */
import type { ProviderId } from './keys'

/** US dollars per million tokens: input, output, cache reads, cache writes. */
export interface Price {
  input: number
  output: number
  cache_read: number
  cache_write: number
}

export interface ModelChoice {
  id: string
  label: string
  provider: ProviderId
  /** The player as bcb_web.make_player takes it: the study's provider code ("anthropic" or "openai"), model, options. */
  spec: { provider: 'anthropic' | 'openai'; model: string; options: Record<string, unknown> }
  /** List prices for a model name the study's price table (pricing.py) lacks; read on the date in `priced`. */
  price?: Price
  priced?: string
  /** What one game alone cost in the study (the paper's solo table, list prices), for the estimate before playing. */
  studyCostPerGame?: number
  note: string
}

const CLAUDE = { effort: 'medium', thinking_summary: true } // as the study's Claude games logged them
const OPENROUTER = 'https://openrouter.ai/api/v1' // for the log's record only; providers.json has the address used

export const MODELS: ModelChoice[] = [
  {
    id: 'claude-haiku-5-5', label: 'Claude Haiku 5.5', provider: 'anthropic',
    spec: { provider: 'anthropic', model: 'claude-haiku-5-5', options: CLAUDE },
    studyCostPerGame: 0.06, note: 'Cheapest Claude; about 4 s an answer',
  },
  {
    id: 'claude-sonnet-5-5', label: 'Claude Sonnet 5.5', provider: 'anthropic',
    spec: { provider: 'anthropic', model: 'claude-sonnet-5-5', options: CLAUDE },
    studyCostPerGame: 0.55, note: 'About 1.5 s an answer',
  },
  {
    id: 'claude-opus-5-5', label: 'Claude Opus 5.5', provider: 'anthropic',
    spec: { provider: 'anthropic', model: 'claude-opus-5-5', options: CLAUDE },
    studyCostPerGame: 2.08, note: 'The strongest player in the study; about 6 s an answer',
  },
  {
    id: 'gpt-6-luna', label: 'GPT-6 Luna', provider: 'openai',
    spec: { provider: 'openai', model: 'gpt-6-luna',
            options: { json_mode: 'schema', params: { reasoning_effort: 'medium', max_completion_tokens: 4096 } } },
    studyCostPerGame: 0.08, note: 'Cheap; about 8 s an answer',
  },
  {
    id: 'gpt-6.1-sol', label: 'GPT-6.1 Sol', provider: 'openai',
    spec: { provider: 'openai', model: 'gpt-6.1-sol',
            options: { json_mode: 'schema', params: { reasoning_effort: 'medium', max_completion_tokens: 2048 } } },
    price: { input: 2.0, output: 10.0, cache_read: 0.1, cache_write: 2.5 }, priced: 'OpenAI price page, 2026-11-02',
    studyCostPerGame: 1.26, note: 'Second strongest in the study; about 3.5 s an answer',
  },
  {
    id: 'openrouter:z-ai/glm-5', label: 'GLM 5 (via OpenRouter)', provider: 'openrouter',
    spec: { provider: 'openai', model: 'z-ai/glm-5',
            // The study sent max_completion_tokens; OpenRouter's name for the same limit on this model is max_tokens.
            options: { base_url: OPENROUTER, json_mode: 'schema', params: { max_tokens: 4096 } } },
    price: { input: 1.0, output: 3.2, cache_read: 0.2, cache_write: 1.0 }, priced: 'OpenRouter model list, 2026-11-16',
    studyCostPerGame: 0.49, note: 'Open weights; the study ran it on another host',
  },
  {
    id: 'openrouter:openai/gpt-6-luna', label: 'GPT-6 Luna (via OpenRouter)', provider: 'openrouter',
    spec: { provider: 'openai', model: 'openai/gpt-6-luna',
            options: { base_url: OPENROUTER, json_mode: 'schema', params: { reasoning_effort: 'medium', max_completion_tokens: 4096 } } },
    price: { input: 0.1, output: 0.5, cache_read: 0.01, cache_write: 0.125 }, priced: 'OpenRouter model list, 2026-11-16',
    studyCostPerGame: 0.08, note: 'The same model with an OpenRouter key',
  },
  {
    id: 'openrouter:openai/gpt-6.1-sol', label: 'GPT-6.1 Sol (via OpenRouter)', provider: 'openrouter',
    spec: { provider: 'openai', model: 'openai/gpt-6.1-sol',
            options: { base_url: OPENROUTER, json_mode: 'schema', params: { reasoning_effort: 'medium', max_completion_tokens: 2048 } } },
    price: { input: 2.0, output: 10.0, cache_read: 0.1, cache_write: 2.5 }, priced: 'OpenRouter model list, 2026-11-16',
    studyCostPerGame: 1.26, note: 'The same model with an OpenRouter key',
  },
]

export function modelById(id: string): ModelChoice {
  const model = MODELS.find((m) => m.id === id)
  if (model == null) throw new Error(`unknown model ${id}`)
  return model
}

/** Prices the Python side adds to the study's table for these models, by the name the provider serves them under. */
export function extraPrices(models: ModelChoice[]): Record<string, Price> {
  return Object.fromEntries(models.filter((m) => m.price != null).map((m) => [m.spec.model, m.price!]))
}
