"""What do players do when the careful script has nothing to follow? About half of all answers in Table 1's games, and where the top models pull ahead. Free: archived logs only, no model.

For each player: where its lead over the script comes from, rule by rule (share of answers x kills in the window); what the next answer's text offers after a nothing-to-follow answer; how far the
nearest enemy is before and after; and a sample of the plans written at those moments.
Usage: nothing_to_follow.py REPO_DIR CODE_PYTHON_DIR [OUT.md]"""
import collections, importlib.util, json, random, re, statistics, sys, tarfile
from pathlib import Path

repo, code = Path(sys.argv[1]), sys.argv[2]
sys.path.insert(0, code)
spec = importlib.util.spec_from_file_location("pb", repo / "results/2026-11-04-baselines/tools/play_baselines.py")
pb = importlib.util.module_from_spec(spec); spec.loader.exec_module(pb)
policy = pb.make_policy("hint-safe")
SWEEPS = {"Opus": "opus-v1.2", "Sol": "sol-v1.2-105", "Luna": "luna-v1.2-125", "Haiku": "haiku-v1.2-125", "Sonnet": "sonnet-v1.2-125", "GLM 5": "glm5-v1.2", "Jev": "jev-v1.2", "Careful script": "baseline-hint-safe"}
PLAYERS = list(SWEEPS)
want = {}
for p, label in SWEEPS.items():
    for g in json.loads(next(repo.glob(f"results/*/sweeps/{label}.json")).read_text())["games"]:
        if int(g["seed"]) in (6, 7, 8):
            want[g["log"]] = p
KILLS = re.compile(r"destroyed (\d+) enem")
ENEMY = re.compile(r"\(([0-9.]+) rows? (above|below) you, ([0-9.]+) cols? to the (left|right) of you\)|\(([0-9.]+) rows? (above|below) you\)|\(([0-9.]+) cols? to the (left|right) of you\)")
RULES = ["Turret", "Clear shot", "Firing spot", "Right now", "Dodge", "Power-up"]
WINDOW = 6
rng = random.Random(0)


def rule_of(t):
    return (policy(t["prompt"]).plan if t.get("prompt") else t["decision"].get("plan") or "?").rstrip(".")


def nearest(prompt):
    """Cells to the nearest enemy, along rows plus cols, from the turn text's ENEMIES section."""
    best = None
    for line in pb.section(prompt, "ENEMIES") if prompt else []:
        for m in ENEMY.finditer(line):
            g = m.groups()
            d = (float(g[0]) + float(g[2])) if g[0] else float(g[4]) if g[4] else float(g[6])
            best = d if best is None else min(best, d)
    return best


stats = {p: collections.defaultdict(collections.Counter) for p in PLAYERS}
near = {p: [] for p in PLAYERS}
plans = {p: [] for p in PLAYERS}
answers = collections.Counter()
seen = set()
for archive in sorted(repo.glob("results/*/logs/*.tar.xz")):
    with tarfile.open(archive) as tar:
        for m in tar.getmembers():
            name = Path(m.name).name
            player = want.get(name)
            if player is None or not name.endswith(".jsonl") or name in seen:
                continue
            seen.add(name)
            turns = [r for r in map(json.loads, tar.extractfile(m).read().decode().splitlines()) if r.get("type") == "turn"]
            k = [sum(int(x) for x in KILLS.findall(t.get("outcome") or "")) for t in turns]
            rules = [rule_of(t) for t in turns]
            for i, t in enumerate(turns):
                c = stats[player][rules[i]]
                answers[player] += 1
                c["n"] += 1; c["kills"] += sum(k[i:i + WINDOW])
                if rules[i] == "Turret" and i + 1 < len(turns):
                    c["next " + rules[i + 1]] += 1; c["with next"] += 1
                    d0, d1 = nearest(t.get("prompt")), nearest(turns[i + 1].get("prompt"))
                    if d0 is not None and d1 is not None:
                        near[player].append((d0, d1))
                    if (t["decision"].get("plan") or "").strip():
                        plans[player].append(t["decision"]["plan"].strip())
short = {p: p for p in PLAYERS}
L = ["# What happens when the careful script has nothing to follow", "", "Observational: from the logs of Table 1's 105 games per player. *Kills in the window*: this answer and the next five.", "",
     "## 1. Where the lead over the script comes from", "", "Each cell is share of answers x kills in the window, so a row adds up to about 6 x kills per answer. *Lead from nothing to follow* is that rule's part of the row's difference from the script.", "",
     "| Player | " + " | ".join(RULES) + " | Total | Lead over the script | Lead from nothing to follow |", "|" + "---|" * (len(RULES) + 4)]
base = {r: stats["Careful script"][r]["kills"] / answers["Careful script"] for r in RULES}
for p in PLAYERS:
    cell = {r: stats[p][r]["kills"] / answers[p] for r in RULES}
    tot, lead = sum(cell.values()), sum(cell.values()) - sum(base.values())
    part = f"{100 * (cell['Turret'] - base['Turret']) / lead:.0f}%" if p != "Careful script" and lead > 0 else "-"
    L.append(f"| {p} | " + " | ".join(f"{cell[r]:.3f}" for r in RULES) + f" | {tot:.3f} | {lead:+.3f} | {part} |")
L += ["", "## 2. After a nothing-to-follow answer", "", "| Player | Share of its answers | What the next answer's text offers: clear shot or a target right now | a firing spot | a power-up | still nothing | Nearest enemy before, median cells | Change after one answer, median |", "|" + "---|" * 8]
for p in PLAYERS:
    c = stats[p]["Turret"]; n = max(c["with next"], 1)
    d = near[p]
    L.append(f"| {p} | {100 * c['n'] / answers[p]:.0f}% | {100 * (c['next Clear shot'] + c['next Right now'] + c['next Dodge']) / n:.0f}% | {100 * c['next Firing spot'] / n:.0f}% | {100 * c['next Power-up'] / n:.0f}% | {100 * c['next Turret'] / n:.0f}% | "
             + (f"{statistics.median(x for x, _ in d):.1f} | {statistics.median(y - x for x, y in d):+.2f} |" if d else "- | - |"))
WORDS = (("Intercept, ambush, cut off", r"intercept|ambush|cut (it |him |them )?off|head (it |them )?off|catch"), ("From the side or behind", r"\bside\b|flank|behind"), ("Hold fire, gun ready, don't waste", r"hold (my |our |the )?fire|holding fire|gun ready|keep the gun|don.t waste|avoid wasting|not waste|save"),
         ("Wait, hold position", r"\bwait|hold (position|here|at|near)|stay (put|in place|here)"), ("Route, go around, reassess", r"route|around|reassess|re-check|passage"), ("Out of a line of fire, safe", r"line of fire|lines of fire|firing line|\bsafe"), ("Open or clear a way through brick", r"brick|clear (the|a) (way|path|lane|route)|open (a|the|up)"))
L += ["", "## 3. Words in the plans written at those moments", "", "Share of plans mentioning each. A rough count of words, not a measure of what the model actually did.", "", "| Player | Plans | " + " | ".join(w for w, _ in WORDS) + " |", "|" + "---|" * (len(WORDS) + 2)]
for p in ("Opus", "Sol", "Luna", "Haiku", "Sonnet", "GLM 5"):
    n = max(len(plans[p]), 1)
    L.append(f"| {p} | {len(plans[p])} | " + " | ".join(f"{100 * sum(bool(re.search(rx, x, re.I)) for x in plans[p]) / n:.0f}%" for _, rx in WORDS) + " |")
L += ["", "## 4. A sample of what they wrote at those moments", ""]
for p in ("Opus", "Sol", "Luna", "Haiku"):
    L += [f"**{p}**", ""] + [f"- {x[:170]}" for x in rng.sample(plans[p], min(10, len(plans[p])))] + [""]
text = "\n".join(L) + "\n"
if len(sys.argv) > 3:
    Path(sys.argv[3]).write_text(text)
print(text)
