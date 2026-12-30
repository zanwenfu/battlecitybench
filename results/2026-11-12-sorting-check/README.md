# The main finding under six ways of sorting kills: it holds under all six; its size depends on the definition (12 Nov 2026, about 6:55 pm ET)

Free: a re-analysis of saved games; no model, no replay; 75 seconds on the laptop. Plan and code fixed and pushed
first (`research_notes/sorting_check_plan_2026-11-12.md`, commit b30691f). Item 1 of the fixed list agreed with the
author on 12 Nov. Full output: `outputs/sorting_variants.txt`.

**The finding:** in the base game Opus and Sol make more kills at targets the hints did not point to ("other" kills)
than Sonnet, Haiku, Luna and GLM. **The question:** does that depend on how I decided what the hints pointed to?

| Way of sorting | Other kills a game: Opus, Sol / the four | Top two minus the four (95%) | Share of their lead in kills |
|---|---|---|---|
| V0, as used | 5.00, 4.75 / 1.33 to 1.68 | +3.41 (+2.85 to +3.99) | 61% (49 to 76) |
| V1, strict: only kills where the enemy was not in the bullet's path when it was fired | 3.15, 2.30 / 0.74 to 0.98 | +1.85 (+1.43 to +2.30) | 33% (26 to 42) |
| V2, loose match to a listed spot | 4.80, 4.26 / 1.29 to 1.66 | +3.09 (+2.57 to +3.64) | 55% (45 to 69) |
| V3, tight match to a listed spot | 5.00, 4.82 / 1.36 to 1.68 | +3.39 (+2.82 to +3.98) | 61% (49 to 76) |
| V4, hinted if the text named that enemy in any way | 3.06, 2.57 / 0.92 to 1.07 | +1.82 (+1.39 to +2.29) | 32% (24 to 45) |
| V5, hinted also if shown or offered one answer earlier | 4.92, 4.68 / 1.31 to 1.64 | +3.36 (+2.81 to +3.94) | 60% (49 to 75) |

Lead in kills a game, top two minus the four: +5.60 (+4.65 to +6.59). Intervals: the 35 maps resampled, 10,000 draws.

**Reading, by the rule stated in advance:** the finding holds under all six (the lead in other kills is above zero
with the interval excluding zero each time). Under every way of sorting the top two make two to three and a half
times as many such kills as the four.

**What does depend on the sorting is the size.** These kills are three fifths of the top two's lead as I sorted them,
and one third under the two strictest readings. The difference is the kills of an enemy that was already in the
bullet's path but that the text had not named as the shot: counted as the model's own under V0, as the hints' under
V1 and V4. So the claim to make is the range, not one number: **a third to three fifths of the top two's lead comes
from kills the hints did not point to.**

V0 reproduces the saved numbers of `results/2026-11-12-numbers` exactly.

## Not covered

Whether a label matches what a person sees in the replay (item 2 of the list: a sample for the author). The same
question for lost lives was not rerun here.

## Item 2: a blind sample for a person to judge (prepared; awaiting the author)

`sample/check.html`: 30 kills of the six models' base games drawn at random (seed 1) by my label as used: 6 shown,
6 offered, 8 own line, 6 led, 4 at a spawn. Each card shows the turn text the model really read at the start of the
answer that fired the shot, its answer and plan, and what the bullet did, and asks one question: did the hints point
the model to this shot (yes, no, can't tell)? My label is not in the page; it is in `sample/key.json`.

Scoring, fixed before anyone answers: a card answered yes agrees with me when my label is shown or offered; a card
answered no agrees when it is own line, led or at a spawn. Reported: agreement overall and by label, Cohen's kappa,
and the cards answered "can't tell". Under 80% agreement, or kappa under 0.6, the sorting is not good enough to carry
the claim as worded. The sample over-represents the rarer labels on purpose (own line, led and at a spawn are 23% of
kills and 18 of the 30 cards), so the overall figure is for this sample, not for all kills.

**13 Nov 2026: the page made easier to use (`tools/make_page.py`).** The same 30 kills, the same hidden key and the
same scoring; no one had answered. One kill at a time; what the model did and where the target was in one sentence;
LINES OF FIRE and WHERE TO SHOOT FROM shown first with the target's letter highlighted; three large buttons with
keyboard keys; answers kept in the browser; "Copy my answers" for the chat. The instructions now state the rule as the
sorting program applies it (a named first hit in the bullet's direction, or the listed spot taken); a kill the program
calls "led" can still have been named in LINES OF FIRE at the start of the answer, and a person's "yes" there shows
where the program's order of checks matters. The first page is kept in git history.

## 13 Nov 2026 (8:09 PM ET): pictures for the person's check, and a blind AI reader's check

**Pictures** (`tools/make_frames.py`, `sample/frames.json`, `tools/check_page.html`, rebuilt `sample/check.html`). The
author: "it is very hard for me to visulize things, can you put the map and status at that moment". Each kill's game is
replayed exactly to the start of the answer that fired the killing bullet, then frame by frame to the kill. The page
draws the map zoomed on the action, the tanks with their letters, the destroyed enemy in red, the bullet's path, and,
on the map, what the hints said (a teal arrow: what a bullet would hit first in the shot's direction; a purple square:
the spot listed for the destroyed enemy), with a play button. Checks: every turn replayed before the moment matched the
log; the time from shot to hit matches the kill tracer in 30 of 30; the destroyed enemy's letter matches in 25 of 25.
Same 30 kills, same hidden key, same scoring.

**A blind AI reader** (a fresh agent given only the 30 kills as text, `sample/ai_reader/cards_shown.txt`, and the rule
as the page states it; no key; answers in `sample/ai_reader/answers.json`; scored by `tools/score.py`,
`sample/ai_reader/score.txt`): **agrees with the program on 29 of 30 (97%), Cohen's kappa 0.93**, above the pass mark
fixed for a person (80% and 0.6). By the program's label: shown 6/6, offered 6/6, own line 8/8, at a spawn 4/4, led 5/6.

**The one disagreement** (kill 28): the program says "led" (the enemy was not in the bullet's path when it was fired
and drove into it), the reader says "yes" (the model took the spot the hints listed for that enemy). The program checks
"in the path when fired" before it checks the hints. Re-sorted with the reader's reading (`tools/sorting_led.py`,
`outputs/sorting_led.txt`; found after looking): **47 of the 733 led kills (6%) are of this kind, and the main finding
does not move:** top two minus the four, other kills a game, +3.41 as used and +3.42 this way (+2.85 to +4.00); share of
the lead 61% either way.

What this does and does not show: an AI reader with the same text and rule checks that the program applies its rule
correctly; it does not replace a person judging whether the rule says what a reader means by "the hints pointed to
it". The person's check stays open.

**13 Nov 2026, 8:12 PM ET: the person's check is skipped (the author: "skip, let's focus on more important things first").**
So the kill sorting rests on the six-way re-sorting, the blind AI reader (29 of 30) and the seventh sorting; no person
has judged a sample. If a reviewer asks for a human check, the page (`sample/check.html`) and the scoring
(`tools/score.py`) are ready.
