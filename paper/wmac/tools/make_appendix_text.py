"""The appendix's verbatim texts for the workshop paper: the rules a talking tank reads (prompt 1.2-talk, tank P2) and
the full turn it read at the Figure 1 moment (m16-t095-P2, version A, which equals the logged turn byte for byte).

Both come from results/2026-11-16-talk-probes/outputs/prompts.jsonl.xz. Lines are wrapped for a two-column page,
continuation lines indented by two extra spaces; non-ASCII characters are replaced by ASCII ones and listed.

    python3 -I paper/wmac/tools/make_appendix_text.py      # from the repo root
Writes paper/wmac/appendix_rules.tex and paper/wmac/appendix_turn.tex.
"""
import json
import lzma
import textwrap
from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
SRC = ROOT / "results" / "2026-11-16-talk-probes" / "outputs" / "prompts.jsonl.xz"
OUT = ROOT / "paper" / "wmac"
WIDTH = 56
ASCII = {"\u2013": "-", "\u2014": "-", "\u2018": "'", "\u2019": "'", "\u201c": '"', "\u201d": '"', "\u2026": "...",
         "\u00d7": "x", "\u2192": "->", "\u2190": "<-", "\u2264": "<=", "\u2265": ">=", "\u00b0": " deg"}


def wrap(text):
    out, replaced = [], set()
    for ch in set(text):
        if ord(ch) > 127:
            replaced.add(ch)
    for ch, rep in ASCII.items():
        text = text.replace(ch, rep)
    left = {ch for ch in text if ord(ch) > 127}
    assert not left, f"unmapped characters: {sorted(left)}"
    for line in text.split("\n"):
        if len(line) <= WIDTH:
            out.append(line)
            continue
        indent = len(line) - len(line.lstrip(" "))
        bullet = line.lstrip(" ")[:2] in ("- ", "* ")
        sub = " " * (indent + (2 if bullet else 2))
        out.extend(textwrap.wrap(line, WIDTH, subsequent_indent=sub, break_long_words=True, break_on_hyphens=False))
    return "\n".join(out), replaced


def verbatim(body):
    assert "\\end{verbatim}" not in body
    return "\\begin{scriptsize}\n\\begin{verbatim}\n" + body + "\n\\end{verbatim}\n\\end{scriptsize}\n"


def main():
    with lzma.open(SRC, "rt") as f:
        systems = json.loads(f.readline())["systems"]
        turn = next(r["user"] for r in map(json.loads, f) if r.get("id") == "m16-t095-P2" and r["version"] == "A")
    rules, r1 = wrap(systems["talk-P2"])
    shown, r2 = wrap(turn)
    (OUT / "appendix_rules.tex").write_text(verbatim(rules), encoding="ascii")
    (OUT / "appendix_turn.tex").write_text(verbatim(shown), encoding="ascii")
    print("rules:", len(systems["talk-P2"].split()), "words,", rules.count("\n") + 1, "lines")
    print("turn:", len(turn.split()), "words,", shown.count("\n") + 1, "lines")
    print("replaced characters:", sorted(r1 | r2))
    # the four changes prompt 1.2-talk makes to the no-talk rules, for the appendix's list
    a, b = systems["talk-P2"], systems["v12-P2"]
    print("talk rules longer by", len(a.split()) - len(b.split()), "words")


if __name__ == "__main__":
    main()
