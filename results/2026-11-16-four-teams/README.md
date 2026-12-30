# All four two-tank teams on the same 105 games (16 Nov 2026, free)

> **Correction, 7 Dec 2026:** The "What stands" bullet "within one player, team outcomes see coordination with about 105 paired games" is withdrawn: the joint team's +12.4 points (p 0.018) does not survive correction for many tests, and a separate team given about the same computing wins 69 games against the joint team's 57; the table, the cross-player findings and the withdrawal of "a second Haiku shows none" stand; see paper/draft.md VI.58 and VI.60.

- **Asked for by** all three second-round blind reviewers (`research_notes/blind_review_2026-11-16/`). The positive
  control compares one player with itself, while the Haiku test compares two different players. Can the Haiku
  comparison see coordination at all?
- **What it is:** a re-tabulation of saved, already-checked games: maps 1-35 x variations 6-8, every game replays
  exactly. The two contrasts fixed in advance are marked PLANNED; the others are descriptive. Solo means the same player
  alone on the same 105 games.
- **Tool and output:** `tools/four_teams.py` and `outputs/four_teams.txt`.

## The table

| Team | Solo kills | Solo wins | Team wins | Team kills | Base lost | Both tanks out | Hits on the teammate* | Staying put |
|---|---|---|---|---|---|---|---|---|
| Search, separate | 11.14 | 19 | 44 | 14.92 | 32 | 29 | 3.16 | 28.4% |
| Search, joint (coordinates by construction) | 11.14 | 19 | 57 | 16.10 | 20 | 28 | 2.90 | 31.0% |
| Heeding scripts | 11.06 | 12 | 59 | 16.98 | 17 | 29 | 0.85 | 8.6% |
| Haiku pair | 10.43 | 11 | 59 | 16.31 | 15 | 31 | 0.88 | 45.2% |

\* From the shooter's outcome line, at most one hit a turn.

## Contrasts in wins

95% intervals, the maps resampled with their variations.

| Contrast | Wins (points) | Net share of pairs won | Gain in wins over alone |
|---|---|---|---|
| Joint minus separate (PLANNED: coordination, same player) | +12.4 (+3.8 to +21.0) | +0.30 (+0.11 to +0.49) | +12.4 |
| Haiku minus heeding scripts (PLANNED) | +0.0 (-11.4 to +10.5) | +0.09 (-0.12 to +0.28) | +1.0 (-12.4 to +14.3) |
| **Heeding scripts minus separate: two teams that do not plan together, equal solo kills** | **+14.3 (+1.9 to +26.7)** | +0.20 (-0.01 to +0.41) | +21.0 (+5.7 to +36.2) |
| Joint minus heeding scripts | -1.9 (-14.3 to +10.5) | +0.11 (-0.11 to +0.34) | -8.6 (-23.8 to +6.7) |
| Haiku minus joint | +1.9 (-7.6 to +11.4) | -0.18 (-0.37 to +0.01) | +9.5 (-4.8 to +22.9) |
| Haiku minus separate | +14.3 (+3.8 to +25.7) | +0.14 (-0.05 to +0.31) | +21.9 (+6.7 to +37.1) |

**The two gains compared directly:** (Haiku - heeding) minus (joint - separate), with the maps resampled jointly, is
-12.4 points (-24.8 to +0.0), and -0.22 (-0.52 to +0.08) on the net share.

## What it shows

- **Team outcomes depend on the kind of player as much as on coordination.** Two teams that do not plan together, with
  equal solo kills, differ by 14 points of wins: about the planner's coordination gain.
- **Solo skill does not carry over into team play the same way for every player.** The search wins more alone (19
  against 12) and less as a team (44 against 59). So the skill-adjusted gain gives spurious values and cannot isolate
  coordination.
- **A team that coordinates by construction ties a good independent team** (57 against 59). Read the Haiku way, it would
  show "no gain".
- **The Haiku pair ties both.** So this design cannot tell whether Haiku coordinates. "A second Haiku shows none" is
  withdrawn.
- **The planner's gain is largely a repair of its own base defence** (base lost 32 to 20). The heeding scripts (17) and
  Haiku (15) already defend the base, through the interface's hints. Whether coordination pays above good independent
  play is not shown.
- **What stands:**
  - within one player, team outcomes see coordination with about 105 paired games (joint against separate);
  - across players, they cannot isolate it;
  - the Haiku pair matches a script team that follows the interface's warnings.
- **Corrections to my earlier wording:**
  - The heeding scripts are not a team "that cannot coordinate". Holding fire when the teammate is in line is a teammate
    rule, supplied by the interface's warning.
  - The planned Haiku contrast can detect about 15.6 points of wins, not 12.6 (that was the planner's contrast).
