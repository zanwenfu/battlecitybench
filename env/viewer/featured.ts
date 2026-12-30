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
    intro: 'Twenty enemy tanks arrive over three minutes. The model wins by destroying all of them before one reaches its base, the eagle at the bottom.',
    games: [
      {
        name: '20261102T205401Z_opus-v1.2_anthropic-claude-opus-5-5_turn_stage14_seed6.jsonl',
        title: 'Claude Opus 5.5 clears map 14',
        blurb: 'All twenty enemies destroyed in about a minute of game time.',
      },
      {
        name: '20261102T213257Z_glm5-v1.2_openai-zai.glm-5_turn_stage14_seed6.jsonl',
        title: 'GLM 5 on the same map',
        blurb: 'The same map and the same enemies as the Opus game. It runs out of lives after twelve.',
      },
      {
        name: '20261102T194816Z_sol-v1.2-r6_openai-global.openai.gpt-6.1-sol_turn_stage1_seed6.jsonl',
        title: 'GPT-6.1 Sol on map 1',
        blurb: 'The other top model in our study, winning the first map.',
      },
      {
        name: '20261102T041840Z_allmaps-v1.2-haiku_anthropic-claude-haiku-5-5_turn_stage21_seed6.jsonl',
        title: 'Claude Haiku 5.5 loses its base',
        blurb: 'Thirteen enemies down, then the eagle is hit.',
      },
    ],
  },
  {
    title: 'One against one',
    intro: 'Two models on a mirrored map, each guarding its own eagle. The first to hit the other side\'s eagle wins.',
    games: [
      {
        name: '20261104T061145Z_top-os_opus_vs_sol_stage33_seed6.jsonl',
        title: 'Opus 5.5 against GPT-6.1 Sol',
        blurb: 'The two strongest models in our study, head to head. Opus takes this one.',
      },
      {
        name: '20261104T061145Z_top-sj_sol_vs_jev_stage12_seed6.jsonl',
        title: 'GPT-6.1 Sol against Jev',
        blurb: 'A top language model against a commercial decision model that is not a language model.',
      },
      {
        name: '20261104T021824Z_v2m-hl_haiku_vs_luna_stage12_seed6.jsonl',
        title: 'Haiku 5.5 against GPT-6 Luna',
        blurb: 'Neither gets through in three minutes.',
      },
    ],
  },
  {
    title: 'Two tanks, one base',
    intro: 'Two tanks share one eagle. In some games they can send each other a short message every turn; open the moves to read them.',
    games: [
      {
        name: '20261102T235738Z_team-haiku_anthropic-claude-haiku-5-5_turn_stage14_seed6.jsonl',
        title: 'Two Haiku 5.5 tanks hold map 14',
        blurb: 'Each tank decides on its own, with no messages. They win with twelve enemies destroyed between them.',
      },
      {
        name: '20261117T095618Z_talkrep-b2_claude-cli-claude-haiku-5-5_turn_stage24_seed7.jsonl',
        title: 'Two Haiku 5.5 tanks that talk',
        blurb: 'Every answer carries a message for the teammate. They win map 24.',
      },
      {
        name: '20261117T215052Z_joint-c_claude-cli-claude-haiku-5-5_turn_stage27_seed8.jsonl',
        title: 'One Haiku 5.5 drives both tanks',
        blurb: 'A single model answers for both tanks at once, and wins map 27.',
      },
    ],
  },
  {
    title: 'Changed rules',
    intro: 'The same game with one rule changed, to see whether a model notices and adapts.',
    games: [
      {
        name: '20261109T091102Z_f-half2-bed-opus-am_anthropic-claude-opus-5-5_turn_stage35_seed6.jsonl',
        title: 'Opus 5.5 with only 30 bullets',
        blurb: 'Thirty bullets for the whole game and one shot per answer. Opus runs out of lives after nine kills.',
      },
      {
        name: '20261109T012339Z_r-sol_openai-global.openai.gpt-6.1-sol_turn_stage10_seed6.jsonl',
        title: 'GPT-6.1 Sol when standing still costs a life',
        blurb: 'A tank that stays in one place for three seconds is destroyed. Sol still clears the map.',
      },
      {
        name: '20261108T230514Z_q-opus-nh2-v6_anthropic-claude-opus-5-5_turn_stage3_seed6.jsonl',
        title: 'Opus 5.5 without the hints',
        blurb: 'The board text without the computed hints, such as what a shot would hit. Opus wins anyway.',
      },
      {
        name: '20261105T053831Z_nh-d-haiku_anthropic-claude-haiku-5-5_turn_stage11_seed6.jsonl',
        title: 'Haiku 5.5 without the hints',
        blurb: 'The same change on another map: Haiku loses its base after one kill.',
      },
    ],
  },
  {
    title: 'Everyone at once',
    intro: 'Several models on one map for one minute.',
    games: [
      {
        name: '20261108T050152Z_paid11-rule2_stage25_seed6_r0_s0.jsonl',
        title: 'Seven models, one map',
        blurb: 'Claude, GPT, GLM and Jev in a free-for-all.',
      },
      {
        name: '20261108T002559Z_paid9-rule1-weak_stage13_seed6_r1_s0.jsonl',
        title: 'GPT-6.1 Sol alone against two',
        blurb: 'Sol on its own against GLM 5 and Jev, who share a side.',
      },
    ],
  },
  {
    title: 'When the game does not wait',
    intro: 'In real time the game keeps running while the model thinks.',
    games: [
      {
        name: '20261102T223616Z_rt35-opus_anthropic-claude-opus-5-5_realtime_stage10_seed6.jsonl',
        title: 'Opus 5.5 in real time',
        blurb: 'The same model that clears maps when the game waits manages two kills here.',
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
