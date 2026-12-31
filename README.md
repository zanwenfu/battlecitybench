<p align="center">
  <img src="assets/teaser.png" width="94%" alt="A saved moment of a two-tank game, asked again with one input changed">
</p>

<h1 align="center">BattleCityBench</h1>

<p align="center"><b>When multi-agent scores mislead</b></p>

<p align="center">
  <a href="https://battlecitybench.com"><img alt="Website" src="https://img.shields.io/badge/Website-battlecitybench.com-2ea44f"></a>
  <a href="https://huggingface.co/datasets/zanwenfu/battlecitybench"><img alt="Dataset on Hugging Face" src="https://img.shields.io/badge/Dataset-Hugging%20Face-ffcc4d"></a>
  <a href="LICENSE"><img alt="Code: MIT" src="https://img.shields.io/badge/Code-MIT-blue"></a>
  <a href="https://creativecommons.org/licenses/by/4.0/"><img alt="Data: CC BY 4.0" src="https://img.shields.io/badge/Data-CC%20BY%204.0-lightgrey"></a>
</p>

Code and data for *BattleCityBench: When Multi-Agent Scores Mislead*
(Zanwen Fu), accepted at the WMAC 2027 workshop at AAAI-27. Saved games can be watched in the browser at
[battlecitybench.com](https://battlecitybench.com).

## Overview

BattleCityBench lets LLM agents play Battle City, a 1985 Nintendo console game, through text. In the default turn mode,
the game pauses every half second of game time, and each agent reads a description of the board, with hints computed by the engine, and
answers with a move and whether to fire. Agents play alone, in teams of two with or without a message channel, and
one against another. Scripts and search programs of known strength play the solo and team games as reference players. The
environment wraps an unmodified open-source version of the game and is deterministic, so every game replays exactly
from its log.

Several benchmarks have LLM agents play games with or against each other. Some judge agent coordination by a team's wins
or score, some judge agent communication by what changes when teammates can message each other, and others judge agent
skill by one-on-one rankings. We find that in this game, each of these scores can mislead:

- **Team wins** say little about coordination. With a similar amount of computation, a program that plans both tanks'
  moves together wins no more games than one that plans them separately. Even two scripts that never plan together win as
  many games as two Claude Haiku 5.5 agents.
- **Agents that play differently when they can send messages** are not necessarily communicating. Haiku agents stand still
  much more often when they can message each other. When we replay single moments of these games with the teammate's messages copied from another match, most of this increase remains.
- **A ranking from a few games** can be luck. For our four closest pairs of agents, a reliable order takes an estimated 50 to 300 games, while some recent benchmarks play ten or fewer.

The paper gives one check for each score that other benchmarks can use.

## Solo results

Each player alone against 20 enemy tanks, on the same 105 games (35 maps, 3 seeds).

| Player | Kills per game | Games won | List price per game |
| --- | ---: | ---: | ---: |
| Claude Opus 5.5 | 15.7 | 54 | $2.08 |
| GPT-6.1 Sol | 15.4 | 49 | $1.26 |
| Claude Sonnet 5.5 | 10.5 | 8 | $0.55 |
| Claude Haiku 5.5 | 10.4 | 11 | $0.06 |
| GPT-6 Luna | 10.2 | 18 | $0.08 |
| GLM 5 | 8.7 | 4 | $0.49 |
| TypeSafe Jev 1.14 | 4.7 | 1 | $0.02 |
| *The game's autopilot* | 15.1 | 41 | – |
| *Hint follower (script)* | 11.1 | 12 | – |
| *Turret (script)* | 9.2 | 9 | – |

The LLMs play at medium reasoning effort (GLM 5 has no such setting). Jev is a commercial decision model, not a
language model, included for comparison. Rows in italics are reference players.

## Getting started

Requirements: Node.js 20.19+ (or 22.12+) and Python 3.10+.

```bash
git clone https://github.com/zanwenfu/battlecitybench.git
cd battlecitybench
cp .env.example .env   # add ANTHROPIC_API_KEY or OPENAI_API_KEY; no key is needed for a local model
./play                 # builds the environment on first run and opens the launcher in the browser
```

In the launcher you choose a map, the players and a spending limit, then watch the game with each model's moves and
plans beside the board. Every game is saved and can be replayed.

The same runs work from the command line:

```bash
source .venv/bin/activate   # created by ./play
cd python
python -m battle_city_bench.llm.run --print-prompt                   # the exact text a model reads; no API call
python -m battle_city_bench.llm.run --config ../configs/claude.toml  # one game (also openai.toml, local-openai-compatible.toml)
python -m battle_city_bench.llm.replay ../runs/<game>.jsonl          # replay a saved game and check it against its log
```

Agents that are not language models use the Python environment directly, once `./play` has built it:

```python
from battle_city_bench import BattleCityEnv

with BattleCityEnv() as env:
    obs, info = env.reset(stage="1", seed=0)
    obs, reward, terminated, truncated, info = env.step({"move": "up", "fire": True})
```

See [docs/usage.md](docs/usage.md) for the launcher, every run option and the Python interface, and
[docs/llm-harness.md](docs/llm-harness.md) for what a model reads and how its answers are checked.

## Reproducing the paper

The game logs behind every result (38,101 games) are on
[Hugging Face](https://huggingface.co/datasets/zanwenfu/battlecitybench). They use the folder layout of this
repository, so downloading them here puts each archive where the analysis tools expect it:

```bash
pip install -U huggingface_hub
hf download zanwenfu/battlecitybench --repo-type dataset --include "results/*" --local-dir .
```

```bash
python3 -I paper/wmac_final/tools/make_fig1.py   # Figure 1; also make_fig_formats.py, make_fig_effects.py, make_fig_h2h.py
.venv/bin/python results/paper/make_tables.py    # solo tables (reads every log)
python3 results/paper/make_versus_tables.py      # one-on-one tables (reads every log)
python3 env/viewer/tools/make_leaderboard.py     # the boards on battlecitybench.com/leaderboard (needs numpy)
```

Each study has a folder under `results/` with its question, design, tools and outputs. The analysis plans are in
`research_notes/` and `results/*/plan*.md`; [PLAN_TIMES.md](PLAN_TIMES.md) gives the time each was first committed.
Some studies ran on a compute cluster, and their job scripts refer to its folders as `${BCB_WORK}`.

## Repository layout

```
battle-city/      the game: an unmodified open-source re-implementation (MIT)
env/              deterministic headless environment, launcher and replay viewer (TypeScript)
python/           Python client, LLM harness and tests
configs/          example run settings
results/          one folder per study: notes, analysis tools, outputs
research_notes/   analysis plans
paper/            builders of the paper's figures and appendix texts
site/             an earlier static website for watching saved games
docs/             documentation
```

## Citation

```bibtex
@misc{fu2027battlecitybench,
  title  = {BattleCityBench: When Multi-Agent Scores Mislead},
  author = {Fu, Zanwen},
  year   = {2027},
  note   = {WMAC 2027 workshop at AAAI-27}
}
```

## License

The code is released under the [MIT License](LICENSE), and the game logs under
[CC BY 4.0](https://creativecommons.org/licenses/by/4.0/). The game in `battle-city/` is
[feichao93/battle-city](https://github.com/feichao93/battle-city), used unmodified under its own MIT License. Battle
City is a trademark of Bandai Namco; this is an unofficial research project, not affiliated with or endorsed by them.
The logs contain text written by commercial models, whose providers' terms of use may restrict some uses; see
[NOTICE.md](NOTICE.md).
