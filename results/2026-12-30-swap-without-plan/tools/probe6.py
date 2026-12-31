"""Another match's messages without the tank's own plan (plan.md in this folder). Everything but the choice of versions and the
report comes from the December tool (results/2026-12-14-plan-removed-reask/tools/probe5.py).

  python3 -I tools/probe6.py check                       the texts, compared with their November sources
  python3 -I tools/probe6.py run BATCH ANSWERS [--fake]  BATCH is sample, b1, b2 or b3; --fake calls no model
  python3 -I tools/probe6.py report ANSWERS... [--out F]
"""
import collections
import json
import random
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parents[2] / "results" / "2026-12-14-plan-removed-reask" / "tools"))
import probe5 as p5  # noqa: E402

p5.BASE = {"A0": "A", "C0": "C", "D0": "D"}
p5.VERSIONS = tuple(p5.BASE)


def talk(user):
    """The lines of TEAM TALK: (turn, author, words)."""
    if "TEAM TALK" not in user:
        return []
    out = []
    for line in user.partition("TEAM TALK")[2].split("\n")[1:]:
        if not line.startswith("  turn "):
            break
        turn, _, rest = line.strip().partition(", ")
        who, _, words = rest.partition(": ")
        out.append((turn, who, words))
    return out


def check():
    systems, prompts, moments, batch = p5.load()
    _, src = p5.p1.read_prompts(p5.p1.PROMPTS)
    c = collections.Counter()
    for m in moments:
        i = m["id"]
        for v, b in p5.BASE.items():
            user = prompts[(i, v)]["user"]
            plan = src[(i, b)]["user"].partition(p5.PLAN)[2].partition("\n")[0]
            c["only the plan line changed"] += user == src[(i, b)]["user"].replace(p5.PLAN + plan, p5.PLAN + p5.NONE, 1)
            c["one empty plan line"] += user.count(p5.PLAN + p5.NONE) == 1
        a, s, d = (talk(prompts[(i, v)]["user"]) for v in ("A0", "C0", "D0"))
        own = lambda t: [x for x in t if x[1] == "you"]  # noqa: E731
        mate = lambda t: [x[2] for x in t if x[1] == "teammate"]  # noqa: E731
        c["own messages equal in A0 and C0"] += own(a) == own(s) and len(own(a)) > 0
        c["no teammate message in common"] += len(mate(s)) > 0 and not set(mate(a)) & set(mate(s))
        c["same number of teammate messages"] += len(mate(a)) == len(mate(s))
        c["no talk in D0"] += d == [] and prompts[(i, "D0")]["system"] != prompts[(i, "A0")]["system"]
        c["same rules in A0 and C0"] += prompts[(i, "A0")]["system"] == prompts[(i, "C0")]["system"]
    print(f"{len(moments)} moments, {len(prompts)} prompts, batches {dict(sorted(collections.Counter(batch.values()).items()))}")
    for k, n in c.items():
        print(f"  {k}: {n}")


def report(paths, out=None):
    _, _, moments, _ = p5.load()
    mp = {m["id"]: m["map"] for m in moments}
    ans = {}
    for p in paths:
        for r in map(json.loads, filter(str.strip, Path(p).read_text().splitlines())):
            ans.setdefault((r["id"], r["version"]), r)
    ids = [i for i in mp if all((i, v) in ans and not ans[(i, v)].get("error") and ans[(i, v)].get("move") for v in p5.VERSIONS)]
    st = {v: {i: int(ans[(i, v)]["move"] == "stop") for i in ids} for v in p5.VERSIONS}
    by = collections.defaultdict(list)
    for i in ids:
        by[mp[i]].append(i)
    maps = sorted(by)
    rng = random.Random(1)
    draws = [[i for _ in maps for i in by[rng.choice(maps)]] for _ in range(10000)]
    rate = lambda v, s: 100 * sum(st[v][i] for i in s) / len(s)  # noqa: E731
    pct = lambda x: (x[249], x[9749])  # noqa: E731
    L = [f"Answers {len(ans)}, with an error {sum(1 for r in ans.values() if r.get('error'))}; complete moments {len(ids)} on {len(maps)} maps; "
         f"models {dict(collections.Counter(r.get('model') for r in ans.values()))}; fake {sorted({r.get('fake') for r in ans.values()})}", "", "Standing still:"]
    for v in p5.VERSIONS:
        lo, hi = pct(sorted(rate(v, s) for s in draws))
        L.append(f"  {v}: {rate(v, ids):.1f}% ({lo:.1f} to {hi:.1f})")
    flip = lambda f: p5.p4.sign_flip_exact([sum(f(i) for i in by[m]) for m in maps])  # noqa: E731
    L += ["", "Differences in points (95% interval, maps resampled; exact sign-flip p by map):"]
    for name, f in (("A0 - D0, the channel", lambda i: st["A0"][i] - st["D0"][i]), ("C0 - D0, the channel with another match's messages", lambda i: st["C0"][i] - st["D0"][i]),
                    ("A0 - C0, the teammate's real words (T2)", lambda i: st["A0"][i] - st["C0"][i]),
                    ("2 C0 - A0 - D0, twice the distance from the midpoint (T1)", lambda i: 2 * st["C0"][i] - st["A0"][i] - st["D0"][i])):
        lo, hi = pct(sorted(100 * sum(map(f, s)) / len(s) for s in draws))
        L.append(f"  {name}: {100 * sum(map(f, ids)) / len(ids):+.1f} ({lo:+.1f} to {hi:+.1f}), p {flip(f):.4f}")
    hp = p5.p4.holm([flip(lambda i: 2 * st["C0"][i] - st["A0"][i] - st["D0"][i]), flip(lambda i: st["A0"][i] - st["C0"][i])])
    share = lambda s: (rate("C0", s) - rate("D0", s)) / (rate("A0", s) - rate("D0", s)) if rate("A0", s) != rate("D0", s) else float("nan")  # noqa: E731
    lo, hi = pct(sorted(100 * share(s) for s in draws))
    L += [f"  Holm over T1 and T2: T1 {hp[0]:.4f}, T2 {hp[1]:.4f}", "", f"Share of the increase that remains, (C0 - D0) / (A0 - D0): {100 * share(ids):.0f}% ({lo:.0f}% to {hi:.0f}%)"]
    text = "\n".join(L) + "\n"
    print(text, end="")
    if out:
        Path(out).write_text(text)


if __name__ == "__main__":
    cmd, a = (sys.argv[1] if len(sys.argv) > 1 else ""), sys.argv[2:]
    if cmd == "check":
        check()
    elif cmd == "run":
        p5.run(a[0], a[1], fake="--fake" in a)
    elif cmd == "report":
        o = a[a.index("--out") + 1] if "--out" in a else None
        report([x for x in a if x not in ("--out", o)], o)
    else:
        print(__doc__)
