# Does the channel's effect come from any text, or from what the messages say? (17-18 Nov 2026; the author's Claude subscription)

**Plan, fixed and pushed before any call:** `research_notes/content_probe_plan_2026-11-17.md` (PC1-PC4). **The author's
yes:** to the experiment ("yes to all", 17 Nov about 8:45 PM ET, step 2 of the senior reviewer's plan), and to running
it with the texts shown ("yes to your best next step", 17 Nov about 11:30 PM ET, after the example texts and the cost:
1,155 Haiku calls on the subscription, no API cost, sample first). **Paid by:** the author's Claude subscription; nothing
billed. **Why:** the senior reviewer (`research_notes/blind_review_2026-11-17-paper3/review_senior.md`, M2): every
re-asked version that raised standing still showed Haiku-written talk, and 75% of those messages hold a holding word, so
"message text shown at all" could not be told from "talk about holding makes the tank hold". The reviewer tied this
check, with the teams fix, to a score of 5.

## Design

- **Moments:** the first re-ask's 385 saved talk moments (`results/2026-11-16-talk-probes`), as in every re-ask since.
- **Three new versions of each moment** (everything outside TEAM TALK is version A's text byte for byte, checked at all
  385 moments):
  - **N, neutral text:** A's six lines, same turns and authors, each message replaced by content-free sentences of about
    the same length ("Message received.", "Thanks for the update." ...; no position, enemy, direction, plan, holding or
    moving word). Total length 99.4% of A's.
  - **S, holding language removed:** A's lines with each sentence that holds a holding word (hold, guard, stay, wait,
    defend, protect, cover, camp, sit, anchor, park, stand still, stand by) replaced by content-free sentences of about
    its length; every other sentence as written. 75.6% of the 2,290 messages touched; total length 99.3% of A's.
  - **L, Luna's words:** version C (the teammate's lines swapped for another map's game, same turns) with the swapped
    lines from GPT-6 Luna's talk game on the same donor map instead of Haiku's (349 moments; 36 from another Luna map
    whose game lasted long enough). The tank's own lines as in A.
- **Comparisons** (points of staying put at the same moments; 95% intervals from 10,000 resamples of the maps; exact
  sign-flip p by map; Holm over PC1-PC4, and the four join the paper's planned family): PC1 N - F (does any text raise
  standing still?), PC2 A - N (does content add to it?), PC3 A - S (does talk about holding add to it?), PC4 C - L (does
  the author's style matter?).

## How it ran

- **Calls:** the harness's command-line player, Claude Haiku 5.5 at medium effort, Claude Code 2.1.325, as in the talk
  games and every earlier re-ask, on the laptop: a private code copy, a private Claude Code config folder, a clean
  environment without any API key, low priority, 4 calls at once, watched every 2 minutes for heat and memory.
- **Dry run (free, 17 Nov 11:32 PM ET):** all 1,155 calls with a stand-in for the `claude` program (it checks the command,
  the environment and the empty working folder, then plants effects): no errors; the planted levels came back (N 63.1%,
  S 64.9%, L 77.7% against about 63%, 63% and 75-78% planted). Joined with the earlier real answers, the report rebuilt A
  61.6%, F 54.0% and D 49.4% exactly as published, with all 385 moments in every comparison.
- **Sample (12 moments, 36 calls; 11:32-11:33 PM ET):** no errors or retries, all from claude-haiku-5-5. All 12 moments
  read in full: each version shows what it should, and the answers fit the board (the plans recap the game state; with
  neutral text the tank's own message still reports positions).
- **Batches** (b1 125 moments, b2 and b3 124 each; 3 calls a moment): b1 11:34-11:42 PM, b2 11:42-11:50 PM, b3
  11:50-11:58 PM ET (17 Nov). Every batch: no errors, no retries, every answer from claude-haiku-5-5 with its message.
  Each batch's answers were read before the next (counts, staying put by version, and moments in full: the lines shown in
  each version beside the answer, its plan and message); none showed a surprise. Haiku's plans never treat the
  content-free lines as odd (0 of 137 answers in the sample and b1 mention empty or repeated talk). The laptop stayed at a
  load of 3-6 with 35-41% memory free and no heat warning.
- **Speed and cost:** 1,155 calls in about 24 minutes of calling, 4 at once (median 4.2 s a call), as in every earlier
  re-ask on the laptop; more at once was not tried because the laptop is shared and runs hot. Tokens: 7.64 million read
  from the cache, 3.18 million written to it, 2,310 uncached, 0.95 million out. Nothing billed (the subscription).

## Results (`outputs/probe4_report.txt`; 385 moments, every version answered at every moment)

| Version | What the tank sees under TEAM TALK | Staying put |
|---|---|---|
| A, as played | the game's last six lines | 61.6% |
| C | the teammate's lines from another map's Haiku game | 59.5% |
| L (new) | C, with GPT-6 Luna's lines instead | 59.5% |
| S (new) | A, every sentence about holding made content-free | 57.9% |
| F | an empty channel: the talk rules, no messages | 54.0% |
| N (new) | A's lines as content-free text of the same length | 53.8% |
| D | no channel | 49.4% |

| Comparison (planned) | Points (95% interval) | p | Holm over PC1-PC4 | In the paper's family of 40: Holm, BH | Prediction |
|---|---|---|---|---|---|
| PC1: N - F, content-free text over the empty channel | -0.3 (-3.6 to +2.9) | 1 | 1.000 | 1, 1 | positive: **failed** |
| PC2: A - N, the real words over content-free text | **+7.8 (+4.4 to +11.4)** | 0.0002 | 0.001 | 0.006, 0.001 | positive: held |
| PC3: A - S, the holding language | +3.6 (+0.8 to +6.5) | 0.021 | 0.064 | 0.484, 0.043 | positive: held (before correction) |
| PC4: C - L, Haiku's words over Luna's, same donor game | 0.0 (-2.3 to +2.6) | 1 | 1.000 | 1, 1 | positive or near 0: held |

Descriptive: S - F +3.9 (+0.5 to +7.3), p = 0.043; L - F +5.5 (+2.6 to +8.3); N - D +4.4 (+1.0 to +7.8), about the rules'
share (F - D, +4.7); A - F +7.5 as before. A directional prediction is judged on the 95% interval before correction, as in
the paper's predictions table.

## Plain conclusion

- **Text alone does nothing.** Content-free sentences of the same length leave standing still at the empty channel's
  level; the interval rules out a rise of more than about 3 points. So the paper's earlier sentence "what raises standing
  still is that message text is shown at all" was wrong, and it is corrected.
- **What the messages say about the game does it.** The real messages raise standing still 7.8 points above
  content-free text (clear after every correction).
- **About half of that goes with talk about holding** (3.6 points, clear before correction, not after the paper's Holm
  correction; kept by Benjamini-Hochberg); the rest of the game talk (positions, enemies, plans) still raises standing
  still about 4 points over the empty channel.
- **Who writes the talk does not matter.** GPT-6 Luna's lines act as another Haiku game's do (0.0 points), and with the
  earlier re-asks (the tank's own words, another game's, one author's lines only) "whoever wrote them" stands.
- By the reading fixed in the plan: PC1 near 0 and PC2 clear, so content drives the effect; PC3 positive, so talk
  about holding drives part of it in particular. Neither of the reviewer's two readings holds alone: it is not any text
  shown (a distraction), and not only holding language priming holding.

## Files

- `tools/probe4.py`: build, run and report; imports the first re-ask's tool unchanged.
- `outputs/moments4.jsonl`, `outputs/prompts4.jsonl.xz`: each moment's sources and every text sent.
- `outputs/answers_{sample,b1,b2,b3}.jsonl`: every answer (move, fire, cells, facing, plan, message, usage, latency).
- `outputs/probe4_report.txt`; `outputs/run_logs/`: the batches' logs, the heat and memory watcher (script and lines) and
  the reader used after each batch. The launch command (environment as in "How it ran") is not kept: it names where the
  subscription token file lives.
