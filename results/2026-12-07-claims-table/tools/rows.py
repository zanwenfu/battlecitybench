# Rows of the claims table (Mon 7 Dec 2026; fixed after the fresh-reader check, 8:50 pm ET). Every number is copied
# from the named source; nothing is recomputed here.
# Fields: id, part, claim, test, label, effect (95% interval), p, Holm in own family, Holm in the 42, source, draft, place, flag, note

R = "results/2026-"
ROWS = []


def row(id, part, claim, test, label, effect, p, holm_own, holm42, source, draft, place, flag="", note=""):
    ROWS.append(dict(id=id, part=part, claim=claim, test=test, label=label, effect=effect, p=p, holm_own=holm_own,
                     holm42=holm42, source=source, draft=draft, place=place, flag=flag, note=note))


# ---------------------------------------------------------------- MAIN CLAIM
row("MAIN", "Main claim",
    "In one tank game that replays exactly, checks against players of known ability show four things. The solo score "
    "tells apart only broad tiers of skill, with hints on and with hints off. Head-to-head ranks mostly repeat the solo "
    "order. In real time every model scores below a tank that never moves, and so does a scripted player under a fixed "
    "delay; this is about the level of the scores, not the order of the models. At the usual numbers of games, team "
    "wins and the effect of a message channel on wins cannot be credited to coordination without a reference team that "
    "does not coordinate.",
    "The rows below", "Mixed (see each part)", "See S1-S5, T1, T2", "", "", "",
    "docs/paper_plan.md section 3", "", "main",
    "VERDICT LACKS TEST (in part): the tiers (S1), 'below a never-moving tank' (S2) and the 14.3-point gap behind S4 "
    "rest on exploratory or descriptive numbers; see those rows.",
    "Wording follows the plan's main claim with the section-3 fixes applied (hints on and off; level, not order).")

# ---------------------------------------------------------------- S1 SOLO SCORE
row("S1", "S1 Solo score",
    "With hints on (the main measure), the solo score shows skill only between broad tiers: Opus and Sol first; "
    "Sonnet, Haiku and Luna next; then GLM; then Jev. The order inside a tier is not settled. With hints off, Opus and "
    "Sol lose no measurable kills, the weaker five lose more, and the top two's lead grows.",
    "Rows S1.1-S1.20", "Mixed: tiers exploratory; top two above the hunting script planned; hints-off group test "
    "planned after most games were seen (holds on 138 fresh games)", "See rows", "", "", "",
    "see rows", "draft §9, §18, VI.4, VI.7, VI.12, VI.31, VI.32", "main",
    "VERDICT LACKS TEST (in part): the tier structure comes from exploratory pair tests (S1.2, S1.3) and resampling "
    "(S1.4); kills were chosen as the main measure after the data were seen. The hints-off tier verdict is not yet "
    "computed (S1.17).",
    "Planned parts: S1.6 (top two above the hunting script, guess H3 held) and S1.14-S1.15 (hints-off group test).")

row("S1.1", "S1 Solo score",
    "Kills a game alone, 105 games each: Opus 15.7, Sol 15.4, Sonnet 10.5, Haiku 10.4, Luna 10.2, GLM 8.7, Jev 4.7. "
    "Games won: 54, 49, 8, 11, 18, 4, 1. Reference players: the game's autopilot 15.1 kills and 41 wins; the hint "
    "follower 11.1 and 12; the turret (never moves, always fires) 9.2 and 9.",
    "None (counts)", "Descriptive (the runs were planned; kills chosen as the main measure after the data were seen)",
    "Opus 15.69 (14.64 to 16.72); Sol 15.45 (14.38 to 16.50); GLM 8.67 (7.61 to 9.69); Sonnet 10.53, Haiku 10.43, "
    "Luna 10.24, Jev 4.67", "", "", "",
    "results/paper/per_game.csv; " + R + "11-02-opus; 11-02-sol; 11-02-glm5; 11-02-jev; 11-01-allmaps; 11-02; 11-04-baselines",
    "draft §9, VII.1", "main (table)", "",
    "Jev is a commercial decision model, not an LLM; never call it one (fix 7).")

row("S1.2", "S1 Solo score",
    "Opus and Sol cannot be told apart in kills, and each is clearly above every other agent.",
    "Exact sign-flip by map, kills a game, all 21 agent pairs", "Exploratory",
    "Opus minus Sol +0.24 (-1.07 to +1.54); Opus or Sol minus a middle model +4.91 to +5.45 (every interval above 0)",
    "Opus-Sol 0.74; top two vs every other agent <0.0001", "Holm over 21: Opus-Sol 1.00; top two vs others <0.001", "",
    R + "11-08-review-followups (order_stability.md)", "draft §9", "main",
    "VERDICT LACKS TEST: exploratory pair tests; carry the label in the text.")

row("S1.3", "S1 Solo score",
    "Sonnet, Haiku and Luna cannot be told apart. GLM is a step below them, clearly so only against Sonnet. Jev is "
    "clearly below all six LLMs.",
    "Exact sign-flip by map, kills a game, all 21 agent pairs", "Exploratory",
    "Sonnet-Haiku +0.10 (-0.80 to +1.04); Sonnet-Luna +0.30 (-0.64 to +1.29); Haiku-Luna +0.19 (-0.83 to +1.19); "
    "Sonnet-GLM +1.87 (+0.77 to +2.99); Haiku-GLM +1.76 (+0.46 to +3.05); Luna-GLM +1.57 (+0.49 to +2.68); "
    "GLM-Jev +4.00 (+3.02 to +5.05)",
    "0.84, 0.57, 0.73; Sonnet-GLM 0.0026; Haiku-GLM 0.014; Luna-GLM 0.0095; Jev pairs <0.0001",
    "Holm over 21: middle pairs 1.00; Sonnet-GLM 0.018; Haiku-GLM 0.069; Luna-GLM 0.057; Jev pairs <0.001", "",
    R + "11-08-review-followups (order_stability.md)", "draft §9", "main",
    "VERDICT LACKS TEST: exploratory pair tests.",
    "The plan's 'middle four' puts GLM with the middle three; the tests here say GLM is a step below, firm only "
    "against Sonnet. Pick one grouping and say why.")

row("S1.4", "S1 Solo score",
    "The full order of the seven agents holds in only 20.5% of resamples of the maps; the tiers hold.",
    "10,000 resamples of the 35 maps (seed 1); Kendall's tau with the table's order", "Exploratory",
    "20.5% of draws keep the full order; median tau 0.905 (0.619 to 1.000); GLM 6th in 99.4%, Jev 7th in 100%",
    "", "", "", R + "11-08-review-followups (order_stability.md)", "draft §9", "main",
    "LABEL IN TEXT (fix 2): exploratory.")

row("S1.5", "S1 Solo score",
    "Opus and Sol score well above the hint follower: about 4.5 kills a game.",
    "Paired by map, model minus the careful hint follower (11.06 kills)",
    "Exploratory (the comparison with this script was not planned; results/2026-11-12-numbers)",
    "Top two +4.51 (+3.34 to +5.66); Opus +4.63 (+3.55 to +5.68); Sol +4.39 (+2.86 to +5.95)", "not computed",
    "", "", R + "11-14-model-vs-script (Part A, outputs/close.txt); 11-12-numbers", "draft VI.31, VI.7", "main",
    "LABEL IN TEXT: the plan calls this lead 'planned'; the planned version is S1.6 (against the hunting script). "
    "Quote S1.6 as the verdict, or label this one exploratory.")

row("S1.6", "S1 Solo score",
    "Opus and Sol score 4 to 6 kills a game above every hint-following script, including the stronger hunting script.",
    "Paired by map, model minus the hunting script (11.34 kills); guess H3 (+2.5 to +4.5) committed before the games",
    "Planned (H3 held)",
    "Opus +4.34 (+3.07 to +5.57); Sol +4.10 (+2.59 to +5.65); above every script +4.1 to +5.7", "not computed",
    "none applied", "", R + "11-14-stronger-script (outputs/table1-6-8/band.txt)", "draft VI.32", "main", "", "")

row("S1.7", "S1 Solo score",
    "Sonnet, Haiku and Luna sit inside the range of five hint-following scripts (10.0 to 11.3 kills a game): none is "
    "clearly above or below any of them. They are not shown to be within 1 kill of the careful script; each is within "
    "about 2.",
    "Paired by map, model minus each script; guess H2 (each below the hunting script, at least two clearly) committed "
    "first; equivalence at 1 kill (two one-sided tests, guess A1)",
    "Planned (H2 wrong in part: all three below, none clearly; A1 at 1 kill: none passes)",
    "Against the hunting script: Sonnet -0.81 (-2.04 to +0.40), Haiku -0.91 (-2.10 to +0.25), Luna -1.10 (-2.40 to "
    "+0.17); against the four hunting variants -1.10 to +0.55, every interval includes 0; smallest equivalence margin "
    "passed vs the careful script: 1.43, 1.59, 1.90 kills",
    "not computed", "none applied", "",
    R + "11-14-stronger-script; 11-14-model-vs-script (Part A)", "draft VI.32, VI.31", "main", "",
    "Do not say 'the same as' or 'level with' the scripts (fix 7); the 2-kill margin was chosen after the intervals "
    "were known (descriptive).")

row("S1.8", "S1 Solo score",
    "No middle model is clearly above the turret that never moves; the hint-following scripts are about 2 kills above it.",
    "Paired by map, model minus turret (9.25 kills); compared after the results were seen", "Exploratory",
    "Sonnet +1.29, Haiku +1.18, Luna +0.99 (each interval includes 0); hunting script minus turret +2.10 (+0.27 to "
    "+3.93)", "not computed", "", "", R + "11-14-stronger-script", "draft VI.32", "appendix",
    "", "Reviewer risk: the turret ties the middle tier. The main text can say kills start well above zero.")

row("S1.9", "S1 Solo score",
    "Opus and Sol lead the middle four (Sonnet, Haiku, Luna, GLM) by 5.6 kills a game.",
    "Paired by map; one fixed definition", "Descriptive (definition)",
    "+5.60 (+4.65 to +6.59)", "", "", "", R + "11-12-numbers (outputs/numbers.txt); 11-14-model-vs-script (Part C)",
    "draft VI.7, VI.31", "main", "", "")

row("S1.10", "S1 Solo score",
    "A third to three fifths of the top two's lead over the middle four comes from kills the hints did not point to; "
    "the direction holds under all six ways of sorting kills.",
    "Share of the lead by kill type (exploratory); then a planned check of six sortings (rule: lead in other kills "
    "above 0 under each)",
    "Exploratory size (61% as sorted); planned direction check held",
    "61% (49 to 76) as sorted; 32% to 61% across six sortings; lead in other kills +1.82 to +3.41, every interval "
    "above 0", "", "", "", R + "11-12-numbers; 11-12-sorting-check; 11-10-moments", "draft VI.7, VI.12, VI.2",
    "main",
    "LABEL IN TEXT (fix 2): the plan quotes 61% alone; its size depends on the sorting. State the range.", "")

row("S1.11", "S1 Solo score",
    "Against opponents driven by other models (the free-for-all), the top two again make more kills the hints did not "
    "point to.",
    "Five predictions committed before the free-for-all kills were sorted (P1-P5); 35 games resampled",
    "Held out (P1, P3, P5 held; P2 and P4 not met)",
    "P1 other kills, top two minus four +0.64 (+0.42 to +0.88), held; P2 share of the lead 49% (33 to 71), predicted "
    "at least half: not met by a point", "not computed", "none applied", "",
    R + "11-12-heldout (outputs/arena_report.txt, final run)", "draft VI.4", "main",
    "CHECK: the plan writes '49% in the free-for-all, a held-out test' as support. The held-out prediction on the "
    "share (P2) failed by a point; the held-out verdict is P1 (more such kills), not the 49%.",
    "The free-for-all games had been tabled before (kills, firing); no kill had been sorted.")

for m, eff, p, h in [
    ("Opus", "-0.35 (-1.34 to +0.69); a loss above 1.34 kills is ruled out", "0.52", "1.00"),
    ("Sol", "-0.29 (-1.48 to +0.93); a loss above 1.48 kills is ruled out", "0.66", "1.00"),
    ("Sonnet", "-3.03 (-4.14 to -1.95)", "<0.0001", "0.0001"),
    ("Haiku", "-2.08 (-3.44 to -0.63)", "0.0085", "0.034"),
    ("Luna", "-0.94 (-2.30 to +0.40)", "0.19", "0.56"),
    ("GLM (36 games)", "-6.67 (-8.72 to -4.81)", "0.0005", "0.0029"),
    ("Jev", "-1.55 (-2.46 to -0.63)", "0.0017", "0.0086"),
]:
    claim = {"Opus": "Without hints, Opus loses no measurable kills.",
             "Sol": "Without hints, Sol loses no measurable kills.",
             "Luna": "Without hints, Luna's loss is not detectable."}.get(m, "Without hints, %s loses kills." % m.split(" ")[0])
    row("S1.12-" + m.split(" ")[0], "S1 Solo score (hints off)", claim,
        "Kills a game without minus with hints, paired by game; exact or 200,000-draw sign-flip by map",
        "Planned (fixed after most games were seen; Haiku and Luna planned before their games, 4 Nov)",
        eff, p, "Holm over 7: " + h, "", R + "11-08-final-runs (final-a.md); 11-08-q1q2; 11-04-hints-off",
        "draft §18", "main",
        "CHECK (fix 5): Sonnet is -3.03 on 105 games, not the catalog's -3.17 (36 games)." if m == "Sonnet" else "",
        "Hints-off wins with/without: Opus 54/49, Sol 49/48, Sonnet 8/2, Haiku 11/4, Luna 18/10, GLM 1/0, Jev 1/0 "
        "(planned secondary, not claimed)." if m == "Opus" else "")

row("S1.13", "S1 Solo score (hints off)",
    "Without hints, Opus and Sol still score about 4 kills a game more than the hint follower that has the hints; "
    "Sonnet, Haiku and Luna fall below it.",
    "Model without hints minus the hint follower with hints, paired by map; guess G2 for Opus and Sol only",
    "Planned (G2 held for Opus and Sol); the middle models' rows descriptive (measure fixed, no direction stated)",
    "Opus +4.28 (+2.98 to +5.62); Sol +4.10 (+2.85 to +5.51); Luna -1.76 (-2.90 to -0.59); Haiku -2.70 (-3.82 to "
    "-1.58); Sonnet -3.55 (-4.70 to -2.47); GLM -9.89 (-11.58 to -8.17; 36 games)", "not computed", "none applied", "",
    R + "11-13-changes-table (outputs/changes_table.txt)", "draft VI.21", "main",
    "LABEL IN TEXT: the middle models falling below the script is descriptive.", "")

row("S1.14", "S1 Solo score (hints off)",
    "Without hints, the weaker five lose more kills than Opus and Sol: the hints help the weaker models more.",
    "Per map, weaker five's mean loss minus the top two's; sign-flip by map (200,000 draws)",
    "Planned (fixed after most of its games were seen)",
    "-1.89 (-2.92 to -0.86); without GLM -1.58 (-2.62 to -0.55); clear with each weaker model left out",
    "0.0013", "single test", "", R + "11-08-final-runs (final-a.md, A2)", "draft §18", "main",
    "", "Pairs with S1.15, the same test on games played after the plan.")

row("S1.15", "S1 Solo score (hints off)",
    "On the 138 games played after the plan (Sonnet and Jev, 23 fresh maps), the two again lose more than Opus and Sol.",
    "The same contrast restricted to games played after the plan was fixed", "Held out (games played after the plan)",
    "-2.01 (-3.33 to -0.70)", "not computed", "", "",
    R + "11-09-blind-review-2 (outputs/a2_new.txt)", "draft §0 (item 3), §18", "main",
    "", "The plan puts 11-09-blind-review-2 out of the paper; this number needs a home in an S1 folder.")

row("S1.16", "S1 Solo score (hints off)",
    "Without hints the top two's lead over the middle four grows from 5.3 to 8.2 kills a game.",
    "See T1.1", "Planned", "+5.29 (+4.20 to +6.33) to +8.15 (+7.09 to +9.18); change +2.86 (+1.63 to +4.10)",
    "not computed", "", "", R + "11-13-changes-table", "draft VI.21", "main", "", "Same number as T1.1.")

row("S1.17", "S1 Solo score (hints off)",
    "Which agents the solo score tells apart without hints (the hints-off tier verdict).",
    "Pair tests by map with Holm over 21, as in S1.2-S1.3, on the hints-off games", "Not computed here",
    "Per-model kills without hints (descriptive): Opus 15.33, Sol 15.16, Luna 9.30, Haiku 8.35, Sonnet 7.50, Jev 3.11, "
    "GLM 3.25 (36 games)", "", "", "", R + "11-08-final-runs (final-a.md); the sibling re-analysis reanalyses.md part (a)",
    "draft §18", "main",
    "MISSING: the plan (S1) says it is still to compute. Re-analysis (a) of this folder has now computed it "
    "(reanalyses.md, part a; exploratory by its own rules, since the data were seen). Not yet merged into this row; "
    "merge it before the paper quotes it.", "")

row("S1.18", "S1 Solo score (reference players)",
    "Search players, which simulate the game, score at or above the top two; the rules-text search does not tie Opus.",
    "Players planned; comparisons exploratory", "Exploratory",
    "Search without enemies' plans 15.3 kills, 46 wins; with them 17.5, 71; seeing the future 105 of 105 wins; "
    "rules-text search at 100 futures 14.22: Opus leads it by +1.47 (+0.42 to +2.62), Sol by +1.23 (+0.07 to +2.44)",
    "", "Holm over the search table's rows: Opus 0.15; Sol 0.49 (not clear)", "", R + "11-06-search-players (comparison.md)", "draft §9, §19", "main (method)",
    "CHECK (fix 7): never write 'the rules-text search ties Opus'; Opus leads by 1.47 kills.", "")

row("S1.19", "S1 Solo score (method)",
    "The text was tuned in 103 games on maps 1-4, then frozen; dropping those maps moves the main LLM results by about "
    "a point.",
    "Count; then planned check QC3 (every headline within its interval without maps 1-4)", "Planned (QC3 held)",
    "103 games before the freeze (Haiku 85, Sonnet 17, Opus 1); all headlines within their intervals", "", "", "",
    R + "11-09-appendix-topics; 11-16-quick-checks (QC3)", "draft §4, VI.49", "main (method)", "", "")

row("S1.20", "S1 Solo score (appendix)",
    "Planned nulls and side measures of S1: building the top two's habits into the script does not lift it; more "
    "reasoning in Sonnet adds unhinted kills but not total kills; models almost never misstate the board.",
    "Each planned in its folder", "Planned (null or mixed)",
    "Script ladder: shooting ahead +0.17 (-0.65 to +0.98); Sonnet high effort: unhinted kills +2.88 (+2.03 to +3.72), "
    "total +1.41 (interval includes 0); misreads 0.0-0.4% of claims flagged", "", "", "",
    R + "11-12-script-ladder; 11-12-effort; 11-14-misreads", "draft VI.5, VI.6, VI.30", "appendix",
    "", "Planned nulls stay as half a sentence (rule 7).")

# ---------------------------------------------------------------- S2 REAL TIME
row("S2", "S2 Real-time score",
    "When the game does not wait, every LLM scores far fewer kills than in turn mode, and every agent scores below a "
    "tank that never moves held back by about its own answer delay. A fixed delay alone does the same to the hint "
    "follower, which uses no model. This is a claim about the level of the scores, not about the order of the models.",
    "Rows S2.1-S2.9", "Mixed: the drop planned; below the never-moving tank descriptive; the delay-only control "
    "exploratory", "See rows", "", "", "", "see rows", "draft §19, §20, VI.21, VI.29", "main",
    "VERDICT LACKS TEST (in part): 'below a tank that never moves' rests on a comparison whose measure was fixed in "
    "the 13 Nov plan with no direction for real time, on games already seen; no p values. The planned verdict is the "
    "drop (S2.1).", "")

for m, eff in [("Opus", "-9.54 (-11.34 to -7.69); 15.7 to 6.2"),
               ("Sol", "-11.83 (-13.83 to -9.71); 15.6 to 3.7"),
               ("Sonnet", "-5.29 (-7.14 to -3.37); 10.3 to 5.1"),
               ("Haiku", "-7.17 (-8.97 to -5.46); 10.3 to 3.2"),
               ("Luna", "-7.31 (-10.09 to -4.40); 11.7 to 4.4"),
               ("GLM", "-6.06 (-8.09 to -4.14); 8.3 to 2.3")]:
    row("S2.1-" + m, "S2 Real-time score", "In real time %s scores far fewer kills than in turn mode." % m,
        "Kills a game, real time minus turn mode on the same 35 games; exact sign-flip by map", "Planned",
        eff, "<0.001", "Holm over 7 (real-time family): <0.001", "",
        R + "11-02-realtime (reports/rt35-*.txt); 11-04-statistics (outputs/report.md section 5)", "draft §19", "main",
        "", "Six of six LLM drops significant after Holm.")
row("S2.1-Jev", "S2 Real-time score",
    "Jev, which answers in 0.2 s, keeps its turn-mode kills in real time.",
    "Same test", "Planned", "+0.03 (-1.40 to +1.46); 5.4 to 5.4", "1.00", "Holm over 7: 1.00", "",
    R + "11-02-jev; 11-04-statistics", "draft §19", "main", "", "Jev is not an LLM.")

for m, eff, d in [("Opus", "-4.03 (-6.43 to -1.69)", "8 s"), ("Sol", "-6.66 (-8.46 to -4.83)", "4 s"),
                  ("Sonnet", "-5.74 (-7.91 to -3.66)", "2 s"), ("Haiku", "-7.23 (-9.26 to -5.20)", "4 s"),
                  ("Luna", "-3.94 (-6.40 to -1.49)", "16 s"), ("GLM", "-8.54 (-10.83 to -6.29)", "2 s"),
                  ("Jev", "-4.43 (-6.23 to -2.66)", "0.25 s")]:
    row("S2.2-" + m, "S2 Real-time score",
        "In real time %s scores below the never-moving tank held back by the delay nearest its own (%s)." % (m, d),
        "Model minus turret at the nearest fixed delay, paired by map (35 maps)",
        "Descriptive (measure fixed in the 13 Nov plan; no direction stated for real time; games seen before)",
        eff, "not computed", "none applied", "", R + "11-13-changes-table (outputs/changes_table.txt); turret games "
        "in 11-05-realtime-delay", "draft VI.21, §19", "main",
        "VERDICT LACKS TEST: no planned direction and no p value. Every interval excludes 0.",
        "Range over the seven agents: 3.9 to 8.5 kills. CHECK: the changes-table README says '4.0 to 7.2', which its "
        "own output does not support (Luna -3.94, GLM -8.54)." if m == "Opus" else "")

row("S2.3", "S2 Real-time score",
    "A fixed delay alone pulls the hint follower, which uses no model, from 11.5 kills to 4-7 and from 4 wins to 0, "
    "while the never-moving tank barely changes.",
    "The hint follower and the turret at seven fixed delays (0.25-16 s), 35 games each", "Exploratory",
    "Hint follower 11.49 (turn mode) to 4.06-7.31 kills; wins 4 to 0 of 35 at every delay; turret 8.37-10.80",
    "", "", "", R + "11-05-realtime-delay (comparison.md)", "draft §19, VII.2", "main",
    "LABEL IN TEXT (fix 2): exploratory. The script was tuned on turn-mode text, so part of its fall is not delay.",
    "")

row("S2.4", "S2 Real-time score",
    "On 105 games a delay, the hint follower scores clearly below the never-moving tank at every delay; from 2 s on no "
    "player without a model clearly beats that tank.",
    "Player minus turret at the same delay, paired by map; Holm over each column's seven delays",
    "Exploratory (players planned; comparisons exploratory)",
    "Hint follower minus turret -1.69 to -6.13 (all clear after Holm); search that knows the enemies' plans at 2 s "
    "+2.00 (-0.03 to +4.03)", "", "Holm over 7 delays: hint follower all <0.05; plan-knowing search at 2 s 0.136", "",
    R + "11-06-search-players (comparison.md)", "draft §19", "main (with S2 figure)",
    "LABEL IN TEXT: exploratory.", "")

row("S2.5", "S2 Real-time score",
    "In real time the top two's lead over the middle four almost vanishes (from 5.5 to 1.2 kills a game).",
    "See T1.5", "Planned (guess G1 wrong: the interval just excludes 0)",
    "+5.46 (+4.04 to +6.85) to +1.23 (+0.11 to +2.44); change -4.23 (-6.13 to -2.33)", "not computed", "", "",
    R + "11-13-changes-table", "draft VI.21", "main", "", "Same number as T1.5.")

row("S2.6", "S2 Real-time score",
    "Real time is not a claim about the order of the models: turn-mode order predicts real-time order only weakly.",
    "Spearman rank correlation on the 35 real-time games and the same 35 turn-mode games; exact permutation p over "
    "every order", "Exploratory",
    "Turn-mode against real-time kills: +0.27 (seven agents), +0.70 (six LLMs); seconds an answer against real-time "
    "kills, six LLMs: +0.54 (seven agents: +0.14)",
    "0.56; 0.13; 0.30 (seven agents, seconds: 0.78)", "", "",
    "results/2026-12-07-claims-table (tools/s2_order_corr.py, outputs/s2_order_corr.md); inputs "
    "11-13-changes-table (outputs/changes_table.txt) and 11-06-search-players (comparison.md: states +0.27 and +0.14, "
    "no p)", "draft §19", "appendix", "",
    "Computed after the fresh-reader check (7 Dec, 8:50 pm ET), which found the same values independently; no "
    "correlation is clear (with 6 or 7 points only 0.89 or 0.79 would be). Main text says only that real time changes "
    "the level; order numbers go to the appendix.")

row("S2.7", "S2 Real-time score",
    "Shown targets go stale in real time: a target shown in line is still in line 76% of the time within 1 s, 20% at "
    "1-3 s and 0% after 6 s; shown shots kill 0-11% of the time, against 35-61% in turn mode.",
    "Three guesses committed first", "Planned (3 guesses right)",
    "76% / 20% / 0%; 0-11% vs 35-61%", "", "", "", R + "11-13-rt-stale", "draft VI.29", "main",
    "CHECK: the under-1-s group is mostly Jev (250 of 261 shots); without Jev it is 45% of 11 shots. Say this beside the 76%.",
    "")

row("S2.8", "S2 Real-time score",
    "Only Luna won a real-time game (2 of 35); the other agents won none.", "Counts", "Descriptive",
    "Luna 2 of 35; all others 0 of 35", "", "", "", R + "11-02-realtime", "draft §19", "main", "", "")

row("S2.9", "S2 Real-time score (appendix)",
    "Planned null: removing the advice against standing still and firing blind does not change real-time kills. Low "
    "effort does not rescue real time.",
    "Advice test planned; low effort exploratory", "Planned null; exploratory",
    "Advice removed +0.16 (-0.83 to +1.10); low effort 0 wins in 140 games, Opus -1.94", "0.78; Opus low effort 0.019",
    "Opus low effort: Holm 0.075", "", R + "11-06-advice-test; 11-05-realtime-low", "draft §20, VII.2", "appendix",
    "", "")

# ---------------------------------------------------------------- S3 ONE-ON-ONE
row("S3", "S3 One-on-one rank",
    "Head-to-head ranks mostly repeat the solo order: the agent with more solo kills wins about four in five decided "
    "one-on-one games. Head-to-head play can add information only for the four close pairs, and those need many games.",
    "Rows S3.1-S3.12", "Planned and replicated (the 81%); close-pair parts exploratory", "See rows", "", "", "",
    "see rows", "draft §13, VI.10, VI.36", "main (one paragraph)", "", "")

row("S3.1", "S3 One-on-one rank",
    "The agent with more solo kills won 81% of the 1,413 decided one-on-one games.",
    "Exact sign-flip by map", "Planned, replicated",
    "81.2% (1,148 of 1,413; 78.8 to 83.6)", "5.8e-11", "", "<0.001",
    R + "11-04-duel-35-maps, 11-09-full-package, 11-12-wmac-numbers, 11-14-duel-length; 11-16-review2-checks",
    "draft VI.10, VI.36, VI.60", "main", "",
    "Counts (fix 6): the 1,470 duels include 54 from 11-03-versus and 8 from 11-04-duel-cut8.")

row("S3.2", "S3 One-on-one rank",
    "The claim was stated on the first five agents and held on the 739 decided games played later.",
    "Same share, first set vs later set", "Planned (first set), replicated (later set)",
    "80.7% of 674 (544); 81.7% of 739 (604)", "not computed", "", "",
    "paper/draft.md VI.54 (counts); " + R + "11-12-duels-unseen", "draft VI.54, VI.10", "main",
    "", "The 81.7% has no interval in a results folder.")

row("S3.3", "S3 One-on-one rank",
    "Without Jev's six pairs, the agent with more solo kills won 77% of decided games.",
    "Same share without Jev; prediction P6 (about 78%)", "Planned (P6)", "77.0% of 993 (74.4 to 79.8); among the "
    "five agents above the turret 70.7% of 649 (66.9 to 74.7)", "", "", "", R + "11-15-review-checks",
    "draft VI.44", "main", "", "")

row("S3.4", "S3 One-on-one rank",
    "The share is 90% between tiers and 41% within the four close pairs; ordering by solo kills (81%) is within about "
    "4 points of the best any single order can do (85%).",
    "Counts", "Descriptive",
    "Across tiers 90.4%; close pairs 40.5%; ceiling 85.4% (1,206 of 1,413); solo wins as the order 82.9%; draws as "
    "half a win: 80.0%, 89.2%, 41.2%", "", "", "",
    R + "11-15-review-checks; 11-16-paper-review-checks; 11-16-review2-checks (section 4)", "draft VI.44, VI.57",
    "main", "", "")

row("S3.5", "S3 One-on-one rank",
    "Sol beats Opus 47 games to 21 though Opus kills slightly more alone; the test fixed first favours Sol only within "
    "the ten pairs played first, not across all 42 tests.",
    "Exact sign-flip by map, 700 first games", "Planned",
    "Sol net +26 games (47-21, 2 draws); on maps 20 to 8", "0.014 (maps: 0.036)", "Holm over 10 pairs: 0.029", "0.385",
    R + "11-04-statistics; 11-04-duel-cut8; 11-16-review2-checks; 11-09-opponents-plans (maps 20 to 8, p 0.036: "
    "README line 23)", "draft §13, VI.60", "main",
    "", "Label each p by its game set (catalog 'ambiguous numbers').")

row("S3.6", "S3 One-on-one rank",
    "In three of the four close pairs head-to-head play reverses the solo order, none significant after correction; "
    "Luna leads Sonnet 40-25 and Haiku 41-24; tests chosen afterwards cannot order Luna, Sonnet and Haiku.",
    "Close pair = solo kills difference not significant (criterion chosen after the head-to-head games)",
    "Exploratory", "3 of 4 reversed; Luna-Sonnet 40-25; Luna-Haiku 41-24", "Luna-Haiku by map 0.067", "", "",
    R + "11-15-games-planning (H2); 11-04-statistics", "draft VI.41, §13", "main",
    "LABEL IN TEXT: exploratory.",
    "Games-planning H2 ('the solo screen finds exactly 4 close pairs') was written before it was computed but after "
    "the head-to-head results were known; the paper calls it exploratory.")

row("S3.7", "S3 One-on-one rank",
    "Ratings keep the solo tiers, and the records hold no cycle.",
    "Bradley-Terry ratings; planned K1 (split-half tau) and K2 (no cycle)", "Planned (K1, K2 held)",
    "Sol +2.49 down to Jev -2.49; split-half tau 0.97 (middle 95% of splits 0.90 to 1.00)", "", "", "",
    R + "11-16-polish; 11-09-full-package", "draft VI.51", "main (figure)", "", "")

row("S3.8", "S3 One-on-one rank",
    "Decided one-on-one games are short races: 94% end with an eagle hit, after 7.8 s at the median.",
    "Planned QC4 (at least 70% end with a base hit)", "Planned (QC4 held)",
    "94.0% (1,328 of 1,413); median 7.8 s of decided games", "", "", "",
    R + "11-16-quick-checks (QC4); 11-14-duel-length", "draft VI.49, VI.36", "main", "",
    "Median by game set: 7.2 s (first 700), 7.55 s (all 1,470), 7.8 s (1,413 decided).")

row("S3.9", "S3 One-on-one rank",
    "The agreement with solo play is not only because duels are short: the better solo agent still wins most long "
    "duels.", "Share by duel length", "Exploratory",
    "82.5% at or under the 7.8 s median; 72.7% over 15 s", "", "", "", R + "11-14-duel-length", "draft VI.36",
    "main", "LABEL IN TEXT: exploratory.", "")

row("S3.10", "S3 One-on-one rank",
    "The diagnosis of the first 700 duels held on the 770 unseen ones.",
    "Five predictions committed before the 770 duels were analysed", "Held out (5 of 5 held)",
    "94.5% of 739 decided end with an eagle hit (89.6 to 98.2); the loser that copies the winner's first different "
    "answer still loses 78.2% (71.5 to 84.4)", "", "", "", R + "11-12-duels-unseen", "draft VI.10", "main", "",
    "Do not use the reverse-swap figure (262 of 739).")

row("S3.11", "S3 One-on-one rank (appendix)",
    "In the seven-agent free-for-all the kills order follows the solo order.",
    "Rank correlation; exact sign-flip per pair with Holm over 21", "Planned on the first 12 games; exploratory on all 35",
    "Rank correlation +0.93 (35 games); pairs clear after Holm: 4 of 21 (first 12 games, planned), 7 of 21 (35 games, "
    "exploratory)", "", "Holm over 21 (12 games): Sol-Jev 0.021, Sonnet-Jev 0.021, Opus-Jev 0.037, Sol-Haiku 0.044", "",
    R + "11-06-new-rules; 11-09-full-package (opponents7.md); 11-08-review-followups (rule2_holm.md)",
    "draft §17", "appendix",
    "CHECK (fix 4): run the planned test on all 35 games, or keep 7 of 21 labelled exploratory.",
    "Counts (fix 6): the 35 include the first 12 games from 11-06-new-rules.")

row("S3.12", "S3 One-on-one rank (appendix)",
    "Planned null: duel winners do not depart from the hints more than losers.", "Three guesses", "Planned (3 wrong)",
    "Hint-match share Haiku 42.1%, Sol 41.5%, Opus 38.4%; side that departed won 38.7%", "", "", "",
    R + "11-13-duel-hints", "draft VI.26", "appendix", "", "")

# ---------------------------------------------------------------- S4 TEAM WINS
row("S4", "S4 Team wins",
    "At about 105 paired games, a gap in team wins cannot be credited to coordination without a reference team that "
    "does not coordinate, given the same computation. Planning both tanks together gains nothing detectable when both "
    "teams search equally hard, and two teams that never plan together differ by about as much as joint planning "
    "gains. Measures of how the tanks play, checked on scripts built to change them, see differences that wins miss.",
    "Rows S4.1-S4.20", "Mixed: ties planned; equal-computation result exploratory; the 14.3 gap descriptive; play "
    "measures planned", "See rows", "", "", "", "see rows", "draft VI.45-VI.53, VI.58, VI.64, VI.65, VI.72", "main",
    "VERDICT LACKS TEST (in part): the core contrast, two non-coordinating teams 14.3 points apart (S4.6), is "
    "descriptive, and the equal-computation gain (S4.3) is exploratory. A3b is planned to repeat the 14.3 and the "
    "tie on fresh variations.", "")

row("S4.1", "S4 Team wins",
    "The joint search team, which coordinates by design, wins 57 games to the separate team's 44; the 12.4-point gain "
    "is not significant after correction.",
    "Exact sign-flip by map, wins, 105 paired games", "Planned",
    "+12.4 points (+3.8 to +21.0)", "0.018", "", "0.458",
    R + "11-15-positive-control; 11-16-four-teams", "draft VI.45, VI.48", "main", "",
    "Benjamini-Hochberg keeps it (0.043). The joint team simulates 492 futures a turn against 300 (descriptive).")

row("S4.2", "S4 Team wins",
    "With equal computation (five futures each), joint and separate planning each win 69 of 105: differences above "
    "about 10.5 points are ruled out.",
    "Exact sign-flip by map; prediction PS2 (gain 0 to +10, interval including 0)", "Planned (PS2 held; PS1 narrowly "
    "wrong)", "+0.0 points (-10.5 to +10.5)", "1", "", "1.00",
    R + "11-16-strong-control (outputs/strong_control.txt)", "draft VI.50", "main",
    "CHECK: 11-16-paper-review-checks and review2-checks section 6 give -11.4 to +10.5 for the same contrast (a "
    "different resample). Quote the origin folder's -10.5 to +10.5.",
    "The tie's data were seen; no equivalence margin can be added now (fix 1).")

row("S4.3", "S4 Team wins",
    "Given about the joint team's computation instead (five futures, 500 a turn), the separate team wins 12 games more "
    "than the joint team.",
    "Exact sign-flip by map", "Exploratory", "+11.4 points (+1.0 to +21.9); 69 against 57 wins", "0.064", "", "",
    R + "11-16-paper-review-checks; 11-16-review2-checks (section 1b)", "draft VI.58", "main",
    "VERDICT LACKS TEST and LABEL IN TEXT: exploratory, and the exact test gives p 0.064 although the interval "
    "excludes 0. A3b may repeat it (optional proposal).", "")

row("S4.4", "S4 Team wins",
    "When both search teams hold fire for the teammate, hits on the teammate fall to about one a game and the joint "
    "team's gain shrinks to 6.7 points, which the games cannot detect.",
    "Exact sign-flip by map, wins (PH1); hits a game", "Planned (PH1 inconclusive; hits mixed)",
    "+6.7 points (-1.9 to +15.2); hits 1.36 and 0.98 against 3.16 and 2.90", "0.23", "", "1.00",
    R + "11-17-holdfire-control", "draft VI.72", "main", "", "About 350 games would detect a true 6.7 (T2.3).")

row("S4.5", "S4 Team wins (appendix)",
    "The hold-fire rule's worth to the separate team is not detectable; holding fire, the stronger separate search "
    "beats the joint team.",
    "Exact sign-flip by map", "PH2 planned (inconclusive); the second exploratory",
    "PH2 +2.9 (-6.7 to +13.3); stronger separate minus joint, both holding fire, +17.1 (+4.8 to +30.5)",
    "PH2 0.71; second 0.021", "", "PH2 1.00", R + "11-17-holdfire-control", "draft VI.72", "appendix", "", "")

row("S4.6", "S4 Team wins",
    "The heeding scripts kill as many enemies alone as the search does, yet as a team win 14.3 points more than the "
    "separate search team, about as much as joint planning gains.",
    "Exact sign-flip by map (outside the 42)", "Descriptive",
    "+14.3 points (+1.9 to +26.7)", "0.043", "", "",
    R + "11-16-four-teams; 11-16-review2-checks (section 1b)", "draft VI.48", "main",
    "VERDICT LACKS TEST and LABEL IN TEXT (fix 2): descriptive; A3b is to repeat it on fresh variations.", "")

row("S4.7", "S4 Team wins",
    "With the same hold-fire rule for the search team, the heeding scripts still win 11.4 points more, a difference "
    "the games cannot detect.",
    "Exact sign-flip by map", "Exploratory",
    "Separate search holding fire minus heeding scripts -11.4 points (-23.8 to +1.0)", "0.11", "", "",
    R + "11-17-holdfire-control", "draft VI.72", "appendix",
    "CHECK: the submitted text says 'They still win 11.4 points more' without saying the interval includes 0; "
    "reword or move to the appendix.", "")

row("S4.8", "S4 Team wins",
    "The Haiku pair ties the heeding scripts, 59 wins each: differences above about 11 points are ruled out.",
    "Exact sign-flip by map", "Planned (PH1 of haiku-team-power held)", "+0.0 points (-11.4 to +10.5)", "1", "", "1.00",
    R + "11-15-haiku-team-power; 11-16-four-teams", "draft VI.46, VI.48", "main", "",
    "The submitted text says 'more than about 10 points'; the interval rules out a Haiku advantage above 10.5 and a "
    "deficit above 11.4 (fix 1).")

row("S4.9", "S4 Team wins",
    "A pair of Luna tanks wins 61 games against the heeding scripts' 59 while playing differently: differences above "
    "about 12 points are ruled out.",
    "Exact sign-flip by map; prediction PL1", "Planned (PL1 held)", "+1.9 points (-9.5 to +12.4)", "0.87", "", "1.00",
    R + "11-17-luna-teams-talk", "draft VI.65", "main", "",
    "The Luna pair loses its base in 5 games and hits its teammate 1.43 times a game (descriptive).")

row("S4.10", "S4 Team wins",
    "One Haiku controlling both tanks wins about as often as two Haikus deciding apart, 58 games to 59: differences "
    "above about 11 points are ruled out.",
    "Exact sign-flip by map; PJ1", "Planned (PJ1 held)", "-1.0 points (-11.4 to +9.5)", "1",
    "Holm over PJ1-PJ4: 1", "1.00", R + "11-17-joint-control", "draft VI.64", "main", "", "")

row("S4.11", "S4 Team wins",
    "One Haiku's two tanks almost never hit each other: 0.17 hits a game against the pair's 0.88.",
    "Exact sign-flip by map; PJ2", "Planned (PJ2 held)", "-0.70 a game (-0.98 to -0.46)", "1.5e-06",
    "Holm over PJ1-PJ4: <0.0001", "<0.001", R + "11-17-joint-control", "draft VI.64", "main", "", "")

row("S4.12", "S4 Team wins",
    "When both tanks go for an enemy, one Haiku's tanks pick the same one on 27% of those turns, the pair's on 57%, "
    "mostly because each tank has different enemies within reach.",
    "Label swap by map, 200,000 draws; PJ3 (same target minus random picks)", "Planned (PJ3 held); the "
    "independence-level version exploratory",
    "PJ3 -10.2 points (-14.7 to -5.3); raw 26.8% vs 57.0%; against each team's independence level -6.2 (-9.8 to -2.5)",
    "0.00027", "Holm over PJ1-PJ4: 0.0005", "0.009", R + "11-17-joint-control (outputs/joint_habits.txt)",
    "draft VI.64, VI.69", "main", "", "")

row("S4.13", "S4 Team wins",
    "One Haiku's tanks stand still far more than the pair's, and it reads 38% fewer tokens a turn.",
    "Label swap by map (PJ4); token counts (PJ5)", "Planned (PJ4, PJ5 held)",
    "Staying put +24.4 points (+22.5 to +26.4), 69.6% vs 45.2%; 10,792 vs 17,289 tokens read a turn", "5e-06",
    "Holm over PJ1-PJ4: <0.0001", "<0.001", R + "11-17-joint-control", "draft VI.64", "main", "",
    "Its base is lost more often than the pair's, 24 vs 15 games (descriptive).")

row("S4.14", "S4 Team wins",
    "Relative to each team's own independence level, the Haiku pair goes for the same enemy as often as the heeding "
    "scripts, which never plan together.",
    "Normal approximation from the interval (PA3)", "Planned (PA3 held)", "+0.8 points (-1.3 to +2.9)", "0.46", "",
    "1.00", R + "11-16-realistic-chance", "draft VI.53", "main", "",
    "Raw same-target shares: Haiku pair 57%, heeding scripts 53% (descriptive).")

row("S4.15", "S4 Team wins",
    "The same-target measure detects coordination built into scripts: teams that split the map lower it by 9.7 points, "
    "teams that focus fire raise it by 6.3, each against the heeding scripts.",
    "Map-resampled intervals; against the habits level PA1 was planned; against the heeding scripts added after the "
    "results", "Exploratory (PA1, against the habits level, planned and held)",
    "Splitting -9.7 (-14.7 to -4.2); focus fire +6.3 (+2.0 to +10.3)", "", "", "", R + "11-16-realistic-chance",
    "draft VI.53", "main", "LABEL IN TEXT: exploratory. CHECK (fix 7): never quote '+9.1' for focus fire.", "")

row("S4.16", "S4 Team wins",
    "Haiku never fires down a line whose first object is its teammate (0 of 376 answers) but fires at a named enemy 56% "
    "of the time; hint followers that ignore the warning freeze each other about six times a game.",
    "Fisher's exact test (treats answers as independent); prediction C1, C3", "Planned (C1 held for Haiku; C3 held)",
    "0 of 376 vs 56.0% of 696; scripts ignoring the warning 6.03 freezes a game vs Haiku pair 1.29", "2.5e-98", "",
    "<0.001", R + "11-14-group-additions", "draft VI.33", "main", "", "")

row("S4.17", "S4 Team wins",
    "Haiku tanks stand still far more often than the heeding scripts.", "Share of answers", "Descriptive",
    "45.2% vs 8.6%", "", "", "", R + "11-15-haiku-team-power", "draft VI.46", "main", "LABEL IN TEXT: descriptive.",
    "Disclosed confound: the heeding scripts stand still 9% of the time against Haiku's 45%.")

row("S4.18", "S4 Team wins (P, appendix)",
    "In a variant built to reward coordination (armor tanks need both tanks' hits within 3 s), joint planning gains "
    "nothing detectable over separate planning with the same computation.",
    "Exact sign-flip by map; CC1, CC2 planned in a two-step plan", "Planned (both inconclusive)",
    "CC1 joint minus stronger separate -4.8 (-14.3 to +4.8); CC2 that minus the base game +12.4 (-1.9 to +26.7)",
    "CC1 0.45; CC2 0.13", "", "CC1 1.00; CC2 1.00", R + "11-18-coordination-control", "draft VI.78-VI.80",
    "appendix (one sentence in S4 on why P is needed)", "",
    "The plan's P part (A3, A4) is not built; no positive control yet.")

row("S4.19", "S4 Team wins",
    "A second tank raises Haiku's wins from 11 to 59 at 2.16 times the list price a game, but also brings three more "
    "lives and six enemies on the field instead of four.",
    "Cost ratio (C1 predicted 1.6-2.4); wins counts", "Planned (cost C1 held); wins descriptive",
    "Cost 2.16 (1.88 to 2.49); wins 11 alone vs 59 as a pair", "", "", "", R + "11-16-polish; 11-15-haiku-team-power",
    "draft VI.51", "main (recommendations)", "", "")

row("S4.20", "S4 Team wins (appendix)",
    "Scripted coordination rules (guard and hunt; focus fire) are not clearly seen by team wins at 35 maps.",
    "Planned team-control predictions", "Planned (conclusion superseded)",
    "Focus fire -1.83 kills (-3.43 to -0.31); guard and hunt: eagle lost 4 vs 9, wins 15 vs 18", "", "", "",
    R + "11-15-team-control", "draft VI.43", "appendix", "", "")

# ---------------------------------------------------------------- S5 TALK
row("S5", "S5 Talk effect",
    "With a message channel, a Haiku tank follows the text of the messages it reads: it stands still more, and real "
    "messages raise standing still 7.8 points more than content-free sentences of the same length. Whether the lines "
    "were written by the tank itself or by its teammate made no detectable difference. Wins show no detectable change.",
    "Rows S5.1-S5.24", "Standing still held out and replicated; wins, content and author planned; lost bases "
    "exploratory", "See rows", "", "", "", "see rows", "draft VI.37-VI.40, VI.52, VI.59, VI.61, VI.63, VI.73", "main",
    "CHECK (wording): the plan says 'a tank follows its teammate's text'. The content test (S5.12) made every line in "
    "the list content-free, the tank's own included, and the tank's own lines raise standing still about as much as "
    "the teammate's (S5.14). So 'the text of the messages it reads' is true; 'its teammate's text' alone is not.",
    "")

row("S5.1", "S5 Talk effect",
    "The channel does not detectably change how often a team wins: 53 wins with talk, 59 without, over 105 games. A "
    "gain above about 3 points is ruled out.",
    "Exact sign-flip by map", "Planned", "-5.7 points (-14.3 to +2.9)", "0.29", "", "1.00",
    R + "11-17-talk-replication; 11-14-talk-test", "draft VI.63", "main", "",
    "About 490 games would detect a true 5.7-point change (T2.3).")

row("S5.2", "S5 Talk effect",
    "Talking tanks stand still 14.3 points more on the held-out maps 13-35.",
    "Measure chosen on maps 1-12, predicted for maps 13-35 before reading them (E1); label swap by map",
    "Held out", "+14.3 points (+9.7 to +19.0)", "2.5e-05", "", "0.001",
    R + "11-14-talk-test", "draft VI.39, VI.40", "main", "", "")

row("S5.3", "S5 Talk effect",
    "On 70 new games the rise in standing still is 18.9 points.",
    "Label swap by map; PR1", "Planned, replicated", "+18.9 points (+16.6 to +21.1)", "5e-06",
    "Holm over PR1-PR3: <0.0001", "<0.001", R + "11-17-talk-replication", "draft VI.63", "main", "",
    "All 105 games: +17.7 (+15.7 to +19.7).")

row("S5.4", "S5 Talk effect",
    "Part of the rise is guarding the base: the talking tank nearer the eagle stays about 1.6 cells closer to it.",
    "Label swap by map; E3 (held out), PR2 (replicated)", "Held out, then replicated",
    "Held out: -1.64 cells (talk-test README: -1.5, -2.5 to -0.5); replicated: -1.63 (-2.32 to -0.96)",
    "Held out 0.014; replicated 3.5e-05", "Holm over PR1-PR3 (replicated): 0.0001",
    "Held out 0.379; replicated 0.001", R + "11-14-talk-test; 11-17-talk-replication", "draft VI.40, VI.63", "main",
    "CHECK: the held-out size is -1.5 in the talk-test README and -1.64 in review2-checks; say which.",
    "Significant after correction only on the new games.")

row("S5.5", "S5 Talk effect",
    "At the first turn, before any message, the gap was 8.6 points on the first seed but 2.1 on the new games: the "
    "replication failed.",
    "Exact sign-flip by map; PR3", "Planned (first seed); replication failed",
    "First seed +8.6; new games +2.1 (-4.3 to +9.3)", "0.031; 0.70", "Holm over PR1-PR3: 0.70", "0.688; 1.00",
    R + "11-14-talk-test; 11-17-talk-replication", "draft VI.63", "main", "", "")

row("S5.6", "S5 Talk effect",
    "Talking teams lost their base more often, in 25 games against 15.",
    "Map-resampled interval", "Exploratory", "+9.5 points (+1.0 to +19.0)", "", "", "",
    R + "11-18-review4-checks", "draft VI.75", "main (beside standing still)",
    "LABEL IN TEXT: exploratory. The plan's free test of whether hold requests come before lost bases is in the "
    "sibling re-analysis (reanalyses.md, part c); not quoted here.", "")

row("S5.7", "S5 Talk effect",
    "Talking tanks hit each other less: 0.56 times a game against 0.88.", "Map-resampled interval", "Descriptive",
    "-0.31 a game (-0.62 to -0.01)", "", "", "", R + "11-17-talk-replication", "draft VI.63", "main",
    "LABEL IN TEXT: descriptive.", "")

row("S5.8", "S5 Talk effect",
    "Re-asked at 385 saved moments, Haiku stands still 12.2 points more with the channel than without it.",
    "Exact sign-flip over 385 moments; PT1 (A - D, +4 to +16)", "Planned (PT1 held; range inconclusive)",
    "A - D +12.2 points (+8.3 to +16.1)", "1.3e-06", "", "<0.001", R + "11-16-talk-probes", "draft VI.52", "main", "",
    "Re-asked answer agrees with the game's own 92.2% (PT5).")

row("S5.9", "S5 Talk effect",
    "An empty channel (talk rules, no messages) accounts for 4.7 of those points and the messages for 7.5.",
    "Exact sign-flip; F - D planned (PF1); A - F descriptive", "F - D planned (PF1 held in direction); A - F "
    "descriptive", "F - D +4.7 (+1.3 to +8.3); A - F +7.5 (+4.2 to +10.9)", "F - D 0.021", "", "F - D 0.526",
    R + "11-16-listening-probes; 11-17-content-probes; 11-17-authorship-probes (A - F: README line 54)",
    "draft VI.59, VI.73", "main",
    "LABEL IN TEXT: F - D significant only before correction; A - F descriptive.", "")

row("S5.10", "S5 Talk effect",
    "Messages from another map's game raise standing still nearly as much as the real ones (2.1 points less).",
    "Exact sign-flip; PT4 (A - C within 5 points)", "Planned (inconclusive)", "A - C +2.1 (-1.3 to +5.7)", "0.31", "",
    "1.00", R + "11-16-talk-probes", "draft VI.52", "main", "", "")

row("S5.11", "S5 Talk effect",
    "Content-free sentences of the same length raise standing still no more than an empty channel, though a rise was "
    "predicted.", "Exact sign-flip; PC1", "Planned (PC1 failed)", "N - F -0.3 (-3.6 to +2.9)", "1",
    "Holm over PC1-PC4: 1.00", "1.00", R + "11-17-content-probes", "draft VI.73", "main", "", "")

row("S5.12", "S5 Talk effect",
    "Real messages raise standing still 7.8 points more than the same lines made content-free: what the messages say "
    "matters.", "Exact sign-flip; PC2", "Planned (PC2 held)", "A - N +7.8 (+4.4 to +11.4)", "0.0002",
    "Holm over PC1-PC4: 0.001", "0.006", R + "11-17-content-probes", "draft VI.73", "main", "",
    "N replaces every line of the message list, the tank's own included.")

row("S5.13", "S5 Talk effect",
    "Making only the sentences about holding or guarding content-free lowers standing still by 3.6 points, about half "
    "of the content effect.", "Exact sign-flip; PC3", "Planned (held before correction)",
    "A - S +3.6 (+0.8 to +6.5)", "0.021", "Holm over PC1-PC4: 0.064", "0.526", R + "11-17-content-probes",
    "draft VI.73", "main", "LABEL IN TEXT: significant only before correction.", "")

row("S5.14", "S5 Talk effect",
    "Who wrote the lines made no detectable difference: the tank's own lines raise standing still about as much as its "
    "teammate's, the same number of lines each. Differences above about 4 points are ruled out.",
    "Exact sign-flip; PG1 (own lines count more, +3 to +8)", "Planned (PG1 failed)",
    "H - G +1.0 (-2.1 to +4.2)", "0.63", "Holm over PG1-PG4: 0.63", "1.00", R + "11-17-authorship-probes",
    "draft VI.61", "main", "", "")

row("S5.15", "S5 Talk effect (appendix)",
    "Each tank's own lines alone, and its teammate's lines alone, raise standing still over an empty channel.",
    "Exact sign-flip; PG2, PG3, PG4; B - F (PF2)", "Planned (PG2 held; PG3 failed; PG4 held; PF2 contradicted)",
    "H - F +5.5 (+2.1 to +9.4); G - F +4.4 (+0.8 to +7.8); A - H +2.1 (-1.3 to +5.5); B - F +7.8 (+3.6 to +11.9); "
    "A - B -0.3 (-3.1 to +2.6)", "H - F 0.0058; G - F 0.032; A - H 0.31; B - F 0.0015; A - B 1",
    "Holm over PG1-PG4: H - F 0.023, G - F 0.095, A - H 0.62",
    "H - F 0.168; G - F 0.688; A - H 1.00; B - F 0.044; A - B 1.00",
    R + "11-17-authorship-probes; 11-16-listening-probes; 11-16-talk-probes", "draft VI.61, VI.59, VI.52",
    "appendix", "", "")

row("S5.16", "S5 Talk effect",
    "Messages from a talking Luna pair's game raise standing still as much as another Haiku game's.",
    "Exact sign-flip; PC4", "Planned (PC4 held)", "C - L 0.0 (-2.3 to +2.6)", "1", "Holm over PC1-PC4: 1.00", "1.00",
    R + "11-17-content-probes", "draft VI.73", "main", "", "")

row("S5.17", "S5 Talk effect",
    "Haiku follows some planted orders: told to drive a few cells in a safe direction, it does so in 46% of answers, "
    "against 3% with the real messages; told to hold, it mostly keeps moving.",
    "Exact sign-flip over 360 moments (all orders, PE1); drive orders a descriptive split", "Planned (PE1 held); "
    "drive split descriptive", "All orders +28.6 (+22.7 to +35.2); drive 45.9% vs 2.7%, +43.2 (+35.3 to +51.6; n=222)",
    "2.3e-10 (both)", "", "<0.001", R + "11-16-listening-probes", "draft VI.59", "main", "", "")

row("S5.18", "S5 Talk effect",
    "Real requests to the teammate name goals rather than moves: only 1 of the first seed's 1,213 requests gives a "
    "direction and a distance.", "Count", "Exploratory", "1 of 1,213", "", "", "",
    R + "11-16-listening-probes (request_specificity.txt)", "draft VI.59", "main", "LABEL IN TEXT: exploratory.", "")

row("S5.19", "S5 Talk effect (appendix)",
    "Planned null: talking tanks do not act on read requests to hold or move.", "Normal approximation from the "
    "interval", "Planned (LP1, LP2, LP4 wrong)", "After a read hold request -2.7 points (-6.9 to +1.3); plans mention "
    "messages in 0.3% of answers", "0.20", "", "1.00", R + "11-15-listening-check", "draft VI.47", "appendix", "", "")

row("S5.20", "S5 Talk effect",
    "Luna also stands still more with the channel, by about a quarter of Haiku's rise on the same games.",
    "Label swap by map; PL3", "Planned (PL3 held)", "+4.1 points (+2.0 to +6.2), 13.4% vs 9.3%; Haiku on the same 35 "
    "games +15.3 (+11.9 to +18.7)", "0.00038", "", "0.012", R + "11-17-luna-teams-talk; 11-14-talk-test",
    "draft VI.65", "main",
    "CHECK: Haiku's rise on the same 35 games has two values. The talk-test README (line 248) and review2-checks give "
    "+15.3; the talk-replication README (line 62) gives +15.4, as the submitted text does. Confirm which.",
    "Luna's talk test is one seed of 35 games.")

row("S5.21", "S5 Talk effect",
    "Luna's wins do not differ with the channel (20 against 19), and its nearer tank does not stay closer to the eagle.",
    "Exact sign-flip; PL4 (two-sided, no difference)", "Planned (PL4 held)", "+2.9 points (-14.3 to +22.9); distance "
    "+0.19 cells", "1; distance 0.74", "", "", R + "11-17-luna-teams-talk", "draft VI.65", "main", "", "")

row("S5.22", "S5 Talk effect",
    "Re-asked at 385 of its own moments, Luna stands still 3.9 points more with the channel, not significant after "
    "correction.", "Exact sign-flip; PL5", "Planned (A - D held; A - F failed; H - G failed on its interval)",
    "A - D +3.9 (+1.0 to +6.8); A - F +2.3 (-0.3 to +5.2); H - G -2.6 (-5.2 to +0.0)", "0.021; 0.15; 0.099", "",
    "0.526; 1.00; 1.00", R + "11-17-luna-teams-talk", "draft VI.65", "main (A - D); appendix (rest)", "", "")

row("S5.23", "S5 Talk effect",
    "A game with talk costs 11% more.", "Cost ratio; C3 (5-40%)", "Planned (size held; reason wrong)", "+11%", "", "",
    "", R + "11-16-polish", "draft VI.51", "main", "", "")

row("S5.24", "S5 Talk effect (appendix)",
    "The channel does not change how teammates split targets; the enemy miscount in the turn text moves no re-ask "
    "contrast by more than about a point.", "PA4 planned; review3 and review5 exploratory",
    "Planned (PA4 held); exploratory", "Same target, talk minus no talk -1.6 (-5.6 to +2.2); Luna -4.0 (-10.0 to "
    "+2.4); 47 of 385 moments affected by the miscount", "", "", "",
    R + "11-16-realistic-chance; 11-17-review3-checks; 11-18-review5-checks", "draft VI.53, VI.77", "appendix", "", "")

# ---------------------------------------------------------------- T1 LEAD WITH THE SETUP
row("T1", "T1 Lead with the setup",
    "The top two's lead over the middle four moves with the setup: it grows when the hints are removed, shrinks by "
    "about a third under the two new rules, and almost vanishes in real time.",
    "Rows T1.1-T1.6; the plan and two guesses committed first", "Planned (both guesses wrong; kept)", "See rows",
    "not computed", "none applied", "", R + "11-13-changes-table", "draft VI.21", "main (one table)",
    "", "No p values and no correction were computed for T1; the verdict rests on planned intervals. The rule changes "
    "appear only as rows (plan section 2); no adaptation claim.")

for i, (name, before, after, change, place) in enumerate([
        ("Hints off", "+5.29 (+4.20 to +6.33)", "+8.15 (+7.09 to +9.18)", "+2.86 (+1.63 to +4.10)", "main"),
        ("30 bullets", "+5.46 (+4.04 to +6.85)", "+3.63 (+2.63 to +4.64)", "-1.83 (-3.30 to -0.35)", "main"),
        ("Standing still costs a life", "+5.17 (+3.21 to +7.23)", "+3.31 (+1.58 to +4.96)", "-1.85 (-3.31 to -0.52)",
         "main"),
        ("Standing still, count-only wording", "+5.17 (+3.21 to +7.23)", "+4.04 (+2.29 to +5.77)",
         "-1.12 (-3.90 to +1.23)", "appendix"),
        ("Real time", "+5.46 (+4.04 to +6.85)", "+1.23 (+0.11 to +2.44)", "-4.23 (-6.13 to -2.33)", "main"),
        ("Real time, low effort (Opus, Sol vs Haiku, Luna)", "+1.16 (-0.27 to +2.61)", "+1.34 (+0.71 to +1.97)",
         "+0.19 (-1.37 to +1.77)", "appendix")], start=1):
    row("T1.%d" % i, "T1 Lead with the setup",
        "%s: the top two's lead over the middle four goes from %s to %s kills a game." % (name, before.split(" ")[0],
                                                                                       after.split(" ")[0]),
        "Same model's games with and without the change, maps resampled", "Planned",
        "Before %s; under the change %s; change %s" % (before, after, change), "not computed", "none applied", "",
        R + "11-13-changes-table (outputs/changes_table.txt)", "draft VI.21", place, "",
        "Games: hints off 105 a model (GLM 36); bullets and real time 35; standing still 12." if i == 1 else "")

# ---------------------------------------------------------------- T2 GAMES NEEDED
row("T2", "T2 Games needed",
    "Close comparisons need many games: 105 paired games detect only differences of about 12 to 18 points of wins, a "
    "10-point team difference needs about 160 to 360 paired games, and a close head-to-head pair needs about 50 to 300 "
    "games.",
    "Rows T2.1-T2.9: power calculations and resampling from our data", "Descriptive and exploratory (calculations, not "
    "tests); the split-half agreement planned", "See rows", "", "", "", "see rows", "draft VI.41, VI.51, VI.75, VI.77",
    "main",
    "VERDICT LACKS TEST (by nature): these are calculations from our data, not tests. Say so in the text and label "
    "the close-pair figure exploratory. Outside rows (A5 audit, A6 public logs) are not built.", "")

row("T2.1", "T2 Games needed",
    "With 105 paired games, a difference in team wins must be about 12 to 18 points to be detected 80% of the time; "
    "with 35 games, 21 to 32 points.",
    "Power from the observed standard errors (4.4 to 6.6 points over 105 paired games)", "Descriptive",
    "12 to 18 points at 105 games; 21 to 32 at 35; 9 to 13 at 210", "", "", "", R + "11-18-review5-checks",
    "draft VI.77", "main", "", "")

row("T2.2", "T2 Games needed",
    "A true 10-point difference in team wins needs about 160 to 360 paired games (5 points: 640 to 1,430; 15 points: "
    "70 to 160).", "Power calculation", "Exploratory", "10 points: 160-360; 5: 640-1,430; 15: 70-160", "", "", "",
    R + "11-18-review5-checks", "draft VI.77", "main", "LABEL IN TEXT: exploratory.", "")

row("T2.3", "T2 Games needed",
    "Detecting the talk effect on wins would take about 490 paired games; the joint-minus-separate gain with both "
    "teams holding fire, about 350.", "Power at the observed effect", "Exploratory",
    "Talk wins -5.7 (detectable at 105 games: 12.3 points): about 490 games; hold-fire +6.7 (detectable: 12.2): about 350", "", "", "", R + "11-18-review4-checks",
    "draft VI.75", "main", "LABEL IN TEXT: exploratory.", "Intervals over 35 maps run a little narrow, so these counts are if anything low.")

row("T2.4", "T2 Games needed",
    "35 maps can detect only differences of about 27 to 29 points in team wins.",
    "Power, paired by map", "Descriptive", "27 to 29 points (team kills 2 to 2.4)", "", "", "",
    R + "11-15-team-control", "draft VI.43", "appendix", "", "")

row("T2.5", "T2 Games needed",
    "Two arenas that each play 34 one-on-one games a pair on different maps name the same order of all seven agents "
    "59% of the time (20% with 10 games a pair).",
    "Two disjoint halves of the maps, 2,000 draws; H1", "Planned (H1 half confirmed)",
    "59.4% at 34 games a pair; 20.4% at 10", "", "", "", R + "11-15-games-planning", "draft VI.41", "main", "", "")

row("T2.6", "T2 Games needed",
    "Pairs from different tiers can be ordered in a handful of games: 17 pairs need at most 16 games, most 6 or fewer.",
    "Same resampling (two arenas name the same leader in 95% of draws)", "Planned check (descriptive count)",
    "Clear pairs agree in at least 95% of draws from 1 to 8 maps (2 to 16 games); 11 of the 17 by 3 maps (6 games)",
    "", "", "", R + "11-15-games-planning (outputs/games_planning.txt)", "draft VI.41", "main", "",
    "The folder's README says '2 to 8 maps'; its output gives 1 map for Sol over Jev (70-0).")

row("T2.7", "T2 Games needed",
    "Drawing maps with replacement, close pairs need about 50 to 300 games at their observed win rates.",
    "Two arenas resampled with replacement from the 35 maps, 2,000 draws", "Exploratory",
    "Sol-Opus 50; Luna-Haiku 70; Luna-Sonnet 100; Sonnet-Haiku 300", "", "", "", R + "11-16-review2-checks "
    "(section 5)", "draft VI.60", "main", "LABEL IN TEXT: exploratory.", "Corrects the earlier '34 or more'.")

row("T2.8", "T2 Games needed",
    "Single games are noisy: played twice on the same 35 games, the Haiku pair without the channel won 19 each time, "
    "but 10 games changed result.", "Planned repeatability check R1", "Planned (R1 held)",
    "Same result on 25 of 35 games; kappa 0.42 (0.10 to 0.71)", "", "", "", R + "11-16-polish; 11-16-review2-checks "
    "(section 3)", "draft VI.51", "main",
    "", "The two runs used two routes (API and Claude Code), so this noise is an upper bound.")

row("T2.9", "T2 Games needed (method)",
    "Games on the same map are alike, so the map is the unit: for Haiku's wins the within-map correlation is 0.70, so "
    "105 games are worth about 44.", "Intraclass correlation", "Descriptive (after the fact)",
    "ICC 0.70 (Haiku); 0.25 Opus; 0.05 Sol", "", "", "", R + "11-04-statistics", "draft VII.1", "main (method)", "", "")

# ---------------------------------------------------------------- M METHOD
row("M.1", "M Testbed and method",
    "Every game replays exactly: the whole state matches on two machines.",
    "Planned replay check with a game broken on purpose", "Planned check",
    "4,664 games (5 Nov) + 9,237 search-player games (6 Nov) + 6,909 games (8 Nov) = 20,810 games, 0 differences",
    "", "", "",
    R + "11-05-replay-full; 11-08-replay-newer", "draft §7", "main",
    "CHECK: the two-machine replay covers only games played before the 8 Nov evening (the 9,237 search-player games "
    "of 6 Nov are in it). Later games (q1q2, standing still, final runs, full package, every team and talk game, and "
    "the search games played after 8 Nov) were replayed on one machine only. A2 must finish before the paper says "
    "'every game'.", "Sum from results/2026-11-08-replay-newer README lines 4-11 (13,901 + 6,909).")

row("M.2", "M Testbed and method",
    "Haiku's team, talk and re-asked answers came through Claude Code; this route plays like the API route.",
    "Planned check (route comparison)", "Planned",
    "Staying put, command line minus API +2.8 points (-0.3 to +5.9); wins 19 and 19", "", "", "",
    R + "11-15-review-checks; 11-16-polish", "draft VI.44, VI.51", "main (method)", "", "review2-checks section 3 gives the pooled version, +3.0 (-0.4 to +6.4); quote one and say which.")
