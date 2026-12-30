"""Is 'kills at targets the hints pointed to are about equal' a matter of supply or of use? (free; reads the turn
tables and outputs/kill_frames_*; exploratory, 12 Nov 2026).

    python3 -I results/2026-11-10-moments/tools/opportunity_check.py TABLEDIR          # repo root

Per player, base games: answers in which LINES OF FIRE names an enemy first in one of the player's lines (shown), per
1,000 answers; the share of those in which the player fires in place that way (takes it; a crude measure: a player
that keeps firing while its bullet flies takes the same shot several times); the share of taken shots whose bullet
destroyed that enemy (95% interval, games resampled); 'shown' kills per 1,000 answers; answers in which WHERE TO SHOOT
FROM lists a spot, per 1,000 answers; 'offered' kills per such answer. Writes outputs/opportunity_check.txt.
"""
import json, random, sys
from collections import Counter, defaultdict
from pathlib import Path
TOOLS = Path(__file__).resolve().parent
sys.path.insert(0, str(TOOLS))
import kill_report as KR
OUT = TOOLS.parent / "outputs"
P = ["Opus", "Sol", "Sonnet", "Haiku", "Luna", "GLM", "Jev", "hint-careful", "hint-literal", "search-fair"]

def fdir(r):
    mv = r["a"][0] or ""
    return r["me"][2] if mv == "stop" else (mv[5:] if mv.startswith("face_") else None)

L = []
def print(s):  # noqa: A001
    L.append(s)
print(f"{'player':13}{'answers':>8}{'shown /1000':>12}{'takes it':>10}{'kill per taken':>18}{'shown kills /1000':>19}"
      f"{'shown kills per shown answer':>30}{'spot listed /1000':>19}{'offered kills per listed':>26}")
for p in P:
    f = OUT / f"kill_frames_{p}.jsonl"
    if not f.exists():
        continue
    rows, per_game = KR.table(sys.argv[1], p)
    kinds = defaultdict(list)
    for k in map(json.loads, open(f)):
        kind, _ = KR.classify(k, rows.get((k["map"], k["variation"], k.get("fired_turn"))))
        kinds[(k["map"], k["variation"], k.get("fired_turn"))].append(kind)
    c = Counter(); g = defaultdict(Counter)
    for key, r in rows.items():
        if not r.get("me") or not r.get("a"):
            continue
        c["n"] += 1
        sh = [d for d, v in r["lof"].items() if v and v[0] == "enemy"]
        ks = kinds.get(key, [])
        if sh:
            c["shown"] += 1
            took = bool(r["a"][3]) and fdir(r) in sh
            c["took"] += took
            hit = took and "shown" in ks
            c["tookhit"] += hit
            g[key[:2]]["t"] += took; g[key[:2]]["h"] += hit
        c["shownk"] += ks.count("shown")
        if r.get("spots"):
            c["spot"] += 1
        c["offk"] += ks.count("offered")
    gl = list(g.values()); rnd = random.Random(5); dr = []
    for _ in range(2000):
        pick = [gl[rnd.randrange(len(gl))] for _ in gl]
        t = sum(x["t"] for x in pick); dr.append(100 * sum(x["h"] for x in pick) / t if t else 0)
    dr.sort()
    n = c["n"]
    print(f"{p:13}{n:>8}{1000*c['shown']/n:>12.0f}{100*c['took']/max(c['shown'],1):>9.0f}%"
          f"{100*c['tookhit']/max(c['took'],1):>9.1f}% ({dr[50]:.0f}-{dr[1949]:.0f})"
          f"{1000*c['shownk']/n:>12.0f}{100*c['shownk']/max(c['shown'],1):>29.0f}%{1000*c['spot']/n:>19.0f}"
          f"{100*c['offk']/max(c['spot'],1):>25.1f}%")
(OUT / "opportunity_check.txt").write_text("\n".join(L) + "\n")
sys.stdout.write("\n".join(L) + "\n")
