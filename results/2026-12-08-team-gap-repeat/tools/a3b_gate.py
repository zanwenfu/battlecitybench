"""A3b identity gate (plan section 6): compare games played again now with the saved November records. Free, no model.

  a3b_gate.py logs NEW_DIR REF_TAR REF_FOLDER_PREFIX NAME [NAME ...]
      Each NEW_DIR/NAME must equal the member REF_FOLDER_PREFIX*/NAME of REF_TAR line for line, after removing the
      wall-clock fields (wall_seconds, mean_latency_s and latency_s at any depth). Exactly one member must match.
  a3b_gate.py plans NEW_PLANS.jsonl REF_PLANS.jsonl
      Each new search plan must equal the saved plan of the same arm, map, variation and number of futures in every
      field except wall_s.
  a3b_gate.py break-log LOG OUT        a copy of LOG with the first turn's fire press of P1 flipped (broken on purpose)
  a3b_gate.py break-plan PLAN OUT      a copy of a plan with its first answer for tank 1 changed (broken on purpose)

Prints one line per game (SAME or DIFFERENT, with the first differing line or fields); exit 0 only if every game is SAME.
"""
import hashlib
import json
import sys
import tarfile
from pathlib import Path

DROP = {"wall_seconds", "mean_latency_s", "latency_s"}


def clean(v):
    if isinstance(v, dict):
        return {k: clean(x) for k, x in v.items() if k not in DROP}
    if isinstance(v, list):
        return [clean(x) for x in v]
    return v


def lines(text):
    return [json.dumps(clean(json.loads(l)), sort_keys=True) for l in text.splitlines() if l.strip()]


def digest(ls):
    return hashlib.sha256("\n".join(ls).encode()).hexdigest()[:16]


def cmp_logs(new_dir, ref_tar, prefix, names):
    want = set(names)
    refs = {}
    with tarfile.open(ref_tar) as t:
        for m in t.getmembers():
            base = m.name.rsplit("/", 1)[-1]
            if m.isfile() and base in want and m.name.startswith(prefix):
                refs.setdefault(base, []).append(t.extractfile(m).read().decode("utf-8"))
    bad = 0
    for name in names:
        new_path = Path(new_dir) / name
        if not new_path.exists():
            print(f"MISSING new log {name}"); bad += 1; continue
        if len(refs.get(name, [])) != 1:
            print(f"REFERENCE {name}: {len(refs.get(name, []))} members match {prefix}*/{name}"); bad += 1; continue
        a, b = lines(new_path.read_text(encoding="utf-8")), lines(refs[name][0])
        if a == b:
            print(f"SAME {name}: {len(a)} lines, {digest(a)}")
            continue
        bad += 1
        first = next((i for i, (x, y) in enumerate(zip(a, b)) if x != y), min(len(a), len(b)))
        print(f"DIFFERENT {name}: {len(a)} lines now, {len(b)} saved; first difference at line {first + 1}")
    return bad


def key(p):
    return (p["arm"], int(p["stage"]), int(p["seed"]), p["settings"]["k"])


def cmp_plans(new_file, ref_file):
    new = [json.loads(l) for l in open(new_file, encoding="utf-8") if l.strip()]
    ref = {}
    for l in open(ref_file, encoding="utf-8"):
        if l.strip():
            p = json.loads(l)
            ref.setdefault(key(p), []).append(p)
    bad = 0
    for p in new:
        k = key(p)
        if len(ref.get(k, [])) != 1:
            print(f"REFERENCE {k}: {len(ref.get(k, []))} saved plans"); bad += 1; continue
        s = ref[k][0]
        fields = sorted((set(p) | set(s)) - {"wall_s"})
        diff = [f for f in fields if p.get(f) != s.get(f)]
        if diff:
            bad += 1
            print(f"DIFFERENT plan {k}: {', '.join(diff)}")
        else:
            print(f"SAME plan {k}: {len(p['answers'][0])} answers a tank, result {p['result']}; wall {p['wall_s']} s now, "
                  f"{s['wall_s']} s saved")
    if not new:
        print("no new plans"); bad += 1
    return bad


def break_log(src, out):
    recs = [json.loads(l) for l in open(src, encoding="utf-8") if l.strip()]
    for r in recs:
        if r.get("type") == "turn":
            a = r.get("action") or (r.get("actions") or [None])[0]
            if isinstance(a, dict) and "fire" in a:
                a["fire"] = not a["fire"]
                break
    else:
        raise SystemExit("no turn with a fire press to break")
    Path(out).write_text("".join(json.dumps(r) + "\n" for r in recs), encoding="utf-8")


def break_plan(src, out):
    p = json.loads(open(src, encoding="utf-8").readline())
    a = p["answers"][0][0]
    a["fire"] = not a.get("fire", False)
    Path(out).write_text(json.dumps(p) + "\n", encoding="utf-8")


if __name__ == "__main__":
    cmd, args = sys.argv[1], sys.argv[2:]
    if cmd == "logs":
        sys.exit(1 if cmp_logs(args[0], args[1], args[2], args[3:]) else 0)
    if cmd == "plans":
        sys.exit(1 if cmp_plans(args[0], args[1]) else 0)
    if cmd == "break-log":
        break_log(*args); sys.exit(0)
    if cmd == "break-plan":
        break_plan(*args); sys.exit(0)
    raise SystemExit(f"unknown command {cmd}")
