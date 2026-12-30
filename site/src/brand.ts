/**
 * Every name and naming line the site shows, in one place. The benchmark's name and look are an open question (the game
 * is Bandai Namco's; its look here comes from an open-source re-implementation), so change them here only.
 */
export const BRAND = {
  /** The benchmark's name, as the paper calls it. */
  name: 'BattleCityBench',
  /** One line under the name. */
  tagline: 'Language-model agents play a classic tank game through text',
  /** The game, as named in the text. */
  game: 'Battle City',
  /** The browser tab's title after the page's own: "Watch · BattleCityBench". */
  titleSuffix: 'BattleCityBench',
  /** The footer's line on names and ownership. */
  notAffiliated:
    'This research site is not affiliated with, endorsed by or sponsored by Bandai Namco Entertainment. ' +
    'Battle City is a 1985 Namco game and its name belongs to its owner. The game here is an open-source ' +
    're-implementation (feichao93/battle-city, MIT licence), run unmodified.',
} as const
