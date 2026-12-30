# The final paid runs (8-9 Nov 2026, 11:13 pm to 12:03 am ET)

The author's yes, 8 Nov about 11:07 pm ET: "yes to this final list" (about $70; I said no other run would be requested
after it), with "you can use claude from aws now instead of anthropic key". Chosen after a blind review of every proposed
run (`results/2026-11-08-final-runs-review/`). Plans, fixed before any game or paid question:
`research_notes/analysis_plan_confirm_2026-11-08.md` (amendment) and `research_notes/analysis_plan_reading_2026-11-08.md`.

| Run | What | Games or questions |
|---|---|---|
| A | Hints off (prompt 1.2-nohints): Sonnet and Jev on the 23 maps not yet played without hints x variations 6-8 | 138 games |
| B | Limited bullets (1.2-ammo2, 30 bullets, one an answer): Sol, Sonnet, Haiku, Luna, GLM, Jev on the 23 other maps x variation 6 | 138 games |
| Reading | 100 questions about the board, shown as a hints-off turn, all 7 models | 700 answers |

## How it ran

- **Claude through Amazon Bedrock's Anthropic Messages route** (`claude.py`: the provider takes `base_url` and
  `api_key_env`; the request is the same with Bedrock's global model id). Two paid test turns each for Sonnet and Haiku
  first (about $0.02). Bedrock refuses the server-side refusal fallbacks field (400, "Extra inputs are not permitted"), so
  they are off there; they never fired in any game on the Anthropic key. Parity checked on the samples and the games:
  Sonnet answers average 70-86 output tokens with thinking on about 1% of answers (Anthropic key: 77-84, 0-1%); Haiku 577
  and 83% (Anthropic key: 548 and 88%); the same model names come back, and the rules are cached on the first answer and
  read after. Sonnet's 5,614 game answers through Bedrock had 1 unusable, none at the output cap.
- **Account limits read first** (Service Quotas): Sonnet 5.5 global 6M tokens a minute, Haiku 5.5 10M. Bedrock reserves
  each request's 16,000-token output cap, so Sonnet ran at most 18 games at once.
- **Games** (`cluster/final.sbatch all`, Duke job 13485483, code 6239dca as code38, server sha256 4596c5aca704455d, no
  engine change): the full Python suite on the cluster first (244 tests, OK, job 13485461); then two free tests (the whole
  flow with the stand-in, 276 practice games all replaying exactly; the check broken on purpose stopped the run); one
  sample game per sweep (map 2, variation 6), all 8 passing `gate.py`, read by hand; then the rest. All 276 games played to
  their end and replay exactly; 1 unusable answer (Sonnet, hints off).
- **A trap found before money:** the cluster's bash drops a single trailing "=" when `read` splits at "=", and the Bedrock
  key ends in one; the job reads its key file by whole lines.
- **Reading** (`cluster/reading.sbatch`, code 41ee7b0 as code40 for the rest): the questions built on the cluster are
  identical to the laptop's (md5 1d56d58cee723f1fde1c957932e06161); free tests and a stand-in run for every model; 5 paid
  questions a model, read by hand; the rest sent by option set (the answer schema is part of the cached prefix). Sonnet
  reasoned to the 16,000-token cap with no answer on 7 drive questions (counted wrong, as planned), which passed its stop
  before its first-hit questions; those 47 were then sent alone within the approved $5 (1 more unusable).
- **Keys:** only AWS_BEARER_TOKEN_BEDROCK and TYPESAFE_API_KEY, written for each job (mode 600) and deleted by it; no
  Anthropic key. The key folder on the cluster is empty.

**Cost (logged):** games $66.46 (Sonnet $39.13, Sol $11.86, GLM $11.78, Haiku $1.29, Luna $0.95 on the Amazon credit;
Jev $1.43 on TypeSafe); reading $4.42 (Sonnet $2.07, Opus $1.39, GLM $0.48, Sol $0.37, Haiku $0.05, Luna $0.03, Jev $0.02);
tests $0.02. **$70.90 logged, about $73.30 with GLM's bill at about 1.2 times its log**, against about $70 approved.

**Saved:** `logs/final-results.tar.xz` (4.2 MB, md5 505b0277b83735049556ecb1923b6d91: the games, the job's logs and
script; identical on the cluster, the laptop and Google Drive `battle-city-bench-archive-2026-11/final-runs-2026-11-08/`);
`reading/` (the questions, every answer, the jobs' logs; on Drive, 42 files, 0 differences).

## Results (`final-a.md`, `final-b.md`, `final-reading.md`, written by `tools/`)

**Run A, Question 1 (planned tests).** Kills a game without minus with hints, all 105 games a model (GLM 36):
Opus -0.35 and Sol -0.29 (ranges rule out a loss of more than 1.34 and 1.48 kills); Sonnet -3.03, Haiku -2.08, GLM
-6.67, Jev -1.55, each clear after Holm over 7 (0.0001, 0.034, 0.003, 0.009); Luna -0.94, not clear. The weaker five
minus the stronger two, per map: -1.89 (-2.92 to -0.86) with all five, **-1.58 (-2.62 to -0.55) without GLM**, and clear
with each weaker model left out. By the plan the paper states the group claim: the weaker models need the hints more.

**Run B, limited bullets (planned tests on the 138 new games).** B2 passes: the cut grows with need within models,
+9.98 points per stock of 30 (+6.20 to +13.89). **B3 fails:** the no-rule placebo's own slope is +5.93 (+1.85 to +10.56),
and the rule's slope minus it is +4.05 (-0.40 to +8.36). The plan's wording for this outcome: "cuts grow with need, but
not clearly beyond chance". Most of the slope is the shared noise of need and the normal game's firing share (the same
game gives both), which the placebo measures. I also drop the contrast between the rules (bullets rationed to need,
standing still cut to a floor): neither rule's tracking of need is clear beyond chance; this is my choice, the plan drops
it only if B2 fails. Pooled over all 35 maps B3 is +4.95 (+1.62 to +8.16), but that includes the 12 maps where the pattern was found, so it is not a pass.
- **Fire less, each model.** On the 23 fresh maps alone (B4, Holm over 18): Sol -20.5 points, Sonnet -11.7 and GLM -7.3
  clear; Haiku -6.2 and Luna -9.7 not after Holm (0.16, 0.09); Jev +2.1. Pooled over all 35 maps (Holm over 21; Opus on
  its 12): **6 of 7 clear** (Opus -23.9, Sol -21.4, Sonnet -10.8, Luna -10.0, Haiku -7.2, GLM -6.2); Jev +1.0, not clear,
  and it never needed a cut (0 of 35 normal games passed 30 firing answers).
- **Aim (kills per firing answer):** Sol +0.14 pooled, clear. Jev -0.16, clear, but as said for the first 12 maps the
  one-bullet-an-answer limit lowers this measure by itself (the careful script fell 0.21 to 0.14 under it), and the
  counts lean the same way: in normal games a firing answer is read from the turn's outcome text, which misses a bullet
  fired on the turn the tank reappears, while under the rule the engine's bullet count is used (42 of the 138 rule games
  differ by 1-2 bullets; Jev's undercount 4.5%, the others 0.5-2.5%). Corrected, Jev's fresh-map -0.189 is about -0.163 and
  Sol's +0.109 about +0.111; no conclusion changes, but "Jev aims worse" can't be claimed. Need (normal firing answers
  over 30) is slightly undercounted for the same reason.
- **Kills a game** fall clearly (pooled) for Sol, Sonnet, Luna and GLM.

**Run A's secondary measures** (planned, reported, not claimed): wins with / without hints Opus 54/49, Sol 49/48, Sonnet
8/2, Haiku 11/4, Luna 18/10, GLM 1/0, Jev 1/0; eagle lost Opus 5/9, Sol 5/0, Sonnet 16/37, Haiku 16/43, Luna 7/13, GLM
10/10, Jev 11/22.

**Reading (planned R1).** Correct answers, first hit (chance 16%) and drive (chance 50%): Opus 98% and 100%, Sol 92% and
100%, Haiku 88% and 98%, Sonnet 78% and 78%, Luna 76% and 90%, Jev 54% and 58%, GLM 34% and 56%. Sonnet hit the
16,000-token cap on 9 questions: 8 with no answer (counted wrong) and one answered wrong; of its usable answers it got 80%
and 91%. Every model reads first hits above chance; GLM's and Jev's drive answers are not clearly above chance. One
question (13) can't be settled from the text: a partly destroyed brick lies in the path just before the answer (enemy C),
and the text doesn't show which of its pieces remain. R2 (exploratory, 7 models, no test): GLM reads worst and loses most
without hints, but elsewhere reading and the loss line up only loosely (rank correlation of first-hit accuracy with the loss about +0.68): Jev reads poorly
yet loses 1.55 kills, less than Haiku (reads 88/98%, loses 2.08) and Sonnet (78/78%, loses 3.03).

**Independent check (free, 9 Nov 12:38 am ET):** a separate recomputation from the raw logs, answers and tables
reproduced every number above (ranges within resampling noise), found 49 of 50 first-hit answers by its own geometry
(all but question 13), and raised the wording points now in this file and the draft.
