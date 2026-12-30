"""Inside one model's base games: answers that returned reasoning text against answers that did not (free; reads the
base-game logs for the reasoning flag, the turn tables and outputs/kill_frames_* of results/2026-11-10-moments;
exploratory, 12 Nov 2026).

    python3 -I results/2026-11-12-effort/tools/thinking_within.py TABLEDIR          # repo root

Opus and Haiku (medium effort): their route returns the reasoning text, and they sometimes answer without it. Sol:
its route returns no reasoning text, so an answer counts as reasoned when it used at least 100 output tokens (an
answer alone is 45-65 tokens: GLM, which does not reason, never passes 100, and Sonnet at medium passes it in 2% of
answers; about half of Sol's answers do); for Opus the same token rule is printed beside the text flag as a check.
Luna reasons on nearly every answer (output tokens: 10th percentile 230), so it has no contrast.
The model decides when to reason, so this is not an experiment: harder moments may get more reasoning.
To hold the moment fixed, each measure is taken at one kind of moment (the base analysis's definitions):
  shooting-ahead moments (section 10): the share fired ahead;
  calm answers with a firing spot the enemy faces (section 1): the share of such spots taken exactly;
  all answers: shots in place at an empty line per 1,000 answers, and kills from shots the hints did not point to
  (own line, led, at a spawn) per 1,000 answers, by the answer that fired.
Intervals: 95%, games resampled, 2,000 draws, for the difference with minus without reasoning text.
Writes outputs/thinking_within.txt.
"""
import json
import random
import sys
from collections import Counter, defaultdict
from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
MOMENTS = ROOT / "results/2026-11-10-moments"
sys.path.insert(0, str(MOMENTS / "tools"))
import ahead_moments as AM  # noqa: E402
import kill_report as KR  # noqa: E402

OUT = Path(__file__).resolve().parents[1] / "outputs"
LABELS = {"Opus": ("opus-v1.2", "text"), "Haiku": ("haiku-v1.2-125", "text"), "Sol": ("sol-v1.2-105", "tokens"),
          "Opus, by tokens": ("opus-v1.2", "tokens")}
TOKENS = 100
OTHER = ("own line", "led", "at a spawn")
DIRS = ("up", "down", "left", "right")


def flags(label, mode):
    """(map, variation, turn) -> the answer returned reasoning text (mode 'text') or used at least TOKENS output tokens."""
    out = {}
    manifest = json.loads(next((ROOT / "results").glob(f"*/sweeps/{label}.json")).read_text())
    for g in manifest["games"]:
        mp, var = int(g["stage"]), int(g["seed"])
        if not (1 <= mp <= 35 and 6 <= var <= 8):
            continue
        for line in open(ROOT / "runs" / g["log"]):
            r = json.loads(line)
            if r.get("type") == "turn" and r.get("decision"):
                d = r["decision"]
                out[(mp, var, r["turn"])] = (bool(d.get("thinking")) if mode == "text"
                                             else ((d.get("usage") or {}).get("output_tokens") or 0) >= TOKENS)
    return out


def main(tabledir):
    L = []
    say = L.append
    say("Answers with reasoning text against answers without, inside one model's base games (thinking_within.py).")
    for name, (label, mode) in LABELS.items():
        p = name.split(",")[0]
        th = flags(label, mode)
        rows, per_game = KR.table(tabledir, p)
        by_shot = defaultdict(list)
        for k in map(json.loads, open(MOMENTS / "outputs" / f"kill_frames_{p}.jsonl")):
            kind, _ = KR.classify(k, rows.get((k["map"], k["variation"], k.get("fired_turn"))))
            by_shot[(k["map"], k["variation"], k.get("fired_turn"))].append(kind)
        G = defaultdict(Counter)
        AM.GAP = 6.0
        for key, r in rows.items():
            me = r.get("me")
            if not me or not r.get("a") or key not in th:
                continue
            t = "y" if th[key] else "n"
            c = G[key[:2]]
            mv, cells, tf, fire = r["a"]
            in_place = mv == "stop" or (mv or "").startswith("face_")
            c["answers " + t] += 1
            c["other kills " + t] += sum(1 for x in by_shot.get(key, []) if x in OTHER)
            d = (me[2] if mv == "stop" else mv[5:]) if in_place else None
            if fire and d and (r["lof"].get(d) or [None])[0] in ("map edge", "steel"):
                c["empty " + t] += 1
            if me[4] == "ready" and not any(v and v[0] == "enemy" for v in r["lof"].values()):
                opts = [d2 for d2 in DIRS if AM.ahead(r, d2)]
                if opts:
                    c["moments " + t] += 1
                    c["ahead " + t] += bool(fire and in_place and AM.face_after(r["a"], me) in opts)
            if not r.get("dng"):
                for letter, typ, way, dist, axis, value, face, faced, rest in r.get("spots", []):
                    if way is None or not faced:
                        continue
                    c["faced " + t] += 1
                    c["faced taken " + t] += mv == way and cells is not None and abs(cells - dist) <= 0.5 and tf == face
        games = list(G.values())
        tot = lambda f: sum(g[f] for g in games)  # noqa: E731
        say("")
        say(f"{name}: {tot('answers y') + tot('answers n')} answers, {100 * tot('answers y') / (tot('answers y') + tot('answers n')):.1f}% "
            + ("with reasoning text" if mode == "text" else f"with at least {TOKENS} output tokens"))
        say(f"  {'':46}{'with':>14}{'without':>14}{'with minus without (95%)':>30}")
        for num, den, scale, label2 in (("ahead", "moments", 100, "shooting-ahead moments fired, %"),
                                        ("faced taken", "faced", 100, "faced spots taken (calm), %"),
                                        ("empty", "answers", 1000, "shots at an empty line per 1,000 answers"),
                                        ("other kills", "answers", 1000, "other kills per 1,000 answers")):
            sh = lambda gs, t: scale * sum(g[f"{num} {t}"] for g in gs) / sum(g[f"{den} {t}"] for g in gs)  # noqa: E731
            rnd = random.Random(3)
            ds = []
            for _ in range(2000):
                pick = [games[rnd.randrange(len(games))] for _ in games]
                try:
                    ds.append(sh(pick, "y") - sh(pick, "n"))
                except ZeroDivisionError:
                    pass
            ds.sort()
            say(f"  {label2:46}{sh(games, 'y'):>8.1f} of {tot(den + ' y'):<5}{sh(games, 'n'):>7.1f} of {tot(den + ' n'):<5}"
                f"{sh(games, 'y') - sh(games, 'n'):>+10.1f} ({ds[int(0.025 * len(ds))]:+.1f} to {ds[int(0.975 * len(ds)) - 1]:+.1f})")
    (OUT / "thinking_within.txt").write_text("\n".join(L) + "\n")
    print("\n".join(L))


if __name__ == "__main__":
    main(sys.argv[1])
