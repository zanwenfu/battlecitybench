# A second LLM for teams and talk: GPT-6 Luna (17 Nov 2026)

**Plan, fixed and pushed before any call:** `research_notes/luna_teams_talk_plan_2026-11-17.md` (predictions PL1-PL6).
**The author's yes:** X4 of `research_notes/experiments_plan_2026-11-17.md` ("yes we can run luna", 17 Nov about 3:30 AM
ET), about $10-30 on the AWS credit with an emergency stop of $40 in all; the key a short-lived Bedrock key made from the
author's Amazon login ("b"), the sign-in renewed by the author at 2:48 PM ET ("aws login"). **Paid by:** the AWS credit
(the account whose Luna limit is 4 million tokens a minute). **Why:** every blind reviewer said the teams and talk
findings rest on one model.

## Settings

gpt-6-luna at medium reasoning through Amazon Bedrock's OpenAI-compatible route (`global.openai.gpt-6-luna`), the answer
format as a strict JSON schema, the rules cached, output capped at 4,096 tokens, as in the paper's Luna games; turn mode,
30 frames an answer, 180 s.

## The key, and the first sample lost to it (my mistake)

- The first sample (map 1, variation 6: a team game and a talk game, from 2:50 PM ET on the cluster) stopped at turns
  91 and 93 with "401 Authentication failed". A Bedrock key made from an `aws login` sign-in lasts only as long as the
  sign-in's credentials, which last about 15 minutes; I had checked the key once, not how long it stays valid. $0.18
  spent; the two partial games are kept as records (`luna-sample-t`, `luna-sample-k`), not results.
- **Fix:** the OpenAI-compatible player reads the key from a file (`<api_key_env>_FILE`) before every request and, when
  a key is refused, waits (10-30 s, five times) and reads the file again before ending the game (a test in
  `python/tests/test_openai.py`). A laptop job makes a fresh key every 3 minutes (each lasts 5-15 more minutes); the
  Amazon credentials never leave the laptop.
- **The second sample** (`luna-sample2-*`, 3:08-3:26 PM ET, cluster) ran 18 minutes through four key changes: both
  games to the end, every check passed (below), no refused request.

## Measured load (from the samples' calls)

About 6-7 s, 5,500 tokens read (75% from the cache) and 600-650 written a call, at most 3,584 written; about $0.11 a
team game and $0.12 a talk game at list price. With the 4,096 cap reserved per request, about 85-90 thousand tokens a
minute a seat: batches run 20 games at once (40 calls) under the 4 million limit. Amazon's metrics showed no other Luna
use on the account in the 6 hours before.

## Where the games ran

- Samples on the Duke cluster. The first batch (the talk games, maps 2-35) started on the cluster at 3:36 PM ET and
  was cancelled 11 minutes in, when I moved the runs to the laptop (the author's choice, after the queue's estimates for
  the next batches ran to the next evening; I had not re-checked the queue just before cancelling): 22 partial games,
  $1.50, lost; kept as records (`luna-k6` on the cluster), not results.
- **All batches then on the author's laptop:** a private code copy equal to the cluster's Luna copy file for file; a clean
  environment holding only the key file; low priority; 20 games at once; the laptop's load and free memory logged every 2
  minutes. Luna's games are almost all waiting on Amazon: 2 games used 12 s of CPU in 18 minutes.

## Checks

- Every game with the talk test's checker (`results/2026-11-14-talk-test/tools/batch_check.py`): the rules as built for
  both tanks (v1.2 team rules, or 1.2-talk's), replay, the model, errors, retries, messages and TEAM TALK, usage.
- **Second sample:** both games won; replay exact; the rules as built; Luna only; 0 errors, no retries; a message with
  every answer and TEAM TALK in every turn of the talk game; 75-77% of tokens read from the cache.
- **The batches (laptop):** talk games, maps 2-35 (3:48-4:24 PM ET, 34 games, 1 retry, a message with all 7,674 answers);
  team games, variation 6 maps 2-35 (4:27-4:57 PM ET, 34), variation 7 (4:57-5:36 PM ET, 35), variation 8 (5:36-6:08 PM
  ET, 35). Every game passed every check; 0 unusable answers of 31,508 in the 140 games.
- **The re-asks (laptop, 4:25-5:18 PM ET):** 385 moments x 5 versions, built with every check passing at every moment (A
  rebuilt byte for byte; G and H split A's lines by author; D without TEAM TALK; F, G and H differing from A only in TEAM
  TALK); a 20-call sample read in full; 1,925 answers, all usable, no retries, Luna only.
- **Cost (logged, list price):** team games $11.31, talk games $4.24, re-asks $1.01, lost games $1.68: **$18.24 in all**
  (Amazon billed up to about 15% above the logs for Luna before; the stop was $40).

## Results (`outputs/luna_report.txt`, `outputs/probe_report.txt`)

**T, the Luna pair, against the heeding scripts (105 pairs):**

| Measure | Luna pair | Heeding scripts | Difference |
|---|---|---|---|
| **PL1 wins** | 61 | 59 | **+1.9 points (-9.5 to +12.4)**, p = 0.87 |
| **PL2 team kills** | 16.70 | 16.98 | -0.28 (-1.31 to +0.73) |
| Base lost | 5 | 17 | -11.4 points (-20.0 to -3.8) |
| Both tanks out | 39 | 29 | +9.5 points (-1.0 to +20.0) |
| Hits on the teammate a game | 1.43 | 0.85 | +0.58 (+0.27 to +0.91) |
| Same target above chance | | | -0.9 points (-4.5 to +2.9) |
| Staying put | 9.8% | 8.6% | +1.2 points (+0.1 to +2.3) |

Win ratio +0.16 (-0.05 to +0.37); gain over alone in kills +0.54 (-0.98 to +2.13), in wins -3.8 points (-16.2 to +8.6).
Alone on the same games Luna kills 10.24 a game and wins 18. The Haiku pair won 59 of the same games.

**K, Luna with the channel, against the Luna pair on variation 6 (35 pairs):**
- **PL3 standing still: +4.1 points (+2.0 to +6.2)**, p = 0.0004 (13.4% against 9.3%).
- **PL4 wins:** 20 against 19, +2.9 points (-14.3 to +22.9), p = 1.
- The nearer tank's distance from the eagle +0.19 cells, p = 0.74 (Haiku: 1.6 cells closer); team kills +0.29; hits on
  the teammate -0.63 a game (-1.17 to -0.09); standing still at the first turn -1.4 points.

**R, re-asked at 385 of its own talk moments:** staying put A 14.8%, D 10.9%, F 12.5%, G 15.6%, H 13.0%. A - D **+3.9
points (+1.0 to +6.8)**, p = 0.021; A - F +2.3 (-0.3 to +5.2), p = 0.15; H - G -2.6 (-5.2 to +0.0), p = 0.10; F - D
+1.6 (-0.5 to +3.6); H - F +0.5 (-1.8 to +3.1); G - F +3.1 (+0.8 to +5.5), p = 0.027.

## Predictions

- **PL1 held:** wins within 10 points of the scripts', the interval including 0 (+1.9).
- **PL2 held:** team kills within 1.5 (-0.28).
- **PL3 held:** the channel raises standing still, the interval above 0 (+4.1, at the bottom of the guessed +4 to +15).
- **PL4:** two-sided, no difference (+2.9).
- **PL5, in part:** A - D above 0 held (+3.9); A - F above 0 failed (+2.3, the interval reaching -0.3); H - G within 4
  points failed on its interval (-2.6, the interval reaching -5.2).
- **PL6 held:** no unusable answer.
- In the planned family (now 34 tests), PL3 holds after Holm (0.009); A - D does not (0.38), Benjamini-Hochberg keeps it.

## Plain conclusion

- **Teams:** a Luna pair wins as often as the heeding scripts and the Haiku pair (61, 59, 59) while playing differently
  (it rarely loses its base and hits its teammate more): the teams finding holds for a second model from another provider.
- **Talk:** the channel moves Luna in the same direction as Haiku, toward standing still, but by about a quarter as much
  (+4.1 against +15 to +19 points), and without the guarding: its nearer tank does not keep closer to the eagle. Re-asked,
  removing the channel lowers its standing still by 3.9 points; the extra message text adds no clear amount, and the
  teammate's lines move it more than its own. The direction holds across the two models; the size and the route do not.
- With both models, talking tanks hit each other less (Luna -0.63, Haiku -0.31 a game).

## Files

- `jobs/`: the cluster job scripts; the laptop batches ran `luna_batch.sh` (kept in `outputs/`).
- `tools/luna_report.py` (the plan's measures for T and K), `tools/luna_probe.py` (the re-asks).
- `outputs/luna_t_runs.tar.xz`: the 105 team games (T); `outputs/luna_k_runs.tar.xz`: the 35 talk games (K);
  `outputs/luna_lost_runs.tar.xz`: the 24 partial games lost to the key and the cancelled cluster batch (records only,
  not results); `outputs/luna_report.txt` (T and K); `outputs/probe_moments.jsonl`, `probe_prompts.jsonl.xz`,
  `probe_answers_*.jsonl`, `probe_report.txt` (R); `outputs/run_logs/`: each batch's log and check.
