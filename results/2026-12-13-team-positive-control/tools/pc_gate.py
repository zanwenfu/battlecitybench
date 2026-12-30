"""A10 identity gate (plan section 8): games played again now by pc_teams.py must equal November's saved records.
Free, no model. The job runs it at the commit and engine bundle its check step recorded, so a pass shows that this
engine bundle and these players (heed, the base of every team; half-LR, the soft-split players the secondary test
counts, with the reader the strict specialists build on) play November's games exactly.

  pc_gate.py NEW_RUNS_DIR REPO MAPS
      For each map, on variation 6: team-heed_... must equal team_runs_heed/team-script_none_turn_stage<m>_seed6.jsonl and
      team-half-LR_... must equal team_runs_split/team-script_none_turn_stage<m>_seed6.jsonl of
      results/2026-11-14-team-fixes/outputs/team_runs_new.tar.xz, line for line after removing the wall-clock fields
      (A3b's comparison, results/2026-12-08-team-gap-repeat/tools/a3b_gate.py, unchanged).
  pc_gate.py --broken NEW_RUNS_DIR REPO MAP
      The same comparison on a copy of the map's heeding log with its first fire press flipped (a3b_gate.break_log);
      it must be reported as DIFFERENT (exit 0 only then).

  pc_gate.py --same OLD_DIR NEW_DIR REPO
      Each log in OLD_DIR (a call killed partway, moved aside by the job) must equal the log of the same name in
      NEW_DIR (the same game played again), line for line after removing the wall-clock fields (A3b's comparison).

Prints one line a game; exit 0 only if every game is SAME (or, with --broken, if the broken copy is DIFFERENT).
"""
import importlib.util
import shutil
import sys
import tempfile
from pathlib import Path


def gate_module(repo):
    spec = importlib.util.spec_from_file_location("a3b_gate", Path(repo) / "results/2026-12-08-team-gap-repeat/tools/a3b_gate.py")
    g = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(g)
    return g


def numbers(text):
    out = []
    for part in text.split(","):
        a, _, b = part.partition("-")
        out += list(range(int(a), int(b) + 1)) if b else [int(a)]
    return out


def check(new_runs, repo, maps, broken=False):
    g = gate_module(repo)
    tar = Path(repo) / "results/2026-11-14-team-fixes/outputs/team_runs_new.tar.xz"
    bad = 0
    with tempfile.TemporaryDirectory() as tmp:
        for team, folder in (("heed", "team_runs_heed/"), ("half-LR", "team_runs_split/")):
            if broken and team != "heed":
                continue
            d = Path(tmp) / team
            d.mkdir()
            names = []
            for m in maps:
                src = Path(new_runs) / f"team-{team}_none_turn_stage{m}_seed6.jsonl"
                name = f"team-script_none_turn_stage{m}_seed6.jsonl"
                if broken:
                    g.break_log(src, d / name)
                elif src.exists():
                    shutil.copyfile(src, d / name)
                names.append(name)
            print(f"{team} against {folder}")
            bad += g.cmp_logs(d, tar, folder, names)
    return bad


def same(old_dir, new_dir, repo):
    """The number of logs in old_dir that differ from (or are missing in) new_dir; every old log is compared."""
    g = gate_module(repo)
    names = sorted(p.name for p in Path(old_dir).glob("*.jsonl"))
    bad = 0
    for name in names:
        new = Path(new_dir) / name
        if not new.exists():
            print(f"MISSING new log {name}"); bad += 1; continue
        a = g.lines((Path(old_dir) / name).read_text(encoding="utf-8"))
        b = g.lines(new.read_text(encoding="utf-8"))
        print(f"{'SAME' if a == b else 'DIFFERENT'} {name}: {len(a)} lines moved aside, {len(b)} now")
        bad += a != b
    return bad, len(names)


if __name__ == "__main__":
    if sys.argv[1] == "--same":
        n, total = same(sys.argv[2], sys.argv[3], sys.argv[4])
        print(f"{total} of {total} the same" if total and not n else f"DIFFERENT: {n} of {total} differ or are missing")
        sys.exit(0 if total and not n else 1)
    if sys.argv[1] == "--broken":
        n = check(sys.argv[2], sys.argv[3], numbers(sys.argv[4]), broken=True)
        print("BROKEN COPY CAUGHT" if n else "BROKEN COPY NOT CAUGHT")
        sys.exit(0 if n else 1)
    n = check(sys.argv[1], sys.argv[2], numbers(sys.argv[3]))
    print("GATE PASS" if n == 0 else f"GATE FAIL: {n} games differ or are missing")
    sys.exit(1 if n else 0)
