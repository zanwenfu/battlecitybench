import type { RawStageConfig } from '../../battle-city/src/engine/types'

/** Number of built-in stages in battle-city/src/stages (stage-1.json … stage-35.json). */
export const STAGE_COUNT = 35

// Upstream's stages/index.ts uses Vite's import.meta.glob, which esbuild doesn't support.
// A template-literal import is bundled by both esbuild and Vite, so the stages ship inside dist/.
export const STAGES: RawStageConfig[] = await Promise.all(
  Array.from({ length: STAGE_COUNT }, async (_, i) => {
    const n = i + 1
    const json = await import(`../../battle-city/src/stages/stage-${n}.json`)
    return json.default as RawStageConfig
  }),
)

export function findStage(name: string): RawStageConfig | undefined {
  return STAGES.find((stage) => String(stage.name) === name)
}
