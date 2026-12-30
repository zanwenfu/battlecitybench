"""Summarise attack_whatif_<PLAYER>.jsonl (free; reads the what-if outputs; exploratory, 11 Nov 2026).

    python3 -I results/2026-11-10-moments/tools/whatif_report.py     # repo root; writes outputs/attack_whatif.txt
"""
import json
import random
from pathlib import Path

OUT = Path(__file__).resolve().parents[1] / "outputs"
PLAYERS = ["Opus", "Sol", "Haiku", "GLM", "Sonnet", "Luna"]
lines = []
say = lambda s="": lines.append(s)
pc = lambda k, n: f"{100 * k / n:.0f}%" if n else "-"
rows = {p: [json.loads(l) for l in open(OUT / f"attack_whatif_{p}.jsonl")] for p in PLAYERS if (OUT / f"attack_whatif_{p}.jsonl").exists()}


def offset_spot(r):
    """The listed spot ends beside the target's lane (not exactly lined up) and the exact drive is the same way."""
    ls, ex = r["listed_action"], r["exact_action"]
    if not ls or not ex or ls.get("move") != ex["move"] or ls.get("face") != ex["face"] or "distance" not in ls:
        return None
    return abs(ls["distance"] - ex["distance"]) >= 3


def boot_diff(pairs, n=4000, seed=1):
    rnd = random.Random(seed)
    ds = []
    for _ in range(n):
        s = [pairs[rnd.randrange(len(pairs))] for _ in pairs]
        ds.append(sum(a - b for a, b in s) / len(s))
    ds.sort()
    return ds[int(0.025 * n)], ds[int(0.975 * n)]


say("Head-on attacks, what if (each attack's moment replayed from the log with another answer; one draw each; 1 s).")
say("Check: the logged answers replayed reproduce every logged outcome: " + ", ".join(
    f"{p} {sum(r['check'] for r in rs)}/{len(rs)}" for p, rs in rows.items()))
say()
say("Unshielded attacks. Lost a life within 1 s / destroyed the target with own bullet within 1 s, by answer:")
say("  real = as played; actual = the attack answer, then stay and fire; listed = the WHERE TO SHOOT FROM spot, then stay")
say("  and fire; exact = the attack's own way and facing, driven exactly into the target's lane; hold = stay, don't fire.")
for p, rs in rows.items():
    u = [r for r in rs if not r["shield"]]
    parts = []
    for v in ("real", "actual", "listed", "exact", "hold"):
        s = [r[v] for r in u if v in r]
        parts.append(f"{v} {pc(sum(x['died'] for x in s), len(s))}/{pc(sum(x['killed'] for x in s), len(s))} (n={len(s)})")
    say(f"  {p:6} " + "; ".join(parts))
say()
say("The offered spot against lining up exactly, on the same moments: unshielded attacks whose listed spot ends beside the")
say("target's lane (3 px or more off), with both answers replayed. Lost a life, destroyed the target; paired difference")
say("(listed minus exact) with a 95% bootstrap interval over attacks.")
pool_d, pool_k = [], []
for p, rs in rows.items():
    u = [r for r in rs if not r["shield"] and offset_spot(r) and "listed" in r and "exact" in r]
    d = [(r["listed"]["died"], r["exact"]["died"]) for r in u]
    k = [(r["listed"]["killed"], r["exact"]["killed"]) for r in u]
    pool_d += d; pool_k += k
    if u:
        say(f"  {p:6} n={len(u):3}: lost a life listed {pc(sum(a for a, _ in d), len(d))}, exact {pc(sum(b for _, b in d), len(d))}; "
            f"destroyed target listed {pc(sum(a for a, _ in k), len(k))}, exact {pc(sum(b for _, b in k), len(k))}")
lo, hi = boot_diff(pool_d)
lo2, hi2 = boot_diff(pool_k)
say(f"  all    n={len(pool_d)}: lost a life listed {pc(sum(a for a, _ in pool_d), len(pool_d))}, exact {pc(sum(b for _, b in pool_d), len(pool_d))}"
    f" (difference {100 * sum(a - b for a, b in pool_d) / len(pool_d):+.1f} points, {100 * lo:+.1f} to {100 * hi:+.1f}); "
    f"destroyed target listed {pc(sum(a for a, _ in pool_k), len(pool_k))}, exact {pc(sum(b for _, b in pool_k), len(pool_k))}"
    f" ({100 * sum(a - b for a, b in pool_k) / len(pool_k):+.1f} points, {100 * lo2:+.1f} to {100 * hi2:+.1f})")
say()
say("Attacking against holding back, on the same moments (unshielded): actual (attack, then stay and fire) against hold.")
pool = []
for p, rs in rows.items():
    u = [r for r in rs if not r["shield"]]
    d = [(r["actual"]["died"], r["hold"]["died"]) for r in u]
    pool += d
    say(f"  {p:6} n={len(u):3}: lost a life attacking {pc(sum(a for a, _ in d), len(d))}, holding {pc(sum(b for _, b in d), len(d))}")
lo, hi = boot_diff(pool)
say(f"  all    n={len(pool)}: attacking {pc(sum(a for a, _ in pool), len(pool))}, holding {pc(sum(b for _, b in pool), len(pool))} "
    f"(difference {100 * sum(a - b for a, b in pool) / len(pool):+.1f} points, {100 * lo:+.1f} to {100 * hi:+.1f})")
(OUT / "attack_whatif.txt").write_text("\n".join(lines) + "\n")
print("\n".join(lines))

# --- appended 11 Nov: the exchange rate and where the gap comes from ---
lines2 = []
say2 = lambda s="": lines2.append(s)
say2("")
say2("What a head-on attack buys, as played, against holding back at the same moment (unshielded; 1 s): extra lives lost")
say2("(real minus hold, paired) and targets destroyed by the player's bullet (real); 95% bootstrap intervals over attacks.")
for p, rs in rows.items():
    u = [r for r in rs if not r["shield"]]
    rnd = random.Random(3)
    def stats(s):
        dl = sum(r["real"]["died"] - r["hold"]["died"] for r in s) / len(s)
        kl = sum(r["real"]["killed"] for r in s) / len(s)
        return dl, kl
    dl, kl = stats(u)
    bs = sorted(stats([u[rnd.randrange(len(u))] for _ in u]) for _ in range(4000))
    ds = sorted(b[0] for b in bs); ks = sorted(b[1] for b in bs)
    ratio = sorted((b[0] / b[1]) if b[1] else float("inf") for b in bs)
    say2(f"  {p:6} n={len(u):3}: extra lives lost {100 * dl:+.0f} points ({100 * ds[100]:+.0f} to {100 * ds[3899]:+.0f}); "
         f"targets destroyed {100 * kl:.0f}% ({100 * ks[100]:.0f} to {100 * ks[3899]:.0f}); extra lives lost per target destroyed "
         f"{dl / kl:.2f} ({ratio[100]:.2f} to {ratio[3899]:.2f})")
say2("")
say2("Where the gap in lives lost comes from (unshielded; 1 s): hold = the moment's danger when not attacking; listed = the")
say2("offered spot then stay and fire (the same answer for every model: the moments differ); actual = the model's own attack")
say2("answer then stay and fire; real = as played (adds the model's own next answer).")
for p, rs in rows.items():
    u = [r for r in rs if not r["shield"] and "listed" in r]
    f = lambda v: 100 * sum(r[v]["died"] for r in u) / len(u)
    say2(f"  {p:6} n={len(u):3}: hold {f('hold'):.0f}%, listed {f('listed'):.0f}%, actual {f('actual'):.0f}%, real {f('real'):.0f}%")
with open(OUT / "attack_whatif.txt", "a") as fh:
    fh.write("\n".join(lines2) + "\n")
print("\n".join(lines2))
