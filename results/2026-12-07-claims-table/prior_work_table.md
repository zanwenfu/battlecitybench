# Prior work behind each verdict, checked at the source (A1)

*Mon 7 Dec 2026, checked between about 8:00 pm and 8:30 pm ET. Free: web reading only. No model calls for the study, no
games, nothing paid.*

**What this is.** For each verdict of the paper plan (S1-S5, T1, T2) and for its three tools, this file lists the earlier
works that teach the same general lesson, and says exactly what is new in our study. It starts from section 4 of
`docs/paper_plan.md` and from `research_notes/question_value_2026-12-07.md`, and adds closer works found by search.

**How it was checked.** Every source below was opened on its own page (the arXiv abstract page, the full arXiv HTML
text, a venue page, or the PDF). Each entry says what was opened. Quotes are under 15 words.

**How the quotes were checked.** The pages were first read through a web reader that answers questions about a page.
Then a fresh reader (7 Dec, finished 8:50 pm ET) fetched the raw text of 49 arXiv abstract pages, 15 full arXiv HTML
texts and the Anthropic, Kaggle, ACL Anthology and NeurIPS pages, and searched them. All 61 quotes were found word for
word (Balduzzi et al. 2018 against the PDF, as before). Authors, versions, dates and stated venues match for all 49
arXiv entries. The errors it found are fixed below (one title, the Cheap Talk numbers, the Schedule-Rank-Profile
raters, ROAR's seeds, the Sparks quote, correction 4) and two UNVERIFIED facts are now confirmed (section 5).

## 1. The answer in short

- **The re-ask with the message's author changed is not a new design.** A September 2026 preprint, "Cheap Talk
  Stabilizes Strategic Interaction in LLM Agents", re-asks a model at every saved decision under seven message versions.
  These include the agent's own text shown as the partner's, the partner's text shown as the agent's own, and
  partner-styled dummy text. It finds that the speaker a text is shown as coming from matters, whoever wrote it: in
  Qwen, text shown as the partner's cut switching by about 13 points, and by about 4.5 when shown as the agent's own. It uses four small open models (7-9B) in
  matrix games and measures action probabilities only. Our re-ask applies this kind of design in a team video game.
  The plan must cite it and must not call the re-ask itself new.
- **The delay-only control has a close precedent.** An October 2026 preprint (Shin et al.) splits a real-time loss into
  a part due to time and a part due to decision quality, with a control matched to the player's delay. It studies small
  trained players in ViZDoom, not LLMs. GameDojo (November 2026) adds a fixed 200 ms delay to a scripted controller, but
  uses it as an upper bound, not as a control matched to each model's delay. What stays new is narrower: a player with
  no model, run at each LLM's own answer delay, as a control for that LLM's real-time drop.
- **The real-time verdict's general lesson is published.** GameDojo plays the same encounters paused and live and
  reports that in real time "all evaluated models score below Random in PG and achieve zero WR". ROAR also finds that
  real-time limits lower all five of its main models' scores. Our verdict adds the delay-only control and a
  never-moving tank as the floor.
- **The reference team at equal computation is still new in games, but its lesson is known outside games.** For LLM
  systems in general, single agents "match or outperform MAS on multi-hop reasoning tasks when reasoning tokens are
  held constant" (Tran and Kiela 2026). Anthropic reports that token usage alone explains 80% of the variance on one
  browsing test. In reinforcement learning, independent learners match joint learners on SMAC (de Witt et al. 2020). We
  found no game paper that plays a team that never plans together, given the same search as a team that does.
- **Games needed.** The advice to count runs and report power is old. Head-to-head counts are partly published (Game
  Arena, Schedule-Rank-Profile, MindGames). We found no paper that gives games needed for team or talk comparisons in
  LLM games. The closest is a June 2026 preprint that shows most reported coordination gains on a tool-use benchmark lie
  below its noise floor.
- **Corrections to our own notes** are listed in section 4. The largest: the research note says GameDojo's Sol wins
  "4% of them live against 0%". The paper's table shows the opposite: 4.6% paused and 0.0% live.

## 2. Summary table

| Verdict or tool | Earlier works with the same general lesson | What is new here |
|---|---|---|
| S1 Solo score | Construct validity is rarely checked (Bean et al. 2025). A trivial agent passes 38% of a benchmark's tasks (Zhu et al. 2025). A game harness changes scores a lot (lmgame-Bench). Reference players of known strength: chess engines at set levels (Game Arena), graded game AIs (BotzoneBench), known equilibrium values (GENSTRAT). | A ladder of scripts and search players whose ability we set, reading the same text as the models in the same game. The verdict is "broad tiers only", tested against a planned band of five scripts, and given with hints on and off. |
| S2 Real-time score | Paused against live play: VideoGameBench, GameDojo, ROAR, The World Won't Wait. Speed against quality: Real-Time Reasoning Agents, Win Fast or Lose Slow. A delay-matched control, outside LLMs: Shin et al. 2026. | A player with no model at each LLM's own answer delay, and a tank that never moves as the floor. The verdict is about the level of the scores, not the order of the models. |
| S3 One-on-one rank | Elo assumes transitive skill (Balduzzi et al. 2018). Elo values swing (Boubdir et al.). Dropping 0.003% of votes can change Chatbot Arena's top model (Huang et al. 2026). Similar models need more games (Game Arena). Pool-dependent ranks (BotzoneBench). Mixed findings on whether game ranks repeat general ranks (GENSTRAT, PokéAgent, lmgame-Bench). | A check, inside one game, of the head-to-head ranks against the same agents' solo order, stated on the first five agents and repeated on later duels. Not found elsewhere in this search; modest, one paragraph. |
| S4 Team wins | Policies that ignore the game state win many SMAC maps (SMACv2). Independent learners match joint learners (de Witt et al. 2020). Task skill does not imply coordination (ALEM). Capability does not predict cooperation (Yadav et al. 2026). Cross-play exposes partner-specific skill (Carroll et al. 2019; Hu et al. 2020). Single agents match multi-agent systems at equal computation (Wang et al. 2024; Tran and Kiela 2026; Anthropic 2025; Kim et al. 2025). Most coordination gains lie below a noise floor (Kaliyev and Maryanskyy 2026). Process measures see what end results miss (Collab-Overcooked). | The reference team at equal computation, in a game: a team that never plans together gets as much search as the team that does. Also one model driving both tanks, and measures of play beside wins. |
| S5 Talk effect | A reward gain from a channel is a coarse measure; change the messages to measure listening (Lowe et al. 2019; Jaques et al. 2019). Content and authorship swapped at saved decisions (Cheap Talk 2026). Replaced or reversed messages (Zhang and Emu 2026; Gong et al. 2026). Corrupted transcripts in Stag Hunt (Liu et al., REALM 2026). Win-based readings of talk (GovSim; BattleAgentBench). | The same kind of swaps at saved moments of a team video game, with length-matched content-free text, reported beside the effect on wins and on standing still. The planned partial-view re-ask, whose right answer is known from scripts, is not done yet. |
| T1 Lead with the setup | Changed task rules lower LLM scores (Wu et al. 2024). Changed game versions expose RL agents (HackAtari). Harness and prompt settings move game scores (lmgame-Bench; Sparks of Cooperative Reasoning). Paused against live play reverses one pair's order (The World Won't Wait). | One lead (top two over the middle three) tracked across four changes of setup in one game, with planned guesses written first. No claim about adaptation. |
| T2 Games needed | Seeds and power (Colas et al. 2018; Card et al. 2020; Agarwal et al. 2021; Gorsane et al. 2022; Miller 2024; Bean et al. 2025). Head-to-head counts (Game Arena; Schedule-Rank-Profile; MindGames). Coordination noise floor (Kaliyev and Maryanskyy 2026). Small game counts in LLM game papers (BattleAgentBench, GameDojo, Sparks). | Games needed per kind of score (solo, real time, head-to-head, team, talk) from paired games in one game. Team and talk counts not found elsewhere. Head-to-head counts are largely known. Outside rows wait for the audit (A5) and the public logs (A6). |
| Tool: delay-only control | Shin et al. 2026 (delay-matched control, ViZDoom, not LLMs). GameDojo (fixed 200 ms delay on a scripted controller, as an upper bound). | Applied to LLM agents, at each model's own delay. Not new as an idea. |
| Tool: reference team at equal computation | Tran and Kiela 2026; Anthropic 2025; Kim et al. 2025; Wang et al. 2024 (all outside games); de Witt et al. 2020 (RL). | New in a game, as far as this search found. |
| Tool: re-ask with content or author changed | Cheap Talk 2026 (closest); Lowe et al. 2019; Jaques et al. 2019; Zhang and Emu 2026; Gong et al. 2026. | Applied in a team video game, at saved moments of real games. Not new as a design. |

The method that holds the paper together (exact replay, the ladder of reference players, the map as the unit) has
partial precedents too. MindGames releases a "deterministic offline tournament protocol" (MG-Ref). Game Arena,
BotzoneBench and GENSTRAT use players or values of known strength. We found no LLM game paper with all three of exact
replay, reference players whose ability is set, and re-asks at saved moments. That is a statement about this search,
not a claim of "first".

## 3. Each verdict in detail

Each entry gives the source, what it shows, a short quote where useful, and what was opened.

### S1 Solo score: it measures skill, but only between broad tiers; hints on and off

- **Bean et al. 2025, "Measuring what Matters: Construct Validity in Large Language Model Benchmarks"** (NeurIPS 2025,
  Datasets and Benchmarks). A review of 445 LLM benchmarks. "only 16.0% of reviewed benchmarks conducted any statistical
  testing" (Section 3.6). "only about half (53.4%) of reviewed benchmarks justify why they are a valid measure" (Section
  3.8). Its checklist asks benchmarks to "Report the benchmark's sample size and justify its statistical power".
  *Opened: abstract page and full HTML.* The 16.0% is in the full text, not the abstract.
- **Zhu et al. 2025, "Establishing Best Practices for Building Rigorous Agentic Benchmarks" (the Agentic Benchmark
  Checklist)** (NeurIPS 2025, Datasets and Benchmarks; proceedings page opened). On τ-bench, "This trivial agent achieves a
  38% success rate" (Introduction) and beats a GPT-4o agent. Flaws can mis-state performance "by up to 100% in relative
  terms". *Opened: abstract page, full HTML, proceedings page.* The plan's "airline tasks" is confirmed in the full text:
  τ-bench "allows a trivial agent to pass 38% of tasks without knowledge of airline-ticketing rules", and its
  unsolvable tasks are "38% of the airline subset".
- **Hu et al., "lmgame-Bench: How Good are LLMs at Playing Games?"** (ICLR 2026; proceedings page opened). Scores with and
  without a game harness (perception and memory modules): "With harnessing, 86.7% of game runs beat the random
  baseline." It correlates game scores with about 20 other benchmarks: "every game probes a unique blend of
  capabilities". Most results average three runs. *Opened: abstract page, full HTML, proceedings page.* Closest prior
  for hints on and off.
- **Doerschuk-Tiberi et al. 2026, "Game Arena: Strategic LLM Evaluation in Competitive Environments"** (arXiv 2609.31473,
  technical report). Chess ratings are roughly calibrated against Stockfish skill levels (Section 2.4). *Opened: full
  HTML.*
- **Li et al. 2026, "BotzoneBench: Scalable LLM Evaluation via Graded AI Anchors"** (arXiv 2602.13214, preprint). It
  anchors LLM scores to "fixed hierarchies of skill-calibrated game Artificial Intelligence (AI)" in eight games.
  *Opened: abstract page only.* Its bots are opponents of known strength, not solo reference players.
- **Shadarevian et al. 2026, "GENSTRAT: Toward a Science of Strategic Reasoning in Large Language Models"** (arXiv
  2605.23238, v3, preprint). On 27 solved games, "frontier models play at the value of the equilibrium" and weaker
  models lose to it. *Opened: abstract page only.*
- **Heineman et al. 2025, "Signal and Noise"** (arXiv 2508.13144; venue not shown on the page). Benchmarks with more
  noise tell models apart less well. *Opened: abstract page only.*

**What is new here.** Reference players of known strength exist in other game evaluations, mostly as opponents or as
calibration points. Our ladder is made of solo players that read the same text as the models in the same game: five
scripts in a planned band, and search players with set computation. The verdict says which tiers the solo score can
tell apart, and it is given with hints on (the main measure) and hints off.

### S2 Real-time score: every model scores below a tank that never moves; a fixed delay alone does the same to a player with no model

- **Zhang et al. 2025, "VideoGameBench: Can Vision-Language Models complete popular video games?"** (arXiv 2505.18134, v3;
  no venue shown). The paused "Lite" setting exists because "We find inference latency to be a major limitation of
  frontier models". The best models complete about 0.48% in real time and 1.6% paused. *Opened: abstract page.*
- **Zhang et al. 2026, "GameDojo: Benchmarking Real-Time Interactive Agents in Video Games"** (arXiv 2611.30771, v1,
  23 Nov 2026; no venue). 120 boss fights in 20 games, played paused and live. One game is Battle City ("Top-Down Tank
  Defense", Table S1). Results are pooled over all bosses; there are no Battle City results on their own. In real time,
  "all evaluated models score below Random in PG and achieve zero WR" (Section 4.2). An "Idle" player scores 0.0 wins
  and 0.3 progress in every mode, so the models stay just above it (Sol 2.7 progress live). A scripted controller with
  game-state access gets "a fixed 200 ms delay" and serves as an upper bound. Three episodes per boss for models; no
  intervals. *Opened: abstract page and full HTML (first 100,000 characters).*
- **Wang et al. 2026, "ROAR: Benchmarking LMM Agents under Real-Time Constraints in Multiplayer Action-Shooter
  Games"** (arXiv 2610.24282, v3; comments say "NeurIPS 2026"; the track is not named). The game runs "without waiting
  for LMM inference". Every one of five main models scores lower on average at 250 ms and 40 ms steps than turn by turn. A heuristic
  bot stays level (0.31 to 0.34) and ties the best model at 40 ms (the bot is in Table 3, with four local open models;
  that it ties the best of the five main models in Table 2 was not confirmed word for word). Latency is measured (P50
  and P90). 20 seeds per model on the cooperative and single-agent levels; the competitive and mixed levels play every
  lineup of four models, under four rotations of the seats, with five seeds each. *Opened: abstract page and full HTML.* The plan
  had this as UNVERIFIED; it is now checked.
- **Pan et al. 2026, "The World Won't Wait: Evaluating and Teaching Agents Under a Live Clock"** (RealtimeBench; arXiv
  2610.20665, v1, 14 Oct 2026; no venue on the page). GPT-6.1-sol "outperforms the faster Jev when games are paused, but
  falls behind" when they keep running. *Opened: abstract page.* A search snippet called it ACL 2026; not confirmed.
- **Wen et al., "Real-Time Reasoning Agents in Evolving Environments"** (ICLR 2026; proceedings page opened). The aim is
  "effectively balancing reasoning depth and response latency". *Opened: abstract page and proceedings page.*
- **Kang et al. 2025, "Win Fast or Lose Slow"** (arXiv 2505.19481, preprint). In real-time games "faster responses
  directly translate into higher rewards" (Street Fighter). *Opened: abstract page.*
- **Shin et al. 2026, "Separating Decision Time from Decision Quality in the Real-Time Gap of Distilled Deciders"**
  (arXiv 2610.04810, v1; submitted to a journal). They "split the decider's gap to a zero-latency teacher into time and
  quality components", with a control in which the teacher waits as long as the decider. ViZDoom and a conveyor
  simulator; small trained deciders, not LLMs. *Opened: abstract page.* Closest prior for the delay-only control.

**What is new here.** That real time lowers LLM scores, even below simple baselines, is published (GameDojo, ROAR,
VideoGameBench). A control matched to a player's delay is published outside LLMs (Shin et al.). New here: a player with
no model, run at each LLM's own answer delay, shows that delay alone produces a drop of the same size; and a tank that
never moves is the floor that every model falls below. Two limits from the plan stay: the delay-only control is
exploratory, and so far it uses the nearest fixed delay (the plot at each model's own delay is A1 work).

### S3 One-on-one rank: head-to-head ranks mostly repeat the solo order

- **Balduzzi et al. 2018, "Re-evaluating Evaluation"** (NeurIPS 2018). "Elo bakes-in the assumption that relative skill
  is transitive" (Section 1). *Opened: abstract page; quote checked word for word in text taken from the PDF.*
- **Boubdir et al., "Elo Uncovered: Robustness and Best Practices in Language Model Evaluation"** (GEM workshop at EMNLP
  2023; NeurIPS 2024 poster, page opened). "individual Elo computations exhibit volatility"; reliability and
  transitivity "are not always satisfied". *Opened: abstract page and NeurIPS page.*
- **Huang et al., "Dropping Just a Handful of Preferences Can Change Top Large Language Model Rankings"** (ICLR 2026 per
  the arXiv page). "dropping just 0.003% of human preferences can change the top-ranked model on Chatbot Arena".
  *Opened: abstract page.*
- **Singh et al. 2025, "The Leaderboard Illusion"** (arXiv 2504.20879, preprint). Private testing and selective
  disclosure give "biased Arena scores". *Opened: abstract page.* A lesson about arena process, not about game counts.
- **Game Arena** (above). "models of similar strength require substantially more games to distinguish their ranks"
  (Section 4, on adaptive scheduling as a future step). 40 chess games per pair; 20,000 poker hands per pair; bootstrap
  intervals. *Opened: full HTML.*
- **Plomecka et al. 2026, "Schedule, Rank, Profile: Continuous Evaluation of LLM Agents in Games"** (arXiv 2611.28368,
  v1, 20 Nov 2026; no venue). An adaptive scheduler "saved 61.7% of episodes" (61.9% for the eight two-player games;
  53.3% for all ten when team games count once). Skill profiles come from expert ratings: 15 raters in all, 3 to 15 for each game (median 8.5). In the
  first 100,000 characters we found no test that a game's score measures the rated skills, and no reference players.
  *Opened: abstract page and full HTML (first 100,000 characters).*
- **BotzoneBench** (above). Peer tournaments give ranks tied to "transient model pools". *Abstract page only.*
- **Does a game rank repeat general strength?** The sources disagree. GENSTRAT says its leaderboard predicts strength on
  new games even after controlling for a general leaderboard (abstract page). Karten et al. 2026, "The PokeAgent
  Challenge", says "Pokemon battling is nearly orthogonal to standard LLM benchmarks" (arXiv 2603.15563, abstract
  page). lmgame-Bench finds each game tied to different skills (full HTML).

**What is new here.** Fragile and pool-dependent ranks are well known. We did not find a paper that checks a game's
head-to-head ranks against the same agents' solo scores in the same game. The check is modest: one paragraph, as the
plan says.

### S4 Team wins: a gap in team wins cannot be credited to coordination without a reference team that does not coordinate

- **Ellis et al., "SMACv2"** (NeurIPS 2023, Datasets and Benchmarks; poster page opened). "an open-loop policy conditioned
  only on the timestep can achieve non-trivial win rates" on many original SMAC maps. *Opened: abstract page and NeurIPS
  page.*
- **de Witt et al. 2020, "Is Independent Learning All You Need in the StarCraft Multi-Agent Challenge?"** (arXiv
  2011.09533; no venue on the page). Independent PPO "can perform just as well as or better than state-of-the-art joint
  learning approaches". *Opened: abstract page.*
- **Tessera et al. 2026, "Benchmarking Open-Ended Multi-Agent Coordination in Language Agents" (alem)** (NeurIPS 2026,
  Evaluations and Datasets, per the arXiv comments; v2, 24 Nov 2026). "individual task competence does not imply
  coordination competence". Its reference points are trained MARL agents, not a team that does not coordinate.
  *Opened: abstract page.*
- **Yadav, Black and Sourbut 2026, "More Capable, Less Cooperative? When LLMs Fail At Zero-Cost Collaboration"** (ICML
  2026, per the arXiv comments). "OpenAI o3 reaches only 17% of optimal collective performance" against 50% for o3-mini.
  They automate one side of the conversation to tell failures of ability from failures to share. *Opened: abstract
  page.*
- **Carroll et al. 2019, "On the Utility of Learning about Humans for Human-AI Coordination"** (NeurIPS 2019). Self-play
  can "create agents that can coordinate with themselves" but not with a human model. **Hu et al. 2020, "Other-Play"**
  (arXiv 2003.02979; no venue on the page). Self-play conventions "do not carry over to novel partners they have not been
  trained with". *Opened: abstract pages.*
- **Wang et al. 2024, "Rethinking the Bounds of LLM Reasoning: Are Multi-Agent Discussions the Key?"** (ACL 2024,
  Anthology page opened). "a single-agent LLM with strong prompts can achieve almost the same performance" as the best
  discussion method. *Opened: abstract page and Anthology page.*
- **Tran and Kiela 2026, "Single-Agent LLMs Outperform Multi-Agent Systems on Multi-Hop Reasoning Under Equal Thinking
  Token Budgets"** (arXiv 2604.02460, v2; preprint). Single agents "match or outperform MAS on multi-hop reasoning tasks
  when reasoning tokens are held constant". Many reported gains are "better explained by unaccounted computation and
  context effects". *Opened: abstract page.* The closest prior for equal computation; not a game.
- **Anthropic 2025, "How we built our multi-agent research system"** (engineering post, 13 Jun 2025). The multi-agent
  system beat a single agent by 90.2% on an internal test. On BrowseComp, "token usage by itself explains 80% of the
  variance". *Opened: the post.*
- **Kim et al. 2025, "Towards a Science of Scaling Agent Systems"** (arXiv 2512.08296, v3; preprint). With tools,
  prompts and compute held equal, "coordination yields diminishing returns once single-agent baselines exceed certain
  performance". *Opened: abstract page.*
- **Kaliyev and Maryanskyy 2026, "How Much Coordination Gain Is Real? A Paired Noise-Floor Protocol for Multi-Agent LLM
  Benchmarks"** (arXiv 2606.20695, v1; preprint). On τ²-bench retail with Claude Haiku 4.5, seven of ten recent
  coordination designs "report headline effects below this local floor". *Opened: abstract page.* Close to S4 and T2,
  but not a game.
- **Chen et al. 2024, "Scalable Multi-Robot Collaboration with Large Language Models: Centralized or Decentralized
  Systems?"** (ICRA 2024). Compares one planner for all robots, one per robot, and two hybrids; "a hybrid framework
  achieves better task success rates across all four tasks". *Opened: abstract page.*
- **Sun et al. 2025, "Collab-Overcooked"** (EMNLP 2025). Adds process measures of collaboration. Its Table 1 marks
  BattleAgentBench's collaboration evaluation as "E2E" (end to end), not process-oriented. *Opened: abstract page and
  full HTML.*
- **Wang et al. 2024, "BattleAgentBench"** (arXiv 2408.15971). No reference team that does not coordinate. "For API-based
  models, we run each stage 3 times"; no error bars. *Opened: full HTML.*

**What is new here.** The general lesson, that team gains can come from extra computation or from each member's own
skill, is published for LLM systems outside games and for reinforcement learning. New here: inside a game, a team that
never plans together is given as much search as the team that does, so a gap in team wins can be compared with a team
that cannot coordinate. We also add one model driving both tanks, and measures of play (hits on the teammate, staying
put) beside wins.

### S5 Talk effect: with a message channel a tank follows its teammate's text; wins show no detectable change; content matters; who wrote the lines made no detectable difference

- **Lowe et al. 2019, "On the Pitfalls of Measuring Emergent Communication"** (AAMAS 2019, per the arXiv comments). A
  reward gain from adding a channel "provides only a coarse measure of the agent's learned communication abilities"
  (abstract). In settings with other actions, "an increase in reward is still a loose measure". It separates positive
  signaling from positive listening, and measures listening by changing the message (causal influence of
  communication). *Opened: abstract page; quotes checked word for word in text taken from the PDF.*
- **Jaques et al., "Social Influence as Intrinsic Motivation for Multi-Agent Deep Reinforcement Learning"** (arXiv
  1810.08647, v4; the page shows no venue; our bibliography says ICML 2019). "Causal influence is assessed using
  counterfactual reasoning". *Opened: abstract page.*
- **Lorè, Zhu and Heydari 2026, "Cheap Talk Stabilizes Strategic Interaction in LLM Agents"** (arXiv 2609.16270, v1,
  14 Sep 2026; preprint). The closest prior. At each of 38,400 saved decisions it builds seven prompts in which "Only the
  current text block and its displayed speaker role vary": the partner's real message, the agent's own text shown as
  the partner's, the partner's text shown as the agent's own, the agent's own message, dummy text, partner-styled dummy
  text, and no message. The speaker the text is shown as coming from matters, whoever wrote it. In Qwen (Table 2), the
  partner's real message cut switching by 12.9 points, the agent's own text shown as the partner's by 13.1, the
  partner's text shown as the agent's own by 4.4, and the agent's own message by 4.7. The paper calls this an interaction
  of content and attribution. Partner styling on unrelated text raised switching in every model.
  Four open models (7-9B), four matrix games; outcomes are action probabilities on fixed histories, with no game replayed.
  *Opened: abstract page and full HTML (first 100,000 characters).*
- **Zhang and Emu 2026, "Do Latent Channels Actually Communicate? A Causal Audit of Latent Multi-Agent LLM"** (arXiv
  2607.26773; preprint). A message made for another example splits the effect into a generic and an example-specific
  part; "greater representational capacity does not establish that the receiver uses task-relevant information".
  *Opened: abstract page.*
- **Gong et al. 2026, "When Upstream Messages Override Correct Answers"** (arXiv 2609.36855; preprint). No message, the
  real message, or "a message with the opposite conclusion"; "an incorrect upstream message changes the answer in up to
  32% of cases". *Opened: abstract page.*
- **Liu et al. 2026, "Be Careful Who You Trust: Coordination Dynamics under Corrupted Communication in LLM Multi-Agent
  Games"** (REALM 2026 workshop at EMNLP, pages 508-523; ACL Anthology page opened). Corrupted transcripts in an N-player
  Stag Hunt; the drop in public success is "primarily mechanical"; simple threshold rules match the LLMs' action-match
  rates. *Opened: arXiv abstract page and Anthology page.* It changes the transcript, not the author.
- **Piatti et al. 2024, "Cooperate or Collapse" (GovSim)** (NeurIPS 2024, per the arXiv comments). Turning messages off,
  it concludes that "successful multi-agent communication between agents is critical for achieving cooperation".
  *Opened: abstract page.* An example of reading a win-type outcome as the value of talk.
- **BattleAgentBench** (above). Its talk test removes the channel so that "no agent could cooperate with any other",
  on stages 5-7 (Level 3), averaged: 3 runs x 3 stages = 9 games per condition for API models. Only two models scored
  lower without the channel. *Opened: full HTML.*

**What is new here.** Changing messages to measure listening is an old recommendation (Lowe et al.), and separating
content from authorship at saved decisions is published (Cheap Talk, in matrix games with small open models). New here:
the same kind of swaps at saved moments of a team video game, with content-free text of the same length, and the
result reported next to the channel's effect on wins and on standing still. The planned partial-view re-ask (true,
empty and false positions, with a known answer from scripts) would add a check whose right answer is known; it is not
done yet.

### T1 How the top two's lead moves with the setup

- **Wu et al., "Reasoning or Reciting? Exploring the Capabilities and Limitations of Language Models Through
  Counterfactual Tasks"** (NAACL 2024, per the arXiv comments). On task variants with changed rules, performance
  "substantially and consistently degrades" (wording from the page reader; check before quoting). *Opened: abstract
  page.*
- **Delfosse et al. 2024, "HackAtari"** (arXiv 2406.03997; no venue on the page). Changed colours, rewards and dynamics
  in Atari games; "current agents trained on the original environments include robustness failures". RL agents, not
  LLMs. *Opened: abstract page.*
- **lmgame-Bench** (above): the harness raises some scores several times over (for example Candy Crush from 17.0 to
  106.0 for claude-3-5-sonnet). *Full HTML.*
- **Ramesh et al. 2026, "Sparks of Cooperative Reasoning: LLMs as Strategic Hanabi Agents"** (ICML 2026 poster, per the
  search result; arXiv 2601.18077). Prompt settings move Hanabi scores by about 1 to 4 points out of 25. Each player configuration "is tested over 10
  games using a fixed set of random seeds across all models" (40 games a model in all). *Opened: full HTML (first 100,000
  characters).* The ICML page was not opened.
- **The World Won't Wait** (above): paused against live play reverses one pair's order.

**What is new here.** That scores and even orders move with the setup is well known. New here: one lead, the top two
over the middle three, followed across four changes of setup in one game (hints off, 30 bullets, the standing-still
rule, real time), each with a guess written before the games. The plan already keeps this as a table, with no claim about
adaptation.

### T2 Games needed

- **Colas et al. 2018, "How Many Random Seeds? Statistical Power Analysis in Deep Reinforcement Learning Experiments"**
  (arXiv 1806.08295; preprint). Links the number of seeds to the chance of statistical errors. *Opened: abstract page.*
- **Card et al. 2020, "With Little Power Comes Great Responsibility"** (EMNLP 2020). Typical translation test sets have
  "approximately 75% power to detect differences of 1 BLEU point". *Opened: abstract page.*
- **Agarwal et al. 2021, "Deep Reinforcement Learning at the Edge of the Statistical Precipice"** (NeurIPS 2021,
  Outstanding Paper). Most results "compare point estimates of aggregate performance"; it also re-checks "other widely
  used RL benchmarks". *Opened: abstract page.*
- **Gorsane et al. 2022, "Towards a Standardised Performance Evaluation Protocol for Cooperative MARL"** (NeurIPS 2022).
  A review of 75 papers finds "a complete absence of proper uncertainty quantification from one third" of them; the
  protocol's default is 10 independent runs with 95% intervals. *Opened: abstract page and full HTML.*
- **Miller 2024, "Adding Error Bars to Evals"** (arXiv 2411.00640; preprint). Clustered standard errors; "We therefore
  recommend using the paired version of the standard error estimate"; a power section. *Opened: abstract page and full
  HTML.*
- **Bean et al. 2025** (above): report sample size and justify power.
- **Game Arena** (above): 40 chess games per pair; similar models need more games.
- **Schedule-Rank-Profile** (above): a base of 20 episodes per ordered pair for most games, cut by the scheduler.
- **Wang et al. 2026, "MindGames: A Live Arena for Evaluating Social and Strategic Reasoning in Multi-Agent LLMs"**
  (arXiv 2605.29512, v1; no venue). "leaderboard validity differs sharply across environments"; in its second stage, at
  least 50 games in Secret Mafia and 30 in each other game; 29,571 games released under CC-BY-4.0 (stated in the full text).
  *Opened: abstract page and full HTML (first 100,000 characters).*
- **Kaliyev and Maryanskyy 2026** (above): coordination gains below a noise floor; the paper gives sample-size targets
  (not read).
- **Small counts in LLM game papers:** BattleAgentBench, 3 runs a stage and no error bars; GameDojo, three episodes per
  boss and no intervals; Sparks, 10 games per player count.

**What is new here.** Counting runs and reporting power is long-standing advice, and head-to-head counts are partly
published. New here: how many paired games each kind of score needs (solo, real time, head-to-head, team, talk), in one
game. We found no published counts for team or talk comparisons in LLM games. The outside rows (A5, A6) are not done.

## 4. Corrections to our notes found in this check

1. **GameDojo's paused and live numbers are reversed in the research note.** The note says Sol "wins 4% of them live
   against 0%". Table 3 (medium difficulty) shows GPT-6.1-Sol at 4.6% wins paused and 0.0% live. GameDojo also has no
   results for Battle City on its own; the game appears only in its list of environments (Table S1, "Top-Down Tank
   Defense"; Table 2, "Top-down combat").
2. **BattleAgentBench has code.** The plan's "Preprint, no code linked" is wrong: github.com/THUDM/BattleAgentBench,
   MIT licence, "based on and modified from battle-city-ai" (firemark/battle-city-ai). The research note already says so.
3. **ROAR is now checked.** The arXiv comments say "NeurIPS 2026"; the track is not named on the page, so "E&D" is not
   confirmed.
4. **The position-paper quote is used fairly.** "often reduce social interaction to aggregate success or judge-level
   preferences" is real (Xuan et al. 2026, arXiv 2605.17829, Section 12.2). The sentence opens "However, they still
   often reduce...", and "they" are the five benchmarks of the sentence before: SOTOPIA, MultiAgentBench,
   BattleAgentBench, MASEval and CooperBench. So the note's "naming BattleAgentBench among five" is right. The one
   citation inside the quoted sentence is SocialVeil. (An earlier version of this item said the reading was right only
   for the sentence before; the fresh-reader check corrected it.)
5. **Smaller points.** Bean et al.'s 16.0% is in the full text, not the abstract. Game Arena's "similar strength"
   sentence sits in Section 4, where adaptive scheduling is named as a future step. Schedule-Rank-Profile's 61.7%
   stands; counting each team-game episode once gives 53.3% for all ten games. The World Won't Wait shows no venue on
   arXiv; a search snippet's "ACL 2026" is not confirmed.

## 5. What could not be confirmed (UNVERIFIED)

- The Sparks of Cooperative Reasoning log licence ("MIT") and size ("92,923 turns") in the plan's A6 row. Neither is in
  the arXiv HTML. Check the dataset page before A6.
- Confirmed since the first version (fresh-reader check, 7 Dec): the "airline" part of the 38% claim (Zhu et al. 2025,
  full text), and MindGames' "18,915 Codenames player rows" (its Table 2: Codenames, 6,482 games and 18,915 player
  trajectories).
- Venues shown only by our bibliography or a search result, not by a page we opened: Jaques et al. (ICML 2019), Hu et
  al. "Other-Play" (ICML 2020), Sparks of Cooperative Reasoning (ICML 2026), The World Won't Wait (ACL 2026).
- BotzoneBench, GENSTRAT, Signal and Noise, Win Fast or Lose Slow, Shin et al., Tran and Kiela, Kaliyev and
  Maryanskyy, and alem were read on their abstract pages only. Their full texts should be read before the paper
  describes their methods in detail.
- Full texts cut at the reader's first 100,000 characters (GameDojo, Schedule-Rank-Profile, MindGames, Cheap Talk,
  Sparks, Bean et al.): later sections were not read. The fresh reader fetched these full texts and searched them for
  the quotes, which it found, but did not read the later sections for other content.

## 6. Sources opened (7 Dec 2026)

| Source | Address opened | Venue as shown | What was opened |
|---|---|---|---|
| Agarwal et al. 2021, Statistical Precipice | arxiv.org/abs/2108.13264 | NeurIPS 2021 (Outstanding Paper, per the page) | Abstract page |
| Anthropic 2025, Claude 3.7 Sonnet | anthropic.com/news/claude-3-7-sonnet | Post, 24 Feb 2025 | Post ("outperformed all previous models in our Pokémon gameplay tests") |
| Anthropic 2025, multi-agent research system | anthropic.com/engineering/multi-agent-research-system | Post, 13 Jun 2025 | Post |
| Balduzzi et al. 2018 | arxiv.org/abs/1806.02643 and the PDF | NIPS 2018 | Abstract page; PDF text |
| Bean et al. 2025 | arxiv.org/abs/2511.04703; arxiv.org/html/2511.04703 | NeurIPS 2025 D&B | Abstract page; full HTML |
| BattleAgentBench (Wang et al. 2024) | arxiv.org/html/2408.15971; github.com/THUDM/BattleAgentBench | arXiv preprint; code MIT | Full HTML; repository page |
| BotzoneBench (Li et al. 2026) | arxiv.org/abs/2602.13214 | Preprint | Abstract page |
| Boubdir et al. | arxiv.org/abs/2311.17295; neurips.cc/virtual/2024/poster/95297 | GEM 2023; NeurIPS 2024 poster | Abstract page; NeurIPS page |
| Card et al. 2020 | arxiv.org/abs/2010.06595 | EMNLP 2020 | Abstract page |
| Carroll et al. 2019 | arxiv.org/abs/1910.05789 | NeurIPS 2019 | Abstract page |
| Cheap Talk (Lorè, Zhu, Heydari 2026) | arxiv.org/abs/2609.16270; arxiv.org/html/2609.16270 | Preprint | Abstract page; full HTML (part) |
| Chen et al. 2024 | arxiv.org/abs/2309.15943 | ICRA 2024 | Abstract page |
| Colas et al. 2018 | arxiv.org/abs/1806.08295 | Preprint | Abstract page |
| Collab-Overcooked (Sun et al. 2025) | arxiv.org/abs/2502.20073; arxiv.org/html/2502.20073 | EMNLP 2025 | Abstract page; Table 1 |
| de Witt et al. 2020 | arxiv.org/abs/2011.09533 | Preprint | Abstract page |
| Game Arena (Doerschuk-Tiberi et al. 2026) | arxiv.org/abs/2609.31473; arxiv.org/html/2609.31473 | Technical report | Abstract page; full HTML (part) |
| GameDojo (Zhang et al. 2026) | arxiv.org/abs/2611.30771; arxiv.org/html/2611.30771 | Preprint | Abstract page; full HTML (part) |
| GENSTRAT (Shadarevian et al. 2026) | arxiv.org/abs/2605.23238 | Preprint | Abstract page |
| Gong et al. 2026 | arxiv.org/abs/2609.36855 | Preprint | Abstract page |
| Gorsane et al. 2022 | arxiv.org/abs/2209.10485; arxiv.org/html/2209.10485 | NeurIPS 2022 | Abstract page; full HTML (part) |
| GovSim (Piatti et al. 2024) | arxiv.org/abs/2404.16698 | NeurIPS 2024 | Abstract page |
| HackAtari (Delfosse et al. 2024) | arxiv.org/abs/2406.03997 | Preprint | Abstract page |
| Heineman et al. 2025, Signal and Noise | arxiv.org/abs/2508.13144 | Not shown | Abstract page |
| Hu et al. 2020, Other-Play | arxiv.org/abs/2003.02979 | Not shown | Abstract page |
| Huang et al., Dropping a Handful of Preferences | arxiv.org/abs/2508.11847 | ICLR 2026 | Abstract page |
| Jaques et al. | arxiv.org/abs/1810.08647 | Not shown | Abstract page |
| Kaggle Game Arena post (Google) | blog.google/technology/ai/kaggle-game-arena/ | Post, 4 Aug 2025 | Post ("a robust signal of their general problem-solving intelligence") |
| Kaliyev and Maryanskyy 2026 | arxiv.org/abs/2606.20695 | Preprint | Abstract page |
| Kang et al. 2025, Win Fast or Lose Slow | arxiv.org/abs/2505.19481 | Preprint | Abstract page |
| Kim et al. 2025 | arxiv.org/abs/2512.08296 | Preprint | Abstract page |
| Leaderboard Illusion (Singh et al. 2025) | arxiv.org/abs/2504.20879 | Preprint | Abstract page |
| Liu et al. 2026, Be Careful Who You Trust | arxiv.org/abs/2609.31704; aclanthology.org/2026.realm-1.34 | REALM 2026 (EMNLP workshop) | Abstract page; Anthology page |
| lmgame-Bench (Hu et al.) | arxiv.org/abs/2505.15146; arxiv.org/html/2505.15146; ICLR proceedings page | ICLR 2026 | Abstract page; full HTML (part); proceedings page |
| Lowe et al. 2019 | arxiv.org/abs/1903.05168 and the PDF | AAMAS 2019 (per comments) | Abstract page; PDF text |
| Miller 2024 | arxiv.org/abs/2411.00640; arxiv.org/html/2411.00640 | Preprint | Abstract page; full HTML |
| MindGames (Wang et al. 2026) | arxiv.org/abs/2605.29512; arxiv.org/html/2605.29512 | Preprint | Abstract page; full HTML (part) |
| More Capable, Less Cooperative? (Yadav et al. 2026) | arxiv.org/abs/2604.07821 | ICML 2026 (per comments) | Abstract page |
| PokeAgent Challenge (Karten et al. 2026) | arxiv.org/abs/2603.15563 | NeurIPS 2025 Competition Track (per the page) | Abstract page |
| Position paper (Xuan et al. 2026) | arxiv.org/abs/2605.17829; arxiv.org/html/2605.17829 | Preprint | Abstract page; full HTML |
| Real-Time Reasoning Agents (Wen et al.) | arxiv.org/abs/2511.04898; ICLR proceedings page | ICLR 2026 | Abstract page; proceedings page |
| ROAR (Wang et al. 2026) | arxiv.org/abs/2610.24282; arxiv.org/html/2610.24282 | NeurIPS 2026 (per comments) | Abstract page; full HTML (part) |
| Schedule, Rank, Profile (Plomecka et al. 2026) | arxiv.org/abs/2611.28368; arxiv.org/html/2611.28368 | Preprint | Abstract page; full HTML (part) |
| Shin et al. 2026 | arxiv.org/abs/2610.04810 | Submitted to a journal | Abstract page |
| SMACv2 (Ellis et al.) | arxiv.org/abs/2212.07489; neurips.cc/virtual/2023/poster/73695 | NeurIPS 2023 D&B | Abstract page; NeurIPS page |
| Sparks of Cooperative Reasoning (Ramesh et al. 2026) | arxiv.org/html/2601.18077 | ICML 2026 (search result only) | Full HTML (part) |
| alem (Tessera et al. 2026) | arxiv.org/abs/2606.08340 | NeurIPS 2026 E&D (per comments) | Abstract page |
| The World Won't Wait (Pan et al. 2026) | arxiv.org/abs/2610.20665 | Preprint | Abstract page |
| Tran and Kiela 2026 | arxiv.org/abs/2604.02460 | Preprint | Abstract page |
| VideoGameBench (Zhang et al. 2025) | arxiv.org/abs/2505.18134 | Not shown | Abstract page |
| Wang et al. 2024, Rethinking the Bounds | arxiv.org/abs/2402.18272; aclanthology.org/2024.acl-long.331 | ACL 2024 | Abstract page; Anthology page |
| Wen et al., see Real-Time Reasoning Agents | | | |
| Wu et al., Reasoning or Reciting? | arxiv.org/abs/2307.02477 | NAACL 2024 (per comments) | Abstract page |
| Zhang and Emu 2026 | arxiv.org/abs/2607.26773 | Preprint | Abstract page |
| Zhu et al. 2025, Agentic Benchmark Checklist | arxiv.org/abs/2507.02825; arxiv.org/html/2507.02825; NeurIPS proceedings page | NeurIPS 2025 D&B | Abstract page; full HTML (part); proceedings page |
