"""Build the arXiv source package of the WMAC final version, with every LaTeX comment removed from main.tex.

arXiv publishes the source files next to the PDF, so the package holds only what the build needs: main.tex without
comments, the three verbatim appendix files (their % signs are map symbols, not comments, so they are copied as they
are), the AAAI-27 style file, the four figures and the bibliography already built (main.bbl; arXiv does not run
bibtex). Run after a full build of main.tex:

    python3 -I paper/wmac_final/tools/make_arxiv.py      # from the repo root

Writes paper/wmac_final/arxiv/src/ and paper/wmac_final/arxiv/battlecitybench_arxiv.tar.gz.
"""
import re
import shutil
import tarfile
from pathlib import Path

HERE = Path(__file__).resolve().parents[1]
OUT = HERE / "arxiv"
SRC = OUT / "src"
COPY = ["aaai2027.sty", "main.bbl", "excerpt.tex", "appendix_rules.tex", "appendix_turn.tex",
        "figures/fig1_moment.pdf", "figures/fig_formats.pdf", "figures/fig_effects.pdf", "figures/fig_h2h.pdf"]


def strip_comments(text: str) -> str:
    """Drop whole-line comments; cut inline comments after the % sign, which is kept so line joins are unchanged."""
    out = []
    for line in text.split("\n"):
        cut = None
        for m in re.finditer("%", line):
            backslashes = len(line[:m.start()]) - len(line[:m.start()].rstrip("\\"))
            if backslashes % 2 == 0:  # an unescaped % starts a comment
                cut = m.start()
                break
        if cut is None:
            out.append(line)
        elif line[:cut].strip() == "":
            continue  # a comment-only line contributes nothing to the output
        else:
            out.append(line[:cut + 1])
    return "\n".join(out)


def main() -> None:
    if SRC.exists():
        shutil.rmtree(SRC)
    (SRC / "figures").mkdir(parents=True)
    tex = (HERE / "main.tex").read_text(encoding="utf-8")
    for name in re.findall(r"\\(?:input|includegraphics(?:\[[^\]]*\])?)\{([^}]+)\}", tex):
        assert name in COPY, f"main.tex uses {name}, which the package does not copy"
    clean = strip_comments(tex)
    assert "verbatim" not in clean, "main.tex has a verbatim block; strip_comments would damage it"
    (SRC / "main.tex").write_text(clean, encoding="utf-8")
    for name in COPY:
        shutil.copy2(HERE / name, SRC / name)
    tar = OUT / "battlecitybench_arxiv.tar.gz"
    with tarfile.open(tar, "w:gz") as t:
        for p in sorted(SRC.rglob("*")):
            if p.is_file():
                t.add(p, arcname=str(p.relative_to(SRC)))
    left = [ln for ln in clean.split("\n") if re.search(r"(?<!\\)%.", ln)]
    print(f"main.tex: {tex.count(chr(10)) + 1} lines -> {clean.count(chr(10)) + 1}; lines with comment text left: {len(left)}")
    print(f"wrote {tar} ({tar.stat().st_size // 1024} KB, {sum(1 for p in SRC.rglob('*') if p.is_file())} files)")


if __name__ == "__main__":
    main()
