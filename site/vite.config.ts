// The site's build (scripts/build.mjs runs it): three static pages, the engine and renderer bundled in, relative paths
// so the files work from any folder of any static host. The build tools come from env/node_modules, so this file imports
// nothing from them; it is a plain object.
import { realpathSync } from 'node:fs'
import { dirname, resolve } from 'node:path'
import { fileURLToPath } from 'node:url'
import { contentSecurityPolicy } from './scripts/csp.mjs'

const site = dirname(fileURLToPath(import.meta.url))
const repo = resolve(site, '..')

/** Each page's policy and referrer rule, as meta tags (a static host may not let us set headers). */
const securityMeta = {
  name: 'site-security-meta',
  transformIndexHtml(html: string, context: { filename: string }) {
    const page = context.filename.replace(/^.*[\\/]/, '').replace(/\.html$/, '')
    const tags =
      `<meta http-equiv="Content-Security-Policy" content="${contentSecurityPolicy(page)}" />\n` +
      '    <meta name="referrer" content="no-referrer" />'
    return html.replace('<!--security-->', tags)
  },
}

export default {
  root: site,
  base: './',
  publicDir: resolve(site, 'public'),
  plugins: [securityMeta],
  resolve: {
    // The engine's renderer imports pixi.js; it lives in env/node_modules (the repository's one install).
    alias: [
      { find: /^pixi\.js$/, replacement: realpathSync(resolve(repo, 'env/node_modules/pixi.js/lib/index.mjs')) },
      { find: /^pixi\.js\/unsafe-eval$/, replacement: realpathSync(resolve(repo, 'env/node_modules/pixi.js/lib/unsafe-eval/init.mjs')) },
    ],
  },
  build: {
    outDir: resolve(site, 'dist'),
    emptyOutDir: true,
    target: 'es2022',
    sourcemap: false,
    chunkSizeWarningLimit: 2000,
    rollupOptions: {
      input: {
        index: resolve(site, 'index.html'),
        watch: resolve(site, 'watch.html'),
        play: resolve(site, 'play.html'),
      },
    },
  },
  server: { port: 5181, fs: { allow: [repo] } },
}
