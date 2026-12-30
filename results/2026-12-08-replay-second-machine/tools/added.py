"""Step 2 of the A2 list: when each file under results/ was first added, from the history of the pinned commit.

One line per added path, newest commit first: author date (ISO) TAB path. cover.py uses it only to tell the 6 Nov
search-player sets (added before 7 Nov) apart from later logs in the same folder. Read-only.

Usage: python3 -I added.py REPO COMMIT OUT.tsv
"""
import subprocess, sys

repo, commit, out = sys.argv[1], sys.argv[2], sys.argv[3]
text = subprocess.run(["git", "-C", repo, "log", "--diff-filter=A", "--name-only", "--format=@@%aI", commit, "--", "results"],
                      capture_output=True, text=True, check=True).stdout
n = 0
with open(out, "w") as fo:
    date = None
    for line in text.split("\n"):
        if line.startswith("@@"):
            date = line[2:]
        elif line.strip():
            fo.write(f"{date}\t{line}\n"); n += 1
print("added paths:", n)
