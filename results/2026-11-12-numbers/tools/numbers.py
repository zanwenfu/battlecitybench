"""The tentative plan's headline numbers under one convention (free; no model; no replay; 12 Nov 2026).

    python3 -I results/2026-11-12-numbers/tools/numbers.py TABLEDIR          # repo root; TABLEDIR holds the turn tables

Convention (README): everything per game unless the claim is about answers; 95% intervals from 10,000 resamples of
the 35 maps (a map's games together), seed 1; kills are the game's credited kills; the split of kills and of lost
lives is the traced one (results/2026-11-10-moments: kill_report.classify, death_report.classify).
  N1  base game: the six LLMs and the help-only script on the same 105 games.
  N2  inside Opus and Sol: answers reasoned (at least 100 output tokens) against not.
  N3  limited bullets: kills per answer that asks to fire, base game against rule, the same maps (variation 6).
  N4  help off: kills a game and the share of answers reasoned, with and without the help, the same games.
Writes outputs/numbers.txt.
"""
import csv
import json
import random
import sys
from collections import Counter, defaultdict
from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
MOMENTS = ROOT / "results/2026-11-10-moments"
sys.path.insert(0, str(MOMENTS / "tools"))
sys.path.insert(0, str(ROOT / "results/2026-11-12-effort/tools"))
import death_report as DR  # noqa: E402
import gap_account as GA  # noqa: E402
import reasoning_by_condition as RC  # noqa: E402

OUT = Path(__file__).resolve().parents[1] / "outputs"
MODELS = ["Opus", "Sol", "Sonnet", "Haiku", "Luna", "GLM"]
TOP, FOUR = ["Opus", "Sol"], ["Sonnet", "Haiku", "Luna", "GLM"]
CSV = {"Claude Opus 5.5": "Opus", "gpt-6.1-sol": "Sol", "Claude Sonnet 5.5": "Sonnet", "Claude Haiku 5.5": "Haiku",
       "gpt-6-luna": "Luna", "GLM 5 (open weights)": "GLM", "Hint follower, careful (baseline)": "script"}
WARNED, NOTF = ("drove into a named line", "named as facing you"), ("turned", "appeared", "killer not found")
DRAWS = 10_000


def boot(maps, fn):
    rnd = random.Random(1)
    xs = sorted(fn([maps[rnd.randrange(len(maps))] for _ in maps]) for _ in range(DRAWS))
    return xs[int(0.025 * DRAWS)], xs[int(0.975 * DRAWS) - 1]


def cell(maps, fn, fmt="+.2f"):
    lo, hi = boot(maps, fn)
    return f"{fn(maps):{fmt}} ({lo:{fmt}} to {hi:{fmt}})"


def base_games(tabledir):
    """player -> (map, variation) -> Counter: credited kills, seconds, result, traced split of kills and lost lives."""
    G = defaultdict(dict)
    for r in csv.DictReader(open(ROOT / "results/paper/per_game.csv")):
        if r["table"] == "common105" and r["player"] in CSV:
            G[CSV[r["player"]]][(int(r["map"]), int(r["variation"]))] = Counter(
                kills=float(r["kills"]), lives=float(r["lives_lost"]), seconds=float(r["game_seconds"]),
                won=r["result"] == "won", eagle=r["result"] == "eagle", dead=r["result"] == "dead")
    for p in MODELS + ["script"]:
        label = "hint-careful" if p == "script" else p
        traced = GA.games(tabledir, label)
        rows, _ = DR.table(tabledir, label)
        for key, c in traced.items():
            g = G[p][key]
            for f in ("hinted", "other", "answers", "fires"):
                g[f] = c[f]
            g["traced"] = c["kills"]
        for d in map(json.loads, open(MOMENTS / "outputs" / f"death_whatif_{label}.jsonl")):
            if not d["check"]:
                continue
            _, why, _ = DR.classify(d, rows.get((d["map"], d["variation"], d["turn"])),
                                    rows.get((d["map"], d["variation"], d["turn"] - 1)))
            g = G[p][(d["map"], d["variation"])]
            g["warned" if why in WARNED else "not foreseeable" if why in NOTF else "foreseeable"] += 1
    return G


def main(tabledir):
    L = []
    say = L.append
    G = base_games(tabledir)
    maps = sorted({k[0] for k in G["Opus"]})

    def mean(p, f, ms):
        tot = n = 0
        for m in ms:
            for k, g in G[p].items():
                if k[0] == m:
                    tot += g[f]
                    n += 1
        return tot / n

    say("Headline numbers under one convention (numbers.py). Per game; 95% intervals, the 35 maps resampled, 10,000 draws.")
    say("")
    say("N1. Base game, 105 games a player.")
    say(f"{'player':8}{'kills':>7}{'hinted':>8}{'other':>7}{'lives lost':>12}{'warned':>8}{'foreseeable':>13}{'not foreseeable':>17}"
        f"{'kills a minute':>16}{'won':>5}{'base lost':>11}{'all lives lost':>16}{'kills, minus the script':>30}")
    for p in MODELS + ["script"]:
        kpm = lambda ms, p=p: 60 * sum(g["kills"] for k, g in G[p].items() if k[0] in ms for _ in range(ms.count(k[0]))) / \
            sum(g["seconds"] for k, g in G[p].items() if k[0] in ms for _ in range(ms.count(k[0])))  # noqa: E731
        diff = lambda ms, p=p: mean(p, "kills", ms) - mean("script", "kills", ms)  # noqa: E731
        n = lambda f, p=p: sum(g[f] for g in G[p].values())  # noqa: E731
        say(f"{p:8}{mean(p, 'kills', maps):>7.2f}{mean(p, 'hinted', maps):>8.2f}{mean(p, 'other', maps):>7.2f}{mean(p, 'lives', maps):>12.2f}"
            f"{mean(p, 'warned', maps):>8.2f}{mean(p, 'foreseeable', maps):>13.2f}{mean(p, 'not foreseeable', maps):>17.2f}"
            f"{cell(maps, kpm, '.2f'):>24}{n('won'):>5}{n('eagle'):>8}{n('dead'):>12}"
            f"{(cell(maps, diff) if p != 'script' else ''):>34}")
    say("")
    say("Top two (mean of Opus and Sol) minus the four (mean of Sonnet, Haiku, Luna, GLM):")
    for f in ("kills", "hinted", "other", "lives", "warned", "foreseeable", "not foreseeable"):
        d = lambda ms, f=f: sum(mean(p, f, ms) for p in TOP) / 2 - sum(mean(p, f, ms) for p in FOUR) / 4  # noqa: E731
        say(f"  {f:18}{cell(maps, d)}")
    sh = lambda ms: 100 * (sum(mean(p, "other", ms) for p in TOP) / 2 - sum(mean(p, "other", ms) for p in FOUR) / 4) / \
        (sum(mean(p, "kills", ms) for p in TOP) / 2 - sum(mean(p, "kills", ms) for p in FOUR) / 4)  # noqa: E731
    say(f"  other kills as a share of the lead in kills: {cell(maps, sh, '.0f')} %")
    say("")

    Gc, F = RC.collect()
    say("N2. Inside the base games of Opus and Sol: answers reasoned (at least 100 output tokens) against not.")
    for model in ("Opus", "Sol"):
        rows, per_game = RC.KR.table(tabledir, model)
        byk = defaultdict(Counter)
        by_shot = defaultdict(list)
        for k in map(json.loads, open(MOMENTS / "outputs" / f"kill_frames_{model}.jsonl")):
            kind, _ = RC.KR.classify(k, rows.get((k["map"], k["variation"], k.get("fired_turn"))))
            by_shot[(k["map"], k["variation"], k.get("fired_turn"))].append(kind)
        RC.AM.GAP = 6.0
        for key, r in rows.items():
            me = r.get("me")
            if not me or not r.get("a") or key not in F[("base", model)]:
                continue
            t = "y" if F[("base", model)][key] else "n"
            c = byk[key[:2]]
            mv, cells, tf, fire = r["a"]
            in_place = mv == "stop" or (mv or "").startswith("face_")
            c["answers " + t] += 1
            c["other " + t] += sum(1 for x in by_shot.get(key, []) if x in RC.OTHER)
            if me[4] == "ready" and not any(v and v[0] == "enemy" for v in r["lof"].values()):
                opts = [d for d in RC.DIRS if RC.AM.ahead(r, d)]
                if opts:
                    c["moments " + t] += 1
                    c["ahead " + t] += bool(fire and in_place and RC.AM.face_after(r["a"], me) in opts)
        for num, den, scale, label in (("other", "answers", 1000, "other kills per 1,000 answers"),
                                       ("ahead", "moments", 100, "shooting-ahead moments fired, %")):
            def rate(ms, t):
                ks = [k for m in ms for k in byk if k[0] == m]
                return scale * sum(byk[k][f"{num} {t}"] for k in ks) / max(1, sum(byk[k][f"{den} {t}"] for k in ks))
            d = lambda ms: rate(ms, "y") - rate(ms, "n")  # noqa: E731
            say(f"  {model:5}{label:34} reasoned {rate(maps, 'y'):5.1f}   not {rate(maps, 'n'):5.1f}   difference {cell(maps, d, '+.1f')}")
    say("")

    say("N3. Limited bullets (35 maps, variation 6): kills per answer that asks to fire, base game -> under the rule.")
    R = {}
    for p in MODELS:
        rule = GA.games(tabledir, f"{p}-am")
        base = {k: v for k, v in GA.games(tabledir, p).items() if k[1] == 6 and k in rule}
        R[p] = (base, rule)
        rmaps = sorted({k[0] for k in rule})
        kpf = lambda g, ms: sum(c["kills"] for k, c in g.items() if k[0] in ms for _ in range(ms.count(k[0]))) / \
            max(1, sum(c["fires"] for k, c in g.items() if k[0] in ms for _ in range(ms.count(k[0]))))  # noqa: E731
        d = lambda ms, base=base, rule=rule: kpf(rule, ms) - kpf(base, ms)  # noqa: E731
        say(f"  {p:7}{kpf(base, rmaps):.2f} -> {kpf(rule, rmaps):.2f}   change {cell(rmaps, d)}")
    say("")

    say("N4. Help off, the same games: kills a game, and the share of answers reasoned.")
    csvg = defaultdict(lambda: defaultdict(dict))
    for r in csv.DictReader(open(ROOT / "results/paper/per_game.csv")):
        if r["table"] in ("common105", "nohints") and r["player"] in CSV:
            csvg[CSV[r["player"]]][r["table"]][(int(r["map"]), int(r["variation"]))] = float(r["kills"])
    for p in MODELS:
        on, off = csvg[p]["common105"], csvg[p]["nohints"]
        keys = sorted(set(on) & set(off))
        pm = sorted({k[0] for k in keys})
        def kd(ms, on=on, off=off, keys=keys):
            ks = [k for m in ms for k in keys if k[0] == m]
            return sum(off[k] - on[k] for k in ks) / len(ks)
        b, h = Gc[("base", p)], Gc[("help off", p)]
        def rs(ms, g, keys=keys):
            ks = [k for m in ms for k in keys if k[0] == m and k in g]
            return 100 * sum(g[k].get("reasoned", 0) for k in ks) / max(1, sum(g[k]["answers"] for k in ks))
        rd = lambda ms: rs(ms, h) - rs(ms, b)  # noqa: E731
        say(f"  {p:7}{len(keys):>4} games   kills {sum(on[k] for k in keys) / len(keys):5.2f} -> {sum(off[k] for k in keys) / len(keys):5.2f}"
            f"   change {cell(pm, kd)}   reasoned {rs(pm, b):5.1f}% -> {rs(pm, h):5.1f}%   change {cell(pm, rd, '+.1f')} points")
    (OUT / "numbers.txt").write_text("\n".join(L) + "\n")
    print("\n".join(L))


if __name__ == "__main__":
    main(sys.argv[1])
