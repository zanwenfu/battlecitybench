# Real time at low effort: is the collapse the setting? (2026-11-05)

Author's yes to an 8-game sample ("yes to 1 and 2", ~8:35 pm ET) and, after reading it, to the other 132 games ("yes to all", ~9:10 pm ET). The blind review of
2026-11-05 asked this first: Table 6 ran every model at medium effort, so its collapse could be the setting rather than real time.

## What was played

- **Games:** Table 6's 35 games (every map x variation 6), in real time at normal speed, with the same rules and first turn as Table 6 (checked: every log's rules match, and every first turn asked at the same frame).
- **Players:** Opus, gpt-6.1-sol, Haiku and gpt-6-luna at low effort. Other settings as Table 6. Sol and Luna with their rules cached, which Table 6 didn't have, so a little of their speed-up may come from that.
- **Accounts:** Opus and Haiku on the Anthropic API, on the key the owner created for this project on 5 Nov (workspace ending gE5); Sol and Luna on AWS credits.

| Batch | Games | Projected | Spent, including answers that arrived after a game ended | Emergency stop |
|---|---|---|---|---|
| Sample: maps 1, 15 | 8 | about $1 | $0.50 | $3 |
| The other 33 maps | 132 | about $8 | $9.89 | $18 |

**$10.38 in all:** Opus $7.76, Haiku $0.47 (Anthropic); Sol $2.01, Luna $0.14 (AWS). Over the projection because Opus cost $0.22 a game on the other maps against $0.14 on the sample's two; the sweep reported it and every game finished. Each model's 33 games ran on their own job. 0 retried requests; 1 unusable answer in 2,700; 0 answers applied early. All logs replay exactly.

In the sample's first attempt the 4 Claude games stopped before any answer ($0) because the key in the Taste project had been changed; they were played on the new key.

## Result (`comparison.md`, from `tools/compare_low.py`)

**Low effort doesn't rescue real time.** 0 wins in 140 games. Models give 1.3 to 3.8 times as many answers a game, but kills don't rise in any clear way, and all four stay far below the never-moving tank (9.5 kills on these games).
Opus gets fewer kills at low than at medium (-1.94, p 0.019, Holm 0.075). So Table 6's collapse isn't only its setting.

## Limits

Two settings only, four of the seven models, one play of each game. It says nothing about high effort or about a faster server. Whether delay alone explains the collapse is `results/2026-11-05-realtime-delay`.

## Files

`comparison.md`; `tools/compare_low.py`, `tools/check_same_text.py`; `logs/` (140 logs with prompts, and the failed 4 of the first attempt); `sweeps/`; `jobs/rtlow.sbatch` and logs.
