# Do the tank's own messages count because it wrote them, or because there are more of them? (17 Nov 2026)

> **Correction, 7 Dec 2026:** The conclusion that the channel changes play "through the amount of message text it shows" is corrected: content-free text of the same length adds nothing over the empty channel (-0.3 points, -3.6 to +2.9), so the effect comes from what the messages say about the game; "whoever wrote them" stands, and so do the numbers here; see paper/draft.md VI.73.

**Plan, fixed before any call:** `research_notes/authorship_probe_plan_2026-11-17.md` (committed with the tool and the
texts before the first call; predictions PG1-PG4). **The author's yes:** 17 Nov, about 12:20 am ET ("yes"). **Paid by:**
the author's Claude subscription; nothing billed. **Why:** the second blind review of the workshop PDF
(`research_notes/blind_review_2026-11-16-paper2/`): version B of the earlier re-ask shows up to six of the tank's own
messages where the game showed about three of each tank's, so "the tank's own messages" mixed who wrote them with how
many there are.

## What was done

- **Moments:** the first re-ask's 385 saved talk moments (`results/2026-11-16-talk-probes`; two Claude Haiku 5.5
  teammates, prompt 1.2-talk, maps 1-35, variation 6, 11 a map).
- **Two new versions** (`tools/probe3.py build`), each keeping the game's own six-message window (TALK_SHOWN = 6):
  - **G, the teammate's lines only:** version A's TEAM TALK without the tank's own lines;
  - **H, the tank's own lines only:** version A's TEAM TALK without the teammate's lines.
  No older message fills the freed slots. With A (both) and F (none) from the earlier re-asks this is a 2 x 2.
- **Checks before any call:** A rebuilt byte for byte at all 385 moments; G's and H's TEAM TALK lines are exactly A's
  lines minus one author's, in A's order, and everything else equals A's text. 380 moments show three lines of each
  tank, 5 show one of each, so G and H always show the same number of lines. A free dry run of all 770 calls with a
  stand-in for the `claude` program recovered the planted effect (+16.1 points against about +18 planted).
- **Calls:** the harness's command-line player, Claude Haiku 5.5 at medium effort, Claude Code 2.1.325, as in the talk
  games and both earlier re-asks, on the laptop: a private code copy, a private Claude Code config folder, a clean
  environment without any API key, low priority, 4 calls at once, watched every 2 minutes for heat and memory.

## Results

`outputs/probe3_report.txt`. 770 answers in four batches (12:21-12:38 AM ET), all from claude-haiku-5-5, no errors, no
retries. Each batch's answers were read before the next (counts, staying put in G and H, and moments in full: the
lines shown beside the answer, its plan and message); none showed a surprise. In both new versions the plans answer the
lines shown (with only the teammate's lines, the tank responds to the teammate's plan).

**Staying put** (move is stop) at the same 385 moments; 95% intervals from 10,000 resamples of the maps:

| Version | Lines shown | Staying put |
|---|---|---|
| A, as played | 3 own + 3 teammate's | 61.6% |
| B, teammate silent | up to 6 own | 61.8% |
| H, own only (new) | 3 own | 59.5% |
| G, teammate's only (new) | 3 teammate's | 58.4% |
| F, talk rules, no messages | none | 54.0% |
| D, no channel | none, no talk rules | 49.4% |

**Contrasts** (paired by moment; exact sign-flip p by map; Holm over the four planned):

| Contrast | Points | p | Holm |
|---|---|---|---|
| PG1: H - G, own lines against the teammate's, same count | **+1.0 (-2.1 to +4.2)** | 0.63 | 0.63 |
| PG2: H - F, the tank's own lines alone | **+5.5 (+2.1 to +9.4)** | 0.006 | 0.023 |
| PG3: G - F, the teammate's lines alone | **+4.4 (+0.8 to +7.8)** | 0.032 | 0.095 |
| PG4: A - H, the teammate's lines added to the tank's own | +2.1 (-1.3 to +5.5) | 0.31 | 0.62 |
| A - F, both authors' lines against none (descriptive) | +7.5 (+4.2 to +10.9) | 0.0002 | |
| B - H, six own lines against the window's three (descriptive) | +2.3 (-1.0 to +5.7) | 0.25 | |
| Interaction (A - H) - (G - F) (descriptive) | -2.3 (-7.5 to +2.6) | 0.45 | |

- **Who wrote the lines makes no detectable difference.** Three lines raise standing still by about 5 points whoever
  wrote them (5.5 for the tank's own, 4.4 for its teammate's); six lines by about 7.5, whether half are the teammate's
  (A) or all are the tank's own (B, 7.8). An advantage of the tank's own lines above about 4 points is ruled out.
- **So the channel's +12.2 points split into +4.7 with its rules alone (F - D) and +7.5 with the message text shown
  (A - F), whoever wrote it.** With the earlier re-asks (A - B -0.3, A - C +2.1), what the teammate says makes no
  detectable difference either: the messages count as text in the window.

## Predictions (`research_notes/authorship_probe_plan_2026-11-17.md`)

- **PG1 failed:** the tank's own lines were predicted to count more (guess +3 to +8); H - G is +1.0. By the rule written
  in advance ("no detectable difference" if the interval lies within -4 to +4), the interval's upper end, +4.2, misses
  by 0.2 points, so strictly the question is not settled; any advantage of the tank's own lines is at most about 4
  points, against about 5 points for either author's lines over none.
- **PG2 held:** H - F +5.5, interval above zero, inside the guessed +4 to +9; it holds after Holm over the four.
- **PG3 failed:** the teammate's lines alone were predicted to make no difference; G - F is +4.4 (+0.8 to +7.8), p =
  0.032 (0.095 after Holm over the four).
- **PG4 held:** A - H +2.1, within 4 points, zero inside its interval.

## Plain conclusion

- The channel changes how Haiku plays through its rules and through the amount of message text it shows. The tank's
  own messages and its teammate's count about the same, and what the teammate says makes no detectable difference.
- So the earlier reading ("the tank's own messages, not the teammate's words") is withdrawn: version B's +7.8 came from
  showing more lines, not from who wrote them.

## Limits

- One model; one answer per moment and version; G and H show three lines where the game's window holds six, which no
  real game shows.
- The tank's plan from the last turn stays in every version, so the tank's own intentions are always partly visible.
- In a few games the two tanks signed their messages with each other's names for some turns (for example map 12,
  turns 98-100); the "you" and "teammate" labels come from the game's own sender records and are correct.

## Files

- `tools/probe3.py`: build, run and report; imports the two earlier re-ask tools unchanged.
- `outputs/moments3.jsonl`, `outputs/prompts3.jsonl.xz`: the line counts and every text sent.
- `outputs/answers_{sample,b1,b2,b3}.jsonl`: every answer (move, fire, cells, facing, plan, message, usage, latency).
- `outputs/probe3_report.txt`; `outputs/run_logs/`: the batches' logs and the heat and memory watcher's lines.
