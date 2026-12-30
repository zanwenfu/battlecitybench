# T1, T2 and the planned nulls (Mon 7 Dec 2026, about 8:30 pm ET)

**What this is.** Three parts of the claims table for the evaluation paper (`docs/paper_plan.md`, sections 3 and 6, A1):
T1, how the top two's lead moves with the setup; T2, how many games each comparison needs; N, every planned test that
came out null or inconclusive, one line each, for the rule "half a sentence where it belongs, the details in an
appendix, never dropped".

**How it was made.** Free. No model, no game, no paid call. Numbers are read from the results folders named in each row.
Two small checks were run on the laptop (`nice -n 10 python3 -I`, under 2 s each), reading one saved file,
`results/2026-11-12-effort/outputs/reasoning_by_condition.jsonl` (one line a game):
- `t1_edge_check.py`: reproduces the T1 lead and adds a sign-flip test by map with Holm across the setups;
- `t2_solo_pairs.py`: games needed for each pair of solo agents.

Both scripts were first written in a session scratch folder. After the fresh-reader check (7 Dec, 8:50 pm ET), which
re-ran both and got every number below, they were copied into `tools/`, and their outputs are in
`outputs/t1_edge_check.txt` and `outputs/t2_solo_pairs.txt`.

**Labels** (as in the plan): planned, held out, replicated, exploratory, descriptive. "Computed here" means a new
number from this file; it is exploratory.

---

## T1. How the top two's lead moves with the setup

**The lead:** kills a game, the mean of Opus and Sol minus the mean of Sonnet, Haiku, Luna and GLM. Each setup is set
against the same models' base games on the same maps and variations. 95% intervals: the maps resampled with their
games, 10,000 draws, seed 1. Source: `results/2026-11-13-changes-table` (plan committed before the run, commit eb4a5de;
`research_notes/archive/changes_table_plan_2026-11-13.md`). Base row: `results/2026-11-12-numbers`.

| Setup | Games a model | Lead in the base games on the same maps | Lead under the setup | Change in the lead | p, sign-flip by map (computed here) | Holm over the 5 setups (computed here) |
|---|---|---|---|---|---|---|
| Base game, all games | 105 (35 maps x 3) | | **+5.60 (+4.65 to +6.59)** | | | |
| Hints off | 105 (GLM 36) | +5.29 (+4.20 to +6.33) | **+8.15 (+7.09 to +9.18)** | **+2.86 (+1.63 to +4.10)** | 0.00027 | **0.0011** |
| 30 bullets | 35 (variation 6) | +5.46 (+4.04 to +6.85) | +3.63 (+2.63 to +4.64) | -1.83 (-3.30 to -0.35) | 0.021 | 0.063 |
| Standing still costs a life | 12 (12 maps) | +5.17 (+3.21 to +7.23) | +3.31 (+1.58 to +4.96) | -1.85 (-3.31 to -0.52) | 0.037 (exact) | 0.074 |
| The same, count-only wording | 12 | +5.17 | +4.04 (+2.29 to +5.77) | -1.12 (-3.90 to +1.23) | 0.47 (exact) | 0.47 |
| Real time | 35 (variation 6) | +5.46 (+4.04 to +6.85) | **+1.23 (+0.11 to +2.44)** | **-4.23 (-6.13 to -2.33)** | 0.00017 | **0.00087** |
| Real time, low effort (Opus, Sol against Haiku, Luna; against medium effort) | 35 | +1.16 (-0.27 to +2.61) | +1.34 (+0.71 to +1.97) | +0.19 (-1.37 to +1.77) | 0.83 | (not in the five) |

- The base lead on the matched games differs from +5.60 because each setup uses a subset. With hints off, GLM has only
  36 games (12 maps), on which its base score is 9.92 kills, not its 8.67 over all 105.
- The scratch check reproduces every lead and change in the table to the second decimal, and the +5.60 base lead.
- p: two-sided sign-flip test with the map as the unit (each map's paired differences flip together for all models).
  Exact over all 4,096 sign patterns for the 12 standing-still maps; 200,000 random patterns (seed 1) for 35 maps.
- Three of Luna's real-time games ended before its first answer. They count as games with 0 kills, as in the source.

**What T1 supports, in plain words.**
- **The lead grows when the hints are taken away, and almost disappears when the game stops waiting.** Both changes are
  clear after a correction across the five setups.
- **Under the two new rules the lead is smaller, but not clearly.** The drops under 30 bullets and the standing-still
  rule are clear one at a time (intervals exclude zero; p 0.021 and 0.037), but not after Holm across the five setups
  (0.063 and 0.074). The count-only wording shows no clear drop. This fits the plan's choice to show the rule changes
  only as rows. The draft's line "shrinks by about a third under new rules" (draft VI.21) should not be a main-text
  verdict.
- **Real time is about the level of the scores, not the order** (plan S2). The lead's interval in real time just
  excludes zero (+0.11).

**Its label, and a risk.** The plan calls T1 "planned; both planned guesses were wrong (kept)". The plan fixed the
measure (the lead before and under each setup, and the difference) and two guesses about levels: G1, the lead stays
above zero under hints off, 30 bullets and both standing-still wordings, and its interval includes zero in real time;
G2, Opus and Sol each beat the players with no model under hints off and standing still. **It fixed no direction for
the change in the lead.** The paper defines "planned" as "the measure and its direction were written down before the
data were read". So "the lead grows with hints off" and "shrinks in real time" are planned measures with no planned
direction, and no correction across the setups was planned. Suggested label: "planned measure, direction not
predicted", with the corrected p above (`outputs/t1_edge_check.txt`). G1 failed only on its real-time part, by the letter
(+0.11 to +2.44 excludes zero). G2 failed only for Sol against the script that moves under standing still (+1.58,
-2.17 to +4.58).

---

## T2. How many games each comparison needs

**The rule used everywhere** (as in `results/2026-11-16-review2-checks` section 6 and `results/2026-11-18-review4-checks`):
80% power, two-sided 5%. The smallest detectable difference is 2.80 standard errors, the standard error read from a 95%
interval as its width / 3.92. Games needed for a difference d: games played x (detectable / d)^2. Rows marked
"computed here" apply this rule to the intervals named. All counts assume new maps behave like our 35. For tiny counts
(under about 10) the normal rule is rough; read them as "a handful".

| Comparison | What we played | Smallest difference our games detect | Games needed | Label | Source |
|---|---|---|---|---|---|
| **Solo kills, clear pairs** (17 of 21 pairs) | 105 games a model, paired by map and variation | 1.4 to 2.4 kills a game (1.7 to 2.4 for the pairs with Opus or Sol) | If the observed gaps are real: top two against the middle four (4.9 to 7.0 kills apart), 6 to 25 games a model (against Sonnet, Haiku and Luna, 4.9 to 5.5 apart, 11 to 25); GLM against Sonnet, Haiku, Luna (1.6 to 1.9 apart), about 80 to 120; any agent against Jev, 3 to 14 | computed here | `tools/t2_solo_pairs.py`, `outputs/t2_solo_pairs.txt` |
| **Solo kills, close pairs** (Opus-Sol +0.24, Sonnet-Haiku +0.10, Haiku-Luna +0.19, Sonnet-Luna +0.30) | 105 a model | 1.3 to 1.9 kills | If the observed gaps are real: about 2,300 to 16,500 games a model. The order of all seven holds in 20.5% of resamples. The solo screen at 105 games finds exactly these four pairs; at 35 games it adds 1 to 3 pairs with GLM | games needed computed here; 20.5% exploratory; the screen planned (H2 confirmed) | `outputs/t2_solo_pairs.txt`; `results/2026-11-08-review-followups`; `results/2026-11-15-games-planning` |
| **Head-to-head, clear pairs** (17) | 70 duels a pair (35 maps, both sides) | | On new maps, the median clear pair's two arenas agree on the leader 99.6% of the time at 10 games; on our maps split in two, every clear pair reaches 95% between 2 and 16 duels (1 to 8 maps; Sol over Jev at 1 map; the folder's README says 2 to 8 maps) | exploratory (new maps); planned (split) | `results/2026-11-16-review2-checks` s5; `results/2026-11-15-games-planning` (`outputs/games_planning.txt`) |
| **Head-to-head, close pairs** (4) | 70 a pair | | For two arenas to agree on the leader 95% of the time: Sol-Opus 50, Luna-Haiku 70, Luna-Sonnet 100, Sonnet-Haiku 300 games a pair. For an assumed true edge: 70% of games, about 24; 65%, 45; 60%, 110; 55%, 450 | exploratory | `results/2026-11-16-review2-checks` s5; `results/2026-11-18-review5-checks` |
| **Head-to-head, the order of all seven** | 34 duels a pair an arena | | Two arenas agree 59.4% at 34 a pair on our maps split in two (20.4% at 10); 49.6% at 34 on new maps; 96.5% at 300 | planned (split, H1 half confirmed); exploratory (new maps) | `results/2026-11-15-games-planning`; `results/2026-11-16-review2-checks` |
| **Team wins, any two teams** | 105 paired games | 12 to 18 points (35 games: 21 to 32; 210 games: 9 to 13) | A true gap of 5 points: 640 to 1,430 paired games; 10 points: 160 to 360; 15 points: 70 to 160 | exploratory (power calculation) | `results/2026-11-18-review5-checks` |
| **Team wins, our contrasts** | 105 each | 12.2 to 18.4 points | At the observed gap: joint minus separate search (+12.4), about 100; stronger separate minus joint at equal computation (+11.4), about 180; joint minus separate, both holding fire (+6.7), about 350; heeding scripts minus separate search (+14.3), about 160; one Haiku minus the Haiku pair (-1.0), about 23,000; Luna pair minus heeding scripts (+1.9), about 7,100. The joint team's +12.4, clear on 105 games, is clear in only 22% of 35-game draws | exploratory | `results/2026-11-18-review4-checks` s3; `results/2026-11-15-positive-control` |
| **Team ties, each by its own interval** | 105 each | Stronger search, joint minus separate: 0.0 (-10.5 to +10.5), detects 15.0 by the rule above (the folder states 15.5). Haiku pair minus heeding scripts: 0.0 (-11.4 to +10.5), 15.6. One Haiku minus the pair: -1.0 (-11.4 to +9.5), 14.9. Luna pair minus heeding scripts: +1.9 (-9.5 to +12.4), 15.6 | (no gap to aim at) | planned | `results/2026-11-16-strong-control`; `results/2026-11-15-haiku-team-power`; `results/2026-11-17-joint-control`; `results/2026-11-17-luna-teams-talk`; review2 and review4 checks |
| **Talk, wins** | 105 paired Haiku games: -5.7 points (-14.3 to +2.9) | 12.3 points (35 games: 28.6; Luna's 35 games: about 27, computed here) | About 490 games to detect the observed -5.7 | planned test; games needed exploratory | `results/2026-11-17-talk-replication`; `results/2026-11-18-review4-checks`; `results/2026-11-16-review2-checks` s6 |
| **Talk, standing still** (a measure of play) | Haiku: 70 new games, +18.9 (+16.6 to +21.1); 23 held-out maps, +14.3 (+9.7 to +19.0). Luna: 35 games, +4.1 (+2.0 to +6.2) | Haiku 3.2 points at 70 games; Luna 3.0 at 35 | At the observed effect: Haiku about 2 to 5 games, Luna about 19. The same team played twice differs by +3.0 (-0.4 to +6.4) | computed here from planned, held-out and replicated results | `results/2026-11-17-talk-replication`; `results/2026-11-14-talk-test`; `results/2026-11-17-luna-teams-talk`; `results/2026-11-16-review2-checks` s3 |
| **Talk, re-asked moments** | 385 saved moments | 4.1 to 5.0 points of standing still (words against silence; against another game's words) | | exploratory | `results/2026-11-16-review2-checks` s6 |
| **Standing-still rule, one model's kills** | 12 games a model | About 2.7 to 5.1 kills a game per model; the lead's change about 2.0 kills | | computed here from the T1 source's intervals | `results/2026-11-13-changes-table` |
| **The variant built to reward coordination** (a difference of two differences) | 105 games: +12.4 (-1.9 to +26.7) | About 20 points | About 280 games to detect the observed +12.4 | computed here | `results/2026-11-18-coordination-control` |
| **Outside reference: 9 games an arm** (BattleAgentBench's count, if it used its stated runs) | Our games resampled | | Two identical arms of our game on the same maps (as in BattleAgentBench, which plays the same stages in both arms) differ in team kills by 7% or more in 38% of draws; on different maps, in 61% | exploratory | `results/2026-11-16-realistic-chance` |

**What T2 says, in plain words.**
- **Clear differences need few games; close ones need many more than benchmarks usually play.** A solo gap of about 5
  kills shows in 11 to 25 games a model. A head-to-head gap between close agents needs 50 to 300 games a pair. A
  10-point gap in team wins needs 160 to 360 paired games, and talk's effect on wins would need about 490.
- **Measures of play need far fewer games than wins.** The talk effect on standing still shows in a handful of Haiku
  games and about 19 Luna games, against about 490 games for wins.
- **Still missing:** the outside rows from the audit of published game papers (A5) and the public Hanabi and MindGames
  logs (A6).

---

## N. Planned tests that came out null or inconclusive

**What counts.** A test fixed before its data were read (planned, or held out) whose result shows no clear effect:
its 95% interval includes zero, or, for a range or a margin, the interval is not inside it ("inconclusive", the
submitted paper's rule), or it is clear on its own but not after Holm across the 42 planned tests. Each line gives the
test, the number, the folder, and where the half sentence goes (plan section 5). Predicted nulls that held are listed
too, marked "null as predicted": they are claims, not nulls at risk of being dropped.

**S1, solo score**
- Hints off, Luna's loss (Q1, Holm over 7): -0.94 kills (-2.30 to +0.40), not clear. S1. `results/2026-11-08-final-runs`.
- Hints off, Opus and Sol keep their kills: -0.35 (-1.34 to +0.69) and -0.29 (-1.48 to +0.93); null as predicted (part of the passed group test). S1. `results/2026-11-08-final-runs`.
- Hints off, first planned test (Holm over 8, Haiku and Luna): only Haiku's base losses stay clear; Haiku's kills -2.08 (Holm 0.059) and every Luna measure (kills Holm 0.749) do not. Superseded in part by final-runs. S1. `results/2026-11-04-hints-off`.
- Bullets cut beyond chance (B3): +4.05 (-0.40 to +8.36), failed. T1 appendix (the plan lists this folder under S1). `results/2026-11-08-final-runs`.
- Fire less on the 23 fresh maps (B4, Holm over 18): Haiku -6.2 and Luna -9.7 not after Holm (0.16, 0.09); Jev +2.1, not clear. T1 appendix (folder under S1). `results/2026-11-08-final-runs`.
- Board reading (R1): GLM's and Jev's driving answers not clearly above chance (56% and 58%, chance 50%). S1 appendix. `results/2026-11-08-final-runs`.
- The top two's habits built into the script: shooting ahead +0.17 kills (-0.65 to +0.98), under the 1-kill bar fixed first. S1 appendix. `results/2026-11-12-script-ladder`.
- More reasoning for Haiku (high against medium effort, 32 games): other kills +0.25 (-0.31 to +0.84), shooting ahead +1.7 points (-0.0 to +3.5). S1 appendix. `results/2026-11-12-effort`.
- Effort confirmation on maps 1-4 (high against medium; Haiku +0.88 kills, Sonnet +1.41): inconclusive by design, since 4 maps cannot give p below 0.125. M appendix. `results/2026-11-01` (tests in `results/2026-11-04-statistics`).
- Prompt v1.3a against v1.2 (24 Haiku games, a small regression check): 11 against 9 wins, +0.083 (-0.133 to +0.350), p 0.73. M appendix. `results/2026-11-02`.
- A stronger hint-following script: +0.29 kills over the careful one (-0.86 to +1.37); the middle three are below it (-0.81, -0.91, -1.10) but no 95% interval excludes zero (H1, H2). S1. `results/2026-11-14-stronger-script`.
- The middle three within 1 kill of the script (equivalence, A1): not shown for any (smallest margins 1.43, 1.59, 1.90), as predicted. S1. `results/2026-11-14-model-vs-script`.
- Departures from the script cost lives (B4): not for Sonnet (+0.22, -0.10 to +0.50) or Haiku (+0.04). S1. `results/2026-11-14-model-vs-script`.
- Misread facts go with more lost tanks (Q3): no link (-6.2 to +4.0). S1 appendix. `results/2026-11-14-misreads`.
- Free-for-all, shots at an empty line (P4, held out): +8.8 points (-1.0 to +21.1), not met. S1. `results/2026-11-12-heldout`.

**S2, real time**
- Removing the advice against standing still and blind firing: +0.16 kills (-0.83 to +1.10), p 0.78. S2 appendix. `results/2026-11-06-advice-test`.
- Jev in real time (the planned family of 7): +0.03 kills (-1.40 to +1.46); it answers in 0.2 s. S2. `results/2026-11-02-jev`, `results/2026-11-02-realtime`, `results/2026-11-04-statistics` (outputs/report.md; the changes table gives -1.37 from another resample).
- Each model against the hint follower at the fixed delay nearest its own (no script was played on a model's own delays): none clearly above (Opus +0.54, -1.69 to +2.77; Sonnet +1.00, -0.29 to +2.26; Luna -1.54, -3.40 to +0.46). S2. `results/2026-11-13-changes-table`.

**T1, the lead with the setup**
- Count-only standing-still wording, change in the lead: -1.12 (-3.90 to +1.23). T1. `results/2026-11-13-changes-table`.
- Low effort in real time, change in the lead: +0.19 (-1.37 to +1.77). T1. `results/2026-11-13-changes-table`.
- G2, Sol against the script that moves, standing still: +1.58 (-2.17 to +4.58); count-only +2.67 (+0.00 to +5.25). T1. `results/2026-11-13-changes-table`.
- Standing still, every model's kills under the rule: each change's interval includes zero (Opus -1.17, -3.00 to +0.83 ... GLM +2.58, -0.08 to +6.00); null as read ("adapts fully"). T1 appendix. `results/2026-11-13-changes-table`.
- 30 bullets against the one-rule thrifty script: Opus +1.43 (-0.29 to +3.11), Haiku +0.03 (-1.54 to +1.46) (G4). T1 appendix. `results/2026-11-12-bullets-why`.

**S3, head-to-head**
- Eagle hints in duels, all 35 maps: no net effect, p 0.38 (the 8-map reversal did not generalize). S3. `results/2026-11-04-duel-35-maps`.
- Duel winners depart from the hints (G1-G3 wrong): within each player, departing changes the win share by -6 to +5 points. S3 appendix. `results/2026-11-13-duel-hints`.
- Sol over Opus: raw p 0.014, planned Holm over its 10 pairs 0.029, but Holm across the 42 tests 0.385. S3. `results/2026-11-04-duel-35-maps`, `results/2026-11-04-statistics`, `results/2026-11-16-review2-checks`.
- Free-for-all pairs (planned Holm over 21, applied to the first 12 games): 17 of 21 pairs not clear. S3 appendix. `results/2026-11-06-new-rules`, `results/2026-11-08-review-followups`.
- One against two (S1, S2 both wrong): Sol loses lives 2.2 times (0.9 to 9.8) and 2.0 times (0.9 to 4.8) as fast against two; both intervals include 1. Half a line only. `results/2026-11-12-group-games`.
- Planning duels with solo scores (H4): the two allocation rules swap places across budgets; not confirmed. T2. `results/2026-11-15-games-planning`.

**S4, team wins**
- Joint search beats separate search: +12.4 points (+3.8 to +21.0), p 0.018, Holm across 42 0.458. S4. `results/2026-11-15-positive-control`.
- Stronger search, joint against separate (PS2): 0.0 (-10.5 to +10.5); null as predicted. PS3 base losses -5.7 (-15.2 to +1.9) and PS4 net benefit +0.16 (-0.04 to +0.35) also null as predicted. S4. `results/2026-11-16-strong-control`.
- Haiku pair against the heeding scripts (PH1): 0.0 (-11.4 to +10.5); null as predicted. S4. `results/2026-11-15-haiku-team-power`.
- Haiku pair loses its base clearly less (PH5): 15 against 17, -1.9 (-11.4 to +5.7); not clear. S4. `results/2026-11-15-haiku-team-power`.
- Same target, Haiku against heeding (PA3): +0.8 (-1.3 to +2.9); null as predicted. Talk against no talk on same target (PA4): -1.6 (-5.6 to +2.2); null as predicted. S4. `results/2026-11-16-realistic-chance`.
- Haiku's team gain against the game AI pair's (T4): +2.09 kills (-0.51 to +4.54); null as predicted. S4. `results/2026-11-14-team-fixes`.
- Haiku's team gain against the heeding team's (PA1): +0.51 kills (-2.34 to +3.40); null as predicted. Guard and hunt against the heeding team (PB3): no rule clearly better on wins, time to clear or kills by 45 s. S4 appendix. `results/2026-11-15-team-control`.
- Guard and hunt, base losses (P8, exact paired test): p 0.18; null as predicted. S4 appendix (the plan lists this folder under S3). `results/2026-11-15-review-checks`.
- Hold fire, joint against separate (PH1): +6.7 (-1.9 to +15.2), p 0.23; inconclusive. S4. `results/2026-11-17-holdfire-control`.
- Hold fire, separate against the original (PH2): +2.9 (-6.7 to +13.3), p 0.71; inconclusive. S4. `results/2026-11-17-holdfire-control`.
- Hold fire, the joint team's hits on its teammate below 1 a game (PH3): 0.98 (0.73 to 1.23); inconclusive (re-judged in review4-checks; the folder's README corrected 7 Dec). S4. `results/2026-11-17-holdfire-control`, `results/2026-11-18-review4-checks`.
- One Haiku for both tanks, wins (PJ1): -1.0 (-11.4 to +9.5); inconclusive. S4. `results/2026-11-17-joint-control`.
- Luna pair against the heeding scripts, wins (PL1): +1.9 (-9.5 to +12.4), p 0.87; inconclusive. Team kills (PL2): -0.28 (-1.31 to +0.73); null as predicted. S4. `results/2026-11-17-luna-teams-talk`.

**P, the variant built to reward coordination**
- CC2, the joint team's gain under the armor rule minus in the base game: +12.4 (-1.9 to +26.7), p 0.13; inconclusive. P appendix and one sentence in S4. `results/2026-11-18-coordination-control`.
- CC1, joint minus stronger separate under the rule: -4.8 (-14.3 to +4.8), p 0.45; inconclusive. Same place. `results/2026-11-18-coordination-control`.
- Secondary, joint minus separate under the rule, minus in the base game: +5.7 (-3.8 to +16.2); inconclusive. Same place. `results/2026-11-18-coordination-control`.

**S5, talk**
- Talk wins, 105 games (two-sided): -5.7 (-14.3 to +2.9), p 0.29. On the first 35 games: 16 against 19, -8.6, p 0.58. S5. `results/2026-11-17-talk-replication`, `results/2026-11-14-talk-test`.
- Talk lowers the same-target share by 3 points or more (P1): -2.3 (-7.7 to +2.8); not confirmed. Team kills (P2): -0.40 (-1.54 to +0.80); null as predicted. S5. `results/2026-11-14-talk-test`.
- Held-out E2, gap between the two tanks in standing still: -0.3 (-5.6 to +5.2); not confirmed. Held-out E4, a tank goes for an enemy its teammate claimed: -1.0 (-7.8 to +6.2); not confirmed. S5. `results/2026-11-14-talk-test`.
- Talk from the first turn, first seed: +8.6, p 0.031, Holm 0.69. Replicated on 70 new games (PR3): +2.1 (-4.3 to +9.3); failed. S5. `results/2026-11-14-talk-test`, `results/2026-11-17-talk-replication`.
- Nearer the eagle, held-out maps: 1.6 cells, p 0.014, Holm 0.38 (it replicated on 70 new games, Holm 0.001). S5. `results/2026-11-14-talk-test`.
- Acting on read requests (LP1, LP2): after a read hold request, standing still -2.7 points (-6.9 to +1.3), no more than the placebo. S5 appendix. `results/2026-11-15-listening-check`.
- Re-ask, words as played against own (A-B, PT2): -0.3 (-3.1 to +2.6); null as predicted. S5. `results/2026-11-16-talk-probes`.
- Re-ask, words as played against another game's (A-C, PT4): +2.1 (-1.3 to +5.7); inconclusive. S5. `results/2026-11-16-talk-probes`.
- Re-ask, empty channel against no channel (F-D, PF1): +4.7 (+1.3 to +8.3), p 0.021, Holm 0.53. S5. `results/2026-11-16-listening-probes`.
- Re-ask, own lines against the teammate's lines (H-G, PG1): +1.0 (-2.1 to +4.2); failed (a gain was predicted). S5. `results/2026-11-17-authorship-probes`.
- Re-ask, as played against own lines (A-H, PG4): +2.1 (-1.3 to +5.5); inconclusive in the paper (the folder says held). S5. `results/2026-11-17-authorship-probes`.
- Re-ask, the tank's own lines alone (H-F): +5.5, p 0.0058, Holm 0.17; the teammate's lines alone (G-F): +4.4, p 0.032, Holm 0.69 (its prediction of no difference was contradicted). S5. `results/2026-11-17-authorship-probes`.
- Re-ask, content-free text against the empty channel (N-F, PC1): -0.3 (-3.6 to +2.9); failed. S5. `results/2026-11-17-content-probes`.
- Re-ask, holding language (A-S, PC3): +3.6 (+0.8 to +6.5), p 0.021, Holm 0.53. Haiku's words against Luna's (C-L, PC4): 0.0 (-2.3 to +2.6); null as predicted. S5. `results/2026-11-17-content-probes`.
- Luna talk wins (PL4, two-sided, 35 games): +2.9 (-14.3 to +22.9), p 1. S5. `results/2026-11-17-luna-teams-talk`.
- Luna re-ask: as played against the empty channel (A-F): +2.3 (-0.3 to +5.2); own against the teammate's lines (H-G): -2.6 (-5.2 to 0.0); both inconclusive. As played against no channel (A-D): +3.9, Holm 0.53. S5. `results/2026-11-17-luna-teams-talk`.

**Checks of the method that came out null, as hoped** (M or the appendix)
- One-answer swap test, bias toward the original winner (S1): +3.2 points (-4.1 to +10.2). S3 appendix. `results/2026-11-13-swap-check`.
- API against the command-line route, same play (P1): +2.8 (-0.3 to +5.9). S4 (the plan lists this folder under S3). `results/2026-11-15-review-checks`.
- The same Haiku team played twice: team kills +0.23 (-1.23 to +1.63); standing still +3.0 (-0.4 to +6.4) (R2). T2. `results/2026-11-16-polish`, `results/2026-11-16-review2-checks`.
- Without the tuning maps 1-4, every headline number stays inside its interval (QC3). M. `results/2026-11-16-quick-checks`.

---

## Problems found while building these (to fix before quoting)

1. **T1's label.** No direction for the change in the lead was planned, and no correction across setups. After Holm
   across the five setups, only hints off and real time stay clear. Do not state "shrinks under new rules" as a verdict.
2. **A stale row in review2-checks section 6.** It gives the stronger-search tie as "rules out beyond -11.4 and +10.5";
   `results/2026-11-16-strong-control` gives -10.5 to +10.5 (detectable 15.5 there; 15.0 by this file's rule). Its
   talk-wins row (detectable 28.6) is the 35-game value; over 105 games it is 12.3 (`results/2026-11-18-review4-checks`).
3. **Two intervals for one held-out number.** Talk's standing-still gap on maps 13-35 is +14.3 (+9.7 to +19.0) in
   `results/2026-11-14-talk-test` and +14.3 (+9.5 to +19.0) in `results/2026-11-15-review-checks` and review4-checks
   (talk 61.2% against 46.9% there, so probably another averaging). Pick one definition before quoting.
4. **A prediction judged two ways.** PG4 (A-H) is "held" in `results/2026-11-17-authorship-probes` and "inconclusive" in
   the submitted paper's re-judging (the interval's top, +5.5, is outside the 4-point margin). Use the paper's rule.
5. **Numbers computed here are now saved as tools** (fixed after the fresh-reader check): the T1 p values and Holm
   (`tools/t1_edge_check.py`) and the solo games needed (`tools/t2_solo_pairs.py`), with their outputs in `outputs/`.
   The other T2 rows marked "computed here" apply the stated rule by hand to the intervals named in each row.
