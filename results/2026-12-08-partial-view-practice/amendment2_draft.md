## Amendment 2 (Tue 8 Dec 2026: the practice results, R frozen at 8, and the author's yes of about 1:25 am; written about 1:50 am, before any test game)

Written about 1:50 am ET. It records the practice step of section 2 (steps 2-6), freezes R (step 7), and records the
author's decision. By then no test game (variations 14-16) and no A3b game (17-19) had been played, and no model had been
called. **No pre-registered text above is changed.** The practice report is
`results/2026-12-08-partial-view-practice/README.md`.

**Where and how the games were played.** Section 9 planned the Duke cluster. Its queue was full, so by the author's yes of
about 12:20 am ET on 8 Dec the practice games ran on the laptop, and the test games will run there too: one process at
`nice -n 10`, the load and the memory checked before each batch, each batch under 2 minutes. The practice games ran from
about 12:42 to 1:01 am ET, in 34 batches of at most 35 games (each under 16 s): the share and share-nothing teams at
R = 4, 6, 8 and 10 (840 games), the full-view share team (105), the heeding scripts with the switch off (105) and, at
the chosen R, the scrambled team (105). They used maps 1-35 x practice variations 1-3 and the settings of section 6. The
SHA-256 of the 33 files that played or scored the games (the engine bundle, the Python package and the registered
tools) was the same before the first game and after the last. All 1,155 games ended as won, eagle or dead. A second
agent, started during an account switch, played the three scrambled batches a second time. Its games were identical,
game by game, and one copy is kept.

**Games on the practice variations outside this step.** Section 2, step 2, says that no partial-view game had used
variations 1-3. Before the practice step, the dry run of 7 Dec (about 11:14 pm ET, in scratch) did play 12 partial-view
games on them (map 1 at variations 1 and 2, map 17 at variation 3; R = 6 and the full view), and its play tool printed
their wins. At 1:07 am on 8 Dec, after every practice game, 15 share-nothing games at R = 6 (maps 1-5 x variations
1-3) were played again in scratch, outside the batch log; their results equal the practice games' results. None of these
games feeds any rule, and none used variations 14-19.

**1. The window size: R = 8** (section 2, steps 3-5).

| R | Rule (a): a tank sees all enemies on the field | Rule (b): share / share-nothing wins of 105 | Share minus share nothing (points) | Eligible |
|---|---|---|---|---|
| 4 | 0.9% of 13,410 turns | 12 / 13 | -1.0 | yes |
| 6 | 3.5% of 13,856 | 31 / 34 | -2.9 | yes |
| 8 | 10.6% of 13,699 | 47 / 44 | +2.9 | yes |
| 10 | 20.005% of 14,741 (the bound is 20%) | 46 / 57 | -10.5 | no |

The best eligible difference is +2.9 points, at R = 8. No other eligible size lies within 2 points of it, so R = 8.
R = 10 misses rule (a) by one turn: 2,949 turns, when at most 2,948 are allowed. Had it been eligible, the choice would
be the same. **R is frozen at 8** (a window 18 cells wide): `VIEW_CELLS = 8` in `prompt.py`, committed with this
amendment.

**2. Test 28 on the practice seeds: holds.** The full-view share games equal the heeding scripts with the switch off,
action for action, on all 105 practice pairs.

**3. The scrambled messages: the first rule stands** (10 turns later, letters moved one place on; section 5). On the
105 practice games at R = 8:
- (i) 3.2% of the acted-on sightings had a real enemy within 1.0 cell (111 of 3,502; bound 10%).
- (ii) 0.2% of the sightings were within 1.0 cell of the enemy with that letter (44 of 19,500; bound 10%).
- (iii) The scrambled team acted on a sighting in 14.2% of its answers, and the share team in 13.3%: a ratio of 1.07
  (bounds 0.5 to 2). The tool counts answers, one per tank per turn. Counted by team turns (a turn counts if either
  tank acts on a sighting), the rates are 24.6% and 25.5%, a ratio of 0.96. Both counts pass.
- All three checks hold, so the fallback rule was not played.
- The donor game had ended by turn t + 10, so the message was "", on 2,214 of the 12,312 scrambled turns (18%), in 69
  of the 105 games.
- Beside the checks: the share team's own rates for (i) and (ii) were 100%, and PX - PN on practice was -1.9 points
  (-13.3 to +8.6).
- For the test, the scrambled team uses this rule with the practice donors of section 5.
- **The unit of M2 and check (iii) on the test:** answers (one per tank per turn), as the registered tool
  `pv_report.py` counts them. The count by team turns is reported beside it, as on practice.

**4. The gate's thresholds** (section 8), fixed now for the one comparison after the test.
- SE_S = 4.79 points (PS - PN, 105 practice pairs at R = 8). SE_H = 4.40 points (Haiku talk minus silent, S5's 105
  pairs; -5.7 points, -14.3 to +2.9, as published). k = 3.34.
- **MDE_105 = 3.34 x sqrt(4.79^2 + 4.40^2) = 21.7 points.**
- The square-root-of-2 check: on the Haiku pairs, the spread with one, two and three variations a map is 9.59, 6.06 and
  4.40 points, so doubling the games cuts it by 1.58, more than sqrt(2). **MDE_210 = 21.7 / sqrt(2) = 15.4 points.**

**5. The power statement** (section 2, step 6).
- At R = 8 the practice values are P1 +2.9, P2a +4.8 and P2b -3.3 points, with standard errors 4.79, 6.37 and 5.45.
- The best of four sizes was picked, so the expected test gain is the practice gain minus one standard error:
  **P1 -1.9 points.**
- With 105 pairs at this spread, a true gain of 13.4 points is detected with 80% power (15.5 at Holm's strictest step).
- Simulated for the test, no game played (normal approximation with the practice covariance, 20,000 draws, Holm over
  the family, M1-M3 assumed to hold): P1 holds with a chance of 0.3%; P1 and P2a, 0.1%; the gate passes at 105 games
  a view, 0%; only at 210, 0.01%.
- **So the chance that P1, P2a and the gate pass is very low.** This was told to the author before any test game
  (item 7 below).

**6. Exploratory, outside this design.** A "full-use" reader, which also aims at and sidesteps the enemies its teammate
reports, was tried on practice games only (945 games, 1:13 to 1:32 am ET, after every result above). It gained nothing
(share minus share nothing at R = 8: 0.0 points; chance that P1 holds, 0.035%), so it is not tested. Its record is
`results/2026-12-08-partial-view-practice/exploratory/`; nothing above uses it.

**7. The author's decision** (section 2, step 7).
- At about 1:10 am ET on Tue 8 Dec 2026, Claude sent the author two pictures of each tank's window
  (`results/2026-12-08-partial-view-practice/pictures/windows_by_size.png`, one moment at R = 4, 6, 8 and 10, and
  `window_chosen.png`, the same moment at R = 8) and the power statement: P1 about +3 points on practice, a chance of
  about 0.3% that P1 holds, and about 0% that the gate passes. Claude asked two things: (1) run the registered test at
  R = 8 as written, on variations 14-16; (2) take the full-use reader forward as a separate design.
- At about 1:25 am ET the author replied: "yes to both".
- (1) stands: the test is played as registered, at R = 8, on the laptop. (2) is not taken further: the practice games of
  item 6 showed that the full-use reader gains nothing, so it is not tested. Claude tells the author before any test game.
- The order differs from step 7, which puts this commit before the author's yes. Here the author saw R and the pictures
  first. R and every result of step 6 (items 1-5) were in the registered tools' saved outputs before the author was shown
  anything (the last at about 1:08 am ET), and none has changed since. The team-turn rates and the empty donor messages
  of item 3 were counted later from the same games, and item 6 came later; none of them feeds a rule. This amendment is
  committed before any test game.
- The pictures come from a separate drawing tool (the engine's replayed state drawn with matplotlib), not from the
  replay viewer that step 7 names. The larger picture's caption says that the terrain, the eagle and the teammate's
  tank are always visible; the teammate's tank was already the author's decision (Amendment 1). The white dot near the
  top is P2's bullet, which the pictures do not label.

**Unchanged.** The test (section 6: 8 arms x 105 games on variations 14-16, variation 14 first), the predictions, the
family and the meanings fixed in section 8, and the readings of a P1 failure. The results at all four sizes go to the
appendix (section 2, step 7).
