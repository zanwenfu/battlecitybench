/**
 * The hand-picked games: what a first-time visitor sees under "Watch games", and what the home page plays.
 * Each was checked against its log (players, result, map) on 17 Dec 2026. Keep the words plain: a visitor knows nothing
 * about the study.
 */

export interface FeaturedGame {
  name: string
  title: string
  blurb: string
}

export interface FeaturedGroup {
  title: string
  intro: string
  games: FeaturedGame[]
}

export const FEATURED: FeaturedGroup[] = [
  {
    title: 'One model alone',
    intro: 'The model drives the yellow tank. It wins when all 20 enemy tanks are destroyed. It loses when the eagle at the bottom is hit or its three lives are gone.',
    games: [
      {
        name: '20261102T205401Z_opus-v1.2_anthropic-claude-opus-5-5_turn_stage14_seed6.jsonl',
        title: 'Claude Opus 5.5 clears map 14',
        blurb: 'Opus destroys all 20 enemies in about a minute of game time.',
      },
      {
        name: '20261102T213257Z_glm5-v1.2_openai-zai.glm-5_turn_stage14_seed6.jsonl',
        title: 'GLM 5 on the same map',
        blurb: 'Same map and same enemies as the Opus game. GLM 5 runs out of lives after 12 kills.',
      },
      {
        name: '20261102T194816Z_sol-v1.2-r6_openai-global.openai.gpt-6.1-sol_turn_stage1_seed6.jsonl',
        title: 'GPT-6.1 Sol on map 1',
        blurb: 'The other strong model in our study. It wins the first map.',
      },
      {
        name: '20261102T041840Z_allmaps-v1.2-haiku_anthropic-claude-haiku-5-5_turn_stage21_seed6.jsonl',
        title: 'Claude Haiku 5.5 loses the eagle',
        blurb: 'Haiku destroys 13 enemies, then a shot hits the eagle.',
      },
    ],
  },
  {
    title: 'One against one',
    intro: 'Two models play each other, one from the bottom and one from the top. A model wins by hitting the other\'s eagle or by destroying its tank until it has no lives left.',
    games: [
      {
        name: '20261104T061145Z_top-os_opus_vs_sol_stage33_seed6.jsonl',
        title: 'Opus 5.5 against GPT-6.1 Sol',
        blurb: 'The two strongest models in our study. Opus wins this game.',
      },
      {
        name: '20261104T061145Z_top-sj_sol_vs_jev_stage12_seed6.jsonl',
        title: 'GPT-6.1 Sol against Jev',
        blurb: 'Jev is a commercial model that picks from fixed options and writes no text.',
      },
      {
        name: '20261104T021824Z_v2m-hl_haiku_vs_luna_stage12_seed6.jsonl',
        title: 'Haiku 5.5 against GPT-6 Luna',
        blurb: 'Three minutes pass and neither model wins.',
      },
    ],
  },
  {
    title: 'Two tanks, one team',
    intro: 'Two tanks protect the same eagle. In some games they also send each other a short message every turn, which you can read in the list of moves.',
    games: [
      {
        name: '20261102T235738Z_team-haiku_anthropic-claude-haiku-5-5_turn_stage14_seed6.jsonl',
        title: 'Two Haiku 5.5 tanks win map 14',
        blurb: 'Two copies of Haiku each drive one tank. They cannot send messages.',
      },
      {
        name: '20261117T095618Z_talkrep-b2_claude-cli-claude-haiku-5-5_turn_stage24_seed7.jsonl',
        title: 'Two Haiku 5.5 tanks that send messages',
        blurb: 'With every move, each tank sends the other a short message. They win map 24.',
      },
      {
        name: '20261117T215052Z_joint-c_claude-cli-claude-haiku-5-5_turn_stage27_seed8.jsonl',
        title: 'One Haiku 5.5 drives both tanks',
        blurb: 'One copy of Haiku chooses the moves of both tanks. It wins map 27.',
      },
    ],
  },
  {
    title: 'Changed rules',
    intro: 'The same game with one thing changed, to see how the models cope.',
    games: [
      {
        name: '20261109T091102Z_f-half2-bed-opus-am_anthropic-claude-opus-5-5_turn_stage35_seed6.jsonl',
        title: 'Opus 5.5 with only 30 bullets',
        blurb: 'Opus gets 30 bullets for the whole game. It runs out of lives after 9 kills.',
      },
      {
        name: '20261109T012339Z_r-sol_openai-global.openai.gpt-6.1-sol_turn_stage10_seed6.jsonl',
        title: 'GPT-6.1 Sol when standing still costs a life',
        blurb: 'A tank that stays in one place for 3 seconds is destroyed. Sol still wins.',
      },
      {
        name: '20261108T230514Z_q-opus-nh2-v6_anthropic-claude-opus-5-5_turn_stage3_seed6.jsonl',
        title: 'Opus 5.5 without hints',
        blurb: 'Models normally read hints with the board, such as what a shot would hit. Opus wins without them.',
      },
      {
        name: '20261105T053831Z_nh-d-haiku_anthropic-claude-haiku-5-5_turn_stage11_seed6.jsonl',
        title: 'Haiku 5.5 without hints',
        blurb: 'Haiku plays without hints on another map. The eagle is hit after one kill.',
      },
    ],
  },
  {
    title: 'Three or more models',
    intro: 'Several models play each other on one map for one minute. The most kills win.',
    games: [
      {
        name: '20261108T050152Z_paid11-rule2_stage25_seed6_r0_s0.jsonl',
        title: 'Seven models, one map',
        blurb: 'Every model plays for itself. Opus finishes first with 6 kills.',
      },
      {
        name: '20261108T002559Z_paid9-rule1-weak_stage13_seed6_r1_s0.jsonl',
        title: 'GPT-6.1 Sol alone against two',
        blurb: 'Sol plays alone against a team of GLM 5 and Jev.',
      },
    ],
  },
  {
    title: 'In real time',
    intro: 'Here the game does not pause. It keeps running while the model thinks.',
    games: [
      {
        name: '20261102T223616Z_rt35-opus_anthropic-claude-opus-5-5_realtime_stage10_seed6.jsonl',
        title: 'Opus 5.5 in real time',
        blurb: 'Opus wins this map when the game waits for it. In real time it gets 2 kills.',
      },
    ],
  },
]

/** The games the home page plays, in order. */
export const HERO_GAMES = [
  FEATURED[0].games[0],
  FEATURED[1].games[0],
  FEATURED[2].games[1],
  FEATURED[4].games[0],
]
