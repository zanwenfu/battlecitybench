# BattleCityBench

Code for the paper **"BattleCityBench: What Multi-Agent Scores Measure in a Tank Game, and How Many Games They
Need"** (Zanwen Fu; WMAC 2027 workshop at AAAI-27). LLM agents play Battle City, a 1985 Nintendo console game,
through text: alone, in teams of two (with or without a message channel between teammates), and one against another.
Every game replays exactly from its log.

- **Paper:** ARXIV_URL
- **Game logs** (38,101 games, CC BY 4.0): https://huggingface.co/datasets/zanwenfu/battlecitybench
- **Website** (watch saved games in the browser): SITE_URL

## What is in this repository

| Folder | What it is |
| --- | --- |
| `battle-city/` | The game: an open-source re-implementation of Battle City (MIT), unmodified |
| `play` | The one command: sets up what is missing and opens the launcher |
| `env/` | The headless, deterministic environment (TypeScript), the launcher and the replay viewer (`env/viewer/`) |
| `python/` | The Python client and the LLM harness: prompts, model providers, runs, sweeps, replay checks; tests |
| `configs/` | Example run settings: which provider and model play, the map, limits |
| `results/<date>-<study>/` | One folder per study, most with a README: analysis tools, outputs and job scripts. The game logs themselves are in the dataset |
| `research_notes/`, `results/*/plan*.md` | The analysis plans |
| `PLAN_TIMES.md`, `PLANS_AS_FIRST_COMMITTED/` | When each plan was first committed, with hashes, and the first text of plans that were edited later |
| `paper/wmac*/tools/` | The builders of the paper's figures and appendix texts |
| `site/` | An earlier static site; the public website is built from `env/viewer/` |
| `docs/` | How the code, the built-in AI and the agent interface work |

## Rebuild the paper's results

The game logs are in a separate dataset with the same folder layout, so downloading it into this folder puts every
archive where the tools expect it:

```bash
pip install -U huggingface_hub
hf download zanwenfu/battlecitybench --repo-type dataset --include "results/*" --local-dir .
```

Then, from this folder:

| What | Command |
| --- | --- |
| Figures 1 to 4 | `python3 -I paper/wmac_final/tools/make_fig1.py` (and `make_fig_formats.py`, `make_fig_effects.py`, `make_fig_h2h.py`) |
| Solo table (Table 1 of `results/paper/tables.md`) | `.venv/bin/python results/paper/make_tables.py` (the `.venv` that `./play` makes; reads every log: slow) |
| One-on-one tables | `python3 results/paper/make_versus_tables.py` (reads every log: slow) |
| Teams, talk and claims tables | typed from the outputs of the study folders; each study's README names its tools and outputs |
| Replay any game and check it against its log | `cd python && python -m battle_city_bench.llm.replay PATH/TO/GAME.jsonl` |

Notes in `results/` and `research_notes/` sometimes refer to the author's private working notes (`docs/paper_plan.md`,
`paper/draft.md`, `docs/results_catalog.md`, `docs/handoff.md`); these are not part of the release.

Many games were played on a compute cluster. Job scripts and some tools write its folders as `${BCB_WORK}` (the
project's folder there) or `${BCB_SCRATCH}`; set these, or edit the path, to run them elsewhere.

## Watch an AI play, on your laptop: one command

You need git, [Node.js](https://nodejs.org) 20.19+ (or 22.12+), Python 3.10+ and an API key for the
model you want to use: Anthropic, OpenAI, or none for a local OpenAI-compatible server.

```bash
git clone https://github.com/zanwenfu/battlecitybench.git
cd battlecitybench
cp .env.example .env      # then edit .env: ANTHROPIC_API_KEY=... (git ignores this file)
./play                    # opens the launcher in your browser; Ctrl+C in this terminal quits
```

The first `./play` sets everything up (the game environment and a Python environment in `.venv`,
about a minute); later ones start in seconds. In the launcher:

1. **Pick a map:** any of the 35 stages, shown as thumbnails, with its enemy list.
2. **Who plays:** Player 1 is an AI model (Claude Haiku 5.5, the cheapest, is the default). Player 2
   is no one, the game's built-in AI, or a second model. Each model has its thinking effort, a
   "show its reasoning" switch, and a line saying whether its key was found.
3. **How time works:** turn-based (the game waits for each answer) or real time (it doesn't).
4. **Limits:** how many answers, a spending cap in dollars (estimated from token prices), and a
   game-time limit. The cost estimate updates as you change things.

Press **Play** and the AI drives its tank. Next to the game, the **move log** shows every answer:
the move it chose, the plan it wrote, a summary of its reasoning, what happened, how long it took
and what it cost; "What it saw" shows the exact text sent to the model. **Stop game** ends it
cleanly (the log stays complete). Past games replay from the list at the top, at up to 16× speed.

`./play --no-open` does the same without opening a browser tab. **Advanced → Free practice** runs
the whole thing with a stand-in that stands still: no key, no cost.

## The command line (for scripts and benchmarks)

The launcher runs the same Python runner you can call directly:

```bash
source .venv/bin/activate              # created by ./play, or: python3 -m venv .venv && pip install -e "python[llm]"
cd env && npm run viewer               # terminal 1: the same page, at http://localhost:5174
cd python && python -m battle_city_bench.llm.run --config ../configs/claude.toml   # terminal 2
```

The model is not hard-coded. Pick it in a config file or override it on the command line:

| To use | Run |
| --- | --- |
| Claude | `--config ../configs/claude.toml` (edit `model` in it, or add `--model claude-sonnet-5-5`) |
| An OpenAI model | `--config ../configs/openai.toml --model YOUR-MODEL-ID` |
| A local or hosted OpenAI-compatible server | `--config ../configs/local-openai-compatible.toml` (set `base_url` and `model`) |

Any setting in the file can be overridden with a flag, e.g. `--stage 3 --seed 7`. See
[docs/llm-harness.md](docs/llm-harness.md#choosing-the-model).

**Two modes.** By default the game pauses while the model thinks (turn mode). In real-time mode it
never pauses: enemies and bullets keep moving, and a slow answer arrives into a game that has
moved on.

| Mode | Run | While the model thinks |
| --- | --- | --- |
| Turn (default) | `--config ../configs/claude.toml` | The game is frozen. Measures decisions only. |
| Real time | `--config ../configs/claude-realtime.toml`, or add `--mode realtime` to any run | The game runs on at normal speed; the tank keeps its last keys (or stands still with `--while-thinking stop`). `--speed 0.5` halves the game speed. |

See [Two modes](docs/llm-harness.md#two-modes) for exactly how real time works and what the model
is told.

**Two models as a team.** P2 can be a second model (`--config ../configs/claude-team.toml`, or
`--p2-provider anthropic --p2-model claude-sonnet-5-5`). Each controls one tank and sees its
teammate's tank, but not its plans, like two players on one couch who don't talk. This works in
both modes. P2 can also be the game's built-in AI (`--teammate autopilot`). See
[Two models as teammates](docs/llm-harness.md#two-models-as-teammates).

- **Live view.** The viewer shows the game as Claude plays, with the game's own graphics, plus
  the model's plan for each turn and what happened.
- **Turn mode looks stop-and-go.** The game pauses while the model thinks, so the tank moves for
  0.2 s, waits for the next answer, then moves again. Real-time runs play smoothly.
- **Replays.** Finished runs replay smoothly; pick any run from the list and use 2×, 4× or 16×.
- **Accuracy.** The viewer replays the logged moves through the same engine and checks each turn
  against the log. "Replay matches the log" means you are seeing exactly the game Claude played.

To check everything works before spending API credits, use
`python -m battle_city_bench.llm.run --dry-run --max-turns 50` (add `--mode realtime` to try real
time). It uses a stand-in that never moves, and it still shows up in the viewer.

**Cost controls on the command line:** `--max-turns N` stops after N answers per model, and
`--max-cost 0.50` stops once the estimated spend reaches $0.50 (Claude models; prices are in
`python/battle_city_bench/llm/pricing.py`). Ctrl+C stops a game cleanly, between turns.

## Quick start (no LLM)

Requirements: Node 20.19+ (or 22.12+) and Python 3.10+. Everything runs offline.

```bash
cd env && npm install && npm run build && cd ..        # build the headless environment
python python/examples/random_agent.py --stage 1         # random agent, one stage
python python/examples/autopilot_baseline.py --stages 1-5 --seeds 1-3   # built-in AI baseline
```

```python
from battle_city_bench import BattleCityEnv   # python/ on sys.path, or: pip install -e python

with BattleCityEnv() as env:
    obs, info = env.reset(stage="1", seed=0)
    obs, reward, terminated, truncated, info = env.step({"move": "up", "fire": True})
```

See [docs/agent-interface.md](docs/agent-interface.md) for the full API, observation format and
protocol.

To have an LLM play (needs `pip install -e "python[llm]"` and a key in `.env`):

```bash
cd python
python -m battle_city_bench.llm.run --print-prompt                  # what the model sees; no API call
python -m battle_city_bench.llm.run --config ../configs/claude.toml  # or openai.toml, local-openai-compatible.toml
```

See [docs/llm-harness.md](docs/llm-harness.md).

## Game engine

`battle-city/` is a copy of [feichao93/battle-city](https://github.com/feichao93/battle-city)
(MIT License, see `battle-city/LICENSE`), taken from release 0.4.0 at commit
`86c41c8c3c49cd27255bcf63167091d1061801fa` (2026-09-28). It has not been modified.

We picked it because:

- The game logic in `battle-city/src/engine` is pure TypeScript with no DOM or rendering
  code. It runs at a fixed 60 Hz step (`session.step(STEP_MS, input)`), so it can run
  headless and faster than real time.
- It is deterministic. All randomness comes from `seededRandom(seed)`, and the same seed
  gives byte-identical snapshots.
- It has observations an agent can read: `session.snapshot()` returns JSON, and
  `textView(snapshot)` draws the battlefield as a 26×26 ASCII grid.
- It matches the NES original: all 35 stages (`src/stages/stage-*.json`), NES tank stats
  and bot spawn rules, the eagle base, and the 6 power-ups.
- It already has an action interface: `InputManager.keyDown/keyUp` for headless input, or
  the `TankController` interface (`src/engine/ai/controller.ts`).
- It comes with baseline AIs: `BotBrain` (the enemies) and `TeammateBrain` (the player
  autopilot). `test/arena.test.ts` already runs AI-vs-bot games headless across all stages.

Asset note: the MIT license covers the code. The sprites and sounds are recreations of the
original Namco/NES assets, so check their status before any commercial redistribution.

## Docs

- [Agent interface](docs/agent-interface.md): how agents play: API, observations, actions,
  reward, protocol
- [LLM harness](docs/llm-harness.md): how an LLM plays, alone or as a team, in both modes: what it
  sees, how it answers, how the facts were checked, API details, logs
- [Codebase tour](docs/codebase-tour.md): layers, the per-tick loop, players and teams, and what
  exists for agents
- [Built-in AI](docs/builtin-ai.md): how the autopilot and the enemy AI work

## Upstream commands (inside `battle-city/`, Node 18+)

```bash
pnpm install --frozen-lockfile --registry https://registry.npmjs.org   # upstream .npmrc points to a mirror
pnpm test     # unit and determinism tests
pnpm arena    # headless autopilot-vs-bots run over every stage
pnpm dev      # play or watch in the browser at http://localhost:5173/battle-city/
```

## Licence and notices

The code is under the MIT licence ([LICENSE](LICENSE)); the game in `battle-city/` keeps its own MIT licence. The game
logs are under CC BY 4.0. Battle City is a trademark of Bandai Namco; this is an unofficial research project, not
affiliated with or endorsed by them. The logs hold text written by commercial models, whose providers' terms may limit
some uses. See [NOTICE.md](NOTICE.md).

## Citation

```bibtex
@misc{fu2027battlecitybench,
  title  = {BattleCityBench: What Multi-Agent Scores Measure in a Tank Game, and How Many Games They Need},
  author = {Fu, Zanwen},
  year   = {2027},
  note   = {WMAC 2027 workshop at AAAI-27},
  eprint = {ARXIV_ID},
  archivePrefix = {arXiv}
}
```
