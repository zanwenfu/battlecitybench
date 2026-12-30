"""The talk test's route check beyond team kills (exploratory, added after batch 1 on 15 Nov 2026; free).

    python3 -I results/2026-11-14-talk-test/tools/route_check.py NO_TALK_GLOB [OUT]      # repo root

Compares the no-talk arm (Haiku 5.5 through the Claude Code command line and the user's subscription) with the earlier
team games of the same model through the Messages API (results/2026-11-02-team/logs/team-haiku.tar.xz), on the maps
both played (variation 6): the result, how much each answer reads and writes, how the answer ends, and how the tanks
play (answers that fire; answers that keep the tank where it is, counted only while the tank is on the field).
"""
import glob
import json
import re
import statistics
import sys
import tarfile
from collections import Counter
from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
API = ROOT / "results/2026-11-02-team/logs/team-haiku.tar.xz"
YOU_LINE = re.compile(r"^YOU \(P[12]\): (.*)$", re.M)


def on_field(prompt):
    m = YOU_LINE.search(prompt or "")
    return bool(m) and not m.group(1).startswith("DESTROYED")


def game(lines):
    recs = [json.loads(x) for x in lines]
    turns = [r for r in recs if r["type"] == "turn"]
    s = next(r for r in recs if r["type"] == "summary")
    mate = s.get("p2") or {}
    parts = turns + [t["p2"] for t in turns]
    decs = [p.get("decision") or {} for p in parts]
    use = [d.get("usage") or {} for d in decs]
    field = [p for p in parts if on_field(p.get("prompt"))]
    return int(recs[0]["stage"]), {
        "won": s["result"] == "won", "kills": sum(s["kills"].values()) + sum((mate.get("kills") or {}).values()),
        "in": [u.get("input_tokens", 0) + u.get("cache_read_input_tokens", 0) + u.get("cache_creation_input_tokens", 0)
               for u in use],
        "out": [u.get("output_tokens", 0) for u in use], "latency": [d.get("latency_s") or 0 for d in decs],
        "stop": Counter(d.get("stop_reason") for d in decs), "fallback": sum(bool(d.get("fallback")) for d in decs),
        "fire": sum(bool(d.get("fire")) for d in decs), "answers": len(decs),
        "field": len(field), "still": sum((p.get("decision") or {}).get("move") == "stop" for p in field)}


def summary(name, gs):
    ins = [x for g in gs for x in g["in"]]
    outs = [x for g in gs for x in g["out"]]
    q = statistics.quantiles(outs, n=10)
    stops = sum((g["stop"] for g in gs), Counter())
    n = sum(g["answers"] for g in gs)
    return (f"{name:28} won {sum(g['won'] for g in gs):>2} of {len(gs)}, kills {statistics.mean(g['kills'] for g in gs):5.2f} | "
            f"answers {n} | reads (median tokens) {statistics.median(ins):.0f} | writes median {statistics.median(outs):.0f}, "
            f"10th-90th percentile {q[0]:.0f}-{q[-1]:.0f} | seconds an answer {statistics.median(x for g in gs for x in g['latency']):.1f} | "
            f"ends {dict(stops)} | fallbacks {sum(g['fallback'] for g in gs)} | fires {100 * sum(g['fire'] for g in gs) / n:.0f}% | "
            f"stays put {100 * sum(g['still'] for g in gs) / sum(g['field'] for g in gs):.1f}% of answers on the field")


def main(no_talk_glob, out=None):
    cli = dict(game(open(f)) for f in sorted(glob.glob(no_talk_glob)))
    api = {}
    with tarfile.open(API) as tar:
        for member in tar.getmembers():
            if member.isfile() and member.name.endswith("_seed6.jsonl"):
                m, g = game(tar.extractfile(member).read().decode().splitlines())
                api[m] = g
    maps = sorted(set(cli) & set(api))
    text = "\n".join([f"Route check on maps {', '.join(map(str, maps))} (variation 6), no-talk team games of Haiku 5.5:",
                      summary("through the Messages API", [api[m] for m in maps]),
                      summary("through the subscription", [cli[m] for m in maps])]) + "\n"
    if out:
        Path(out).write_text(text)
    print(text)


if __name__ == "__main__":
    main(*sys.argv[1:3])
