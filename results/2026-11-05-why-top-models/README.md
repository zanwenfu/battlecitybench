# Why do the top models score above the scripts in turn mode? (2026-11-05)

The author's yes, 2026-11-05: free items 1-5. No model was called and no credit was spent. Everything ran as jobs on the Duke cluster.

**Short answer:** the top models pull ahead mostly in the moments when the hints give no instruction, and they also die less often at the moments when hints do. But the obvious explanation, "they go after the nearest enemy", didn't hold up when tested: a script that does exactly that is no better than the careful script on fresh games. So we know where the lead appears, not what causes it.

## What was done

1. `agreement.md`: on every turn text each model read in Table 1's 105 games, what the careful script would do, whether the model did the same, and what happened in that answer and the next five (3 s of game time).
2. `nothing_to_follow.md`: the moments when the script has nothing to follow; where each player's lead comes from, rule by rule; what the next answer's text offers; how fast the nearest enemy gets closer; a sample of the plans written.
3. `hunter.md` and `fresh.txt`: a causal test. The careful script with one rule added: when it has nothing to follow, drive at the nearest enemy, holding fire. One version, written once and not tuned on the results, plus one that fires as it drives. Played on Table 1's 105 games and, because the rule was written after reading those games, on 210 fresh games (every map, variations 20-25) against the careful script.

## Results

- **Both top models play unlike the script, and so do the others.** They do the same move as the script 40% (Opus) and 36% (Sol) of the time; the other models, 26-40%. Agreement doesn't sort the models. When the script has a firing spot, most take the same move (Opus 79%, Sol 84%, Luna 91%, Haiku 76%).
- **Half of all answers are moments with nothing to follow** (44-58%). 55% of Opus's lead over the script and 67% of Sol's come from the answers at those moments: in the window after them Opus gets 0.60 kills and Sol 0.67, against 0.35 for the script and 0.33-0.40 for Luna, Haiku, Sonnet and GLM 5. (A window credits the answers just before a kill, so this says where the lead appears, not which single answers earned it.)
- **Driving more isn't what does it.** At those moments Sol drives in 86% of answers, Opus 58%, Luna 86%, GLM 83%, Haiku 51%. Luna and GLM drive as much as Sol and get 0.40 and 0.33.
- **They get closer faster, and get more shots.** The median nearest enemy gets closer by 2.7 cells after Sol's answer and 1.8 after Opus's, against 1.3 for Luna, Haiku and GLM. The next answer's text offers a clear shot or a target right now after 12-13% of them, against 8-10% for Luna, Haiku, Sonnet and GLM.
- **What they write doesn't explain it.** A first reading of ten plans each suggested the top models write of intercepting enemies and taking them from the side. Counting words over about 5,000 plans each didn't bear that out. "Intercept" is Sol's word (41% of plans) but not Opus's (11%; GLM 5 23%). "From the side" is common everywhere, not only at the top (Opus 41%, Sol 35%, Haiku 43%, GLM 5 39%). The clearest contrasts are elsewhere: Haiku writes of staying out of lines of fire (62%) and waiting (45%), and Luna of routes (61%); Opus and Sol rarely do. No wording is shared by both top models and missing from the rest.
- **They die less at the same hints.** In the window after a clear shot, Opus dies 14% of the time and Sol 15%, against 20% for the script and 20-24% for Luna, Haiku, Sonnet and GLM; after a firing spot, 13% each, against 17-20%. Over a game Opus and Sol lose 1.93 and 2.19 lives a minute; the script 2.70; Luna, Sonnet and GLM over 3.
- **Shots:** the script spends 7.3 shots a kill, the models 2.8-4.9. It asks to fire on 87% of answers, the top models under half.
- **The hunting test failed as an explanation.** On Table 1's games the hunting script reached 12.1 kills and 18 wins (careful script 11.1 and 12; Opus 15.7 and 54; Sol 15.4 and 49), which looked like a gain and put it above Luna, Haiku and Sonnet on kills. On 210 fresh games the gain vanished: 11.02 kills against the careful script's 11.10 (difference -0.09, 95% by map -1.08 to +0.85), wins 31 and 30. **So the 12.1 was luck on those games. Don't quote it, and don't quote it as beating any model.** Firing as it drives did no better (10.6 kills, eagle lost 26 of 105 against 13).

## Checks

- Kills and lives counted from the outcomes match every player's logged totals exactly (for example Opus 1647 kills and 214 lives; `agreement.md`).
- The rule's row shares add up: the decomposition's totals equal 6 x kills per answer (Opus 0.748 and 0.75).
- Every hunting-script game replays with 0 problems.
- The fresh-games check exists because the rule was written after reading these games, and it changed the conclusion.

## What this doesn't show

- It is observational except for the hunting test, and that test checks one simple rule. A better script could still explain more, and the top models may be doing several things at once.
- It can't say whether Opus and Sol's plans cause their results; they might simply be the kind of thing a better-playing model writes.
- The script's own window numbers come from its own games, so its game states differ from the models'.
- Each row is a model at one setting (Table 1c).

Tools in `tools/`, job scripts in `jobs/`, the script games in `logs/hunter.tar.xz`.
