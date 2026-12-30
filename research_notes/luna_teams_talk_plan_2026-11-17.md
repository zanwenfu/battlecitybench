# A second LLM for teams and talk: GPT-6 Luna (plan, 17 Nov 2026, about 4:35 AM ET, before any call)

## Why

- **Every reviewer asked:** the teams and talk findings rest on one model, Claude Haiku 5.5. Do they hold for a second
  model from another provider?
- **Luna** is the natural second model: middle tier like Haiku (10.2 kills alone against Haiku's 10.4 on the same 105
  games), cheap, and already played in the paper (solo, duels, real time).
- **The author's yes:** X4 of `research_notes/experiments_plan_2026-11-17.md` ("yes we can run luna", 17 Nov, about 3:30
  AM ET), about $10-30 on the AWS credit, emergency stop $40 in all; the key as a short-lived Bedrock key made from the
  author's Amazon login, used only for these runs and deleted after ("b", 17 Nov).

## Games and calls

- **Luna:** gpt-6-luna at medium reasoning through Amazon Bedrock's OpenAI-compatible route (model
  `global.openai.gpt-6-luna`), the answer format as a strict JSON schema, the rules cached (`--cache-rules`; the text
  the model sees is the same either way), output capped at 4,096 tokens, as in the paper's Luna games. Turn mode, 30
  frames an answer, 180 s.
- **T, the Luna pair:** two Luna teammates, prompt v1.2 team rules (no talk), maps 1-35 x variations 6-8 (105 games).
  Compared, game by game, with the heeding script team on the same games (as the Haiku pair was), with Luna alone
  (the paper's solo games) and, as a description, with the Haiku pair.
- **K, Luna with the channel:** prompt 1.2-talk, maps 1-35 x variation 6 (35 games), paired with T's variation-6 games.
- **R, Luna asked again at its own talk moments:** the talk re-ask's rule for choosing moments (11 a map, from K's
  games), each asked in five versions: A as played; D no channel; F the talk rules with no messages; G the teammate's
  lines only; H the tank's own lines only (G and H keep the game's six-message window). One answer per moment and
  version: about 1,925 calls.

## Order (each step read before the next)

1. **The key:** a short-lived Bedrock key (12 hours at most) from the author's Amazon login on the laptop, written to a
   private file (mode 600), never printed; checked with one tiny call. On the cluster only while a batch runs, in a
   private folder, and deleted after the last batch, with the deletion checked.
2. **Free dry run** on the cluster with stand-ins (no model, no key), from a frozen copy of the code.
3. **Sample:** map 1, variation 6: one T game and one K game, read in full (replay, rules, the model, errors, retries,
   unusable answers, usage and caching, the answers and messages themselves). About $0.30.
4. **Batches:** T on maps 2-35, variation 6 (34 games); K on maps 2-35, variation 6 (34); T on variation 7 (35); T on
   variation 8 (35). Then R: a sample of 20 calls, then the rest. Each read before the next.
5. **Stop rules:** a replay problem; unusable answers above 2% of a batch's calls; an answer from another model;
   throttling that does not clear; a batch's logged cost above its emergency stop. Stop and report.

## Measures

- **T against the script team** (paired by map and variation, 105 pairs; the Haiku pair test's measures and tool):
  wins (primary), the win ratio, team kills, gain over alone in kills and wins, base lost, both tanks out, hits on the
  teammate, same target above chance, staying put.
- **K against T on variation 6** (35 pairs; the talk test's measures and tool): standing still (primary), wins, team
  kills, the nearer tank's distance from the eagle, same target above chance, hits on the teammate, standing still at
  the first turn.
- **R:** staying put in each version at the same moments; the contrasts A - D, A - F, F - D, H - G, H - F, G - F; exact
  sign-flip p by map.
- 95% intervals from 10,000 resamples of the maps (with their variations), seed 1.

## Predictions (fixed before any call)

- **PL1, teams:** the Luna pair's wins are within 10 points of the script team's, the interval including 0 (Haiku: +0.0).
- **PL2, teams:** team kills within 1.5 of the script team's.
- **PL3, talk:** Luna stands still more with the channel than without, the interval above 0 (guess +4 to +15 points;
  Haiku +15.4).
- **PL4, talk:** wins with and without the channel, two-sided; no direction guessed.
- **PL5, re-ask:** A - D above 0 (the channel raises staying put at the same moments); A - F above 0 (the message text
  adds to the rules alone); H - G within 4 points (who wrote the lines makes no difference).
- **PL6:** unusable answers below 1% of calls.
- Holm over the planned tests PL1, PL3 and PL5's three contrasts. Every prediction is reported, held or failed.

## What it changes in the paper

- The teams and talk findings no longer rest on one model; the talk mechanism (rules plus the amount of message text,
  not who wrote it) is tested on a second model from another provider.
- If Luna differs (for example, the channel does not change its play), the paper says the talk effect is
  model-specific, which is itself a finding about what talk measures.

## Cost, account and time

- **Paid from the AWS credit** (the account whose Luna limit is 4 million tokens a minute, shared with nothing else this
  morning). List price at Luna's rates ($0.10 a million tokens read, $0.01 cached, $0.50 written): about $0.06-0.16 a
  team game, $0.08-0.20 a talk game, about $1-3 for the re-asks; about $12-28 in all. Amazon billed about 15% above the
  logged cost for Luna before 5 Nov.
- **Emergency stops** (logged cost, list price): the sample $0.60; each batch of about 35 games $6; the re-asks $4;
  together $34.60, so with Amazon's 15% the bill stays under the $40 stop.
- **Time:** about 15-25 minutes a batch at 16 games at once (32 calls at a time; on 2 Nov, 25 at a time used 1.8 million
  of the 4 million tokens a minute).
