# Does skill in the classic game predict how a model does when the game changes? (9 Nov 2026, 4:44 pm ET; free)

The author's question, asked for solo against head-to-head play on 4 Nov ("we measure whether there is a correlation between
they playing the game individually vs playing against each other") and for every change on 9 Nov ("is there a positive
correlation between if a model can play the baseline game well, do they also adapt to the new rules well"). The numbers
existed; this puts them side by side for the first time. Exploratory: the full table was asked for after the data. No
model called. Run from the repo root: `nice -n 10 python3 results/2026-11-09-skill-and-change/tools/skill_vs_change.py`
(about 25 s); output `skill-vs-change.md`.

Classic skill: kills a game in Table 1 (105 games): Opus 15.69, Sol 15.45, Sonnet 10.53, Haiku 10.43, Luna 10.24, GLM 8.67,
Jev 4.67. Rank correlations across the seven models with exact p over all 5,040 orderings.

| Change | Score under it against classic skill | Share of own classic score kept (range; against skill) | How much play moved (range; against skill) |
|---|---|---|---|
| Limited bullets, 35 maps | +0.86 (p 0.024) | 66-90%; -0.11 | cut in firing +6 to +23 points (Jev -1); +0.96 (p 0.003) |
| Standing still costs a life, 12 maps | +0.88 (p 0.015) | 81-108%; +0.07 | cut in staying +6 to +33 points; -0.04 |
| Hints off, 105 games (GLM 36) | +0.86 (p 0.024) | 33-98%; **+0.79 (p 0.048)** | (not computed here) |
| Real time, 35 maps | **+0.29 (p 0.56)** | 24-101%; -0.21 | rise in firing +1 to +42 points; +0.54 (p 0.24) |
| Eagle duel, 1,470 games (rating) | +0.86 (p 0.024) | - | rise in firing +3 to +36 points; +0.43 (p 0.35) |
| Free-for-all, 35 games (kills) | +0.93 (p 0.007) | - | - |
| Power-up race, 3 models | the classic order apart from the near-tied pair | - | power-ups in 87-95% of plans against 8%; all fire less |
| One against two | Sol alone: no correlation possible | - | - |

## Reading (exploratory; seven models)

- **The classic order carries over to every change except the clock.** Under new rules, new opponents and less help, the
  score order follows classic skill (+0.86 to +0.93). In real time it doesn't (+0.29): Jev, the fastest (0.2 s an
  answer), keeps all its score and ranks second; the strong, slower models keep 24-39%. This matches the delay control:
  from about 2 s an answer even search no longer clearly beats a tank that never moves.
- **The strong keep more of their score only when help is taken away.** Without hints the share kept follows skill
  (+0.79; Opus and Sol 98%, GLM 33%); under new rules every model keeps a similar share (bullets 66-90%; standing still
  about all of it), whatever its skill.
- **Every model changes its play; how much doesn't follow skill,** except under limited bullets, where the strongest cut
  most (+0.96). That is confounded with how much they normally fire: the strongest fire the most in the classic game
  (Opus 64.9 bullets a game, Jev 13.0), so they had the most to cut.
- **Limits.** Seven models, the same seven in every row, so the rows are not independent tests and each correlation is
  weak alone (about 0.79 is needed for p 0.05); the order is carried mostly by the tiers (two strong, three middle that
  tie, GLM, Jev); one play of each game; the changes were played on different days and partly different routes
  (draft section 21).
