/**
 * The "Watch games" library and the home page's highlights: lists of saved games from /api/library, with filters.
 */
import { FEATURED } from './featured'
import { STATIC_SITE } from './backend'
import { gamePath } from './routes'
import type { GameFormat, LibraryEntry } from './library.ts'

/** A player's name as a newcomer reads it: "Claude Opus 5.5", not "Opus 5.5". */
export function longLabel(label: string): string {
  return /^(Opus|Sonnet|Haiku) /.test(label) ? `Claude ${label}` : label
}

export const FORMAT_LABEL: Record<GameFormat, string> = {
  solo: 'One model alone',
  team: 'Two tanks, one team',
  talk: 'Team with messages',
  duel: 'One against one',
  'free-for-all': 'Free-for-all',
  'one-vs-two': 'One against two',
  human: 'Human',
}

const FORMAT_ORDER: GameFormat[] = ['solo', 'duel', 'team', 'talk', 'free-for-all', 'one-vs-two', 'human']
const PAGE = 60

export interface WatchDeps {
  /** A data URL of the map's picture, for stage 1-35. */
  thumb(stage: number): string
}

function el<K extends keyof HTMLElementTagNameMap>(tag: K, className?: string, text?: string): HTMLElementTagNameMap[K] {
  const node = document.createElement(tag)
  if (className) node.className = className
  if (text != null) node.textContent = text
  return node
}

/** How a game ended, in words a newcomer follows: "Won", "Lost after 12 kills", "Claude Opus 5.5 won". */
export function resultWords(entry: LibraryEntry): string {
  const kills = entry.kills == null ? '' : ` after ${entry.kills} kill${entry.kills === 1 ? '' : 's'}`
  if (entry.format === 'solo' || entry.format === 'team' || entry.format === 'talk' || entry.format === 'human') {
    if (entry.won === true) return 'Won'
    if (entry.result === 'eagle') return `Eagle hit${kills}`
    if (entry.result === 'dead') return `Out of lives${kills}`
    if (entry.result === 'ammo') return `Out of bullets${kills}`
    return entry.headline
  }
  if (entry.outcome != null) return entry.outcome
  if (entry.result === 'timeout') return 'No winner in 3 minutes'
  return entry.headline.replace(/^(Opus|Sonnet|Haiku) /, 'Claude $1 ')
}

/** Did this model win, lose, or neither? Without a model, only the games against the game's own enemies have an answer. */
function outcomeFor(entry: LibraryEntry, player: string): 'won' | 'lost' | 'none' | null {
  if (entry.format === 'solo' || entry.format === 'team' || entry.format === 'talk' || entry.format === 'human') return entry.won === true ? 'won' : entry.won === false ? 'lost' : null
  const winners = entry.winners ?? (entry.result === 'p1' ? [entry.players[0].label] : entry.result === 'p2' ? [entry.players[1].label] : [])
  if (winners.length === 0) return 'none'
  return player === '' ? null : winners.includes(player) ? 'won' : 'lost'
}

const RULE_WORDS: Record<string, string> = { Standard: 'Normal rules' }

function when(iso: string): string {
  return new Date(iso).toLocaleString([], { month: 'short', day: 'numeric', hour: 'numeric', minute: '2-digit' })
}

function money(usd: number | null): string | null {
  if (usd == null || usd === 0) return null
  return usd < 0.01 ? '<$0.01' : `$${usd.toFixed(2)}`
}

function players(entry: LibraryEntry): HTMLElement {
  const box = el('span', 'players')
  const rivals = entry.format === 'duel' || entry.format === 'free-for-all' || entry.format === 'one-vs-two'
  // Each side together, the lone tank first: "GPT-6.1 Sol vs Jev 1.14 + GLM 5".
  const side = (i: number) => entry.teams?.[i] ?? (rivals ? i : 0)
  const size = (i: number) => entry.players.filter((_, k) => side(k) === side(i)).length
  const order = entry.players.map((_, i) => i).sort((a, b) => size(a) - size(b) || side(a) - side(b) || a - b)
  order.forEach((slot, i) => {
    const p = entry.players[slot]
    if (i > 0) box.append(el('span', 'joiner', side(slot) === side(order[i - 1]) ? '+' : 'vs'))
    const tag = el('span', `player fam-${p.family}`)
    tag.append(el('span', 'fam-dot'), document.createTextNode(longLabel(p.label)))
    box.append(tag)
  })
  return box
}

function tone(entry: LibraryEntry): string {
  if (entry.broken) return 'tone-broken'
  if (entry.result === 'unfinished') return 'tone-neutral'
  if (entry.format === 'duel' || entry.format === 'free-for-all' || entry.format === 'one-vs-two') return 'tone-neutral'
  return entry.won === true ? 'tone-win' : entry.won === false ? 'tone-loss' : 'tone-neutral'
}

/** One game as a card (home highlights) or a row (the library): both link to the game's replay. */
export function gameCard(entry: LibraryEntry, deps: WatchDeps, variant: 'card' | 'row'): HTMLAnchorElement {
  const link = el('a', `game-${variant} ${tone(entry)}`)
  link.href = gamePath(entry)
  const thumb = el('span', 'thumb')
  if (entry.stage != null && entry.stage >= 1 && entry.stage <= 35) {
    const img = el('img')
    img.src = deps.thumb(entry.stage)
    img.alt = ''
    thumb.append(img)
  }
  thumb.append(el('span', 'thumb-map', entry.stage != null ? `Map ${entry.stage}` : ''))
  const body = el('span', 'game-body')
  const top = el('span', 'game-top')
  top.append(el('span', `badge fmt-${entry.format}`, FORMAT_LABEL[entry.format]))
  if (entry.mode === 'realtime') top.append(el('span', 'badge badge-soft', 'Real time'))
  if (entry.rules !== 'Standard') top.append(el('span', 'badge badge-rule', entry.rules))
  top.append(el('span', 'headline', resultWords(entry)))
  body.append(top, players(entry))
  const meta = el('span', 'game-meta')
  const bits = [
    entry.gameSeconds != null ? `${Math.round(entry.gameSeconds)} s of game time` : null,
    money(entry.costUsd) == null ? null : `AI cost ${money(entry.costUsd)}`,
    ...(STATIC_SITE ? [] : [entry.seed != null ? `variation ${entry.seed}` : null, when(entry.date)]),
  ].filter((b): b is string => b != null)
  meta.textContent = bits.join(' · ')
  body.append(meta)
  link.append(thumb, body)
  return link
}

/**
 * The hand-picked games (featured.ts), in their groups, each with a plain title and one sentence. `compact` shows one
 * game per group without the group headings, for the home page.
 */
export function renderFeatured(container: HTMLElement, byName: Map<string, LibraryEntry>, deps: WatchDeps, compact = false): void {
  const parts: HTMLElement[] = []
  for (const group of compact ? FEATURED.slice(0, 4) : FEATURED) {
    const games = group.games.filter((g) => byName.has(g.name)).slice(0, compact ? 1 : undefined)
    if (games.length === 0) continue
    const cards = games.map((g) => featuredCard(g.title, g.blurb, byName.get(g.name)!, deps, compact ? group.title : null))
    if (compact) {
      parts.push(...cards)
      continue
    }
    const section = el('section', 'feature-group')
    const head = el('div', 'feature-head')
    head.append(el('h2', undefined, group.title), el('p', undefined, group.intro))
    const grid = el('div', 'feature-grid')
    grid.append(...cards)
    section.append(head, grid)
    parts.push(section)
  }
  if (compact) {
    const grid = el('div', 'feature-grid compact')
    grid.append(...parts)
    container.replaceChildren(grid)
  } else container.replaceChildren(...parts)
  if (parts.length === 0) container.replaceChildren(el('p', 'muted', 'Loading the games…'))
}

function featuredCard(title: string, blurb: string, entry: LibraryEntry, deps: WatchDeps, kicker: string | null): HTMLAnchorElement {
  const link = el('a', `feature-card ${tone(entry)}`)
  link.href = gamePath(entry)
  const thumb = el('span', 'feature-thumb')
  if (entry.stage != null && entry.stage >= 1 && entry.stage <= 35) {
    const img = el('img')
    img.src = deps.thumb(entry.stage)
    img.alt = ''
    thumb.append(img)
  }
  thumb.append(el('span', 'feature-play', '▶'))
  const body = el('span', 'feature-body')
  if (kicker != null) body.append(el('span', 'feature-kicker', kicker))
  body.append(el('span', 'feature-title', title), el('span', 'feature-blurb', blurb))
  // On the home page (with a kicker) the card stays short: no player list.
  const foot = el('span', 'feature-foot')
  if (kicker == null) foot.append(players(entry))
  foot.append(el('span', 'feature-result', resultWords(entry)))
  body.append(foot)
  link.append(thumb, body)
  return link
}

/** A few games worth opening first: per format, a recent finished one, decisive games preferred. */
export function highlights(entries: LibraryEntry[]): LibraryEntry[] {
  const out: LibraryEntry[] = []
  const good = entries.filter((e) => !e.broken && e.result !== 'unfinished')
  const pick = (test: (e: LibraryEntry) => boolean) => {
    const found = good.find((e) => test(e) && !out.includes(e))
    if (found != null) out.push(found)
  }
  const top = (e: LibraryEntry) => e.players.some((p) => /Opus|Sol/.test(p.label))
  pick((e) => e.format === 'solo' && e.won === true && top(e))
  pick((e) => e.format === 'duel' && e.players.every((p) => /Opus|Sol/.test(p.label)))
  pick((e) => e.format === 'free-for-all')
  pick((e) => e.format === 'one-vs-two')
  pick((e) => e.format === 'team' || e.format === 'talk')
  pick((e) => e.format === 'solo' && e.won === false)
  pick((e) => e.format === 'duel')
  pick((e) => e.format === 'human')
  return out.slice(0, 6)
}

/** The library page: filters on top, a list of rows, more on demand. */
export class LibraryView {
  private entries: LibraryEntry[] = []
  private format: GameFormat | '' = ''
  private shown = PAGE

  constructor(private readonly deps: WatchDeps) {
    for (const id of ['filter-player', 'filter-result', 'filter-rules', 'filter-map', 'filter-mode', 'filter-broken']) {
      document.getElementById(id)!.addEventListener('change', () => this.reset())
    }
    document.getElementById('filter-text')!.addEventListener('input', () => this.reset())
    document.getElementById('library-more')!.addEventListener('click', () => {
      this.shown += PAGE
      this.render()
    })
    document.getElementById('filter-format')!.addEventListener('click', (event) => {
      const button = (event.target as HTMLElement).closest<HTMLButtonElement>('button[data-format]')
      if (button == null) return
      this.format = button.dataset.format as GameFormat | ''
      this.reset()
    })
  }

  /** "Start here" (the hand-picked games) or every saved game. */
  setTab(all: boolean): void {
    document.getElementById('library-featured')!.hidden = all
    document.getElementById('library-all')!.hidden = !all
    document.getElementById('tab-featured')!.setAttribute('aria-selected', String(!all))
    document.getElementById('tab-all')!.setAttribute('aria-selected', String(all))
  }

  get loaded(): boolean {
    return this.entries.length > 0
  }

  setEntries(entries: LibraryEntry[]): void {
    // The public list is a fixed set: by kind of game, normal rules first, then by map. Locally the newest come first.
    const order = (e: LibraryEntry) => [FORMAT_ORDER.indexOf(e.format), e.rules === 'Standard' && e.mode === 'turn' ? 0 : 1, e.stage ?? 99]
    this.entries = STATIC_SITE ? [...entries].sort((a, b) => order(a).map((x, i) => x - order(b)[i]).find((d) => d !== 0) ?? 0) : entries
    this.fillMenus()
    this.render()
  }

  /** Open the library with a format already chosen (from a link such as /watch?format=duel). */
  setFormat(format: string | null): void {
    this.format = format != null && format in FORMAT_LABEL ? (format as GameFormat) : ''
    this.reset()
  }

  private reset(): void {
    this.shown = PAGE
    this.render()
  }

  private value(id: string): string {
    return (document.getElementById(id) as HTMLInputElement | HTMLSelectElement).value
  }

  private fillMenus(): void {
    const player = document.getElementById('filter-player') as HTMLSelectElement
    const keep = player.value
    const families = new Map<string, string>()
    for (const e of this.entries) for (const p of e.players) families.set(p.label, p.family)
    const labels = [...families.keys()].sort()
    const group = (title: string, test: (family: string) => boolean) => {
      const og = el('optgroup')
      og.label = title
      og.append(...labels.filter((l) => test(families.get(l)!)).map((l) => Object.assign(el('option', undefined, longLabel(l)), { value: l })))
      return og
    }
    player.replaceChildren(
      Object.assign(el('option', undefined, 'Any model'), { value: '' }),
      ...[
        group('Language models', (f) => ['claude', 'gpt', 'glm', 'grok', 'other'].includes(f)),
        group('Not language models', (f) => f === 'jev' || f === 'script'),
        group('People', (f) => f === 'human'),
      ].filter((g) => g.children.length > 0),
    )
    player.value = labels.includes(keep) ? keep : ''
    const rules = document.getElementById('filter-rules') as HTMLSelectElement
    const keepRules = rules.value
    const counts = new Map<string, number>()
    for (const e of this.entries) if (!e.broken) counts.set(e.rules, (counts.get(e.rules) ?? 0) + 1)
    const names = [...counts.keys()].sort((a, b) => (a === 'Standard' ? -1 : b === 'Standard' ? 1 : (counts.get(b)! - counts.get(a)!)))
    rules.replaceChildren(
      Object.assign(el('option', undefined, 'Any rules'), { value: '' }),
      ...names.map((n) => Object.assign(el('option', undefined, `${RULE_WORDS[n] ?? n} (${counts.get(n)})`), { value: n })),
    )
    rules.value = names.includes(keepRules) ? keepRules : ''
    const map = document.getElementById('filter-map') as HTMLSelectElement
    if (map.options.length === 0) {
      map.append(Object.assign(el('option', undefined, 'Any map'), { value: '' }))
      for (let i = 1; i <= 35; i += 1) map.append(Object.assign(el('option', undefined, `Map ${i}`), { value: String(i) }))
    }
  }

  private filtered(): LibraryEntry[] {
    const player = this.value('filter-player')
    const result = this.value('filter-result')
    const map = this.value('filter-map')
    const rules = this.value('filter-rules')
    const mode = this.value('filter-mode')
    const text = this.value('filter-text').trim().toLowerCase()
    const broken = (document.getElementById('filter-broken') as HTMLInputElement).checked
    return this.entries.filter((e) => {
      if (!broken && e.broken) return false
      if (this.format !== '' && e.format !== this.format) return false
      if (player !== '' && !e.players.some((p) => p.label === player)) return false
      if (map !== '' && String(e.stage) !== map) return false
      if (rules !== '' && e.rules !== rules) return false
      if (mode !== '' && e.mode !== mode) return false
      if (result !== '' && outcomeFor(e, player) !== (result === 'draw' ? 'none' : result)) return false
      if (text !== '') {
        const hay = `${e.name} ${e.players.map((p) => p.label).join(' ')} ${FORMAT_LABEL[e.format]} map ${e.stage} ${e.headline}`.toLowerCase()
        if (!hay.includes(text)) return false
      }
      return true
    })
  }

  render(): void {
    const chips = document.getElementById('filter-format')!
    const visible = this.entries.filter((e) => !e.broken || (document.getElementById('filter-broken') as HTMLInputElement).checked)
    const counts = new Map<string, number>()
    for (const e of visible) counts.set(e.format, (counts.get(e.format) ?? 0) + 1)
    const formats = FORMAT_ORDER.filter((f) => (counts.get(f) ?? 0) > 0)
    chips.replaceChildren(
      ...[['', `All (${visible.length})`] as const, ...formats.map((f) => [f, `${FORMAT_LABEL[f]} (${counts.get(f)})`] as const)].map(([f, label]) => {
        const b = el('button', undefined, label)
        b.type = 'button'
        b.dataset.format = f
        b.setAttribute('aria-pressed', String(f === this.format))
        return b
      }),
    )
    const list = document.getElementById('library-list')!
    const rows = this.filtered()
    document.getElementById('library-count')!.textContent = this.entries.length === 0
      ? 'Loading the saved games…'
      : `${rows.length} game${rows.length === 1 ? '' : 's'}${rows.length > this.shown ? `, showing ${this.shown}` : ''}`
    list.replaceChildren(...rows.slice(0, this.shown).map((e) => gameCard(e, this.deps, 'row')))
    if (rows.length === 0 && this.entries.length > 0) list.append(el('p', 'empty', 'No game matches these filters.'))
    document.getElementById('library-more')!.hidden = rows.length <= this.shown
  }
}
