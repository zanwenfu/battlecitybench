/**
 * The parts every page shares: the top bar with the name and the three pages, and the footer. Built with textContent
 * only, like everything else on the site.
 */
import '../../env/viewer/styles.css'
import './site.css'
import { paintToDataUrl } from '../../battle-city/src/render/canvasImage'
import { drawTank } from '../../battle-city/src/render/sprites/tank'
import { BRAND } from './brand'

export const TANK_ICONS = (['yellow', 'green', 'silver', 'red'] as const).map((color) =>
  paintToDataUrl(16, 16, (ctx) => drawTank(ctx, 'player', 'basic', color, 0)),
)

export function el<K extends keyof HTMLElementTagNameMap>(tag: K, className?: string, text?: string): HTMLElementTagNameMap[K] {
  const node = document.createElement(tag)
  if (className) node.className = className
  if (text != null) node.textContent = text
  return node
}

export const $ = <T extends HTMLElement = HTMLElement>(id: string): T => document.getElementById(id) as T

const PAGES: [string, string][] = [
  ['index.html', 'About'],
  ['watch.html', 'Watch'],
  ['play.html', 'Play'],
]

/** The top bar and the footer, around the page's own <main>. */
export function frame(page: 'index' | 'watch' | 'play', title: string): void {
  document.title = page === 'index' ? `${BRAND.name}: ${BRAND.tagline}` : `${title} · ${BRAND.titleSuffix}`
  const icon = document.querySelector<HTMLLinkElement>('link[rel="icon"]')
  if (icon != null) icon.href = TANK_ICONS[0]

  const bar = el('header', 'topbar')
  const brand = el('a', 'brand')
  brand.href = 'index.html'
  const logo = el('img', 'tank-icon')
  logo.src = TANK_ICONS[0]
  logo.alt = ''
  const words = el('div')
  words.append(el('span', 'brand-name', BRAND.name), el('span', 'brand-sub', BRAND.tagline))
  brand.append(logo, words)
  const nav = el('nav', 'site-nav')
  nav.setAttribute('aria-label', 'Pages')
  for (const [href, label] of PAGES) {
    const link = el('a', undefined, label)
    link.href = href
    if (href === `${page}.html`) link.setAttribute('aria-current', 'page')
    nav.append(link)
  }
  bar.append(brand, nav)
  const band = el('div', 'brick-band')
  band.setAttribute('aria-hidden', 'true')
  document.body.prepend(bar, band)

  const footer = el('footer', 'site-footer')
  footer.append(el('p', undefined, BRAND.notAffiliated))
  const notes = el('p', 'muted')
  notes.append(document.createTextNode('This site keeps no data about you: no cookies, no analytics, no accounts. '))
  const licences = el('a', undefined, 'Licences of the code it runs')
  licences.href = 'licenses.txt'
  notes.append(licences, document.createTextNode('.'))
  footer.append(notes)
  document.body.append(footer)
}
