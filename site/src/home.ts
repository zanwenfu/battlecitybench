/** The home page: the benchmark in plain words and the paper's solo table. */
import { BRAND } from './brand'
import { el, frame } from './layout'
import { SOLO, SOLO_GAMES } from './results'

frame('index', BRAND.name)

for (const node of document.querySelectorAll<HTMLElement>('[data-brand]')) {
  node.textContent = BRAND[node.dataset.brand as 'name' | 'game'] ?? ''
}

document.getElementById('results-caption')!.textContent =
  `The same ${SOLO_GAMES} games for every player: all 35 maps, 3 variations each, turn by turn as described above. ` +
  'Kills a game (20 at most), games won, and what a game cost at the provider’s list prices.'

const body = document.querySelector('#results-table tbody')!
for (const row of SOLO) {
  const tr = el('tr', row.reference ? 'reference' : undefined)
  const who = el('th')
  who.scope = 'row'
  who.append(el('span', undefined, row.player))
  if (row.note != null) who.append(el('span', 'row-note', row.note))
  tr.append(
    who,
    el('td', undefined, row.kills.toFixed(1)),
    el('td', undefined, `${row.wins} of ${SOLO_GAMES}`),
    el('td', undefined, row.dollarsPerGame == null ? '–' : `$${row.dollarsPerGame.toFixed(2)}`),
  )
  body.append(tr)
}
