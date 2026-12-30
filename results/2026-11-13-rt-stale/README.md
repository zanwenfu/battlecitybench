# Why the top two's lead almost vanishes when the game does not wait: their shots go stale (13 Nov 2026, 8:47 PM ET)

Free: the 245 saved real-time games (seven players, 35 maps, variation 6, medium effort) replayed exactly, frame by
frame, on the Duke cluster (about a minute, 16 cores); no model. The author's yes to my proposal. Plan, measures, three
guesses and code fixed and pushed first (`research_notes/rt_stale_plan_2026-11-13.md`, commit 080b5e2). The first job
stopped before any game because two game lists were not on the cluster; nothing was read from it. Outputs:
`outputs/rt_shots.jsonl` (one row per in-place shot, a row per game), `outputs/rt_report.txt`,
`outputs/rt_followup.txt`; tools: `tools/rt_stale.py`, `tools/rt_report.py`, `tools/rt.sbatch`.

**What was done.** In real time the game keeps running while a model thinks. Each real-time answer records the frame
the model was asked about (its text describes that frame) and the frame its answer took effect. For every answer that
fires in place: what the text showed that way (an enemy as the first hit, a "shown shot"; or nothing but the map edge
or steel, an "empty-line shot", a shot at where an enemy will be), and what the shot met when the answer took effect.
Beside it, the same shots in each model's classic turn-mode games on the same 35 maps, where an answer takes effect
at once. Checks: all 245 games replay exactly; the tracer finds 978 of the 1,059 logged kills (92%; the LLMs 95-98%,
Jev 78%: point-blank kills are not traced).

## The answer: by the time the answer lands, the picture is old

| Model | Median delay | Shown shots: target still in line when the answer lands | Target destroyed: real time / turn mode | Empty-line shots: a kill that way, real time / turn mode |
|---|---|---|---|---|
| Opus | 5.3 s | 11% of 28 | 0% / 35% | 13% / 32% |
| Sol | 3.3 s | 22% of 18 | 11% / 58% | 33% / 54% (9 shots) |
| Sonnet | 1.6 s | 19% of 113 | 6% / 47% | 15% / 9% |
| Haiku | 3.1 s | 20% of 30 | 7% / 42% | 19% / 20% |
| Luna | 16.4 s | 0% of 6 | 0% / 42% | 0% / 4% |
| GLM | 1.3 s | 19% of 36 | 6% / 61% | 17% / 2% |
| Jev | 0.1 s | 78% of 250 | 14% / 85% | 21% / 25% |

- **A target the text showed in the line is usually gone by the time the shot comes.** All models' shown shots: still
  in line 76% when the answer lands within 1 s, 20% at 1-3 s, 11% at 3-6 s, 0% after 6 s. Every LLM's shown shots
  destroy their target far less often than in turn mode (0-11% against 35-61%).
- **The top two's own skill, shooting at where an enemy will be, stops paying.** Empty-line shots, top two against the
  four: turn mode 36% against 8% (+28.3 points, +22.2 to +35.4); real time 17% against 15% (+1.4, -8.7 to +12.4).
  The one kind of shot that set them apart now lands no better than anyone's.
- **So the lead vanishes because what the top two add needs a fresh picture,** and they are among the slowest to
  answer (Opus 5.3 s, Sol 3.3 s); the weaker models' shots go stale too, but they had less to lose.

## My three guesses: all three right

| Guess | Outcome |
|---|---|
| T1. Target still in line at least 20 points lower after 6 s than under 1 s | Right: 76% against 0% |
| T2. In real time the top two's empty-line shots within 10 points of the four's | Right: +1.4 (-8.7 to +12.4) |
| T3. Every LLM's shown shots destroy their target less often in real time | Right: 6 of 6 |

## Follow-ups chosen after looking (`outputs/rt_followup.txt`)

- The under-1-s group is mostly Jev (250 of 261 shots). Leaving Jev out: still in line 45% under 1 s (11 shots), 20%
  at 1-3 s, 11% at 3-6 s, 0% after 6 s. Within a model: Sonnet 29% of 28 under 1.5 s against 16% of 85 at 1.5 s or
  more; GLM 28% of 25 against 0% of 11.

## How far to trust it

- Small numbers for the slow models: Opus 28 shown and 45 empty-line shots, Sol 18 and 9, Luna 6 and 2.
- In real time the tank keeps its last keys while the model thinks, so a kill in the window can come from a held fire
  key; the window counts any bullet fired in it. Turn-mode "hit" counts only the answer's own bullet.
- Point-blank kills are not traced in real time (92% of kills traced).
- Medium effort only; the low-effort real-time games are not in this.
