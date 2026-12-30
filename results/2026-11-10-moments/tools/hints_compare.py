"""Kills and lost lives with the hints on against off, sorted the same way (free; reads outputs/kill_frames_*,
outputs/death_whatif_* and the turn tables; exploratory, 11 Nov 2026).

    python3 -I results/2026-11-10-moments/tools/hints_compare.py TABLEDIR          # repo root

For each model, its base games (hints on) and its games with prompt 1.2-nohints (the same maps and variations; GLM has
36), each kill sorted by kill_report.classify and each lost life by death_report.classify. For the hint-off games the
turn table holds the hints the player was NOT shown (hintsoff.py), so 'from the text' there reads 'the hints would have
shown or offered it': an easy shot the model had to find on its own; 'warned' reads 'the hints would have warned'.
Only games played both ways are counted. Rates per 1,000 answers; intervals 95%, maps resampled with their variations
(2,000 draws), paired (the same maps on and off).
Writes outputs/hints_compare.txt.
"""
import json
import random
import sys
from collections import Counter
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import death_report as DR  # noqa: E402
import kill_report as KR  # noqa: E402

OUT = Path(__file__).resolve().parents[1] / "outputs"
MODELS = ["Opus", "Sol", "Sonnet", "Haiku", "Luna", "GLM", "Jev"]
KGROUPS = (("easy (shown or offered)", ["shown", "offered"]), ("own (own line, led, spawn)", ["own line", "led", "at a spawn"]))
DGROUPS = (("warned", DR.GROUPS[0][1]), ("foreseeable", DR.GROUPS[1][1]), ("not foreseeable", DR.GROUPS[2][1]))


def units_for(tabledir, label):
    rows, per_game = KR.table(tabledir, label)
    u = {k: Counter(answers=n) for k, n in per_game.items()}
    for k in map(json.loads, open(OUT / f"kill_frames_{label}.jsonl")):
        kind, _ = KR.classify(k, rows.get((k["map"], k["variation"], k.get("fired_turn"))))
        u[(k["map"], k["variation"])][kind] += 1
    for d in map(json.loads, open(OUT / f"death_whatif_{label}.jsonl")):
        if not d["check"]:
            continue
        kind, why, _ = DR.classify(d, rows.get((d["map"], d["variation"], d["turn"])),
                                   rows.get((d["map"], d["variation"], d["turn"] - 1)))
        u[(d["map"], d["variation"])][why] += 1
    return u


def rate(us, keys):
    return 1000 * sum(u[k] for u in us for k in keys) / sum(u["answers"] for u in us)


def main(tabledir):
    L = []
    say = L.append
    say("Hints on against off, the same games both ways (hints_compare.py). Per 1,000 answers; the change off minus on, with")
    say("a 95% interval (maps resampled, paired).")
    for what, groups in (("Kills", KGROUPS), ("Lost lives", DGROUPS)):
        say("")
        say(f"{what}:")
        say(f"{'model':8}{'games':>6}" + "".join(f"{g:>40}" for g, _ in groups))
        for m in MODELS:
            if not (OUT / f"kill_frames_{m}-nh.jsonl").exists():
                continue
            on, off = units_for(tabledir, m), units_for(tabledir, f"{m}-nh")
            keys = sorted(set(on) & set(off))
            maps = sorted({k[0] for k in keys})
            parts = []
            for _, ks in groups:
                a, b = rate([on[k] for k in keys], ks), rate([off[k] for k in keys], ks)
                rnd = random.Random(5)
                diffs = []
                by_map = {mp: [k for k in keys if k[0] == mp] for mp in maps}
                for _ in range(2000):
                    pick = [k for _ in maps for k in by_map[maps[rnd.randrange(len(maps))]]]
                    diffs.append(rate([off[k] for k in pick], ks) - rate([on[k] for k in pick], ks))
                diffs.sort()
                parts.append(f"{a:6.1f} -> {b:5.1f} ({b - a:+5.1f}; {diffs[50]:+5.1f} to {diffs[1949]:+5.1f})")
            say(f"{m:8}{len(keys):>6}" + "".join(f"{p:>40}" for p in parts))
    (OUT / "hints_compare.txt").write_text("\n".join(L) + "\n")
    print("\n".join(L))


if __name__ == "__main__":
    main(sys.argv[1])
