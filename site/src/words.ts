/** Words the Watch and Play pages share: how a game ended, model names, the scoreboard. */
import type { Observation } from '../../env/src/env'

/** Headline and explanation for each way a game can end (env/viewer/main.ts RESULTS). */
export const RESULTS: Record<string, [string, string]> = {
  won: ['Stage cleared', 'All 20 enemy tanks were destroyed.'],
  eagle: ['Base lost', 'The eagle was destroyed.'],
  dead: ['Out of lives', 'The player tanks were destroyed with no lives left.'],
  timeout: ['Time is up', 'The 3 minutes of game time ran out.'],
  turn_limit: ['Answer limit reached', 'The game reached its answer limit.'],
  cost_limit: ['Spending cap reached', 'The estimated spend reached the cap, so the game stopped.'],
  stopped: ['Stopped', 'The game was stopped before the end.'],
  invalid: ['Stopped: unusable answers', 'The model gave 5 unusable answers in a row.'],
  error: ['Stopped by an error', 'The model could not be reached.'],
}

/** "Claude Haiku 5.5", "GPT-6.1 Sol", "GLM 5", "Jev 1.14" for a model id as logs record it. */
export function modelName(id: string): string {
  const bare = id.replace(/^(?:(?:global|us|eu|apac)\.)?(?:openai|anthropic|zai|z-ai|xai|meta)[./]/, '')
  const claude = /^claude-([a-z]+)-(\d+)-(\d+)$/.exec(bare)
  if (claude != null) return `Claude ${claude[1][0].toUpperCase()}${claude[1].slice(1)} ${claude[2]}.${claude[3]}`
  const gpt = /^gpt-(\d+(?:\.\d+)?)-([a-z]+)$/.exec(bare)
  if (gpt != null) return `GPT-${gpt[1]} ${gpt[2][0].toUpperCase()}${gpt[2].slice(1)}`
  const glm = /^glm-([\d.]+)$/.exec(bare)
  if (glm != null) return `GLM ${glm[1]}`
  const jev = /^jev-(\d+\.\d+)(?:\.\d+)?$/.exec(bare)
  if (jev != null) return `TypeSafe Jev ${jev[1]}`
  return bare
}

export function plural(n: number, word: string): string {
  return `${n} ${word}${n === 1 ? '' : 's'}`
}

/** The scoreboard's texts for a classic game: each player, the enemies, the time. */
export function scoreTexts(obs: Observation, maxSeconds: number): { players: string[]; enemies: string; time: string } {
  const players = obs.players.map((p) => {
    const kills = Object.values(p.kills).reduce((a, b) => a + b, 0)
    return `${p.score} points\n${p.lives} spare ${p.lives === 1 ? 'life' : 'lives'} · ${plural(kills, 'kill')}`
  })
  const killed = obs.players.reduce((sum, p) => sum + Object.values(p.kills).reduce((a, b) => a + b, 0), 0)
  const onField = obs.tanks.filter((t) => t.side === 'bot').length
  return {
    players,
    enemies: `${killed} of 20 destroyed\n${onField} on the field · ${obs.remainingBots} to come`,
    time: `${(obs.tick / 60).toFixed(1)} s\nof ${maxSeconds} s`,
  }
}
