# Why does the top two's lead almost vanish when the game does not wait? The plan, fixed before the run (13 Nov 2026, 8:43 PM ET)

Free: the saved real-time games replayed exactly, frame by frame, on the Duke cluster; no model. The author's yes (13
Nov) to my proposal: "why the top two's lead vanishes when the game does not wait. My guess is that their shots at
where an enemy will be go stale while they think." The commit that adds this file holds the code
(`results/2026-11-13-rt-stale/tools/`) and no result.

## What is known already

- In real time (35 maps, variation 6, medium effort) the top two's lead over the four falls from +5.46 to +1.23 kills a
  game; every model falls below a tank that never moves held back by the same delay (`results/2026-11-13-changes-table`).
- Seconds an answer in real time: Opus 7.5, Sol 3.8, Haiku 3.4, Sonnet 1.7, Jev 0.2; Luna and GLM in the same file.
- A shooter benchmark (ROAR) reports the same drop without explaining it (`research_notes/prior_work_game_benchmarks_2026-11-13.md`).
- The real-time games were replayed on 11 Nov on a half-second grid with the text rebuilt (moments section 18), not
  answer by answer. Never: what each real-time answer's shot met when it landed.

## The moments

Each real-time answer records the frame at which the model was asked (the text it read describes that frame) and the
frame at which its answer took effect. Answers that fire in place (stay or turn, and fire), facing a direction d:
- **shown shot:** the text's LINES OF FIRE names an enemy as the first hit in direction d;
- **empty-line shot:** LINES OF FIRE shows nothing in d but the map edge or steel (a shot at where an enemy will be).
Turn mode, for comparison: the same answers in each model's classic games on the same 35 maps (variation 6), where an
answer takes effect at the frame it describes.

## Measures (per model; 95% intervals with the games resampled)

- **S1.** Delay: seconds from the frame asked to the frame the answer took effect.
- **S2.** Shown shots: the share whose target is still in the tank's line (the same column or row, within a tank's
  width, ahead in direction d) when the answer takes effect; the share whose target is destroyed by a bullet fired in
  the first second after that. Turn mode: the share destroyed by the answer's own bullet.
- **S3.** Empty-line shots: the share followed by a kill from a bullet fired in direction d in the first second after
  the answer took effect. Turn mode: the share whose own bullet killed (moments section 22: Opus 31.5%, Sol 51.2%, the
  others 3-10%, over 105 games).
- **S4.** All models together, by delay (under 1 s, 1-3 s, 3-6 s, over 6 s): S2's two shares.

## My guesses, written now

- T1. The share of shown targets still in line when the answer takes effect falls with delay: at least 20 points lower
  over 6 s than under 1 s.
- T2. In real time the top two's empty-line shots hit within 10 points of the four's (the gap of turn mode is gone).
- T3. Every model's shown shots destroy their target less often in real time than in turn mode.

## How it will be read

T1 and T2 right: the lead vanishes because what the top two add, shooting at where an enemy will be, needs a fresh
picture, and in real time the picture is several seconds old when the answer lands. T1 right and T2 wrong: staleness
hurts everyone, but it is not what removes the lead. Whatever comes out is reported; the measures are not changed
after this commit; a bug is fixed and both results are reported.

## Limits known now

In real time the tank keeps its last keys while the model thinks, so bullets fired in the window may come from a held
fire key as well as from the new answer; the window counts any bullet fired in it. Low-effort real-time games are not
included. One game a map.
