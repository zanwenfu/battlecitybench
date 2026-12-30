# A scripted player that knows the 30-bullet rule: the plan, fixed before any of its games (12 Nov 2026, 8:00 pm ET)

Free: games played by scripts on the Duke cluster; no model. The author's yes, 12 Nov, to my proposal: the replay of
`results/2026-11-12-bullets-why`, Part 3, showed what good play under the rule looks like (take every shot the hints
show at an ordinary tank; never shoot at an armor tank, which one bullet does not destroy), so build that into a
scripted player and run it on the same 35 games, as a yardstick for good play that the section lacks. The commit that
adds this file holds the code (`results/2026-11-12-bullets-why/tools/play_aware.py`, `aware_report.py`,
`aware.sbatch`) and no game of the new script.

## What is known already

- Under the rule, kills a game on the 35 maps (variation 6): thrifty script 9.23; Sol 11.57, Opus 10.66, Haiku 9.26,
  Luna 8.00, Sonnet 7.20, GLM 5.49. The thrifty script already takes every clear shot the hints show and goes to
  listed firing spots, for any kind of tank; it ends with 7.9 bullets unused and makes 0.42 kills a bullet.
- The replay: one bullet destroys an armor tank in 0-6% of replayed shots; a shown shot at an ordinary tank destroys
  it 56-87% of the time.
- Not known: what a script that holds its bullets for ordinary tanks scores. A risk seen in advance: armor tanks that
  are never shot stay on the field (at most four enemies are on it at once), so on maps with many of them the
  script may run out of targets or be destroyed by them.

## The scripts

- **thrifty** (the reference): rebuilt in the new tool from the same parts. Check before anything else: it must give
  the same 35 games as the original tool (3 of 3 on the laptop already).
- **aware** (the one proposed to the author, the primary): thrifty, and no bullet at an armor tank that needs more than
  one hit. Its clear shots and firing spots are left out of what the script reads, and an in-place shot another hint
  asks for at such a tank is held.
- **aware-last**: aware while any other enemy is on the field; when every enemy on the field is such an armor tank, it
  shoots them as thrifty does. Added because of the risk above.

## Two steps

1. **Practice games** (variations 1 to 3 of the 35 maps, which no model played; 105 games a script): all three
   scripts under the rule. Reported in full. Then, in a commit before step 2, what I expect of the test games.
2. **The test games** (the 35 maps, variation 6, the models' own games), played once: aware and aware-last, and
   thrifty again as the check. Reported: kills a game beside the thrifty script and each model, paired by map, 95%
   intervals with the 35 maps resampled (10,000 draws, seed 1); bullets unused, kills for each bullet fired, how the
   games end; and the same by the number of armor tanks on the map.

No variant is added after step 1 is seen. If both new scripts are worse than thrifty, that is the result.

## How the outcome will be read

- A new script well above thrifty and above every model: a short rule that uses the rule's logic beats all six
  models under it; the section then has a yardstick, and the models' shortfall against it is the measure of "not
  adapted".
- Above thrifty but not above Sol or Opus: the top two already capture most of what the rule-aware rule gives.
- No better than thrifty: holding bullets for ordinary tanks is not, by itself, good play under the rule; the
  replay's one-second view does not carry over to whole games, and the section stays without a ceiling.
- In every case it is a scripted yardstick, not the best possible play: no program searches for the best play under
  the rule.

## Step 1 done: the practice games, and what I expect of the test games (written 8:02 PM ET, before any test game)

Practice games (variations 1 to 3, 105 games a script; `results/2026-11-12-bullets-why/outputs/aware_practice.txt`):

| Script | Kills a game | Bullets unused | Kills a bullet fired | Ends: destroyed / eagle lost / out of bullets / won |
|---|---|---|---|---|
| thrifty | 8.43 | 9.9 | 0.42 | 46 / 24 / 33 / 2 |
| aware | 7.73 | 15.4 | 0.53 | 59 / 31 / 13 / 2 |
| aware-last | 8.16 | 12.5 | 0.47 | 57 / 26 / 20 / 2 |

- aware minus thrifty: -0.70 (-1.28 to -0.23), worse on 18 maps, better on 3. aware-last: -0.27 (-0.60 to +0.03).
- The thrifty script's 8.43 is the figure the earlier practice run gave, so the rebuilt script is the same script.
- 22 of the 35 maps have four or more armor tanks among their 20 enemies; only 2 have none.

**The rule the replay suggested does not make a better player.** Each bullet counts for more (0.53 against 0.42), but
the script leaves half its bullets unused and is destroyed more often: armor tanks it will not shoot stay on the field.

**Expected of the test games (variation 6):** aware below thrifty by about 0.3 to 1 kill a game; aware-last level
with thrifty or a little below; neither above Opus or Sol. The test games are played once, as planned, and reported
whatever they show. No variant is added.
