# LLM harness

How a language model plays Battle City in this repo, alone or with a teammate (the built-in AI or
a second model). Our own small loop calls the model's API
once per decision. No agent product (Claude Code, OpenCode, ...) sits in between, so every model
gets the same prompt, timing and limits, and the results compare models directly. Models come
from a provider you choose in a config file or on the command line: Anthropic (Claude), OpenAI,
or any OpenAI-compatible server.

## Two modes

There are two ways to run a game. Pick one with `mode` in `[run]` or `--mode`:

| | `turn` (default) | `realtime` |
| --- | --- | --- |
| While the model thinks | The game is frozen | The game keeps running: enemies, bullets and any teammate move on their own |
| A slow answer costs | Wall-clock time and money, never points | Game time: the world has moved on when the answer lands |
| How much game time one answer covers | Fixed: `decision_ticks` frames (default 12 = 0.2 s) | However long the model took. 3 s of thinking = 3 s of game time at `speed = 1` |
| What it measures | Decisions only | Decisions and how fast they are made |
| Same settings give the same game | Yes, always | Only with the same answers at the same frames, since latency varies. Each run is still replayed exactly from its log. |

### Turn mode

The game is turn-based from the model's point of view. It only moves when the runner calls
`step()`, so nothing happens while the model thinks:

```
  ┌─ 1. the game is frozen; the runner turns the current state into text (rules + this turn)
  │  2. the model is called and thinks: the game stays frozen however long this takes
  │  3. its JSON answer {plan, move, fire} is checked and turned into key presses
  │  4. the game runs 12 frames (0.2 s of game time) with those keys held, then freezes again
  └─ 5. the new state goes back to step 1, until the stage is won, lost, or a limit is hit
```

So slow answers cost wall-clock time and API money but never cost points. Turn mode measures
decisions, not reaction speed. `--decision-ticks` sets how much game time passes per answer.

```
env.step() → observation ──render_turn()──▶ turn text ──▶ model (rules + turn, JSON schema)
     ▲                                                          │
     └──────────── to_env_action() ◀── validated {plan, move, fire} ◀┘
```

### Real-time mode

The game runs on the wall clock, 60 frames per second times `speed`, whether or not the model
has answered (`python/battle_city_bench/llm/realtime.py`):

```
  game clock ──frame──frame──frame──frame──frame──frame──frame──frame──frame──▶  never waits
                │                               │                         │
  model         asked about frame 37 ─thinks──▶ answer applied at 85      asked about 85 ─thinks──▶ ...
                                                (keys change here)
  your tank     holds the keys it had ────────▶ new keys ───────────────▶ ...
```

1. The runner renders the newest state and asks the model in a background thread.
2. The game keeps running at its own pace. Your tank keeps its current keys:
   - `while_thinking = "hold"` (default): the last keys stay held until the next answer. Exactly
     like a human who keeps a key pressed while looking at the screen.
   - `while_thinking = "stop"`: the order runs for `decision_ticks` frames, then the tank lets go
     of all keys and stands still until the next answer.

   The rules state the chosen behaviour in capitals, for driving and firing alike ("WHILE YOU
   THINK, YOUR TANK KEEPS CARRYING OUT YOUR LAST ORDER..." or "...FOR ONLY 30 FRAMES (500 ms)...
   Then it stands still and holds its fire"), and every question repeats it for the current order
   ("up + fire (your order from turn 4; for 12 more frames, then it stands still and holds its
   fire)").
3. When the answer arrives, its keys take effect at that frame, and the model is immediately
   asked about the newest state. There is always exactly one question in flight.
4. An unusable reply changes nothing: the keys stay as they were, and the next prompt says so.

The model is told all of this. The rules say the game does not wait and give speeds per second
instead of per turn. Each turn's text starts with a line like this one:

```
REAL TIME: the game keeps running while you think. Your recent answers took about 0.8 s of real
time, so the game will be about 48 frames (0.8 s of game time) further on when your answer takes
effect. That is how long 'a turn' is below. Right now your tank is doing: up + fire (your order
from turn 9).
```

That estimate is the average of the last 3 answers, measured in game frames from "state captured"
to "answer applied"; 2 s is assumed before the first answer. "A turn" in the rest of the prompt
uses that estimate, so the model can judge what it can still react to. For example, with 48-frame
turns, DANGER says a bullet "hits you this turn, in 30 frames if you stay put": it will land
before the answer does, so only the keys already held can save the tank.

`speed` makes the game slower or faster than normal: `0.5` gives a slow model twice as much real
time per game second. It is part of the setting being measured, so compare models at the same
speed.

| File | Role |
| --- | --- |
| `python/battle_city_bench/llm/prompt.py` | The rules (system prompt), the per-turn text, the answer schema, and the model's short-term memory |
| `python/battle_city_bench/llm/claude.py` | Anthropic provider: one Messages API call per turn, plus validation of the reply |
| `python/battle_city_bench/llm/openai_compat.py` | OpenAI provider: one Chat Completions call per turn, to OpenAI or any compatible server |
| `python/battle_city_bench/llm/players.py` | Turns a configured provider and model into a player; the place to add providers |
| `python/battle_city_bench/llm/config.py` | Reads the TOML config file and applies command-line overrides |
| `python/battle_city_bench/llm/run.py` | The turn-mode loop, logging and the summary; the command-line entry point for both modes |
| `python/battle_city_bench/llm/realtime.py` | The real-time loop, and `replay_log()`, which replays a real-time log and checks it |
| `python/battle_city_bench/llm/seats.py` | Per-player bookkeeping shared by both loops: one "seat" per model-driven tank, including its estimated cost |
| `python/battle_city_bench/llm/pricing.py` | The launcher's model menu and the token prices behind cost estimates and `--max-cost` |
| `python/battle_city_bench/llm/setup_info.py` | What the launcher checks before a game: libraries, key names and sources (never values), models |
| `play`, `env/viewer/` | The launcher: `launcher.ts` (server side), `settings.ts` (settings, checks, TOML), `setup.ts` (the New game panel), `feed.ts` (the move log), `replay.ts` (the two replays), `main.ts` (the page) |
| `configs/` | Example configs: `claude.toml`, `claude-realtime.toml`, `claude-team.toml`, `openai.toml`, `local-openai-compatible.toml` |
| `env/src/perception.ts` | Facts the engine computes for the prompt: lines of fire, enemy aim, incoming bullets |

## Quick start

Requirements: Node 20.19+ (or 22.12+) and Python 3.10+.

**The launcher** (the easy way): `./play` at the repository root sets up whatever is missing
(`env/node_modules`, `env/dist`, and a `.venv` with the `llm` extra) and opens a page where you
pick the stage, the players and models, the mode and the limits, then press Play. It runs the same
runner as below (`python -m battle_city_bench.llm.run` with a generated config) and shows the game
and a live move log. See [The launcher](#the-launcher).

**The command line:**

```bash
cd env && npm install && npm run build && cd ..
pip install -e "python[llm]"            # the provider SDKs; the rest of the client needs nothing
cp .env.example .env                    # then put your key(s) in it: ANTHROPIC_API_KEY=..., OPENAI_API_KEY=...

cd python
python -m battle_city_bench.llm.run --print-prompt                 # see exactly what the model gets; no API call
python -m battle_city_bench.llm.run --dry-run --max-turns 50        # whole loop with a stand-in; no API call
python -m battle_city_bench.llm.run --config ../configs/claude.toml # play with the settings in a config file
python -m battle_city_bench.llm.run --config ../configs/claude-realtime.toml   # the same, in real time
python -m battle_city_bench.llm.run --mode realtime --dry-run --max-turns 20    # real time with a stand-in (1 s per answer)
```

**Where the key comes from.** The runner reads `.env` from the folder you run it in and from the
repository root. Variables already set in your shell win over the file. It prints only the names
it loaded, never the values, and git ignores `.env`. An exported key, or for Claude an
`ant auth login` profile, also works.

**A Claude key for all workspaces.** A Console API key that isn't bound to one workspace must
name the workspace on every request, or the API answers 400 "This API key is not scoped to a
workspace". Set `ANTHROPIC_WORKSPACE_ID=wrkspc_...` in `.env` (Console → Settings → Workspaces;
the Default workspace has an ID too), and `claude.py` sends it as the `anthropic-workspace-id`
header. The Python SDK doesn't read that variable by itself. A key created inside one workspace
needs nothing extra.

Each run writes `runs/<time>_<provider>-<model>_<mode>_stage<N>_seed<S>.jsonl` at the repository
root and prints a summary.

## Choosing the model

Settings come from a TOML file passed with `--config`, and from command-line flags. A flag
overrides the file, so one config can serve many runs (`--stage 3`, `--model ...`). With neither,
the default is Claude Opus 5.5 on stage 1.

```toml
[run]
mode = "turn"                 # or "realtime"
stage = "1"
max_turns = 50                # cost cap

[p1]                          # the LLM player
provider = "anthropic"        # or "openai"
model = "claude-opus-5-5"
effort = "medium"

[p2]                          # optional teammate: the game's built-in AI...
provider = "autopilot"        # ...or a second model, configured like [p1] (see Two models as teammates)
```

| Provider | Models | Key | Options in `[p1]` |
| --- | --- | --- | --- |
| `anthropic` | Claude models | `ANTHROPIC_API_KEY` | `effort`, `fallbacks`, `thinking_summary` |
| `openai` | OpenAI models, and any server with an OpenAI-compatible Chat Completions API: local runtimes such as Ollama, vLLM and LM Studio, or hosted routers | The variable named in `api_key_env` (default `OPENAI_API_KEY`); `api_key_env = ""` for a local server that needs no key | `base_url`, `api_key_env`, `json_mode`, and `[p1.params]` for extra request arguments such as `reasoning_effort` |

**`json_mode` for the `openai` provider:**
- `schema` (the default) makes the server enforce the answer format. OpenAI supports this.
- `object` asks only for some JSON object, for servers that can't enforce a schema.
- `none` relies on the prompt; the runner then picks the JSON out of the reply, even inside code
  fences or with chatter around it.

Every reply is validated the same way whatever the mode, and an unusable one counts as invalid.

**Unsupported settings fail before any API call,** with a message saying what's wrong: an unknown
provider, an option the provider doesn't take, or a missing model.

**Adding another provider** (for example Gemini through its own SDK):
1. Write a class with `provider` and `model` attributes and `decide(system, user) -> Decision`.
   `claude.py` and `openai_compat.py` are about 100 lines each.
2. Register it in `PROVIDERS`, `PROVIDER_OPTIONS` and `missing_key_message` in `players.py`.

The prompt, rules, schema, memory and logging are shared by all providers, so results stay
comparable.

## Two models as teammates

P2 can be a second model, configured exactly like P1 ([`configs/claude-team.toml`](../configs/claude-team.toml)):

```toml
[p1]
provider = "anthropic"
model = "claude-opus-5-5"

[p2]
provider = "anthropic"        # or "openai": the two can come from different providers
model = "claude-sonnet-5-5"
```

Or on the command line: `--p2-provider anthropic --p2-model claude-sonnet-5-5`.

**Like two people on one couch who don't talk.** Each model controls one tank and sees the whole
field, but it can't read its teammate's mind:

| Each model gets | Each model does not get |
| --- | --- |
| Rules written for its own tank: "you are P2", its start position, the team rules below | Its teammate's plans or reasoning |
| The whole field: enemies, bullets, power-ups, the eagle | Whether its teammate is a model or the built-in AI |
| Its teammate's tank as you would see it on screen: position, facing, whether it is driving or standing still, stars, shield, freeze, lives and score | Which keys its teammate is holding |
| Its own memory: its last 5 turns and the plan it wrote | |

"Driving or standing still" means the tank actually moved in the last frame (the observation's
`moving` field). A tank pushing against a wall shows as standing still, as it would on screen.

**Team rules in the prompt.** Each is pinned by an engine test in `env/test/env.test.ts`
("teammate fire: ..." and "a player out of lives ..."):
- A teammate's bullet doesn't destroy you. It freezes you for 1 s: you can't drive, but you can
  still turn and fire.
- A shield blocks a teammate's bullet too.
- Your bullets and your teammate's cancel each other when they meet, like any two bullets.
- Tanks block each other.
- Lives are each player's own. The team loses when the eagle falls, or when both players are out
  of lives. Until then, whoever is left plays on.
- A player with no lives left who answers `"fire": true` takes one of its teammate's spare lives
  and reappears.
- Power-ups belong to whoever drives onto them. Tank, star and helmet help only that player;
  grenade, timer and shovel help both.
- Up to 6 enemies are on the field at once, instead of 4.

The prompt also helps with teamwork in three places:
- LINES OF FIRE marks the teammate ("YOUR TEAMMATE (don't shoot: a hit freezes it for 1 s)").
- DANGER lists enemies facing the teammate.
- Memory says "FROZEN by your teammate's bullet" or "YOUR BULLET HIT YOUR TEAMMATE and froze it".

**How the two modes handle two models:**
- **Turn mode:** both models are asked about the same frozen state at the same time. The game
  runs the turn once both have answered, so a turn takes as long as the slower model.
- **Real time:** each model has its own background call and goes at its own pace. A slow model
  doesn't hold the fast one back. When both answers arrive in the same frame, both key changes
  take effect in that frame.

**Limits and logs:**
- `max_turns` caps each model's answers. The run ends when either model reaches it.
- Two models make up to twice the API calls.
- Turn records add `actions` (both tanks' keys) and `p2` (P2's decision, action and outcome).
  Real-time `turn` and `input` records carry `player` (0 = P1, 1 = P2).
- The summary keeps P1's numbers at the top level, puts P2's under `p2`, and adds `team_score`.
- The viewer shows both models: their keys, last answers, and both plans.

## The launcher

`./play` serves one page (`env/viewer/`, on Vite's dev server at http://localhost:5174) with two
screens:

- **New game:** four steps (map, players, time, limits), each with a plain explanation, and a Play
  button with a one-sentence summary of what will happen. Settings are remembered in the browser.
  - The map step shows all 35 stages as thumbnails (the game's own `renderStagePreview`), the
    enemy order and terrain, and the start of the chosen stage on the big screen.
  - Each model's card shows its price, and whether its key was found and where (`.env` or the
    terminal). It reports only the variable's name, never its value. Play stays disabled until
    every model has a key. A saved `ant auth login` profile is deliberately not enough, so it is
    always clear which account pays.
  - The cost estimate assumes about 1,500 new and 4,400 cached input tokens per answer, plus an
    output range by effort (medium: 50–600 tokens, thinking included; Haiku averaged about 470 in
    turn mode on 2026-11-01, Sonnet about 60). Measured on Haiku games
    (2026-10-31, medium effort): 1,170–1,430 new and 3,530–3,770 cached tokens with 8,800–9,600
    characters of rules; the rules are now 14,504 characters in turn mode and 15,804 in real time, so the cached number is
    scaled by length until real games remeasure it. The other efforts are guesses. It is an
    estimate; the spending cap is the guarantee.
  - **Games in a row** (1, 3 or 5; added 2026-11-01): a series. Game *n* uses variation seed +
    *n* − 1, so two series with the same map and variation face the same games and can be
    compared. The answer and time limits apply to each game; the spending cap covers the whole
    series (each game gets what is left, and no game starts with less than a cent left). The
    series stops early if a game is stopped, hits the cap, or ends with an error.
  - **Series results**, below the setup: one row per series (newest first) with the AI and its
    thinking effort, the time mode, the map and variations, games done, average kills (with the
    range), average lives lost, how the games ended, average game time, cost, and a button per
    game to watch it. Only games that ran to an end (won, base lost, out of lives, time up,
    answer limit) are averaged.
- **The game:** the replay viewer below, following the live log, plus a scoreboard, the current
  orders on the screen's caption, a **Stop game** button, a result banner at the end, and the move
  log: one card per answer with the move, plan, reasoning summary (when "Show its reasoning" is
  on: `thinking_summary`, same price), outcome, latency, estimated cost and the exact prompt.
  In a series the title says "Game 2 of 3", the button says **Stop series**, and the result box
  shows the series so far. A series started elsewhere (another tab, or a script posting to
  `/api/play`) opens by itself on a page that shows the setup screen. The page follows the series: after a game's replay has reached the
  end and its result has been on screen for 4 s, it opens the series' next game (in order).

How it works (`env/viewer/launcher.ts`, part of the dev server):

| Endpoint | What it does |
| --- | --- |
| `GET /api/setup?keys=...` | Runs `python -m battle_city_bench.llm.setup_info`: library versions, where each key would come from (names only), the model menu with prices (`pricing.py`) |
| `POST /api/play` | Checks the settings (`env/viewer/settings.ts`, shared with the page) and the keys, writes a TOML config to the system temp folder, creates the empty log in `runs/`, and starts `python -m battle_city_bench.llm.run --config ... --log-name ... --series ID:1:N`. It starts the series' next game 3 s after each one ends (next variation, the cap minus what was spent). One series at a time. Returns `{ name, series }`. |
| `POST /api/stop` | Sends the runner SIGINT: it stops between turns and writes its summary (result `stopped`), so the log still replays. Killed after 20 s if it hasn't exited. No further game of the series starts. |
| `GET /api/status` | Whether the game is running, its log name, exit code and the runner's last output lines (shown if it fails to start), and the series: its id, number of games, logs so far, estimated spend, whether more games may start, and why it ended (`done`, `stopped`, `cost_limit`, `failed`) |
| `GET /api/series` | Every series in `runs/`, newest first, read from the logs: the first line's `config` (with its `series` tag) and the last line's `summary` (`seriesReports` in `launcher.ts`) |

Python is `$BATTLE_CITY_PYTHON` (`./play` sets it to `.venv/bin/python`), else `.venv`, else
`python3`.

## Watching a game

```bash
cd env && npm run viewer        # then open http://localhost:5174 (or use ./play)
```

- **What it shows:** the game drawn with battle-city's own renderer, and a side panel with:
  - the model,
  - turn, game time, score, lives and enemies,
  - the action the model chose, how long it took to answer, and the plan it wrote,
  - what happened that turn,
  - the reasoning summary, when the run used `--thinking-summary`.
- **Picking a run:** it opens the newest run in `runs/`, and you can pick any other from the list.
  Speeds are 1×, 2×, 4× and 16×.
- **Live runs:** a run that's still going is followed as it's written.
  - Turn mode: the game waits while the model thinks, so live play moves in 0.2 s bursts.
  - Real time: the game plays smoothly, about 1.5 s behind the live game so it doesn't stutter
    between reads of the log. It opens at the speed the run used.
- **Real-time panel:** the keys the tank is holding right now, the latest answer, how long it took
  and how many frames the game ran meanwhile, and what the previous order did.
- **Two models:** the panel shows both, with each one's keys, last answer and plan.
- **How it works:** the viewer replays the run's logged actions through the same
  `BattleCityEnv`, one frame at a time, in the browser (`env/viewer/main.ts`). The engine is
  deterministic, so this reproduces the game exactly. Each turn's result (turn mode), or the
  state at each answer (real time), is checked against the tick, P1 position and score the run
  logged. "Replay matches the log" confirms you are watching
  the real game; on a mismatch the viewer stops and shows where.
- **What's left out:** sound, and the original game's HUD. The side panel replaces the HUD.

All command-line options (each overrides the same setting from `--config`):

| Option | Default | Meaning |
| --- | --- | --- |
| `--config` | none | TOML file with `[run]`, `[p1]` and optional `[p2]` (see [Choosing the model](#choosing-the-model)) |
| `--mode` | `turn` | `turn`: the game waits for each answer. `realtime`: it keeps running (see [Two modes](#two-modes)). |
| `--speed` | `1` | Real time: game speed. 1 = 60 frames per second of real time, 0.5 = half speed. |
| `--while-thinking` | `hold` | Real time: `hold` keeps the last keys until the next answer; `stop` lets go after `--decision-ticks` frames |
| `--provider`, `--model` | `anthropic`, `claude-opus-5-5` | Which provider and model play P1 |
| `--base-url`, `--json-mode` | none, `schema` | `openai` provider: server address and how strictly to ask for JSON |
| `--stage`, `--seed` | `1`, `0` | Which stage, and the seed for all game randomness |
| `--teammate autopilot` | off | Add the built-in AI as P2 |
| `--p2-provider`, `--p2-model` | none | A second model as P2 (`anthropic` or `openai`); its other options come from `[p2]` in `--config`. `--p2-provider autopilot` means the built-in AI. |
| `--decision-ticks` | `12` | Turn mode: frames per turn. 12 = 200 ms, so the tank drives about 1 cell per turn. Real time: how long an order lasts with `--while-thinking stop`; unused with `hold`. |
| `--max-seconds` | `180` | Game-time limit for the stage. Ending this way counts as a timeout. |
| `--max-turns` | none | Stop after this many model answers, as a cost cap |
| `--max-cost` | none | Stop once the estimated spend reaches this many US dollars (`max_cost_usd` in `[run]`). Only models with a price in `pricing.py` count; the run warns about the others. |
| `--log-name` | time, models, mode, stage | File name of the log in `--out` (letters, digits, `_ . -`, ending in `.jsonl`) |
| `--series ID:GAME:GAMES` | none | Tag the log's config record as game GAME of GAMES in series ID (`"series": {"id", "game", "games"}`); the launcher's games in a row. Informational: replay ignores it |
| `--effort` | `medium` | `anthropic`: `low` / `medium` / `high` / `xhigh` / `max`, or `default` to leave it unset |
| `--fallbacks` | `auto` | `anthropic`: server-side refusal fallbacks; see [API details](#api-details) |
| `--thinking-summary` | off | `anthropic`: log a readable summary of the model's reasoning each turn |
| `--no-assist` | off | Leave out the engine-computed LINES OF FIRE and DANGER sections |

## What the model sees

**The rules** (system prompt, the same on every turn, 14,504 characters in turn mode and
15,804 in real time at 30 frames an answer, read from cache after the first answer). Every number is
computed from the turn length, so the model plans in its own units, for example "you drive 1.1
cells per turn". They cover:
- the goal and how you lose (the eagle dies to any bullet, including yours),
- **how to play well:** the eagle comes first (enemies aimed at it or near it are the first
  target; watch its wall); hunt, don't wait (only all 20 kills win); attack from the side or
  from behind; when an enemy faces you with a clear shot, take the safest way DANGER gives (shooting
  first wins only when exactly lined up; v1.2, see below); keep the gun ready (don't waste the one
  bullet on far walls); don't throw lives away; take power-ups on the way. This follows how the
  game's own autopilot plays (it wins about a third of stages) and the
  enemies' real aiming rules. A first version (2026-10-31) said "don't stay in an enemy's line of
  fire"; Haiku then hid from enemies instead of shooting them, so it was replaced,
- the coordinate system (26×26 cells of 8 px; a tank covers 2×2 cells),
- terrain,
- the exact controls,
- the enemy table (speed and bullet speed in cells per turn, hp, points),
- power-ups,
- the answer format.

Run `--print-prompt` to read it in full.

**Each turn** (about 2,300–3,200 characters), most decision-relevant first. Positions are in
cells to one decimal, because the bullet lanes that decide hits are narrower than a cell. Times up
to one turn are in frames, and longer times in turns.

0. **RIGHT NOW** (with engine hints on; 2026-11-01): the few most urgent facts, at the very
   top, most urgent first, each with what to do: a bullet whose path to the eagle is clear
   ("A BULLET WILL HIT THE EAGLE"); an enemy facing the eagle with nothing in between ("THE
   EAGLE IS EXPOSED", read off the engine's aim: its distance reaches the eagle itself, not a
   wall brick in front of it); an enemy bullet that hits you within the turn (not when shielded
   or about to be cancelled); an OPEN side of the eagle's wall with the nearest enemy beyond each
   open side; an enemy shooting at the eagle's wall; an enemy within 12 cells facing you with a
   clear shot; then the gun's state. "To stop it" comes from LINES OF FIRE (the way you face
   first) or WHERE TO SHOOT FROM. Frozen enemies aren't listed as shooters. Otherwise one line:
   "RIGHT NOW: nothing urgent...". Facts about now only, so it doesn't break the rule that
   look-ahead is for real time. Added after the medium series lost its base: both side walls had
   been open for many turns, and DANGER said only one turn before the loss that an enemy was
   aimed at the eagle. Replaying that game, the open-wall line appears from 50 s on and tracks the
   enemy coming down the left side. In tonight's six games the block had something on 5–23% of
   turns (66% in the game with the open walls). A test checks the "nothing in between" reading
   against the terrain over 12 seeds of play.

   **Version 1.1 (2026-11-01, Phase 1 of the prompt sprint):** an eagle look-ahead in both modes (user
   decision): "THE EAGLE COULD BE SHOT BEFORE YOUR NEXT ANSWER: enemy Q (level with the eagle, 4.4 cols to
   the left of the eagle, facing left) only has to turn right to have a clear shot at it; its bullet would
   take 10 frames to arrive", from `could_shoot` on the eagle's box within one turn (two in real time),
   leaving out enemies already listed as EXPOSED and shots a player tank would take. The open-wall line
   now says "any enemy that lines up with the eagle from that side has a clear shot, and one bullet ends
   the stage". The line-up check behind it (`_line_up`, also used by the real-time look-ahead for your
   own tank) now tries every px within the enemy's aim offset, nearest first, not only the nearest:
   in the morning's lost game the nearest spot was behind a brick and the enemy fired from one step
   further. Replaying all of the day's games, the look-ahead warns 2-3 turns before each of the three
   base losses and speaks on 0.5% of turns. DRIVING marks entries with "DANGER after 1.2 cells: ...; stop
   at 1.2 cells or less to stay out" and says that a drive ending inside a line leaves you there until
   your next answer; shooting spots say "DANGER: on the way there you cross the line of fire of enemy K".
1. **Status:**
   - Time.
   - **The stage so far:** enemies destroyed of 20 (by you, by your teammate), on the field,
     appearing, and still to come with their types in entry order ("4 power, 2 armor, 8 basic,
     5 fast"); which of the coming enemies carry power-ups; how many times you have been
     destroyed.
   - Your tank: position, facing, stars (upgrades), gun state ("reloading, ready in 8 frames" or
     "can't fire until your bullet in flight is gone"), bullets in flight, shield, spare lives and
     score.
   - The eagle and its wall, side by side: "intact (brick)", "damaged (5 of 8 pieces left, still
     closed)", or "OPEN - a bullet from above can reach the eagle". A side is open when a straight
     4-px line through the wall has no brick or steel left (`eagle_wall()` in `prompt.py`; a test
     shoots the wall down in the engine and checks intact → damaged → open → the next shot hits
     the eagle). A side on the map edge is left out.
   - While you are destroyed: when you reappear, that it will use up a spare life, and how many
     lives will be left.
2. **LINES OF FIRE:** for each of the four directions, what your bullet would hit first, at the
   exact distance. For example: "enemy B (basic, 1 hp) at 5.0 cells, clear shot", "brick at 0.5
   cells; behind it enemy D at 18.8 cells (about 17 shots to break through)", or "YOUR EAGLE or
   its wall - never fire this way". Directions that need a 90° turn are measured from where the
   turn's grid snap puts you. While you are destroyed, the same is given from your start
   position.
3. **DANGER:**
   - Each enemy bullet that will hit you if you stay put, with the time to impact. If your own
     bullet is about to cancel it, it says so. Then the exact ways out, for example: "Ways out:
     shoot it down (face up and fire); move left (clear of its line after 0.2 cells, 3 frames);
     move right (clear of its line after 2.2 cells, 2.0 turns) - but that puts you in enemy E's
     line of fire. Not possible: ..."
   - Enemies facing you (at most 2 brick layers in between). For a clear shot (v1.2, 2026-11-01):
     whether you are exactly lined up (your bullets meet) or not (they pass each other), then the
     ways to deal with it, safest first: shoot it, or each clear sideways move out of its line,
     each with how long a shot it fires would still hit you ("Safest: move left 0.4 cells (out of
     its line in 4 frames): none of its shots can hit you. Or: shoot it (face up and fire): a shot
     it fires in the next 9 frames still hits you, even after yours destroys it."). The numbers
     are the engine's `shootWindow` and dodge `window` (agent-interface.md). RIGHT NOW names the
     safest way. Before v1.2 it always said "Shoot it first". Of the 31 lives lost while turning in
     place to shoot in the round-1 and Sonnet batches (maps 1-4, variations 3-5), 17 had an enemy
     facing the tank but not exactly lined up: the enemy's bullet, fired before ours landed, flew
     on and hit. For 14 of those the new advice puts stepping out first. 2 were exactly lined up,
     1 had a bullet already on the way, and in 11 no enemy faced the tank when the turn began.
   - Enemies aimed at the eagle's wall (at most 4 other brick layers in between).
   - While you are destroyed, enemies aimed at your start position.
   - **Real time only: COULD LINE UP WITH YOU SOON.** The model's answer lands about one answer time
     after it is asked, and stays in force for about one more. So this lists where the tank will
     be when the answer lands if it keeps its current order (driving stops at walls, water, the
     edge and the eagle), and every enemy that could line up a clear shot at the tank, now or
     there, within two answer times: either already lined up (it only has to turn) or after one
     straight sideways drive. For each: how long it needs, how long its bullet then takes, and
     whether it would be within the 12-cell range where enemies fire about half the time, and
     which way to face to shoot it first. An enemy already in line but facing away is listed as
     a target, not a threat (enemies seldom turn to shoot). It leaves out frozen enemies and ones
     already listed above, and lists at most 4. The
     clear-shot check is tested against the engine's own line-of-fire scan. In turn mode the
     block appears only with prompt v1.3a or v1.3 (the `[run]` setting `turn_lookahead`, or
     `prompt_version = "1.3"`; off by default, which is prompt v1.2): for the frames the answer
     plays, if the tank stays where it is, and only shots that would land before the next answer.
     Its advice there follows the duel rule (shooting first wins only when exactly lined up).
     On 24 paired Haiku games v1.3a won 11 against v1.2's 9, with fewer lives lost and no sign
     of timid play (2026-11-02); too few games to call it better.
   - **Prompt v1.3 (on trial, `prompt_version = "1.3"`, turn mode)** adds, on top of v1.3a, four
     hints, each an engine fact pinned by a test (env.test.ts "v1.3 facts"):
     - **TOO CLOSE** (RIGHT NOW): an enemy whose tank is within 2 cells of yours (box to box,
       `CLOSE_GAP`), unless it is already listed as facing you. DRIVING says where a drive would
       come that close (`drives[d].near`), WHERE TO SHOOT FROM says when a spot is that close, and
       rule 6 says not to end a drive there unless lined up and ready to fire.
     - **Ice:** the rules state the measured slide (`ICE`: a drive on ice goes about 1 cell
       further than asked and at least 2 cells; a then_face turn happens only after more than 1
       cell, and the slide then carries on the new way). DRIVING says when the tank is on ice
       (`drives[d].ice`) and gives stop distances with the slide counted, or says it can't stop
       short; WHERE TO SHOOT FROM says what ice does to the drive.
     - **Guard post** (RIGHT NOW, with an OPEN side of the eagle's wall): the spot right outside the
       eagle on that side, facing out, with the drives there (observation `guards`, computed once
       the wall has a gap; routes over 4 turns are given as a distance only). A player tank there
       takes every bullet fired at the eagle from that side; rule 1 says so.
     - **DON'T FIRE** (RIGHT NOW): each direction whose line of fire hits your own eagle (ends
       the stage), and the way you face if it hits the eagle's wall (breaks it open); told apart
       by the distance to the eagle. For the wall in every direction it showed on 28-43% of turns
       of the v1.2 games, since the tank starts beside the base; LINES OF FIRE covers those.
     Off (the default) renders exactly v1.2: checked against every logged v1.2 prompt.
     On 24 paired Haiku games v1.3 won 4 against v1.2's 9 and lost the base 9 times against 1: the AI
     drove to the guard post instead of shooting the attacker (results/2026-11-02). **Prompt v1.3b**
     (`prompt_version = "1.3b"`) is v1.3 without the guard post and DON'T FIRE: v1.3a plus TOO CLOSE
     and the ice slide.
   **WHERE TO SHOOT FROM** (right after LINES OF FIRE): for each enemy, the quickest spot one
   straight drive away from which, after a 90° turn, the first hit is that enemy (where the
   enemies are now), for example "Enemy B (basic, 11.0 rows above you, 6.4 cols to the right of
   you): drive right 7.0 cells to col 8.0, then face up: clear shot at 9.0 cells; about 77 frames
   to get there. It faces right, not that spot." It also says when other enemies' lines of fire
   cover the spot. The engine computes it (`shotSpots` in `env/src/perception.ts`, observation
   field `shots`) with the same lane scan as LINES OF FIRE, trying only 8-px grid spots because
   the turn snaps the tank onto the grid. An engine test drives to each spot as told, turns, and
   checks the engine's own line of fire hits that enemy. At most 4 are listed. Since 2026-11-01 a
   spot whose drive enters no other enemy's close line of fire (see DRIVING) beats a quicker one
   whose drive does, and a line says "On the way there you would enter the line of fire of enemy
   K" when the drive crosses one (observation field `crosses`); an engine test sets up the case on
   a cleared map.

   **DRIVING** (right before WHERE TO SHOOT FROM; 2026-11-01): for each direction, how far the
   tank can drive before brick, steel, water, the eagle or the map edge stops it (other tanks not
   counted), and the close enemy lines of fire it would enter on the way: "up -> 3.0 cells free;
   enemy A's line after 1.2 cells (A faces left)". A close line is an enemy's bullet lane up to
   the first wall and at most 12 cells (the engine's own range for firing often at a player,
   probed by `facts.ts`), cut at the eagle; frozen enemies have none (v1.2: also while a timer
   freezes them all, which the engine keeps as one scene-wide count, not per tank; before, DRIVING
   still listed their lines then, though they can't fire). Distances are rounded down,
   so stopping there stays out. Engine: `driveViews` in `env/src/perception.ts`, observation field
   `drives`. Engine test: over 8 games of play, at every listed entry point the enemy's own aim
   scan reports the tank, and (crossing from the side) not 3 px before; every free distance is
   where terrain, the eagle or the edge stops the tank. Why: replaying the 34 lives lost in 18
   Haiku games frame by frame, most were lost while driving 1-3 cells to line up a shot, into the
   line of an enemy already facing that way; DANGER and RIGHT NOW only check where the tank is.
   Replaying all 18 games with DRIVING: 24 of the 33 fatal drives entered a close line (it would
   have warned, usually naming the enemy that fired), against 11% of all 1,329 drives.
4. **Lists:** enemies (letter, type, hp, position, facing, position relative to you), bullets
   ("none" when there are none), power-ups, and tanks that are appearing.
   **Power-ups** (2026-11-01): each line gives the power-up's middle, where it is taken (its
   centred 1×1 cell, `PowerUp.rect()`; touching counts), what lies under that middle ("with brick
   under its left half"; the engine places power-ups only where 1–3 of the middle's 4 quarters are
   over brick, steel, water or the eagle), and, with engine hints on, the quickest route that takes
   it, computed by the engine (`pickupRoutes` in `env/src/perception.ts`, observation field
   `pickups`): "To take it: drive right 1.0 cells, then up 0.7 cells". The last drive is rounded up
   with a pixel to spare. Routes have any number of drives (up to 4 are shown, then "N more
   drives"; the route is worked out again every turn). They run on the grid the game's own AI
   plans on (`ai/spots.ts` `buildSpots`: tank positions 8 px apart where a tank fits), with the
   eagle added as an obstacle; the search is our own, shortest first with each extra drive
   counted as 2 cells, because the game's breadth-first search returns zigzags. Other tanks
   (they move) and ice slides are not counted, and the rules say so. When no route exists the
   line says brick, steel or water walls it off. Engine test: the situation that prompted it, and
   70 random cases over all 35 maps (random tank spot, facing and off-grid offset; random
   engine-valid power-up spot; no enemies, no ice): a route is given exactly when a flood fill
   says the power-up can be reached, and following it as the prompt words it takes the power-up.
   History: added after Haiku spent 36 answers failing to reach a star half over a brick wall (the
   map's `??` had hidden the brick); the first version allowed only one or two straight drives, so
   in the thinking test only 52 of 312 power-up turns had a route. Replaying those games with the
   full search gives all 312 a route (1–7 drives).
5. **The map:** 26×26 with row and column numbers. A power-up is drawn `?` only on cells with
   nothing solid under it, so the brick it lies on stays visible. Positions are rounded to whole cells, as the
   game's own text view does. Tanks are drawn as label + facing arrow (`B<` over `BB`). Enemies
   get letters A, B, C... in order of appearance, and a letter never changes meaning during a
   stage.
6. **Memory:** the last 5 turns with what actually happened, plus the plan the model wrote last
   turn. For example: "moved 1.1 cells left", "blocked, did not move left", "fired", "did not
   fire (your gun was reloading)", "destroyed 1 enemy (+100 points)". Shots are counted by the
   engine, so a shot that hit a brick within the same turn still shows as fired.

**Why sections 2 and 3 exist.** Language models are unreliable at counting characters in a grid,
and whether a shot hits depends on a lane only 3 px wide. Without these facts the benchmark would
mostly measure grid-reading. The facts come from the engine's own line-of-fire scan and the
autopilot's shoot-down check. This doesn't make the model and the built-in AI equal: the model also
gets engine-fitted duel windows, multi-leg routes and shot timings that the built-in AI never computes,
and the built-in AI reads enemy reload timers the model never sees.
`--no-assist` removes them, for measuring raw spatial reasoning.

## What the model answers

Structured outputs force the reply to match this schema, so it always parses:

```json
{"plan": "Drive under B, then face up and shoot it.", "move": "right", "fire": false, "cells": 2.5}
```

- **`move`** is one of `up` / `down` / `left` / `right` (drive for the whole turn, turning first
  if needed), `face_up` / `face_down` / `face_left` / `face_right` (turn in place), or `stop`.
- **`cells`** (a number or null; added 2026-11-01): with a drive, stop after that many cells,
  within 0.05 cells. It is measured from where the tank is when the answer takes effect, and a
  turn first doesn't count. Null drives the whole order. One turn still holds at most one turn of
  driving (2.8 cells at 0.5 s turns); in real time with held keys the tank stops there and waits.
  It was added because models overshot shooting spots with whole-turn drives and swung back and
  forth. It becomes `distance` (px) in the logged action (`agent-interface.md`), and the decision
  record keeps `cells`. Outcomes say "moved 2.0 cells left and stopped there, as you asked" or
  "moved 2.8 of the 5 cells up you asked for".
- **`then_face`** (one of the four directions, or null; added 2026-11-01, v1.2): with a drive of a
  set `cells`, turn to face that way the moment the drive ends (reached or blocked), and fire only
  after the turn. One answer can now step into a line and shoot, where before it took two answers
  and left the tank in the enemy's line facing the wrong way for a whole turn. It becomes `face`
  in the logged action; outcomes add ", then turned up".
- **`fire`** shoots straight ahead, in the direction faced after the move.
- **`plan`** is shown back next turn as the model's only memory. Each call is stateless (rules +
  this turn), which keeps the cost per turn flat over a long stage.

**Unusable replies.** A refusal, a cut-off answer, or a value outside the schema makes the tank
stand still for that turn. The model is told about it next turn, and the reply is counted in
`invalid_replies`. Five in a row end the episode as `invalid`.

## Checking the facts against the engine

The game is deterministic, so each claim was tested by replaying games up to the moment the
prompt made it, then trying what the prompt says. This was done over 24 games on stages 1–5,
with a stand-in player.

| Claim in the prompt | Result |
| --- | --- |
| "...hits you before your next turn" → standing still gets you destroyed | 45 / 49 (92%) |
| "...shoot it down (face X and fire this turn)" → doing that survives | 9 / 9 (100%); standing still survives 1 / 9 |
| "enemy N ... clear shot" in the facing direction, within 6 cells → firing hits N within 2 turns | 24 / 33 (73%) |
| A sideways move listed under "Ways out" → doing it survives the bullet | 72 / 72 (100%); of the 18 moves marked "blocked", none actually got clear |
| "shoot it down (... your gun reloads in N frames, before it hits)" → facing it and holding fire survives | 5 / 5 (100%); standing still survives 0 / 5 |
| "Your bullet ... should meet it first, cancelling both" → standing still survives | 11 / 11 (100%); without such a bullet, standing still survives 0 / 170 |

Later runs used 60 games. In those runs "shoot it down now" scored 13 / 15 when the tank was
followed one turn past the impact. Both deaths came from a second bullet 14–18 frames later: the
first bullet had been destroyed both times.

- **The clear-shot misses are game dynamics, not wrong facts.** All 9 were examined:
  - 6 were head-on duels in which the enemy's bullet cancelled ours,
  - 1 enemy drove out of the lane,
  - 1 was a chase, with the enemy moving away at half the bullet's speed,
  - 1 enemy turned at the map edge.
- **An earlier version was caught this way.** It advised shooting bullets down using a simpler
  check, which only worked 57% of the time: it ignored the reload, and the grid snap that shifts
  the gun on a 90° turn. The harness now uses the engine's own check.
- **These run as tests.** `python/tests/test_llm.py` (`FactsTest`) keeps the shoot-down and dodge
  checks as regression tests.

**Reading tests with a fresh model.** A separate model that had never seen the design played
sample turns and listed everything confusing. Its first review found these problems, all now fixed:
- **Positions were rounded to whole cells.** A bullet that clipped the tank by 1.5 px looked like
  a miss, so positions are now given to one decimal.
- **"Get out of its line" didn't say which way.** It now lists the exact moves, and whether each is
  clear and fast enough.
- **"Could not fire" was logged for shots that hit something within the turn.**
- **Lives seemed not to drop after a death.**
- **Respawn turns had no danger information.**
- **Mixed time units:** ms, frames and turns.
- **Player levels shared names with enemy types:** they are now "stars".

A second fresh review of the revised prompt found more, also fixed:
- **A shot-count bug.** The engine's reload timer can dip below zero and snap back to 0. That was
  counted as a shot, so the log said "fired" while the only allowed bullet was still in flight.
- **Distances up to half a cell short.** The engine's line-of-fire scan steps 4 px at a time and
  reports where the step holding the obstacle starts. Distances to steel, brick and the eagle's
  wall are now measured to the obstacle's actual edge, and a test checks this across many game
  states.
- **Missed own-bullet cancellations.** An incoming bullet that the player's own bullet was about
  to cancel was reported as an unavoidable hit.
- **Incomplete reason for "can't shoot it down".** It now says whether the bullet isn't in your
  gun's path, or your gun can't fire in time. It also says when the gun will reload before impact.
- **Unsafe escape routes.** An escape route could lead into another enemy's line of fire; that's
  now flagged.
- **Missing respawn details.** There was no countdown and no lines of fire from the start
  position.
- **Bullets drawn inconsistently** with their listed positions, sometimes covering a tank's
  facing arrow.
- **Unstated rules:** what happens at the time limit, and that a shielded tank still stops
  bullets.
- **Duplicated ways out** for the same enemy.
- **Noisy "behind the bricks: map edge" entries.**

## API details

**`anthropic` provider:**

| | |
| --- | --- |
| SDK | Official `anthropic` Python SDK (2.3+), `max_retries=5`, `timeout=120` s per request (the SDK's default is 10 minutes, and a connection broken by the laptop sleeping hung a game for an hour; the slowest of 2,679 Haiku answers took 40 s) |
| Answer format | `output_config.format` with a JSON schema. Forced tool use isn't available on Claude Opus 5.5, so the schema replaces a tool call. |
| Thinking / effort | Claude Opus 5.5 always thinks adaptively; depth is set by `output_config.effort`, sent explicitly as `medium` (the model's own default). `--thinking-summary` adds `thinking: {type: "adaptive", display: "summarized"}`, which costs the same and only makes the reasoning visible in logs. |
| Prompt caching | The rules are a `cache_control` block shared by every turn. Check `cache_read_input_tokens` in the log: it should be non-zero from turn 2 on. |
| Refusal fallbacks | For `claude-opus-5-5`, `claude-opus-5`, `claude-sonnet-5-5` and `claude-fable-5-1`, requests carry `fallbacks: "default"` (beta `server-side-fallback-2026-07-01`). If the model declines a turn, the API re-runs it on Anthropic's recommended fallback model instead of returning a refusal. |
| `max_tokens` | 16,000. Thinking counts toward it, and the JSON answer itself is tiny. |
| Errors | The SDK retries rate limits and server errors. Anything still failing ends the episode with `result: "error"` and the message in `api_error`, rather than letting the tank idle. |

**A note on fallbacks for benchmarking.** A turn that falls back was played by a different model.
Such turns are counted in `fallback_turns` in the summary, and each logged turn records which
model served it. For pure single-model results, use `--fallbacks off`. Refusals in a tank game
should be rare either way.

**`openai` provider:**

| | |
| --- | --- |
| SDK | Official `openai` Python SDK, `client.chat.completions.create`, `max_retries=5`, `timeout=120` s per request, pointed at `base_url` when one is set |
| Answer format | `response_format` with a strict JSON schema in `json_mode = "schema"`; `json_object` or nothing in the looser modes |
| Prompt caching | Automatic on OpenAI for long repeated prefixes, so the rules come first. Cached input is logged as `cache_read_input_tokens`. |
| Extra arguments | Anything under `[p1.params]` is passed to the request as-is (for example `reasoning_effort`, or `max_completion_tokens` for a token cap) |
| Reasoning in logs | If a compatible server returns `reasoning_content` with the answer, it is logged as the turn's reasoning |

## Logs and summary

Each run's `.jsonl` file contains:
1. a `config` record that includes the mode and the full system prompt,
2. one `turn` record per model call: the prompt, the reply, the parsed action, token usage,
   latency, the served model and fallback flag, the reward, and what happened,
3. a final `summary` record (below).

Real-time logs differ in what lets them be replayed:
- `input` records: every key change, with the frame it took effect and its source (`model`, or
  `release` when a `stop` order runs out). Replaying these at those frames reproduces the run.
- `turn` records also carry `asked_tick` (the frame the model was asked about), `tick` (the frame
  the answer arrived and took effect), `at` (the state at that frame, which replays check), and
  `outcome_of_previous_order` instead of `outcome`.
- `clock` records every 30 frames, so a viewer knows how far a live game has run.
- The summary adds `end_tick`, `mean_latency_s`, `speed` and `while_thinking`.

`verify_log(path)` in `replay.py` replays a log of either mode and returns any mismatches; an
empty list means the replay reproduced the run exactly. From the command line:
`python -m battle_city_bench.llm.replay ../runs/<name>.jsonl`. The tests run it on every
real-time run they make, and on one stored log of each past log format
(`python/tests/fixtures/logs/`), so old logs keep verifying.

Summary fields:

| Field | Meaning |
| --- | --- |
| `result` / `won` | `won`, `eagle`, `dead`, `timeout`, `turn_limit`, `cost_limit`, `stopped` (Ctrl+C or Stop), `invalid` or `error` |
| `cost_usd`, `total_cost_usd` | Estimated dollars for this model and for all models, from the token counts and `pricing.py`; `null` when a model's price is unknown. Each answer's own estimate is in its turn record (`cost_usd`). |
| `score`, `kills` | The game score, and kills by enemy type |
| `deaths` | Times P1 was destroyed |
| `game_seconds`, `turns` | Game time played and model answers received |
| `invalid_replies`, `refusals`, `fallback_turns` | Answer-quality counters |
| `tokens` | Input, output, cache-read and cache-write totals |
| `wall_seconds` | Real time for the episode |

## Cost and time

A stage lasts at least about a minute of game time. At the default 200 ms per turn that's 300+
model calls per stage, each sending the cached rules plus about 2,500 characters of turn text and
generating a short answer after thinking. The game waits for the model, so slow answers cost time
but not points.

Before benchmarking many stages, run one stage and read the real token counts from the summary.
Two levers cut the number of calls: a longer `--decision-ticks` (24 = 0.4 s per turn) and
`--max-turns`.

In real time the number of calls follows from the model's speed instead: a stage that lasts
2 minutes at 3 s per answer is about 40 calls. A real-time run takes about as long as its game
time divided by `speed`.

## Baseline and protocol

- **Baseline.** The built-in autopilot clears 32% of stages solo through this same interface
  (35 stages × seeds 1–3; `python/examples/autopilot_baseline.py`).
- **Suggested protocol.** Run each model on a fixed set of stages and seeds, then compare the
  win rate, how it lost (eagle vs. dead), score, and invalid replies.

## Limits

- **At most two players:** the game has two tank slots, P1 and P2.
- **No talking between teammates:** by design. Each model sees its teammate's tank, not its
  plans.
- **Text only:** the model gets no screenshots.
- **Speed is scored only in real time:** turn mode pauses for each answer, so it measures
  decisions, not reaction time.
- **DANGER's bullet warnings assume you stand still:** they say when a bullet hits you "if you
  stay put". In real time, COULD LINE UP WITH YOU SOON adds where held keys take the tank, and which
  enemies could line up a shot by one straight move. It can't foresee longer enemy routes:
  enemies choose where to go partly at random. On the first 5 real-time games the author ran, it would
  have flagged the killer, before the shot, for 3 of 15 deaths (the old DANGER: 1); most killers
  drove for several seconds, with turns, before firing.
- **Real-time runs can't be repeated exactly:** model latency varies, so the same settings give a
  different game each time. Each run is still exactly replayable from its log. Compare models
  over several seeds.
