/**
 * Short, readable names for the players a run log records. Shared by the page and the dev server's library index,
 * so a game is named the same way everywhere.
 */

/** "Haiku 5.5", "GPT-6.1 Sol", "GLM 5", "Jev 1.14", "Hint follower" for a model id as runs log it (Bedrock ids included). */
export function shortModel(id: string): string {
  const bare = id.replace(/^(?:(?:global|us|eu|apac)\.)?(?:openai|anthropic|zai|moonshotai|xai|meta)\./, '')
  const glm = /^glm-([\d.]+)$/.exec(bare)
  if (glm != null) return `GLM ${glm[1]}`
  const claude = /^claude-([a-z]+)-(\d+)-(\d+)$/.exec(bare)
  if (claude != null) return `${claude[1][0].toUpperCase()}${claude[1].slice(1)} ${claude[2]}.${claude[3]}`
  const gpt = /^gpt-([\d.]+)-([a-z]+)$/.exec(bare)
  if (gpt != null) return `GPT-${gpt[1]} ${gpt[2][0].toUpperCase()}${gpt[2].slice(1)}`
  const grok = /^grok-([\d.]+)$/.exec(bare)
  if (grok != null) return `Grok ${grok[1]}`
  const jev = /^jev-(\d+\.\d+)(?:\.\d+)?$/.exec(bare)
  if (jev != null) return `Jev ${jev[1]}`
  if (bare === 'hint') return 'Hint follower'
  const script = /^(script|search)-(.+)$/.exec(bare)
  if (script != null) return `${script[1] === 'script' ? 'Script' : 'Search program'} (${script[2]})`
  if (bare === 'idle' || bare === 'practice') return 'Practice stand-in'
  if (bare === 'random') return 'Random moves'
  return bare
}

/** Which family a model belongs to, for its colour on the page. */
export function modelFamily(id: string): 'claude' | 'gpt' | 'glm' | 'grok' | 'jev' | 'script' | 'human' | 'other' {
  if (/claude/.test(id)) return 'claude'
  if (/gpt/.test(id)) return 'gpt'
  if (/glm/.test(id)) return 'glm'
  if (/grok/.test(id)) return 'grok'
  if (/jev/.test(id)) return 'jev'
  if (id === 'hint' || id === 'random' || id === 'idle' || id === 'autopilot' || /^(script|search)-/.test(id)) return 'script'
  if (id === 'human') return 'human'
  return 'other'
}
