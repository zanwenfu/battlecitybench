"""Numbers and tables for the appendix topics (free: no model, no key; reads result files only; exploratory).

    nice -n 10 python3 results/2026-11-09-appendix-topics/tools/appendix_topics.py      # from the repo root

1. Team mode: two copies of one player on every map with variation 6, against the same player alone on the same games
   (results/2026-11-04-statistics/outputs/games.json; results/2026-11-02-team/team-analysis.jsonl).
2. The four maps the prompt was developed on against the other 31, in the base games (the same games.json).
3. Play in the new games against the base game: the table is copied, not recomputed, from
   results/2026-11-09-blind-review-2/opponent-behaviour.md (written by tools/opponent_behaviour.py there).
4. Later prompt versions and higher effort: the counts, from the same games.json.
5. The games played before the prompt was frozen: counted from the names of the saved logs (the six batches in
   results/2026-11-01/logs and the 35 first single games in logs/first-single-games.tar.xz beside tools/).
Writes outputs/appendix_topics.txt beside tools/, and paper/acl/tables/tab_team.tex and tab_newgames.tex.
"""
import json
import random
import re
import tarfile
from collections import Counter
from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
OUT = Path(__file__).resolve().parents[1] / "outputs"
TABLES = ROOT / "paper" / "acl" / "tables"
games = json.loads((ROOT / "results/2026-11-04-statistics/outputs/games.json").read_text())
lines = []


def say(text=""):
    lines.append(text)
    print(text)


def boot(diffs, draws=10_000, seed=0):
    rnd = random.Random(seed)
    means = sorted(sum(rnd.choice(diffs) for _ in diffs) / len(diffs) for _ in range(draws))
    return means[int(0.025 * draws)], means[int(0.975 * draws) - 1]


# --- 1. team mode ---------------------------------------------------------------------------------------------------
say("1. Team mode: 35 games each (every map, variation 6); alone = the same player's base game on the same map")
analysis = [json.loads(x) for x in (ROOT / "results/2026-11-02-team/team-analysis.jsonl").read_text().splitlines()]
TEAM = [("Claude Haiku 5.5", "Haiku", "team-haiku"), ("TypeSafe Jev 1.14", "Jev", "team-jev"),
        ("Built-in game AI", "The game's own AI", None)]
team_rows = []
for full, short, label in TEAM:
    alone = {r["map"]: r for r in games["common105"][full] if r["variation"] == 6}
    pair = {r["map"]: r for r in games["team35"][full]}
    assert len(alone) == 35 and len(pair) == 35 and set(alone) == set(pair), full
    won = lambda rs: sum(r["result"] == "won" for r in rs.values())
    base = lambda rs: sum(r["result"] == "eagle" for r in rs.values())
    kills = lambda rs: sum(r["kills"] for r in rs.values()) / 35
    diff = [pair[m]["kills"] - alone[m]["kills"] for m in sorted(alone)]
    lo, hi = boot(diff)
    wdiff = [(pair[m]["result"] == "won") - (alone[m]["result"] == "won") for m in sorted(alone)]
    wlo, whi = boot(wdiff)
    row = {"short": short, "alone_won": won(alone), "alone_kills": kills(alone), "alone_base": base(alone),
           "pair_won": won(pair), "pair_kills": kills(pair), "pair_base": base(pair), "freezes": None, "borrowed": None}
    say(f"  {short}: alone won {won(alone)}/35, kills {kills(alone):.2f}, base lost {base(alone)} | pair won {won(pair)}/35, "
        f"kills {kills(pair):.2f} ({kills(pair) / 2:.2f} a tank), base lost {base(pair)} | pair minus alone: kills "
        f"{sum(diff) / 35:+.2f} ({lo:+.2f} to {hi:+.2f}), wins {sum(wdiff) / 35:+.3f} a game ({wlo:+.3f} to {whi:+.3f})")
    if label:
        rs = [r for r in analysis if r["label"] == label]
        assert len(rs) == 35
        both = sum(r["turns_both_alive"] for r in rs)
        with_kills = [r for r in rs if sum(r["kills"]) > 0]
        row["freezes"] = sum(sum(r["freezes"]) for r in rs) / 35
        row["borrowed"] = sum(sum(r["borrowed"]) for r in rs)
        wins = [r for r in rs if r["result"] == "won"]
        say(f"    a teammate's bullet froze a tank {row['freezes']:.2f} times a game, in {sum(sum(r['freezes']) > 0 for r in rs)} "
            f"of 35 games; spare lives taken from the teammate {row['borrowed']}, in {sum(sum(r['borrowed']) > 0 for r in rs)} "
            f"games ({sum(sum(r['borrowed']) > 0 for r in wins)} of its {len(wins)} wins); within 4 cells of each other on "
            f"{100 * sum(r['turns_within_4_cells'] for r in rs) / both:.0f}% of turns, in the same half of the map on "
            f"{100 * sum(r['turns_same_half'] for r in rs) / both:.0f}%; the tank with fewer kills made "
            f"{100 * sum(min(r['kills']) / sum(r['kills']) for r in with_kills) / len(with_kills):.0f}% of the pair's kills; "
            f"eagle destroyed by: { {k: sum(r['eagle_by'] == k for r in rs) for k in ('enemy', 'P1', 'P2')} }")
    team_rows.append(row)
gain = {r["short"]: r["pair_won"] - r["alone_won"] for r in team_rows}
say(f"  wins gained by pairing: {gain}")

tex = [r"\begin{table}[t]", r"\centering", r"\small", r"\setlength{\tabcolsep}{3pt}", r"\resizebox{\columnwidth}{!}{%",
       r"\begin{tabular}{@{}lrrrrrrr@{}}", r"\toprule",
       r" & \multicolumn{2}{c}{Alone} & \multicolumn{3}{c}{Pair} & & \\", r"\cmidrule(lr){2-3}\cmidrule(lr){4-6}",
       r"Player & Won & Kills & Won & Kills & A tank & Frozen & Lives taken \\", r"\midrule"]
for r in team_rows:
    fr = f"{r['freezes']:.2f}" if r["freezes"] is not None else "--"
    bo = str(r["borrowed"]) if r["borrowed"] is not None else "--"
    tex.append(f"{r['short']} & {r['alone_won']} & {r['alone_kills']:.1f} & {r['pair_won']} & {r['pair_kills']:.1f} & "
               f"{r['pair_kills'] / 2:.1f} & {fr} & {bo} \\\\")
tex += [r"\bottomrule", r"\end{tabular}}",
        r"\caption{Team mode: two copies of one player on the 35 maps (one variation), and the same player alone on the "
        r"same games. Won: games of 35. Kills: a game, for the pair together; \emph{A tank}: half of that. \emph{Frozen}: "
        r"times a game that a teammate's bullet froze a tank. \emph{Lives taken}: spare lives that a tank with none left "
        r"took from its teammate, over the 35 games. The game's own AI decides on every frame; its games were not "
        r"analysed for the last two columns.}", r"\label{tab:app-team}", r"\end{table}", ""]
(TABLES / "tab_team.tex").write_text("\n".join(tex))

# --- 2. the four development maps against the other 31 ---------------------------------------------------------------
say()
say("2. Base games (105 a player): the four maps the prompt was developed on (1-4) against the other 31")
SIX = [("Claude Opus 5.5", "Opus"), ("gpt-6.1-sol", "Sol"), ("Claude Sonnet 5.5", "Sonnet"), ("Claude Haiku 5.5", "Haiku"),
       ("gpt-6-luna", "Luna"), ("GLM 5 (open weights)", "GLM")]
split = {}
for full, short in SIX + [("TypeSafe Jev 1.14", "Jev"), ("Built-in game AI", "The game's own AI")]:
    rows = games["common105"][full]
    dev, rest = [r for r in rows if r["map"] <= 4], [r for r in rows if r["map"] > 4]
    assert len(dev) == 12 and len(rest) == 93, full
    mean = lambda rs: sum(r["kills"] for r in rs) / len(rs)
    split[short] = (mean(rows), mean(dev), mean(rest))
    say(f"  {short}: all 35 maps {mean(rows):.2f} kills a game | maps 1-4 {mean(dev):.2f}, won "
        f"{sum(r['result'] == 'won' for r in dev)}/12 | maps 5-35 {mean(rest):.2f}, won {sum(r['result'] == 'won' for r in rest)}/93")
order_all = sorted((s for _, s in SIX), key=lambda s: -split[s][0])
order_rest = sorted((s for _, s in SIX), key=lambda s: -split[s][2])
order_dev = sorted((s for _, s in SIX), key=lambda s: -split[s][1])
say(f"  order of the six LLMs on all 35 maps: {order_all}")
say(f"  order on the 31 maps outside development: {order_rest} (same order: {order_all == order_rest})")
say(f"  order on the 4 development maps: {order_dev}")

# --- 3. play in the new games: the table from opponent-behaviour.md ---------------------------------------------------
say()
say("3. Play in the new games against the base game (copied from results/2026-11-09-blind-review-2/opponent-behaviour.md)")
text = (ROOT / "results/2026-11-09-blind-review-2/opponent-behaviour.md").read_text()
CELL = re.compile(r"\**(\d+)% / (\d+)%: ([+-]\d+\.\d) pts \(([+-]\d+\.\d) to ([+-]\d+\.\d)\)\**")
play = {}
for head, key in (("## Duel", "duel"), ("## Race", "race"), ("## Free-for-all", "ffa"), ("## One against two", "r1")):
    block = text.split(head, 1)[1].split("\n\n", 2)[1]  # the first table: the same number of answers from the start
    for line in block.splitlines()[2:]:
        cells = [c.strip() for c in line.strip().strip("|").split("|")]
        fire, stay = CELL.fullmatch(cells[1]), CELL.fullmatch(cells[2])
        assert fire and stay, line
        play[(key, cells[0])] = [(int(m[1]), int(m[2]), float(m[3]), float(m[4]) * float(m[5]) > 0) for m in (fire, stay)]
        say(f"  {key} {cells[0]}: fire {cells[1]} | stay {cells[2]}")
assert len(play) == 7 + 3 + 7 + 5, len(play)


def cell(key, model, i):
    if (key, model) not in play:
        return "--"
    base, new, diff, clear = play[(key, model)][i]
    sign = "+" if diff >= 0 else "-"
    return f"{new}/{base} ${sign}{abs(diff):.1f}{'^{\\circ}' if clear else ''}$"


tex = [r"\begin{table*}[t]", r"\centering", r"\small", r"\setlength{\tabcolsep}{5pt}", r"\begin{tabular}{@{}lrrrrrr@{}}",
       r"\toprule",
       r" & \multicolumn{2}{c}{Eagle duel} & \multicolumn{2}{c}{Free-for-all} & \multicolumn{2}{c}{One against two} \\",
       r"\cmidrule(lr){2-3}\cmidrule(lr){4-5}\cmidrule(lr){6-7}",
       r"Player & Fires & Stays & Fires & Stays & Fires & Stays \\", r"\midrule"]
for model in ("Opus", "Sol", "Sonnet", "Haiku", "Luna", "GLM", "Jev"):
    if model == "Jev":
        tex.append(r"\midrule")
    tex.append(f"{model} & " + " & ".join(cell(k, model, i) for k in ("duel", "ffa", "r1") for i in (0, 1)) + r" \\")
tex += [r"\bottomrule", r"\end{tabular}",
        r"\caption{Play in three new games against the base game. Each cell gives the share of a player's answers that "
        r"ask to fire, or that ask to stay in place, in the new game / in the same player's base game on the same map "
        r"and variation (\%), and then the change in points. The base game is cut to as many answers from its start as "
        r"the new game has. $^{\circ}$The 95\% CI that resamples maps leaves out zero, before any correction for the "
        r"number of cells. Sonnet and Opus did not play one against two. Exploratory.}",
        r"\label{tab:app-newgames}", r"\end{table*}", ""]
(TABLES / "tab_newgames.tex").write_text("\n".join(tex))

# --- 4. later prompt versions and higher effort (the paired statistics are in the statistics report, sections 3-4) ---
say()
say("4. Later prompt versions: Haiku, 24 games on 16 maps, each paired with the frozen prompt on the same games")
for name, rows in games["prompt"].items():
    assert len(rows) == 24 and len({r["map"] for r in rows}) == 16, name
    say(f"  {name}: won {sum(r['result'] == 'won' for r in rows)}/24, eagle lost {sum(r['result'] == 'eagle' for r in rows)}, "
        f"kills {sum(r['kills'] for r in rows)} ({sum(r['kills'] for r in rows) / 24:.2f} a game)")
say("   Higher effort: 32 games on maps 1-4 (variations 6-13)")
for name, rows in games["effort"].items():
    assert len(rows) == 32 and {r["map"] for r in rows} == {1, 2, 3, 4}, name
    say(f"  {name}: won {sum(r['result'] == 'won' for r in rows)}/32, eagle lost {sum(r['result'] == 'eagle' for r in rows)}, "
        f"kills {sum(r['kills'] for r in rows) / 32:.2f} a game")

# --- 5. the games played before the prompt was frozen ---------------------------------------------------------------
# The prompt was frozen on 1 Nov 2026 at 6:32 pm US Eastern (the commit "Lock prompt v1.2", 23:32:52 UTC), after the 12
# games of the third version. A batch's logs carry the time the batch started.
LOCKED = "20261101T233252Z"
NAME = re.compile(r"(\d{8}T\d{6}Z)_(?:([\w.-]+)_)?anthropic-claude-(\w+)-5-5_(turn|realtime)_stage(\d+)_seed(\d+)\.jsonl")
ARCHIVES = [ROOT / "results/2026-11-01/logs" / f"{b}.tar.xz"
            for b in ("v1-base", "v1.1", "v1.1-sonnet", "v1.2", "map1-driving", "map1-v1.1")]
ARCHIVES.append(Path(__file__).resolve().parents[1] / "logs" / "first-single-games.tar.xz")
before = []
for archive in ARCHIVES:
    with tarfile.open(archive, "r:xz") as tar:
        for name in tar.getnames():
            stamp, batch, model, mode, stage, variation = NAME.fullmatch(name).groups()
            assert stamp < LOCKED, name
            before.append((batch or "single", model, mode, int(stage), int(variation)))
say()
say(f"5. Games before the prompt was frozen (saved logs): {len(before)}")
say("  by model: " + ", ".join(f"{m} {n}" for m, n in Counter(b[1] for b in before).most_common()))
say("  by batch: " + ", ".join(f"{m} {n}" for m, n in sorted(Counter(b[0] for b in before).items())))
single = [b for b in before if b[0] == "single"]
say(f"  single games: {len(single)}: " + ", ".join(
    f"{m} {mode} {n}" for (m, mode), n in sorted(Counter((b[1], b[2]) for b in single).items())))
say("  by map: " + ", ".join(f"map {m}: {n}" for m, n in sorted(Counter(b[3] for b in before).items())))
assert {b[3] for b in before} <= {1, 2, 3, 4}
starts = Counter((b[3], b[4], b[1]) for b in before if b[4] in (6, 7, 8))
say("  starts of base games (variations 6-8) played before the freeze: " + ", ".join(
    f"map {m} variation {v}: {n} ({model})" for (m, v, model), n in sorted(starts.items())))
assert {(m, v) for m, v, _ in starts} == {(1, 6), (1, 7), (1, 8)} and {model for _, _, model in starts} == {"haiku"}

OUT.mkdir(exist_ok=True)
(OUT / "appendix_topics.txt").write_text("\n".join(lines) + "\n")
