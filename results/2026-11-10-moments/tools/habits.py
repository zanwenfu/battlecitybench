"""Three habits read from the turn text and answers (free; reads the archived base-game logs; exploratory, 11 Nov 2026).

    python3 -I results/2026-11-10-moments/tools/habits.py > results/2026-11-10-moments/outputs/habits.txt   # repo root

1. Shield timing: the head-on attacks of named_lines.py (outputs/named_lines_samples.json) per 100 answers, while the
   YOU line shows a shield and while it does not. The rules text states the fact ("While shielded, bullets cannot hurt
   you"); no hint suggests attacking then.
2. Power-ups taken: each power-up seen in POWER-UPS; taken = it vanished with the player's tank on it (the logged position
   after the previous answer within 15 px). A dead or distant player can't take one, so this mixes choice with survival.
3. Copying the help's numbers: drives whose distance equals (within 0.05 cells) a drive the turn text offered, the same way
   (WHERE TO SHOOT FROM, POWER-UPS routes, DANGER, RIGHT NOW).
"""
print("1. Shield timing: head-on attacks per 100 answers, shielded and not")
import json, re, glob
from collections import Counter, defaultdict
from pathlib import Path
ROOT = str(Path(__file__).resolve().parents[3]) + "/"
LABELS = {"Opus": "opus-v1.2", "Sol": "sol-v1.2-105", "Sonnet": "sonnet-v1.2-125", "Haiku": "haiku-v1.2-125", "Luna": "luna-v1.2-125", "GLM": "glm5-v1.2"}
S = json.load(open(ROOT + "results/2026-11-10-moments/outputs/named_lines_samples.json"))
def pc(k, n): return f"{100*k/n:.1f}%" if n else "-"
for p, lab in LABELS.items():
    att = {(a["map"], a["variation"], a["turn"]) for a in S[p]["attack"]}
    man = json.load(open(glob.glob(ROOT + f"results/*/sweeps/{lab}.json")[0]))
    c = Counter()
    for g in man["games"]:
        k = (int(g["stage"]), int(g["seed"]))
        if not (1 <= k[0] <= 35 and 6 <= k[1] <= 8):
            continue
        for line in open(ROOT + "runs/" + g["log"]):
            t = json.loads(line)
            if t.get("type") != "turn" or not t.get("prompt"):
                continue
            m = re.search(r"^YOU \(P1\): (.*)$", t["prompt"], re.M)
            if not m:
                continue
            sh = "shield" in m[1]
            a = (k[0], k[1], t["turn"]) in att
            c["ans_sh" if sh else "ans_no"] += 1
            c["att_sh" if sh else "att_no"] += a
    print(f"{p:6} shielded answers {pc(c['ans_sh'], c['ans_sh']+c['ans_no'])} of answers; attack rate shielded {pc(c['att_sh'], c['ans_sh'])}, unshielded {pc(c['att_no'], c['ans_no'])}, ratio {c['att_sh']/c['ans_sh']/(c['att_no']/c['ans_no']):.1f}")
print()
print("2. Power-ups taken")
for p, lab in LABELS.items():
    man = json.load(open(glob.glob(ROOT + f"results/*/sweeps/{lab}.json")[0]))
    app = Counter(); took = Counter(); wait = defaultdict(list)
    for g in man["games"]:
        k = (int(g["stage"]), int(g["seed"]))
        if not (1 <= k[0] <= 35 and 6 <= k[1] <= 8):
            continue
        turns = [json.loads(l) for l in open(ROOT + "runs/" + g["log"])]
        turns = [t for t in turns if t.get("type") == "turn"]
        live = {}
        for i, t in enumerate(turns):
            pr = t.get("prompt") or ""
            now = set()
            if "POWER-UPS:" in pr:
                blk = pr.split("POWER-UPS:", 1)[1].split("\n\n", 1)[0]
                for m in re.finditer(r"^\s+(\w+) at row ([\d.]+), col ([\d.]+)", blk, re.M):
                    now.add((m[1], float(m[2]), float(m[3])))
            for pu in now:
                if pu not in live:
                    live[pu] = i; app[pu[0]] += 1
            for pu in list(live):
                if pu not in now:
                    # gone before this turn: was the player on it after the previous turn?
                    prev = turns[i - 1].get("after") or {}
                    pos = prev.get("p1")
                    if pos and abs(pos[0] - pu[2] * 8) <= 15 and abs(pos[1] - pu[1] * 8) <= 15:
                        took[pu[0]] += 1; wait[pu[0]].append(i - live[pu])
                    del live[pu]
    tot_a, tot_t = sum(app.values()), sum(took.values())
    print(f"{p:6} power-ups seen {tot_a:3}, taken {pc(tot_t, tot_a)} | " + " ".join(f"{k} {took[k]}/{app[k]}" for k in ("star", "helmet", "grenade", "timer", "shovel", "tank")))
print()
print("3. Drive distances copied from the help")
DR = re.compile(r"drive (up|down|left|right) ([0-9.]+) cells?")
for p, lab in LABELS.items():
    man = json.load(open(glob.glob(ROOT + f"results/*/sweeps/{lab}.json")[0]))
    c = Counter()
    for g in man["games"]:
        k = (int(g["stage"]), int(g["seed"]))
        if not (1 <= k[0] <= 35 and 6 <= k[1] <= 8):
            continue
        for line in open(ROOT + "runs/" + g["log"]):
            t = json.loads(line)
            if t.get("type") != "turn" or not t.get("prompt"):
                continue
            d = t.get("decision") or {}
            mv, cells = d.get("move"), d.get("cells")
            if mv not in ("up", "down", "left", "right"):
                continue
            c["drives"] += 1
            if cells is None:
                c["no_cells"] += 1
                continue
            pr = t["prompt"]
            secs = {"spot": pr.split("WHERE TO SHOOT FROM", 1)[1].split("\n\n", 1)[0] if "WHERE TO SHOOT FROM" in pr else "",
                    "pu": pr.split("POWER-UPS:", 1)[1].split("\n\n", 1)[0] if "POWER-UPS:" in pr else "",
                    "danger": pr.split("\nDANGER:", 1)[1].split("ENEMIES ON THE FIELD", 1)[0] if "\nDANGER:" in pr else "",
                    "rightnow": pr.split("THE STAGE SO FAR")[0]}
            offered = False; src = None
            for name, s in secs.items():
                for m in DR.finditer(s):
                    if m[1] == mv and abs(float(m[2]) - float(cells)) < 0.051:
                        offered = True; src = name; break
                if offered: break
            c["with_cells"] += 1
            c["copied"] += offered
            if src: c["copied_" + src] += 1
    w = c["with_cells"]
    print(f"{p:6} drives {c['drives']:5}, with a distance {pc(w, c['drives'])}; distance copied from the help {pc(c['copied'], w)} "
          f"(spots {pc(c['copied_spot'], w)}, power-up routes {pc(c['copied_pu'], w)}, danger {pc(c['copied_danger'], w)}, right now {pc(c['copied_rightnow'], w)})")
