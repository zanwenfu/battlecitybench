"""Why do the top models score above the scripts in turn mode? Free: only archived logs, no model called.

Takes the careful hint follower's rule on every turn text a model read (results/2026-11-04-baselines/tools/play_baselines.py), and asks: does the model do the same thing, what does it do when the
script has nothing to follow, and what happens next? The script's own games give the same rates from its side. All 105 Table 1 games per player. This describes what happened; it doesn't prove cause.
Usage: agreement.py REPO_DIR CODE_PYTHON_DIR [OUT.md]"""
import collections, importlib.util, json, re, sys, tarfile
from pathlib import Path

repo, code = Path(sys.argv[1]), sys.argv[2]
sys.path.insert(0, code)
spec = importlib.util.spec_from_file_location("pb", repo / "results/2026-11-04-baselines/tools/play_baselines.py")
pb = importlib.util.module_from_spec(spec); spec.loader.exec_module(pb)
policy = pb.make_policy("hint-safe")
SWEEPS = {"Claude Opus 5.5": "opus-v1.2", "gpt-6.1-sol": "sol-v1.2-105", "gpt-6-luna": "luna-v1.2-125", "Claude Haiku 5.5": "haiku-v1.2-125", "Claude Sonnet 5.5": "sonnet-v1.2-125",
          "GLM 5 (open weights)": "glm5-v1.2", "TypeSafe Jev 1.14": "jev-v1.2", "Scripted hint-safe (baseline)": "baseline-hint-safe"}
PLAYERS = list(SWEEPS)
want = {}
for p, label in SWEEPS.items():
    for g in json.loads(next(repo.glob(f"results/*/sweeps/{label}.json")).read_text())["games"]:
        if int(g["seed"]) in (6, 7, 8):  # Table 1's common set: every map at variations 6-8
            want[g["log"]] = p
KILLS = re.compile(r"destroyed (\d+) enem")
SHOTS = re.compile(r"fired (\d+) times")
WINDOW = 6  # this answer and the next five: 3 s of game time


def kind(move):
    return "stand" if move == "stop" else "turn" if (move or "").startswith("face_") else "drive"


def shots(o):
    m = SHOTS.search(o)
    return int(m.group(1)) if m else int(bool(re.search(r"\bfired\b", o)) and "did not fire" not in o)


stats = {p: collections.Counter() for p in PLAYERS}
rule = {p: collections.defaultdict(collections.Counter) for p in PLAYERS}
seen = collections.Counter()
for archive in sorted(repo.glob("results/*/logs/*.tar.xz")):
    with tarfile.open(archive) as tar:
        for m in tar.getmembers():
            name = Path(m.name).name
            player = want.get(name)
            if player is None or not name.endswith(".jsonl") or seen[name]:
                continue
            seen[name] += 1
            recs = [json.loads(x) for x in tar.extractfile(m).read().decode().splitlines() if x.strip()]
            turns = [r for r in recs if r.get("type") == "turn"]
            s, r0 = stats[player], rule[player]
            s["games"] += 1; s["seconds"] += recs[-1]["game_seconds"]
            s["logged_kills"] += sum(recs[-1]["kills"].values()); s["logged_deaths"] += recs[-1]["deaths"]
            k = [sum(int(x) for x in KILLS.findall(t.get("outcome") or "")) for t in turns]
            alive = [bool((t.get("after") or {}).get("p1")) for t in turns]
            died = [i > 0 and alive[i - 1] and not alive[i] for i in range(len(turns))]
            for i, t in enumerate(turns):
                d, o = t["decision"], t.get("outcome") or ""
                mv = d.get("move")
                s["answers"] += 1; s["kills"] += k[i]; s["shots"] += shots(o); s["deaths"] += died[i]
                s["ask_fire"] += bool(d.get("fire")); s[kind(mv)] += 1
                kw, dw = sum(k[i:i + WINDOW]), any(died[i:i + WINDOW])
                if t.get("prompt"):
                    sc = policy(t["prompt"])
                    r = (sc.plan or "?").rstrip(".")
                    same = mv == sc.move
                    s["with_prompt"] += 1; s["same_move"] += same; s["same_kind"] += kind(mv) == kind(sc.move); s["same_fire"] += bool(d.get("fire")) == bool(sc.fire)
                else:
                    r, same = (d.get("plan") or "?").rstrip("."), None
                c = r0[r]
                c["n"] += 1; c["kills"] += kw; c["died"] += dw; c["fire"] += bool(d.get("fire")); c[kind(mv)] += 1
                if same is not None:
                    c["same"] += same
                    tag = "agree" if same else "differ"
                    c[tag] += 1; c[tag + "_kills"] += kw; c[tag + "_died"] += dw
assert all(stats[p]["games"] == 105 for p in PLAYERS), {p: stats[p]["games"] for p in PLAYERS}
short = lambda p: p.replace("Scripted hint-safe (baseline)", "Careful script").replace(" (open weights)", "").replace("Claude ", "").replace("TypeSafe ", "").replace(" 5.5", "").replace(" 1.14", "")
L = ["# Why do the top models score above the scripts? What the 105 Table 1 games show", "",
     "No model was called. Observational: it shows where the difference appears, not what causes it. A window is the answer and the next five (3 s of game time).", "",
     "## 1. How each player plays", "",
     "| Player | Kills / game | Answers / game | Kills per 100 answers | Shots per kill | Lives lost per minute | Drive | Stand | Turn in place | Asks to fire |", "|" + "---|" * 10]
for p in PLAYERS:
    s = stats[p]; a = s["answers"]
    L.append(f"| {short(p)} | {s['kills'] / 105:.1f} | {a / 105:.0f} | {100 * s['kills'] / a:.1f} | {s['shots'] / max(s['kills'], 1):.1f} | {s['deaths'] / (s['seconds'] / 60):.2f} | "
             f"{100 * s['drive'] / a:.0f}% | {100 * s['stand'] / a:.0f}% | {100 * s['turn'] / a:.0f}% | {100 * s['ask_fire'] / a:.0f}% |")
L += ["", "Check against each game's own summary (counted here / logged): " + "; ".join(f"{short(p)} kills {stats[p]['kills']}/{stats[p]['logged_kills']}, lives {stats[p]['deaths']}/{stats[p]['logged_deaths']}" for p in PLAYERS) + ".",
      "", "## 2. How often a model does what the careful script would do on the same text", "", "| Player | Same move | Same kind of move (drive, stand, turn) | Same fire choice |", "|---|---|---|---|"]
for p in PLAYERS[:-1]:
    s = stats[p]; n = max(s["with_prompt"], 1)
    L.append(f"| {short(p)} | {100 * s['same_move'] / n:.0f}% | {100 * s['same_kind'] / n:.0f}% | {100 * s['same_fire'] / n:.0f}% |")
RULES = ["Turret", "Clear shot", "Firing spot", "Right now", "Dodge", "Power-up"]
L += ["", "## 3. By what the script would do at that moment", "", "*Turret* means the script has nothing to follow, so it faces up and fires.", "",
      "| Player | Script's rule | Share of answers | Same move as the script | Model drives | Kills in the window, per answer | Died in the window |", "|" + "---|" * 7]
for p in PLAYERS:
    for r in RULES:
        c = rule[p].get(r)
        if not c or not c["n"]:
            continue
        same = f"{100 * c['same'] / c['n']:.0f}%" if p != PLAYERS[-1] else "-"
        L.append(f"| {short(p)} | {r} | {100 * c['n'] / stats[p]['answers']:.0f}% | {same} | {100 * c['drive'] / c['n']:.0f}% | {c['kills'] / c['n']:.2f} | {100 * c['died'] / c['n']:.0f}% |")
L += ["", "## 4. What happens next when a model agrees or differs", "", "| Player | Rule | Answers agreeing | Kills / window, agree | Kills / window, differ | Died, agree | Died, differ |", "|" + "---|" * 7]
for p in PLAYERS[:-1]:
    for r in ("Turret", "Clear shot", "Firing spot"):
        c = rule[p].get(r)
        if c and c["agree"] > 20 and c["differ"] > 20:
            L.append(f"| {short(p)} | {r} | {100 * c['agree'] / c['n']:.0f}% | {c['agree_kills'] / c['agree']:.2f} | {c['differ_kills'] / c['differ']:.2f} | {100 * c['agree_died'] / c['agree']:.0f}% | {100 * c['differ_died'] / c['differ']:.0f}% |")
text = "\n".join(L) + "\n"
if len(sys.argv) > 3:
    Path(sys.argv[3]).write_text(text)
print(text)
