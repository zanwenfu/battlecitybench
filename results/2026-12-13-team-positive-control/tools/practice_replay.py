"""A10, before any counted game: checks on practice games played again with turn texts (plan sections 4, 8 and 11).
Free, no model; reads logs only.

    python3 -I practice_replay.py same RUNS_DIR
        Each log in RUNS_DIR must equal the practice log of the same name in practice/runs_practice.tar.xz, answer for
        answer: every record, after removing the turn texts ('prompt', P2's too, which the practice logs did not keep),
        the player names in the config and the summary (the practice players' names did not carry their set) and any
        field with 'wall' or 'elapsed' in its name (wall-clock time). Exit 0 only if every log is the same.
    python3 -I practice_replay.py sets RUNS_DIR ROWS.jsonl
        For the strict pairings' games in ROWS.jsonl (rows written by pc_teams.py with --prompts): the enemies of each
        set destroyed a game, read as the report reads them (pc_report.destroyed_by_set), by pairing and pooled for the
        matched and the doubled pairings, and how long each set's enemies stay on the field. The plan's expected
        direction (section 4) comes from this on practice variation 26.
"""
import collections
import json
import sys
import tarfile
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import pc_report as R  # noqa: E402

HERE = Path(__file__).resolve().parents[1]
ARCHIVE = HERE / "practice/runs_practice.tar.xz"


def clean(rec):
    rec = dict(rec)
    rec.pop("prompt", None)
    if isinstance(rec.get("p2"), dict):
        rec["p2"] = {k: v for k, v in rec["p2"].items() if k != "prompt"}
    if rec.get("type") == "config":
        rec.pop("model", None)
        rec.pop("p2", None)
    if rec.get("type") == "summary":
        rec.pop("model", None)
        if isinstance(rec.get("p2"), dict):
            rec["p2"] = {k: v for k, v in rec["p2"].items() if k != "model"}
    for k in list(rec):
        if "wall" in k or "elapsed" in k:
            rec.pop(k)
    return rec


def same(runs):
    names = sorted(p.name for p in Path(runs).glob("*.jsonl"))
    if not names:
        print(f"no logs in {runs}")
        return 1
    diff = 0
    with tarfile.open(ARCHIVE) as tf:
        for n in names:
            new = [clean(json.loads(line)) for line in open(Path(runs) / n, encoding="utf-8")]
            old = [clean(json.loads(line)) for line in tf.extractfile("runs/" + n).read().decode().splitlines()]
            if new != old:
                diff += 1
                i = next((i for i, (a, b) in enumerate(zip(new, old)) if a != b), min(len(new), len(old)))
                print(f"DIFFERENT {n}: first at record {i}")
    print(f"{len(names) - diff} of {len(names)} logs the same as practice, answer for answer; {diff} different")
    return 1 if diff else 0


def sets(runs, rows_path):
    rows = [json.loads(line) for line in open(rows_path, encoding="utf-8") if line.strip()]
    rows = [r for r in rows if r["team"] in {f"sp-{p}" for p in R.PAIRINGS}]
    by = collections.defaultdict(collections.Counter)
    times = {"matched": [], "doubled, hunted set": [], "doubled, unhunted set": []}
    for r in rows:
        p = r["team"][3:]
        fields = R.field_lists(R.read_records(Path(runs) / r["log"]))
        k = R.destroyed_by_set(fields, r["result"])
        c = by[p]
        c["games"] += 1
        c["won"] += r["result"] == "won"
        c["A"] += k["A"]
        c["B"] += k["B"]
        for letter, t in R.field_times(fields).items():
            if p[0] != p[1]:
                times["matched"].append(t)
            else:
                times["doubled, hunted set" if R.parity(letter) == p[0] else "doubled, unhunted set"].append(t)
    for p in R.PAIRINGS:
        c = by[p]
        if c["games"]:
            print(f"sp-{p}: {c['games']} games, {c['won']} won; set A destroyed {c['A'] / c['games']:.2f} a game, "
                  f"set B {c['B'] / c['games']:.2f}")
    nm = by["AB"]["games"] + by["BA"]["games"]
    nd = by["AA"]["games"] + by["BB"]["games"]
    if nm and nd:
        print(f"matched: set A {(by['AB']['A'] + by['BA']['A']) / nm:.2f}, set B {(by['AB']['B'] + by['BA']['B']) / nm:.2f} "
              f"a game ({nm} games)")
        hunted = (by["AA"]["A"] + by["BB"]["B"]) / nd
        unhunted = (by["AA"]["B"] + by["BB"]["A"]) / nd
        print(f"doubled: hunted set {hunted:.2f}, unhunted set {unhunted:.2f} a game ({nd} games); unhunted minus "
              f"hunted {unhunted - hunted:+.2f}")
    print("turns an enemy stays on the field (a description only): "
          + ", ".join(f"{k} {sum(v) / len(v):.1f}" for k, v in times.items() if v))
    return 0


if __name__ == "__main__":
    a = sys.argv[1:]
    if a[:1] == ["same"] and len(a) == 2:
        sys.exit(same(a[1]))
    if a[:1] == ["sets"] and len(a) == 3:
        sys.exit(sets(a[1], a[2]))
    sys.exit(__doc__)
