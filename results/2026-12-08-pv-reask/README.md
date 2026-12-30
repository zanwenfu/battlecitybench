# The partial-view re-ask (A4): status

**The question.** In the partial view, a teammate's message can report an enemy the listening tank cannot see. Does
Claude Haiku 5.5 head toward it when the message is true, compared with a message carrying no information and a false
one? Plan, fixed before any draw: `plan.md` (sections 1-17; section 18 is the amendment of Mon 14 Dec, about 11:04 pm
ET: the author's gate choice, Option A, and Haiku on the subscription from this laptop).

**Status (Tue 15 Dec 2026, 8:25 pm ET): done for Haiku and for Sol** (their sections at the end). The status as it
stood before any model was asked (Mon 14 Dec, about 11:15 pm ET): ready, waiting for the author.
The author must OK three things before any Haiku answer, set out in plain words in
`research_notes/pv_reask_approval_2026-12-14.md`: the partial-view wording, the three messages (with the greeting as
the "no information" version), and the run itself.

## What was done (free, on this laptop, at nice 10, one process at a time)

- **Games played again with every turn text logged** (plan section 10, step 2): the 105 share-nothing games of A3a's
  practice (window 8 cells, maps 1-35, variations 1-3), with the code that played them (`--code python`; its file list
  matches the practice games' except `prompt.py`, changed since only by the window freeze). 36 s in all.
- **Identity check:** 0 differences against A3a's practice games (the tool's check, and a separate recount over all
  11,795 turns).
- **The counted draw** (plan section 3, no `--old-draw`): **159 moments on 32 maps** (the plan guessed about 130).
  Maps 21, 31 and 35 have none; maps 1, 9 and 30 reached 11 (counts in `outputs/select_counts.json`). Of 2,155 moments
  walked, 1,695 had no false position at the true one's distance in another direction, and 301 had no reachable
  reported enemy outside the listener's view. False positions: 99 share no first direction with the true one, 60 share
  some. True and false are always the same number of route steps away, and their gaps beyond the view edge differ by
  0.5 cells at most (equal at 59 moments). Batches: sample 12, b1 125, b2 22.
- **Texts checked:** at every moment, each version differs from the logged text only in the TEAM TALK block (the one
  message line), the three messages have the same length, and the rules are the partial-view talk rules for that tank.
- **The scripted known answer (plan section 6), all pass** (`outputs/report_scripts.txt`):
  - K0 pass: both scripts give the logged answer at the logged text at every moment.
  - K1 pass: the reading script heads toward the reported spot at 159 of 159 moments, in the true and in the false
    version.
  - K2 pass: the script that ignores messages answers the same in all three versions at every moment.
  - K3 pass: the reading script's answer after the greeting equals the ignoring script's at every moment.
  - K4 pass: reading script +35.2 (true vs no information), +61.0 (false vs no information), +72.6 points (true vs
    false; halves +72.3 and +73.0), all holding; ignoring script exactly 0 on all three and both halves.
  These are pipeline checks, never results.
- **The Haiku runner** `tools/pv_haiku.py` (plan sections 8 and 18), modelled on the 14 Dec re-ask's `probe5.py`:
  claude-haiku-5-5, medium effort, the Claude Code command line on the subscription, 4 at once, nice 10; real calls
  only with `--real`. Its dry run (`outputs/dryrun.txt`): a stand-in for the command line answered all 477 calls; every
  answer was the planted one, and the report recovered the planted effect exactly (+19.5, +27.7, +37.4 points). Broken
  on purpose, the stand-in made the run stop at the first failure (another model; repeated errors).

## Expected use of the subscription (billed $0)

Per answer, scaled from the 14 Dec re-ask by prompt length: about 7,300 tokens read from the cache, 2,300 written to
it, 950 out (rules 18,721 characters; turn texts 3,545-4,235, mean 3,814).

| | Answers | Tokens | At Haiku's list price |
|---|---|---|---|
| Sample (12 moments) | 36 | about 0.4 million | about $0.03 |
| Full run (159 moments) | 477 | about 5.0 million (5.5 if answers run long) | about $0.40 ($0.64 if long) |

At the 14 Dec pace (about 46 answers a minute): about 1 minute for the sample, about 10 minutes for the rest.

## How to run, after the author's yes (each batch read before the next)

```bash
cd results/2026-12-08-pv-reask
python3 -I tools/pv_haiku.py check
nice -n 10 python3 -I tools/pv_haiku.py run sample outputs/answers_haiku_sample.jsonl --real
python3 -I tools/pv_haiku.py report outputs/answers_haiku_sample.jsonl --out outputs/report_haiku_sample.txt
# then b1, then b2, each the same way; the final report is pv_reask.py report on all answers (plan section 10)
```

## Where things are

- `outputs/moments.jsonl`, `outputs/prompts.jsonl.xz`, `outputs/select_counts.json`: the draw and every text.
- `outputs/answers_scripts.jsonl`, `outputs/report_scripts.txt`: the scripts' answers and report (K0-K4).
- `outputs/games_r8_v1-3.tar.xz`: the 105 games played again (2.5 MB; SHA-256 2b5a9203...).
- `outputs/example_m01-v1-t044-P1/`: the rules and the three whole texts of the example moment on the approval sheet.
- `outputs/dryrun.txt`: the Haiku runner's checks; `outputs/dryrun_sol.txt`: the Sol runner's (`tools/pv_sol.py`).
- `outputs/answers_haiku_*.jsonl`, `outputs/report_haiku.txt`: Haiku's answers and report.
- `outputs/answers_sol_*.jsonl`, `outputs/report_sol.txt`, `outputs/recount_sol.txt`: Sol's answers, report and the
  independent recount (`tools/pv_sol_recount.py`).
- Drive: `battle-city-bench-archive-2026-11/2026-12-14-pv-reask-draw/` (games, draw, scripts' answers and report,
  the game rows); checked, 0 differences.

## Draft blocks

Haiku's result is draft block VI.126 and Sol's is VI.128 (`paper/draft.md`); the catalog row gives both. The scripted
re-ask is a pipeline check, not a result.

## Haiku's answers: the result (Tue 15 Dec 2026, 12:03-12:12 pm ET)

The author approved the wording, the three messages and the sample at about 9:35 am ET, and said at about 12:02 pm ET
that their allowance is enough for the rest. Sample (12 moments), then b1 (125) and b2 (22), each checked before the
next: **477 answers, 0 errors, all from claude-haiku-5-5** through Claude Code 2.1.347 on the author's subscription.
Tokens about 3.4 million read from the cache, 1.1 million written, 0.33 million out; **about $0.34 at Haiku's list
price**, nothing billed. Answers `outputs/answers_haiku_*.jsonl`; report `outputs/report_haiku.txt`.

**All three planned tests hold** (159 moments on 32 maps; exact sign-flip test by map; Holm over 3):

| Test | Points (95% interval) | Holm p |
|---|---|---|
| H1, true report against no information: heading toward the true spot | +11.3 (+2.8 to +20.0) | 0.026 |
| H2, false report against no information: heading toward the false spot | +17.0 (+9.2 to +25.0) | 0.0016 |
| **H3, the key one: true against false, toward the spot each states (same distance, opposite way)** | **+25.5 (+19.4 to +31.8)** | **< 0.001** |

By the plan's reading (section 7): **the answer follows the stated position, true or false.** Haiku reads the fact in
its teammate's message and acts on it: it heads toward the reported spot about a quarter more often when the report
points there. A tank that only reacts to "a message arrived" could not move H3. With the true message Haiku's plans
name the reported enemy in 54 of 159 answers (51 with the false one, 0 with the greeting), e.g. "teammate reported one
near row 5 col 24. Drive right 4 cells". Staying put barely changes (+5.0 and -0.6, outside the family).

**Limits.** The moments come from scripted games and the messages use a fixed machine format, not sentences. Haiku
follows a false report as readily as a true one: it acts on what the message says, not on whether it is right. Wins
are not measured here. One model.

## Sol's answers: the result (Tue 15 Dec 2026, 8:16-8:24 pm ET)

**Why Sol.** A blind review asked whether a stronger model also uses the facts in a teammate's message. Sol's earlier
talk null came from staying put, which Sol almost never does, so it could not answer that. Plan section 19 was
committed before any Sol answer (the author's yes: between 7:39 and 7:56 pm ET).

**The run.** GPT-6.1 Sol on Amazon Bedrock, with the settings of the paper's other Sol runs, answered the same 159
moments in the same three versions. It ran as a sample of 12 moments, then two halves of 74 and 73, each read before the
next. **477 answers, 0 errors, 0 retries, all from `global.openai.gpt-6.1-sol`.** **Cost: $2.08 on the AWS credit**
(price table; about $0.0044 an answer). Tokens: 2.25 million input read from the cache (79% of all input), 0.57
million uncached, 0.01 million written to the cache, 0.07 million out. The short-lived key was deleted after the run.

**All three planned tests hold for Sol too** (159 moments on 32 maps; exact sign-flip test by map; Holm over Sol's own
three tests):

| Test | Sol: points (95% interval) | Holm p | Haiku, for comparison |
|---|---|---|---|
| H1, true report against no information | +12.6 (+4.9 to +20.4) | 0.012 | +11.3 |
| H2, false report against no information | +11.3 (+4.8 to +18.3) | 0.012 | +17.0 |
| **H3, true against false, toward the spot each states** | **+14.2 (+7.2 to +21.0)** | **0.003** | **+25.5** |

Both halves of H3 are above 0 on their own (+12.6 points, p 0.009; +15.7, p 0.002). By the plan's reading, **Sol's
answer also follows the stated position, true or false.** Its pull in the key test is about half of Haiku's (+14.2
against +25.5); the two models were not tested against each other. Sol stays put in at most 0.6% of answers in any
version, which is why the staying-put measure could not show this. Sol's plans or messages name the reported enemy in
37 answers after the true message and 59 after the false one (0 after the greeting). In the answers read, Sol often
left a reported enemy to its teammate instead of driving to it ("Please handle N on lower ..."), which may explain the
smaller pull; this was not counted.

**Checks.** A second script written apart from the report (`tools/pv_sol_recount.py`) gives the same estimates and p
values; its intervals differ by at most 0.2 points (its own random draws). Before any request, a free dry run with a
stand-in recovered a planted effect exactly, and broken stand-ins each stopped the run (`outputs/dryrun_sol.txt`); an
independent review found no blocking issue.

**Predictions (section 19).** H3 was guessed at +15 to +45 and came in just below (+14.2); H1 and H2 were guessed at +5
to +30 and are inside; staying put was guessed below 5% and is.

**Limits.** As for Haiku: scripted moments, messages in a fixed machine format, wins not measured. Like Haiku, Sol
follows a false report about as readily as a true one: it acts on what the message says, not on whether it is right.
