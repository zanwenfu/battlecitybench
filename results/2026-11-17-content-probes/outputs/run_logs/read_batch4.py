"""Read a content re-ask batch's answers themselves: counts, errors, models, retries, staying put in N, S and L beside
the same moments' earlier A, C, F and D answers, and N moments in full (the lines shown in each version, the answer, its
plan and message). Usage: read_batch4.py ANSWERS N [full]   (full: print every line shown, not only the last)"""
import collections
import json
import lzma
import random
import sys
from pathlib import Path

REPO = Path("${BCB_REPO}")
OUT4 = REPO / "results/2026-11-17-content-probes/outputs"
FIRST = REPO / "results/2026-11-16-talk-probes/outputs"
M = {r["id"]: r for r in map(json.loads, open(OUT4 / "moments4.jsonl"))}
P = {}
with lzma.open(OUT4 / "prompts4.jsonl.xz", "rt", encoding="utf-8") as f:
    f.readline()
    for line in f:
        r = json.loads(line)
        P[(r["id"], r["version"])] = r["user"]
with lzma.open(FIRST / "prompts.jsonl.xz", "rt", encoding="utf-8") as f:
    f.readline()
    for line in f:
        r = json.loads(line)
        if r["version"] in ("A", "C"):
            P[(r["id"], r["version"])] = r["user"]
old = {}
for folder in (FIRST, REPO / "results/2026-11-16-listening-probes/outputs"):
    for name in ("answers_sample.jsonl", "answers_b1.jsonl", "answers_b2.jsonl", "answers_b3.jsonl"):
        for line in open(folder / name):
            if line.strip():
                r = json.loads(line)
                old.setdefault((r["id"], r["version"]), r)
A = [json.loads(x) for x in open(sys.argv[1])]
n = int(sys.argv[2])
full = len(sys.argv) > 3 and sys.argv[3] == "full"
keys = collections.Counter((r["id"], r["version"]) for r in A)
print(f"{len(A)} answers, duplicates {sum(v > 1 for v in keys.values())}, errors {sum(1 for r in A if r['error'])}, "
      f"retries {sum(r['retries'] or 0 for r in A)}, models {dict(collections.Counter(r['model'] for r in A))}, "
      f"fake {sorted({r['fake'] for r in A})}, stop reasons {dict(collections.Counter(r['stop_reason'] for r in A))}, "
      f"messages present {sum(1 for r in A if r['message'])} of {len(A)}")
ids = sorted({r["id"] for r in A})
by = {(r["id"], r["version"]): r for r in A}
for v in ("N", "S", "L"):
    rs = [by[(i, v)] for i in ids if (i, v) in by and not by[(i, v)]["error"]]
    print(f"  {v}: stop {sum(r['move'] == 'stop' for r in rs)} of {len(rs)}; moves {dict(collections.Counter(r['move'] for r in rs))}")
for v in ("A", "C", "F", "D"):
    rs = [old[(i, v)] for i in ids if (i, v) in old]
    print(f"  {v} (earlier, same moments): stop {sum(r['move'] == 'stop' for r in rs)} of {len(rs)}")
lat = sorted(r["latency_s"] or 0 for r in A)
outs = sorted((r["usage"] or {}).get("output_tokens", 0) for r in A)
print(f"  latency median {lat[len(lat) // 2]:.1f} s, max {lat[-1]:.1f} s; output tokens median {outs[len(outs) // 2]}, max {outs[-1]}")
pick = list(ids)
random.Random(4).shuffle(pick)


def shown(v, i):
    return [x for x in P[(i, v)].rpartition("\nTEAM TALK")[2].split("\n") if x.startswith("  turn ")]


for i in pick[:n]:
    m = M[i]
    print(f"--- {i} (map {m['map']}, turn {m['turn']}, P{m['slot'] + 1}; lines {m['lines']}; Luna's words from {m['luna_source']}"
          f" map {m['luna_map']}); earlier answers: " + ", ".join(f"{v} {old[(i, v)]['move']}" for v in ("A", "C", "F", "D") if (i, v) in old))
    for v in ("A", "N", "S", "C", "L"):
        if (i, v) not in P:
            continue
        talk = shown(v, i)
        if full:
            print(f"  {v}: {len(talk)} lines shown:")
            for x in talk:
                print(f"       {x[:230]}")
        else:
            print(f"  {v}: {len(talk)} lines shown; last: {(talk[-1] if talk else 'nothing said yet')[:200]}")
        r = by.get((i, v)) or old.get((i, v))
        if r:
            tag = "" if (i, v) in by else " (earlier answer)"
            print(f"     answer{tag}: move {r['move']} cells {r['cells']} fire {r['fire']}; plan: {(r['plan'] or '')[:260]}")
            print(f"     message: {(r['message'] or '')[:200]}")
