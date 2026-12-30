/**
 * What the public site's game list says beyond the library's: a short name for each game's address
 * ("claude-opus-5-5-map-14"), and who won the games of three or more, read from the logs when the site is exported.
 */
import type { LibraryEntry } from './library.ts'

const word = (text: string) => text.toLowerCase().replace(/[^a-z0-9]+/g, '-').replace(/^-|-$/g, '')
const model = (label: string) => word(/^(Opus|Sonnet|Haiku) /.test(label) ? `Claude ${label}` : label)
const RULES: Record<string, string> = { 'Only 30 bullets': '30-bullets', 'No hints': 'no-hints', 'Standing still costs a life': 'no-standing-still' }

function base(e: LibraryEntry): string {
  const [first, second] = e.players.map((p) => model(p.label))
  const who = e.format === 'duel' ? `${first}-vs-${second}`
    : e.format === 'free-for-all' ? 'free-for-all'
    : e.format === 'one-vs-two' ? 'one-against-two'
    : e.rules === 'One model drives both tanks' ? `${first}-drives-both-tanks`
    : e.format === 'talk' ? `two-${first}-with-messages`
    : e.format === 'team' ? `two-${first}`
    : first
  return [who, RULES[e.rules], e.mode === 'realtime' ? 'real-time' : undefined, `map-${e.stage}`].filter((x) => x != null).join('-')
}

/** Gives every game its name; games that would share one are numbered by date (-2, -3, ...). */
export function addSlugs(entries: LibraryEntry[]): LibraryEntry[] {
  const seen = new Map<string, number>()
  const slugs = new Map<string, string>()
  for (const e of [...entries].sort((a, b) => (a.name < b.name ? -1 : 1))) {
    const name = base(e)
    const n = (seen.get(name) ?? 0) + 1
    seen.set(name, n)
    slugs.set(e.name, n === 1 ? name : `${name}-${n}`)
  }
  return entries.map((e) => ({ ...e, slug: slugs.get(e.name) }))
}

const full = (label: string) => (/^(Opus|Sonnet|Haiku) /.test(label) ? `Claude ${label}` : label)
type Log = { config: any; summary: any }

/** The list entry with what its log says: both tanks' kills in a team, and the winner of a game of three or more. */
export function addDetails(e: LibraryEntry, { config, summary }: Log): LibraryEntry {
  const total = (kills: Record<string, number> | undefined) => Object.values(kills ?? {}).reduce((a, b) => a + b, 0)
  if (e.format === 'team' || e.format === 'talk') return { ...e, kills: total(summary.kills) + total(summary.p2?.kills) }
  if (e.format !== 'free-for-all' && e.format !== 'one-vs-two') return e
  const teams: number[] = config.arena.teams
  const seats: { slot: number; place: number; kills_total: number }[] = summary.seats
  const won = seats.filter((s) => (e.format === 'free-for-all' ? s.place === 1 : teams[s.slot] === summary.winning_team))
  const winners = won.map((s) => e.players[s.slot].label)
  const outcome = winners.length === 0 ? 'Draw' : `${winners.map(full).join(' and ')} won${e.format === 'free-for-all' ? ` with ${won[0].kills_total} kills` : ''}`
  return { ...e, teams, winners, outcome }
}
