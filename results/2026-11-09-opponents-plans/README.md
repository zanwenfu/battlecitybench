# The opponent games and the written plans (9 Nov 2026, about 1:50 am ET; free; all exploratory)

> **Correction, 7 Dec 2026:** "The order is strict" is narrowed: there is no cycle, but the two close pairs (Sol over Opus, Luna over Haiku, p 0.036 and 0.035 by map) are not clear after correction over the four close pairs (0.14 each), and in the later seven-model round robin the middle three are not ordered; see paper/draft.md section 0 and VI.15.

Four small analyses on existing data, run by a separate agent after the paper's structure was set (six rule changes in
two forms, plus two changed conditions). Scripts in `tools/` (paths from the repo root; `a4_extract.py` writes
`plans.jsonl` in the working folder for `a4_analyse.py`), outputs in `outputs/`. All were chosen after seeing the data.

## 1. The free-for-all order against the solo order (`a13_ffa.py`)

The 12 games of the seven-model free-for-all (`results/2026-11-06-new-rules/logs-paid-sample/`): kills a game Sol 3.83,
Opus 3.42, Sonnet 3.33, Luna 3.25, GLM 2.42, Haiku 1.67, Jev 1.08 (as the draft). Against Table 1's solo order: Spearman
**+0.857, exact p 0.024** over all 5,040 orderings (Kendall +0.71). Haiku drops from 4th to 6th; Sol and Opus swap; Luna and
GLM move up one. Opus and Sol are near-tied alone, as are Sonnet, Haiku and Luna, so the only clear move is Haiku's drop.
**The draft's "the order shifts from solo" is corrected: it mostly carries over.**

## 2. The duels are consistent (`a2_duel.py`, `a2_extra.py`)

The 700 finished duels of Table V1 (reproduced exactly). Share of decided games won by the row: Sol over Opus 69.1%
(47-21), Luna 92.9%, Haiku 94.3%, Jev 100%; Opus over Luna 78.7%, Haiku 93.3%, Jev 97.1%; Luna over Haiku 63.1% (41-24),
Jev 92.9%; Haiku over Jev 87.1%. **No cycles:** the order is strict (Sol > Opus > Luna > Haiku > Jev), in all 10 triples
and on every map where a triple is fully decided (205). The two closest pairs are the two near-ties of solo play, resolved
the same way map by map: Sol ahead of Opus on 20 maps, behind on 8 (sign test p 0.036); Luna ahead of Haiku on 17, behind on
6 (p 0.035).

## 3. Holding still on the last life: withdrawn (`a3_variants.py`, `a3_pergame.py`)

The draft's numbers came from the first 7 of the 12 free-for-all games, and its earlier-lives column doesn't reproduce.
On all 12 (stop and no fire, last life against earlier): Sol 0% / 1%, Sonnet 47% / 18%, Opus 20% / 19%, GLM 6% / 4%, Luna
0.5% / 1%, Haiku 64% / 55%, Jev 55% / 30%. Opus's gap is gone; Sonnet's rests on 3 maps (142 of 163 holds), Jev's 47 of 82
on one map; per game no model's difference is clear (Sonnet 7 of 10 games, Jev 9 of 11, p 0.065). Also corrected: Jev
fires on 11.1% of its answers (58/521), not 9%; Haiku holds still on 58% (435/753), not "about two thirds".
**"Playing to the ranking rule" is withdrawn.**

## 4. Do models write the new rule into their plans? (`a4_*.py`, word lists in `outputs/a4_wordlists.json`)

Every plan of the limited-bullets games (84 + 138) and both standing-still versions (84 + 84); Jev writes none. Hand
check: 20 random plans classified correctly; likely misses are at most 2.5% of the unmatched.
- **Share of plans naming the rule** (the same words in games without the rule): bullets Sol 64.4% (3.1%; mostly the
  phrase "Save ammunition until..."), Opus 32.4% (0.4%), Sonnet 20.6% (0.1%), Luna 19.3% (4.3%), GLM 4.2% (0.3%), Haiku 2.4%
  (0.1%). Standing still, first / count-only version: Sonnet 53.4 / 46.1%, Haiku 41.5 / 16.1%, Opus 28.3 / 25.8%, Sol 2.0 /
  1.6%, GLM 1.9 / 2.2%, Luna 1.9 / 1.5% (0.0-0.7% without the rule).
- **Across the 6 models** (exact p over 720 orderings): bullets, naming against cut +0.89 (p 0.033), but how much a model
  fires normally tracks both (+0.94, +0.83); against the cut relative to that room +0.77 (p 0.10). Standing still +0.77
  (p 0.10) and +0.89 (p 0.033). It is a split: the three Claude models write about the rule, stood still most and cut most
  (18-25 points); Sol, Luna and GLM almost never name it and still cut 5-9 points.
- **Within a model, game by game:** bullets Opus +0.63 (12 games), Luna +0.44, Sonnet +0.41, Sol +0.16, Haiku -0.05, GLM
  -0.19; standing still about +0.16; none of the 18 survives Holm.
- **Reading:** naming the rule goes with cutting more across models, but it's confounded with room to cut, and models
  that never name it still adapt; plans are one-line summaries, so silence isn't ignorance.
