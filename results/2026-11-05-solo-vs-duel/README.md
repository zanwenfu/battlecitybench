# Does a model's single-player result predict its head-to-head result? (2026-11-05)

Free: only archived games, no model called (author's yes to the free work, 2026-11-05). This is the fourth strength in
`research_notes/paper_positioning_2026-11-04.md`, which until now had only a rough rank figure.

**Result (`comparison.md`):** the link is positive, but only between tiers. Across the 5 models the rank correlation with the duel
rating is +0.80 on kills and +0.90 on wins (exact p 0.133 and 0.083: 5 models can't do much better, so it is descriptive). Inside a
tier, playing alone doesn't predict the duel: Sol has 0.24 fewer kills alone than Opus yet takes 69% of the points between them; Luna
has 0.19 fewer than Haiku yet takes 62%. Map by map there is no link.

**Checks:** the duel records and ratings reproduce Table V1 exactly (700 games; Sol 248-30-2, Opus 193-66-21, ratings +2.14, +1.20,
-0.09, -0.65, -2.60); the race points reproduce Table V4 (13.6, 13.4, 6.8). The 95% range in section 1 ranks the duel by points share
in each resample, not by the rating, so its lower end can sit at the observed value.

**Caveats (the blind review of 2026-11-05 agrees and goes further):** only 5 models in three tiers, so report this as descriptive, not as a
finding; without Jev the rank correlation on kills falls to 0.60 (p 0.42). A duel map is the stage's bottom half turned onto its top
half, with no enemy tanks and another prompt, so "the same map" isn't the same terrain and sections 2-3 of `comparison.md` shouldn't be
read as showing transfer fails. Ignore the 95% range in section 1: it holds the five models fixed and its lower end is the observed value.
The duel is partly a habit, tested since with scripts and found real but small (`results/2026-11-05-duel-habit`); Opus and Sol haven't played the race.

Run: `python results/2026-11-05-solo-vs-duel/tools/correlate.py results/2026-11-05-solo-vs-duel/comparison.md`
