"""Checks of the talk arm's messages on the real games (15 Nov 2026; free; reads game records only).

    python3 -I results/2026-11-14-talk-test/tools/talk_checks.py TALK_GLOB [OUT]      # repo root

- Delivery: each message a tank sends must be in its teammate's prompt (TEAM TALK) on the next turn, and not on the
  turn it was sent. Compared on the message's first 120 characters, so a message that repeats an earlier one's opening
  can look early; each such case is printed with whether the same tank sent that opening before.
- Messages at the 300-character cap (cut), messages that begin with the partner's name, and messages that mention the
  model, tools, the answer format or the instructions.
"""
import glob
import json
import re
import sys
from pathlib import Path

ODD = ("claude", "tool", "json", "schema", "system prompt", "assistant", "as an ai", "language model", "the user",
       "instruction")
CAP = 300


def main(talk_glob, out=None):
    total = checked = missing = 0
    early, capped, partner_first, odd = [], [], 0, []
    paths = sorted(glob.glob(talk_glob))
    for f in paths:
        recs = [json.loads(x) for x in open(f)]
        turns = [r for r in recs if r["type"] == "turn"]
        stage = int(recs[0]["stage"])
        for i, t in enumerate(turns):
            for slot, other in ((0, "P2"), (1, "P1")):
                me, mate = (t, t["p2"]) if slot == 0 else (t["p2"], t)
                msg = me.get("message") or ""
                total += 1
                if len(msg) >= CAP:
                    capped.append(f"map {stage} turn {i + 1} {('P1', 'P2')[slot]}: ...{msg[-60:]!r}")
                partner_first += bool(re.match(rf"\s*{other}\b", msg))
                low = msg.lower()
                odd += [f"map {stage} turn {i + 1}: {msg[:120]}" for w in ODD if w in low][:1]
                if not msg or i + 1 >= len(turns):
                    continue
                checked += 1
                nxt = turns[i + 1]["p2"] if slot == 0 else turns[i + 1]
                missing += msg[:120] not in (nxt.get("prompt") or "")
                if msg[:120] in (mate.get("prompt") or ""):
                    mine = [(turns[j] if slot == 0 else turns[j]["p2"]).get("message") or "" for j in range(i)]
                    early.append(f"map {stage} turn {i + 1}: same opening sent before by the same tank: "
                                 f"{any(m[:120] == msg[:120] for m in mine)}")
    L = [f"{len(paths)} talk games, {total} messages.",
         f"Delivery: {checked} checked (the last turn's messages have no next turn); missing on the next turn {missing}; "
         f"in the teammate's prompt on the turn sent {len(early)}" + (": " + "; ".join(early) if early else "."),
         f"At the {CAP}-character cap (cut): {len(capped)}" + (": " + " | ".join(capped) if capped else "."),
         f"Begin with the partner's name: {partner_first} ({100 * partner_first / max(1, total):.0f}%).",
         f"Mention the model, tools, the answer format or the instructions: {len(odd)}" + (": " + " | ".join(odd[:10]) if odd else ".")]
    text = "\n".join(L) + "\n"
    if out:
        Path(out).write_text(text)
    print(text)


if __name__ == "__main__":
    main(*sys.argv[1:3])
