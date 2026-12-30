"""How much each model reasons in each condition, and what its reasoned answers do there (free; reads the validated
logs; no replay; 12 Nov 2026).

    python3 -I results/2026-11-12-effort/tools/reasoning_by_condition.py TABLEDIR          # repo root

Conditions, each with the games the paper's tables use: base (maps 1-35 x variations 6-8, hints on, turn mode); help
off (prompt 1.2-nohints; results/2026-11-10-moments/tools/hintsoff.py's selection); limited bullets and standing still
(rules_prepare.pick: 35 maps and the 12 core maps, variation 6); real time at medium and at low effort (35 maps,
variation 6). An answer counts as reasoned when it used at least 100 output tokens (part 4 of the README: an answer
alone is 45-65 tokens; the rule reproduces Opus's reasoning-text flag); for the Claude models the share of answers
that returned reasoning text is given beside it.
Part A: per model and condition, answers a game, share reasoned, output tokens and seconds an answer, kills a game.
Part B: each condition minus the model's base games on the same maps and variations (95%, maps resampled, 10,000
draws, seed 1): share reasoned, and output tokens an answer.
Part C: inside the help-off and limited-bullets games of Opus and Sol, as part 4 did for the base games: kills from
shots the hints did not point to per 1,000 answers, and shooting-ahead moments fired, by reasoned or not (TABLEDIR
holds the turn tables turns_<Model>-nh and -am; the kills are results/2026-11-10-moments/outputs/kill_frames_*).
Writes outputs/reasoning_by_condition.jsonl (one line a game) and outputs/reasoning_by_condition.txt.
"""
import json
import random
import sys
import tarfile
from collections import Counter, defaultdict
from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
MOMENTS = ROOT / "results/2026-11-10-moments"
sys.path.insert(0, str(MOMENTS / "tools"))
import ahead_moments as AM  # noqa: E402
import hintsoff as HO  # noqa: E402
import kill_report as KR  # noqa: E402
import rules_prepare as RP  # noqa: E402

OUT = Path(__file__).resolve().parents[1] / "outputs"
MODELS = ["Opus", "Sol", "Sonnet", "Haiku", "Luna", "GLM", "Jev"]
BASE = {"Opus": ("opus-v1.2",), "Sol": ("sol-v1.2-105",), "Sonnet": ("sonnet-v1.2-125",), "Haiku": ("haiku-v1.2-125",),
        "Luna": ("luna-v1.2-125",), "GLM": ("glm5-v1.2",), "Jev": ("jev-v1.2",)}
RT = {"Opus": ("rt35-opus",), "Sol": ("rt35-sol",), "Sonnet": ("rt35-sonnet",), "Haiku": ("rt35-haiku",),
      "Luna": ("rt35-luna",), "GLM": ("rt35-glm5",), "Jev": ("rt35-jev",)}
RT_LOW = {"Opus": ("rtl-a2-opus", "rtl-bo-opus"), "Sol": ("rtl-a-sol", "rtl-bs-sol"), "Luna": ("rtl-a-luna", "rtl-bl-luna"),
          "Haiku": ("rtl-a2-haiku", "rtl-bh-haiku")}
TOKENS = 100
OTHER = ("own line", "led", "at a spawn")
DIRS = ("up", "down", "left", "right")
DRAWS = 10_000

manifests, folder_of = {}, {}
for _p in sorted((ROOT / "results").glob("*/sweeps/*.json")):
    if not _p.name.startswith("._"):
        manifests[_p.stem], folder_of[_p.stem] = json.loads(_p.read_text()), _p.parts[-3]
validated = set()
for _v in (ROOT / "results").glob("*/validation.json"):
    validated |= {g["log"] for g in json.loads(_v.read_text())["games"] if not g["problems"]}
_folder_cache = {}


def text_of(label, name):
    """A validated log's text: from runs/ when it is there, else from its results folder's archives (read once)."""
    p = ROOT / "runs" / name
    if p.exists():
        return p.read_text()
    folder = folder_of[label]
    if folder not in _folder_cache:
        want = {g["log"] for lab, m in manifests.items() if folder_of[lab] == folder for g in m["games"]}
        got = {}
        for archive in sorted(a for a in (ROOT / "results" / folder / "logs").glob("*.tar.xz") if not a.name.startswith("._")):
            with tarfile.open(archive) as tar:
                for m in tar:
                    n = m.name.rsplit("/", 1)[-1]
                    if m.isfile() and n in want and not (ROOT / "runs" / n).exists():
                        got[n] = tar.extractfile(m).read().decode()
        _folder_cache[folder] = got
    return _folder_cache[folder][name]


def by_labels(labels, base=False):
    """(map, variation) -> log text; a later sweep's game replaces an earlier one's; stopped games skipped."""
    out = {}
    for label in labels:
        for g in manifests[label]["games"]:
            key = (int(g["stage"]), int(g["seed"]))
            if base and not (1 <= key[0] <= 35 and 6 <= key[1] <= 8):
                continue
            assert g["log"] in validated, g["log"]
            text = text_of(label, g["log"])
            if json.loads(text.strip().splitlines()[-1]).get("result") == "stopped":
                continue
            out[key] = text
    return out


def game_stats(text):
    recs = [json.loads(line) for line in text.splitlines() if line.strip()]
    summ = recs[-1]
    c = Counter()
    flags = {}
    for r in recs:
        d = r.get("decision") if r.get("type") == "turn" else None
        if not d or d.get("error"):
            continue
        tok = (d.get("usage") or {}).get("output_tokens") or 0
        c["answers"] += 1
        c["reasoned"] += tok >= TOKENS
        c["text"] += bool(d.get("thinking"))
        c["tokens"] += tok
        c["seconds"] += d.get("latency_s") or 0
        flags[r["turn"]] = tok >= TOKENS
        if tok >= TOKENS:
            c["seconds reasoned"] += d.get("latency_s") or 0
    c["kills"] = sum(summ["kills"].values()) if isinstance(summ.get("kills"), dict) else (summ.get("kills") or 0)
    return dict(c), flags


def collect():
    G = defaultdict(dict)       # (condition, model) -> (map, variation) -> counters
    F = defaultdict(dict)       # (condition, model) -> (map, variation, turn) -> reasoned
    def add(cond, model, key, text):
        c, flags = game_stats(text)
        G[(cond, model)][key] = c
        for t, f in flags.items():
            F[(cond, model)][(key[0], key[1], t)] = f
    for model in MODELS:
        for key, text in by_labels(BASE[model], base=True).items():
            add("base", model, key, text)
        for key, text in by_labels(HO.NOHINTS[model]).items():
            add("help off", model, key, text)
        for key, text in by_labels(RT[model]).items():
            add("real time", model, key, text)
        if model in RT_LOW:
            for key, text in by_labels(RT_LOW[model]).items():
                add("real time, low effort", model, key, text)
    for rule, cond in (("am", "limited bullets"), ("st", "standing still"), ("st2", "standing still")):
        for (model, mp), (name, text) in RP.pick(rule).items():
            add(cond if rule != "st2" else "standing still (count only)", model, (mp, 6), text)
    return G, F


def boot(maps, fn):
    rnd = random.Random(1)
    xs = sorted(fn([maps[rnd.randrange(len(maps))] for _ in maps]) for _ in range(DRAWS))
    return xs[int(0.025 * DRAWS)], xs[int(0.975 * DRAWS) - 1]


def within(tabledir, label, flags):
    rows, _ = KR.table(tabledir, label)
    by_shot = defaultdict(list)
    for k in map(json.loads, open(MOMENTS / "outputs" / f"kill_frames_{label}.jsonl")):
        kind, _ = KR.classify(k, rows.get((k["map"], k["variation"], k.get("fired_turn"))))
        by_shot[(k["map"], k["variation"], k.get("fired_turn"))].append(kind)
    G = defaultdict(Counter)
    AM.GAP = 6.0
    for key, r in rows.items():
        me = r.get("me")
        if not me or not r.get("a") or key not in flags:
            continue
        t = "y" if flags[key] else "n"
        c = G[key[:2]]
        mv, cells, tf, fire = r["a"]
        in_place = mv == "stop" or (mv or "").startswith("face_")
        c["answers " + t] += 1
        c["other " + t] += sum(1 for x in by_shot.get(key, []) if x in OTHER)
        if me[4] == "ready" and not any(v and v[0] == "enemy" for v in r["lof"].values()):
            opts = [d for d in DIRS if AM.ahead(r, d)]
            if opts:
                c["moments " + t] += 1
                c["ahead " + t] += bool(fire and in_place and AM.face_after(r["a"], me) in opts)
    return list(G.values())


def main(tabledir):
    G, F = collect()
    with open(OUT / "reasoning_by_condition.jsonl", "w") as f:
        for (cond, model), games in G.items():
            for (mp, var), c in sorted(games.items()):
                f.write(json.dumps({"condition": cond, "model": model, "map": mp, "variation": var, **c}) + "\n")
    L = []
    say = L.append
    conds = ["base", "help off", "limited bullets", "standing still", "standing still (count only)", "real time",
             "real time, low effort"]
    say("How much each model reasons in each condition (reasoning_by_condition.py). Reasoned = at least 100 output tokens.")
    say("")
    say("Part A.")
    say(f"{'model':8}{'condition':30}{'games':>6}{'answers a game':>16}{'reasoned':>10}{'reasoning text':>16}{'tokens an answer':>18}"
        f"{'s an answer':>13}{'kills a game':>14}")
    for model in MODELS:
        for cond in conds:
            games = G.get((cond, model))
            if not games:
                continue
            s = lambda f: sum(c.get(f, 0) for c in games.values())  # noqa: E731
            n, a = len(games), max(1, s("answers"))
            say(f"{model:8}{cond:30}{n:>6}{s('answers') / n:>16.1f}{100 * s('reasoned') / a:>9.1f}%{100 * s('text') / a:>15.1f}%"
                f"{s('tokens') / a:>18.0f}{s('seconds') / a:>13.1f}{s('kills') / n:>14.2f}")
    say("")
    say("Part B. Each condition minus the base games on the same maps and variations (95%, maps resampled).")
    say(f"{'model':8}{'condition':30}{'games':>6}{'reasoned, points':>34}{'tokens an answer':>32}")
    for model in MODELS:
        base = G[("base", model)]
        for cond in conds[1:5]:
            games = G.get((cond, model))
            if not games:
                continue
            keys = sorted(set(games) & set(base))
            maps = sorted({k[0] for k in keys})
            def diff(ms, f, scale):
                ks = [k for m in ms for k in keys if k[0] == m]
                g = scale * sum(games[k].get(f, 0) for k in ks) / max(1, sum(games[k]["answers"] for k in ks))
                b = scale * sum(base[k].get(f, 0) for k in ks) / max(1, sum(base[k]["answers"] for k in ks))
                return g - b
            cells = []
            for f, scale in (("reasoned", 100), ("tokens", 1)):
                lo, hi = boot(maps, lambda ms, f=f, scale=scale: diff(ms, f, scale))
                cells.append(f"{diff(maps, f, scale):>+10.1f} ({lo:+.1f} to {hi:+.1f})")
            say(f"{model:8}{cond:30}{len(keys):>6}{cells[0]:>34}{cells[1]:>32}")
    say("")
    say("Part C. Inside the games of Opus and Sol: by reasoned or not (95%, games resampled, 2,000 draws).")
    say(f"{'model, condition':30}{'':34}{'reasoned':>16}{'not':>16}{'reasoned minus not':>28}")
    for model in ("Opus", "Sol"):
        for cond, suffix in (("base", ""), ("help off", "-nh"), ("limited bullets", "-am")):
            games = within(tabledir, model + suffix, F[(cond, model)])
            for num, den, scale, label in (("other", "answers", 1000, "other kills per 1,000 answers"),
                                           ("ahead", "moments", 100, "shooting-ahead moments fired, %")):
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
                tot = lambda f: sum(g[f] for g in games)  # noqa: E731
                say(f"{model + ', ' + cond:30}{label:34}{sh(games, 'y'):>8.1f} of {tot(den + ' y'):<5}{sh(games, 'n'):>7.1f} of {tot(den + ' n'):<5}"
                    f"{sh(games, 'y') - sh(games, 'n'):>+10.1f} ({ds[int(0.025 * len(ds))]:+.1f} to {ds[int(0.975 * len(ds)) - 1]:+.1f})")
    (OUT / "reasoning_by_condition.txt").write_text("\n".join(L) + "\n")
    print("\n".join(L))


if __name__ == "__main__":
    main(sys.argv[1])
