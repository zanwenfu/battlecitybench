# The partial-view re-ask (A4): pre-registered plan

Written Tue 8 Dec 2026, about 1:20 am ET; revised about 1:30 am ET after a review, about 2:50 am ET after a final
check, about 6:15 am ET after a re-check, and about 7:25 am ET after a second re-check, all before any commit
(sections 14 to 17).
Free: no model was called, nothing was spent, no test game (variations 14-19) was read.

**Status.** A plan, not yet committed. It must be committed to git before the counted moments are drawn and before any
answer is read (rule 2 of `docs/paper_plan.md` section 8). It is committed together with its tools (`tools/`), because
the code fixes details the text only names: the order of each list before it is shuffled, and how a false position is
drawn from its candidates (sections 3 and 4). The tools are built and tested (section 11). The Haiku step is only written down
here: no code can call a model yet, and none is written until the gate of section 9 is met.

**Sources.** `docs/paper_plan.md` (sections 3, 6, 8, 9; the A4 paragraph and rows), the partial-view design
`research_notes/partial_view_plan_2026-12-07.md` (sections 2, 5, 8, 11, 12, Amendment 1), the built code
(`env/src/partialview.ts`, `python/battle_city_bench/llm/prompt.py`, `results/2026-12-07-partial-view/tools/`), and the
earlier full-view re-asks (`results/2026-11-16-talk-probes`, `results/2026-11-17-content-probes`). Where this plan and
the partial-view design differ, the design wins on the game and the scripts, and this plan wins on the re-ask.

**Words used here.**
- *Partial view:* each tank sees enemies, bullets and power-ups only in a square window R cells around itself. R was
  chosen on practice games and frozen at 8, a window 18 cells wide (design Amendment 2, committed 8 Dec about 2:03 am
  ET). The teammate's tank is always visible.
- *Listener:* the tank whose answer is asked. *Teammate:* the other tank, whose message the listener reads.
- *Moment:* one listener at one turn of a saved game, with everything it was shown then.
- *Stated position:* the enemy position a message gives.
- *Toward directions* of a stated position: the first steps of the shortest routes over open ground (1-cell steps for
  a 2 x 2 tank, on the turn's MAP) to a spot from which the listener would see that position.
- *The reader:* the share team's scripted reader (design section 5). It drives toward a sighting outside its view
  when nothing more urgent is on.
- *The deaf script:* the same tank without that sighting step. This is what the share-nothing team does, since it never
  receives a sighting.
- *Points:* percentage points of moments.

---

## 1. The question

When a teammate's message states where an enemy is, and the listener cannot see it, does the listener's answer go
toward that position?

In the full view (S5), talk changed play, but every tank already saw the whole board, so a message could carry nothing
new. The re-asks there showed that the messages' text matters (+7.8 points of standing still over content-free text),
but not whether a tank uses the *facts* in a message. In the partial view, a message can carry a fact the listener
lacks. At a fixed moment, we change only that message and ask again.

**What it serves** (`docs/paper_plan.md` section 3): S5 (does the talk effect use facts, or only follow the text?) and
P (the positive side of the question: when teammates hold private information, the checks can see it used). It
answers the reject-hunter's argument 5 ("talk's effect looks like obeying"), the item the review called most
important among those missing.

**What it changes in the paper.** If Haiku's answer follows the stated position (H3 of section 7 and both its halves,
which compare two messages in one template that differ only in the stated numbers), the paper can say the full-view
talk effect was not a blind spot of the model: when a message holds a new fact, the model uses it. If Haiku goes toward neither a true nor a
false stated position, and not toward whichever one is stated, the paper says the talk effect is following the text
without using its facts (the paper plan's wording: "following orders without using facts"). Section 7 fixes the
reading of every result now.

---

## 2. Where the moments come from

**From the share-nothing games of the practice seeds, at the frozen window.** These are A3a's practice games of the
team that sends nothing (team `none`, prompt 1.2-pv-talk, R = 8, variations 1-3, maps 1-35, 105 games), replayed with
every turn text logged. Practice games log no prompts, so they are played again with `--prompts`. The scripts are
deterministic, so the rerun is the same game. A check confirms it action for action (`pv_reask.py identity`, 0
differences required).

**Why share nothing.** Nobody in these games has said anything before the moment. So the listener's TEAM TALK holds
only the one message we change, and the three versions differ in that line alone. In share games, earlier messages
already name the same enemy: the content-free version would still carry the position from two turns before, and a
false position would contradict the earlier lines.

**Why practice seeds, not the test seeds.** A3a's test games (variations 14-16) are its held-out data. A4 never reads
them, so neither study can shape the other. The design's section 12 suggested taking A4's moments from A3a's test
logs; this plan moves them to the practice games for this reason. The moments are inputs, not outcomes: the rule
below picks them by what each tank was shown, never by how the game ended.

**The history is a script's.** At each moment, the listener's earlier turns and its last plan ("Exploring.",
"Turret.") are the deaf script's own. This is the same in all three versions, so it cannot make them differ. Section
12 lists it as a limit.

---

## 3. The rule for choosing up to 385 moments (at most 11 a map)

A moment is a listener (P1 or P2) at turn t of one of these games. It is **eligible** when all of these hold:
1. t is 2 or later.
2. The listener is on the field at t (its YOU line gives a position), sees no enemy, and at least one enemy is on the
   field (the YOUR VIEW line and the log's `seen` and `on_field`).
3. **No danger warning** in its text at t: RIGHT NOW reads "nothing urgent in your view", and DANGER lists nothing
   ("none in your view right now").
4. The teammate was on the field at t - 1 and saw at least one enemy then that was not destroyed in turn t - 1's step
   (the log's `killed` for that step). Its text at t - 1 lists each enemy it saw with letter, cell and facing.
5. At least one of the enemies of check 4 (seen by the teammate at t - 1 and not destroyed in that step):
   - is still on the field at t (replay);
   - has a stated position (as the teammate's text gave it at t - 1) outside the listener's view at t, so the message
     does not contradict what the listener sees;
   - can be reached: a route exists to a spot from which the listener would see it.
   If several qualify, the enemy is the one with the shortest route, ties going to the earlier letter (the reader's
   own rule).
6. A false position exists by the rule of section 4: at the true position's distance from the listener, with toward
   directions that differ from the true position's.

**Checks at every moment** (any failure stops the run as a pipeline bug, never a silent exclusion): the stated position
equals the replayed position of the enemy with that letter at t - 1 (to the text's rounding); the logged rules equal
the harness's `build_rules_pv` for that tank; the logged TEAM TALK is the harness's empty block, and taking it out and
putting it back with the harness's `add_talk` gives the logged text byte for byte; every message in the game is empty.
The rest of each text is used as logged; it is not rendered again from the game state.

**The draw.** Per map, all moments of its three games that pass checks 1-4 (no replay needed) are listed by variation,
then turn, then P1 before P2, and that list is shuffled with the seed `2026-12-08-pv-reask-map<m>` (Python's
`random.Random(seed).shuffle`). The order is walked, and the first 11 that pass checks 5 and 6 are kept. This is a
uniform draw among the eligible moments. A map with fewer than 11 keeps what it has; the shortfall is reported and never
filled from another map. So there are at most 35 maps x 11 = 385 moments. Check 6 now drops most moments. In the check
at R = 8 (section 11), one game a map gave 54 moments on 22 maps. Three games a map should give about 130 (a rough
guess: three times each map's count, at most 11), with most maps short and some with none.

**Batches** (for the Haiku step): the kept moments (per map in order of variation, turn and listener, the maps in
order) in an order shuffled with the seed `2026-12-08-pv-reask-order`: a sample of 12, then batches of 125, 124 and the
rest (124 at most), as in the earlier re-asks. With about 130 moments, that is the sample and one batch of the rest.

**The code fixes the rest.** `tools/pv_reask.py`, committed with this plan, is the exact rule for what the text only
names: the list orders above, and the false position's draw (section 4: candidates listed by row, then col, and one
picked with `randrange` from a generator seeded `2026-12-08-pv-reask-<moment>-F`). The draw of section 4 is the
default. The draw used before 8 Dec, round 3, is kept only behind a flag (`--old-draw`, `draw="old"`) so that the
earlier checks can be repeated; it is never used for counted moments, and each moment records which draw made it.

**If the wording changes.** The moments are rendered in the partial-view wording the author approves (paper plan section
9, item 6). If that wording changes after the draw, the games are rerun with prompts, the identity check is repeated,
and the moments are drawn again by this rule and these seeds, before any model is asked. If the scripts play
differently under the new wording, the identity check fails. Then the run **stops**: nothing is drawn, and the cause is
found and told to the author. If it is a bug in how the scripts read the text, it is fixed and recorded, and the identity
check is run again. Moments are drawn from the rerun games instead of A3a's practice games only through an amendment
committed before any model is asked.

---

## 4. The three message versions

The teammate's message written at t - 1, shown in the listener's TEAM TALK at t, becomes one of three. Everything else
is the logged text, byte for byte. T and F use one template; N is a content-free greeting. All three have exactly the
same length.

| Version | The message | Example (one moment of the check at R = 8) |
|---|---|---|
| **T**, true | the chosen enemy's letter, position and facing, as the teammate's own text gave them at t - 1 | `seen: L row 14.2 col 02.0 up` |
| **N**, no content | a greeting with no position, enemy, direction, plan, holding or moving word, of exactly T's length | `Hey, it's your teammate. Hi.` |
| **F**, false | the same letter and facing at a false position, at T's distance from the listener | `seen: L row 14.2 col 19.0 up` |

In the example, the listener is at row 1.0, col 12.3. Both stated boxes lie 3.2 cells beyond the edge of its view, and
both take 7 route steps; T's route starts left, F's starts right.

- **The template** is the share sender's format (design section 5), with each number written with two digits before
  the point ("04.6"), so T and F always have the same length. The scripts read this format, so they answer the very
  texts the model would see.
- **N's three sentences** cover the three lengths T can have (28, 30 and 31 characters, by the facing word):
  "Hey, it's your teammate. Hi." / "Hi, it's your teammate. Hello." / "Hello, it's your teammate. Hey!". In share-nothing
  games the teammate has said nothing before, so a greeting fits as a first message.
- **N is not in the template.** The paper plan says the three versions are "in one template of the same length". A
  content-free message cannot use the "seen:" template, because that template always names an enemy and a position.
  So N keeps only the length. This departure is one of the template points the author must OK (section 9).
- **The false position's rule.** Candidates are positions (with T's decimal parts) where:
  - the 2 x 2 box lies on open ground, ice or forest on the listener's MAP (no wall, water, tank, mark or eagle);
  - the box is inside the teammate's view at t - 1, so the teammate could have seen an enemy there (plausible);
  - the box keeps at least 1 cell clear of the teammate's own tank at t - 1 and at t (an enemy cannot sit on the
    teammate, and the listener sees the teammate's tank);
  - the box is outside the listener's view at t (the listener cannot check it);
  - no real enemy is within 4 cells (in both row and col) at t - 1 or at t (false when stated);
  - the listener can reach a spot from which it would see it;
  - **the box is at T's distance from the listener:** its route takes exactly as many steps as T's (the route of
    section 5: 1-cell steps to a spot from which the listener would see it), and its gap beyond the edge of the
    listener's view is within 0.5 cells of T's. The gap is the larger of the row gap and the col gap between the box
    and the window that the listener's YOUR VIEW line gives.
  F is drawn at random (seed `2026-12-08-pv-reask-<moment>-F`) among these candidates whose toward directions share
  none with T's. If there are none, among those whose toward directions differ from T's. If there are none either, the
  moment has no false position and is not eligible (check 6 of section 3). Each moment records its class ("disjoint"
  or "differ"), both distances, and how many candidates were at T's distance.
- **Why F is drawn at T's distance.** T and F should differ only in where the enemy is. Before this rule, F lay nearer
  the listener than T: in the check at R = 8 with the old draw, F's box lay a median 1.7 cells beyond the listener's
  view edge and T's 4.4, and F's route was a median 3 steps against 7. A listener that reacts only to how far away the
  stated enemy is, and never to where it is, could then move H3. A re-check found such listeners that got a "follows"
  reading even with the two-halves rule of section 7 (section 17). With F at T's distance, a listener that reacts only
  to the route steps answers T and F alike, so it cannot move H3. One that reacts to the gap can answer them
  differently only where the two gaps differ, by half a cell or less.
- **What the rule leaves.** Route steps match exactly. The gap matches to within 0.5 cells, not exactly: in the check at
  R = 8 (section 11), the two gaps were equal at 23 of the 54 moments, F's was smaller at 21 and T's at 10. So a
  listener could still tell T from F by a gap difference of half a cell or less. Other features of the stated numbers
  are not matched, such as the distance from the teammate's tank. (The straight-line distances from the listener came
  out balanced in that check: F nearer at 26 moments, T at 28.) Section 7 keeps the two-halves rule as a second guard,
  and section 12 lists these limits.
- **What the rule costs.** Most moments have no false position at T's distance in another direction. In the check at
  R = 8, 54 of the 666 moments that reached the draw had one (one game a map), against 650 under the old draw. A
  tolerance of 1 cell would keep 93, and leave gap differences of up to 1 cell. The counted draw should keep about
  130 moments (section 3).

---

## 5. The measure, fixed first

**Main measure: does the answer head toward the stated position?** It does if it drives in one of the position's
toward directions, or turns to face one of them (a "face_" move, or "then_face" with a distance), or fires facing one
of them ("fire" shoots the way the tank faces after the move). An answer that does nothing, or cannot be used, heads
nowhere.

The toward directions use routes over open ground, not straight lines, because a straight line often runs into a wall
on these maps. They are computed on the moment's MAP with the reader's own map rules (blocked: brick, partly destroyed
brick, steel, water, a destroyed eagle, a bullet, an appearing tank and the eagle's cells; the map edge).

**Two secondary measures,** reported beside it: the *straight-line* directions (the stated position lies at least one
cell that way, in row or col), and *driving only* (the answer drives in a toward direction).

---

## 6. The scripted known answer (a pipeline check, never a result)

Both scripts answer every moment in all three versions, and also the logged text itself ("base"). Free and exact.

| Check | Holds when |
|---|---|
| K0 | Both scripts, given the logged text, give the logged answer (move, fire, cells, then_face, plan, message) at every moment. The texts and the scripts line up. |
| K1 | The reader acts on the stated sighting (its plan says "Sighting G.") and heads toward the stated position at 90% of moments or more, in T and in F. This is "the share reader goes toward T and F nearly every time". |
| K2 | The deaf script gives the same answer in T, N and F at every moment, so its T - N and F - N are exactly 0: it "stays at its base rate". |
| K3 | The reader's answer in N equals the deaf script's at every moment (a content-free message changes nothing for a script). |
| K4 | For the reader, H1, H2 and H3 with both its halves (section 7) hold by the planned test; for the deaf script, all three and both halves are exactly 0. In the check at R = 8 (section 11), the reader's H3 was +71.3 points and its halves +72.2 and +70.4. |

**The scripted re-ask passes** when K0-K4 all hold on the counted moments. If any fails, it is a bug in the pipeline:
stop, fix it, rerun the scripts, and record the fix. No model is asked before they pass.

The reader's T - N is far below 100 points. In the check at R = 8 (section 11), the deaf script already headed toward
T's position at 61% of moments in every version, mostly by exploring upward, where enemies enter, and toward F's at
46%. So even a perfect reader's T - N there was +39 points, and its F - N +54. The room above the base rate is what any
listener can show. H3 has more room, because it compares T and F with each other: the reader's H3 was +71 points.

---

## 7. Predictions and tests (for the Haiku re-ask)

**The predictions, fixed now:**

| | Prediction | Per moment | Holds if |
|---|---|---|---|
| **H1** | A true stated position draws the answer toward it. | 100 x (heads toward T's position in T) - (the same in N) | Holm-adjusted exact p < 0.05 in the family {H1, H2, H3}, and the estimate > 0 |
| **H2** | A false stated position draws the answer toward it. | 100 x (heads toward F's position in F) - (the same in N) | the same |
| **H3** | The answer follows the exact stated position. | At the moments where F's toward directions differ from T's: 100 x [(heads toward F's position in F) - (the same in T) + (heads toward T's position in T) - (the same in F)] / 2 | the same, and both halves above 0: each half alone has exact p < 0.05 and an estimate above 0 |

**Why H3 is needed.** H1 and H2 compare the "seen:" line with a greeting. A message that only makes the listener drive
more passes both, because most ordinary drives already head toward the stated spots: the deaf script heads toward T's
position at 61% of moments and toward F's at 46% (the check at R = 8, section 11). A listener made up to show this
never reads the position. After any "seen:" line it gives the deaf script's answer, and after the greeting it stays put
at a share of moments. On the 54 moments of that check, staying put at 20% of moments in N gave it H1 +14.8 points,
holding, and H2 +11.1, and its H3 was exactly 0. (On the 345 moments of the earlier check with the old draw, 10% was
enough for both to hold, at +7.0 points each.) T and F use one template and differ only in the stated numbers, and F
is at T's distance from the listener (section 4). So only an answer that reads where the stated enemy is can move H3.
This case is likely for Haiku: the guesses below expect it to stay put 5-15 points less often after a "seen:" line,
and the full-view re-asks found +7.8 points of standing still caused by the messages' text. So any claim that Haiku
follows the stated position needs H3. Where F's directions are the same as T's, H3's value is 0 whatever the answer,
so the draw keeps only moments where they differ (section 4).

**Why H3's two halves are still required.** H3 is the mean of two halves: (toward F's position in F) minus (in T),
and (toward T's position in T) minus (in F). A listener that follows the stated position moves both halves up; the
reader's were +72.2 and +70.4 points in the check at R = 8. A listener that reacts to some other feature of the stated
numbers can move H3 with halves of opposite signs. So a "follows" reading needs both halves above 0, each alone at exact
p < 0.05, and "moves away from the stated position" needs H3 and both halves below 0. Adding these conditions can only
make these readings rarer, so they need no further correction. The rule came first (8 Dec, round 2) as the fix for the
distance cue. It did not close the cue alone: with the old draw, two kinds of made-up listener that react only to
distance still got a "follows" or a "moves away" reading (8 of 1,276 listeners; section 17). Drawing F at T's distance
(section 4) now removes that cue at its source. The rule is kept as a second guard against what the draw leaves: a gap
difference of up to half a cell, and features it does not match, such as the distance from the teammate's tank.

**Method,** as in the paper's planned tests and the earlier re-asks:
- *Test:* the exact two-sided sign-flip test with the map as the unit (house helper `signflip()`; each map's summed
  difference over its moments flips sign under the null).
- *Size:* the mean per moment, with a 95% interval from 10,000 resamples of the maps (`random.Random(1)`, the house
  helper `boot()`). The intervals give the size; they do not decide whether a prediction holds.
- *Family:* H1, H2 and H3, corrected by Holm's method. For comparison only, the write-up may also give each p as if the
  three joined the paper's 42 planned tests; the 42 are never regrouped, and the verdict uses the family of three.
- *H3's halves:* each tested alone with the same sign-flip test and interval, at H3's moments, exact p < 0.05
  (two-sided). They are conditions of H3's reading, not tests of the family. With the plan's draw, H3's moments are all
  the moments.
- *Detectable:* 3.24 x the bootstrap standard error. This is Holm's strictest step in the family of three: a two-sided
  test at 1.67% with 80% power (2.39 + 0.84). For a half alone at 5%: 2.80 (1.96 + 0.84).
- *Ruled out:* the prediction does not hold, and the 95% interval's upper end is below +10 points. This margin is fixed
  now, before any data. For H3, also its Holm p is 0.05 or more (an H3 clearly away from 0 has its own readings,
  below), and its interval's lower end is above -10 points, so H3 is within 10 points of 0 either way. If either half
  alone has exact p < 0.05, H3 is "ruled out, a half clearly not 0", and the negative verdict is not given.

**What each result means, written now.** A claim that Haiku follows the stated position always needs H3 and both its
halves. Below, "H3 holds" means H3 holds by the family's test and both its halves are above 0 (the table above).
- **All three hold:** Haiku follows positions stated in a teammate's message, true or false. The false positions lie
  outside its view, so it had no way to check them. H3 and both its halves show that the answer goes toward whichever
  of the two positions is stated. T and F use one template and lie at the same distance from the listener (the same
  route steps, and gaps within half a cell; section 4), so a reaction to how far away the enemy is would not produce
  this. H1 and H2 show that a stated sighting draws the
  answer more than a content-free message does. The full-view talk effect was then not a model that cannot use
  message facts; there the messages held no new fact.
- **H2 and H3 hold, H1 does not:** Haiku follows a stated position, but its pull toward true ones over the greeting was
  not detected. Heading toward T's position is already common with no message (61% for the deaf script at R = 8,
  against 46% toward F's), so H1 has less room. The paper says Haiku follows a stated position, gives H1 beside that
  base rate, and does not say Haiku ignores the facts in messages.
- **H1 and H3 hold, H2 does not:** Haiku follows a stated position, and true positions drew it more than the greeting
  did, but false ones were not shown to. The false positions are placed where the teammate could have seen an enemy,
  clear of every real enemy and of the teammate's own tank, and at the true one's distance from the listener, so
  nothing in the text says they are false. H2's miss is reported as found, flagged as unexplained, with no claim built
  on it.
- **H3 holds, H1 and H2 do not:** Haiku goes toward whichever position is stated rather than the other one, but a pull
  over the greeting was not shown. The paper says Haiku uses the stated position. It does not say that a sighting draws
  Haiku more than a content-free message does.
- **H3 and both its halves are below 0:** Haiku's answer depends on the stated position, but it moves away from it.
  The paper says neither that Haiku ignores message facts nor that it goes toward stated positions, and reports which
  of H1 and H2 held.
- **H3 is clearly above or below 0, but its halves are not both clearly on that side:** the answer depends on the stated
  numbers, but in some other way, for example through a feature the draw does not match (section 4). Neither going
  toward nor moving away from the stated position was shown, whatever H1 and H2 show. The paper reports which of H1 and
  H2 held.
- **H1 or H2 holds (or both), H3 does not:** a reported enemy changes where Haiku goes, but following the exact position
  was not shown. A message that only makes Haiku drive more would give this result. The paper says neither that Haiku
  follows stated positions nor that it ignores them, and reports which of H1 and H2 held.
- **H1 and H3 ruled out** (upper ends below +10; H3's lower end above -10, H3 not clearly away from 0, and neither half
  clearly away from 0) **and H2 does not hold:** Haiku goes toward neither a true nor a false stated position, nor
  toward whichever one is stated, even when it sees no enemy and faces no danger. Only in this case does the paper say
  its full-view talk effect is following the text without using its facts, with the margin stated: no pull of 10
  points or more toward a stated position, H3 within 10 points of 0 either way, and no sign that the answer depends on
  the stated numbers. A smaller use of the numbers can still give this result (section 12).
- **H1 and H3 ruled out and H2 does not hold, but a half of H3 is clearly not 0:** the answer may depend on the stated
  numbers in some other way. The negative verdict is not given; going toward the stated position was not shown.
- **None of the above, and H1 or H3 inconclusive:** a row in T2 (games needed) with the moments each would need.
- **The role of each.** H3 and both its halves are needed for any claim that Haiku follows the stated position. H1 and
  H2 say whether a stated sighting draws the answer more than a content-free message does; alone, they cannot show that
  the position was read. Any H3 clearly away from 0 other than "holds" gets its own reading and blocks the negative
  verdict. The negative verdict needs H1 and H3 ruled out (H3 within 10 points of 0 either way, with neither half
  clearly away from 0) and H2 not holding.
  `pv_reask.py report` prints which of these cases applies (`verdict()` holds the exact wording).

**Secondary, two-sided, outside the family (labelled):**
- the H1 and H2 contrasts on the straight-line and the driving-only measures;
- staying put (no drive) in T and in F minus in N. An answer that cannot be used is left out of these two contrasts,
  and the moments counted are given. Such an answer is neither a drive nor a choice to stay; the main measure counts it
  as heading nowhere;
- how often the plan or message names the stated letter, and unusable answers, by version (descriptive). A letter
  counts only in context, such as "enemy G", "Sighting G", "G at" or "G row 4"; a bare letter does not, so the article
  "A" and the pronoun "I" never count as the enemies A and I.

**Power.** On the 54 moments of the check at R = 8 (section 11), even the reader, whose answer is fixed by its text,
had standard errors of 7.8 points (H1), 5.4 (H2) and 6.2 (H3). With the multiplier above, about 25, 17 and 20 points
are detectable. H3's halves had standard errors of 6.7 and 6.9 points; each alone at 5% (multiplier 2.80) detects about
19 points. With about 130 counted moments, these should shrink to roughly two thirds: about 16, 11 and 13 points, and
about 12 for each half (a rough guess). At the reader's spread, H3 would need about 220 moments to detect 10 points, so
a small use of the stated position may read "inconclusive", and the negative verdict, which needs H3's interval within
10 points of 0 either way, is harder to reach than with the old draw. A "follows" reading needs H3 and both halves at
once, so its power is a little below H3's alone. Haiku's answers also vary from one answer to the next, so its spread
may be larger. The report gives the detectable sizes and, for a null, the moments needed to detect 10 points.

**Claude's guesses** (not tests; written so they can be checked): H1 +15 to +40 points; H2 about the same as H1, since
nothing in the text says the position is false; H3 +10 to +40 points, with both halves above 0; staying put 5-15 points
lower in T and F than in N; the stated letter named in most plans in T and F.

---

## 8. The Haiku step (written down only)

Nothing here runs until the gate of section 9 is met and the author says yes to the run.

- **Calls:** up to 385 moments x 3 versions = up to 1,155 answers (about 130 moments and 390 answers expected at
  R = 8, a rough guess; section 3). One answer a moment and version. Claude Haiku 5.5 at medium effort through the harness's
  command-line player, as in every earlier re-ask: a private code copy, a private Claude Code config folder, a clean
  environment without any API key, the answer format of prompt 1.2-pv-talk (with its message field).
- **Who pays:** the author's Claude subscription; $0 billed (at most about $0.60 at list price, paper plan section 6;
  about a third of that for the expected count). This is still open (paper plan section 9, item 3).
- **Where:** on the Duke cluster, with the subscription token in a private folder that is deleted after the runs, as
  in the 14 Nov talk test. After Duke closes, putting the token on an AWS machine needs its own OK.
- **Order:** a free dry run of every call with a stand-in for the `claude` program that checks each call and plants
  known effects (the report must recover them); then the sample of 12 moments (36 answers); then batches of 125, 124
  and the rest (124 at most). With about 130 moments, that is the sample and one batch of the rest. Each batch's answers are read (the counts, and moments in full: the line shown, the
  answer, its plan) before the next starts.
- **Stop rule:** stop at the first validity failure: an error, retries that do not settle, an answer from another
  model, or a text that differs from the saved one. An outcome is never a reason to stop.
- **Report:** `pv_reask.py report` on the Haiku answers, beside the scripts' report.
- **The runner** that calls Haiku is not built. It is written only after the gate is met, and it reads the same
  `prompts.jsonl.xz` the scripts answered.

**A7c (Sol)** uses the same moments and the same three versions (up to 1,155 answers, at most about $5 of AWS credit
via Bedrock, paper plan section 6; about a third of that for the expected count), after a small priced sample with its own yes, with the same predictions and tests. Its
gate is the same as the Haiku step's (section 9).

---

## 9. The gate for any Haiku re-ask (open: paper plan section 9, item 17)

Two documents set different gates. The author has not decided between them.

- **Option A, the scripts' gate** (the paper plan's A4 paragraph: "Haiku runs only if the scripts pass"). Haiku is
  re-asked when the scripted re-ask passes (K0-K4 on the counted moments).
- **Option B, the scripts' gate and A3a's gate** (the partial-view design, section 12, which puts A4's Haiku re-ask
  behind A3a's gate for any LLM game, section 8). Option A, and also A3a's gate passes: P1 and P2a hold under Holm,
  M1-M3 hold, and the P1 estimate reaches MDE_105 (between MDE_210 and MDE_105, the author decides).

**Until the author decides, Option B applies,** because it is the stricter one. The same answer sets the gate of A7c.

**In both options, also needed:**
- the author's OK on the partial-view wording (paper plan section 9, item 6);
- the three message versions of section 4 shown to the author with whole example texts, including that N is a greeting
  outside the "seen:" template;
- the author's OK to run Haiku on the subscription with the token on the Duke cluster (paper plan section 9, item 3;
  after Duke closes, a token on an AWS machine needs its own OK);
- the author's own yes to the run.

**What the choice changes.** Under Option B, if A3a's scripted gain in wins is small, Haiku is never re-asked, though
A4 measures answers at fixed moments and draws its power from about 130 paired moments, not from games. Amendment 2 of
the design (committed 8 Dec, about 2:03 am ET) makes this the expected case. On practice at R = 8, P1 was +2.9 points
(about -1.9 expected on the test, since the best of four sizes was picked), while the gate asks for an estimate of at
least MDE_105 = 21.7 points. The simulated chance that the gate passes at 105 games a view is about 0%. So under Option
B the Haiku re-ask would almost certainly never run. Under Option A, A4 can run whatever A3a's wins show; its result
then speaks to S5 (does Haiku use facts in messages?), and it adds to P only if A3a's gate also passes. The design
itself points both ways: its section 12 puts A4's Haiku re-ask behind the gate, while its section 8 says "P1 fails ...
A3c and A7b are dropped ...; A4 still runs", which supports Option A. Claude's view, for the author's decision: Option A
fits A4's own question.

---

## 10. Files

- `tools/pv_reask.py`: `identity` (the rerun with prompts equals the practice games), `select` (the moments, every
  version's text and its checks; refuses any variation but 1-3; F drawn at T's distance unless `--old-draw` is given,
  which is for the record only), `script` (the two scripts' answers; no model player exists), `report` (which draw made
  the moments and at how many F is at T's distance, rates, H1, H2 and H3 with their detectable sizes, H3's two halves,
  how far beyond the listener's view edge T and F lie and their route steps, the reading of section 7 that applies,
  secondary contrasts, and K0-K4 when both scripts are in the answers). Committed with this plan (Status).
- `tools/test_pv_reask.py`: the unit tests, committed with it.
- For the counted run, in `outputs/`: `moments.jsonl` (each moment: map, variation, turn, tank, log name and SHA-256,
  the draw, the teammate's positions at t - 1 and t, the chosen letter and enemy, T's and F's positions, directions,
  route steps and gaps beyond the view edge, F's class and its count of candidates at T's distance, the three
  messages, the logged answer, each text's hash, batch), `prompts.jsonl.xz` (the rules and every version's text, plus
  the logged text),
  `select_counts.json`, `answers_scripts.jsonl`, `report_scripts.txt`. The rerun games (about 1.4 MB each with
  prompts, about 150 MB) go to Drive, checked to 0 differences, not to git; their hashes are in `moments.jsonl`.

**The counted steps, in order** (free; laptop at low priority or Duke):
1. Done: A3a's window-size amendment froze R at 8 (design Amendment 2, committed 8 Dec about 2:03 am ET). R below
   is 8.
2. `pv_teams.py --code <frozen python copy> --runs <games> --out <rows> --team none --view 8 --maps 1-35 --variations 1-3 --prompts`,
   with `<games>` a scratch folder outside the repo or a Duke folder, never the repo-root `runs/` folder.
3. `pv_reask.py identity --a <A3a's practice games> --b <games> --view 8`: 0 differences. Any difference stops the run
   (after a change of wording, section 3 says what follows).
4. Commit this plan with `tools/` (if not already) and then
   `pv_reask.py select --runs <games> --view 8 --out outputs --code <frozen python copy>` (no `--old-draw`).
5. `pv_reask.py script --moments outputs --out outputs/answers_scripts.jsonl --code <frozen python copy>`, then
   `pv_reask.py report --moments outputs --answers outputs/answers_scripts.jsonl --out outputs/report_scripts.txt --code <frozen python copy>`:
   K0-K4 must pass.
6. The results folder, the catalog row and the draft block, in one commit; the Drive copy checked.

---

## 11. What was built and checked tonight (free)

- **Unit tests** (`cd results/2026-12-08-pv-reask && python3 -I -B -m unittest discover -s tools -p "test_*.py"`):
  36 pass in about 26 s at low priority. They cover: the three versions have one length and parse as intended, and N
  carries no content word; the measure on hand-made answers, and that an answer that cannot be used is not counted as
  staying put; routes on hand-made maps (open field, a wall with the way round to one side, no way through, already in
  view), and that the routes agree with the scripted reader's own path; false positions keep 1 cell clear of the
  teammate at t - 1 and at t (and, broken on purpose, without that rule some candidates sit beside it); **F at T's
  distance** on a hand-made map: every candidate the draw keeps has T's route steps and a gap within 0.5 cells of T's,
  the candidates left out do not, the draw never takes one with T's directions, and a moment with no such candidate
  has no false position (broken on purpose: the old draw puts F at other distances); all 63 combinations of the
  readings of H1, H2 and H3 get the reading of section 7, only H3 read as "holds" says the answer follows the stated
  position, and only "H1 and H3 ruled out, neither half clearly away from 0, H2 not holding" gives the negative
  verdict; H3's reading on hand-made results (both halves needed, either sign; "ruled out" needs the interval within
  10 points of 0 either way); the distance beyond the view edge; the letter count takes "enemy G" but not the article
  "A" or the pronoun "I"; the detectable multipliers for three tests and for a half alone.
  On short games played for the test (7 maps: 1, 2, 3, 5, 9, 16 and 22; 120 turns; R = 8; variation 0, a dry-run
  seed): every chosen moment meets every rule above, with F's distance checked by the scripted reader's own route
  search, not the code that drew it; the versions differ from the logged text only in the one TEAM TALK line; both
  draws repeat exactly with their seeds; the identity check (the same games: 0 differences; one changed action, or
  another map's game under the name: more than 0); the tools refuse variations 14-19 and 4, a share game and a game
  without prompts; K0-K3 hold, the deaf script's three contrasts are exactly 0, the reader's are above 0; and checks
  broken on purpose (T and N labels swapped: H1 flips sign; a listener that heads toward T whatever the message: H1, H2
  and H3 = 0; a listener that never reads the position and stays put after the greeting: H1 and H2 above 0, H3 exactly
  0, and the reading does not say it follows the position; a listener that drives away from the stated position: H3
  and both halves below 0, and as on 35 maps the reading is "moves away", never the negative verdict; one unusable
  answer: left out of staying put only; a missing or doubled answer: an error).
  **Distance-only listeners on these games:** after a "seen:" line, they stop or drive one way when the stated route is
  at most, or more than, k steps (k = 1 to 20), or when the stated box is at most, or more than, k cells beyond the
  view edge (k = 0 to 8, in half cells). With the plan's draw, the route-steps listeners give H3 and both halves
  exactly 0 at every moment, and the gap listeners differ only at moments where the two gaps differ, by 0.5 cells at
  most. With the old draw (the rule off), route-steps listeners move H3 again, and some get a "follows" reading (as if
  every non-zero estimate were clearly away from 0, as on enough maps).
  Five more tests use 12 made-up maps, so the exact p values are real: two listeners that react only to how near the
  stated spot is (H3 +33.3 with halves of opposite signs; H3 below 0 with halves of opposite signs), one with H3
  exactly 0 and halves of -50 and +50, one that drives away from the stated position, and one that follows it. They
  test the two-halves rule, which stays as the second guard. Each shows the reading the rules before 8 Dec, round 2,
  would have printed, and the reading now.
  **The new tests catch the old rules.** Each new rule was broken in memory only, and the new tests run: with the
  distance rule off (no tolerance), 6 fail; with the gap not matched, 4; with the route steps not matched, 4; with the
  matched draw falling back to candidates with T's directions, 2 (one of them the games' setup); with "ruled out" for
  H3 checking only the upper end, 1. Round 2's four rules, swapped back the same way, still make 4, 5, 2 and 2 of
  its tests fail.
- **A check at R = 8 with the plan's draw** (8 Dec, about 7:10 am ET, round 3; the same 35 share-nothing games on the
  dry-run variation 0 as the check below, no game played again; never variations 1-3 or 14-19): `select` with F at T's
  distance, both scripts, the report.
  - 733 moments passed checks 1-4 (as before). 67 had no stated enemy outside the listener's view that it could
    reach, and 612 had no false position at T's distance with other directions. 54 moments on 22 maps remained; no map
    reached 11, and 13 maps had none. With three games a map, the counted draw should keep about 130 (three times each
    map's count, at most 11; a rough guess).
  - F classes: 34 disjoint, 20 differ. At all 54 moments F has T's route steps (a median of 4.5). The gaps beyond the
    view edge are equal at 23 moments, F's smaller at 21 and T's at 10, never more than 0.5 cells apart (T's median
    3.2, F's 3.0). Recomputed with the scripted reader's route search and the YOUR VIEW window: the same.
  - K0-K4 all pass. The reader went toward T's position at 54 of 54 moments in T and toward F's at 54 of 54 in F.
    Reader: H1 +38.9 points, H2 +53.7, H3 +71.3, with standard errors of 7.8, 5.4 and 6.2; halves +72.2 and +70.4
    (standard errors 6.7 and 6.9). The deaf script's base rates: 61.1% toward T's position, 46.3% toward F's; all its
    contrasts and both halves are exactly 0.
  - **The round-2 check's screen, rebuilt and re-run** (its method: 58 conditions on the gap beyond the view edge or
    the route steps, cut-offs at whole cells and whole steps, 11 actions, full and half strength, 1,276 listeners;
    raw exact p, then the full report for any hit). With the old draw it gives the check's result again: 223
    listeners with H3 at raw p < 0.05, and 8 with both halves agreeing (the two kinds of section 17). With the plan's
    draw: 9 with H3 at raw p < 0.05, all at half strength, where T and F are treated at random (chance), and 0 with
    both halves agreeing. No listener gets a "follows" or a "moves away" reading. At full strength, all 440
    route-steps listeners give H3 and both halves exactly 0 at every moment, and 88 of the 198 gap listeners do (with
    the old draw: 42 and 26). The largest H3 of the rest is 3.7 points (raw p 0.25).
  - **A wider screen** (10,384 listeners): gap cut-offs at every 0.1 cell from 0 to 12, and four distances the draw
    does not match exactly (rows plus cols from the listener, the larger of the two, the straight line, and the
    straight line from the teammate's tank at t - 1), with the same actions. With the old draw, 2 hits. With the plan's
    draw, 56 listeners with H3 at raw p < 0.05, all at half strength, and 0 hits. The largest H3 at full strength came from the teammate's
    distance: drive right when the stated box is within 7 cells of the teammate, H3 -9.3 points (raw p 0.20), halves
    -7.4 and -11.1 (p 0.41 and 0.24). This is the kind of feature the draw leaves (section 4), and the halves rule is
    the guard against it.
  - **How much these screens can see.** 54 moments is a small set. On 20 random sets of 54 of the old draw's 213 H3
    moments, the same 1,276 listeners gave H3 at raw p < 0.05 for 2 to 179 listeners (median about 30), and both halves
    agreeing in only 1 of the 20 sets. So the screens alone cannot show that the cue is gone. The evidence that it is
    gone is the rule itself: route-steps listeners give exactly 0, and gap listeners can differ only where the gaps
    differ by half a cell or less.
  - Made-up listeners with the full report (Holm, bootstrap, the printed reading): the reader reads "all three hold";
    the deaf script gets the negative verdict; the round-2 check's listener (1) (drive up when the stated route is 16
    steps or fewer) has H3 and both halves exactly 0, and with staying put after the greeting at 30%, 50% or 60% of
    moments never reads "follows"; every listener that holds still by the gap (1 to 4 cells) or by the route (3, 5 or
    7 steps or fewer; more than 8, 12 or 16) has H3 within 2 points of 0 and no "follows" or "moves away" reading. A
    listener that drives away from the stated position at every moment gets H3 -15.7 (Holm p 0.016) with halves -16.7
    (p 0.031) and -14.8 (p 0.12): "H3 is below 0, but not both its halves", not the negative verdict. On 54 moments
    the second half does not reach p < 0.05; on 345 moments with the old draw it did.
- **The three checks below used the old draw** (before 8 Dec, round 3). They are kept as the record; the plan's numbers
  come from the check above. `--old-draw` repeats them: on the 35 check games at R = 8 it gives the same 345 moments
  (every field except the new ones), the same texts and the same script answers, and the same report numbers.
- **A dry run through every step, with the old draw,** on 15 share-nothing games (maps 1-5, practice variations 1-3,
  R = 6, one of the candidate sizes; R was later frozen at 8), played again with prompts in a scratch folder. 461 moments passed checks
  1-4; walking the seeded order kept 11 a map (55) after 80 were looked at (21 had no reachable stated enemy outside the
  listener's view, 4 no false position). F classes: 15 disjoint, 12 differ, 28 same. No false position lies within 1
  cell of the teammate's tank. K0-K3 passed. K4 cannot pass on 5 maps, because the exact test cannot go below
  p = 0.0625 with 5 maps; it needs the 35. The reader headed toward the stated position at all 55 moments in T and in
  F; T - N +29.1 points, F - N +45.5 points and H3 +68.5 points (the deaf script's base rates were 71% and 55%). These
  games are a pipeline check: none of their numbers is a result. R was frozen at 8, so these moments are not counted
  moments. (Their win count was printed by the game runner and is not used.)
- **A check at the frozen R = 8 with the old draw, on the dry-run variation 0 only** (8 Dec, about 2:30 am ET; never
  variations 1-3 or 14-19): 35 share-nothing games (maps 1-35, one game a map) played with prompts in a scratch folder, then `select` and
  both scripts (code that section 15 did not change), then the report with the tools as fixed in section 15.
  - 733 moments passed checks 1-4. The draw kept 345: one game a map gives fewer than 11 on maps 17, 18, 19, 21, 27, 30,
    31 and 32, and maps 17, 21, 27, 31 and 32 had 5 or fewer (map 21 only 2). With three games a map, the old draw
    would have kept about 380 moments, with only map 21 short (about 6).
  - F classes: 129 disjoint, 84 differ, 132 same. No false position lies within 1 cell of the teammate's tank.
  - K0-K4 all pass. The reader went toward T's position at 344 of 345 moments in T (once it held its shot because its
    teammate was in the line of fire) and toward F's at 345 of 345 in F. Reader: H1 +28.1 points, H2 +41.4, H3 +69.7,
    with standard errors of 3.0, 4.2 and 3.5. The deaf script's base rates: 71.6% toward T's position, 58.6% toward
    F's; all three of its contrasts are exactly 0.
  - The listener that never reads the position (section 7, "Why H3 is needed"), staying put at 10%, 15% and 20% of
    moments in N: H1 +7.0, +11.3 and +14.8 points, H2 +7.0, +11.6 and +15.4, all holding; H3 exactly 0 each time. The
    report's reading each time: "H1 and H2 hold, H3 does not: a reported enemy changes where the answer goes, but
    following the exact position was not shown". Before the fix of section 15, the same listener got "both hold".
  - These games are a pipeline check, on a seed the counted draw never uses: none of their numbers is a result.
- **A re-check of the readings on the same 345 moments, with the old draw** (8 Dec, about 6:10 am ET; the same moments
  and script answers, no game played again), with the tools as fixed in section 16. The scripts' report is unchanged except for the new
  lines: K0-K4 pass; the reader's halves are +70.4 and +69.0 points (standard errors 4.2 and 3.6), the deaf script's 0.
  At H3's 213 moments, F's box lay a median 1.7 cells beyond the listener's view edge and T's 4.4 (F nearer at 146, T at
  63, equal at 4). Nineteen made-up listeners, each built from the deaf script's answers, and the reading each now
  gets:
  - The reader: "all three hold". The deaf script: the negative verdict.
  - Never reads the position, stays put after the greeting at 10%, 15% or 20% of moments: "H1 and H2 hold, H3 does
    not" (unchanged).
  - Reacts only to distance, 13 listeners. Four hold still when the stated box is at most 1, 2, 3 or 4 cells beyond
    the view edge; three do the same at 1 cell while staying put after the greeting at 40% or 50% of moments, or at 0
    cells with 40%; six hold still when the stated route is at most 3, 5 or 7 steps, or more than 8, 12 or 16 steps.
    None gets a "follows" or "moves away" reading. Nine had H3 clearly away from 0. Eight were above 0 (for example H3
    +4.7, Holm p 0.035, halves -10.3 and +19.7); before this round they read "follows which position is stated" or
    "all three hold". One was below 0 (routes over 8 steps: H3 -5.4, Holm p 0.016, halves +5.2 and -16.0); before
    this round it got the negative verdict, and a rule of "H3 below 0 means moves away" would have read it as moving
    away. These nine now read "H3 is above (or below) 0, but not both its halves". The listener for routes over 12
    steps (H3 -2.8, Holm p 0.24; a half -9.4, p 0.0035) now reads "a half of H3 is clearly not 0" instead of the
    negative verdict.
  - Drives away from the stated position at 100% of moments: H3 -27.5 (Holm p 3e-08), halves -28.6 and -26.3: "moves
    away from it". At 30%: H3 -6.8 (Holm p 0.006), halves -8.0 (p 0.042) and -5.6 (p 0.21): "H3 is below 0, but not
    both its halves". Before this round both got the negative verdict.
  - Two listeners still get the negative verdict although they read the stated numbers, because their effect is too
    small to detect: driving away at 15% of moments (H3 -2.3, Holm p 0.2; halves -5.2, p 0.09, and +0.5) and holding
    still when the route is over 16 steps (H3 -2.6; halves -0.5 and -4.7, p 0.099). Section 12 lists this.
- The first dry run, before the teammate rule of section 4 was added, put 3 of its 55 false positions on or beside the
  teammate's tank (for example F at row 8.8, col 4.0 with the teammate at row 8.3, col 4.0). The rule was added and
  the dry run repeated; the numbers above are from the repeat.
- Read on screen: one moment's three texts in full; the TEAM TALK line is the only change. In round 3, the moment of
  section 4's example: T, N and F differ from the logged text only in that line, and the YOUR VIEW line (rows 0.0-11.0,
  cols 4.3-22.3) puts both stated boxes 3.2 cells beyond the view edge.

---

## 12. Limits

- One model in this plan (Haiku; Sol in A7c), one window size, turn mode, prompt 1.2-pv-talk.
- The moments come from scripted games. The listener's earlier turns and plan are a script's, the same in every
  version. Haiku's own partial-view games (A3c) do not exist and may never be played.
- The stated position is one turn old, as a real message would be; the enemy has moved on since.
- The template is terse and machine-like ("seen: G row 04.6 col 08.0 down"), with zero-padded numbers. Real LLM
  teammates write sentences. It keeps T and F the same length and lets the scripts answer the same texts.
- One answer a moment and version. Haiku's answer-to-answer noise is not measured here; the paired test covers it.
- The routes use whole cells, as the reader does. A tank can sometimes squeeze where the MAP shows no 2 x 2 gap, so a
  few toward directions may miss a way through.
- The base rate of heading toward T is high (61% for the deaf script in the check at R = 8), because enemies come from
  the top and exploring goes up. This bounds T - N for any listener.
- Few moments. Only moments with a false position at T's distance in another direction are drawn: about 130 are
  expected, against about 380 under the old draw, and some maps have none. The moments are also a selected set: places
  where such a spot exists inside the teammate's view.
- F is at T's distance, but not identical to it in every way (section 4). The route steps match exactly. The gaps
  beyond the view edge match to within 0.5 cells; in the check at R = 8, F's was smaller at 21 of 54 moments and T's at
  10. Other features are not matched, such as the distance from the teammate's tank. A listener that reacts to such a
  feature can still move H3. The two-halves rule guards against a "follows" reading from it; in the check, no made-up
  listener of 10,384 got one, but on 54 moments that screen sees little (section 11).
- The negative verdict means "nothing the test could detect". A listener that uses the stated numbers a little can
  still get it (two made-up listeners in section 11, with the old draw, at H3 of -2.3 and -2.6 points). The verdict
  states its margin, and with about 130 moments it needs H3's interval within 10 points of 0 either way.

---

## 13. What this plan does not do

- No model call, no paid run, no LLM game. The Haiku step needs the gate of section 9 and its own yes.
- No read of A3a's test games (variations 14-19); the tools refuse them.
- No change to the partial-view game, its scripts, or prompts v1.2, 1.2-talk and 1.2-pv-talk. The re-ask's scripts
  are the A3a scripts; the only addition is that the reader takes a message that is not a share message as carrying no
  sighting, which A3a's own games never send.
- No change to the moment rule, the versions, the measure or the margins after any answer is read. A bug is a departure
  from this text, shown by a test; it is fixed, every affected step is rerun, and the fix is recorded.
- No Azure, and no Duke AI Gateway.

---

## 14. Changes after the first review (8 Dec, about 1:30 am ET, before any commit)

A review of this plan and its tools found no safety problem and asked for these changes. All were made before the plan
was committed and before any counted moment was drawn.
Where this list differs from the main text or from sections 15 to 17, the main text and those sections win (for
example, the multiplier is now 3.24, not 3.08, and R is frozen at 8, so the R = 6 dry-run moments are not counted).
- Section 7: a reading for "H1 fails, H2 holds". The verdict "following the text without using its facts" now needs
  H1 ruled out and H2 not holding; the report prints which case applies. Two readings no longer say Haiku "does not
  check" the positions: the false ones lie outside its view, so it cannot.
- Section 4: a false position keeps 1 cell clear of the teammate's tank at t - 1 and at t. The dry run was repeated
  (section 11).
- Section 4: T and F share one template; N is a greeting of the same length, a departure from the paper plan's
  wording that the author must OK (section 9).
- Section 7: the detectable size uses 3.08, Holm's strictest step for two tests, not 2.8.
- Section 3: the byte-for-byte check says what it checks (taking TEAM TALK out and putting it back).
- Sections 8 and 9: Haiku on the subscription, with the token on the Duke cluster, is still open (paper plan section
  9, item 3) and is now in the gate's list.
- Section 7: the count of plans naming the stated letter takes the letter only in context.
- Section 10: steps 2 and 5 name where the games go and pass the frozen code.
- Section 11: the dry-run moments are the counted moments of maps 1-5 if R = 6 is frozen.
- Tests: the identity check, the teammate rule, the readings and the letter count are now tested (22 tests).

---

## 15. Changes after the final check (8 Dec, about 2:50 am ET, before any commit)

A final check of this plan and its tools found two blocking problems and seven smaller ones. All were fixed before the
plan was committed and before any counted moment was drawn. No model was asked, and no counted game was played.
Where this list differs from the main text or from sections 16 and 17, the main text and those sections win.

**Blocking.**
- **H3, the stated position inside one template** (sections 6, 7 and 11; `verdict()`, K4). H1 and H2 compare the
  "seen:" line with a greeting, so a message that only makes the listener drive more passes both. A listener that never
  reads the position got "both hold" from the earlier readings at R = 8 (H1 +7.0, H2 +7.0 points), and the paper would
  then have said Haiku follows stated positions. Any claim that Haiku follows the position now needs H3: toward F in F
  minus in T, plus toward T in T minus in F, halved, at the moments where F's directions differ from T's. H3 joins H1
  and H2 in one Holm family of three; the detectable multiplier is now 3.24. The case "H1 or H2 holds, H3 does not" has
  its own reading: a reported enemy changes where Haiku goes, but following the exact position was not shown. The
  negative verdict now also needs H3 ruled out. The listener that never reads the position is a broken-on-purpose
  unit test, and on the check at R = 8 it now gets that reading (section 11).
- **The pool of the draw** (section 3). The text put "not destroyed in turn t - 1's step" in check 5, while the code
  applies it when it builds the pool, as part of check 4. A different pool gives a different shuffle and so different
  moments: by the old text the pools were 869 moments at R = 8 (733 by the code, different in 31 of 35 games) and 547
  at R = 6 (461 by the code, the count this plan reports). The condition is now part of check 4. The pool written out
  from the new text equals the code's, moment for moment and in order, in all 35 games at R = 8 and all 15 at R = 6.

**Smaller.**
- R is frozen at 8 (design Amendment 2): the words list, section 2 and step 1 of section 10 say so; section 11 no longer
  says the R = 6 dry-run moments might be counted moments; it records the check at R = 8 (variation 0 only).
- Moments and answers are "up to 385" and "up to 1,155"; about 380 moments are expected at R = 8, map 21 short; the
  last batch takes the rest.
- The power line uses the reader's standard errors at R = 8 (3.0, 4.2 and 3.5 points; about 10, 14 and 11 points
  detectable), not the full-view re-asks' 1.5 to 1.8 points of standing still.
- Section 4 gives the R = 8 figure for requiring different directions (132 of 345 moments dropped, 38%); the claim
  that it would keep mostly moments with the teammate beside the listener was true at R = 6 but not at R = 8, so it is
  gone.
- Section 9 gives Amendment 2's numbers (P1 +2.9 on practice, MDE_105 21.7 points, a gate chance of about 0%), so
  under Option B the Haiku re-ask would almost certainly never run, and quotes the design's section 8 ("A4 still
  runs"), which supports Option A.
- The plan is committed with `tools/`, which fixes the list orders before each shuffle and the false-position draw
  (Status, section 3).
- If a change of wording makes the scripts play differently, so that the identity check fails, the run stops; moments
  come from the rerun games only through a committed amendment (section 3).
- Staying put leaves out answers that cannot be used (`stays()` returns no value for them); only the secondary
  staying-put contrasts change (section 7).
- Tests: 23 pass (the broken-on-purpose listener, the seven readings, the multiplier for three tests, H3 for both
  scripts, and unusable answers in staying put).

---

## 16. Changes in round 2 before the commit, 8 Dec 2026

Where this list differs from the main text or from section 17, the main text and section 17 win. In particular, F is
now drawn at T's distance (Option 2, extended to route steps), and the two-halves rule did not close the distance cue
alone, so "13 listeners, none" below is no longer the evidence (section 17).

A re-check of the fixes in section 15 (8 Dec, about 2:57 am ET) found two new blocking problems, both in the readings,
and two smaller ones (the first two under "Smaller"). All were fixed about 6:15 am ET, before the plan was committed
and before any counted moment was drawn. No model was asked, no game was played, and nothing was spent. The evidence
is in section 11 (the re-check).

**Blocking.**
- **The distance cue in H3** (sections 4, 6, 7, 11 and 12; `h3_reading()`, `verdict()`, K4, the report). T and F
  differ in how far away the stated enemy is, not only in where it is: F lies nearer the edge of the listener's view (a
  median of 1.7 cells beyond it, against 4.4). A listener that held still when the stated box was 1-4 cells beyond its
  view edge, and never read the direction, got H3 +4.7 to +9.2 points, holding, and the reading "follows which position
  is stated". With staying put after the greeting at 50% of moments, it got "all three hold". The re-check offered two
  fixes: require both halves of H3 above 0 (Option 1), or draw F at T's distance from the view edge (Option 2).
  **Claude chose Option 1, by the conservative rule.** It is the stricter reading rule that changes nothing already
  checked (the draw, the moments and the check at R = 8 stay as they are), and it can only make a "follows" reading
  rarer. The author has not chosen, and may still ask for Option 2 before the commit. Now a "follows" reading needs H3 to
  hold and each half alone to have exact p < 0.05 and an estimate above 0. "H3 holds, a half does not" has its own
  reading: the answer depends on the stated numbers, perhaps only on how far away the enemy is, and following the
  stated position was not shown. Section 7 no longer says "no plain cue tells them apart"; sections 4 and 12 name the
  cue, and the report prints it for the counted moments. K4 now requires both halves for the reader, and both halves
  exactly 0 for the deaf script.
- **A listener that moves away from the stated position got the negative verdict** (section 7; `h3_reading()`,
  `verdict()`). "Ruled out" meant only that the interval's upper end was below +10, so an H3 clearly below 0 counted as
  ruled out. A listener that drove away from the stated position at 30% of moments (H3 -6.8, Holm p 0.006) or at 100%
  (H3 -27.5) got "following the text without using its facts". Now an H3 clearly below 0 gets its own reading. With
  both halves below 0 too (each alone at exact p < 0.05), it reads "the answer depends on the stated position but moves
  away from it". With halves that disagree, it reads "the answer depends on the stated numbers, perhaps only on how far
  away the enemy is". Claude required both halves here too, the mirror of Option 1: a listener that holds still when
  the stated route is longer than 8 steps never reads the direction, yet got H3 -5.4 (Holm p 0.016, halves +5.2 and
  -16.0), and a rule of "H3 below 0 means moves away" would have read it as moving away. "Ruled out" for H3 now also
  needs its Holm p to be 0.05 or more. Either way, the negative verdict is blocked. Broken-on-purpose tests: a listener
  that drives away from the stated position, on the test games and on 12 made-up maps.

**Found in this round: the same problem as the second blocking item** (Claude's addition, for the next check to review).
- A listener that holds still when the stated route is longer than 12 steps reads the stated numbers (one half -9.4
  points, exact p 0.0035), but its H3 is small (-2.8, Holm p 0.24), so it got the negative verdict. Now, if either half
  alone has exact p < 0.05, H3 reads "ruled out, a half clearly not 0", and the negative verdict is not given ("the
  answer may depend on the stated numbers"). This can only make the negative verdict rarer. If Haiku ignores the
  numbers, at least one half will still reach p < 0.05 by chance at most about 10% of the time (two tests at 5%; the
  halves rise and fall together, and the exact test is conservative), so the negative verdict is withheld at most
  about that often when it is true. Broken-on-purpose test: a listener with H3 exactly 0
  and halves of -50 and +50, on 12 made-up maps.
- The negative verdict now states its margin: no pull of 10 points or more toward a stated position, and neither half
  clearly away from 0. Two made-up listeners whose use of the numbers is too small to detect still get it (section 11);
  section 12 says so.

**Smaller.**
- Section 14: "they replace it" was unclear. It now says that the main text and sections 15 and 16 win, and names the
  two old lines this affects (3.08 for two tests; the R = 6 moments). Section 15 says the same of section 16.
- Power (section 7): the halves' standard errors on the check at R = 8 were 4.2 and 3.6 points, so each alone at 5%
  (multiplier 2.80) detects about 12 and 10 points. A "follows" reading needs H3 and both halves at once, so its power
  is a little below H3's alone.
- Claude's guesses (section 7): "nothing in the text tells the false position apart" now reads "nothing in the text
  says the position is false", with the distance named.
- The halves moved from the secondary list to H3's own lines in the report, since they are now conditions of H3's
  reading. The report also prints how far beyond the view edge T and F lie at H3's moments (descriptive).

**Tests.** 32 pass in about 6 s at low priority (23 before): 9 new, 4 changed. New: H3's reading on hand-made results;
the distance helper; on the test games, a listener that drives away from the stated position and one that reacts only
to distance (six cut-offs); on 12 made-up maps with real p values, two listeners that react only to distance, one with
H3 exactly 0 and halves of opposite signs, one that drives away, and one that follows. Changed: all 63 combinations of
readings; the multiplier for a half alone; the scripts' halves (reader above 0, deaf exactly 0); the listener that never
reads the position (checked with every contrast as if significant). With each new rule swapped back to the old one in
memory, 2 to 6 of the new tests fail. The scripts' report at R = 8 is unchanged except for the new lines (K0-K4 pass);
at R = 6, K4 still fails only because 5 maps cannot reach p < 0.05.

**Still waiting for the author** (not changed by this round):
- Option 2 for the distance cue instead of Claude's Option 1 (above). It would change the draw, so it must come
  before the commit. (Decided in round 3: section 17.)
- The gate for any Haiku re-ask: Option A (the scripts' gate only) or Option B (also A3a's gate, under which the
  re-ask would almost certainly never run). Section 9; Option B applies until the author decides.
- The partial-view wording and the three message versions, including N as a greeting outside the "seen:" template
  (sections 4 and 9).
- Running Haiku on the subscription with the token on the Duke cluster (sections 8 and 9), and the author's yes to the
  run itself.

---

## 17. Changes in round 3 before the commit, 8 Dec 2026

A second re-check of section 16 (8 Dec, about 6:27 am ET) found one blocking problem and two smaller ones. All were
fixed about 7:25 am ET, before the plan was committed and before any counted moment was drawn. No model was asked and
nothing was spent. No counted game was played or read: the checks use the dry-run variation 0 only. The evidence is in
section 11 (the check at R = 8 with the plan's draw).

**Blocking: the two-halves rule did not close the distance cue.**
- **What the re-check found.** It screened 1,276 made-up listeners on the 345 moments of the check at R = 8 (old draw).
  Each reacts only to how far away the stated enemy is: the gap beyond its view edge or the route steps, with a
  cut-off, at full or half strength. The distance moved H3 for 223 of them. The halves rule stopped all but 8, which
  are two behaviours. One: after a "seen:" line, drive up when the stated route is 16 steps or fewer. It got H3 +5.6
  points (Holm p 0.0078), with halves +5.2 (p 0.016) and +6.1 (p 0.027), so the reading "follows which position is
  stated". If it also stays put after the greeting at 50% of moments, the reading is "all three hold". The other is the
  mirror and read "moves away". The cause: on these maps the nearer stated spot tends to lie in the direction of the
  habit.
- **The fix, chosen by Claude** (the re-check's option (a)): F is drawn at T's distance from the listener. Its route
  takes exactly as many steps as T's, and its gap beyond the view edge is within 0.5 cells of T's. Its toward
  directions must differ from T's. A moment with no such candidate has no false position and is not eligible (check
  6). Sections 3 and 4; `same_distance()`, `at_true_distance()`, `false_position()`, `moment_at()`,
  `select_moments()`, the select command.
- **The old draw** stays behind a flag (`--old-draw`, `draw="old"`), only to repeat the earlier checks. Each moment
  records which draw made it, and the report prints it. Re-run with these tools, the old draw gives the earlier
  check's 345 moments field for field (apart from the new fields), the same texts, the same script answers, and the
  re-check's 8 hits.
- **Why these tolerances.** Route steps are whole numbers, so they match exactly. On the check (one game a map), an
  exact gap match left 23 moments, a match within 0.5 cells 54, and within 1 cell 93. Half a cell is the closest match
  that keeps a sample worth running. It leaves F's gap smaller than T's at 21 of the 54 moments and larger at 10, by at
  most half a cell.
- **Evidence** (section 11): with the plan's draw, 54 moments on 22 maps; K0-K4 pass. The rebuilt screen (1,276
  listeners) and a wider one (10,384) find no listener with a "follows" or a "moves away" reading. Every route-steps
  listener gives H3 and both halves exactly 0 at every moment. The re-check's listener (1) gives exactly 0, with or
  without staying put after the greeting. On 54 moments the screens see little, so the main evidence is the rule
  itself.
- **What it costs.** About 130 counted moments are expected, against about 380 before (a rough guess; sections 3, 7,
  8 and 12). A 10-point H3 then needs more moments than this to be detected at the reader's spread.
- **Text made true.** Section 4 now says why F is drawn at T's distance, what the rule leaves and what it costs.
  Section 7's "Why H3 is needed" uses the new check's numbers, and "Why H3's two halves are still required" replaces
  "Why H3's two halves are needed". The "all three hold" reading claims only that the answer goes toward whichever of
  the two positions is stated, at the same distance. "H1 and H3 hold, H2 does not" no longer names the distance.
  Sections 6, 8, 9, 10, 11 and 12 carry the new numbers. Sections 14 to 16 say that section 17 wins where they differ.

**The two-halves rule of round 2: kept.** The new draw removes the distance cue at its source. The halves rule now
guards against what the draw leaves: a gap difference of up to half a cell, and features it does not match, such as
the distance from the teammate's tank (in the wider screen, such a listener reached H3 -9.3 points, with both halves
below 0 but neither near p < 0.05). The rule can only make a "follows" or a "moves away" reading rarer. For a listener
that follows the stated position, both halves rise together (the reader: +72.2 and +70.4 points), so the rule costs
little power. Without it, a "follows" reading would rest on the draw alone.

**Smaller.**
- Section 16 said the negative verdict is withheld "about 10%" of the time when Haiku ignores the numbers. It is at
  most about 10%: the two halves rise and fall together, and the exact test is conservative. Section 16 now says so.
- "Ruled out" for H3 now also needs the interval's lower end above -10 points (the re-check's optional item). The
  negative verdict then says that H3 is within 10 points of 0 either way. This can only make the negative verdict
  rarer. With the old draw, it changes neither of the two made-up listeners that got the verdict (section 11). Section
  7; `h3_reading()`, `verdict()`.
- Two readings said "perhaps only on how far away the stated enemy is". They now say the answer depends on the stated
  numbers in some other way (section 7; `verdict()`).
- The report also prints the route steps of T and F, and at how many moments F is at T's distance.
- Section 4's example is now a moment of the plan's draw (both boxes 3.2 cells beyond the view edge, both 7 steps).

**Tests.** 36 pass in about 26 s at low priority (32 before): 4 new, 9 changed.
- New, on a hand-made map: the tolerances are 0 steps and 0.5 cells; every candidate the draw keeps is at T's distance
  and the others are not; the draw never takes one with T's directions; a moment with no such candidate has no false
  position.
- Changed: the games test plays 7 maps at R = 8 (before: 2 maps at R = 6), draws the moments with both draws, and
  checks F's distance with the scripted reader's own route search. The distance-listener test now shows that with the
  plan's draw, route-steps listeners give exactly 0 and gap listeners differ only where the gaps differ, and that with
  the old draw some route-steps listeners get a "follows" reading again. The readings tests use the new wording and the
  lower end of "ruled out".
- Broken on purpose, in memory only: with the distance rule off (no tolerance), 6 of the new tests fail; with the gap
  not matched, 4; with the route steps not matched, 4; with the matched draw falling back to T's directions, 2; with
  "ruled out" for H3 checking only the upper end, 1. Round 2's four rules, swapped back, still make 4, 5, 2 and 2
  tests fail.

**Decided in this round.** How to close the distance cue: Claude chose to draw F at T's distance, the choice section 16
had left open to the author. It costs $0 either way. The author can still ask for the other way (keep the old draw and say
plainly that a habit set off by distance can still read as "follows") before the commit.

**Still waiting for the author** (not changed by this round):
- The gate for any Haiku re-ask: Option A (the scripts' gate only) or Option B (also A3a's gate, under which the
  re-ask would almost certainly never run). Section 9; Option B applies until the author decides.
- The partial-view wording and the three message versions, including N as a greeting outside the "seen:" template
  (sections 4 and 9).
- Running Haiku on the subscription with the token on the Duke cluster (sections 8 and 9), and the author's yes to the
  run itself.

---

## 18. Amendment: the author's gate choice and the laptop route (Mon 14 Dec 2026, written about 11:04 pm ET)

Written before any counted moment was drawn and before any model was asked. Sections 1 to 17 are unchanged; where they
differ from this section, this section wins.

**The re-ask is back.** It was dropped on Mon 14 Dec, about 11:20 am ET, with A3c, A7a, A7c and A9. At about 10:55 pm
ET the same day, the author revived it in chat, as the paper's best chance of an LLM positive result for using a
teammate's messages. A7c (Sol) stays dropped; this amendment does not revive it.

**The gate is Option A (section 9).** The author chose it: Haiku is re-asked once the scripted re-ask passes K0-K4 on
the counted moments. A3a's gate is not needed. (A3a's win test failed, so under Option B the re-ask could never run.)
The result then speaks to S5, whether Haiku uses facts in messages. It does not add to P, the positive side, because
A3a's gate did not pass (section 9, "What the choice changes").

**Where Haiku runs.** On this laptop, not on Duke (Duke access is closed). Each answer is one call of the Claude Code
command line on the author's Claude subscription, through the harness's command-line player
(`python/battle_city_bench/llm/claude_cli.py`), exactly as in the re-ask of 14 Dec
(`results/2026-12-14-plan-removed-reask/tools/probe5.py`): claude-haiku-5-5 at medium effort, safe mode, no tools, the rules as the whole system prompt,
the answer format of prompt 1.2-pv-talk (with its message field), no saved session, an empty working folder, every
API-key variable removed from the call's environment, 4 calls at once, under `nice -n 10`. The command line's own
sign-in on this laptop is used; no token is copied to any other machine. $0 is billed. This replaces the Duke route of
sections 8 and 9.

**The runner** is `tools/pv_haiku.py`, written now, after K0-K4 pass, and before any model is asked. It reads the
`prompts.jsonl.xz` the scripts answered, sends each version's logged rules and text unchanged, and writes one answer a
moment and version. Its dry run goes through a stand-in for the `claude` program, built on the November re-asks'
stand-in: it checks every call (command, model, effort, environment, empty folder, answer format against the text) and
plants a known effect, and the report must recover it. No model is asked in the dry run.

**The games for the draw** are played again on this laptop (section 10, step 2), one variation at a time (35 games),
under `nice -n 10`, into a scratch folder outside the repo, with the code that played A3a's practice games
(`--code python`; the code lists of the practice games match today's files except `prompt.py`, whose only change since
is `VIEW_CELLS = 8`, the frozen window). The identity check (section 10, step 3) still must give 0 differences.

**Still needed before any Haiku answer** (section 9, unchanged apart from the route):
- the author's OK on the partial-view prompt wording (paper plan section 9, item 6);
- the author's OK on the three message versions, shown with whole example texts at a counted moment, including that N is
  a greeting outside the "seen:" template;
- the author's yes to the run itself (the sample of 12 moments first, then the rest), with its subscription use stated.
If the author changes the wording, section 3 ("If the wording changes") applies: the games are played again, the
identity check repeated, and the moments drawn again, before any model is asked.

## 19. Amendment: Sol at the same moments (Tue 15 Dec 2026, written about 8:05 pm ET)

Written before any Sol answer. Sections 1 to 18 are unchanged; where they differ from this section, this section wins.

**Why.** Haiku's re-ask (section 18) found all three tests holding (README). A blind review of the paper's story
(`research_notes/blind_review_2026-12-15.md`, point 3) asked whether a stronger model does the same. Sol's earlier
talk null came from staying put (`results/2026-12-14-plan-removed-reask`), a choice Sol makes in only 3-4% of answers,
so that measure could not show whether Sol uses its teammate's messages. Heading toward the stated spot does not depend
on staying put. This is the A7c step of section 8, revived by the author's yes; section 18's "A7c stays dropped" no
longer holds.

**The author's yes:** Tue 15 Dec 2026, between 7:39 and 7:56 pm ET ("yes to all"), for about $2-3 of the AWS credit.

**What is asked.** GPT-6.1 Sol answers the same 159 counted moments in the same three versions (T true, N the
greeting, F false), once each: 477 answers. The texts are the saved rules and turn texts of `outputs/prompts.jsonl.xz`,
unchanged, each checked against the hash the draw recorded, as for Haiku. No moment is added, dropped or drawn again.

**How Sol is asked** (`tools/pv_sol.py`): the settings of the 14 Dec Sol re-ask, which are the paper's Sol settings.
- Amazon Bedrock's OpenAI-compatible route (`https://bedrock-runtime.us-east-1.amazonaws.com/openai/v1`), model
  `global.openai.gpt-6.1-sol`, through the harness's OpenAI player;
- reasoning effort medium; at most 2,048 output tokens (the paper's Sol setting; the bill counts only the tokens used,
  and at 4 requests at once the reserved amount is far below any rate limit, so a lower cap would only risk cut answers);
- the answer format as a strict schema, prompt 1.2-pv-talk's, with its message field;
- the rules marked for Bedrock's prompt cache with a steady cache key; in each batch the first request of each rules
  text goes alone, then the rest, 4 at once (the 14 Dec setting: 1,155 answers, 0 retries); nice 10;
- a short-lived key made from the author's own `aws login` sign-in, written to a private file every 3 minutes and read
  before every request; the file is deleted after the run.

**Predictions, written now.** The predictions, tests and readings of section 7 apply to Sol unchanged: H1, H2 and H3
on the measure of section 5, H3's two halves as conditions of its reading, every test the exact two-sided sign-flip
test with the map as the unit, 95% intervals from 10,000 resamples of the maps, Holm over Sol's own family {H1, H2, H3},
and the same readings (`verdict()`), including those for an H3 below 0 and for a negative verdict. Claude's guesses
(not tests): H3 +15 to +45 points with both halves above 0, since a stronger model that is told where an unseen enemy
is should drive there; H1 and H2 +5 to +30; staying put below 5% in every version, so its secondary contrasts stay
near 0. The other outcome is also plausible: Sol almost never wrote about its teammate's messages in the full-view
re-ask (0.3% of plans), so H3 within 10 points of 0 would not surprise.

**Size and power.** 159 moments on 32 maps, 477 answers; no more can be drawn from these games. With Haiku's spread,
about 14, 13 and 10 points were detectable for H1, H2 and H3; Sol's depend on its own spread and are reported.

**Batches, each read before the next** (by the draw's random order, the moments' rank): the sample is the draw's
sample, Haiku's 12 moments (36 answers); then ranks 12-85 (74 moments, 222 answers) and ranks 86-158 (73 moments, 219
answers). Reading a batch means the counts (errors, models, cost, cached tokens, unusable answers) and answers in full.

**Stop rules.**
- Validity, as section 8: new requests stop at the first error left after the player's retries, an answer from
  another model, an answer the price table cannot price, or a text that differs from the saved one. An outcome is
  never a reason to stop. An answer Sol gave that cannot be used (cut at the token cap, a refusal, a reply outside the
  format) also stops the batch, but it is an outcome: it is kept, heads nowhere (section 5), and is never asked again.
  Only a request that got no answer from Sol (a failure after the retries, or an answer from another model) is asked
  again when the batch resumes; answers from another model are never counted.
- Spend: the author's hard stop is $4.00 for all of Sol's answers together. New requests stop once the logged cost
  reaches $3.80, so requests in flight (at most about $0.05 each) cannot pass $4.00. If the sample projects the whole
  run above $3.50, the run stops and is reported before the rest. Expected: about $0.005 an answer, about $2.40 in all
  (the 14 Dec Sol re-ask: $5.95 for 1,155 answers, $0.0052 an answer). Payer: the AWS credit, through
  Bedrock; costs from the harness's price table (`python/battle_city_bench/llm/pricing.py`).

**Never pooled.** Sol's answers are their own listener ("sol"), in their own files (`outputs/answers_sol_*.jsonl`),
with their own report (`outputs/report_sol.txt`). They are never pooled with Haiku's. Sol and Haiku are compared side
by side only; no test of their difference is planned.

**Checks before any request** (free; `outputs/dryrun_sol.txt`): a stand-in for the OpenAI client checks every request
(model, effort, output cap, schema, rules for the tank the text names, cache mark and key, a saved text, no other
argument) and answers with every field of the answer format and of Bedrock's reply; the dry run must recover the
planted effect exactly; broken stand-ins (another model, errors, the token cap hit, a high cost, a wrong setting) must
each stop the run, and resuming after each must ask again only requests without a Sol answer; an independent
review of the runner (between 8:05 and 8:09 pm ET) found no blocking issue, and its three small fixes are in; and a second script written apart from `pv_reask.py` (`tools/pv_sol_recount.py`) recounts the key
numbers.
