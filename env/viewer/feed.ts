/**
 * The move log: one card per model answer, newest on top, in step with the game on screen. Each
 * card says what the model chose, the plan it wrote, its reasoning summary (when the run logged
 * one), what happened, how long it took and what it cost, and can show the exact prompt it read.
 *
 * Model output is untrusted text, so it only ever goes into textContent.
 */
import type { PlayerAction } from '../src/env'
import type { Decision, RunConfig, RunLog, TurnRecord } from './replay'

/** A duel's P2 answers in its own view, turned 180 degrees: its "up" is down on this screen. */
const TURNED: Record<string, string> = {
  up: 'down', down: 'up', left: 'right', right: 'left',
  face_up: 'face_down', face_down: 'face_up', face_left: 'face_right', face_right: 'face_left',
}
export const onScreen = (direction: string | null | undefined) => (direction == null ? direction : TURNED[direction] ?? direction)

const ARROWS: Record<string, string> = { up: '↑', down: '↓', left: '←', right: '→' }

/** One card's worth of facts, from either kind of log. */
interface Entry {
  slot: number
  title: string
  when: string
  decision: Decision
  /** null in real time when the reply was unusable and the keys didn't change. */
  action: PlayerAction | null
  outcomeLabel: string
  outcome: string | null | undefined
  cost: number | null | undefined
  prompt: string | undefined
  /** Talk games: the message sent to the teammate with this answer. */
  message?: string | null
}

export function moveWords(
  move: string | null,
  cells?: number | null,
  thenFace?: string | null,
): { arrow: string; words: string } {
  if (move == null) return { arrow: '×', words: 'No valid answer' }
  if (move in ARROWS) {
    const distance = cells == null ? '' : ` ${Number(cells.toFixed(2))} ${cells === 1 ? 'cell' : 'cells'}`
    const turn = cells != null && thenFace != null ? `, then face ${thenFace}` : ''
    return { arrow: ARROWS[move], words: `Drive ${move}${distance}${turn}` }
  }
  if (move.startsWith('face_')) {
    const direction = move.slice('face_'.length)
    return { arrow: ARROWS[direction] ?? '?', words: `Turn to face ${direction}` }
  }
  return { arrow: '■', words: 'Stay still' }
}

export function formatCost(dollars: number): string {
  if (dollars === 0) return '$0'
  if (dollars < 0.001) return `$${dollars.toFixed(5)}`
  if (dollars < 1) return `$${dollars.toFixed(4)}`
  return `$${dollars.toFixed(2)}`
}

function entriesOf(record: TurnRecord, realtime: boolean): Entry[] {
  if (realtime) {
    const asked = record.asked_tick ?? record.tick
    const waited = record.tick - asked
    return [{
      slot: record.player ?? 0,
      title: `Answer ${record.turn}`,
      when: `asked at ${(asked / 60).toFixed(1)} s of game time, answered ${(waited / 60).toFixed(1)} s later`,
      decision: record.decision,
      action: record.action,
      outcomeLabel: 'The game told it, about its last answer:',
      outcome: record.outcome_of_previous_order,
      cost: record.cost_usd,
      prompt: record.prompt,
    }]
  }
  const when = `at ${(record.tick / 60).toFixed(1)} s of game time`
  const entries: Entry[] = [{
    slot: record.player ?? 0, title: `Turn ${record.turn}`, when, decision: record.decision, action: record.action,
    outcomeLabel: 'The game told it:', outcome: record.outcome, cost: record.cost_usd, prompt: record.prompt, message: record.message,
  }]
  if (record.p2 != null) {
    const p2 = record.p2
    entries.push({
      slot: 1, title: `Turn ${record.turn}`, when, decision: p2.decision, action: p2.action,
      outcomeLabel: 'The game told it:', outcome: p2.outcome, cost: p2.cost_usd, prompt: p2.prompt, message: p2.message,
    })
  }
  return entries
}

function el<K extends keyof HTMLElementTagNameMap>(tag: K, className?: string, text?: string): HTMLElementTagNameMap[K] {
  const node = document.createElement(tag)
  if (className) node.className = className
  if (text != null) node.textContent = text
  return node
}

export class Feed {
  private rendered = 0
  private filter: 'all' | 'p1' | 'p2' = 'all'
  private arena = false
  private versus = false
  private joint = false

  /**
   * @param list where the cards go
   * @param chips the All / P1 / P2 filter, shown only with two models
   * @param nameOf a readable model name for a player slot
   * @param iconOf a tank picture for a player slot
   */
  constructor(
    private readonly list: HTMLElement,
    private readonly chips: HTMLElement,
    private readonly nameOf: (slot: number) => string,
    private readonly iconOf: (slot: number) => string,
  ) {
    chips.addEventListener('click', (event) => {
      const button = (event.target as HTMLElement).closest<HTMLButtonElement>('button[data-filter]')
      if (button == null) return
      this.filter = button.dataset.filter as 'all' | 'p1' | 'p2'
      for (const chip of chips.querySelectorAll('button')) chip.setAttribute('aria-pressed', String(chip === button))
      list.dataset.filter = this.filter
    })
  }

  reset(config: RunConfig | null): void {
    this.rendered = 0
    this.arena = config?.arena != null
    this.versus = config?.versus === true
    this.joint = /joint/.test(String((config as { prompt_version?: string } | null)?.prompt_version ?? ''))
    this.list.replaceChildren(this.placeholder('The model\u2019s moves appear here as the game plays.'))
    const two = config?.p2 != null
    this.chips.hidden = !two
    this.filter = 'all'
    this.list.dataset.filter = 'all'
    for (const chip of this.chips.querySelectorAll('button')) chip.setAttribute('aria-pressed', String(chip.dataset.filter === 'all'))
  }

  /** Show the first `count` turn records of the log (the ones the replay has reached). */
  sync(log: RunLog, count: number): void {
    const config = log.config
    if (config == null) return
    if (count < this.rendered) this.reset(config)
    if (count === this.rendered) return
    const realtime = config.mode === 'realtime'
    const fresh = log.turns.slice(this.rendered, count).flatMap((record) => entriesOf(record, realtime))
    if (this.rendered === 0) this.list.replaceChildren()
    this.rendered = count
    // Newest on top. If the reader has scrolled down to an older card, keep it where it is.
    const before = this.list.scrollHeight
    const keepPlace = this.list.scrollTop > 4
    for (const entry of fresh) this.list.prepend(this.card(entry))
    if (keepPlace) this.list.scrollTop += this.list.scrollHeight - before
    while (this.list.childElementCount > 400) this.list.lastElementChild!.remove()
  }

  private placeholder(text: string): HTMLElement {
    return el('p', 'feed-empty', text)
  }

  private card(entry: Entry): HTMLElement {
    const d = entry.decision
    const card = el('article', `move p${entry.slot + 1}${d.error ? ' bad' : ''}`)

    const head = el('header', 'move-head')
    const icon = el('img', 'tank-icon')
    icon.src = this.iconOf(entry.slot)
    icon.alt = ''
    const who = el('span', 'move-who', `${this.arena ? 'Tank ' : 'P'}${entry.slot + 1} · ${this.nameOf(entry.slot)}`)
    const title = el('span', 'move-title', entry.title)
    const meta = el('span', 'move-meta')
    if (this.joint && entry.slot === 1) meta.append(el('span', undefined, 'same answer as P1'))
    else meta.append(el('span', undefined, `answered in ${d.latency_s.toFixed(1)} s`))
    if (entry.cost != null) meta.append(el('span', undefined, formatCost(entry.cost)))
    head.append(icon, title, who, meta)
    card.append(head, el('p', 'move-when', entry.when))

    const order = el('div', 'move-order')
    if (d.error) {
      order.append(el('span', 'chip chip-bad', '× Unusable reply'))
      card.append(order, el('p', 'move-error', `${d.error}. ${entry.action == null ? 'Its keys did not change.' : 'Its tank stood still.'}`))
    } else {
      const turned = this.versus && entry.slot === 1
      const { arrow, words } = moveWords(turned ? onScreen(d.move) ?? null : d.move, d.cells, turned ? onScreen(d.then_face) : d.then_face)
      order.append(el('span', 'chip chip-move', `${arrow} ${words}`))
      order.append(el('span', d.fire ? 'chip chip-fire' : 'chip chip-off', d.fire ? '✸ Fire' : 'Don\u2019t fire'))
      card.append(order)
    }
    if (entry.message) {
      const said = el('div', 'move-message')
      said.append(el('span', 'label', 'Message to teammate'), el('p', undefined, entry.message))
      card.append(said)
    }
    if (d.plan) card.append(el('blockquote', 'move-plan', d.plan))

    if (d.thinking) {
      const box = el('div', 'move-reasoning')
      box.append(el('span', 'label', 'Its reasoning'), el('p', undefined, d.thinking))
      card.append(box)
      if (d.thinking.length > 160) {
        const more = el('button', 'link move-more', 'Show all')
        more.type = 'button'
        more.addEventListener('click', () => { more.textContent = box.classList.toggle('expanded') ? 'Show less' : 'Show all' })
        card.append(more)
      }
    }
    if (entry.outcome && entry.outcome !== 'nothing') {
      const outcome = el('p', 'move-outcome')
      outcome.append(el('span', 'label', entry.outcomeLabel), document.createTextNode(` \u201c${entry.outcome}\u201d`))
      card.append(outcome)
    }
    if (entry.prompt) {
      const details = el('details', 'move-prompt')
      details.append(el('summary', undefined, 'Show the exact text the model read'))
      const pre = el('pre')
      details.append(pre)
      details.addEventListener('toggle', () => {
        if (details.open && pre.textContent === '') pre.textContent = entry.prompt!
      })
      card.append(details)
    }
    return card
  }
}
