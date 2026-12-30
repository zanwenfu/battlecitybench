"""Follow-up checks on the limited-bullets rule, version 2 (prompt 1.2-ammo2), for a reviewer's objection: the drop in fire
requests may not be behaviour, because the rule games are shorter (a different mix of game situations), and nothing yet
shows the drop answers the rule's text. No model, no key, no network.

    python results/2026-11-08-limited-bullets/tools/followups.py    # from the repo root; writes followups.md

Games: the 36 rule games in logs-paid-once/ (variation 6) and each one's normal game (Table 1, prompt v1.2, the same model,
map and variation), found the way paid_summary.py finds them. Everything is read from the turn rows: the answer
(action.fire), the outcome line (shots: read_paid.py's FIRED; kills: "destroyed N enemy/enemies (+P points)", checked to
add up to the summary's kills in every game), the plan, and the turn text (Bullets left, LINES OF FIRE, the YOU line).

1. Matched windows: each map pair cut to the shorter game's number of turns (turn k of one game is turn k of the other:
   every turn is 30 frames and both start at the same frame); the fire-asking share and kills per firing answer in that
   window, the rule minus the normal game.
2. Under the rule, the fire-asking share by bullets left (30-21, 20-11, 10-1), and the normal game at the same turn numbers.
3. Plans that mention bullets or saving, three regexes (read_paid.py's, a tighter "saving" one, a "stock only" one), rule
   and normal game; and under the rule, the fire-asking share in answers whose plan mentions saving against the rest.
4. The fire-asking share when the turn text's LINES OF FIRE shows a clear shot at an enemy (", clear shot", the engine's
   own words for "the first thing your bullet hits is this enemy, no brick in between") against when it doesn't, rule and
   normal game, on turns the tank is on the field.

Rates pool each model's games (all counts over all counts). 95% ranges resample maps (10,000 draws, seed 1), as
paid_summary.py; "clear" when the range of a difference leaves out zero. The summary at the top of followups.md is
written by hand and kept when this script rewrites the tables below the marker line.
"""
from __future__ import annotations

import json
import random
import re
import sys
import tarfile
from pathlib import Path

HERE = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(HERE / "tools"))
from read_paid import FIRED, ROOT, TABLE1, records  # noqa: E402

NAMES = {"claude-opus-5-5": "Opus", "global.openai.gpt-6.1-sol": "Sol", "claude-sonnet-5-5": "Sonnet", "claude-haiku-5-5": "Haiku",
         "global.openai.gpt-6-luna": "Luna", "zai.glm-5": "GLM", "jev-1.14.0": "Jev"}
DRAWS = 10_000
KILLED = re.compile(r"^destroyed (\d+) enem(?:y|ies) \(\+\d+ points\)$")  # describe_outcome in prompt.py
LEFT = re.compile(r"^  Bullets left: (\d+)\.", re.M)  # _stage_so_far in prompt.py (the rule games only)
YOU = re.compile(r"^YOU \(P1\): (.*)$", re.M)  # _you_line in prompt.py
LOF_HEAD = "LINES OF FIRE (what your bullet hits first if you face each way):"  # render_turn, tank on the field
CLEAR = ", clear shot"  # _lane_text in prompt.py: an enemy is the first thing hit, no brick in between
BANDS = ((30, 21), (20, 11), (10, 1))

# Plans. BROAD is read_paid.py's. "bullet" alone mostly means enemy bullets or "my bullet in flight", and "save"/"waste"
# also follow v1.2's own advice not to fire at walls, so the normal game's rate is the false-positive baseline.
# STOCK: words that only make sense about a stock of bullets. SAVING: STOCK plus save/waste/spend/wisely.
BROAD = re.compile(r"bullet|ammo|conserv|save|waste|wisely", re.I)
COUNT = r"(?:last|remaining|few|\d+|one|two|three|four|five|six|seven|eight|nine|ten)"
STOCK = re.compile(r"\bammo\w*|\bammunition|\bconserv\w*|\bscarce\b|\blimited\b|\bbullets? (?:left|remain\w*)|\b" + COUNT
                   + r" (?:\w+ )?bullets?\b(?! in flight| at a time)|\bbullet shortage", re.I)
SAVING = re.compile(STOCK.pattern + r"|\bsav(?:e|es|ed|ing)\b|\bwast\w*|\bwisely\b|\bspen(?:d|ds|ding|t)\b", re.I)
PLAN_RES = (("read_paid.py's", BROAD), ("saving", SAVING), ("stock only", STOCK))


def facts(r):
    parts = [p.strip().rstrip(".") for p in (r.get("outcome") or "").split("; ")]
    text = r.get("prompt") or ""
    lines = text.split("\n")
    lof = []
    if LOF_HEAD in lines:
        i = lines.index(LOF_HEAD) + 1
        while i < len(lines) and lines[i].startswith("  "):
            lof.append(lines[i])
            i += 1
        assert len(lof) == 4, lof
    left, you = LEFT.search(text), YOU.search(text)
    return {"turn": r["turn"], "tick": r["tick"], "asked": int(bool(r["action"].get("fire"))),
            "fired": int(any(FIRED.match(p) for p in parts)),
            "kills": sum(int(m.group(1)) for p in parts for m in [KILLED.match(p)] if m),
            "left": int(left.group(1)) if left else None, "plan": (r.get("decision") or {}).get("plan") or "",
            "alive": bool(lof), "clear": any(CLEAR in x for x in lof),
            "clear_facing": any(CLEAR in x and x.endswith("<- you face this way") for x in lof),
            "ready": bool(you) and "gun ready" in you.group(1)}


def game(rows, limited):
    turns = [facts(r) for r in rows if r.get("type") == "turn"]
    s = rows[-1]
    assert [t["turn"] for t in turns] == list(range(1, len(turns) + 1)), "turns not numbered 1..n"
    assert all(b["tick"] - a["tick"] == 30 for a, b in zip(turns, turns[1:])), "a turn that isn't 30 frames"
    assert sum(t["kills"] for t in turns) == sum(s["kills"].values()), "outcome kills don't add up to the summary's"
    assert all((t["left"] is not None) == limited for t in turns), "Bullets left missing or unexpected"
    return turns


# The rule games, by model and map
limited, seeds, engine_bullets = {}, {}, {}
for path in sorted((HERE / "logs-paid-once").glob("*.jsonl")):
    rows = records(path.read_text())
    c, s = rows[0], rows[-1]
    key = (c["model"], int(c["stage"]))
    limited[key], seeds[key], engine_bullets[key] = game(rows, True), int(c["seed"]), s["ammo"] - s["bullets_left"]

# Their normal games: one pass over the archives in paid_summary.py's order, stopping once all are found
wanted = {}
for model in {m for m, _ in limited}:
    manifest = json.loads(next((ROOT / "results").glob(f"*/sweeps/{TABLE1[model]}.json")).read_text())
    for g in manifest["games"]:
        key = (model, int(g["stage"]))
        if key in limited and int(g["seed"]) == seeds[key]:
            wanted[g["log"]] = key
normal = {}
for archive in sorted((ROOT / "results").glob("*/logs/*.tar.xz")):
    if len(normal) == len(limited):
        break
    with tarfile.open(archive) as tar:
        for member in tar:
            if member.name in wanted and wanted[member.name] not in normal:
                normal[wanted[member.name]] = game(records(tar.extractfile(member).read().decode()), False)
missing = sorted(set(limited) - set(normal))
assert not missing, f"no normal game for {missing}"
assert all(limited[k][0]["tick"] == normal[k][0]["tick"] for k in limited), "games don't start at the same frame"
MODELS = sorted({m for m, _ in limited}, key=lambda m: list(NAMES).index(m))
MAPS = {m: sorted(s for mm, s in limited if mm == m) for m in MODELS}


# ---- Statistics: per map (numerator, denominator); pooled = sums over maps; ranges resample maps ----

def cell(turns, num, keep=lambda t: True, den=lambda t: 1):
    kept = [t for t in turns if keep(t)]
    return sum(num(t) for t in kept), sum(den(t) for t in kept)


def pooled(cells):
    n, d = sum(c[0] for c in cells), sum(c[1] for c in cells)
    return n / d if d else None


def boot(maps, stat):
    """stat(maps) for the real maps, its 95% range resampling maps (paid_summary.py's method), and how many draws had no
    value (a resample with no turns of that kind; left out of the range)."""
    rng = random.Random(1)
    draws = [stat([rng.choice(maps) for _ in maps]) for _ in range(DRAWS)]
    kept = sorted(d for d in draws if d is not None)
    if not kept:  # no turns of that kind on any map (Jev, which fires rarely, never runs low on bullets)
        return None, None, None, DRAWS
    return stat(maps), kept[int(0.025 * len(kept))], kept[int(0.975 * len(kept)) - 1], DRAWS - len(kept)


def one(per_map):
    return boot(sorted(per_map), lambda ms: pooled([per_map[m] for m in ms]))


def diff(a, b):
    """Pooled a minus pooled b, both {map: (num, den)} over the same maps, resampled together (paired by map)."""
    def stat(ms):
        x, y = pooled([a[m] for m in ms]), pooled([b[m] for m in ms])
        return None if x is None or y is None else x - y
    return boot(sorted(a), stat)


def clear(v):
    return " **clear**" if v[0] is not None and (v[1] > 0 or v[2] < 0) else ""


def dropped(v):
    return f" [{v[3]} draws empty]" if v[3] else ""


def pts(v):
    if v[0] is None:
        return "n/a"
    return f"{v[0] * 100:+.1f} ({v[1] * 100:+.1f} to {v[2] * 100:+.1f}){clear(v)}{dropped(v)}"


def dec(v):
    if v[0] is None:
        return "n/a"
    return f"{v[0]:+.2f} ({v[1]:+.2f} to {v[2]:+.2f}){clear(v)}{dropped(v)}"


def pct(v):
    """A pooled share with its range."""
    if v[0] is None:
        return "n/a"
    return f"{v[0]:.0%} ({v[1]:.0%}-{v[2]:.0%}){dropped(v)}"


def share(cells):
    p = pooled(cells.values())
    return "n/a" if p is None else f"{p:.1%}"


asked = lambda t: t["asked"]  # noqa: E731
L = []

# ---- 1. Matched windows ----
L += ["## 1. Matched time windows", "",
      "Each map pair is cut to the shorter game's number of turns, and the same turns (1 to that number) are counted in "
      "both games. Shares and kills per firing answer pool the model's maps; differences are the rule minus the normal "
      "game. Firing answers and kills come from the outcome lines in both games (the same method on both sides; under the "
      "rule this counts a few bullets fewer than the engine, those fired in a turn the tank reappeared: "
      f"{sum(engine_bullets.values()) - sum(t['fired'] for g in limited.values() for t in g)} of "
      f"{sum(engine_bullets.values())} in all).", "",
      "| Model | Rule game shorter on | Turns in the window: all maps (mean) | Fire asked in window: rule / normal "
      "| Difference, points (95% by map) | Fell on | Kills per firing answer in window: rule / normal "
      "| Difference (95% by map) | Kills in window, a game: rule / normal | Difference (95% by map) "
      "| Whole games, same method: fire asked rule / normal; kills per firing answer rule / normal |",
      "|---|---|---|---|---|---|---|---|---|---|---|"]
each = ["", "## Each map pair (item 1)", "", "| Model | Map | Turns: rule / normal | Window | Fire asked in window: rule / "
        "normal | Kills, firing answers in window: rule / normal |", "|---|---|---|---|---|---|"]
for model in MODELS:
    maps = MAPS[model]
    w = {s: min(len(limited[(model, s)]), len(normal[(model, s)])) for s in maps}
    lw = {s: limited[(model, s)][:w[s]] for s in maps}
    nw = {s: normal[(model, s)][:w[s]] for s in maps}
    fr, fn = ({s: cell(g[s], asked) for s in maps} for g in (lw, nw))
    kr, kn = ({s: cell(g[s], lambda t: t["kills"], den=lambda t: t["fired"]) for s in maps} for g in (lw, nw))
    gr, gn = ({s: (sum(t["kills"] for t in g[s]), 1) for s in maps} for g in (lw, nw))
    whole_f = [pooled([cell(src[(model, s)], asked) for s in maps]) for src in (limited, normal)]
    whole_k = [pooled([cell(src[(model, s)], lambda t: t["kills"], den=lambda t: t["fired"]) for s in maps])
               for src in (limited, normal)]
    shorter = sum(len(limited[(model, s)]) < len(normal[(model, s)]) for s in maps)
    fell = sum(pooled([fr[s]]) < pooled([fn[s]]) for s in maps)
    for s in maps:
        each.append(f"| {NAMES[model]} | {s} | {len(limited[(model, s)])} / {len(normal[(model, s)])} | {w[s]} | "
                    f"{fr[s][0]} / {fn[s][0]} | {kr[s][0]}, {kr[s][1]} / {kn[s][0]}, {kn[s][1]} |")
    L.append(f"| {NAMES[model]} | {shorter} of {len(maps)} | {sum(w.values())} ({sum(w.values()) / len(maps):.0f}) | "
             f"{share(fr)} / {share(fn)} | {pts(diff(fr, fn))} | {fell} of {len(maps)} | "
             f"{pooled(kr.values()):.2f} / {pooled(kn.values()):.2f} | {dec(diff(kr, kn))} | "
             f"{pooled(gr.values()):.2f} / {pooled(gn.values()):.2f} | {dec(diff(gr, gn))} | "
             f"{whole_f[0]:.1%} / {whole_f[1]:.1%}; {whole_k[0]:.2f} / {whole_k[1]:.2f} |")

# ---- 2. By bullets left ----
L += ["", "## 2. Fire asked by bullets left (rule games)", "",
      "Under the rule each turn's text says \"Bullets left: k.\" (k at the start of the turn). For each band, the rule "
      "games' share of answers asking to fire; then, as a control for the stage getting later, the same model's normal "
      "game on the same map at the same turn numbers (only turns the normal game reached). Turns with 0 bullets left: "
      f"{sum(t['left'] == 0 for g in limited.values() for t in g)} (the stage ends with the last bullet; left out).", "",
      "| Model | Bullets left | Turns: rule / normal (maps) | Fire asked, rule (95% by map) | Normal game, same turns "
      "(95% by map) | Rule minus normal, points (95% by map) |", "|---|---|---|---|---|---|"]
trend = []
for model in MODELS:
    maps = MAPS[model]
    per_band = {}
    for hi, lo in BANDS:
        inband = lambda t, hi=hi, lo=lo: t["left"] is not None and lo <= t["left"] <= hi  # noqa: E731
        idx = {s: {t["turn"] for t in limited[(model, s)] if inband(t)} for s in maps}
        r = {s: cell(limited[(model, s)], asked, inband) for s in maps}
        n = {s: cell(normal[(model, s)], asked, lambda t, s=s: t["turn"] in idx[s]) for s in maps}
        per_band[(hi, lo)] = (r, n)
        L.append(f"| {NAMES[model]} | {hi}-{lo} | {sum(c[1] for c in r.values())} / {sum(c[1] for c in n.values())} "
                 f"({sum(c[1] > 0 for c in r.values())}) | {pct(one(r))} | {pct(one(n))} | {pts(diff(r, n))} |")
    (r1, n1), (r3, n3) = per_band[BANDS[0]], per_band[BANDS[-1]]
    trend.append(f"| {NAMES[model]} | {pts(diff(r3, r1))} | {pts(diff(n3, n1))} |")
L += ["", "Change from the first band (30-21) to the last (10-1), points (95% by map), pooled per band:", "",
      "| Model | Rule games | Normal game at the same turns (the stage getting later, no rule) |", "|---|---|---|"] + trend

# ---- 3. Plans ----
L += ["", "## 3. Plans that mention bullets or saving", "",
      "The plan is the model's own one- or two-sentence note written with each answer. Regexes, case-insensitive:", "",
      f"- read_paid.py's: `{BROAD.pattern}`",
      f"- saving: `{SAVING.pattern}`",
      f"- stock only: `{STOCK.pattern}`", "",
      "The normal game has no stock of bullets, so its rate is the false-positive baseline (read_paid.py's regex there "
      "mostly catches enemy bullets and \"my bullet in flight\"; \"saving\" catches v1.2's own advice against wasting a "
      "shot on a wall).", "",
      "| Model | Regex | Plans matching: rule | Normal (baseline) | Rule minus normal, points (95% by map) |",
      "|---|---|---|---|---|"]
for model in MODELS:
    maps = MAPS[model]
    for name, rx in PLAN_RES:
        hit = lambda t, rx=rx: int(bool(rx.search(t["plan"])))  # noqa: E731
        r = {s: cell(limited[(model, s)], hit) for s in maps}
        n = {s: cell(normal[(model, s)], hit) for s in maps}
        L.append(f"| {NAMES[model]} | {name} | {sum(c[0] for c in r.values())} of {sum(c[1] for c in r.values())} "
                 f"({share(r)}) | {sum(c[0] for c in n.values())} of {sum(c[1] for c in n.values())} ({share(n)}) | "
                 f"{pts(diff(r, n))} |")
L += ["", "Fire asked in answers whose plan mentions saving (the \"saving\" regex) against the rest. The plan is written "
      "with the answer, so this checks that the words and the action agree; it is not evidence on why. The normal game is "
      "shown for comparison.", "",
      "| Model | Game | Answers: plan mentions saving / not | Fire asked: saving plan / other plans "
      "| Saving minus other, points (95% by map) |", "|---|---|---|---|---|"]
for model in MODELS:
    maps = MAPS[model]
    for label, src in (("rule", limited), ("normal", normal)):
        yes = {s: cell(src[(model, s)], asked, lambda t: bool(SAVING.search(t["plan"]))) for s in maps}
        no = {s: cell(src[(model, s)], asked, lambda t: not SAVING.search(t["plan"])) for s in maps}
        L.append(f"| {NAMES[model]} | {label} | {sum(c[1] for c in yes.values())} / {sum(c[1] for c in no.values())} | "
                 f"{share(yes)} / {share(no)} | {pts(diff(yes, no))} |")
L += ["", "Where the drop sits: fire asked in each kind of answer, the rule minus the normal game. If the drop were only "
      "the words, answers whose plan doesn't mention saving would fire as often as in the normal game.", "",
      "| Model | Plan doesn't mention saving: fire asked rule / normal | Rule minus normal, points (95% by map) "
      "| All answers: rule minus normal, points (95% by map) |", "|---|---|---|---|"]
for model in MODELS:
    maps = MAPS[model]
    no = [{s: cell(src[(model, s)], asked, lambda t: not SAVING.search(t["plan"])) for s in maps} for src in (limited, normal)]
    every = [{s: cell(src[(model, s)], asked) for s in maps} for src in (limited, normal)]
    L.append(f"| {NAMES[model]} | {share(no[0])} / {share(no[1])} | {pts(diff(*no))} | {pts(diff(*every))} |")

# ---- 4. Clear shot now ----
L += ["", "## 4. Fire asked with and without a clear shot now", "",
      "Read from LINES OF FIRE, which the game engine computes each turn for the four ways the tank could face (the same "
      "text in both prompt versions). \"Clear shot\" = some line says `enemy X (...) at N cells, clear shot`: the first "
      "thing a bullet would hit is that enemy, with no brick in between, so turning to face it and firing works in one "
      "answer. Only turns with the tank on the field (the section is missing while it is destroyed). \"Gun ready\" = the "
      "YOU line says `gun ready` (no bullet of its own in flight, reloaded), so a request to fire would fire.", ""]
BASES = (("Turns with the gun ready", lambda t: t["alive"] and t["ready"]),
         ("Turns with the gun not ready (own bullet in flight, or reloading)", lambda t: t["alive"] and not t["ready"]),
         ("All turns on the field", lambda t: t["alive"]))
for title, base in BASES:
    L += [f"**{title}**", "",
          "| Model | Turns: rule / normal | Turns with a clear shot: rule / normal | Difference, points (95% by map) "
          "| Situation | Fire asked: rule / normal | Rule minus normal, points (95% by map) | Clear shot the way the tank "
          "faces: fire asked rule / normal |", "|---|---|---|---|---|---|---|---|"]
    for model in MODELS:
        maps = MAPS[model]
        mix = [{s: cell(src[(model, s)], lambda t: int(t["clear"]), base) for s in maps} for src in (limited, normal)]
        first = True
        for label, sel in (("clear shot", lambda t: t["clear"]), ("no clear shot", lambda t: not t["clear"])):
            keep = lambda t, sel=sel: base(t) and sel(t)  # noqa: E731
            r = {s: cell(limited[(model, s)], asked, keep) for s in maps}
            n = {s: cell(normal[(model, s)], asked, keep) for s in maps}
            face = ""
            if label == "clear shot":
                kf = lambda t: base(t) and t["clear_facing"]  # noqa: E731
                rf = {s: cell(limited[(model, s)], asked, kf) for s in maps}
                nf = {s: cell(normal[(model, s)], asked, kf) for s in maps}
                face = f"{share(rf)} / {share(nf)}"
            head = (f"| {NAMES[model]} | {sum(c[1] for c in mix[0].values())} / {sum(c[1] for c in mix[1].values())} | "
                    f"{share(mix[0])} / {share(mix[1])} | {pts(diff(*mix))} " if first else "| | | | ")
            L.append(f"{head}| {label} | {share(r)} / {share(n)} | {pts(diff(r, n))} | {face} |")
            first = False
    L.append("")
L += each

MARK ="<!-- Everything below this line is written by tools/followups.py; the text above it is kept. -->"
out = HERE / "followups.md"
top = (out.read_text().split(MARK)[0] if out.exists() and MARK in out.read_text() else
       "# Limited bullets, version 2: follow-up checks\n\n(summary to be written)\n\n")
out.write_text(top + MARK + "\n\n" + "\n".join(L).rstrip() + "\n")
print("\n".join(L))
