"""A10 (plan section 7): check on the laptop (free, read-only) that no recorded game uses the given variations, other than
this folder's practice games. It runs A3b's check (results/2026-12-08-team-gap-repeat/tools/variation_check.py)
unchanged, with its reserved set and its own-folder exclusion replaced, and adds every December results folder in the
working copy, committed or not (names, rows, archives and the first line of each game log).

    python3 -I variation_check.py REPO COMMIT VARIATIONS [--worktree WORKTREE] [--control]

VARIATIONS like 26-33. Only this folder's practice/ is left out: an earlier counted attempt anywhere else in this
folder (or in A3b's folder) is found. REPO is the repository whose history is read at COMMIT (the git parts of A3b's
check); WORKTREE (REPO if not given) is the working copy whose files are read (the laptop's runs/, the partial-view
folders and the December folders). When the counted job runs from a clone pinned at the registered commit, REPO is the
clone and WORKTREE the main working copy, which holds the runs/ folder and the files no commit has. A3b's check is
given WORKTREE and runs its git commands in REPO; its last line, which names A3b's own folder, is printed with this
check's exclusion instead.
--control is the check's positive control: it looks for 17, 18 and 19 instead, which A3b's games used (in A3b's folder),
so it must find them.
Exit 0 and "NO GAME ON ..." only if nothing is found; every hit is printed with where it is.
"""
import contextlib
import importlib.util
import io
import re
import subprocess
import sys
from pathlib import Path

OWN = "results/2026-12-13-team-positive-control/practice/"
CODE = Path(__file__).resolve().parents[3]  # the repository this file is in: A3b's check is loaded from here


def numbers(text):
    out = []
    for part in text.split(","):
        a, _, b = part.partition("-")
        out += list(range(int(a), int(b) + 1)) if b else [int(a)]
    return out


def load(repo, reserved):
    spec = importlib.util.spec_from_file_location("a3b_variation_check",
                                                  CODE / "results/2026-12-08-team-gap-repeat/tools/variation_check.py")
    vc = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(vc)
    vc.RESERVED = set(reserved)
    vc.NAME = re.compile(r"(?:seed|_v|variation[_-]?)(%s)(?!\d)" % "|".join(str(v) for v in sorted(reserved)), re.I)
    vc.OWN = OWN
    git = vc.git
    vc.git = lambda _worktree, *args: git(repo, *args)  # history from REPO; A3b's file reads use the path it is given
    return vc


def december_folders(worktree, vc):
    """Every file under results/2026-12-* in the working copy, except this folder's practice/."""
    hits, n = [], 0
    for top in sorted((Path(worktree) / "results").glob("2026-12-*")):
        if not top.is_dir():
            continue
        for p in sorted(top.rglob("*")):
            if not p.is_file():
                continue
            rel = str(p.relative_to(worktree))
            if rel.startswith(OWN):
                continue
            n += 1
            if p.name.endswith(vc.DATA + vc.ARCH) and vc.NAME.search(p.name):
                hits.append(f"December folders: {rel}")
            try:
                if p.name.endswith(vc.ARCH):
                    hits += [f"December folders: {h}" for h in vc.hits_in_archive(rel, p.read_bytes())]
                elif p.name.endswith(".jsonl") and p.stat().st_size > 5_000_000:
                    with open(p, encoding="utf-8", errors="replace") as f:
                        hits += [f"December folders: {h}" for h in vc.hits_in_text(rel, f.readline())]
                elif p.name.endswith(vc.DATA):
                    hits += [f"December folders: {h}" for h in vc.hits_in_text(rel, p.read_text(encoding="utf-8", errors="replace"))]
            except Exception as e:  # an unreadable archive is reported, never skipped silently
                hits.append(f"December folders: {rel} could not be read ({type(e).__name__})")
    return hits, n


def main(repo, commit, reserved, worktree):
    vc = load(repo, reserved)
    buf = io.StringIO()
    try:
        with contextlib.redirect_stdout(buf):
            code = vc.main(worktree, commit)
    finally:  # A3b's lines are printed even if its check stops with an error
        print(buf.getvalue().replace("(outside A3b's own folder)", f"(outside {OWN})"), end="", flush=True)
    hits, n = december_folders(worktree, vc)
    print(f"December folders in the working copy {worktree}: {n} files (left out: {OWN})")
    for h in hits[:200]:
        print("FOUND", h)
    span = f"{min(reserved)}-{max(reserved)}"
    if code or hits:
        print(f"NOT CLEAR: records found on variations {span}: do not launch")
        return 1
    print(f"CLEAR: NO GAME ON {span} (outside {OWN})")
    return 0


if __name__ == "__main__":
    args = [a for a in sys.argv[1:] if a != "--control"]
    worktree = None
    if "--worktree" in args:
        i = args.index("--worktree")
        worktree = args[i + 1]
        del args[i:i + 2]
    repo = args[0]
    commit = subprocess.run(["git", "-C", repo, "rev-parse", "--verify", args[1] + "^{commit}"],
                            capture_output=True, text=True, check=True).stdout.strip()
    reserved = [17, 18, 19] if "--control" in sys.argv else numbers(args[2])
    sys.exit(main(repo, commit, reserved, worktree or repo))
