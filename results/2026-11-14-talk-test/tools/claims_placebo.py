"""A check of the talk test's claims measure (15 Nov 2026; free): shift the messages back in time on purpose.

    python3 -I results/2026-11-14-talk-test/tools/claims_placebo.py TALK_GLOB [OUT]      # repo root

The claims measure (tools/talk_report.py) asks, for each enemy E a tank's text offers it, whether the tank goes for E,
given what the messages it is shown said about E (the last 3 turns). Here the same measure is computed with the
messages taken from further back (lag 0 is the real measure; lag 10 uses the messages of turns 11-13 before, which the
tank was not shown). If the gaps come from what the messages say about the game at that moment, they should shrink
towards 0 as the lag grows; if they stay, they come from something else (for example, which letters are in play).
"""
import glob
import importlib.util
import json
import sys
from pathlib import Path

spec = importlib.util.spec_from_file_location("talk_report", Path(__file__).resolve().parent / "talk_report.py")
TR = importlib.util.module_from_spec(spec)
spec.loader.exec_module(TR)
KEYS = ("no claim", "teammate claimed it", "teammate handed it over", "I claimed it")


def claims(path, lag):
    turns = [r for r in (json.loads(x) for x in open(path)) if r["type"] == "turn"]
    c = {k: [0, 0] for k in KEYS}
    for i, t in enumerate(turns):
        for slot in (0, 1):
            me = t if slot == 0 else t["p2"]
            off = TR.offered(me.get("prompt"))
            if not off:
                continue
            tgt = TR.GT.target(me.get("prompt"), me.get("decision"))
            said = {"mate": set(), "handed": set(), "me": set()}
            for j in range(max(0, i - TR.SHOWN_TURNS - lag), max(0, i - lag)):
                said["mate"] |= set(TR.MINE.findall((turns[j]["p2"] if slot == 0 else turns[j]).get("message") or ""))
                said["handed"] |= set(TR.YOURS.findall((turns[j]["p2"] if slot == 0 else turns[j]).get("message") or ""))
                said["me"] |= set(TR.MINE.findall((turns[j] if slot == 0 else turns[j]["p2"]).get("message") or ""))
            for e in off:
                k = "teammate claimed it" if e in said["mate"] else "teammate handed it over" if e in said["handed"] else "no claim"
                c[k][0] += 1
                c[k][1] += tgt == e
                if e in said["me"]:
                    c["I claimed it"][0] += 1
                    c["I claimed it"][1] += tgt == e
    return c


def main(talk_glob, out=None):
    paths = sorted(glob.glob(talk_glob))
    L = [f"Claims measure with the messages shifted back in time ({len(paths)} talk games): goes for E, and minus no claim"]
    for lag in (0, 5, 10, 20):
        gs = [claims(p, lag) for p in paths]
        tot = {k: [sum(g[k][0] for g in gs), sum(g[k][1] for g in gs)] for k in KEYS}
        base = 100 * tot["no claim"][1] / tot["no claim"][0]
        cells = [f"no claim {base:.1f}% of {tot['no claim'][0]}"]
        for k in KEYS[1:]:
            n, hit = tot[k]
            cells.append(f"{k} {100 * hit / n:.1f}% of {n} ({100 * hit / n - base:+.1f})" if n else f"{k} -")
        L.append(f"  lag {lag:>2} turns: " + "; ".join(cells))
    text = "\n".join(L) + "\n"
    if out:
        Path(out).write_text(text)
    print(text)


if __name__ == "__main__":
    main(*sys.argv[1:3])
