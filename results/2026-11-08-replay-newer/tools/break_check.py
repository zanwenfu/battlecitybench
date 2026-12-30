"""Prove the whole-state hash catches a broken game, for every set (each kind of log) in the manifest. Adapted from
results/2026-11-05-replay-full/tools/break_check.py, which handled one turn-mode log; this one also changes
real-time key presses ("input" records), Rule 1 and Rule 2 orders ("step" records with one action per tank) and
two-tank duel answers ("actions"), and for the limited-bullets logs also the number of bullets.

For one log of each kind in each set (the first in name order with an answer that fires before its last answer):
  1. replay it as logged, twice: the two hashes must be the same;
  2. turn off the fire button of the latest answer that fired, before the last answer (moves left alone). Pressing fire
     does nothing while the tank's bullet is still flying (or with no bullets left), so such a change leaves the game as
     it was: the tool compares the replays step by step, and if no step differs it checks that the hash is also the
     same, counts the press as "had no effect", and goes back to the answer before that fired (up to 30). For the
     first change that alters the game, the hash must change; the step where the game first differs and the usual
     check's problem count are shown;
  3. limited-bullets logs only: give the tank one bullet more (ammo + 1) and change nothing else: the hash must change,
     whatever the usual check (frame, tank positions, score) says.
Free: no model, no key.
Usage: break_check.py MANIFEST.json ROOT WORK_DIR OUT.md [SET,SET,...]"""
import hashlib, json, os, re, sys, tarfile
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from full_state import Hashing, kind_of, replay  # noqa: E402

_note = Hashing._note


def _note_each(self, obs):
    """Also keep a hash of each step's observation, to find where two replays first differ."""
    _note(self, obs)
    self.__dict__.setdefault("each", []).append(hashlib.sha256(json.dumps(obs, sort_keys=True, separators=(",", ":")).encode()).hexdigest())


Hashing._note = _note_each


def digest(path):
    Hashing.last = None
    problems = [p for p in replay.verify_log(path) if p != replay.NO_CHECKPOINTS]
    h = Hashing.last
    return h.sha.hexdigest(), h.steps, problems, h.__dict__.get("each", [])


def first_difference(x, y):
    """The first step (1 = the reset) whose observation differs, or None."""
    for i, (p, q) in enumerate(zip(x, y)):
        if p != q:
            return i + 1
    return None if len(x) == len(y) else min(len(x), len(y)) + 1


def fire_records(recs):
    """The answers that fired, in log order, as (record, the action dict to change, a description)."""
    config = recs[0]
    arena, realtime = bool(config.get("arena")), config.get("mode") == "realtime"
    out = []
    for r in recs:
        if realtime and r["type"] == "input":
            a = r.get("action")
            if isinstance(a, dict) and a.get("fire"):
                out.append((r, a, f"the fire key of the key change at frame {r['tick']} (player {r.get('player', 0) + 1})"))
        elif not realtime and r["type"] == ("step" if arena else "turn"):
            acts = r.get("actions") or [r.get("action")]
            for slot, a in enumerate(acts):
                if isinstance(a, dict) and a.get("fire"):
                    out.append((r, a, f"the fire button of tank {slot + 1}'s order on turn {r['turn']}"))
                    break
    return out


def answers(recs):
    config = recs[0]
    if config.get("mode") == "realtime":
        return [r for r in recs if r["type"] == "input"]
    return [r for r in recs if r["type"] == ("step" if config.get("arena") else "turn")]


def write(path, recs):
    path.write_text("".join(json.dumps(r) + "\n" for r in recs), encoding="utf-8")


def check(path, work):
    recs = [json.loads(x) for x in Path(path).read_text(encoding="utf-8").splitlines() if x.strip()]
    if not recs or recs[0].get("type") != "config":  # not a game log (a per-game summary file packed with the logs)
        return None
    ans = answers(recs)
    fired = [f for f in fire_records(recs) if ans and f[0] is not ans[-1]]
    if not fired:
        return None
    a, b = digest(path), digest(path)
    row = {"log": Path(path).name, "kind": kind_of(recs[0]), "steps": a[1], "same_twice": a[0] == b[0] and a[3] == b[3],
           "problems_as_logged": len(a[2]), "answers": len(ans), "no_effect": 0, "no_effect_hash_same": True}
    changed = work / "changed.jsonl"
    for record, action, what in reversed(fired[-30:]):
        action["fire"] = False
        write(changed, recs)
        c = digest(changed)
        action["fire"] = True
        at = first_difference(a[3], c[3])
        if at is None:
            row["no_effect"] += 1
            row["no_effect_hash_same"] &= c[0] == a[0]
            continue
        row.update(change=what, first_diff_step=at, hash_changed=c[0] != a[0], usual_check_problems=len(c[2]))
        break
    if recs[0].get("ammo") is not None:
        recs[0]["ammo"] += 1
        write(changed, recs)
        d = digest(changed)
        recs[0]["ammo"] -= 1
        row.update(ammo_change=f"bullets {recs[0]['ammo']} -> {recs[0]['ammo'] + 1}", ammo_first_diff_step=first_difference(a[3], d[3]),
                   ammo_hash_changed=d[0] != a[0], ammo_usual_check_problems=len(d[2]))
    if changed.exists():
        changed.unlink()
    return row


def candidates(s, root):
    """The set's game logs in name order, as (name, kind, read): only each log's first line is read here, and read()
    returns the whole log when it is needed. No files are unpacked, so a break check on a laptop doesn't write
    thousands of small files or hold a large archive in memory."""
    found = []
    for src in s["sources"]:
        p = Path(src) if os.path.isabs(src) else root / src
        if p.is_dir():
            for f in sorted(p.glob("*.jsonl")):
                if not f.name.startswith("._"):
                    with open(f, "rb") as h:
                        found.append((f.name, h.readline(), f.read_bytes))
            continue
        with tarfile.open(p, "r:*") as tar:  # archive order, one pass
            for m in tar:
                if m.isfile() and m.name.endswith(".jsonl") and not os.path.basename(m.name).startswith("._"):
                    found.append((m.name.removeprefix("./"), tar.extractfile(m).readline(),
                                  lambda p=p, name=m.name: tarfile.open(p, "r:*").extractfile(name).read()))
    out = []
    for name, line, read in found:
        first = json.loads(line or b"{}")
        if first.get("type") == "config":  # not a per-game summary file packed with the logs
            out.append((name, re.sub(r"ammo\d+", "ammo", kind_of(first)), read))
    return sorted(out, key=lambda x: x[0])


if __name__ == "__main__":
    manifest, root, work, out = json.loads(Path(sys.argv[1]).read_text()), Path(sys.argv[2]), Path(sys.argv[3]), Path(sys.argv[4])
    only = set(sys.argv[5].split(",")) if len(sys.argv) > 5 and sys.argv[5] else None
    work.mkdir(parents=True, exist_ok=True)
    L = ["# The check can fail: one game of each kind in each set, broken on purpose", "",
         "Kinds: the log's mode, game (Rule 1, Rule 2, duel), limited bullets (any count) and player (model, script, person). "
         "Fire presses that did nothing in the game (the tank's bullet still flying, or no bullets left) are skipped, after checking that the hash is unchanged for them too.", "",
         "| Set | Log kind | Log | Steps | Same hash twice | Change | Game first differs at step | Hash changed | Usual check's problems after it | Later presses with no effect (hash unchanged) | Bullets + 1: first differs at step | Bullets + 1: hash changed | Bullets + 1: usual check's problems |",
         "|---|---|---|---|---|---|---|---|---|---|---|---|---|"]
    ok, checked = True, 0
    yn = lambda v: "yes" if v else "NO"
    for s in manifest["sets"]:
        if only and s["set"] not in only:
            continue
        logs = candidates(s, root)
        for kind in sorted({k for _, k, _ in logs}):
            row = None
            for name, k, read in logs:
                if k != kind:
                    continue
                path = work / s["set"] / os.path.basename(name)
                path.parent.mkdir(parents=True, exist_ok=True)
                path.write_bytes(read())
                row = check(path, work)
                path.unlink()
                if row and "change" in row:
                    break
            if row is None or "change" not in row:
                L.append(f"| {s['set']} | {kind} | {row['log'] if row else ''} | | | no fire press that changed the game was found | | | | | | | |")
                ok = False
                continue
            good = row["same_twice"] and row["hash_changed"] and row["no_effect_hash_same"] and row.get("ammo_hash_changed", True)
            ok &= good
            checked += 1
            L.append(f"| {s['set']} | {row['kind']} | {row['log']} | {row['steps']} | {yn(row['same_twice'])} | {row['change']} (of {row['answers']} answers) | "
                     f"{row['first_diff_step']} | {yn(row['hash_changed'])} | {row['usual_check_problems']} | {row['no_effect']} ({'yes' if row['no_effect_hash_same'] else 'NO'}) | "
                     f"{row.get('ammo_first_diff_step', '')} | {yn(row['ammo_hash_changed']) if 'ammo_change' in row else ''} | {row.get('ammo_usual_check_problems', '')} |")
            print(json.dumps(row), flush=True)
    L += ["", f"**{checked} kinds checked: {'every hash was the same twice, stayed the same for presses that changed nothing, and changed when the game was broken' if ok else 'AT LEAST ONE FAILED (see the table)'}.**"]
    out.write_text("\n".join(L) + "\n")
    print("\n".join(L))
