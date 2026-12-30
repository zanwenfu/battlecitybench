# A1: claims table, prior work and free re-analyses (Mon 7 Dec 2026, 7:55-9:05 pm ET)

**The question.** This folder is addition A1 of the paper plan (`docs/paper_plan.md`, section 6). It asks three things:
1. Is each claim of the plan (section 3: S1-S5, T1, T2) stated only from planned, held-out or replicated tests?
2. Which earlier papers teach the same lessons, and what is new in our study?
3. What do the free re-analyses that these claims need show?

The paper's question (approved 7 Dec evening): "When can a game score show an LLM agent's skill, teamwork or use of a
teammate's messages, and how many games does each comparison need?" It is studied in Battle City.

**Cost.** None. Saved data and web pages only. No model was called, no game was played, nothing ran on the cluster.
Each laptop run took under 30 s at low priority.

**Status.** DRAFT, checked once. A fresh reader checked the folder against its sources (finished 8:50 pm ET; see
"Fresh-reader check" below), which is the plan's success test for A1. It listed 24 items: 23 are now fixed or
confirmed, and one (the size and licence of the Hanabi records) stays unverified. The four parts are still not merged
(see "Gaps and limits").

## Files

| File | What it holds |
|---|---|
| `claims_table.md`, `claims_table.csv` | One row for each claim and for each number the main text would state: 128 rows, 112 of them for the main text, 14 columns (claim, test, label, effect with its 95% interval, p, Holm in its own family, Holm in the 42 planned tests, source folder, draft block, place, flag, note). Flags: VERDICT LACKS TEST, LABEL IN TEXT, MISSING, CHECK. The `.md` file starts with a summary of every flagged row. |
| `prior_work_table.md` | For each verdict and each of the three tools: earlier work with the same general lesson, and what is new here. Also corrections to our notes, an UNVERIFIED list, and the about 55 sources opened. |
| `reanalyses.md` | Three free re-analyses. Their rules were written at 8:22 pm ET, before anything was computed: (a) which pairs of agents the solo score tells apart, hints on and off; (b) each model against players with no model held to that model's own answer delays; (c) lost bases beside standing still in the talk games, and whether requests to hold come before lost bases. |
| `t1_t2_and_nulls.md` | T1 (how the top two's lead moves with the setup), T2 (how many games each comparison needs), and N, about 60 lines on planned tests that came out null or inconclusive, each with its folder and its place in the paper. |
| `tools/s1_pairs.py`, `tools/s2_own_delay.py`, `tools/talk_holds.py` | The scripts for re-analyses (a), (b) and (c). |
| `tools/rows.py`, `tools/make_table.py` | Build `claims_table.md` and `.csv` (`python3 -I tools/make_table.py .` from this folder). |
| `tools/t1_edge_check.py`, `tools/t2_solo_pairs.py` | The T1 p values with Holm, and the games needed for each solo pair (`t1_t2_and_nulls.md`, "computed here"). |
| `tools/holm_check.py` | Recomputes Holm over the 42 planned tests from review2-checks. |
| `tools/s2_order_corr.py` | The real-time order correlations of claims-table row S2.6 (+0.27, +0.70, +0.54), with exact p. |
| `outputs/` | Their outputs: `s1_pairs.*` (every pair, both conditions, kills and wins), `s2_own_delay.*` (one row per setting, ready for the S2 figure), `talk_holds.*`, `t1_edge_check.txt`, `t2_solo_pairs.txt`, `holm_check.txt`, `s2_order_corr.md`. |

The four scripts first written in a session scratch folder (`rows.py`, `make_table.py`, `t1_edge_check.py`,
`t2_solo_pairs.py`) and `holm_check.py` were copied into `tools/` after the fresh-reader check. Re-run here, the T1,
T2 and Holm checks give the numbers the check got; `make_table.py` rebuilds the table with the fixes listed below.

## Labels

The plan's labels (section 3):
- **Planned:** the plan was committed to git before the data were read.
- **Held out:** tested on data not seen when the claim was made.
- **Replicated:** repeated on new games.
- **Exploratory:** found after looking at the data.
- **Descriptive:** a count with no test.

The rule: a main-text verdict rests only on planned, held-out or replicated tests. An exploratory number in the main
text carries its label, or it moves to the appendix.

The claims table reads "planned" strictly: the measure **and its direction** were committed first. Where a plan fixed
a measure but no direction, the row says so. Every re-analysis in this folder is exploratory, because the data had
been seen, even though its rules were written before it was computed.

## Findings that change claim wording

1. **S1: the solo score does not split into clean tiers** (re-analysis a; exploratory; Holm over 21 pairs).
   - With hints on, the top two are clearly above the other five (+4.9 to +7.0 kills a game over the middle four),
     and Jev is clearly below all six LLMs. Sonnet, Haiku and Luna are within 0.3 kills of each other.
   - GLM is below Sonnet (+1.87 kills, +0.76 to +3.01; Holm 0.018), but not clearly below Haiku or Luna (Holm 0.069 and
     0.057). So neither grouping fits exactly: not GLM with the middle three, and not GLM on its own.
   - With hints off, the groups change. GLM falls to Jev's level (-0.58, -1.64 to +0.56; GLM has 36 games), and Sonnet
     falls below Luna (-1.79, -2.99 to -0.60; Holm 0.040). The top two stay clearly above everyone (+5.9 to +13.6).
   - So "broad tiers, with hints on and with hints off" must be reworded. Also, no pair test was planned. The planned
     support is narrower: Opus and Sol lead the hunting script by +4.34 (+3.07 to +5.57) and +4.10 (+2.59 to +5.65)
     (guess H3 held), and the hints-off group test.
2. **S1: "about 4.5 kills over the hint follower" is exploratory.** Quote the planned lead over the hunting script
   (item 1) as the verdict.
3. **S1: the "61%" depends on how kills are sorted:** 32% to 61% across six sortings. Quote the range. The "49% in the
   free-for-all" is not the held-out result: that prediction (at least half) failed by a point. The held-out result
   is that the top two make more kills the hints did not point to: +0.64 a game (+0.42 to +0.88).
4. **S2: below the never-moving tank, labelled descriptive.** Every agent scores 3.9 to 8.5 kills below the tank at
   the fixed delay nearest its own, on 7 of 7 main settings and 11 of 11 settings, each clear after Holm (re-analysis b
   now gives these p values). The 13 Nov plan fixed the measure but no direction, and the plan's "Drop planned" means
   only the drop from turn mode to real time. The fresh reader confirmed this, so `reanalyses.md` now says
   descriptive too (it first said planned).
5. **S2: "a delay alone does the same" holds in full for only one of four searches.** The search that knows only the
   rules text and must think within the delay is below the tank on 7 of 7 main settings. The other three are below it
   on 6, 6 and 2 of 7. The search without enemy plans, thinking freely, is even +2.09 kills above the tank on Jev's delays (not clear;
   Holm 0.15).
   The paper must name the player it means. No hand-written script was ever played on a model's own delays.
6. **S4: three numbers need their labels or a new wording.**
   - The 14.3-point gap between two teams that never plan together is descriptive (+1.9 to +26.7).
   - The equal-computation result (+11.4 points, +1.0 to +21.9) is exploratory, and its exact test gives p 0.064.
   - "They still win 11.4 points more" (the heeding scripts over the search team, both holding fire) has an interval
     that includes zero (-23.8 to +1.0 for search minus scripts; p 0.11). Reword it or move it to the appendix.
   - State each tie by its own interval. The stronger-search tie is -10.5 to +10.5 in its own folder. Two later folders
     give -11.4 to +10.5; use the origin folder's.
7. **S5: "a tank follows its teammate's text" is not true as written.** The content-free test replaced every line in
   the message list, the tank's own lines too. The tank's own lines raise standing still about as much as its
   teammate's (+1.0 points, -2.1 to +4.2). Say "follows the text of the messages it reads".
8. **S5: no sign that hold requests come before lost bases** (re-analysis c; exploratory).
   - Talking teams lost the base in 25 of 105 games, against 15 (+9.5 points, +1.0 to +19.0; exploratory). These are
     the 18 Nov numbers, reproduced exactly.
   - Hold requests are rare: 3.8% of the times a tank read its teammate's message.
   - In the last 10 s before a lost base, 2.5% of those reads were hold requests, against 4.4% at the same times in
     games that kept their base (-1.9 points, -3.1 to -0.2). With windows of 5 s and 20 s, the difference is not
     clear. So the extra lost bases are not explained by requests to hold just before the loss.
9. **T1: "shrinks by about a third under the new rules" is not a verdict.** Across the five setups, with Holm's
   correction (scratch script, not yet saved), only two changes stay clear:
   - hints off: +2.86 kills (+1.63 to +4.10), Holm p 0.0011;
   - real time: -4.23 (-6.13 to -2.33), Holm p 0.00087.

   The drops under 30 bullets and the standing-still rule are clear alone (p 0.021 and 0.037), but not after Holm (p
   0.063 and 0.074). The plan fixed no direction for these changes. Label T1 "planned measure, direction not
   predicted". The T1 row of the claims table still says "planned" and keeps the old wording; this finding supersedes it.
10. **T2: these are power calculations, not tests.** Say so in the text, and label the close-pair figure exploratory.
    - 105 paired games detect 12-18 points of team wins. A true 10-point gap needs 160-360 paired games.
    - Talk's effect on wins would need about 490 games. Its effect on standing still shows in a handful of Haiku
      games, or about 19 of Luna's.
    - A close head-to-head pair needs 50-300 games. The four close solo pairs would need about 2,300 to 16,500 games
      a model.
11. **What is new is smaller than plan section 4 says** (prior-work table; changing section 4 needs the author's yes).
    - Re-asking with the message's author changed is not a new design. "Cheap Talk Stabilizes Strategic Interaction in
      LLM Agents" (arXiv 2609.16270, Sep 2026) does it at 38,400 saved decisions, in matrix games with small models.
    - The delay-only control has a close precedent outside LLMs: Shin et al. (arXiv 2610.04810, Oct 2026), in ViZDoom.
    - The general lesson of the real-time verdict is published (GameDojo, ROAR).
    - The reference team at equal computation is still new in games, though its lesson is known outside games.
    - We found no published games-needed counts for team or talk comparisons.
12. **Smaller fixes** (each on its row in the claims table):
    - The two-machine replay covers only games before the 8 Nov evening. A2 must finish before the paper says "every
      game".
    - The 76% of shown targets still in line within 1 s is mostly Jev's shots (250 of 261). Without Jev it is 45% of
      11 shots.
    - The changes-table README says the models are "4.0 to 7.2" kills below the tank; its own output gives 3.9 to 8.5.
    - Two numbers have two versions: the held-out "nearer the eagle" (-1.5 or -1.64 cells), and Haiku's talk rise on
      the 35 games Luna also played (+15.4 in the paper and the talk-replication README; +15.3 in the talk-test README
      and review2-checks).
    - The held-out standing-still gap (+14.3) has two intervals: +9.7 to +19.0, or +9.5 to +19.0.
    - review2-checks section 6 has two stale rows: the stronger-search tie, and talk-wins' detectable size (28.6 is
      the 35-game value; at 105 games it is 12.3).

## Fresh-reader check (7 Dec 2026, finished 8:50 pm ET; fixes applied by 9:05 pm ET)

**What it did.** An independent, read-only check of every number in `claims_table.md`, `t1_t2_and_nulls.md`,
`reanalyses.md` and draft block VI.103 against its stated source, and of the prior-work rows against their pages.
- About 120 of the 128 claims-table rows checked number by number; every row not fixed below matches its source.
- Holm over the 42 planned tests recomputed: 13 stay below 0.05, every value within 0.02 of the listed one.
- Re-runs: `s1_pairs.py` and `s2_own_delay.py` give byte-identical outputs; `t1_edge_check.py` and `t2_solo_pairs.py`
  give every number quoted. `talk_holds.py` was not re-run (it unpacks about 300 MB of archives); its c1 numbers match
  review4-checks exactly.
- Prior work: 61 quotes found word for word in the raw page text; authors, versions, dates and venues match for all 49
  arXiv entries except one title.

**Fixed or confirmed** (the check's 24 items, in its order; file, then what changed):
1. Claims table M.1: the replay sum is 4,664 + 9,237 search-player games (6 Nov) + 6,909 = 20,810; the 6 Nov search
   games were in the two-machine check, so the note now names only the search games played after 8 Nov.
2. `t1_t2_and_nulls.md`, solo clear pairs: top two against the middle four are 4.9 to 7.0 kills apart and need 6 to 25
   games; the detectable size is 1.4 to 2.4 (1.7 to 2.4 for pairs with Opus or Sol), from `outputs/t2_solo_pairs.txt`.
3. Prior work, Cheap Talk: 13.1 is the agent's own text shown as the partner's (the partner's real message: 12.9);
   what matters is the speaker the text is shown as, whoever wrote it.
4. `reanalyses.md`, wins: Luna does separate from Jev (+0.16 wins a game, Holm 0.0027); Sonnet, Haiku and GLM do not.
5. Draft VI.103: the missing rows were S1.17 and S2.6, not "+0.70 and +0.54" alone.
6. Claims table S4.4 and S5.1: the games-needed counts are in T2.3, not T2.4.
7. Claims table S2.6: comparison.md gives +0.27 with no p. The three correlations and their exact p values now come
   from `tools/s2_order_corr.py`: +0.27 (p 0.56), +0.70 (p 0.13), +0.54 (p 0.30), the values the check found. S2.6 is
   no longer MISSING.
8. Claims table S3.5: source now includes `results/2026-11-09-opponents-plans` (maps 20 to 8, p 0.036).
9. Claims table S5.9: source now includes `results/2026-11-17-authorship-probes` (A - F +7.5).
10. Claims table S5.20: +15.3 in the talk-test README and review2-checks, +15.4 in the talk-replication README and
    the submitted text.
11. Jev's real-time interval: -1.40 to +1.46 (the cited 4 Nov statistics) in both files.
12. `t1_t2_and_nulls.md` and claims-table T2.6: clear head-to-head pairs reach 95% between 2 and 16 duels (1 to 8
    maps), not 4 to 16; Sol over Jev needs 1 map. The games-planning README's "2 to 8 maps" is wrong in the same way.
13. `t1_t2_and_nulls.md`, 9 games an arm: 38% on the same maps, 61% on different maps.
14. `t1_t2_and_nulls.md`: the hint follower is compared at the nearest fixed delay, not at each model's own delay.
15. `t1_t2_and_nulls.md`: the stronger-search tie detects 15.0 by the file's own rule (the folder states 15.5).
16. `reanalyses.md`: "below the never-moving tank" is labelled descriptive, not planned (finding 4 above).
17. Prior work: the title is "Establishing Best Practices for Building Rigorous Agentic Benchmarks".
18. Prior work: Schedule-Rank-Profile has 15 raters in all, 3 to 15 for each game (median 8.5).
19. Prior work: ROAR uses 20 seeds only on the cooperative and single-agent levels; the other levels play lineups with
    five seeds each.
20. Prior work: the Sparks quote is about each player configuration (40 games a model in all).
21. Prior work, correction 4: the note's "naming BattleAgentBench among five" is right; "they" in the quoted sentence
    are the five benchmarks of the sentence before.
22. Prior work: the "airline" part of the 38% claim is confirmed in the full text; off the UNVERIFIED list.
23. Prior work: MindGames' 18,915 Codenames rows are confirmed (6,482 games, 18,915 player trajectories).
24. Still unverified: the Sparks "92,923 turns" and its data licence.

Also done after the check: the 4 Nov statistics do list Sonnet and GLM as not separated (`reanalyses.md` now cites the
table), and the four scratch scripts and `holm_check.py` are saved in `tools/`.

**Not checked by the fresh reader:** the duel-count note (54 + 8 duels); the game facts in S4.19; GameDojo's "no
Battle City results on their own"; ROAR's "ties the best model at 40 ms" (the bot is in a different table from the
five main models); the ICLR proceedings pages for lmgame-Bench and Wen et al.

## Gaps and limits

- **One fresh reader has checked the folder** (above). It did not re-run `talk_holds.py`, and the items under "Not
  checked" stay open.
- **The four parts were written at the same time, so they are not yet merged.**
  - The claims table still marks the hints-off tiers as MISSING (row S1.17), and the S2.2 rows as having no p value.
    Re-analyses (a) and (b) now supply both.
  - Its T1 row does not yet reflect the Holm check in `t1_t2_and_nulls.md`.
- **Still missing:** the S2 figure (its data are in `outputs/s2_own_delay.csv`) and the outside rows of T2 (A5 and
  A6). The real-time order correlations (fix 3 of the plan) are now computed (row S2.6; exploratory, none clear).
- **Some sources give no interval or p value:** the 81.7% replication has no interval. The T1 changes had no p values
  in their folder; `outputs/t1_edge_check.txt` now gives them.
- **Prior work.** All 61 quotes are now checked word for word. Eight newer papers were still read on their abstract
  pages only. Four venues and one fact (the licence and size of the Hanabi records) stay UNVERIFIED.
- **Small data notes:**
  - For Luna at medium effort, `comparison.md` states 15.5 s an answer, but its delay file averages 15.9 s. The nearest
    fixed delay (16 s) is the same either way.
  - The hints-off GLM pairs rest on 36 games.

## Where it goes

Draft block `paper/draft.md` VI.103. Catalog row in `docs/results_catalog.md` (Statistics and game counts).
