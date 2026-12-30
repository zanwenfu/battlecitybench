"""Why Opus and Sol stop winning under the 30-bullet rule (free; reads the turn tables, the traced kills and lost lives,
and today's scripted games; no replay, no model). Plan: research_notes/bullets_wins_plan_2026-11-12.md.

    python3 -I results/2026-11-12-bullets-why/tools/wins_why.py TABLEDIR > outputs/wins_why.txt        # repo root
"""
import json
import random
import sys
from collections import Counter, defaultdict
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
MOM = ROOT / "results/2026-11-10-moments"
sys.path.insert(0, str(HERE))
sys.path.insert(0, str(MOM / "tools"))
import bullets_why as BW  # noqa: E402  (direction, in_place, load)
import death_report as DR  # noqa: E402  (classify, letter_at)
import kill_report as KR  # noqa: E402

MODELS = ["Opus", "Sol", "Sonnet", "Haiku", "Luna", "GLM"]
DIRS = ("up", "down", "left", "right")
NEED = 20 / 30


def boot(maps, fn, n=10000):
    rnd = random.Random(1)
    xs = sorted(fn([maps[rnd.randrange(len(maps))] for _ in maps]) for _ in range(n))
    return xs[int(0.025 * n)], xs[int(0.975 * n) - 1]


def kills_split(label):
    """(map, variation) -> [kills by a bullet, kills without a shot]"""
    out = defaultdict(lambda: [0, 0])
    for k in map(json.loads, open(MOM / "outputs" / f"kill_frames_{label}.jsonl")):
        out[(k["map"], k["variation"])][0 if (k.get("bullet") is not None and k.get("fired") == "found") else 1] += 1
    return out


def deaths(label, keys):
    return [d for d in map(json.loads, open(MOM / "outputs" / f"death_whatif_{label}.jsonl")) if (d["map"], d["variation"]) in keys]


def lost_life(d, rows):
    """What the fatal answer did, and whether the model could have shot its killer and held fire."""
    row = rows.get((d["map"], d["variation"], d["turn"]))
    prev = rows.get((d["map"], d["variation"], d["turn"] - 1))
    kind, why, _ = DR.classify(d, row, prev)
    letter = DR.letter_at(row, d["real"].get("owner_at_start"))
    could = held = False
    for r in (row, prev):
        if not r or not r.get("me") or not r.get("a") or not letter or r["me"][4] != "ready":
            continue
        ways = [w for w in DIRS if (r.get("lof") or {}).get(w) and r["lof"][w][0] == "enemy" and r["lof"][w][2] == letter]
        if not ways:
            continue
        could = True
        if not (r["a"][3] and BW.in_place(r) and BW.direction(r) in ways):
            held = True
    a = (row or {}).get("a") or [None, None, None, False]
    return {"map": d["map"], "kind": kind, "why": why, "fired": bool(a[3]), "stayed": (a[0] or "stop") not in DIRS,
            "could": could, "held": held, "bullets": d.get("bullets0")}


def main(tabledir):
    print("Why Opus and Sol stop winning under the 30-bullet rule. The 35 maps, variation 6; per game; 95% intervals, the")
    print("maps resampled, 10,000 draws. A win needs 20 kills from 30 bullets: 0.67 kills a bullet.\n")
    S = {}
    for p in MODELS:
        rule, classic_all = BW.load(tabledir, p + "-am"), BW.load(tabledir, p)
        classic = {k: v for k, v in classic_all.items() if k in rule}
        maps = sorted({k[0] for k in rule})
        ks = kills_split(p + "-am")
        G = []
        for k, g in rule.items():
            h = g["head"]
            fired = 30 - h["bullets_left"]
            by, without = ks[k]
            G.append({"map": k[0], "result": h["result"], "left": h["bullets_left"], "fired": fired, "by": by, "without": without,
                      "kills": sum((h["kills"] or {}).values()), "sec": h["game_seconds"], "deaths": h["deaths"] or 0})
        C = [{"map": k[0], "result": g["head"]["result"], "kills": sum((g["head"]["kills"] or {}).values()),
              "sec": g["head"]["game_seconds"], "deaths": g["head"]["deaths"] or 0} for k, g in classic.items()]
        n = len(G)
        print(f"=== {p}")
        # W1
        reach = [g for g in G if g["fired"] >= 10 and g["by"] / g["fired"] >= NEED]
        best = max((g["by"] / g["fired"] for g in G if g["fired"] >= 10), default=0)
        print(f"  W1 games reaching 0.67 kills a bullet fired: {len(reach)} of {n}; the best game {best:.2f}; "
              f"kills without a shot {sum(g['without'] for g in G) / n:.2f} a game")
        for g in sorted((g for g in G if g["result"] == "won"), key=lambda g: g["map"]):
            print(f"     win on map {g['map']}: {g['fired']} bullets fired, {g['by']} kills by bullets ({g['by'] / g['fired']:.2f} a bullet), "
                  f"{g['without']} without a shot, {g['left']} bullets left")
        # W2
        rate = sum(g["by"] for g in G) / sum(g["fired"] for g in G)
        kills, unused = sum(g["kills"] for g in G) / n, sum(g["left"] for g in G) / n
        ck = sum(c["kills"] for c in C) / len(C)
        print(f"  W2 kills a game {kills:.2f} (classic {ck:.2f}); kills a bullet {rate:.2f}; bullets unused {unused:.1f}; kills not collected "
              f"{unused * rate:.2f}; with all 30 fired at its own rate {kills + unused * rate:.2f}; a win needs 20")
        # W3
        for res, c in Counter(g["result"] for g in G).most_common():
            gs = [g for g in G if g["result"] == res]
            print(f"  W3 ended {res:6s} {c:2d} games: bullets left {sum(g['left'] for g in gs) / c:4.1f}, kills {sum(g['kills'] for g in gs) / c:5.2f}, "
                  f"seconds {sum(g['sec'] for g in gs) / c:5.1f}")
        # W4
        bm = {g["map"]: g for g in G}
        cm = {c["map"]: c for c in C}
        sec = lambda ms: sum(bm[m]["sec"] - cm[m]["sec"] for m in ms) / len(ms)
        lpm = lambda d, ms: 60 * sum(d[m]["deaths"] for m in ms) / sum(d[m]["sec"] for m in ms)
        dl = lambda ms: lpm(bm, ms) - lpm(cm, ms)
        s_lo, s_hi = boot(maps, sec)
        l_lo, l_hi = boot(maps, dl)
        print(f"  W4 seconds a game: classic {sum(c['sec'] for c in C) / len(C):.1f}, rule {sum(g['sec'] for g in G) / n:.1f}, "
              f"difference {sec(maps):+.1f} ({s_lo:+.1f} to {s_hi:+.1f}); lives lost a minute: classic {lpm(cm, maps):.2f}, rule {lpm(bm, maps):.2f}, "
              f"difference {dl(maps):+.2f} ({l_lo:+.2f} to {l_hi:+.2f})")
        # W5
        rows_r, _ = KR.table(tabledir, p + "-am")
        rows_c, _ = KR.table(tabledir, p)
        L = {"classic": [lost_life(d, rows_c) for d in deaths(p, set(classic))],
             "rule": [lost_life(d, rows_r) for d in deaths(p + "-am", set(rule))]}
        for name, ls in L.items():
            m = len(ls)
            sh = lambda key, ls=ls, m=m: 100 * sum(bool(x[key]) for x in ls) / m
            kinds = Counter(x["kind"] for x in ls)
            extra = ""
            if name == "rule":
                b = [x["bullets"] for x in ls if x["bullets"] is not None]
                extra = f"; bullets left then {sum(b) / len(b):.1f} on average, 10 or more in {100 * sum(v >= 10 for v in b) / len(b):.0f}%"
            print(f"  W5 {name:8s} {m:3d} lost lives: fatal answer asked to fire {sh('fired'):.0f}%, stayed in place {sh('stayed'):.0f}%; "
                  + ", ".join(f"{k} {100 * v / m:.0f}%" for k, v in kinds.most_common())
                  + f"; could have shot its killer {sh('could'):.0f}%, held fire on it {sh('held'):.0f}%{extra}")

        def held_diff(ms, L=L):
            def share(ls):
                xs = [x for x in ls for _ in range(ms.count(x["map"]))]
                return sum(x["held"] for x in xs) / len(xs) if xs else 0.0
            return 100 * (share(L["rule"]) - share(L["classic"]))
        h_lo, h_hi = boot(maps, held_diff, 4000)
        held_game = lambda ls, c: sum(x["held"] for x in ls) / c
        print(f"     held fire on its killer, rule minus classic: {held_diff(maps):+.1f} points ({h_lo:+.1f} to {h_hi:+.1f}); "
              f"such lost lives a game: classic {held_game(L['classic'], len(C)):.2f}, rule {held_game(L['rule'], n):.2f}\n")
        S[p] = {"reach": len(reach), "sec": (sec(maps), s_lo, s_hi), "lpm": (dl(maps), l_lo, l_hi), "held": held_diff(maps)}

    # the thrifty script, from today's scripted games
    out = ROOT / "results/2026-11-12-bullets-why/outputs"
    T = [json.loads(l) for l in open(out / "scripts35_thrifty_30-once.jsonl")]
    TC = [json.loads(l) for l in open(out / "scripts35_thrifty_none.jsonl")]
    fired = sum(30 - (t["bullets_left"] or 0) for t in T)
    print(f"=== Thrifty script: kills a game {sum(t['kills'] for t in T) / len(T):.2f} (classic {sum(t['kills'] for t in TC) / len(TC):.2f}); "
          f"kills for each bullet fired {sum(t['kills'] for t in T) / fired:.2f} (grenade kills included); bullets unused "
          f"{sum(t['bullets_left'] or 0 for t in T) / len(T):.1f}; seconds a game classic {sum(t['game_seconds'] for t in TC) / len(TC):.1f}, rule "
          f"{sum(t['game_seconds'] for t in T) / len(T):.1f}; lives lost a game classic {sum(t['lives_lost'] for t in TC) / len(TC):.2f}, rule "
          f"{sum(t['lives_lost'] for t in T) / len(T):.2f}; ends {dict(Counter(t['result'] for t in T))}; games reaching 0.67: "
          f"{sum(1 for t in T if 30 - (t['bullets_left'] or 0) >= 10 and t['kills'] / (30 - (t['bullets_left'] or 0)) >= NEED)} of {len(T)}\n")

    h1 = S["Opus"]["reach"] + S["Sol"]["reach"]
    print(f"H1. At most 5 of the 70 Opus and Sol games reach 0.67 kills a bullet: {h1}. {'RIGHT' if h1 <= 5 else 'WRONG'}")
    h2 = all(S[p]["sec"][1] > 0 for p in ("Opus", "Sol"))
    print(f"H2. Games last longer under the rule for both, interval above zero: Opus {S['Opus']['sec'][0]:+.1f} s, Sol {S['Sol']['sec'][0]:+.1f} s. {'RIGHT' if h2 else 'WRONG'}")
    h3 = S["Sol"]["lpm"][1] > 0 and not (S["Opus"]["lpm"][1] > 0 or S["Opus"]["lpm"][2] < 0)
    print(f"H3. Lives lost a minute higher for Sol (interval above zero), not clear for Opus: Sol {S['Sol']['lpm'][0]:+.2f} ({S['Sol']['lpm'][1]:+.2f} to {S['Sol']['lpm'][2]:+.2f}), "
          f"Opus {S['Opus']['lpm'][0]:+.2f} ({S['Opus']['lpm'][1]:+.2f} to {S['Opus']['lpm'][2]:+.2f}). {'RIGHT' if h3 else 'WRONG'}")
    h4 = all(S[p]["held"] >= 5 for p in ("Opus", "Sol"))
    print(f"H4. Held fire on its killer at least 5 points more often under the rule, both: Opus {S['Opus']['held']:+.1f}, Sol {S['Sol']['held']:+.1f}. {'RIGHT' if h4 else 'WRONG'}")


if __name__ == "__main__":
    main(sys.argv[1])
