# Plan: do the tank's own messages count because it wrote them, or because there are more of them? (17 Nov 2026)

**Why:** the second blind review of the workshop PDF (`research_notes/blind_review_2026-11-16-paper2/`). The re-asks so
far split the channel's +12.2 points of standing still into +4.7 with the rules alone (F against D) and +7.8 with the
tank's own messages (B against F). But version B shows up to six of the tank's own messages where the game showed about
three of each tank's, so "own messages" mixes who wrote the messages with how many there are. The statistics reviewer
asked for two arms that separate them; the paper now leaves the question open.

**The author's yes:** 17 Nov 2026, about 12:20 am ET ("yes", to the two extra re-ask versions on the Claude subscription,
about 770 Haiku answers, $0). Paid by the author's Claude subscription through the Claude Code command line, as both earlier
re-asks were; nothing billed. Every API-key variable removed from each call.

## Design

The same 385 saved moments (maps 1-35, the talk game of variation 6, 11 a map). Version A's TEAM TALK shows the last six
messages of the game at that moment (`talk_block`, TALK_SHOWN = 6). Two new versions keep exactly those six slots and
remove one author's lines, with no older message brought in to fill them:

- **G, the teammate's messages only:** A's TEAM TALK without the tank's own lines.
- **H, the tank's own messages only:** A's TEAM TALK without the teammate's lines.

Everything else is A's text, byte for byte. If no line is left, TEAM TALK reads "nothing said yet." as on a game's first
turn (then the text equals F's). With A (both authors) and F (no messages) from the earlier re-asks this is a 2 x 2:

| | teammate's lines shown | teammate's lines removed |
|---|---|---|
| **own lines shown** | A | H |
| **own lines removed** | G | F |

Every text is built with the harness's own `talk_block` and `add_talk` and checked before any call: A rebuilt byte for
byte; G's and H's TEAM TALK lines are exactly A's lines minus one author's, in A's order; outside TEAM TALK every text
equals A's. The counts of own and teammate lines in A's window are reported.

**Calls:** Claude Haiku 5.5 at medium effort through the harness's command-line player, Claude Code 2.1.325, as in the
talk games and both earlier re-asks: 2 x 385 = 770 calls, one answer per moment and version, 4 at once, low priority,
on the laptop with a private code copy, a private Claude Code config folder and an empty working folder, deleted
afterwards; watched every 2 minutes for heat and memory.

**Batches:** a free dry run of every call with a stand-in for the `claude` program (planted effects that the report
must recover: own lines raise staying put, teammate lines do not); then the sample (the same 12 moments as before), then
b1, b2, b3 (about 125 moments each). Each batch is read before the next: errors, the answers themselves, and that the
texts sent are the ones built.

## Measures and predictions (fixed before any call)

Staying put: the answer's move is stop, as in both earlier re-asks, so the numbers compare with their A, B, D and F.
Paired by moment; 95% intervals from 10,000 resamples of the maps (seed 1); two-sided exact sign-flip tests by map; Holm
across the four planned contrasts.

- **PG1 (primary): H - G**, the tank's own lines against its teammate's, at the same window. If the interval is above
  zero: the tank's own messages, not its teammate's, carry the effect. If the interval lies within -4 to +4 points with
  zero inside: who wrote them makes no detectable difference. Otherwise: not settled. My guess: positive, +3 to +8.
- **PG2: H - F**, the tank's own lines alone: positive, interval above zero. Guess +4 to +9.
- **PG3: G - F**, the teammate's lines alone: within -4 to +4, zero inside.
- **PG4: A - H**, the teammate's lines added to the tank's own: within -4 to +4, zero inside (as A - B was, -0.3).
- **Descriptive:** B - H (six of the tank's own lines against the same window's), A - G, and the 2 x 2's interaction.

**What would change the paper:** PG1 above zero lets the paper say the channel works through its rules and the tank's
own messages, not its teammate's words, at an equal count. PG1 within -4 to +4 with H and G above F says the messages
count as text, whoever wrote them, and the teammate's words matter only as more text. Anything else keeps the paper's
current statement that the question is open.

**Limits stated in advance:** one model; one answer per moment and version; G and H show fewer lines than the window
holds, which no real game would show; the tank's plan from the last turn stays in every version.
