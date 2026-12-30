"""How specific are the teammates' real requests? (17 Nov 2026; saved talk games only, no model called.)

A blind reviewer asked why explicit orders work (results/2026-11-16-listening-probes) when the teammates' real requests
change nothing (results/2026-11-15-listening-check). This reads every message of the 35 talk games, finds the requests
with the listening check's own patterns (copied from results/2026-11-16-talk-probes/tools/probe.py, unchanged), and
counts those that name a concrete drive: a direction and a number of cells ("drive left 4 cells", "move up 2.5 cells").

    python3 -I results/2026-11-16-listening-probes/tools/request_specificity.py    # from the repo root
"""
import collections
import json
import re
import sys
import tarfile
from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(ROOT / "python"))
sys.path.insert(0, str(ROOT / "results" / "2026-11-16-talk-probes" / "tools"))
import probe as p1  # noqa: E402

EXPLICIT = re.compile(r"\b(?:drive|move|go|head|step)\s+(?:up|down|left|right)\b[^.]*?\b\d+(?:\.\d+)?\s*cells?\b", re.I)


def main():
    msgs = []
    for archive in p1.TALK:
        with tarfile.open(archive) as tar:
            for m in tar.getmembers():
                if m.isfile() and p1.STAGE.search(m.name) and "-talk_" in m.name:
                    for line in tar.extractfile(m).read().decode().splitlines():
                        r = json.loads(line)
                        if r.get("type") == "turn":
                            for slot in (0, 1):
                                text = p1.part(r, slot).get("message")
                                if text:
                                    msgs.append((slot, text))
    counts = collections.Counter()
    shown = collections.defaultdict(list)
    for slot, text in msgs:
        kind = p1.cue(text, 1 - slot)  # the reader is the sender's teammate
        if kind in ("hold", "move", "both"):
            spec = "explicit" if EXPLICIT.search(p1.SENDER.sub("", text)) else "general"
            counts[(kind, spec)] += 1
            if len(shown[(kind, spec)]) < 3:
                shown[(kind, spec)].append(text[:160])
    total = sum(counts.values())
    explicit = sum(v for (k, s), v in counts.items() if s == "explicit")
    print(f"Messages in the 35 talk games: {len(msgs)}. Requests (the listening check's patterns): {total} "
          f"({100 * total / len(msgs):.1f}%).")
    print(f"Requests naming a direction and a number of cells: {explicit} of {total}.")
    for key in sorted(counts):
        print(f"  {key[0]:5s} {key[1]:8s} {counts[key]:5d}   e.g. " + " || ".join(shown[key][:2]))


if __name__ == "__main__":
    main()
