/**
 * A still frame of a logged game at the start of one turn, drawn by the game's own renderer: for the papers' figures.
 *
 *   /frame.html?run=<log name in runs/>&turn=<N>[&res=<pixel density, default 3>]
 *
 * The log is replayed through the same BattleCityEnv as the viewer (replay.ts), checked against the log's state after
 * every turn, up to the start of turn N, which is the moment the players were asked at turn N. The page then draws that
 * moment once and sets its title to "ready" (or "error: ..."), so a headless browser can take the picture. Nothing is
 * played and no model is called.
 */
import { Application, type Container, Sprite, TextureSource } from 'pixi.js'
import { SCREEN_HEIGHT, SCREEN_WIDTH, ZOOM_LEVEL } from '../../battle-city/src/engine/constants'
import Renderer from '../../battle-city/src/render/Renderer'
import { sharedAtlas } from '../../battle-city/src/render/SpriteAtlas'
import { TOP_EAGLE } from '../src/versus'
import { Replay, RunLog } from './replay'

TextureSource.defaultOptions.scaleMode = 'nearest'

async function main(): Promise<void> {
  const params = new URLSearchParams(location.search)
  const name = params.get('run')
  const turn = Number(params.get('turn'))
  if (name == null || !Number.isInteger(turn) || turn < 1) throw new Error('give ?run=<log>&turn=<N>')
  const log = new RunLog(name)
  if (!(await log.poll())) throw new Error(`no log named ${name} in runs/`)
  for (let reads = 0; log.summary == null && reads < 50; reads++) await log.poll()
  if (log.config == null || log.config.mode !== 'turn') throw new Error('a turn-mode log is needed')
  if (turn > log.turns.length) throw new Error(`the log has ${log.turns.length} turns`)
  const replay = new Replay(log, log.config)
  while (replay.next < turn - 1) {
    if (!replay.tick()) throw new Error(`the replay stopped at turn ${replay.next + 1}`)
    if (replay.mismatch != null) throw new Error(replay.mismatch)
  }
  const app = new Application()
  await app.init({
    width: SCREEN_WIDTH * ZOOM_LEVEL,
    height: SCREEN_HEIGHT * ZOOM_LEVEL,
    background: 0x000000,
    autoStart: false,
    roundPixels: true,
    resolution: Number(params.get('res') ?? 3),
    autoDensity: true,
    preserveDrawingBuffer: true,
  })
  document.body.prepend(app.canvas)
  const renderer = new Renderer(app, sharedAtlas())
  const scene = replay.env.scene
  if (scene == null) throw new Error('no scene to draw')
  renderer.mountStage(scene.map)
  const topEagle = replay.observation.topEagle
  if (topEagle != null) {
    // One-on-one games: the engine knows one eagle, so P2's is a steel block in the game (env versus.ts); draw it as an
    // eagle on the terrain layer, as the viewer does (main.ts draw).
    const sprite = new Sprite(sharedAtlas().get(topEagle.broken ? 'eagle/broken' : 'eagle/initial'))
    sprite.position.set(TOP_EAGLE.x, TOP_EAGLE.y)
    ;(renderer as unknown as { terrainLayer: Container }).terrainLayer.addChild(sprite)
  }
  renderer.syncTerrain(scene.map, scene.time)
  renderer.syncPowerUps(scene.powerUps)
  renderer.syncTanks(scene.tanks, scene.time)
  renderer.syncBullets(scene.bullets)
  renderer.syncExplosions(scene.explosions)
  renderer.syncFlickers(scene.flickers)
  renderer.syncScorePopups(scene.scorePopups)
  renderer.render()
  document.title = 'ready'
}

main().catch((error: unknown) => {
  document.title = `error: ${error instanceof Error ? error.message : String(error)}`
  document.body.textContent = document.title
  document.body.style.color = '#fff'
})
