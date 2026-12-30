# What delay alone costs in real time, with no model (2026-11-05)

**Read with `results/2026-11-06-search-players`.** These scripts weren't built to plan for delay. A search that does, with free thinking, is clearly above the never-moving tank at 0.25 s and 0.5 s; from 2 s on none of the five no-model players played there clearly beats it. So these numbers show what delay does to these scripts, not to any player that moves.

Free: scripted players, no model and no key (author's yes to the free checks, 2026-11-05 ~8:35 pm ET). 490 games on the cluster, 31 minutes. All logs replay exactly, and 0 of 28,838 answers
applied before their delay had passed.

**What was played:** the never-moving tank and the careful hint follower (`results/2026-11-04-baselines/tools/play_baselines.py`), which read only the text a model reads, on Table 6's 35 games through the harness's own real-time runner, with
each answer held back 0.25, 0.5, 1, 2, 4, 8 or 16 s.

## Result (`comparison.md`, from `tools/analyse.py`)

| Script | Turn mode | 0.25 s | 0.5 s | 1 s | 2 s | 4 s | 8 s | 16 s |
|---|---|---|---|---|---|---|---|---|
| Never-moving tank, kills a game | 9.49 | 9.86 | 9.49 | 10.14 | 10.80 | 10.40 | 10.20 | 8.37 |
| Careful hint follower, kills a game | 11.49 | 7.31 | 6.54 | 4.89 | 4.06 | 5.66 | 5.63 | 5.97 |
| Careful hint follower, wins of 35 | 4 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |

- **Delay alone is enough to collapse play that moves.** A script with no model and no thinking falls from 11.5 kills to 4-7 and from 4 wins to 0, about where the models sit. A tank that doesn't move barely notices delay, so the turn-mode row used against the models in real time was fair.
- **No model clearly beats the script at about its own delay** (11 comparisons, 7 models at their settings and 4 at low effort). Three point the model's way, none clearly (Sonnet +1.00, Opus medium +0.54, Opus low +0.17); after correction Haiku at medium and Luna at low are clearly below.
- **Speed alone doesn't do it:** Jev answers in 0.2 s and gets 5.43 kills; the script at 0.25 s gets 7.31 (-1.89, p 0.012, Holm 0.086).

## Limits

- **The script was tuned on turn-mode text.** Its dodge rule fires in 0.8% of answers in turn mode and never in real time, and "Right now" falls from 10.5% to 4.6%, because the real-time text words these differently. So its real-time scores are probably too low, which makes "no model clearly beats it" conservative, but its 11.5-to-7.3 fall at 0.25 s isn't all delay.
- **Nearest delay only:** a model's answer time varies, while the script's is fixed.
- **Why kills rise again past 2 s isn't tested.** With long delays the script's moves are fewer and it uses its stand-and-fire rule more (46% of answers in turn mode, 64% at 16 s), which may be why.
- One play of each game per setting.

## Files

`comparison.md`; `per-game/delay-curve.jsonl`; `logs/delay-curve.tar.xz` (490 logs, no prompts); `tools/delay_curve.py`, `tools/analyse.py`; `jobs/delay.sbatch` and its log.
