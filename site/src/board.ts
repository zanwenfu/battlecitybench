/**
 * The game screen: the vendored game's own renderer (battle-city/src/render) drawing the engine's scene, as the
 * launcher's viewer does (env/viewer/main.ts draw).
 */
import 'pixi.js/unsafe-eval' // pixi compiles some functions at run time unless this is loaded; the pages forbid eval
import { Application, TextureSource } from 'pixi.js'
import type BattleScene from '../../battle-city/src/engine/BattleScene'
import { SCREEN_HEIGHT, SCREEN_WIDTH, ZOOM_LEVEL } from '../../battle-city/src/engine/constants'
import Renderer from '../../battle-city/src/render/Renderer'
import { sharedAtlas } from '../../battle-city/src/render/SpriteAtlas'

TextureSource.defaultOptions.scaleMode = 'nearest'

export class Board {
  private readonly app = new Application()
  private renderer: Renderer | null = null
  private mounted: BattleScene | null = null

  async mount(container: HTMLElement): Promise<void> {
    await this.app.init({
      width: SCREEN_WIDTH * ZOOM_LEVEL,
      height: SCREEN_HEIGHT * ZOOM_LEVEL,
      background: 0x000000,
      autoStart: false,
      roundPixels: true,
    })
    this.app.canvas.setAttribute('role', 'img')
    this.app.canvas.setAttribute('aria-label', 'The game board')
    container.prepend(this.app.canvas)
    this.renderer = new Renderer(this.app, sharedAtlas())
  }

  /** Draw the scene as it is now. A new scene (another game) is mounted first. */
  draw(scene: BattleScene | null): void {
    const renderer = this.renderer
    if (scene == null || renderer == null) return
    if (scene !== this.mounted) {
      renderer.mountStage(scene.map)
      this.mounted = scene
    }
    renderer.syncTerrain(scene.map, scene.time)
    renderer.syncPowerUps(scene.powerUps)
    renderer.syncTanks(scene.tanks, scene.time)
    renderer.syncBullets(scene.bullets)
    renderer.syncExplosions(scene.explosions)
    renderer.syncFlickers(scene.flickers)
    renderer.syncScorePopups(scene.scorePopups)
    renderer.render()
  }
}
