/**
 * The paper's solo table (paper/wmac/main.tex, Table 2; built from results/paper/tables.md, Table 1): each player alone
 * on the same 105 games (35 maps, 3 variations each). Kills a game (20 at most), games won, and the list price of a game.
 */
export interface SoloRow {
  player: string
  kills: number
  wins: number
  dollarsPerGame: number | null
  /** A reference player that uses no language model. */
  reference?: boolean
  note?: string
}

export const SOLO_GAMES = 105

export const SOLO: SoloRow[] = [
  { player: 'Claude Opus 5.5', kills: 15.7, wins: 54, dollarsPerGame: 2.08 },
  { player: 'GPT-6.1 Sol', kills: 15.5, wins: 49, dollarsPerGame: 1.26 },
  { player: 'Claude Sonnet 5.5', kills: 10.5, wins: 8, dollarsPerGame: 0.55 },
  { player: 'Claude Haiku 5.5', kills: 10.4, wins: 11, dollarsPerGame: 0.06 },
  { player: 'GPT-6 Luna', kills: 10.2, wins: 18, dollarsPerGame: 0.08 },
  { player: 'GLM 5', kills: 8.7, wins: 4, dollarsPerGame: 0.49 },
  { player: 'TypeSafe Jev 1.14', kills: 4.7, wins: 1, dollarsPerGame: 0.02, note: 'a decision model, not a language model' },
  { player: 'The game’s autopilot', kills: 15.1, wins: 41, dollarsPerGame: null, reference: true, note: 'hand-written rules, acting every frame' },
  { player: 'Hint follower', kills: 11.1, wins: 12, dollarsPerGame: null, reference: true, note: 'a script that does what the hints say' },
  { player: 'Turret', kills: 9.3, wins: 9, dollarsPerGame: null, reference: true, note: 'never moves, faces up, always fires' },
]
