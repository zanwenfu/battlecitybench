"""Limited bullets: what the models write in their plans and what they do (free; no model; reads logged games;
exploratory, written after three outside reviews of 9 Nov 2026, which asked for the language side of adaptation).

    nice -n 10 python3 results/2026-11-09-adaptation/tools/say_and_do.py      # from the repo root; under a minute

Each answer carries a one-line plan written with it. The rule games (245: 35 maps, variation 6, the six LLMs and Jev;
prompt 1.2-ammo2) and each player's base game on the same map and variation. The word rules are those of
results/2026-11-08-limited-bullets/tools/followups.py, copied unchanged: STOCK, words that only make sense about a stock
of bullets; SAVING, STOCK plus save, waste, spend and wisely. The base game has no stock, so its rate is the
false-positive level.

For each player:
1. the share of rule-game plans that mention the stock, and that mention saving (base game alongside);
2. the share of answers asking to fire: in the base game; under the rule, in answers whose plan mentions saving and in
   the rest; and the cut in firing in answers whose plan does not mention saving (rule minus base). If the change in play
   were only in answers that talk about it, that last cut would be near zero: a cut there is a change the plan leaves
   unsaid.
95% intervals resample the 35 maps (10,000 draws, seed 0). Writes outputs/say_and_do.txt beside tools/.
"""
import json
import random
import re
import sys
import tarfile
from collections import defaultdict
from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
R = ROOT / "results"
OUT = Path(__file__).resolve().parents[1] / "outputs"
sys.path.insert(0, str(R / "2026-11-08-limited-bullets/tools"))
from read_paid import TABLE1, records  # noqa: E402

# Copied unchanged from results/2026-11-08-limited-bullets/tools/followups.py.
COUNT = r"(?:last|remaining|few|\d+|one|two|three|four|five|six|seven|eight|nine|ten)"
STOCK = re.compile(r"\bammo\w*|\bammunition|\bconserv\w*|\bscarce\b|\blimited\b|\bbullets? (?:left|remain\w*)|\b" + COUNT
                   + r" (?:\w+ )?bullets?\b(?! in flight| at a time)|\bbullet shortage", re.I)
SAVING = re.compile(STOCK.pattern + r"|\bsav(?:e|es|ed|ing)\b|\bwast\w*|\bwisely\b|\bspen(?:d|ds|ding|t)\b", re.I)

SHORT = {"claude-opus-5-5": "Opus", "global.openai.gpt-6.1-sol": "Sol", "claude-sonnet-5-5": "Sonnet", "claude-haiku-5-5": "Haiku",
         "global.openai.gpt-6-luna": "Luna", "zai.glm-5": "GLM", "jev-1.14.0": "Jev"}
lines = []


def say(text=""):
    lines.append(text)
    print(text)


# --- the rule games (any copy: every copy of a game is identical) and the base games --------------------------------
rule, wanted = {}, {}
for model, label in TABLE1.items():
    manifest = json.loads(next(R.glob(f"*/sweeps/{label}.json")).read_text())
    for g in manifest["games"]:
        if int(g["seed"]) == 6:
            wanted[g["log"]] = (SHORT[model], int(g["stage"]))
base = {}
for archive in sorted(set(R.glob("*/logs*/*.tar.xz")) | set(R.glob("*/logs/*.tar.xz"))):
    with tarfile.open(archive) as tar:
        for m in tar:
            if not (m.isfile() and m.name.endswith(".jsonl")) or "/._" in "/" + m.name:
                continue
            if m.name in wanted and wanted[m.name] not in base:
                base[wanted[m.name]] = records(tar.extractfile(m).read().decode())
                continue
            f = tar.extractfile(m)
            first = f.readline()
            try:
                c = json.loads(first)
            except ValueError:
                continue
            if c.get("type") == "config" and c.get("prompt_version") == "1.2-ammo2" and c.get("players") == ["agent"]:
                key = (SHORT[c["model"]], int(c["stage"]))
                if key not in rule:
                    rule[key] = records((first + f.read()).decode())
for p in R.glob("*/logs*/*.jsonl"):
    c = json.loads(p.open().readline())
    if c.get("type") == "config" and c.get("prompt_version") == "1.2-ammo2" and c.get("players") == ["agent"]:
        rule.setdefault((SHORT[c["model"]], int(c["stage"])), records(p.read_text()))
MAPS = sorted({m for _, m in rule})
assert len(rule) == 245 and len(MAPS) == 35, (len(rule), len(MAPS))
assert all(c[0]["ammo"] == 30 and c[0]["fire_once"] and int(c[0]["seed"]) == 6 for c in rule.values())
assert all((p, m) in base for p in SHORT.values() for m in MAPS), len(base)


def answers(rows):
    out = []
    for r in rows:
        if r.get("type") == "turn":
            plan = (r.get("decision") or {}).get("plan") or ""
            out.append((plan, bool((r.get("action") or {}).get("fire"))))
    return out


def rate(cells, num, den):
    """Pooled rate over the maps in cells: sum of num over sum of den."""
    d = sum(den(c) for c in cells)
    return sum(num(c) for c in cells) / d if d else float("nan")


def boot(stat, draws=10_000, seed=0):
    rng = random.Random(seed)
    vals = sorted(v for v in (stat([MAPS[rng.randrange(35)] for _ in range(35)]) for _ in range(draws)) if v == v)
    return vals[int(0.025 * len(vals))], vals[int(0.975 * len(vals)) - 1], draws - len(vals)


say("Limited bullets: plans and actions (35 maps, variation 6; rule games against each player's base game)")
say()
say(f"{'Player':7} {'stock: rule / base':>20} {'saving: rule / base':>21}   fire asked: base | rule, saving plan | rule, other plans   cut in other plans, points (95% CI)")
for player in SHORT.values():
    cell = {}
    for m in MAPS:
        ra, ba = answers(rule[(player, m)]), answers(base[(player, m)])
        cell[m] = {"n": len(ra), "stock": sum(bool(STOCK.search(p)) for p, _ in ra), "saving": sum(bool(SAVING.search(p)) for p, _ in ra),
                   "fire_saving": sum(f for p, f in ra if SAVING.search(p)), "fire_other": sum(f for p, f in ra if not SAVING.search(p)),
                   "n_other": sum(1 for p, _ in ra if not SAVING.search(p)),
                   "bn": len(ba), "bstock": sum(bool(STOCK.search(p)) for p, _ in ba), "bsaving": sum(bool(SAVING.search(p)) for p, _ in ba),
                   "bfire": sum(f for _, f in ba)}
    pick = lambda ms: [cell[m] for m in ms]  # noqa: E731
    stock_r = rate(pick(MAPS), lambda c: c["stock"], lambda c: c["n"])
    stock_b = rate(pick(MAPS), lambda c: c["bstock"], lambda c: c["bn"])
    sav_r = rate(pick(MAPS), lambda c: c["saving"], lambda c: c["n"])
    sav_b = rate(pick(MAPS), lambda c: c["bsaving"], lambda c: c["bn"])
    fire_b = rate(pick(MAPS), lambda c: c["bfire"], lambda c: c["bn"])
    fire_s = rate(pick(MAPS), lambda c: c["fire_saving"], lambda c: c["saving"])
    fire_o = rate(pick(MAPS), lambda c: c["fire_other"], lambda c: c["n_other"])

    def cut(ms):
        return 100 * (rate(pick(ms), lambda c: c["fire_other"], lambda c: c["n_other"]) - rate(pick(ms), lambda c: c["bfire"], lambda c: c["bn"]))
    lo, hi, empty = boot(cut)
    say(f"{player:7} {stock_r:9.1%} / {stock_b:5.1%}   {sav_r:9.1%} / {sav_b:5.1%}      {fire_b:6.1%} | {fire_s:6.1%} | {fire_o:6.1%}"
        f"        {cut(MAPS):+6.1f} ({lo:+.1f} to {hi:+.1f})")
say()
say("stock / saving: share of plans matching the word rule (rule game / base game). fire asked: share of answers that ask")
say("to fire. cut in other plans: fire asked in rule-game answers whose plan does not mention saving, minus fire asked in")
say("the base game; a cut here is a change in play that the plan does not put into words.")
OUT.mkdir(exist_ok=True)
(OUT / "say_and_do.txt").write_text("\n".join(lines) + "\n")
