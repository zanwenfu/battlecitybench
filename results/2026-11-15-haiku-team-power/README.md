# The Haiku team test with enough games: 105 paired games against the script team (15 Nov 2026; nothing billed)

> **Correction, 7 Dec 2026:** The conclusions "a second Haiku shows no coordination gain" and "the data rule out a gain as large as the coordinated planner's" were withdrawn on 16 Nov, because two teams that never plan together already differ by 14.3 points of wins, so this tie cannot show whether Haiku coordinates, and the heeding scripts are not "a team that cannot coordinate" (their hold-fire rule is a teammate rule); the game numbers and intervals here stand; see paper/draft.md VI.48.

- **Plan:** fixed and pushed before any game (`research_notes/haiku_team_power_plan_2026-11-15.md`, 7:20 pm ET), after
  the author's "yes".
- **Why:** the team built to coordinate (`results/2026-11-15-positive-control`) showed that coordination can pay in this
  game, by +12.4 points of wins, and that it takes about 105 paired games to see. The Haiku team test had 35, so it
  could not rule out a gain of that size.

## What was played

- **The Haiku pair:**
  - two Claude Haiku 5.5 teammates, prompt v1.2 team rules (no talk), through the author's Claude subscription: Claude
    Code in safe mode, no tools, every API-key variable removed;
  - exactly the talk test's no-talk arm, whose 35 games are variation 6 here;
  - **new:** 70 games on variations 7-8. The 2-game sample and batch A (33 games) ran on the Duke cluster. Batch B (35
    games) ran on the author's laptop after the cluster filled up, at the author's word.
  - **Laptop setup:** the same harness code, game server and Claude Code version; a private code copy and Claude Code
    config folder; a clean environment with no API keys; 4 games at once at low priority, watched every 2 minutes.
    Peak use was about 1.2 cores, with no heat warning.
- **The heeding script team** (the careful hint follower that holds fire when its teammate is named first in its line):
  - variation 6 from 14 Nov;
  - variations 7-8 new, the same tool with the variation passed in (`tools/heed_pairs.py`);
  - no model.
- **Cost:** $0.36 (sample), $5.48 (batch A) and $6.20 (batch B) at list price, $12.04 in all, plus about $0.001 of
  test calls. Nothing billed.

## Checks

- **Every new Haiku game** was checked with the talk test's own checker:
  - v1.2 team rules word for word for both tanks;
  - claude-haiku-5-5 only;
  - no errors, no retries, and 0 unusable answers of 24,998 over all 105 games;
  - every game replays exactly;
  - no copy of the token text and no personal or local path in the records.
- **All 70 new script games** replay exactly.
- **Kills** counted from the turn outcomes match every game's summary.
- **The token** was on the cluster only for the cluster batches, then deleted, with no other copy found. The laptop
  used the author's own token file. The private Claude Code config folder was deleted after the batch.
- **One failed start (my mistake):** the laptop's first start had no Node on the clean path. It played no turn and
  made no model call; its records were removed.

## Results (`outputs/haiku_power.txt`)

105 pairs: maps 1-35 x variations 6-8. 95% intervals, the maps resampled with their variations.

| | Haiku pair | Heeding scripts | Haiku minus scripts |
|---|---|---|---|
| **Wins** | **59** | **59** | **+0.0 points (-11.4 to +10.5)** |
| **Win ratio** (better / worse maps) | | | **+0.09 (-0.12 to +0.28)**, 57 / 48 |
| Team kills | 16.31 | 16.98 | -0.67 (-1.57 to +0.16) |
| Gain over alone, kills | | | -0.04 (-1.66 to +1.59) |
| Gain over alone, wins | | | +0.95 points (-12.38 to +14.29) |
| Base lost | 15 | 17 | -1.9 points (-11.4 to +5.7) |
| Both tanks out | 31 | 29 | +1.9 points (-12.4 to +17.1) |
| Hits on the teammate a game | 0.88 | 0.85 | +0.03 (-0.22 to +0.30) |
| Same target above chance | +3.7 | +2.5 | +1.2 points (-2.0 to +4.3) |
| **Staying put** | 45.2% | 8.6% | **+36.6 points (+33.6 to +39.6)** |

- **Alone on the same games:** Haiku 10.43 kills and 11 wins; the careful script 11.06 kills and 12 wins.
- **Wins by variation:** 19 against 18, 19 against 20, 21 against 21.

## Against the yardstick

The team built to coordinate gained +12.4 points of wins and +0.30 on the win ratio over the same planner split in two.
- **The planned measures rule out a gain that large for the Haiku pair:**
  - the upper end of the wins interval is +10.5;
  - the upper end of the win ratio's interval is +0.28.
- **The margin is thin.**
- **The skill-adjusted gain in wins is wider and does not rule it out:** each team's own gain over its solo games
  reaches +14.3.
- **On variation 6 alone,** the Haiku pair lost its base less than the script team (3 against 9 in the API games). Over
  105 games that did not hold (15 against 17).

## The predictions

- **Held:**
  - PH1: wins within 10 points, interval including 0;
  - PH2: upper end below +12.4;
  - PH3: win ratio including 0, upper end below +0.30;
  - PH4: gain over alone in kills within 1.5;
  - PH6: 40-60% wins on variations 7-8, with 60% at the edge.
- **Wrong:** PH5. I expected the Haiku pair to lose its base clearly less. It does not (15 against 17).

## What it means for the paper

The plan's rule, fixed before any game, applies: the upper end of the wins interval is below +12.4.
- **With as many games as the team built to coordinate,** a second Haiku shows no coordination gain over a script team
  that cannot coordinate.
- **On the planned measures, the data rule out a gain as large as the coordinated planner's.** The margin is thin, and
  the skill-adjusted version does not rule it out.
- **The two teams play very differently and end the same.** The Haiku pair stands still in 45% of answers, against 9%.
  This is the paper's measurement point once more: play measures separate what outcomes do not.
- **Together with the team built to coordinate,** Finding 1 now rests on enough games:
  - coordination can pay in this game, and outcomes see it at 105 games;
  - a second Haiku shows none.

## Limits

- One model.
- The Haiku pair ran through the subscription route, and Haiku alone through the API. The routes matched on score and
  play on variation 6, but the gain-over-alone rows mix them.
- Batch B ran on the laptop (the same code, server and Claude Code version; Node 24 against 22). The laptop replays the
  cluster games exactly.
- One game a map and variation.

## Files

- **`tools/`:**
  - `heed_pairs.py`: the script team with the variation passed in;
  - `haiku_power.py`: the planned analysis.
- **`outputs/`:**
  - `haiku_power.txt`;
  - `heed78.jsonl` and `heed78_runs.tar.xz`: the 70 script games;
  - `haiku78_runs.tar.xz`: the 70 Haiku games with turn texts and sweep manifests, 2.96 MB;
  - `cluster_logs/`: the cluster job logs, the laptop batch's log and the two laptop monitor logs.
- **`jobs/`:** `heed78.sbatch` and `haiku.sbatch`.
